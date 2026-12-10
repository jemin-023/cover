# prereg LM13-A: lower-edge extension of the FedAvg-n tuning grid (written 2026-12-09, before any LM13 row)

**Why.** LM12-A (`lm12_analysis.txt`) found the tuned FedAvg-n config moves to the lower edge again: lr0 0.02, eta_s 1.0 (X F 3.0821, QX 3.1053; grid lr0 {0.02, 0.0632, 0.2, 0.6325} x eta_s {1, 3.1623}, seeds 236-237).
COVER still beats it (B1p X -0.2673, B2p QX -0.2876, 20/20 each, Holm 1.9e-06), but "tuned" is only fair if the optimum is interior. LM13-A extends the grid downward. Nothing else changes.

**Design.** Frozen LM10/LM12 code (same md5s as kernel a, asserted). Worlds X and QX, arm FedAvg-n, seeds 236-237 (tuning seeds), T = 40.
New cells lr0 {0.00632, 0.002} x eta_s {1.0, 3.1623} (16 runs, ~1.6 T4-h). One tag per lr0 (`lm13c0a`, `lm13c0b`) so the resume key (which ignores lr0) cannot skip a cell.
**Selection rule (in the kernel, as LM12-A):** per world, lowest mean plain F over seeds 236-237 among all 12 cells (the 8 LM11/LM12 cells are embedded from `lm12_selection.json`, written at generation time); non-finite = 10; ties -> smaller lr0, then smaller eta_s.
**Rerun (A3):** only for a world whose winner is not (0.02, 1.0): FedAvg-n at the winner, seeds 238-257 (20 runs per world, <= 40 runs, <= 4 T4-h), tag `lm13t`.
**Rule (analysis `analyze_lm13.py`, written before any row):** B1pp / B2pp: d = F(COVER, LM11 rows) - F(FedAvg-n at the new winner), paired by seed 238-257, one-sided exact Wilcoxon d < 0, Holm over the reran worlds, alpha .05, n = 20 -> PASS.
**If no world changes winner:** the claim is "COVER beats FedAvg-n tuned over a 12-config grid whose optimum (lr0 0.02, eta_s 1) is interior"; B1p/B2p stand.
**If the winner is again at the new lower edge (lr0 0.002):** stated as "optimum still not established; FedAvg-n at lr0 0.002 approaches the untrained model, F -> base 3.29" (the sub-edge cannot beat the base indefinitely).
**Reported as written, whatever the outcome.** Seeds: only 236-237 (tuning) and 238-257 (reused, paired). No new seeds spent.
