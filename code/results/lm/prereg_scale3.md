# Prereg SCALE3: COVER on TinyLlama-1.1B, powered follow-up of SCALE2 (written 2026-12-10, before any SCALE3 seed ran)

**Status: FROZEN 2026-12-10, before any SCALE3 seed ran** (the user approved the 3-account launch). Kernel `code/lm/kaggle_scale3/kernel.py` md5 1e23cd60aee91ee2cdabcc4df613db9b, analyser `code/lm/analyze_scale3.py` md5 18d95ff1e6afcdff2a01b584124e3557, push script md5 026e9a09d75b6a5a0613c9bff2b83b4e.

**Why.** SCALE2 (`prereg_scale2.md`, seeds 210-215, `scale2_analysis.txt`) failed all three primary rules:
- n = 6 needed 6/6 wins;
- COVER won 5/6 against both baselines, but seed 210 diverged on the plain iterate (F 3.69 vs base 2.34);
- FedAvg-n diverged on seed 214.

Its secondary PP2 (deployed-model) rows ranked COVER first (mean F 2.285 vs FedNova-clip 2.370 and FedAvg-n 3.044). PP2 is
the model COVER deploys on GPT-2 (COVER+DC+PA framing). SCALE3 tests the deployed model on fresh seeds with enough
seeds that one loss does not decide the result. It keeps the plain-iterate stability rule as a primary rule, so a repeat
of seed 210's divergence still fails SCALE3. **SCALE2's secondary result motivated choosing PP2 as the primary metric;
fresh seeds test it.**

**Setup (fixed, identical to SCALE2 except seeds and accounts).**
- Code: `fedlora_scale.py` md5 fb73d2d2, `fedlora.py` e5e4be07, `fedlora_dc.py` 58f75c32, `dc_arms.py` 047ac69c (asserted by the
  kernel).
- Model and training: TinyLlama-1.1B-Chat-v1.0, PEFT LoRA r = 8 on q, k, v, o, FFA-LoRA, world X, fp32 (`--no_amp`),
  lr0 0.002, T = 30.
- Server steps are GPT-2's X picks, untuned on TinyLlama: COVER-rtr2-r0-clip (1.0, 0.5), FedNova-clip (0.3, 0.5),
  FedAvg-n (1.0, 0.0).
- Every run writes a plain row and a `+PP2` row from the same trajectory.
- **Fresh seeds 271-280** (main's registry: used through 270, next fresh 271).
- Hardware: 3 kernels, each on 2x T4 (Kaggle accounts pandeyysurabhi, alibabawan, iiitpune):
  - pandeyysurabhi: GPU0 271-272, GPU1 273-274;
  - alibabawan: GPU0 275-276, GPU1 277-278;
  - iiitpune: GPU0 279, GPU1 280.
  - Seed-outer order, so finished triples accumulate. A run is not started if it cannot finish before the 12 h limit.
- 30 runs, about 57 min each (SCALE2: 3380-3430 s), about 28.5 T4-h in total, about 5.7 h wall per kernel.

**Metric.** F = `xent` (π-weighted test CE) at T. PP2 rows (`arm+PP2`) give F_PP2. Plain rows give F_plain. Paired by seed.

**Primary rules** (one-sided exact Wilcoxon signed-rank, Holm over T-A and T-B, α 0.05):
- **T-A**: d = F_PP2(COVER-rtr2-r0-clip) − F_PP2(FedAvg-n) < 0.
- **T-B**: d = F_PP2(COVER-rtr2-r0-clip) − F_PP2(FedNova-clip) < 0.
- **T-C (stability, as SCALE2 S-C)**: every COVER-rtr2-r0-clip run finishes finite, with plain F below its base F.
- **Power at n = 10**:
  - With 10/10 wins, the exact one-sided p is 1/1024. With 9/10 and the loss at the smallest |d| rank, p is 2/1024.
  - Holm over 2 needs p ≤ 0.025 for the smaller p, and the larger must reach ≤ 0.05.
  - So one small loss can still pass. A large loss fails.
- A run that is non-finite counts as F = 10 (it loses its pair).
- Seeds missing because of the time limit or a crash are dropped pairwise and reported. A rule with n < 8 complete pairs
  counts as FAIL. No reruns on new seeds.

**Secondary (no claim on failure).**
- Plain-iterate comparisons (SCALE2's S-A/S-B on these seeds).
- Worst-client CE.
- Clients below base.
- D1 marks: an eval mark above base, per arm.
- FedAvg-n divergence count.

**Not claimed.** One model, one world, untuned server steps and local lr0 shared by all arms. The result says whether
COVER's deployed model keeps its GPT-2 ranking on a second, larger model under GPT-2's settings. It says nothing about
tuned TinyLlama baselines.

**Analysis.** `code/lm/analyze_scale3.py`, written with this prereg before any SCALE3 row exists. Rows go to
`code/results/lm/scale3/`.

**Derivations.** None claimed. The exact Wilcoxon p-values (1/1024 and 2/1024 at n = 10) are numeric, computed with
scipy (`analyze_scale3.py --power`). They are not a Lean claim.
