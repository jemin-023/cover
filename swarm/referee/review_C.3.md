# Referee review — C.3, PW-COVER (prover-3) — round 1

Files reviewed (read-only, as of 2026-11-17 05:00):
- `swarm/prover-3/C3_statement.md` (S), `C3_proof.md` (P)
- `method.py`, `check_C3*.py`, `C3_*output.txt`
- `METHOD_IDEAS.md`, `A2M0_*` (the model C.3 rests on)
- Conductor questions: `swarm/disputes/C.3_conductor_questions.md`

Referee scripts (seeds ≥ 1000): `swarm/referee/scripts/pw_adversarial.py` (→ `.out`), plus inline checks quoted below.
**Status: IN PROGRESS** (saved incrementally).

## 0. What is claimed, in one line
In M0-lin with random effects, common isotropic curvature H = hI, stationary heavy ball and the GPT-2 participation law:
- the per-round weights w*_k = h_k(λ + b_k) minimise the random-effects-averaged stationary excess over all weight rules
  that depend only on the round's report metadata;
- hence, with known inputs (τ², σ², R_HB), they are never worse than COVER or top-only FedNova;
- the plug-in regret is quadratic in the input error;
- a gate built on the estimated objective has linear regret.

## 1. The KKT derivation (Conductor question 7): correct
I re-derived P Steps 0–3.
- **∂J_g/∂w_k(ω).** It is 2P(ω)[T2(R−1)ν_k − T2Rπ_k + (T2 + S2/n_k)w_k(ω)]. Stationarity with multiplier 2P(ω)λ(ω)
  gives w_k = h_k(λ + b_k), b_k = T2Rπ_k − T2(R−1)ν_k. That matches P l.15–17.
- **The K×K system.** It follows as stated (ν = m + Lb, then substitute b).
- **Strict convexity for R < 1.** The Jensen step T2(R−1)‖Eδ‖² ≥ −T2E‖δ‖² is valid, and the remainder
  E Σ (S2/n_k)δ_k² > 0 needs S2 > 0. P(ω) = 0 metadata values are irrelevant.
- **Nonsingularity.** P l.18–22 argues: a solution exists (the minimiser); any solution produces a KKT point, so it
  equals the unique minimiser; a square system with exactly one solution is nonsingular. This is valid.
- **Limits.** τ² → 0 gives w = n_k/Σ_R n_j, and σ² → 0 gives the participation-corrected uniform rule. Both verified.
- **Signs are unrestricted, and w\* can be negative.** On the GPT-2 participation law (`instances.make(1001)` law,
  lower group) the minimum weight is ≥ +0.005 for every R ≤ 30 and τ²/σ² ∈ {0.01, 1, 100}. At R = 100,
  τ²/σ² = 0.01 the minimum is **−0.025**, and 3.1 % of rounds contain a negative weight.
  - In M0-lin this is harmless: it is the exact optimum.
  - Outside M0-lin, a negative weight subtracts a client's report. With drift or clipping that is not covered by any
    stability result. Under R4 it means a client with a larger report pushes the model *away*: an influence channel
    Track E would have to bound.
  - In the regime the statement uses (R_HB ≤ 10) it does not occur. The statement should say w* ≥ 0 is not
    guaranteed, state when it is (e.g. R ≤ 1, or the grid checked), and either project onto w ≥ 0 (a new KKT with
    inequality constraints) or restrict the claim.

## 2. Answers to the Conductor's questions

**Q1. Is the gain coverage or re-weighting?** The prover's own table already answers it:
`C3_check_output.txt` (b), column "OPT-w top-only alloc" is PW weights with the top-only allocation, i.e. PW-top-only.

| world | PW-COVER / top-only | PW-top-only / top-only | share of PW's gain that coverage explains |
|---|---|---|---|
| X | 0.17–0.74 | 0.96–1.00 | ≈ all |
| H | 0.33–0.79 | 0.89–0.99 | most |
| S1 | 0.68–0.79 | 0.70–0.93 | ≈ none at small R (0.677 vs 0.702 at R=0.5); some at R=10 (0.789 vs 0.929) |

So in S1 the "PW removes COVER's loss" result is re-weighting. Precision weighting with step counts is FedAvg-style
raw-delta weighting in the τ²→0 limit (02_math/02 Prop 3), and it also fixes top-only.

Consequences:
- The headline table (S l.40–46) compares PW-COVER to *uniform-weight* top-only. It must add PW-top-only as a column
  and as a candidate in the gate (iv).
- The no-regret statement must be read against PW-top-only. It is in the min over 𝔄 in (ii), but the prose
  "removes the H/S1 loss" credits coverage for what is re-weighting.

**Q7(ii). Is the no-regret statement vacuous or trivially true?** It is trivially true.
- COVER and top-only are points of the feasible set (P Step 4). Any exact minimiser over a superset of the baselines
  satisfies (ii).
- It is therefore not a guarantee COVER and top-only "lack" in the sense of GOAL_UPDATE (ii): it is an optimisation
  tautology, with known inputs, in the model.
- The only non-trivial guarantees are (iii) plug-in and (iv) gate, and both are with respect to the *model objective*
  J (see Q3, Q4).
- (ii) should be relabelled "optimality (by construction)", not "no regret".

**Q3. Worst per-instance loss vs COVER; does the gate cover it?** No, by construction.
- J is the random-effects average. It depends on (T2, S2, R) and the participation law only, not on the realised
  offsets. So the gate compares Bayes objectives and cannot see a per-instance loss.
- The prover's MC (`C3_mc_output.txt`) already has one draw with PW worse than COVER:
  - X-like draw 1, M0-lin: 0.3736 vs 0.3723. That is +0.35 %, a 1.6σ difference using the larger standard error
    (0.0006 vs 0.0004).
  - Instance-level worst case: see §3 (adversarial heterogeneous-curvature instance).

**Q4. Is R_HB estimable by the server?** Not within the claim.
- R_HB = (1−β)(2(1+β) − αh)/(αh(1+β)) needs the curvature h along the update directions. On GPT-2 there is no single
  h. The model's H = hI collapses a whole spectrum into one number. With η_t decaying from 0.2 to 0.068, α_t changes
  by about 3× within the 40 rounds, so there is no stationary R either.
- A secant estimator from consecutive aggregated reports (Δy·Δθ/‖Δθ‖²) is conceivable at zero compute. But it is
  biased by the changing reporter set R_t and by noise, and it is not in the guarantee.
- Under N2 the method is **not implementable as stated**. The robustness table (S l.48–51; ×3–10 misspecification
  gives up to 1.7× worse than the better baseline) shows R matters at first order.
- The gate's error term e contains |T̂2R̂ − T2R|‖ν − π‖². With R unknown, e is unbounded, so (iv) is vacuous until an
  estimator of R with an error bound exists.

**Q6. M0 says COVER ≈ 2× top-only in S1; GPT-2 says +0.02 nats.**
- The M0 quantity is a ratio of *stationary excesses over F\**. GPT-2's F\* is unknown, so "2× the excess" is
  compatible with +0.02 nats if top-only's excess is ≈ 0.02. The comparison as posed is not a contradiction.
- But the prover's own T=40 transient mapping (`C1_T40_output.txt`, h = 0.6, D_b = 30720 assumed) predicts S1
  +0.096 nats against the observed +0.025. Magnitudes are 4× too large; only the signs are right.
- PW's predicted S1 gain inherits this calibration problem. No number from the M0 table may be pre-registered as a
  GPT-2 effect size without fixing the mapping (h and the effective dimension are unidentified, A2M0 open gap 3).

**Q2. Does the τ²→0 limit reintroduce objective inconsistency under heterogeneous curvature?**
- **Theory.** In the τ² → 0 limit PW is step-proportional weighting of normalised reports, i.e. FedAvg of raw deltas.
  FedAvg's objective inconsistency (the motivation for FedNova) needs heterogeneous objectives. If heterogeneity is
  truly zero, no harm is done.
- **The danger is an *underestimated* τ².** The method's stated input is the start-point estimate
  (`fedlora.tau2` at B = 0). With heterogeneous curvature, gradient dispersion at θ = 0 is not dispersion at θ\*: with
  H_k = λ_kI and θ_k = c/λ_k·1, every ∇F_k(0) is identical (τ̂² = 0) while the optima differ.
- Then PW = step-proportional weights, concentrated on client 0. That gives an F_w-type fixed point far from argmin
  F_π, and the gate (computed with τ̂² = 0) ranks PW first by construction.
- Numerical result: §3.

**Q5. Novelty / prior art (N8).** See §4. The core is this repository's own CHORUS.

## 3. Adversarial instance (Q2/Q3) — results (`scripts/pw_adversarial.py` → `.out`)
**Setup.**
- d = 2 (1 top, 1 lower coordinate); GPT-2 participation law, ρ = 0.703546, (η_s, β) = (1, 0.9), R_HB = 1.00.
- H_k = λ_kI with λ = (λ₀, 1, 1, 1, 1) and θ_k = (c/λ_k)·1, so every ∇F_k(0) is identical. The start-point
  estimate is therefore τ̂² = 0, and the server uses PW(τ̂² = 0, σ̂² = σ²).
- 800 chains × 1500 rounds after 600 burn-in; seed 2000.

Stationary excess F_π − F\* (± s.e.):

| λ₀, σ | model | COVER | top-only | PW(τ̂²=0) | PW / better baseline | gate (iv) picks |
|---|---|---|---|---|---|---|
| 3, 0.3 | M0-lin | 0.0232 | 0.0328 | **0.1003** | 4.3× | PW |
| 3, 0.3 | M0 (drift) | 0.0112 | 0.0153 | **0.0694** | 6.2× | PW |
| 5, 0.3 | M0-lin | 0.0350 | 0.0485 | **0.1292** | 3.7× | PW |
| 5, 0.3 | M0 (drift) | 0.0159 | 0.0197 | **0.0825** | 5.2× | PW |
| 3, 1.0 | M0-lin | 0.0525 | 0.0512 | **0.1068** | 2.1× | PW |
| 3, 1.0 | M0 (drift) | 0.0463 | 0.0365 | **0.0750** | 2.1× | PW |
| 0.3, 0.3 | M0-lin | 0.0239 | 0.0408 | **0.3083** | 12.9× | PW |
| 0.3, 0.3 | M0 (drift) | 0.0229 | 0.0406 | **0.3165** | 13.8× | PW |

All standard errors are ≤ 0.0003.

**Reading.**
- With heterogeneity hidden in curvature, the start-point τ̂² is 0. PW collapses to step-proportional weights, which
  is FedAvg's objective inconsistency (Q2: yes, reintroduced). It loses to *both* baselines by 2–14×.
- The gate (iv) ranks PW first in every case: Ĵ uses τ̂² = 0, and PW is the Ĵ-optimum by construction.
- So "no regret up to estimation error" fails under model misspecification. Here the "estimation error" is not
  |τ̂² − τ²| of a correctly specified model: the J formula itself is wrong (A8 / C-A1 violated).
- The instance is outside Thm C3's assumptions (common H), so it does not falsify (i)–(iii). It does falsify the
  method-level claim that the gate makes PW safe, and it hits exactly the assumption whose GPT-2 status is "almost
  surely violated".
- Not checked: PW with τ² measured at θ\* instead of the start point. The server cannot observe θ\*, so this does not
  rescue implementability.

## 4. Prior art inside this repository (N8): PW at R_HB = 1 *is* CHORUS's memoryless weight rule
02_math/03 Thm 3.1 / Cor 3.2 (CHORUS) gives the per-round BLUP weights
ω_k = π_kλ_k + Λ·w_k/W, with w_k = 1/(v_k + τ²), λ_k = τ²w_k and Λ = 1 − Σ_J π_kλ_k. They minimise
τ²‖a − π‖² + Σ a_k²v_k, with v_k the report variance (σ²/n_k for an n-step report; 03 l.40, l.46).

- **PW's KKT at R = 1.** It reads w_k = h_k(λ + τ²π_k), λ = (1 − τ²Σ_R h_jπ_j)/H_R, which is algebraically the same rule.
- **Numerically** (`method.optimal_weights` vs the CHORUS formula, GPT-2 law, both groups): the maximum difference over
  all metadata values is **2.2e-16** at R = 1, and 0.16 at R = 3.
- **The C.3 MC used R_HB = 1.000 exactly** (`C3_mc_output.txt` l.1; α h = 0.19, β = 0.9). Every PW number in the MC is
  therefore CHORUS-noMem weights on COVER's allocation. It is not evidence for the horizon or participation
  corrections.
- **CHORUS's empirical record is negative** against tuned FedNova + server momentum on the small net (WORKLOG C22: ties
  on F_π, loses about 2 points worst-client; C21; E17–E19, N-E17E19), although with top-only allocation.
- **External prior art to check (primary sources).** Random-effects meta-analysis weights 1/(τ² + v_k)
  (DerSimonian & Laird 1986) and 02_math/02 Prop 3 (FedAvg = inverse-variance in the τ² → 0 limit). The novelty
  claim in METHOD_IDEAS ("heterogeneity-floored precision weight with participation correction") is pre-empted at
  R = 1.
- **What is possibly new:**
  - (a) inflating τ² by the heavy-ball averaging horizon R_HB;
  - (b) the exact participation-moment correction ν (the (R−1)ν term), derived for random reporter sets;
  - (c) applying it per block to the coverage allocation, with the stationary heavy-ball objective as the criterion.

  (a) and (b) vanish at R = 1. So the new content exists only when R ≠ 1, and R is exactly the input that is
  unmeasured and not estimable (Q4).

## 5. Other defects (by file/line)
- **P Step 0 and (iii) require weights that are functions of metadata only (the family 𝒲).** If τ̂², σ̂² are estimated
  online from the same reports, as "estimable online" in S l.59 suggests, the weights become report-dependent. They
  are then outside 𝒲, and the J formula (which uses that weights and reports are independent given ω) no longer holds.
  The estimator must use separate data or a frozen pre-round estimate, and the statement must say so.
- **S l.59 "τ²_g, σ²_g: measured at the start point; estimable online".**
  - `fedlora.tau2` needs full-depth gradients of *every* client, weak ones included, over 16 minibatches each.
    Measuring τ²_low that way at step 0 costs weak devices a full-depth pass, and sketch-style leaks apply.
  - σ² needs within-round minibatch variance: two half-batch gradients, or extra uplink.
  - Neither cost is charged in "Compute, memory and communication: identical to COVER" (S l.18). This is N5.
- **S l.38 assumption list.** C-A1 (H = hI) plus A8 (common H) is the load-bearing restriction, and its empirical
  status is "almost surely violated" (A2M0 S l.107). §3's instance shows what happens when it fails.
- **(i) "the RE-averaged stationary excess" uses constant η (A4).** The GPT-2 metric is a T = 40 transient with
  decaying η_t. No transient optimality is claimed, and the statement's "What this does NOT claim" should say so
  explicitly.
- **Requirement (iv) of GOAL_UPDATE (wins on small nets and GPT-2) is not run.** That is acknowledged. The small-net
  variant must use ρ = 1/2 and no clip (algo_check §3).

## 6. N1–N11 scorecard (provisional)

| test | result |
|---|---|
| N1 derived as an optimum | PASS in M0-lin-RE (KKT correct) |
| N2 information-feasible | **FAIL**: R_HB unmeasured, no estimator; τ̂² at start needs extra full-depth passes |
| N3 non-vacuous guarantee | **FAIL**: (ii) tautological; (iv)'s e unbounded without R; (iii) only quadratic in an unbounded error |
| N4 a guarantee the baselines lack | weak: only "J-optimal"; no instance-level or loss-level property |
| N5 equal cost | **PARTIAL**: aggregation is free; estimating the inputs is not charged |
| N6 fair protocol | not yet (no run) |
| N7 M0 → small net → GPT-2 | M0 only |
| N8 prior art | **FAIL at R = 1** (CHORUS, DerSimonian–Laird); open for R ≠ 1 |
| N9 not a reparametrisation | at R = 1 it *is* CHORUS-noMem on COVER's allocation |
| N10 robust to V/U assumptions | **FAIL** (§3: 2–14× worse than both baselines, and the gate does not catch it) |
| N11 implementation = theory | `method.py` matches S (checked `optimal_weights` against P Steps 2–3) |

## 7. Verdict
- **Thm C3(i)–(iii) as mathematics in M0-lin-RE: SIGN-AFTER-FIXES.**
  1. State that w\* can be negative (it occurs at R = 100, τ²/σ² = 0.01), and either restrict or add the
     constraint w ≥ 0.
  2. Require the input estimates to be independent of the round's reports (membership in 𝒲).
  3. Relabel (ii) as optimality by construction, not "no regret".
  4. Add PW-top-only to every table and to the gate's candidate set.
  5. State constant-η stationarity and say there is no T = 40 claim.
  6. Charge the cost of estimating τ², σ² (N5).
- **C.3 as "the new, proven, implementable method that removes the H/S1 loss": REJECT.**
  - Counterexample (§3): with heterogeneous curvature and the stated start-point τ̂² input, PW is 2–14× worse than
    both COVER and top-only, and gate (iv) selects it.
  - Novelty: at R_HB = 1, the only value the MC tested, PW is exactly this repo's CHORUS memoryless weights (§4;
    identity to 2e-16).
  - Implementability: the part that differs from CHORUS (R ≠ 1) needs R_HB, which is unmeasured and has no estimator
    (Q4).
  - Coverage vs weighting: in S1 the gain is re-weighting, not coverage (Q1).
- **What could survive, for a re-submission.**
  - The horizon-scaled, participation-corrected weights as a *conditional* optimality result with an explicit
    R-estimator inside the guarantee.
  - An honest comparison against CHORUS-noMem and PW-top-only.
  - A robustness statement under heterogeneous curvature (e.g. weights floored at participation-corrected uniform),
    or a gate whose objective is estimated per instance rather than from the random-effects formula.
