# D4 preregistration DRAFT (not frozen; no run before the user approves the GPU hours)

**Arm under test.** COVER-clip-r4 ("COVER with nested-rank weak reports"): the 4- and 2-step devices run COVER's
full-depth steps but train and upload only the first 4 of the 8 LoRA-B columns per block (`research/d4/fedlora_d4.py`).
Comparator: COVER-clip (LM2 harness, unchanged). Exploratory third arm in the smoke only: COVER-clip-r2.
Hyperparameters fixed, no tuning: (eta_s, beta) = (1.0, 0.5) in every world (LM2's tuned COVER-clip value), T = 40,
lr0 0.2, decay 20, eval_every 5, GPT-2 small, the LM2 harness and platform (T4, fp16).

**What it buys (certain, by construction):** weak-device upload per report 1.475 → 0.737 MB (−50 %), compute change
−0.5 % (`Audit.D4.up_ratios`, `cost_rank_small`). The test is whether this costs accuracy.

**Prediction (from the CPU diagnostic `gpt2_column_diag.out`, seed 400):** columns 1-4 hold 93 % of the weak clients'
lower-layer heterogeneity energy and 89 % of their noise in X (H: 93 % / 92 %). So expect a small loss of the weak
coverage gain in X (≲ 7 % of −0.34 ≈ +0.025) and no change in S1.

## Stage 1 — smoke (dev seeds 400-402, not confirmatory)
X and S1 × {COVER-clip, COVER-clip-r4, COVER-clip-r2} × 3 seeds = 18 runs ≈ 1.8 T4-h.
Go to stage 2 only if (a) COVER-clip reproduces its LM2 level (X F_pi within the LM2 seed spread), (b) no NaN in r4,
(c) mean weak-CE(r4 − COVER) in X ≤ +0.05. Report n = 3 with the spread; no claim from stage 1.

## Stage 2 — confirmatory (fresh seeds 410-429, n = 20 paired)
Worlds X, H, S1 × {COVER-clip, COVER-clip-r4} = 120 runs ≈ 12 T4-h.
- **P1 (non-inferiority, X weak clients):** paired weak-CE(r4 − COVER) mean, one-sided 95 % bootstrap upper bound
  < +0.05 nats (≈ 15 % of COVER's weak gain over FedNova-clip, LM2 M3 −0.34).
- **P2 (no harm overall):** F_pi(r4 − COVER) upper bound < +0.02 in each of X, H, S1.
- **P3 (exploratory, not a pass criterion):** S1 F_pi(r4 − COVER) < 0 (less weak-report noise).
PASS = P1 and P2. Report all three with n, mean, median, wins, bootstrap CI. If it fails, report the numbers.
Seeds 400-499 are the D4 block (NEXT_STEPS.md); 400-402 dev, 410-429 confirmatory, untouched until frozen.
