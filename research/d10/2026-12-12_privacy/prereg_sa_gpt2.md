# Preregistration: COVER-SA on GPT-2 and the leakage of the server's two views (D10, 2026-12-13)

Written and frozen (md5s in `frozen_md5_gpt2.txt`) **before** the first kernel push. Small-net prereg
`prereg_sa_smallnet.md` (result in `conf_sa_rules.txt`). Method `COVER_SA.md`, Lean `lean/Audit/D10SecureClip.lean`.
Code: `code/lm/d10_run.py` (imports the frozen fedlora / dc_arms / fedlora_dc, md5-asserted), kernels by
`code/lm/make_d10.py`, analysis `analyze_sa_gpt2.py` (dry-run on CPU tiny-world rows, `checks/dryrun_analysis.txt`).

## Design
- GPT-2 small FFA-LoRA, world X, T = 40, local lr0 0.2 (decay 20), Kaggle T4 fp16 (`FEDLORA_AMP=fp16`, no compile).
- Arms: **COVER-rtr2-r0-clip** (deployed, server (1.0, 0.5)) with `--attack`; **FedAvg-n** (untuned (1.0, 0.0), the
  prereg_lm11 naive reference) with `--attack`; **COVER-SA** (count-bisection clip and r0 reference + range-finder init
  sketch, s = 16, one power pass; server (1.0, 0.5); no attack instrumentation: its server view is COVER's aggregate).
- **Fresh seeds 341-360** (20, D10 block of the ledger), all three arms on every seed. k1 pandeyysurabhi 341-350,
  k2 iiitpune 351-360. The `set_sketch` SVD is not reproducible between calls and COVER-SA changes A, so COVER-SA vs COVER
  is paired through the seed only (same data, schedule, minibatch streams), not through A.
- Gates before any fresh seed: model-free selftest (SA round == frozen server_round; range-finder linearity), smoke
  (dev seed 100, T = 5, all three arms with attack records). Attack instrumentation does not change training (CPU check:
  rows identical with and without `--attack`, `checks/selftest_cpu.txt`).
- Attack definitions: `code/lm/d10_run.py` docstring (U at rounds 0, 4, 9, 19, 29, 39 with 48 shard members, 48
  same-domain non-members, ≤ 16 batch members per reporter; D every round with 8 aux sequences per domain; G after round 39
  with 200 + 200 sequences per client; S at init with 8 sketch members and 24 non-members per client).

## Primary rules (all on the fresh seeds; runs that failed (non-finite) count as failures for G1, excluded elsewhere)
- **G1 (utility of COVER-SA, the BAR's +0.02).** Paired mean of F_π(COVER-SA) − F_π(COVER) over seeds with both rows;
  one-sided 95% upper confidence bound (t) ≤ +0.02 nats, with n ≥ 10.
- **G2 (exactness of the secure order statistics on GPU).** Max relative deviation of every bisected median / minimum
  from the exact value ≤ 1e-9 over all COVER-SA runs (n ≥ 10).
- **G3 (per-client view leaks the domain).** Mean D-client accuracy under COVER ≥ 0.90.
- **G4 (SecAgg removes single-round attribution).** Mean D-agg accuracy ≤ 0.40 and the paired drop (D-client − D-agg)
  ≥ 0.40.
- **G5 (boundary of SecAgg at K = 5).** Cross-round participation differencing on the COVER aggregates names the domain of
  clients 1-4 with accuracy ≥ 0.70 over ≥ 20 (client, seed) pairs.
- **G6 (membership, per weak client k = 3 and k = 4 separately).** Batch-level membership AUC, per-client view minus SecAgg
  view, paired over seeds: mean > 0 and one-sided t p < 0.05.
- **G7 (global model).** Base-calibrated loss MIA AUC of the final COVER model ≤ 0.60 for every client (mean over seeds).
Verdict: all primary rules PASS = "GPT-2 prereg passed"; otherwise each failed rule is reported as failed.

## Descriptive (G8, two-sided, no threshold)
COVER vs FedAvg-n per client: F_π, D-client, D-agg, D-diff, single-reporter cell fraction, shard and batch membership AUC
per view, global MIA; pooled TPR at 1% and 10% FPR (z-normalised by the non-members); init-sketch membership AUC for the
four sketch views (per-client g_k, SecAgg Σπg, per-client g_kΩ, SecAgg GΩ); range-finder subspace overlap; count queries.

## Budget
60 runs; ≈ 0.12 T4-h per run with the attack → ≈ 4 T4-h per kernel (2 GPUs), within the 14 T4-h per account.
