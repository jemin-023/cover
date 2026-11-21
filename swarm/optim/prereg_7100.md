# Preregistration — fresh-seed confirmation (written 2026-11-21, BEFORE any run on seed block 7100)

Development data used to choose the candidate: `base7000.out`, `r2_7000.out` (and `r3_7000.out` when it lands; r3
only adds PP-modes on the base worlds and cannot change the candidate definitions below).

## Candidates (frozen)
- **C1 = incumbent weights + PP2 deployment.**
  - Training is exactly the bayes incumbent "Prop W, R=10": `bsim.make_bdfc(0.05, "bma", pool=True, weights="baw",
    Rh=10)`, arm name BAWB10.
  - Deployed (evaluated) model: θ̄_t = Σ_{s=0}^{t} η_s (s+1)² θ_s / Σ_{s=0}^{t} η_s (s+1)², with η_s = lr0/(1+s/20).
- **C2 = EB-DFC with the exact pooled τ̂² (coordinator's unbiased estimator) + PP2 deployment** (arm EBDFC-P, mode
  PP2).
- Comparators:
  - tuned COVER (plain);
  - EBDFC-P (plain);
  - incumbent BAWB10 (plain).

## Protocol
- Simulator `osim.py` (= bsim/qsim code-identical; `selftest.py` passes to 1e-12).
- World seed 7100, run seed 7101. D = 16.
- Base worlds X, H, S1 at h = .6, S = 500. Stress worlds X, H, S1 at h = .2, S = 300.
- Every arm and every deployment mode is tuned on the same 60-point grid: η_s ∈ {.007, …, 1.5} × β ∈ {0, .5, .8, .9}.
  The best grid point is chosen separately per mode, as in development.

## Decision rules
1. **C1 primary.**
   - Pass iff C1 ≤ 0.97 × BAWB10 (plain) in at least 2 of the 3 base worlds, and ≤ 1.02 × in all 3 base worlds, and
     ≤ 1.03 × in every stress world.
   - Otherwise C1 is not adopted.
2. **C2 secondary.**
   - Pass iff C2 ≤ 0.97 × EBDFC-P (plain) in ≥ 2 of 3 base worlds and ≤ 1.02 × in all six worlds.
3. **S1 non-regret.**
   - Report C1/COVER and C2/COVER in S1 (h = .6 and h = .2).
   - Non-regret holds iff ≤ 1.00.
4. **Edges.** Any optimum on the η_s grid edge (1.5) or at β = .9 is flagged. If a candidate's optimum is on an edge,
   the comparison is reported as provisional.
