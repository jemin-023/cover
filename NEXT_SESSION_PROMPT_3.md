# Next session: run COVER through Flower (written 2026-10-25)

**Prompt to paste:** "Read NEXT_SESSION_PROMPT_3.md in /home/Jemin/Projects/iitb and do it. Read SUBMISSION.md §2,
§5.8–5.10 and Appendix A first."

## Why
The problem statement names HF PEFT + Flower as the starter stack. Every GPT-2 result so far ran in plain PyTorch
(`code/lm/fedlora.py`); the Flower wiring in SUBMISSION Appendix A and `03_design/algorithm_spec.md` §4 was written
but **never run**. Judges may check. The goal is a working Flower app that runs the same experiment and gives the
same numbers. No new science.

## Definition of done
1. `code/flower/` is a Flower app that trains GPT-2 small with FFA-LoRA over 5 Flower nodes (one per client). Its
   arms are `COVER-clip` and `FedNova-clip`, with the same budgets, availability, mid-round crashes, FedNova
   normalisation, report clipping and heavy-ball server as `fedlora.run`.
2. **Equivalence test (the acceptance criterion).** World X, seed 70, reach-only sketch, T = 40, local lr 0.2/(1+t/20)
   reproduces the plain-PyTorch runs already on disk, within ±0.01 nats/token on F_π:

   | arm | (η_s, β) | F_π target | per-client CE target | weak-client steps |
   |---|---|---|---|---|
   | COVER-clip | (1.0, 0.5) | **2.827** | [3.570, 3.737, 2.315, 1.884, 2.628] | [47, 24] |
   | FedNova-clip | (0.3, 0.5) | **2.987** | [3.542, 3.734, 2.303, 2.373, 2.983] | [67, 32] |

   Source: `code/results/lm/lm2s_wL0.jsonl` (laptop RTX 4050, bf16 autocast, torch.compile on, `--sketch reach`).
   Seed 71 is in the same file if a second check is wanted. The per-client step totals (`steps` field) must match
   exactly, since they prove the availability/crash/allocation schedule is identical. If the Flower run must use other
   numerics (e.g. compile off), first regenerate the plain target with those settings:
   `.venv-lm/bin/python code/lm/fedlora.py run --stage eval --tune_tag lm2t --tag flowref --seeds 70 --worlds X --arms FedNova-clip COVER-clip --sketch reach --node L`
   (set `FEDLORA_COMPILE=0` to match).
3. **Dropout demo.** A log or short table showing a node that is absent for a round, and a node that crashes
   mid-round but still reports its partial work (`steps_run` < allocated), both handled by the strategy.
4. **Write-up:** SUBMISSION Appendix A changes "Flower wiring NOT run" to what ran and the equivalence result; one row in
   §6 claims; README status line; a WORKLOG entry (newest first). Commit and push to origin main as jemin-023, with
   plain commit messages and no `Co-Authored-By` / `Claude-Session` lines.

## What to reuse (do not rewrite the ML)
`code/lm/fedlora.py`, imported as a module:
- `Fed` (model, adapters, `set_sketch(train, rng, reach=True)`, `local(theta, data, steps, lowest, lr, rng, ckpt)`,
  `evaluate(theta, test)`, `zeros()`);
- `make_world(pools, rho, seed)`, `load_pools()` (data in `code/lm/data/*.npy`), `alloc(arm, k, t, U)`,
  `clip_reports(ys)`;
- constants `K, L, TAU, LOWEST, AVAIL, MIDDROP, PI, WORLDS`.

**`fedlora.run()` is the reference loop.** Port it into the strategy line by line, keeping every RNG identical:
- `present`, `drop`, `frac` from `default_rng(seed)`;
- `U` from `default_rng([seed, 3])`;
- the local minibatch rng `default_rng([seed, t, k, 7])`;
- the sketch rng `default_rng([seed, 2])`;
- the eval schedule (rounds 10, 20 and the last four marks), with F_π = the mean of the last 4 evals.

## Architecture
- `code/flower/pyproject.toml`: the Flower app config (serverapp / clientapp components). Run-config: `world`,
  `seed`, `arm`, `num-rounds` 40, `lr0` 0.2, `decay` 20, `eta-s`, `beta`. Pin the flwr version that works.
- `client_app.py`, train handler:
  - read `{partition_id → client k, lowest_layer, local_steps, lr, round, seed}` from the message's config;
  - load θ (B blocks) and the frozen A matrices from the ArrayRecord;
  - run `Fed.local` on its own client's training split (`make_world(...)[0][k]`, computed deterministically on the
    node);
  - reply with an ArrayRecord of FedNova reports y for the trained blocks only (keys `l{layer}_{j}`) and a
    MetricRecord `{steps_run, lowest_layer}` (numeric values only; strings would need a ConfigRecord).
- `server_app.py` + `strategy.py` (a COVER strategy):
  - state: θ and the heavy-ball buffers;
  - per round: the availability/crash schedule and `alloc()` exactly as in `run()`, then one message per present node;
  - aggregation per block: FedNova-uniform mean over reporters (`clip_reports` for `-clip` arms), then
    `buf = β·buf − lr·τ_eff·ȳ; θ += η_s·buf`;
  - evaluation: server-side `Fed.evaluate` on the per-client held-out test sets (a simulation convenience; say so,
    since a real deployment would use client-side evaluate messages). Log one jsonl row per run in the same schema as
    `fedlora.run` to `code/results/flower/`.
- **Crashes in simulation.** The server already knows the crash schedule, so it sends the truncated step count. That
  reproduces LM2 exactly. Say so in the write-up: a real device would stop early and report `steps_run`. Error replies
  (`Message.has_error()`) and timeouts are treated as absent.
- **Sketch (A).** The server computes it once with `Fed.set_sketch(train, default_rng([seed, 2]), reach=True)` before
  round 1. That is a simulation convenience: it needs the clients' data (in deployment: a public batch, or a round-0
  report). A is identical for every node, so send it with θ (≈ 1.8 MB fp32).

## Engine choice (check first)
- `.venv-lm` is **Python 3.14**. Flower's Ray-based simulation engine may have no wheels for it.
  - **Option A (preferred):** the Deployment Engine on localhost, with no Ray: one SuperLink plus 5 SuperNodes, each
    with `--node-config partition-id=k`, then `flwr run` against that federation. Closer to a real deployment, too.
  - **Option B:** a separate venv with Python 3.12 for `flwr[simulation]`.
  - Confirm commands and flags with `flwr --help`, `flower-superlink --help` and `flower-supernode --help` on the
    installed version. The API names in `01_research/G_tooling_flower_peft.md` (Message API, v1.41 docs: `ServerApp`,
    `ClientApp`, `Grid`, `ArrayRecord`, `ConfigRecord`, `MetricRecord`, `Strategy.configure_train/aggregate_train`) were
    never run; verify them against the installed docs.
- **GPU (laptop RTX 4050, 6 GB).** Five node processes each holding GPT-2 is about 2.5–3 GB; one training step adds up
  to about 1.5 GB. Serialise training with a file lock (`fcntl.flock`) in the train handler so only one node trains at
  a time. Or load the model on the GPU only inside the lock.
- Optional: Kaggle 2×T4 (see the memory note on the Pinggy tunnel and `code/lm/pinggy_renew.sh`). Use the laptop
  first: the targets above are laptop numbers.

## Known pitfalls (from today)
- torch.compile recompiles per `requires_grad` pattern; on torch 2.11 (Kaggle) set `FEDLORA_COMPILE=0`. Match the
  target run's settings or regenerate the target (above).
- A laptop fedlora run once stalled silently (100 % CPU, 0 % GPU). Wrap long runs in a watchdog, as on 2026-10-25.
- PEFT `target_modules=["c_attn","c_proj"]` matches attn.c_proj and mlp.c_proj: 3 B matrices per layer, 36 in total.
- Keep message keys numeric/stable. Check the gRPC message-size limit if you send A every round (≈ 3 MB is fine).

## Budget
About 2–3 h of coding and debugging. One 40-round run is about 4–8 min on the laptop. Equivalence (2 runs) plus the
dropout demo is under 30 min of GPU. No pre-registration is needed: this makes no new performance claim. Any new
claim would need fresh seeds 80+ and a pre-registration committed before launch.
