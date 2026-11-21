# Self-check log (replaces the referee log, per the lead's instruction: no referee, no agy)

For each PROVEN claim: (1) a tiny special case worked by hand (scalar quadratic; 2 clients; steps (2,1) where it
applies); (2) a numerical check, run after compute was granted; (3) any defect found and how it was fixed.

## O2 (n_eff of a local run)
- **Hand case a = 2.** Local errors: e1 = u e0 − ηξ0, e2 = u²e0 − ηuξ0 − ηξ1. So θ − x_end = (1−u²)e0 + η(uξ0 + ξ1).
- ĝ = h(θ − x_end)/(1−u²) = he0 + hη(uξ0+ξ1)/(1−u²).
- Var ĝ = x²σ²(1+u²)/((1−u)²(1+u)²) = σ²(1+u²)/(1+u)², since x = 1−u. So n_eff = (1+u)²/(1+u²) = S_2²/Q_2. ✓
- The closed form (2−x)(1−u²)/(x(1+u²)) gives the same value. ✓
- a = 1 gives n_eff = 1. ✓
- **Numerical** (`verify.py` V1): 15 cases (x ∈ {.045, .12, .6}, a ∈ {1,2,3,10,40}), with Var·n_eff ∈ [0.998, 1.004]
  (N = 4e5). ✓
- Defect found: none.

## O2b (8/9 efficiency of sample weights)
- **Hand case (2,1).** Coefficients on ĝ are (1+u, 1), and precisions are ((1+u)²/(1+u²), 1).
- Efficiency = (1+u²)(2+u)²/((2+u²)(2+2u+2u²)). This is 1 at u = 1, 1 at u = 0, and .992 at u = .5. All ≥ 8/9. ✓
- **Numerical** (`verify.py` V2): the worst efficiency over 100 x-values × 6 step sets (including {1,400}) is .916 ≥ .889. ✓
- Defect found: a first draft stated t_k ∈ [1/(2−x), 1]. That is correct only after multiplying by σ²; fixed to
  t_k ∈ [σ²/(1+u), σ²], which gives the same ratio.

## O3 (gauge identity)
- **Hand case:** two clients, π = (½, ½), full participation, steps (2,1), frozen ε = (ε, −ε).
  - Fixed point: Σw_kφ_k(he − ε_k) = 0, so he = (½(1−x/2)ε − ½ε)/(½(2 − x/2)) = −xε/(4−x).
  - Formula: ν̃ = ((1−x/2)/(2−x/2), 1/(2−x/2)), so Σ(ν̃−π)ε_k = (ν̃_1−ν̃_2)ε = −xε/(4−x). ✓
- λ = 0 reduces to T1b, and e = 0 reduces to T2 (checked symbolically in the proof, step 9). ✓
- **Numerical:** `verify.py` V3: 2-client, x = .3: predicted −.02268, chain −.02268. `verify_o3b.py`: six GPT-2-law
  cases (x ∈ {.12, .045}, random ε), chain means within 1–2 se of the prediction (e.g. +.05835 vs +.05823 ± .00011).
  The first single-chain run at x = .12 was off by 0.0012; 8 chains × 250k rounds fixed it (it was MC noise). ✓
- Bonus: the computed ν̃ − π at x = .045, (−.005, .041, .051, −.017, −.071), matches the hand value in handcalc H5. ✓

## O4 (sample floor)
- **Hand case:** K = 2, π = (½, ½), c known.
  - Var(θ*|data) = ¼Σ_k t2σ²/(h²(n_kt2+σ²)), and the risk is (h/2)·that = (1/(2h))Σπ²t2σ²/(nt2+σ²). ✓
  - n_k = 0 gives π_k²t2/(2h), which is the coverage floor of 07 Thm 1 converted to F-units (‖ĝ error‖²/(2h)). ✓
- **Numerical** (`floor.py`):
  - The closed form with expected counts gives X .00298, H .00273, S1 .00131, against hand values .0030, .0028, .0013. ✓
  - The oracle posterior-mean estimator implemented inside the simulator has MC risk .00311 ± .00005,
    .00281 ± .00004 and .00131 ± .00002. These are ≥ the closed form, as Jensen requires (the counts are random). ✓
  - Realised query counts by t = 40 match the hand rates (e.g. client 4: 20.9 vs 20.9). ✓
- Defect found: my first hand evaluation of the c-term multiplied by h/2 in one place and by 1/(2h) in another. The
  units were re-derived (Var in θ units × h/2), and the code uses the corrected form.

## O5 (averaging identity)
- **Hand case** β = 0, constant G: e_{s+1} − e_s = −Ge_s − ζ_s. Summing gives e_{t1+1} − e_{t0} = −GΣe − Σζ. ✓
- **Numerical** (`verify.py` V5): pathwise residual ≤ 3e-16 for β ∈ {0, .5, .8} with random gains. ✓
- Caveat recorded: for β > 0, the recursion form needs e_{−1} := e_0 (m_0 = 0). If a block has no reporter the code
  freezes m, and the recursion then skips that round. That never happens in qsim or GPT-2, because client 0 always
  reports.

## O6 (R_HB and dynamics-derived Prop W)
- **Hand case** β = 0: AR(1) stationary variance q/(G(2−G)), so R = (2−G)/G; G = 1 gives R = 1. ✓
- **Numerical** (`verify.py` V6): MC stationary variance vs prediction:
  - G = .043, β = .5: 23.95 vs 23.59 (1.5 %, within MC error: 2e4 chains, correlated);
  - G = .3, β = 0: 1.924 vs 1.961;
  - G = .1, β = .8: 25.89 vs 25.71;
  - G = 1: .981 vs 1.000. ✓
- Prop W limits: m_k → 0 gives ω ∝ N_k (sample weights); σ²/N_k → 0 gives ω = π. Both match the bayes Prop W limits. ✓

## O7 (polynomial obstruction)
- **Hand case** steps (2,1): f_2 = 2η_2h − η_2²h² and f_1 = η_1h. These are proportional on an interval iff η_2 = 0. ✓

## O8 (un-filtering)
- **Hand case:** full participation with π weights gives ν = π. Un-filtered COVER is then exactly consistent, which
  agrees with the claim (ω = ν). The refutation concerns ν ≠ π under the GPT-2 participation law. ✓
- Numerical: the COVER-UNF arm (see REPORT §E).

## O9 (clipping lemma)
- **Defect found by the special case.** In d = 1 with two-point noise n = ±2, s = 1 and c = 1, κ = 0 (f(2) = 1,
  f(−2) = −1). The draft claimed κ > 0 for every symmetric law.
  - Fix: κ ≥ 0 always, and κ > 0 if n has a density positive near 0.
  - The proof's step 10 was rewritten. The 1-D failure was in the "only n clipped" case, where g = sign is not strictly
    increasing.
- **Numerical** (`verify.py` V7): Gaussian noise, d ∈ {1, 3, 30}, c ∈ {.3, 1, 3}. κ ∈ [.054, .994], all > 0;
  perpendicular components ≤ .0015 (MC noise). ✓
