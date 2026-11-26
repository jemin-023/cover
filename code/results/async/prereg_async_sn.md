# Preregistration — direction #1 (async / wall-clock COVER) on the small net

Written 2026-11-27 by the overnight agent, after the dev block (seeds 300–309) and BEFORE any confirmatory run.
Committed and pushed before the confirmatory seeds were run (see git log for this file).
Doc: `02_math/11_async_wallclock.md`. Draft rules: `swarm/async/REPORT.md` (M0). Code: `code/kill/async_smallnet.py`
(simulator), `code/kill/analyze_async_sn.py` (applies the rules below literally).

## Setup (frozen)
- Small net 16-64-64-8, exact-core adapters, `code/smallnet.py`; local solver and Kalman memory as `code/kill/dfc_smallnet.py`.
- Device / time model (port of `swarm/async/asim.py`): COVER allocation for every arm, steps (40, 20, 10, 2, 1); speed =
  COVER steps per time unit (a COVER job ≈ 1 unit); job time a/V·J + 0.1, J ~ Gamma(4)/4; crash w.p. MIDDROP (fraction
  f of the job); sync presence Bern(AVAIL) per round, round = slowest present job + 0.1; async clients work back to back,
  offline Exp(1) after a job w.p. 1 − AVAIL; flush every M = 3 reports with COVER's π weights; lr(t) = 0.15/(1 + t/60) in
  time units. DC: Kalman memory, q = r·s² per time unit, z pooled by download version (11 C1), naive gain.
- Worlds (small-net stand-ins for M0's names): **X** = S2 (every client's data shifted, client 4 unique), **H** = S2 with
  all domain shifts halved, **S1** = IID, **L** = X + client 4 starts no job after t = 15.
- Budget B = 200 time units. Metric = uniform mean test xent of the server model at t = 185/190/195/200 (plain iterate).
  Curve every 5 units. A diverged run counts as xent 99.
- Arms (M = 3 unless stated): S-COVER, A-COVER (async COVER), S-DC0.4 / A-DC0.4 (COVER+DC, q = 0.4·s², the adopted memory), S-DC0 / A-DC0 (q = 0,
  the M0 choice). Server (η_s, β) tuned per world and arm on seeds 100–102 over
  {(1,0)} ∪ {0.01, 0.03, 0.1, 0.3, 1.0} × {0.5, 0.9} (0.01 added after the first pass put async arms at the 0.03 edge; never selected) (file `tune.jsonl`); the tuned values are frozen (listed below).
- Confirmatory seeds: **310–329 (n = 20)**, fresh (registry checked: 300–339 unused before this session; 300–309 = this
  dev block; 330–339 are the strategic dev block, 340–359 the strategic confirmatory block).

## Dev block (seeds 300–309) — informs the freeze, NOT evidence
Full tables: `dev300_rules.txt` (from `dev300.jsonl`; tuned values in `dev300.log`, `dev300_m5.log`; tuning `tune.jsonl`).
Mean uniform test xent at t = 185–200 (diff vs S-COVER, paired wins / 10):

| world | S-COVER | A-COVER | S-DC0.4 | A-DC0.4 | S-DC0 | A-DC0 | A5-DC0.4 (M = 5) |
|---|---|---|---|---|---|---|---|
| X  | 1.8915 | +.0002 (6) | −.0203 (9) | +.0070 (4) | +.1925 (1) | +.0500 (8)* | +.0354 (1) |
| H  | 1.5629 | −.0367 (6) | −.0096 (9) | −.0303 (5) | −.0253 (6) | −.0582 (8) | −.0236 (5) |
| S1 | 1.2101 | −.0071 (6) | −.0003 (4) | −.0082 (6) | +.0144 (2) | −.0024 (5) | −.0118 (6) |
| L  | 1.9679 | +.0092 (4) | −.0028 (6) | +.0118 (2) | +.1321 (0) | +.0925 (0) | +.0125 (2) |
(* wins column = pairs where the arm beats S-COVER; A-DC0 X: 8/10 wins over S-DC0 but worse than S-COVER.)

The draft rules applied to the dev block (q = 0.4, M = 3): P1-X FAIL (A-DC − S-DC +.027, 0/10), P1-H FAIL (−.021, 4/10),
P2-S1 PASS (−.008), P2-L FAIL (+.012), P3-X FAIL (A-DC never reaches S-COVER's final value). **The dev block predicts FAIL.**
Observations: async gives no wall-clock gain on the small net in X (A-COVER ≈ S-COVER) and the async runs pick tiny server
steps (η_s = .03, β = .9, vs sync .1/.9 or 1/0): a 3-report buffer with heterogeneous clients has a large composition
variance (11 B2 remark). q = 0 goes stale as predicted (S-DC0 +.19 in X, +.13 in L). A larger buffer (M = 5) is worse in X.

## Frozen rules (n = 20 confirmatory seeds; paired by seed)
- Frozen DC memory for the rules: **q = 0.4** and buffer **M = 3** (the adopted memory of COVER+DC; q = 0 is stale on the small net in X and L; M = 5 is no better on dev). Async arm for the rules: `A-DC0.4`; sync: `S-DC0.4`, `S-COVER`.
- **P1** (async helps DC): in X and in H, A-DC − S-DC (frozen q) has mean < 0 AND ≥ 15/20 paired wins.
- **P2** (no async cost where there is nothing to gain): in S1 and in L, mean(A-DC) − mean(S-COVER) ≤ +0.010 nats.
  (Decision: M0's "≤ 1.02×" was a ratio of excess loss; the small-net metric is a raw xent with a ~1.8-nat floor, where
  1.02× would allow ~0.04 nats. A 0.010-nat non-inferiority margin is used instead; the ratio is printed too.)
- **P3** (time to target): in X, t_hit(A-DC) ≤ 0.8 B = 160, where t_hit is the first time the seed-mean curve of A-DC
  reaches the seed-mean final metric of S-COVER (linear interpolation between 5-unit marks).
- Overall PASS only if all five checks (P1-X, P1-H, P2-S1, P2-L, P3-X) pass. Everything else (A-COVER, the other q,
  worst-client numbers) is reported as secondary, no claim.
- Command (arms S-COVER, A-COVER, S-DC0.4, A-DC0.4, S-DC0, A-DC0; the A5 arms are dev only): `ARMS=S-COVER,A-COVER,S-DC0.4,A-DC0.4,S-DC0,A-DC0 PROCS=2 python code/kill/async_smallnet.py eval code/results/async/tune.jsonl 310 20 code/results/async/conf310.jsonl`
  then `python code/kill/analyze_async_sn.py code/results/async/conf310.jsonl 0.4 A > code/results/async/conf310_rules.txt`.
