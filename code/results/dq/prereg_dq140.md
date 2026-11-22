# Preregistration — COVER+DQ on the small net, fresh seeds 140–159 (written 2026-11-23, BEFORE any run on seeds 140+)

**Development data:** everything in `code/results/dq/`:
- `dev_dq.{txt,json}`, `dev_dq2.*`, `dev_dq3.*`: tuning seeds 100–102, dev seeds 0–4, worlds S2/REV/S1/O/L/Q/Q0/QS;
- `diag.txt`: dev seeds 0–2.

Seeds 140–159 have never been run with any arm. Method and theory are in `02_math/10_data_quantity.md` (dev results
§7). The development led to three choices, all frozen here:
- the z-spread estimator of τ̂²_pop (`-tz`). The memory-based estimator failed in the unique-domain worlds;
- w* in both the DC gauge and the aggregation;
- the Kalman memory with q = 0.4 s² (`-k0.4`), taken unchanged from 09.

## Candidates (frozen; code at commits 4011e1f + c689e64, no edits)
- **COVER+DC+DQ** = arm `EBDFC-k0.4-dq-tz` with PP2 deployment. It is COVER+DC with the Kalman memory (q = 0.4 s²)
  plus data-quantity target weights:
  - w*_k = (π_kτ̂² + μ)/(τ̂² + v_k);
  - v_k = B·s̄²_k/n_k, with s̄² an EWMA (.9) of the client's first-step half-batch s²;
  - τ̂²_pop is the de-biased spread of the same-round first-step gradients (EWMA .9);
  - π weights for rounds < 5;
  - w* is used in the DC gauge mean and in the aggregation over the round's reporters.
- **COVER+DQ** = arm `COVER-dq` with PP2 deployment: plain COVER with w* as the aggregation weights (τ̂²_pop as
  above). It is a heuristic, because the T1 step tilt re-weights its target.
- **Comparators:**
  - COVER+DC = `EBDFC-k0.4` + PP2;
  - COVER+PP2 = `COVER` + PP2 (the reference);
  - all four arms are also reported plain (no rule).

## Protocol
- **Engine:** `code/kill/dfc_jax.py` on d1, CPU, **float64** (`DTYPE=float64`).
  - It reproduces `dfc_smallnet.py` to ≤ 1e-15 on all DQ arms and worlds
    (`code/results/dfc/jax_equivalence.txt`; the DQ/-tz tests are reported by the JAX worker on 2026-11-23).
  - float32 is not used: it was validated only on S2/L for COVER/EBDFC-k0.4.
- **Frozen file hashes** (md5, first 12 hex; identical on the laptop, at HEAD c689e64 and in the d1 mirror):
  `dfc_jax.py` 519de5ef1e8f, `dfc_smallnet.py` 19b64ed9ef1a, `smallnet.py` a437cf51b3b8 (deterministic `core_bases`),
  `harness.py` 4ef2876eb8a4, `plan_check.py` 0b465cdf1cc4, `chorus.py` 9bdc4cb5bba6.
  The run script re-checks them before starting and writes them into the log.
- **Command:** `code/kill/run_conf140.sh`, run in tmux on d1 under `tools/memguard.sh`. It checks the hashes, runs
  the following, and then applies the rules:
  `cd ~/iitb/code/kill && JAX_PLATFORMS=cpu DTYPE=float64 ARMS=COVER,COVER-dq,EBDFC-k0.4,EBDFC-k0.4-dq-tz
  python dfc_jax.py 140 20 ../results/dq/conf140/conf140.json S2 REV S1 O L Q Q0 QS > ../results/dq/conf140/conf140.txt`
- **Tuning:** the server (lr, momentum) is tuned per (world, arm, deployment) on seeds 100–102 over `harness.MOM_GRID`
  (7 points), minimising the mean uniform test cross-entropy of the last 4 evaluations.
- **Evaluation:** 20 paired seeds, 140–159.
- **Metric:** F_π = mean uniform test cross-entropy over the last 4 evaluations (xent). Mean and worst-client
  accuracy are also recorded.
- **Worlds** (as defined in `dfc_smallnet.setup_world`): S2, REV, S1, O, L, and the quantity-skew worlds:
  - Q: equal compute, SPEC .35, n = (3000, 400, 200, 100, 50);
  - Q0: as Q, but IID;
  - QS: S2 compute with Q's n.
- **Rule application:** mechanical, by `code/kill/rules_dq140.py conf140.json`, output kept as
  `code/results/dq/conf140/rules.txt`. The script was dry-run on the dev file `dev_dq3.json` to check its mechanics;
  that output is not evidence.

## Decision rules
Δ = arm − comparator per seed in xent (lower is better). "Better" means Δ < 0. Means are over the 20 seeds.

1. **R1 (gain under quantity skew).** In each of Q and Q0, COVER+DC+DQ (PP2) vs COVER+DC (PP2) must satisfy all of:
   - mean Δ ≤ −0.03;
   - ≥ 15/20 seeds better;
   - a one-sided paired Wilcoxon signed-rank test (H1: Δ < 0) significant at family-wise α = .05, with a Holm
     correction over the two worlds (smallest p ≤ .025, the other ≤ .05).
2. **R2 (no material regret elsewhere).** In each of S2, REV, S1, O, L and QS, COVER+DC+DQ (PP2) vs COVER+DC (PP2)
   must have mean Δ ≤ +0.02. A two-sided Wilcoxon p is reported, but no rule uses it.
3. **R3 (COVER+DQ is safe).** In each of the 8 worlds, COVER+DQ (PP2) vs COVER+PP2 must have mean Δ ≤ +0.01.
   A two-sided Wilcoxon p is reported, no rule.
4. **Divergence.**
   - A diverged candidate run (non-finite xent in the last 4 evaluations) fails every rule that involves that arm
     in that world.
   - A diverged comparator run, with the candidate run finite, counts as a seed where the candidate is better. It is
     left out of the mean and of the Wilcoxon test.
   - Divergences of every arm are reported.

**Verdicts:**
- COVER+DC+DQ is **confirmed** on the small net iff R1 and R2 both pass.
- COVER+DQ is **confirmed safe** iff R3 passes.

**Reported without a rule** (per world): COVER+DC+DQ and COVER+DC vs COVER+PP2; worst-client accuracy differences
(COVER+DC+DQ − COVER+DC, and COVER+DQ − COVER+PP2); and the plain-iterate comparisons vs COVER plain.

**Stated in advance:**
- On the dev seeds, the R1 margins were −.11 (Q) and −.11 (Q0), and the R2 worst case was +.014 (S2) and +.011 (O)
  against the +.02 bound. So R2 is the rule at risk.
- Nothing will be changed after the run, whatever the outcome. Fixes for the S2/O/L cost (for example a τ̂² floor)
  are untested and may only be explored afterwards, on dev seeds.
