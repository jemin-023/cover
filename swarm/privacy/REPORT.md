# Direction #3 — privacy / secure aggregation: M0 dev report (2026-11-27)

Doc: `02_math/13_privacy_secagg.md` (§5 has all tables). Lean: `lean/Audit/Privacy.lean`, 26 theorems, in the build
(89e7a0e). Numerics: M0 dev block 8300 (tune) / 8310 (eval) / 8390 (check), laptop rerun 2026-11-27 (671da05). Not proved.

## Results
- **SecAgg costs nothing without DP.** SA-X (exact SecAgg COVER+DC) = DC to ≤ 3e-16. SA-C (centred memory) / DC = 1.000 / 1.002 /
  1.000 (X/H/S1); SA-P (pooled λ) 0.997 / 1.001 / 1.000; SA-L (lagged gauge) 0.918 / 0.991 / 1.003.
- **Record-level DP (noise × m):** the noise-aware SA-C tracks DC; variants that ignore the inflation are worse than COVER
  (m = 16: ×1.38–1.51).
- **Client-level DP (zCDP):** SA-C-DP / COVER-DP = 1.00–1.02 at ε ≤ 10, 1.08 at ε = 30, 1.30–1.33 at ε = 100; clip only 0.593 (X).
  At ε ≤ 3 nothing learns (F/F0 ≥ 0.995). `split_demo.py`: the whole SA-C-DP loss comes from the 40 % of the budget spent on
  memory releases; doc 13 P6c ("never worse than COVER") holds at equal y-sum noise, not at equal total ε (hypothesis added).

## Bugs fixed (first execution of psim.py)
1. SA-P divergence: λ̄ = 0/0 = NaN before any client of a block is seen; gauge NaN·0 = NaN poisoned ~0.4 % of deployments
   (F ≈ 1.5e9 = one NaN deployment in 400). Fix: λ̄ := 0 while π_seen = 0 (doc 13 P4b states the convention).
2. DP-aware accumulators were pooled across simulated deployments; now per deployment.
3. Clip calibration used the evaluation seed; now always the tune seed 8300.
Regression: `check_eq.py` asserts every arm finite, SA-X = DC (≤ 1e-12), SA-P gauge = oracle (≤ 2.2e-16).

## Recommendation
Ship COVER+DC under SecAgg as SA-C (centred memory) without DP. With client-level DP, plain COVER-DP is as good or better;
use SA-C-DP only if the memory release budget is justified.
