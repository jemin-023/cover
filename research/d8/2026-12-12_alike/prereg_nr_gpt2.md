# Preregistration: COVER+NR (no-regret step-0 gate) on GPT-2 small, D8 (frozen Sun 2026-12-13, before any D8 GPT-2 row)

Mechanism: COVER_NR.md. Code: `code/lm/d8_run.py` (runner + probe), `code/lm/analyze_d8.py` (rules, dry-run on synthetic
probe rows + LM9 rows only), `code/lm/make_d8.py` -> `code/lm/kaggle_d8/kernel.py`; frozen modules fedlora.py e5e4be07,
fedlora_dc.py 58f75c32, dc_arms.py 047ac69c (unchanged). md5s of every file: `frozen_md5_gpt2.txt` (written at freeze; the
kernel asserts them).

## Fixed before any row
- Gate: R = sum_{b<10} tau2-hat_b / sum_{b<10} mu2-hat_b (fedlora.tau2 estimator, NB = 16, BATCH 8, at B = 0 after the sketch,
  RNG [seed, 5]); **R > 1.0 -> COVER-rtr2-r0-clip (SAFE2, hp (1.0, 0.5)); else FedAvg-n (plain (1.0, 0.0))**. lr0 0.2, decay 20,
  T 40, fp16 on Kaggle T4 (FEDLORA_AMP=fp16, FEDLORA_COMPILE=0, transformers 5.20.2, peft 0.21.2), as LM11.
  kappa = 1.0 chosen from `code/results/lm/tau_start.jsonl` only (dev seeds 60-69, 100, 101: X 1.89-2.12, H 0.39-0.63,
  S1 -0.03-0.12; geometric midpoint of H max and X min = 1.09, rounded down because a misfire in X is the expensive error).
- NR row of a (world, seed) = the row of the arm the gate picks (the probe is a pre-training step on its own RNG stream and
  changes neither theta nor A of the run; Lean NR1; re-execution check below).
- Seeds: **fresh 301-316** (D8 block, ledger). Secondary composed legs: LM11 seeds 238-257 (X, QX; Kaggle T4 fp16 rows, same
  code path), LM9 seeds 170-189 (X, H, S1; d1 bf16 rows, decisions only), dev seeds 60-69, 100, 101 (probe reproducibility vs
  tau_start).
- Kernel `alibabawan/iitb-d8-nr` (2 x T4): smoke gate (probe X seed 100; SAFE2 and FedAvg-n X seed 100 T = 5: finite, below
  base + 0.5) -> phase 1 probes X H S1 Q QX x 301-316 (tag d8p) -> phase 2 runs H, S1 x {SAFE2, FedNova-clip (1.0, 0.5),
  FedAvg-n} x 301-316 (tag d8f, 96 runs) -> phase 3 re-execution (H SAFE2 301, S1 FedAvg-n 301; tag d8r) and secondary probes
  (tag d8q). Budget ~10-11 T4-h (ledger D8 line: up to 14).

## Rules (analyze_d8.py; plain F = mean per-client test CE of the last 4 evals at T = 40; lower is better)
- **P0 [primary]** gate decisions on the fresh seeds: open (SAFE2) on >= 15/16 in X and in QX; closed (FedAvg-n) on >= 15/16
  in H and in S1. (Q: descriptive.)
- **P1 [primary]** alike-world cost, fresh seeds, H and S1 separately: d = F(NR) - F(FedAvg-n); PASS iff mean <= +0.008 and the
  two-sided 95% t-interval upper end < +0.015, n >= 10.
- **P3 [primary]** retained advantage, LM11 seeds 238-257, X and QX, plain and PP2: mean F(NR) - F(SAFE2) <= +0.01 (n >= 10).
- P2 [context, no pass/fail] SAFE2 - FedAvg-n on the fresh seeds (the cost that is removed; > +0.008 = "cost present") and
  the ratio NR cost / SAFE2 cost (the brief's H1: <= 0.5).
- Secondary, no claim: NR vs FedNova-clip and vs SAFE2 (plain and PP2) in H/S1; LM9 composed replicate; nb = 8 / 4 decisions
  recomputed from the Gram matrices; G statistic; re-execution |dF|.
- Verdict: ALL PRIMARY RULES PASS iff P0, P1 and P3 pass. A failed rule is reported, not edited.

## Mapping to the D8 BAR
BAR (3): "mean cost vs the baseline in H/S1 at T = 40 at most +0.008 with upper CI below +0.015" = P1 (baseline = FedAvg-n, the
plain rule NR falls back to and the best plain rule in S1); "X advantage retained within +0.01 nats of SAFE2+PP2" = P3 (PP2
part; LM11 rows); n >= 10 paired seeds: 16 fresh + 20 LM11.
What P1 really tests: given the decisions, the cost is algebraic (Lean NR2: cost = sum over open seeds of COVER's cost), so
P1 can only fail through wrong decisions in H/S1; P0 is where the statistical risk is.

## Known risks, stated before the run
- A misfire in X runs FedAvg-n (LM9: blow-ups 17/20 in X). P3 would catch it.
- FedAvg-n is worse than FedNova-clip in H by ~0.006 (LM9) and SAFE2+PP2 beats FedAvg-n+PP2 in H (-0.0049, LM9): NR gives
  these up. Reported as secondary.
- The probe is on T4 fp16 while tau_start (kappa's dev data) came from the d1 GPU (bf16); the dev-seed probes in phase 3 show
  whether R moved.
