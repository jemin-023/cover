# TODOS (short list; the long-range plan is NEXT_STEPS.md, current state is HANDOFF.md)

## 0. Flower implementation: our part  [open, added 2026-11-26]

Split: Surabhi does GitHub issues M1 (`core.py`) and M3 (failures in core + `compare.py` + full-profile GPU demo). The
Flower runtime M2 (`code/fl/cover_fl/flower_apps.py`, `run.py`) and all tests/spec are ours. Spec: `code/fl/SPEC.md`.
- **CI probe result (read 2026-11-27): flower-tests and guard both PASS** against the throwaway core, so M2 works on CI and the laptop crashes were memory-cap kills. PR #1 closed and `ci-probe` deleted 2026-11-27. Original note: it runs all three test files against a throwaway core
  (copy kept only in the session scratchpad). If M1 is green and M2/M3 are red, the Flower runtime needs fixing (below).
  Then close PR #1 and delete the branch.
- **Make the Flower runtime reliable** (M2). Validated on the laptop: one Flower run reproduced the in-process numbers.
  But repeated runs died: SIGTERM to the parent, child exit -6/137. Most likely cause: the memguard scope hit its cap
  (4 GPT-2 copies; the laptop OOM warnings at the same time). Already applied: each run in a child process
  (`start_new_session=True`), the node-registration wait, and `max_parallel=1` (caps Ray actors). Debug on CI or d1,
  NOT on the laptop.
- **Re-verify M2/M3 tests** once Surabhi's M1 lands (`cd code/fl && pytest tests/`).
- **Review and merge her PRs** (squash; only Jemin merges). Check the CI guard is green: no test or protected file
  changed.
- **M4** after LM7 picks the final arm: write `tests/test_m4_final.py` + a SPEC section (DC state on the server; clients
  return z, s2 via `fedlora_dc.local_ref`; PP2 deployment), then open M4 for her.
- Event schema `code/fl/cover_fl/events.py` is the dashboard contract: tell Tarun.

## 1. ~~Build the batched PyTorch LLM engine~~ — CLOSED 2026-11-27: built, no T4 speed-up, failed fp16 equivalence, removed (WORKLOG). Kept below for history.

**Why.** A plain `fedlora.py` run (one run at a time, BATCH = 8 x 128 tokens) uses only ~2.4 GB, so most of a 16 GB T4 (or
the laptop's 6 GB) sits idle. Running R independent runs in lockstep on the same GPU uses that memory without changing the
experiment (per-run batch size and dynamics stay identical). Measured on the A400: batched-LoRA wrapper 1.9x per step, 2.6x
with a hand-written forward + torch.compile. Projection (NOT yet measured on a T4): 2xT4 ~50-56 runs/h vs ~21 today, so ~500
runs take ~9-10 h instead of ~23. Two plain `fedlora.py` workers on one T4 are slower than one, so this is not a launcher trick.

**Hard constraint.** Do NOT enlarge the per-run batch to fill VRAM: BATCH = 8 is part of the preregistered setup
(`fedlora.py` md5 e5e4be071253ae2d732dcbc2b375e8f0), and a bigger batch changes gradient noise and the COVER-vs-FedNova
comparison. The engine batches independent runs (different seeds/arms), not more data per run.

**Design** (from WORKLOG 2026-11-23 part 2, checkpoint-1 report):
- `BLoRA` wrappers around Linear/Conv1D selected by module-name pattern (GPT-2 `c_attn`/`c_proj`; Llama/Qwen
  `q,k,v,o,gate,up,down_proj`), so it is model-agnostic.
- Inputs batched as 8R sequences through the shared frozen weights (frozen weights cast to bf16/fp16 once).
- Per-run cross-entropy through `get_output_embeddings()` under checkpoint (no stored logits; the LM head is 28 % of a step).
- Host-replayed RNG so the engine can be compared step by step with `fedlora.py`.
- Lockstep per (round, client); one process per GPU.
- torch.compile only on the fixed-shape step, with an eager fallback (`FEDLORA_COMPILE=0`; Kaggle torch breaks compile).
- fp16 on T4 with fixed loss scale 1024 plus an overflow check; bf16 on A400 / RTX 4050.

**Steps.**
1. A <= 30-min Kaggle T4 profile first (the T4 speed-up is extrapolated, not measured).
2. Build the wrapper + engine; at B = 0 it must equal HF exactly.
3. Equivalence: fp32 per-round vs `fedlora.py` at T = 3; statistical over 10 seeds for fp16/bf16.
4. Port COVER+DC (k0.4), COVER-dq, COVER+DC+DQ and PP2 from the small-net spec.
5. Only then use it for the confirmatory GPT-2 campaign (worlds X/H/S1 x arms x ~25-30 paired seeds, ~500 runs); new
   preregistration committed and pushed before running; `fedlora.py` stays as the reference.

**Facts gathered 2026-11-23 for this.** Laptop RTX 4050 does one arm in ~215-250 s (bf16, compile), about 2x faster than d1's
A400 (~490 s). The laptop `.venv-lm` is a clone of d1's `pip freeze`. `kaggle` CLI works (`uv tool install --with six kaggle`);
kernel template in `code/lm/kaggle_lm4/`; dataset `jeminm/iitb-lm-code` holds the frozen `fedlora.py`, data and `lm2t_*` files.
Scripts for the older measurements are on d1 (`~/prof_fedlora.py`, `~/bench_batched.py`, `~/bench_hf.py`).

## 2. Test the theorems on GPT-2, not only the end result  [open, added 2026-11-23]

**Why.** LM3/LM4/LM5 only test the headline outcome (COVER-clip vs FedNova-clip). They do not test the mechanisms. Lean checks
the algebra from the stated hypotheses, not that GPT-2 satisfies them. What exists on GPT-2 is exploratory (1-3 seeds):
Thm 7.1s's separability premise FAILS (D2: top-layer offsets predict 83-92 % of lower-layer offsets within a domain, about
0 for an unseen domain; `code/results/lm/separability.txt`), and T1's quantitative formula is not validated (curvature
lr*h*s = 2-55, quadratic model's phi prediction fails; `code/results/lm/curvature_X_seed100.*`). COVER+DC, the drift-aware
memory, COVER+DQ and PP2 have never been run on GPT-2; on M0 / the small net the results were mixed (small-net prereg failed,
DQ passed R1 and failed R2/R3). Until these checks are done, present the coverage mechanism as empirical, not proved on GPT-2.

**Checks (preregister each before running, fresh seeds from the registry in HANDOFF section 3, Lean-label any new derivation):**
1. **Tilt check (Thm T1).** Measure each client's effective weight in the final model (per curvature direction, or via
   per-client influence on the update) and compare with T1's prediction, in worlds X, H, S1, over several seeds. Pass/fail
   bound fixed beforehand; report where the common-curvature assumption breaks.
2. **Floor check (Thm 7.1s / 7.1').** Measure offsets of clients trained at different depths and compare the information
   leaked about the weak clients with the floor, within and across domains (extends `code/lm/separability.py` to more
   seeds, worlds and the trained model, not only the start point).
3. **Run the later methods on GPT-2:** COVER+DC (NEXT_STEPS item 6, sketch in `02_math/08` section 5), the drift-aware memory
   (k0.4), COVER+DQ, COVER+DC+DQ and PP2 in X/H/S1. `fedlora.py` is frozen for the preregistered LM3-LM5 runs, so this goes
   in `fedlora_fast.py` (item 1) or a new file. Compare with COVER-clip using paired seeds, as in LM3.

**Order.** After item 1 (engine) for check 3; checks 1-2 can start on d1's A400 or the laptop once the LM3-LM5 queues finish
(the GPU is shared: pause `lmq` / `lmL` first).
