# TODOS (short list; the long-range plan is NEXT_STEPS.md, current state is HANDOFF.md)

## Next session (from 2026-11-27), in priority order
1. **Fix the trust-region warm-up (LM8 FAILED P1, 2026-11-27; Jemin will do it later).** LM8 X/H: P2/P3 pass, P1-X/P1-H fail
   (tr2 D1 X 168, H 159; WORKLOG 2026-11-27 night). Cause: no reference at round 0 (f_0 = 1) and capped norms re-enter
   the 5-entry history, so the reference ratchets during warm-up. Candidate: non-ratcheting reference (store min(‖u‖, ρ))
   + a round-0 reference (`-wu5` or a cap from round-0 report norms). Dev on used seeds (H 159, X 168, X 148), Lean the
   new cap lemmas, then prereg LM9 (seeds 170-189). S1 of LM8 still running on d1 (tmux lm8s1, ETA ~04:40 28 Nov):
   fetch and rerun `analyze_lm8.py` (secondary only). M4 waits for this fix.
   **2026-11-28:** candidate `-rtr2[-r0]` implemented + Lean (`Audit/RobustTR.lean`); dev kernel `jeminm/iitb-lm9dev`
   running (HANDOFF top); draft `prereg_lm9.md`. Next: fetch lm9dev, fill the draft, decide arm, write analyze_lm9.py, freeze.
   **2026-11-28 ~20:00:** lm9dev done; rule picked COVER-rtr2-r0-clip; P4 worlds X + L (Q secondary); prereg FROZEN ea85741;
   `analyze_lm9.py` written. **Kaggle `jeminm/iitb-lm9` (X, H; 160 runs) pushed 19:49 IST, ETA ~05:00-05:30 IST 29 Nov.**
   Fetch: `mkdir -p <new empty dir> && kaggle kernels output jeminm/iitb-lm9 -p <dir>`, copy `lm9_wk*.jsonl` to
   `code/results/lm/`. Also running: `pandeyysurabhi/iitb-lm9ql` (L, Q; fetch with `kaggle-surabhi`; ~9 h after it leaves
   the queue; copy `lm9_ws*.jsonl`) and S1 on d1 (tmux `lm9s1`, ~08:30 IST 29 Nov; fetch in HANDOFF top). Then `.venv-lm/bin/python code/lm/analyze_lm9.py`.
2. **M4 for Surabhi:** issue #4 UNBLOCKED 2026-11-28 (body rewritten: target COVER-rtr2-r0-clip, fallback COVER-clip, PP2 as
   `RunConfig.pp2`, DC dropped, capped DQ out of scope since it needs z/s2). Next: Jemin writes `code/fl/tests/test_m4_final.py`
   (checklist in the issue body) plus the SPEC M4 section; TUNED_HP gets (X/H/S1, COVER-rtr2-r0-clip) = (1.0, 0.5).
3. **Scale check:** COVER-tr2 on TinyLlama 1.1B or Qwen 0.5B (PEFT), few seeds, exploratory. Use the teammate's Kaggle
   (~60 h; their kaggle.json goes in `~/.kaggle/teammate.json`, never the repo; use KAGGLE_CONFIG_DIR).
   **2026-11-28: built and RUNNING** (TinyLlama-1.1B-Chat, X, COVER-clip / FedNova-clip / COVER-rtr2-r0-clip / FedAvg-n, seeds 100-102,
   T=40, after an in-kernel local-lr pilot because GPT-2's lr0 = 0.2 diverges). Kernel `pandeyysurabhi/iitb-lm-scale`, expected
   finish ~06:45 IST 28 Nov; fetch: `kaggle-surabhi kernels output pandeyysurabhi/iitb-lm-scale -p <empty dir>`, copy
   `scale*.jsonl` to `code/results/lm/` (HANDOFF top). Next: fetch, write a paired summary (F_pi, worst, weak), WORKLOG, decide
   whether a preregistered TinyLlama campaign (untuned server HP is the main caveat) is worth GPU time before the venue.
4. **Mechanism tests on GPT-2** (item 2 below): coverage floor and tilt, as the theorems predict.
5. **Midway 1-page report** (due 1 Dec): DRAFTED 2026-11-28 in `updates/2026-12-01_midway_report.md`; fill the [LM9]
   slot on 30 Nov, render to PDF, Team Leader submits on Techfest.
5a. **[from PS audit, P0] COVER vs naive FedAvg, preregistered** on GPT-2 (worlds X, H, S1, Q, L; paired seeds; FedNova
   as second baseline). The PS stretch goal says "naive averaging"; our preregistered campaigns are vs FedNova only.
   See `00_problem/PS_COVERAGE_AUDIT.md` Part 3.
5b. **[from PS audit, P0] Influence metric for "quietly dominate":** per-client effective weight on GPT-2 (world Q/QX,
   FedAvg vs COVER, vs 0.20 target) + a per-client influence field in `code/fl/cover_fl/events.py` for the dashboard.
6. ~~CI guard false positive~~ DONE (checked 2026-11-28: `flower.yml` already diffs `"$BASE"..."$HEAD_SHA"`).
7. **Restructure (audit `audit/STRUCTURE_AUDIT_2026-11-27.md`, top-10 actions):** one owner module per algorithm (DQ has 5
   copies, DC 4), a results index (tag → prereg, commit, device, precision), shared stats helper, delete dead scripts.
   Later: the `cover/` framework package (M6).
8. Optional: reduce COVER's +0.02 cost vs FedNova when devices are alike (H/S1).
9. Housekeeping: untracked `lm_queue_done_laptop/` and `code/results/lm/prereg_lm7_draft.md` (superseded) can be deleted after a check.
   The M3 squash commit d3e951f has a wrong Co-authored-by (Surabhi twice; should name Jemin); leave it.
10. **Co-authored merges:** when merging a PR both worked on (e.g. Docker #7–#9, where Jemin applies the protected-file diffs),
    the squash message must carry BOTH trailers, each with an email tied to the person's GitHub account:
    `Co-authored-by: Jemin Morabiya <jeminmorabiyawork@gmail.com>` and `Co-authored-by: Surabhi Pandey <surabhipandey0803@gmail.com>`
    (gives both the Pair Extraordinaire badge).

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
