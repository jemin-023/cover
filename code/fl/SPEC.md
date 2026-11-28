# Flower implementation of COVER — specification (binding)

Owners:
- **Surabhi:** M1 (`core.py`) and M3 (failure handling in `core.py`, plus `compare.py`).
- **Jemin** (research lead): this spec, the tests, the protected files, and the Flower runtime M2 (`flower_apps.py`,
  `run.py`), which already exists.

Issues: M1, M3, M4 on GitHub (label `flower`). If anything here is unclear or looks wrong, **ask in the issue. Do not guess,
and do not change a test to make it pass.**

---

## 0. What we are building, and what we are not

The problem statement asks for (a) 3–5 simulated devices with different data and compute that converge to a shared
model, (b) dropout mid-training, and (c) a smarter aggregation compared against naive averaging. All of this already
works in our research harness `code/lm/fedlora.py` (GPT-2 + LoRA, 5 clients). Its results are preregistered and
confirmed: COVER-clip beats FedNova-clip by −0.145 nats in world X.

This task puts that **same computation** behind the **Flower** framework, so the demo is a real federated system that
Tarun's dashboard can watch.

- **In scope:** the three settled arms `FedAvg-n` (naive averaging, the baseline), `FedNova-clip` and `COVER-clip`
  (ours); worlds X, H, S1, Q, QX, L; scheduled crashes and absences; real client failures; a per-round JSON event
  stream; a comparison plot.
- **Out of scope until M4:** COVER+DC, COVER+DQ, PP2, async. The research is still choosing between them. The design
  below makes the final arm a drop-in, because aggregation is delegated to `dc_arms.server_round`.

**The one rule that matters most:** we never re-implement the math. The Flower code moves messages between processes.
Every number it produces must equal the frozen reference `fedlora_dc.run_ref` (which equals `fedlora.run` for these
arms). The tests check this on every PR.

---

## 1. Workflow (how we work)

1. Work the issues in order **M1 → M3**. Each has its own branch and its own PR:
   - `flower/m1-core` from `main`;
   - `flower/m3-robust` from `flower/m1-core`.

   The Flower runtime (M2: `flower_apps.py`, `run.py`) is already on `main`, written by Jemin. It only calls
   `core.py`, so it starts working as soon as your M1 is in.
2. **Do not wait for our review to start M3.** When the M1 PR is open and its CI is green, branch M3 from it and keep
   going.
   - When M1 is merged into `main`, run `git rebase main` on the M3 branch (or merge `main` into it) and push. The M3
     PR then shows only the M3 changes.
   - We review within ~24 h.
3. **CI is the gate.** A PR is reviewed only when its CI check `flower-tests` is green. CI runs:
   - **guard:** fails if the PR touches a protected file (§1.1);
   - **tests:** `pytest` on `test_m1_core.py`, then `test_m2_flower.py`, then `test_m3_robust.py` (once `compare.py`
     exists). CPU, tiny profile. Until M1 is implemented, the M1 step fails and the later steps are skipped.
4. Run the tests locally before pushing (§3). A PR that is red because tests were not run locally wastes a CI cycle.
5. **Merging:** only Jemin merges, with squash merge, after a joint review. Do not merge your own PR, and never push
   to `main` directly.
6. Commit messages: imperative, one line plus an optional body. No generated "Co-Authored-By" lines.

### 1.1 Protected files — never edit (CI rejects the PR)

```
code/fl/SPEC.md                 code/fl/tests/**               code/fl/cover_fl/profiles.py
code/fl/cover_fl/events.py      code/fl/requirements.txt       .github/**
code/fl/cover_fl/flower_apps.py code/fl/cover_fl/run.py
code/fl/cover_fl/deploy.py      code/fl/flwr_app/**
code/lm/fedlora.py              code/lm/dc_arms.py             code/lm/fedlora_dc.py
```

If a test seems wrong, or you need a new event field or dependency, open a comment on the issue. Jemin changes it.

### 1.2 Rules for AI coding agents (opencode, Antigravity, …) — paste this into the agent's instructions

- Read `code/fl/SPEC.md` and the docstrings in `code/fl/cover_fl/core.py` before writing code.
- Do not edit protected files (§1.1). Do not edit, skip, xfail or delete tests. Do not loosen tolerances.
- Do not change any public name, signature, return format or dictionary key given in `core.py` or this spec.
- Do not copy formulas from `fedlora.py` / `dc_arms.py` into new code. Import and call them (§4.2).
- Do not add dependencies. The environment is `code/fl/requirements.txt`.
- When a test fails, fix the implementation. If you believe the test is wrong, stop and say so.
- Keep diffs small and only inside `code/fl/cover_fl/` (plus `code/fl/README.md` if you want).

---

## 2. Layout

```
code/fl/
  SPEC.md                 this file (protected)
  requirements.txt        pinned environment (protected)
  cover_fl/
    __init__.py           (exists; leave empty)
    profiles.py           run sizes "full" / "demo" / "tiny" (protected, done)
    events.py             event schema + validator (protected, done)
    core.py               M1: framework-free logic. Skeleton with signatures and docstrings is given; fill the bodies
    flower_apps.py        M2 (Jemin, protected, done): ClientApp, ServerApp factory, run_flower()
    run.py                M2 (Jemin, protected, done): CLI, one run -> JSONL file
    compare.py            M3: several arms x seeds -> runs/*.jsonl, summary.json, compare.png
  tests/                  conftest.py, test_m1_core.py, test_m2_flower.py, test_m3_robust.py (protected)
code/lm/                  the frozen reference (protected): fedlora.py, dc_arms.py, fedlora_dc.py, data/*.npy
```

---

## 3. Environment and running

- Python 3.12. Install with `pip install -r code/fl/requirements.txt`. On CPU, use the CPU torch wheel:
  `pip install torch==2.14.1 --index-url https://download.pytorch.org/whl/cpu` first.
- **Windows:** use **WSL2 (Ubuntu)** or Kaggle/Colab, not native Windows Python.
  - Ray (Flower's simulation engine) ships Windows wheels only up to Python 3.12, and its Windows support is beta.
  - The M1 tests do not need Ray, but M2/M3 do.
  - CI runs on Linux, so every PR is tested there anyway.
- **Memory:** each GPT-2 copy needs ~1.5 GB of RAM. A Flower test run holds 3 copies (the test process, the Flower
  server, 1 client process), about 5 GB. Close other heavy programs. On 8 GB machines run only `test_m1_core.py`
  locally and let CI run M2/M3.
- GPT-2 weights download from the Hugging Face hub on first use (~550 MB, cached in `~/.cache/huggingface`).
- **Tests:** `cd code/fl && python -m pytest tests/test_m1_core.py -q` (likewise for m2 and m3). Tiny profile, CPU.
  M1 takes ~5–10 min on 2 cores. Each Flower run in M2/M3 takes ~1–3 min.
- **Profiles** (`profiles.py`):
  - `tiny`: the 5 clients, 12 layers, worlds and RNG streams of the real setup, with local steps 4/2/2/2/2,
    2-sequence minibatches, 32-token sequences and 4 test sequences per client.
  - `demo`: the Docker Compose demo (default of `COMPOSE_PROFILE`). Same 5 clients, 12 layers, worlds and RNG
    streams, local steps **8/4/2/1/1** (the full ordering, so the compute heterogeneity is visible on stage), lowest
    layers 0/0/0/10/10, 2-sequence minibatches, 32-token sequences, 8 test sequences per client. The demo runs
    T = 12 rounds, evaluated every 3rd round (`COMPOSE_EVAL_EVERY`), about 4-5 min per arm on a laptop under the Compose caps. `test_flower_equals_inprocess_demo_profile` and
    `test_inprocess_equals_reference_demo_profile` check it against the reference like the tiny profile.
  - `full`: the real LM campaign setup (40/20/10/4/2 steps, batch 8 × 128 tokens). Use `full` on a GPU
    (`--device cuda`) for the demo.
- Every process (server, each Flower client, the in-process simulator) must call `core.prepare(cfg)` before touching
  the model or data. `prepare` applies the profile and the world.

---

## 4. Core design (M1) — `cover_fl/core.py`

### 4.1 Data flow of one run (mirror `fedlora_dc.run_ref`, lines 132–200, step by step)

```
server: ServerLogic(cfg, fed)
          schedule: srng = default_rng(seed); present = srng.random((T,K)) < AVAIL;
                    drop = srng.random((T,K)) < MIDDROP; frac = srng.random((T,K)); departures (world L);
                    U = default_rng([seed, 3]).random((T,K))          <- the SAME draws, in the SAME order
          theta = buf = zeros (LoRA B of 12 layers x 3 matrices)
sketch: server -> every client k: idx_k (sketch rows, drawn by the server as Fed.set_sketch does)
        client k -> server: G_k = d loss(train_k[idx_k]) / d W  (base weights, B = 0), divided by LOSS_SCALE
        server: G = sum_k PI[k] * G_k  (k = 0..4 in order), A = top-R left singular vectors of G   (FFA-LoRA)
begin:  server evaluates theta = 0 on every client's test set -> run_start event
round t = 0..T-1:
        lr = lr0 / (1 + t/decay)
        plan_round(t): which clients train, how many steps, from which layer (alloc, crashes)
        server -> client k: theta, A, steps, lowest, lr, (seed, t, k)
        client k: Fed.local(theta, train_k, steps, lowest, lr, default_rng([seed, t, k, 7])) -> rep, raw
        client k -> server: rep, raw (layers lowest..11)
        aggregate_round(t): dc_arms.server_round(arm, None, theta, buf, reps, {}, {}, lr, t, hp, tau_eff, raws)
                            eval on fedlora_dc.eval_marks rounds; round event
end:    fedlora_dc.summarize(...) -> run_end event
```

### 4.2 What to call (never re-implement)

| Need | Call |
|---|---|
| local SGD on LoRA B | `FL.Fed.local(theta, data, steps, lowest, lr, rng)` |
| steps and lowest layer | `FL.alloc(arm.alloc_arm, k, t, U)` |
| world split | `FDC.setup_world(world)` then `FL.make_world(pools, rho, seed)` (pools from `profiles.load_pools`) |
| departures | `FDC.apply_depart(present, depart, T)` |
| aggregation and heavy ball | `DC.server_round(...)` under `torch.no_grad()` with `st=None` |
| arm parsing | `DC.Arm(name)` (`.naive`, `.alloc_arm`) |
| eval rounds | `FDC.eval_marks(T, eval_every)` |
| evaluation | `fed.evaluate(theta, test)` |
| summary row | `FDC.summarize(world, arm, seed, hp, T, lr0, decay, "all", hist, ce0, acc0, steps_log, secs, {})` |

`FL`, `DC` and `FDC` are imported in `core.py` from `profiles`.

### 4.3 Invariants the tests check

1. `simulate_inprocess(cfg)` gives the same per-client CE, eval history, steps and final theta as
   `fedlora_dc.run_ref`, to atol 1e-6, for FedAvg-n / FedNova-clip / COVER-clip in worlds X, H, L and Q.
2. Results are passed to `server_round` as dicts keyed by client id **in ascending k order** (`for k in sorted(results)`).
   The reference inserts in that order, and `server_round` iterates in insertion order.
3. Constants are read at call time (`FL.TAU[k]`, `FL.BATCH`, …). Never write `TAU = FL.TAU` at import:
   `apply_profile` and `setup_world` reassign them.
4. Clients are **stateless**. Everything a client needs comes in the payload: theta, A, steps, lowest, lr, seed, t, k.
   Any process can serve any job.
5. All tensors that cross a process boundary are float32 numpy arrays, in `pack_blocks` order (layers ascending,
   then j = 0, 1, 2).
6. A client in `failed` is treated exactly like an absent one: no report, `steps_log` 0, event status `failed`.
7. A round with no reports leaves theta and buf unchanged. `server_round` skips layers that have no reporters; do not
   add a momentum-only step.
8. `core.py` imports nothing from Flower.

Simulation shortcuts, allowed and stated in the demo:
- the server builds the test sets itself to evaluate (centralised evaluation of each client's held-out data);
- the server knows `len(train[k])` to draw the sketch rows;
- crashes come from the seeded schedule, so they are reproducible. M3 adds real process failures on top.

---

## 5. API contract

The authoritative contract is the set of signatures and docstrings in `cover_fl/core.py`, plus the three Flower
entry points below.

- `flower_apps.client_app: flwr.clientapp.ClientApp`
- `flower_apps.make_server_app(cfg: RunConfig, sink: list) -> flwr.serverapp.ServerApp`. The server appends every
  event dict to `sink`.
- `flower_apps.run_flower(cfg, num_cpus_per_client=2, max_parallel=1) -> list[dict]` (the event list). It calls
  `flwr.simulation.run_simulation(server_app=..., client_app=client_app, num_supernodes=5, backend_config=
  {"client_resources": {"num_cpus": num_cpus_per_client, "num_gpus": <0.0 on cpu, 0.2 on cuda>},
  "init_args": {"num_cpus": num_cpus_per_client * max_parallel}})`.
  - **Each call runs the simulation in a fresh child process**: `subprocess.run([sys.executable, "-m",
    "cover_fl.flower_apps", json.dumps(cfg.to_flat()), <events.jsonl>, str(num_cpus_per_client),
    str(max_parallel)], cwd=code/fl, start_new_session=True)`. The `if __name__ == "__main__":` block of `flower_apps.py` runs
    `run_simulation` and writes the events as JSONL; `run_flower` reads them back. A non-zero exit raises
    `RuntimeError`. Reason: a second `run_simulation` in the same Python process kills that process (measured with
    Flower 1.45 + Ray 2.56). The tests call `run_flower` several times. `start_new_session=True` is required:
    when the simulation shuts down it signals its whole process group, which would otherwise kill the caller.
  - `init_args.num_cpus` caps how many client processes (Ray actors) run at once. Each one loads its own GPT-2
    (~1.5 GB RAM). Without the cap, Ray starts one actor per 2 host threads (6 on a 12–16-thread laptop) and runs out
    of memory.

---

## 6. Events (the dashboard interface) — `cover_fl/events.py`

One JSON object per line:
- one `run_start` event: config, the 5 clients' profiles (domain, n_train, tau, lowest layer, availability, crash
  rate), and the base eval;
- then T `round` events, one per round, each with:
  - `lr`;
  - a per-client entry `{cid, status, steps, lowest, report_norm}`, with status one of `ok | crashed | absent |
    skipped | failed`;
  - `reporters_per_block` (12 ints);
  - `theta_norm`;
  - `eval`: `{ce[5], acc[5], xent, worst, weak}`, or `null` on rounds without evaluation;
  - `wall_s`;
- then one `run_end` event: `ok` plus the `summary` row.

The exact rules are in `validate_event`. Every stream must pass `validate_stream(events, T)`.

- `report_norm` is the L2 norm of the client's report `rep` over all its layers, before clipping.
- `theta_norm` is the L2 norm of theta after the round.
- `wall_s` is the wall time of `aggregate_round`.
- `run_id` is any unique string, the same in all events of a run.

Tarun builds against this schema. A new field needs a schema change in `events.py`, made by Jemin.

### 6.1 Influence ledger and cost fields (M6, optional, schema stays `cover-fl/v1`)

Purpose: the demo shows that no client "quietly dominates" the shared model, and what each client costs. All fields
below are **optional**: a stream without them is valid (old streams, and a core that has not implemented M6). If a
field is present it is validated by `validate_event`.

Round level (optional): `down_bytes` (int >= 0): bytes of the broadcast model state (theta, all 12 layers x 3 LoRA-B
matrices) sent to **one** client, as transmitted (float32, 4 bytes per element). The same for every client.

Per entry of `round.clients` (all optional; for a non-reporting client each key, if present, is `null`):

| key | type | meaning |
|---|---|---|
| `up_bytes` | int >= 0 | bytes of the report the client sent: (number of LoRA-B elements in layers `lowest`..11) x (bytes per element as transmitted, 4 for float32). Counts the report the arm aggregates once (`rep` for FedNova/COVER, `raw` for FedAvg-n); the other array is a simulation diagnostic, not counted |
| `train_s` | float >= 0, finite | wall seconds of the client's local training (`client_fit`), measured on the client |
| `influence` | object or `null` | `{"weight": w_k, "clip": c_k, "share": s_k}`; `null` for non-reporting clients |

Definitions. Let `R_l` be the reporters of block (layer) `l`, `B_k` the blocks client `k` reported, and `rep_{k,l}` its
report of block `l` (the 3 LoRA-B tensors concatenated; for FedAvg-n the raw delta, since that arm aggregates raw
deltas).

- **Block weight** `w_{k,l}`: the weight `server_round` actually uses for `k` in block `l`: `pi_k / pi(R_l)` for
  FedNova-clip and COVER-clip (`pi(R) = sum_{j in R} pi_j`), `n_k / n(R_l)` for FedAvg-n (`n` = `FL.N_FRAC`, so the
  world's `n_train`). Clients that did not report block `l` are not in `R_l`.
- **Block clip factor** `c_{k,l}` in (0, 1]: the factor by which the arm's clipping (`FL.clip_reports`, kappa x median
  block norm) multiplied `rep_{k,l}`; exactly 1.0 for arms without clipping (FedAvg-n) and for reports that were not capped.
- **Contribution** `C_k` = the concatenation over `l in B_k` of `w_{k,l} * c_{k,l} * rep_{k,l}`, i.e. what `k` adds to
  the aggregated delta before the server step (heavy ball, trust region, `eta_s`). The common factor `-lr * tau_eff` of
  the non-naive arms is irrelevant to shares and may be omitted. `Delta = sum_k C_k` (over all reporters, all blocks).
- Reported values:
  - `weight` = mean over `l in B_k` of `w_{k,l}`;
  - `clip` = min over `l in B_k` of `c_{k,l}` (the strongest cut it suffered; 1.0 when no block was clipped);
  - `share` `s_k = <C_k, Delta> / ||Delta||^2`. The shares of the reporting clients sum to 1 exactly (up to float
    error) whenever `||Delta|| > 0`. If `Delta = 0` (nobody reported, or exact cancellation) every `share` is `null`
    (`weight` and `clip` are still given for the reporters). A share can be negative: a client pushing against the
    aggregate.

Validation: `influence` is present on all 5 client entries of a round or on none; finite numbers; `weight` in [0, 1];
`clip` in (0, 1]; shares all `null` or all numbers with `|sum - 1| <= 1e-4` over the reporters; `up_bytes` an int >= 0;
`train_s` finite >= 0; `down_bytes` an int >= 0. Tests: `tests/test_m6_audit.py`.

---

## 7. Flower layer (M2) — `cover_fl/flower_apps.py`

Flower **1.45.0**, Message API (`flwr.app`, `flwr.clientapp`, `flwr.serverapp`). **Do not** use the legacy
`NumPyClient` / `start_client` / `fl.server.strategy.FedAvg` API, and do not use a built-in Strategy. Our server loop
is custom: the server sends each client a different job, so the implementation needs `ServerApp` with `@app.main()`
and `grid.send_and_receive`.

Message protocol (all arrays go in `ArrayRecord(numpy_ndarrays=[...])`; scalars go in `ConfigRecord`):

| Step | Server → client (`message_type`) | Content | Client → server |
|---|---|---|---|
| hello | `MessageType.QUERY` to every node | `{"q": ConfigRecord}` | `{"info": ConfigRecord({"cid": partition-id})}`. The server maps cid ↔ node id with `reply.metadata.src_node_id` |
| sketch | `MessageType.TRAIN` to each cid | `"cfg"`: `ConfigRecord(cfg.to_flat())`, `"job"`: `{task: "sketch", k, lowest}`, `"idx"`: ArrayRecord | `"g"`: ArrayRecord of the gradients (layers lowest..11, 3 each), `"meta"`: `{k, lowest}` |
| round t | `MessageType.TRAIN` to each planned cid | `"cfg"`, `"job"`: `{task: "fit", k, t, steps, lowest, lr}`, `"theta"`, `"A"` | `"rep"`, `"raw"`: ArrayRecords, `"meta"`: `{k, t, steps, lowest}` |

Client handler:
1. Build `cfg = RunConfig.from_flat(dict(msg.content["cfg"]))`.
2. Take `k = context.node_config["partition-id"]` and assert it equals `job["k"]`.
3. Call `core.prepare(cfg)` and `core.make_fed(cfg)` (both cached per process).
4. Run `core.client_sketch` or `core.client_fit`.
5. Reply with `Message(RecordDict({...}), reply_to=msg)`.
6. Call `torch.set_num_threads(int(os.environ.get("COVER_FL_THREADS", "2")))` at the start of each handler.
7. M3: when `(t, k)` is in `cfg.fail`, raise `RuntimeError` before training. Flower turns the exception into an error
   reply.

Server main:
1. Wait until `len(grid.get_node_ids()) == 5`. Poll every 0.5 s and fail after 300 s: in simulation the nodes
   register a moment after the ServerApp starts, so the first call returns an empty list.
2. hello.
3. `prepare` and `make_fed`, then `ServerLogic(cfg, fed, engine="flower")`.
4. Sketch round, then `finish_sketch`, then `begin()`.
5. For each t:
   1. `plan_round`;
   2. send to the planned clients (send nothing when the plan is empty);
   3. collect the replies, putting `reply.has_error()` and missing replies into `failed`;
      (deployment mode with a round timeout: liveness check, per-client wait and rejoin, see section 10);
   4. `aggregate_round`.
6. `end()`.
7. Extend `sink` with `server.events`.

`flower_apps.py` must not contain aggregation, allocation, RNG or sketch math. The test greps for it.

---

## 8. CLI and comparison

- `python -m cover_fl.run --engine {inprocess,flower} --world X --arm COVER-clip --seed 100 --T 40 --eval-every 5
  --profile full --device cuda [--eta-s 1.0 --beta 0.5] [--lr0 0.2 --decay 20] [--fail "3:4,7:1"] --out run.jsonl`
  - It writes the event stream (one JSON per line), prints a one-line summary, and exits 0 when `run_end.ok`.
  - `--eta-s` and `--beta` default to `resolve_hp(world, arm)`.
- `python -m cover_fl.compare --engine ... --world X --arms FedAvg-n COVER-clip --seeds 100 101 --T 40
  --eval-every 5 --profile full --device cuda --out DIR`. It writes:
  - `DIR/runs/{world}_{arm}_s{seed}.jsonl`;
  - `DIR/summary.json` = `{"world", "baseline": arms[0], "rows": [{arm, seed, xent, worst, weak, mixt}],
    "paired": {arm: {"mean_delta_xent", "n", "wins"}}}`, where delta = arm − baseline per seed (negative is better)
    and wins = number of seeds with delta < 0;
  - `DIR/compare.png`: mean held-out CE vs round per arm (matplotlib, Agg backend).

---

## 9. Milestones (one issue, one branch, one PR each)

| Issue | Delivers | Done when |
|---|---|---|
| **M1 core** | `core.py` bodies | `pytest tests/test_m1_core.py` green |
| **M2 Flower** (Jemin, done) | `flower_apps.py`, `run.py` | `test_m2_flower.py` green once M1 is in |
| **M3 robustness + demo** | failure injection (`cfg.fail`) in `core.py` (the Flower side is done), `compare.py` | all three test files green; plus a `full`-profile GPU run of `compare` (X, FedAvg-n vs COVER-clip, 1 seed, T=40) attached to the PR (summary.json + png) |
| **M4 final method** | the arm chosen by the LM7 campaign (COVER+DC / +DQ / PP2) through the same path | opens after LM7; tests will be added by Jemin |
| **M6 influence ledger** (Surabhi) | `core.py` `aggregate_round` / `client_fit` / `plan_round` emit the section 6.1 fields (`influence`, `up_bytes`, `train_s`, `down_bytes`); no change to the numbers | `pytest tests/test_m6_audit.py` all pass (not skip), and M1 still green |

---

## 10. Mistakes we expect, and how to avoid them

- **Re-writing the aggregation "cleanly".** Don't. Call `DC.server_round`. Any reordering breaks the 1e-6 test.
- **Using Flower's FedAvg strategy for the "naive" arm.** Don't. FedAvg-n is our arm `"FedAvg-n"` (n-weighted mean of
  the raw deltas, crashed clients dropped), run through the same `server_round`.
- **Drawing the schedule per client, or in a different order.** The schedule is drawn once on the server with the
  exact calls in §4.1.
- **Seeding the client RNG differently.** It must be `np.random.default_rng([seed, t, k, 7])`, created fresh for
  each job.
- **Forgetting `prepare(cfg)` in the client process.** The client then runs the full profile while the server runs
  tiny, and the test fails with a different step count or CE.
- **Sending tensors.** Send float32 numpy arrays through `pack_blocks` / `unpack_blocks`.
- **Iterating `results` in arrival order.** Sort by k.
- **Momentum when nobody reported.** No step; see invariant 7.
- **Failing silently.** On an error reply, put the client in `failed`. Never drop it without recording it.
- **Asking for nodes too early.** `grid.get_node_ids()` is empty right after start; poll until all 5 are there (§7).
- **`run_simulation` deprecation warning.** Flower 1.45 prints that `run_simulation` is deprecated in favour of
  `flwr run`. Ignore it: it works in 1.45 (pinned), and the tests and the demo use it.
- **GPU memory on the demo box.** In simulation all 5 clients may share one GPU. Use `num_gpus` 0.2 per client
  (5 actors), or `num_cpus_per_client` so that only 1–2 actors run at once.

---

## 10. Deployment mode (M5b) — `cover_fl/deploy.py`, `flwr_app/`

Same `ServerApp` / `ClientApp` as section 7, run by a SuperLink and 5 SuperNodes (separate processes or containers)
instead of `run_simulation`. Protected; the compose files in `code/fl/docker/` are not.

| Need | Where |
|---|---|
| server entry point | `cover_fl.deploy:server_app` (module-level `ServerApp`; builds the `RunConfig` from the Flower run config and calls `make_server_app`) |
| client entry point | `cover_fl.deploy:client_app` (the object `flower_apps.client_app`) |
| Flower app | `flwr_app/pyproject.toml` (shim package `cover_app`; components point at `cover_fl.deploy`). `cover_fl` itself must be importable in **every** container: `PYTHONPATH=/workspace/code/fl`. It must not be copied into the app, because Flower unpacks the app elsewhere and `profiles.py` needs `../../lm` |
| connection | `flwr_app/flwr-config.toml` -> copy to `$FLWR_HOME/config.toml` (`~/.flwr/config.toml`) in the container that runs `flwr run`; connection `local-deployment` = `server:8000` |
| run configuration | `flwr run flwr_app local-deployment --run-config 'world="X" arm="FedAvg-n" seed=100 T=12 eval_every=3 profile="demo"'`; strings need the quotes; keys = the `RunConfig` fields (defaults in the pyproject; `eta_s=-1`/`beta=-1` = `resolve_hp`) |
| partition | `flower-supernode --node-config "partition-id=<k> num-partitions=5"`, one SuperNode per client k |
| events | the server process writes the section 6 stream as JSONL to `$COVER_FL_EVENTS` (default `/events/events.jsonl`), truncated at run start, appended and flushed after `run_start` and after every round. Clients write nothing; only the server needs the events volume |
| dropout | `$COVER_FL_ROUND_TIMEOUT` seconds (compose default 20): a planned client with no reply by then is `failed` for the round (invariant 6). Unset (simulation, tests) = wait for all, static `node_of`, as in section 7. When set, `flower_apps._Roster` adds (messages only, no math): (1) each round starts with the SuperLink's online nodes (`grid.get_nodes()`), new node ids are asked hello and partition k is served by its newest online node, so a restarted SuperNode (new node id in Flower 1.45) is used again from the next round it is planned; (2) a planned client whose node is not online is `failed` at once; (3) a client with no reply within `max(timeout, 4 x steps x its last seconds-per-step)` (late replies count; before the first fit round `max(timeout, 2 x its sketch-round time)`), or whose node goes offline while the round waits, is `failed` and marked silent: later rounds mark it `failed` without sending or waiting until it answers again (late reply or hello probe) or rejoins on a new node. The event status and the numbers are those of `cfg.fail` with the same (t, k) pairs (tests/test_m5_dropout.py, docker/dropout_check.py) |

Flower 1.45 notes: one HTTP port (8000) for all SuperLink APIs; start the SuperLink with
`--insecure --disable-runtime-dependency-installation --host 0.0.0.0` and each SuperNode with
`--insecure --superlink server:8000`. `flwr run` rewrites the app's `pyproject.toml` if it still has
`[tool.flwr.federations]`, so keep connections in `flwr-config.toml` only.
