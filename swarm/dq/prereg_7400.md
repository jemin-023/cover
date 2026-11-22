# Preregistration — COVER+DQ in M0-DQ, fresh block 7400 (written 2026-11-23, BEFORE any run on block 7400)

**Development data:** `swarm/dq/out/dev7210.txt`, `dev7210z.txt` and `dev7210_table.txt` (block 7210). Block 7400
has never been run by any simulator. (`NEXT_STEPS.md` A5 had pencilled 7400 in for a `swarm/robust` rerun; the
coordinator assigned it to this test, so that rerun needs another block.)

## Model and method (frozen; code at commits 4011e1f + c689e64, no edits)
- **Simulator:** `swarm/dq/dqsim.py` (numpy).
  - `DQWorld` = `rexp.World3` (= `bsim.World2` with hspread = 0).
  - Client k trains on its empirical optimum θ̂_k = θ_k + e_k, with e_k ~ N(0, s²/(m_k h²)) drawn once per world.
    The metric is the population excess F_π(θ) − F_π*.
- **Candidate COVER+DC+DQ** = arm `EBDFC-K0.4-DQZ` with PP2. This is the M0 counterpart of the small-net candidate:
  - EB-DFC with π-gauge memory and the Kalman memory q = 0.4 s²;
  - w* in the gauge and the aggregation;
  - τ̂²_pop from the first-step z spread (EWMA .9, minus noise s² + v), block-pooled;
  - v_k = s²/m_k;
  - π for rounds < 5.
- **Candidate COVER+DQ** = arm `COVER-DQ` with PP2 (aggregation weights w*).
- **Comparators:** COVER+DC = `EBDFC-K0.4` + PP2; COVER+PP2 = `COVER` + PP2.
- **Reported, no rule:** `EBDFC-K0.4-DQ` (memory-based τ̂²), `EBDFC-K0.4-DQG` (gauge only), and the oracles
  `ODFC-EMP` (exact DC to Σπθ̂) and `ODFC-DQ` (exact DC to Σw*θ̂ with the true τ², v; the DQ1c floor's counterpart).
- **Frozen file hashes** (md5, first 12 hex, identical on the laptop, at HEAD and in the d1 mirror):
  `dqsim.py` 26e946f5ecf9, `osim.py` 1f5322bf378d, `bsim.py` 194cb4fc530b, `qsim.py` 34352684d32c,
  `rexp.py` 9151d52cc784.

## Protocol
- World seed 7400, run seed 7401, D = 16, S = 400, T = 40.
- Metric: mean excess over t ∈ {25, 30, 35, 40}.
- Every arm and deployment is tuned on the 60-point `osim.GRID`, taking the best point per mode (plain, PP2 = the
  polynomial p = 2 average).
- **Rule worlds (9):**
  - {X, H, S1} × m ∈ {sn = (62.5, 25, 18.75, 12.5, 6.25), tiny = (62.5, 25, 18.75, 12.5, 1.5)} at h = .6, lr0 = .2;
  - {S1, X, H} × sn at small step lr0 = .02.
- **Sanity world:** X, m = ∞, run with COVER, COVER-DQ, EBDFC-K0.4 and EBDFC-K0.4-DQZ.
- **Jobs:** `swarm/dq/jobs/conf7400.txt` (76 lines). `swarm/dq/run_conf7400.sh` checks the hashes, then runs
  `WSEED=7400 tools/memguard.sh -m 12G swarm/dq/runjobs.sh jobs/conf7400.txt out/conf7400.txt 30` on d1.
- **Rule application:** mechanical, by `python swarm/dq/rules7400.py out/conf7400.txt`, output kept as
  `out/conf7400_rules.txt`. The script was dry-run on the dev block for mechanics only.

## Decision rules
Ratios use the tuned PP2 values.
1. **M1 (never worse than COVER+DC):** COVER+DC+DQ ≤ 1.00 × COVER+DC in all 9 worlds.
2. **M2 (the IID small-step failure world):** COVER+DC+DQ < 1.00 × COVER+PP2 in S1, sn, lr0 = .02.
3. **M3 (COVER+DQ safe):** COVER+DQ ≤ 1.01 × COVER+PP2 in all 9 worlds.
4. **M4 (gain where sample noise dominates):** COVER+DC+DQ ≤ 0.85 × COVER+DC in S1 sn, S1 tiny and H tiny
   (lr0 = .2).
5. **Edges:** an optimum on the η_s grid edge (0.007 or 1.5) or at β = .9 is flagged. A rule decided only by
   flagged cells is reported as provisional.
6. **Sanity S0:** at m = ∞ the DQ arms must equal their non-DQ arms (printed values identical). If not, the run is
   invalid and is not interpreted.

COVER+DQ is **confirmed in M0** iff M1–M4 all pass.

**Stated in advance (dev block 7210):**
- M1: tightest cell X, sn, .995.
- M2: .880, edge-flagged.
- M3: worst X, sn, 1.005.
- M4: .43–.70.

M1 at X sn and M3 at X sn are the cells at risk.
