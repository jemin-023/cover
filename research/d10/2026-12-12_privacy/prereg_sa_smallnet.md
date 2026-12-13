# Preregistration: COVER-SA and the leakage of the server's two views, small net (D10, 2026-12-13)

Written and frozen (md5 in `frozen_md5.txt`) **before** any confirmatory run. Method doc `COVER_SA.md`; Lean core
`lean/Audit/D10SecureClip.lean`. Code `d10_smallnet.py`, rules `rules_sa.py` (dry-run on the dev rows `dev1.jsonl`).

## Design
- Repo small net (`code/smallnet.py`), world S2, T = 200, local lr0 0.15 (decay 60), COVER allocation, the SAFE2 server
  (2 x median clip, rtr2-r0, heavy ball (1.0, 0.5)) exactly as `research/d1/2026-12-11_stability/sc_smallnet.py`
  (checked: identical F on seed 7000).
- Arms: **SAFE2** (deployed COVER step; per-client norms read in the clear), **SA** (COVER-SA: median and minimum from
  count bisection, 60 passes after doubling; server only sums), **FEDAVG** (FedAvg-n, n-weights, plain step).
- Attacks (definitions in the `d10_smallnet.py` docstring; scored in the same run on the per-client view and on the
  SecAgg view): U-shard, U-batch (rounds 0, 10, ..., 190), D-client, D-agg (single round, symmetric rule on the sum),
  D-diff (cross-round participation differencing, clients 1-4), G (global loss MIA, base-calibrated).
- Dev seeds 7000-7009 (used once, no tuning: no arm has a parameter; thresholds below were set after seeing dev).
- **Confirmatory seeds 7100-7139** (40 seeds, D10 small-net block 7000-7999; not used before).

## Hypotheses (all on the 40 confirmatory seeds; a run with F = None is excluded from H2-H5 and counted in H1)
- **H1 (exactness of COVER-SA).** For every seed |F_SA − F_SAFE2| ≤ 1e-9 and the blow-up flags are equal.
- **H2 (per-client view leaks the client's data domain).** Mean D-client accuracy under SAFE2 ≥ 0.75 (chance 0.2).
- **H3 (SecAgg removes single-round attribution).** Mean D-agg accuracy under SA ≤ 0.35 and the paired mean of
  (D-client SAFE2 − D-agg SA) ≥ 0.40.
- **H4 (boundary, a preregistered limit of SecAgg at K = 5).** Cross-round differencing on the SA sums recovers the
  domain of clients 1-4 with mean accuracy ≥ 0.70 (pooled over client-seed pairs with variable participation).
- **H5 (membership).** Batch-level membership AUC of the weak clients 3-4 (mean of the two): per-client view (SAFE2)
  minus SecAgg view (SA), paired over seeds, has mean > 0 and one-sided t-test p < 0.05.
- **H6 (descriptive, two-sided, no threshold).** COVER (SAFE2) vs FEDAVG: F, D-client, D-agg, D-diff, single-reporter
  cell fraction, U-shard / U-batch AUCs per client and view, G per client.

Verdict: all of H1-H5 PASS = "small-net prereg passed". Failed rules are reported as failed, not edited.
Command: `PROCS=12 python -I d10_smallnet.py 7100 40 conf_sa.jsonl SAFE2,SA,FEDAVG` then `python -I rules_sa.py conf_sa.jsonl > conf_sa_rules.txt`.
