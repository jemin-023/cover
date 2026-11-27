# Preregistration LM7: PP2 deployment for COVER on GPT-2 small (written 2026-11-27, committed before any LM7 run)

Supersedes `prereg_lm7_draft.md`. Framing: COVER+PP2 is an improvement to **COVER** (the deployment rule of `02_math/08`).

## What the dev pilot showed (tag `dcp` + `dcpL`, tuning seeds 100–102, T=40; `dcpilot_analysis.txt`; dev only)
- COVER+DC (`EBDFC-k0.4-clip`, strengths s = 1, .5, .25, memory k0.4 / k1.6) and COVER+DC+DQ never beat COVER-clip+PP2 in
  any world (X, H, S1, Q, L). Full-strength DC costs +.17 (X), +.15 (L). **DC is not carried into LM7** (negative dev result,
  WORKLOG 2026-11-27).
- PP2 deployment of COVER-clip, evaluated from the same trajectory, was better than the plain iterate in every world:
  X −.019, H −.011, S1 −.009, Q −.009, L −.011 (3 seeds each). This is what LM7 tests.

## Code (frozen at this commit)
`code/lm/fedlora_dc.py` reference path (`run_ref`) on the frozen `code/lm/fedlora.py` (md5 e5e4be071253ae2d732dcbc2b375e8f0);
`dc_arms.py` (md5 fedlora_dc.py 733b23d3f067e4db72d9a21824e15d49, dc_arms.py 862fbd038f49470c27522e8e268ea74f). Each run writes two rows from ONE trajectory: plain iterate (`arm`) and PP2 average (`arm+PP2`, last 4 eval marks).
T = 40, lr0 and decay = fedlora.py defaults, sketch "all".

## Design
- **Arms:** COVER-clip, FedNova-clip (each yields plain and +PP2 rows).
- **Server steps:** worlds X/H/S1 use the LM2 tuned picks (`--stage eval --tune_tag lm2t`): COVER-clip (1.0, 0.5) everywhere;
  FedNova-clip (0.3, 0.5) in X, (1.0, 0.5) in H and S1 (same as LM3/LM4). Worlds Q/L: (1.0, 0.5) for both (pilot).
- **Seeds (fresh, never used for GPT-2):** X, H, S1: 130–149 (n = 20). Q, L: 130–139 (n = 10).
- **Machines (each world entirely on one machine type; pairs never split):** X, H, S1 on Kaggle 2×T4 (fp16 autocast, no compile;
  kernels `jeminm/iitb-lm7a` = X then H, `jeminm/iitb-lm7b` = S1; one arm per GPU). Q, L on the laptop RTX 4050 (bf16).
- Files: tag `lm7`, `code/results/lm/lm7_w*.jsonl`. Analysis script `code/lm/analyze_lm7.py` (applies exactly these rules).

## Metric
F_pi = π-weighted mean test cross-entropy (`xent` field, mean of the last 4 eval marks), as in LM3–LM6.
d1 = F_pi(COVER-clip+PP2) − F_pi(COVER-clip plain), same run.  d2 = F_pi(COVER-clip+PP2) − F_pi(FedNova-clip plain), same seed.
Tests: one-sided Wilcoxon signed-rank (exact), wins = #seeds with d < 0.

## Rules
Primary family (Holm across the 3 tests, α = .05):
- **P1-X, P1-H, P1-S1:** mean d1 < 0 and Holm-adjusted p < .05.
Further primary rules (each at α = .05, no correction; reported separately):
- **P2-X:** mean d2 ≤ −0.10 and Wilcoxon p < .05 (COVER+PP2 keeps the LM3 margin over FedNova in X).
- **N-H, N-S1 (no-regret):** mean d2 ≤ +0.015 (LM4 found COVER-clip plain at +.025 vs FedNova; PP2 must cut that cost).
Secondary (n = 10, reported, no claim if failed): **S-Q, S-L:** mean d1 < 0, p < .05; d2 reported.
Failures: a run with non-finite loss counts as F_pi = 10.0 for both of its rows; the pair is kept.

## Verdict wording
All P1 pass → "PP2 deployment improves COVER on GPT-2 in X, H and S1 (preregistered, 20 fresh seeds)". P2/N reported as
written. Any failure is reported as a failure; no re-analysis with other metrics.
