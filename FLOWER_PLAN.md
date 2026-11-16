# Flower implementation plan (written 2026-10-28, for a Sonnet hand-off)

**Prompt to paste into the new session:**

> Read `FLOWER_PLAN.md` in /home/Jemin/Projects/iitb and carry it out phase by phase. Before starting, read
> `NEXT_SESSION_PROMPT_3.md` (the task spec), `code/lm/fedlora.py` (all of it, especially `Fed`, `alloc`,
> `clip_reports`, `run`), and SUBMISSION.md §5.10 and Appendix A. Do not change `code/lm/fedlora.py`'s numerics.
> Stop and report if a phase gate fails, and don't work around it. Commit as jemin-023 with plain messages and no
> Co-Authored-By or Claude-Session lines.

`NEXT_SESSION_PROMPT_3.md` is the spec: definition of done, targets, architecture. This file is the execution plan,
with the facts already checked on 2026-10-28 and the traps found while reading the code.

---

## Facts already checked (2026-10-28)
- `.venv-lm` is Python 3.14.8, torch 2.14.1, transformers 5.20.2, peft 0.21.2, numpy 2.5.4. No other Python is on
  the machine (no 3.12, no uv, no pyenv), so **Option A (Deployment Engine, no Ray) is the only route**. Don't try
  Ray/simulation.
- `pip install --dry-run flwr` in `.venv-lm` resolves to **flwr 1.42.0**, all pure-python or abi3 wheels
  (grpcio 1.85, protobuf 6.33, cryptography 50). It doesn't touch torch, numpy, transformers or peft. **Pin
  `flwr==1.42.0`.**
- GPU: RTX 4050 Laptop, 6141 MiB, idle at check time. Another Claude session may be running on this machine, so run
  `nvidia-smi` before every GPU run.
- `code/flower/` does not exist yet. `code/results/flower/` does not exist yet.
- Targets: `code/results/lm/lm2s_wL0.jsonl`, rows `(X, COVER-clip, 70, hp [1.0, 0.5])` and
  `(X, FedNova-clip, 70, hp [0.3, 0.5])`, each about 200 s on the laptop. `steps` = [1600, 684, 292, 47, 24] (COVER)
  and [1600, 684, 292, 67, 32] (FedNova).

## Traps found in the code (read before writing anything)
1. **Node ↔ client mapping.** The server only sees opaque Flower node IDs. It does not know which SuperNode is client
   k. Fix: before round 1, send each node a `query` message. The client replies with
   `MetricRecord({"partition_id": context.node_config["partition-id"]})`. Build `node_of[k]` from the replies and
   assert all 5 are present.
2. **The FAB is installed elsewhere.** `flwr run` packages `code/flower/` into a FAB, and the SuperNode/SuperLink run
   it from their own install dir, so a relative import of `code/lm/fedlora.py` will break. Pass the absolute repo
   root as a run-config key (`repo-root`). Then, in both apps, `sys.path.insert(0, f"{root}/code/lm"); import fedlora`.
   `fedlora.DATA` resolves from `fedlora.__file__`, so data loading then works. Check what the installed version does
   with `[project].dependencies` in deployment mode. Don't let it reinstall torch: keep the dependency list to
   `flwr==1.42.0` and rely on the venv.
3. **All processes must run from `.venv-lm`.** That means superlink, supernodes, and the `flwr-serverapp` /
   `flwr-clientapp` subprocesses they spawn. Launch everything with `.venv-lm/bin/…`. Then check that `which
   flwr-clientapp` resolves inside the venv.
4. **Bit-for-bit parity needs the same arithmetic order**, not only the same RNGs:
   - Server aggregation loops `for l in range(L)`, with reporters `ks` in **ascending k** order, exactly as in `run()`.
     Sum in the same order with the same `float(wi) * y[j]` expression. Do clipping before averaging, the same as
     `run()`.
   - θ and A cross the wire as **fp32** numpy (`.detach().cpu().numpy()`, then `torch.from_numpy(...).to(dev)`), never
     fp16 or bf16.
   - The client computes y with `Fed.local`'s own `rep` (`-d/(lr*steps)`) and sends it unchanged. The server
     multiplies by `-lr * tau_eff` itself. Send `lr` from the server as a float. Don't recompute it on the client.
   - The A matrices: the server runs `fed.set_sketch(train, default_rng([seed, 2]), reach=True)` once, then reads
     `fed.A[l][j]` and sends those. The client copies them into its own `fed.A[l][j]` before every train (cheap) and
     sets θ via `fed.local` (which calls `set`).
   - Don't call `fed.evaluate` or `fed.set_sketch` on the clients. Their RNGs aren't used, but leave nothing to chance.
5. **The crash must come from the client, not just the server.** For honest dropout semantics, the server sends both
   `local_steps` (the allocation from `alloc()`) and `stop_after` (`int(frac*steps)` if `drop[t,k]`, else
   `local_steps`). The client runs `Fed.local(..., steps=stop_after, ...)` and replies
   `steps_run = stop_after`. The server reads `steps_run` **from the reply**, and asserts it equals its own schedule.
   This reproduces LM2 exactly, and it means "crashed after i steps, still reported" is real message traffic. Skip
   sending when `stop_after == 0` (as `run()` does). Count that as "crashed before any step: absent".
6. **GPU memory.** 6 processes (server plus 5 nodes) each hold GPT-2 and a CUDA context (~0.8–1 GB each), and that
   doesn't fit in 6 GB. Plan:
   - Client: create `Fed()` lazily on the first train message. Training is under a cross-process `fcntl.flock` on
     `/tmp/claude-1000/fedlora_gpu.lock` (scratchpad-adjacent, not the repo).
   - If OOM: (a) build `Fed(dev="cuda")` only inside the lock and keep it; with the server's Fed this is about 6 GB
     peak, so likely still OOM, then (b): have the client move the model to CPU after training (`model.to("cpu")`,
     `torch.cuda.empty_cache()`) and back to CUDA inside the lock. `Fed.A/B/W` are parameter references and survive
     `.to()`, since module `.to()` swaps `.data` in place, but **verify that once with an assert on
     `fed.B[0][0].device`**. torch.compile may recompile after a device move. If that is slow or breaks, set
     `FEDLORA_COMPILE=0` everywhere and regenerate the plain target with compile off (Phase 1b).
   - The server's Fed can live on the GPU. It's only used for the sketch (once) and 7 evaluations, and evaluation
     happens while no client is training (between rounds).
7. **Timeouts.** The first train on each node compiles (can take minutes) and nodes serialise on the lock. Use
   `grid.send_and_receive(msgs, timeout=None or 3600)`. Treat any reply with `has_error()` (or no reply) as absent.
   Log it loudly, because in the equivalence runs it means parity is broken.
8. **Rounds.** `run()` uses `t = 0..T-1`, `lr = lr0/(1+t/decay)`, client rng `default_rng([seed, t, k, 7])`, and eval
   after round index t when `e=t+1` satisfies `e % 5 == 0 and (e > T-20 or e % 10 == 0)`. Also evaluate θ=0 before
   round 1 (`base_pc`). Keep `t` 0-based internally, whatever Flower calls the round.
9. `hp`: COVER-clip (1.0, 0.5), FedNova-clip (0.3, 0.5). Neither is "plain" (β ≠ 0), so the heavy-ball branch always
   runs. Keep the `plain` branch anyway, for parity with `run()`.
10. `fedlora.C_RATIO` is assigned at the **bottom** of the module. Import the module (don't copy `alloc`), so it is
    set.

---

## Phases and gates

### Phase 0: install and API check (≈ 20 min, no GPU)
1. `pip freeze > /tmp/claude-1000/freeze_before.txt`, then `.venv-lm/bin/pip install flwr==1.42.0`, then diff the
   freezes. Gate: torch, numpy, transformers and peft are unchanged.
2. Read the installed API, not the 1.41 notes: `.venv-lm/bin/flwr --help`, `flwr new --help`,
   `flower-superlink --help`, `flower-supernode --help`. Generate a throwaway template with
   `flwr new flowertmp --framework PyTorch` (or whatever the flags are) in the scratchpad. **Copy its pyproject
   layout, import paths and `@app.train()` / `@app.main()` / `@app.query()` signatures**, rather than trusting
   `01_research/G_tooling_flower_peft.md`. Check where federations/connection addresses live in 1.42: `pyproject`
   `[tool.flwr.federations]` or a user-level config file.
3. **Hello-world gate:** with no model, run 1 SuperLink + 2 SuperNodes (`--insecure`,
   `--node-config "partition-id=0"`) on localhost and a 1-round app that sends an ArrayRecord + ConfigRecord and gets
   a MetricRecord back. Write down the exact working launch commands. They go in `code/flower/README.md`.

### Phase 1: the plain reference (≈ 10 min GPU, can run while coding Phase 2)
a. Measure run-to-run noise. Re-run the plain target under the stored settings:
   `.venv-lm/bin/python code/lm/fedlora.py run --stage eval --tune_tag lm2t --tag flowref --seeds 70 --worlds X --arms FedNova-clip COVER-clip --sketch reach --node L`
   It writes `code/results/lm/flowref_wL0.jsonl`. Compare it to `lm2s_wL0.jsonl`. Gate: `steps` identical; F_π within
   0.01. If F_π differs by more than 0.01, the GPU itself isn't reproducible at that level. Then the Flower run is
   compared against **flowref** (same machine, same day) and both gaps are reported. Don't loosen the tolerance
   silently.
b. Only if the Flower run must use `FEDLORA_COMPILE=0`: regenerate with `FEDLORA_COMPILE=0` and tag `flowref_nc`, and
   use that as the target.
c. Wrap every GPU run in a watchdog (`timeout 1200`, plus a check that the GPU is >0 % busy; see the 2026-10-25 stall
   note in WORKLOG).

### Phase 2: the app (≈ 1.5–2 h)
Files under `code/flower/`:
- `pyproject.toml`: `[project] name = "cover-flower"`, deps `["flwr==1.42.0"]`. Under `[tool.flwr.app]`:
  publisher `jemin-023`, components `serverapp = "cover_flower.server_app:app"`,
  `clientapp = "cover_flower.client_app:app"`. Run-config defaults: `repo-root` (absolute path), `world="X"`,
  `seed=70`, `arm="COVER-clip"`, `num-rounds=40`, `lr0=0.2`, `decay=20.0`, `eta-s=1.0`, `beta=0.5`,
  `sketch="reach"`, `out="code/results/flower/flower_X.jsonl"`. Federation `local-deployment` at the SuperLink's
  control address, insecure.
- `cover_flower/__init__.py`, plus a `common.py` that holds `import_fedlora(root)`, θ↔ArrayRecord helpers and the
  key naming `l{l}_{j}` for θ/y and `A{l}_{j}` for the sketch.
- `cover_flower/client_app.py`:
  - `query` handler: returns `{"partition_id": k}`.
  - `train` handler: read config `{k, round t, seed, world, lowest_layer, local_steps, stop_after, lr}`, and assert
    `k == node_config["partition-id"]`. Build or cache `Fed` and the client's own `make_world(load_pools(), rho,
    seed)[0][k]`, cached per (world, seed). Under the GPU lock: copy A in, build θ from the ArrayRecord (all 12
    layers), then `rep, _ = fed.local(theta, train_k, stop_after, lowest, lr, default_rng([seed, t, k, 7]))`. Reply
    with `ArrayRecord` keys `l{l}_{j}` for `l in rep`, plus
    `MetricRecord({"steps_run": stop_after, "lowest_layer": lowest, "allocated": local_steps})`.
  - Optional `fail` config flag that raises, for the dropout demo.
- `cover_flower/strategy.py`: class `CoverStrategy`. It holds θ, buf and the schedule arrays (`present`, `drop`,
  `frac`, `U`), all built exactly as in `run()`. Methods `configure_train(t)` returns `[(k, config, arrays)]` and
  `aggregate_train(t, replies)` follows `run()`'s aggregation block line for line. Keep it pure-torch and testable
  without Flower. Subclassing Flower's `Strategy` base class is a plus if the 1.42 interface fits. If its abstract
  methods force a FedAvg-shaped flow, write a plain class driven from `main` and say so in the write-up.
- `cover_flower/server_app.py`, `@app.main()`: read run-config, import fedlora, `fed = Fed()`, build the world,
  sketch, evaluate θ=0. Query the nodes to build `node_of`. For t in 0..T-1: build messages for present nodes with
  `stop_after > 0`, `send_and_receive`, check `has_error`, aggregate, evaluate on the `run()` schedule, and log one
  line per round:
  `t=12 present=[0,1,2,4] absent=[3] crashed={2: 3/10} steps=[40,20,3,0,1]`.
  At the end write one jsonl row with **exactly `run()`'s schema** (`world, arm, seed, hp, T, lr0, decay, sketch,
  pc, pacc, xent, worst, weak, mixt, acc, worst_acc, jitter, base_pc, base_acc, steps, hist, secs`), plus
  `"engine": "flower-1.42.0-deployment"` and a `"rounds"` list with the per-round dropout record.
- `code/flower/launch.sh`: starts the superlink and 5 supernodes (each `--node-config "partition-id=k"` and its own
  port), runs `flwr run code/flower local-deployment --run-config "..." --stream`, waits for the result row, then
  kills the processes. Logs go to `code/results/flower/logs/`.
- `code/flower/README.md`: versions, commands, and the two simulation conveniences, stated plainly: (1) the sketch
  and evaluation are computed server-side with access to client data (a deployment would use a public batch or a
  round-0 report, and client-side evaluate messages); (2) the crash schedule is drawn by the server and sent as
  `stop_after` (a real device would just stop and report `steps_run`).

**Unit gate before any Flower GPU run:** `code/flower/test_strategy.py` drives `CoverStrategy` in-process. It calls
`fed.local` directly in place of messages, with T=6 on seed 70, and compares θ and F_π against
`fedlora.run(..., T=6)` with the same settings. Expect equality to ~1e-6 (same process, same kernels). This catches
port bugs in minutes, not after a 5-minute Flower run.

### Phase 3: the equivalence runs (≈ 20 min GPU)
1. `launch.sh` with `arm=COVER-clip eta-s=1.0 beta=0.5`, then `arm=FedNova-clip eta-s=0.3 beta=0.5`, both on seed 70.
2. Gate (the acceptance criterion): `steps` match the target exactly, and |F_π − target| ≤ 0.01 for both arms. Also
   report the per-client CE gaps. Target = the `lm2s_wL0` row; if Phase 1a showed drift, report against `flowref` too.
3. If `steps` match but F_π misses: diff θ after round 1 between Flower and plain (dump both to npz in the
   scratchpad). The usual suspects are dtype on the wire, summation order, A not copied, or an lr mismatch.
4. Optional: seed 71 as a second check (targets are in the same file).

### Phase 4: dropout demo (≈ 10 min)
1. From the seed-70 COVER-clip log, pick one round where a node is absent and one where a node crashed and still
   reported (`steps_run < allocated`). Put them in a small table in `code/flower/README.md` and
   `code/results/flower/dropout_demo.txt`.
2. A real fault, beyond the schedule: a T=3 run with `fail` set for one node in round 1 (the reply has an error), plus
   one SuperNode killed (`kill <pid>`) before round 2 (a timeout or no reply). Show that the strategy treats both as
   absent and finishes. Use a short timeout (e.g. 120 s) for this run only. Not part of the equivalence numbers.

### Phase 5: write-up and commit (≈ 30 min)
- SUBMISSION Appendix A: change the title "(… the Flower wiring is NOT run)" to "Flower wiring RUN (flwr 1.42.0,
  Deployment Engine, localhost, 5 SuperNodes)". Replace the "has still not been run" sentence and risk (e) with what
  ran, the equivalence table (target vs Flower vs gap, steps), the two simulation conveniences, and the command.
- SUBMISSION §6: add claim row **25**, "COVER runs as a Flower app and reproduces the plain-PyTorch LM2 run",
  status measured, evidence `code/results/flower/`. This is an engineering claim, not a performance claim, so no
  pre-registration is needed. Update the §9 reproduce section with the launch command.
- README status: replace "Flower wiring is proposed and untested" with the result.
- WORKLOG: a new top entry, "Session 2026-10-28 — Flower", covering what worked and what didn't (install,
  API surprises, memory route taken, compile on/off, gaps).
- `git add code/flower code/results/flower SUBMISSION.md README.md WORKLOG.md` (plus `flowref_*.jsonl` if made). Plain
  message, author jemin-023, **no Co-Authored-By / Claude-Session trailer**. `git push origin main`.

## Stop conditions (report to the user, don't improvise)
- flwr 1.42.0 won't start a SuperLink/SuperNode on Python 3.14 (hello-world gate fails).
- The Phase 1a plain re-run doesn't reproduce `steps` (that would mean the schedule code changed).
- OOM persists after memory routes (a) and (b), plus compile off.
- The F_π gap is > 0.01 after the θ-diff debugging in Phase 3.3.

## Budget
About 3 h total. GPU about 45 min (2 plain + 2 Flower 40-round runs, the T=6 unit test, and the short fault demo).
