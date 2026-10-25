# Claim ledger

Audit date: 2026-10-25. Verdicts apply to the wording and scope in the repository, not merely to its numerical checks. S1 affects the headline; S2 affects a result/number; S3 affects wording. A null severity means no defect. Every entry separates algebra, assumptions and training transfer. Evidence paths are relative to AUDIT unless they begin with code/.

| ID | Location | Verdict | Severity |
|---|---|---|---|
| A02-P1 | 02_math/02_failure_modes.md / Proposition 1 | CORRECT | — |
| A02-P1-wording | 02_math/02_failure_modes.md / Proposition 1, Bound and Hidden dominance | WRONG | S2 |
| A02-T2 | 02_math/02_failure_modes.md / Theorem 2 | OVERSTATED | S1 |
| A02-C2a | 02_math/02_failure_modes.md / Corollary 2a | CORRECT-BUT-IMPRECISE | S3 |
| A02-C2b | 02_math/02_failure_modes.md / Corollary 2b | CORRECT | — |
| A02-C2c | 02_math/02_failure_modes.md / Corollary 2c | OVERSTATED | S2 |
| A02-C2d | 02_math/02_failure_modes.md / Corollary 2d | CORRECT-BUT-IMPRECISE | S1 |
| A02-P3 | 02_math/02_failure_modes.md / Proposition 3 | CORRECT-BUT-IMPRECISE | S3 |
| A02-P4 | 02_math/02_failure_modes.md / Proposition 4 | CORRECT-BUT-IMPRECISE | S3 |
| A03-L1.1 | 02_math/03_chorus.md / Lemma 1.1 | CORRECT | — |
| A03-capacity | 02_math/03_chorus.md / section 1, gradient-SVD initialization | UNSUPPORTED | S1 |
| A03-T3.1 | 02_math/03_chorus.md / Theorem 3.1 | OVERSTATED | S1 |
| A03-C3.2 | 02_math/03_chorus.md / Corollary 3.2 | CORRECT | — |
| A03-C3.3 | 02_math/03_chorus.md / Corollary 3.3 | CORRECT-BUT-IMPRECISE | S2 |
| A03-C3.4 | 02_math/03_chorus.md / Corollary 3.4 | OVERSTATED | S1 |
| A03-memory | 02_math/03_chorus.md / section 4 | OVERSTATED | S2 |
| A03-L5.1 | 02_math/03_chorus.md / Lemma 5.1 | CORRECT-BUT-IMPRECISE | S2 |
| A03-DL | 02_math/03_chorus.md / section 6, tau-squared estimator | OVERSTATED | S2 |
| A04-T1 | 02_math/04_guarantees.md / Theorem 1 | CORRECT-BUT-IMPRECISE | S2 |
| A04-T2 | 02_math/04_guarantees.md / Theorem 2 | OVERSTATED | S1 |
| A04-T3ab | 02_math/04_guarantees.md / Theorem 3(a,b) | CORRECT | — |
| A04-T3c | 02_math/04_guarantees.md / Theorem 3(c) | OVERSTATED | S2 |
| A04-T4 | 02_math/04_guarantees.md / Theorem 4 | CORRECT-BUT-IMPRECISE | S2 |
| A04-T5 | 02_math/04_guarantees.md / Theorem 5, convergence sketch | OVERSTATED | S1 |
| A04-P6 | 02_math/04_guarantees.md / Proposition 6 | CORRECT-BUT-IMPRECISE | S3 |
| A04-P7 | 02_math/04_guarantees.md / Proposition 7 | CORRECT-BUT-IMPRECISE | S3 |
| A06-P6.2 | 02_math/06_early_departure.md / Proposition 6.2 | WRONG | S2 |
| A06-P6.3 | 02_math/06_early_departure.md / Proposition 6.3 | CORRECT-BUT-IMPRECISE | S3 |
| A06-6.9 | 02_math/06_early_departure.md / section 6.9 | OVERSTATED | S2 |
| A07-T7.1 | 02_math/07_coverage_floor.md / Theorem 7.1 | OVERSTATED | S1 |
| A07-C7.1a | 02_math/07_coverage_floor.md / Corollary 7.1a | WRONG | S1 |
| A07-P7.6 | 02_math/07_coverage_floor.md / Proposition 7.6 | OVERSTATED | S1 |
| A07-T7.1prime | 02_math/07_coverage_floor.md / Theorem 7.1′ | OVERSTATED | S1 |
| A07-knownmu | 02_math/07_coverage_floor.md / Theorem 7.1′ and Theorem 7.2, known top mean | WRONG | S2 |
| A07-T7.2 | 02_math/07_coverage_floor.md / Theorem 7.2 | CORRECT-BUT-IMPRECISE | S2 |
| A07-P7.4 | 02_math/07_coverage_floor.md / Proposition 7.4 | CORRECT-BUT-IMPRECISE | S2 |
| A07-P7.3 | 02_math/07_coverage_floor.md / Proposition 7.3 | CORRECT-BUT-IMPRECISE | S1 |
| A07-P7.5-formula | 02_math/07_coverage_floor.md / Proposition 7.5, stationary variance | CORRECT | — |
| A07-P7.5-interpretation | 02_math/07_coverage_floor.md / Proposition 7.5, fixed effective step | WRONG | S1 |
| AP-cap | PROJECT_PLAN.md / sections 6 and 10.3 | CORRECT-BUT-IMPRECISE | S2 |
| AP-examples | PROJECT_PLAN.md / section 13.1 worked examples | CORRECT | — |
| N-C2 | SUBMISSION.md / sections 1, 5.1, 6; WORKLOG C28′,C32 | CORRECT | — |
| N-WP2 | SUBMISSION.md / sections 3 and 5.2–5.4; WORKLOG C39–C42,C45 | CORRECT-BUT-IMPRECISE | S3 |
| N-gap | SUBMISSION.md / section 3, data-rich accuracy gap | WRONG | S2 |
| N-WP3 | SUBMISSION.md / section 5.5; WORKLOG C43 | CORRECT-BUT-IMPRECISE | S2 |
| N-WP3-client | SUBMISSION.md / section 5.5, unique weak device sentence | WRONG | S2 |
| N-slack | SUBMISSION.md / section 5.6; WORKLOG C44 | OVERSTATED | S2 |
| N-C3 | SUBMISSION.md / section 5.7; WORKLOG C46 | CORRECT-BUT-IMPRECISE | S2 |
| N-R4 | SUBMISSION.md / section 3; WORKLOG C37,C45 | CORRECT-BUT-IMPRECISE | S3 |
| N-LM1 | WORKLOG.md / C47–C49 and LM1 result | CORRECT-BUT-IMPRECISE | S1 |
| N-stale | SUBMISSION.md / sections 5.6, 6 item18, 8 item1, Appendix A; README.md / no-large-model statements | WRONG | S3 |
| N-E1E16 | WORKLOG.md / E1–E16 and scoreboard C4–C21 | UNVERIFIABLE | S2 |
| N-E17E19 | WORKLOG.md / E17–E19 and C17,C20–C22,C30 | CORRECT-BUT-IMPRECISE | S3 |
| N-C1 | WORKLOG.md / C1 and C28,C29 | CORRECT-BUT-IMPRECISE | S3 |
| N-K6 | 02_math/07_coverage_floor.md / section 7.3 K6 paragraph; WORKLOG C27 | OVERSTATED | S1 |
| N-K13 | WORKLOG.md / C38 and WP6/K13 | CORRECT-BUT-IMPRECISE | S3 |
| N-Knegative | WORKLOG.md / C31 and K1/K2/K10 | CORRECT-BUT-IMPRECISE | S3 |
| D-payload | 03_design/algorithm_spec.md / section 5; SUBMISSION.md / section 8 item4 and Appendix A | WRONG | S2 |
| D-cost | 03_design/algorithm_spec.md / section 5; SUBMISSION.md / Appendix A | OVERSTATED | S1 |
| D-ckpt | 03_design/algorithm_spec.md / section 5; SUBMISSION.md / sections 1,5.7,8 | UNSUPPORTED | S1 |
| D-memory | 03_design/algorithm_spec.md / section 5; SUBMISSION.md / section 8 item4 | CORRECT-BUT-IMPRECISE | S3 |
| D-server | 03_design/algorithm_spec.md / section 5 overhead table | WRONG | S2 |
| D-api | 01_research/G_tooling_flower_peft.md / Flower and PEFT notes; SUBMISSION.md / Appendix A | CORRECT-BUT-IMPRECISE | S3 |
| P-prereg | WORKLOG.md / PRE-REGISTRATION entries and D1 | UNVERIFIABLE | S2 |
| L01 | SUBMISSION.md / section 7; 01_research/sweep/NOVELTY.md / EmbracingFL | CORRECT-BUT-IMPRECISE | S1 |
| L02 | SUBMISSION.md / section 7; 01_research/sweep/NOVELTY.md / LEFF | CORRECT-BUT-IMPRECISE | S1 |
| L03 | SUBMISSION.md / section 7; 01_research/sweep/NOVELTY.md / InCo | CORRECT-BUT-IMPRECISE | S1 |
| L04 | SUBMISSION.md / section 7; 01_research/sweep/NOVELTY.md / TimelyFL | CORRECT-BUT-IMPRECISE | S1 |
| L05 | SUBMISSION.md / section 7; 01_research/sweep/NOVELTY.md / SA-FL | CORRECT-BUT-IMPRECISE | S1 |
| L06 | SUBMISSION.md / section 7; 01_research/sweep/NOVELTY.md / Every Parameter Matters | CORRECT | — |
| L07 | SUBMISSION.md / section 7; 01_research/sweep/NOVELTY.md / FedRevive | CORRECT-BUT-IMPRECISE | S1 |
| L08 | SUBMISSION.md / section 7; 01_research/sweep/NOVELTY.md / DepthFL | UNVERIFIABLE | S1 |
| L09 | SUBMISSION.md / section 7; 01_research/sweep/NOVELTY.md / FedPLT | CORRECT-BUT-IMPRECISE | S1 |
| L10 | SUBMISSION.md / section 7; 01_research/sweep/NOVELTY.md / Belkin–Hsu–Xu | CORRECT-BUT-IMPRECISE | S1 |
| L11 | SUBMISSION.md / section 7; 01_research/sweep/NOVELTY.md / Donahue–Kleinberg | CORRECT-BUT-IMPRECISE | S1 |
| L12 | SUBMISSION.md / section 7; 01_research/sweep/NOVELTY.md / FedNova | CORRECT-BUT-IMPRECISE | S1 |
| L13 | SUBMISSION.md / section 7; 01_research/sweep/NOVELTY.md / MIFA | CORRECT-BUT-IMPRECISE | S1 |
| L14 | SUBMISSION.md / section 7; 01_research/sweep/NOVELTY.md / FedVARP | CORRECT | — |
| L15 | SUBMISSION.md / section 7; 01_research/sweep/NOVELTY.md / FFA-LoRA | CORRECT-BUT-IMPRECISE | S1 |

## A02-P1 — Factor averaging error equals weighted factor cross-covariance.

**Location:** 02_math/02_failure_modes.md / Proposition 1  
**Verdict:** CORRECT · no defect

**Algebra / derivation.** Expand sum p(B-Bbar)(A-Abar): the two mixed terms each equal Bbar Abar and the final term adds it back. The result is sum pBA-Bbar Abar. Submultiplicativity followed by weighted Cauchy–Schwarz gives the stated norm bound.

**Assumptions / quantifiers.** Common shapes and weights summing to one; no statistical independence required.

**Transfer.** An identity about weight matrices, not prediction error or accuracy.

**Adversarial check.** Unequal rectangular factors and nonuniform p: residual 4.49e-16; bound has positive slack 4.15756.

**Evidence.** scripts/math_and_design_checks.py -> math_design_output.json

## A02-P1-wording — Error is zero only when clients agree; largest local motion necessarily dominates error.

**Location:** 02_math/02_failure_modes.md / Proposition 1, Bound and Hidden dominance  
**Verdict:** WRONG · S2

**Algebra / derivation.** If all A_k=A, unequal B_k still give exactly zero error. Cross-covariance can also cancel across clients. The bound is quadratic in bounded local increments but gives neither monotonic error growth nor an ordering of individual contributions.

**Assumptions / quantifiers.** A common initialization and bounded local gradient increments give an O(eta^2 tau_max^2) upper bound.

**Transfer.** E6a is an observed trend, not an identity forcing accuracy loss.

**Adversarial check.** Shared A and unequal B is an exact counterexample.

**Evidence.** scripts/math_and_design_checks.py -> math_design_output.json

**Exact replacement text:**

The error is bounded by the product of factor dispersions and is at most second order in bounded local updates. Agreement is sufficient, but not necessary, for zero error. Its magnitude need not increase monotonically with local work.

## A02-T2 — FedAvg first-order drift and surrogate objective.

**Location:** 02_math/02_failure_modes.md / Theorem 2  
**Verdict:** OVERSTATED · S1

**Algebra / derivation.** Write Delta_k=-eta tau_k grad F_k(theta)+R_k. Smoothness and bounded local gradients give ||R_k||<=eta^2 L G tau_k(tau_k-1)/2. Independence of selection and local noise gives E Delta=-eta sum tau_k rho_k grad F_k+O(eta^2 tau_max^2 LG). Normalize tau_k rho_k to obtain the first-order mean vector field. This expansion alone does not establish convergence to its exact stationary points at fixed eta.

**Assumptions / quantifiers.** rho already includes p. A bounded-gradient/moment condition and suitable stochastic-approximation step schedule are additional requirements for a limit-point theorem.

**Transfer.** The scoreboard p*tau*rho double-counts p under the document definition. Real schedules also correlate completed work and reporting after crashes.

**Adversarial check.** Two scalar quadratics with eta=.1 have actual FedAvg fixed point .5128205 versus first-order surrogate .5. q=0 yields zero share.

**Evidence.** scripts/math_and_design_checks.py -> math_design_output.json

**Exact replacement text:**

With rho_k=E[p_k I_k/sum_j p_j I_j], the first-order drift is -eta sum_k tau_k rho_k grad F_k. Its normalized weights are proportional to tau_k rho_k. Exact convergence to this surrogate is not established for a fixed local step size; it requires additional stochastic-approximation conditions.

## A02-C2a — Epoch-based work gives quadratic data weights.

**Location:** 02_math/02_failure_modes.md / Corollary 2a  
**Verdict:** CORRECT-BUT-IMPRECISE · S3

**Algebra / derivation.** With all clients present, rho=p and tau_k proportional to n_k, so tau_k rho_k normalized is n_k^2/sum n_j^2. For (.6,.1,.1,.1,.1), .36/(.36+.04)=.9. Enumeration of 16 masks with client 0 always on gives rho0=.76220238 and effective weight .95057222.

**Assumptions / quantifiers.** Requires tau proportional to data size and the stated selection model.

**Transfer.** The actual 40/20/10/4/2 steps divided by 2000/800/600/400/200 are .02/.025/.016667/.01/.01, not constant.

**Adversarial check.** Enumerated all masks; compared actual work/data ratios.

**Evidence.** scripts/math_and_design_checks.py -> math_design_output.json

**Exact replacement text:**

Quadratic data weighting holds in the epoch-based special case tau_k proportional to n_k. The experimental step budgets are not proportional to data size, so their dominance must be calculated from the actual schedule.

## A02-C2b — Uniform nominal weights retain work/availability bias.

**Location:** 02_math/02_failure_modes.md / Corollary 2b  
**Verdict:** CORRECT · no defect

**Algebra / derivation.** Substitute p_k=1/K into rho: rho_k=E[I_k/|S|]. Then the drift coefficients remain tau_k rho_k. Equal nominal weights cancel neither unequal tau nor unequal reporting probability.

**Assumptions / quantifiers.** Same first-order conditions as T2.

**Transfer.** Actual participation-model calculation gives FedAvg-uniform client-0 top weight .623540.

**Adversarial check.** Full participation still leaves tau-weighting; equal tau still leaves availability weighting.

**Evidence.** scripts/math_and_design_checks.py -> math_design_output.json

## A02-C2c — Norm weighting adds a separable tau*gradient factor.

**Location:** 02_math/02_failure_modes.md / Corollary 2c  
**Verdict:** OVERSTATED · S2

**Algebra / derivation.** If gradients are fixed and nonzero, Delta approximately -eta tau g. But the normalizing denominator for norm weighting is itself gradient-dependent and random: E[I_k ||Delta_k||/sum_j I_j ||Delta_j||] cannot generally be expressed using the old rho.

**Assumptions / quantifiers.** Only a heuristic scaling under fixed directions, small local drift, and controlled denominators.

**Transfer.** Does not define a fixed surrogate objective in a nonlinear network.

**Adversarial check.** At a zero gradient the proposed factor vanishes; changing another client norm changes all denominators.

**Evidence.** scripts/math_and_design_checks.py -> math_design_output.json

**Exact replacement text:**

Norm weighting can amplify clients with large local updates. Its first-order coefficient is tau_k E[I_k p_k tau_k ||grad F_k||/sum_j I_j p_j tau_j ||grad F_j||]; it is generally state-dependent and is not the earlier rho multiplied by an independent factor.

## A02-C2d — A top-only client has zero direct lower-block coefficient.

**Location:** 02_math/02_failure_modes.md / Corollary 2d  
**Verdict:** CORRECT-BUT-IMPRECISE · S1

**Algebra / derivation.** The block indicator is identically zero for an uncovered client; its coefficient in the direct blockwise weighted sum is zero. Different block weights need not be the gradient of any single scalar objective: F1=(x^2+z^2)/2, F2=F1+c*x*z, lower observed only from client 1, top from both gives cross-partials 0 and c/2.

**Assumptions / quantifiers.** A direct per-block aggregation statement, not an information-theoretic statement about all history.

**Transfer.** R4 coefficients reproduce, but cross-block information and adaptive trajectories need separate treatment.

**Adversarial check.** Zero lower coefficient and unequal cross-partials tested; adaptive-history counterexample below.

**Evidence.** scripts/math_and_design_checks.py -> math_design_output.json

**Exact replacement text:**

Top-only clients have zero direct coefficient in a lower-block FedNova average. R4 measures this allocation effect. It does not by itself prove impossibility for every server rule or convergence to a single alternative objective.

## A02-P3 — FedAvg equals fixed-effects pooling if precision is data times work.

**Location:** 02_math/02_failure_modes.md / Proposition 3  
**Verdict:** CORRECT-BUT-IMPRECISE · S3

**Algebra / derivation.** Inverse variance weights with v_k=C/(n_k tau_k) normalize to n_k tau_k/sum n_j tau_j, exactly the full-participation first-order FedAvg coefficients.

**Assumptions / quantifiers.** The variance relation is imposed, not inferred from FedAvg; partial participation changes the coefficients.

**Transfer.** An algebraic analogy does not show real gradient measurements have these variances or no heterogeneity.

**Adversarial check.** Equal n, unequal tau; unequal n, equal tau; and q=0 break an unconditional equivalence.

**Evidence.** scripts/math_and_design_checks.py -> math_design_output.json

**Exact replacement text:**

In the full-participation first-order approximation, FedAvg weights coincide with inverse-variance weights if v_k is proportional to 1/(n_k tau_k). This is a statistical analogy, not an assumption enforced by FedAvg.

## A02-P4 — Removing a reporter changes a weighted average by its share times its residual.

**Location:** 02_math/02_failure_modes.md / Proposition 4  
**Verdict:** CORRECT-BUT-IMPRECISE · S3

**Algebra / derivation.** Let P=sum_S p. Agg(S)=p_j Delta_j/P+(P-p_j)Agg(S\j)/P. Subtraction gives (p_j/P)(Delta_j-Agg(S\j)). For common tau and small eta this has the stated gradient form.

**Assumptions / quantifiers.** S\j must be nonempty; perpetual nonzero perturbation requires persistent heterogeneity and nonvanishing step sizes.

**Transfer.** Forgetting/stability outcomes need dynamics and cannot be deduced from this one-step identity.

**Adversarial check.** All client gradients identical gives zero; eta tending to zero removes absolute jitter.

**Evidence.** scripts/math_and_design_checks.py -> math_design_output.json

**Exact replacement text:**

The exact one-step removal identity holds for a nonempty remaining reporting set. Persistent heterogeneity can create participation noise; its absolute magnitude need not persist under decaying step sizes or at coincident gradients.

## A03-L1.1 — Fixed-basis adapter aggregation is exactly linear.

**Location:** 02_math/03_chorus.md / Lemma 1.1  
**Verdict:** CORRECT · no defect

**Algebra / derivation.** For fixed U,V, sum a_k U S_k V^T=U(sum a_k S_k)V^T by distributivity. The same identity for fixed A and variable B gives sum a_k B_k A=(sum a_k B_k)A.

**Assumptions / quantifiers.** Every client must use the identical bases and scaling.

**Transfer.** No statement of linearity of the entire network, nor equality of optimum accuracy to trainable A,B.

**Adversarial check.** Unequal weights and unequal client S; if client bases differ the identity no longer applies.

**Evidence.** Independent distributive-law derivation here; scripts/math_and_design_checks.py factor_covariance

## A03-capacity — Gradient-SVD FFA loses no accuracy and captures the target gradient.

**Location:** 02_math/03_chorus.md / section 1, gradient-SVD initialization  
**Verdict:** UNSUPPORTED · S1

**Algebra / derivation.** A rank-r right singular subspace optimizes the Frobenius projection of the particular sketched matrix. It cannot represent arbitrary later updates outside its row space.

**Assumptions / quantifiers.** Full target-weighted gradient access and persistent suitable subspaces are not guaranteed.

**Transfer.** E16 supports a small measured comparison only. LM sketch uses full-depth gradients from all clients, including weak clients, creating extra startup access.

**Adversarial check.** Choose a later gradient orthogonal to A: its projection is zero.

**Evidence.** scripts/math_and_design_checks.py -> math_design_output.json

**Exact replacement text:**

A shared gradient-SVD basis gives exact matrix aggregation and a good initial rank-r projection for the sketched gradient. No general no-accuracy-loss guarantee is established; E16 is a small empirical capacity comparison.

## A03-T3.1 — EB formula is the posterior mean for the target.

**Location:** 02_math/03_chorus.md / Theorem 3.1  
**Verdict:** OVERSTATED · S1

**Algebra / derivation.** For known Gaussian beta_k~N(0,tau^2 I), independent epsilon_k~N(0,v_k I), set w_k=1/(tau^2+v_k), W=sum observed w, muhat=sum w y/W, lambda=tau^2 w. Conditional client mean is lambda*y+(1-lambda)*muhat; missing clients have mean muhat. Thus target weights are pi_k lambda_k+Lambda w_k/W, Lambda=1-sum observed pi lambda.

**Assumptions / quantifiers.** A flat prior is an improper location prior; the posterior is proper when W>0. Moment assumptions alone imply BLUP, not all-estimator posterior optimality.

**Transfer.** Empirical tau, correlated memory, current-report weights and non-Gaussian gradients void automatic MMSE transfer.

**Adversarial check.** One missing client, nonuniform pi, diffuse Gaussian prior covariance calculation: .30646635 agrees with independent KKT risk .3064663545.

**Evidence.** scripts/math_and_design_checks.py -> math_design_output.json

**Exact replacement text:**

For known independent Gaussian random effects and measurement noise, the displayed estimator is the proper conditional posterior mean under a flat location prior. Under second-moment assumptions alone it is the best linear unbiased predictor with fixed weights.

## A03-C3.2 — Linear risk and constrained optimum.

**Location:** 02_math/03_chorus.md / Corollary 3.2  
**Verdict:** CORRECT · no defect

**Algebra / derivation.** For sum a=1, the unknown mean cancels from sum a y-sum pi theta. Independence yields R(a)=tau^2||a-pi||^2+sum a_k^2 v_k (with a=0 for missing observations). Lagrange differentiation yields (tau^2+v_k)a_k=tau^2 pi_k+c; summing gives c=Lambda/W. This is the displayed omega.

**Assumptions / quantifiers.** Fixed nonrandom coefficients; known variance; zero-mean independent effects/noise.

**Transfer.** Current-data plug-in weights are not covered by this fixed-weight optimization.

**Adversarial check.** KKT residual 5.55e-17 with a missing client and nonuniform pi.

**Evidence.** scripts/math_and_design_checks.py -> math_design_output.json

## A03-C3.3 — Influence ceiling and protection from claimed precision.

**Location:** 02_math/03_chorus.md / Corollary 3.3  
**Verdict:** CORRECT-BUT-IMPRECISE · S2

**Algebra / derivation.** Let w=1/(tau^2+v_k). Rearranging omega_k=[pi_k(1+tau^2 W_-k)+Lambda_-k]w/(w+W_-k). For tau^2>0, w<=1/tau^2, giving omega_k<=pi_k+Lambda_-k/(1+tau^2 W_-k).

**Assumptions / quantifiers.** Other variances and tau must stay fixed. For K=1 the ceiling is 1; tau=0 requires separate limiting treatment.

**Transfer.** An estimated tau can change after a report; this is not full manipulation or Byzantine robustness.

**Adversarial check.** v_k to zero, one observer, and tau to zero.

**Evidence.** scripts/math_and_design_checks.py -> math_design_output.json

**Exact replacement text:**

Holding the other inputs and tau^2>0 fixed, the displayed influence ceiling holds. It need not be strictly below one and does not guarantee robustness when a client can change the estimated hyperparameters.

## A03-C3.4 — Personalized optimal estimators vote to the target EB estimate and inherit coalition stability.

**Location:** 02_math/03_chorus.md / Corollary 3.4  
**Verdict:** OVERSTATED · S1

**Algebra / derivation.** Each personalized posterior mean has own-data coefficient lambda and pooled coefficient 1-lambda. Weighting those means by pi gives the target posterior mean, by linearity of conditional expectation. Equality of these weights to a personalized model-sharing optimum is algebraic; stability of personalized outcomes does not imply stability of a single voted model.

**Assumptions / quantifiers.** The Donahue–Kleinberg utility and personalized allocation are separate assumptions.

**Transfer.** Clients receiving one shared nonlinear model do not receive their individually optimal models.

**Adversarial check.** Two clients with different preferred means generally prefer different personalized shrinkage estimates.

**Evidence.** scripts/math_and_design_checks.py -> math_design_output.json

**Exact replacement text:**

Under the matching random-effects model the personalized optimal linear estimates have the same shrinkage form, and their pi-weighted average is the target EB estimate. Coalition stability of personalized model-sharing does not establish coalition stability of one shared aggregate.

## A03-memory — Kalman/Joseph memory variance is calibrated gradient uncertainty.

**Location:** 02_math/03_chorus.md / section 4  
**Verdict:** OVERSTATED · S2

**Algebra / derivation.** For independent unbiased prior error variance Pminus and new noise v, combining with gain K gives Pplus=(1-K)^2 Pminus+K^2 v; minimizing gives K=Pminus/(Pminus+v). Adding independent zero-mean process noise Q gives Pminus=Pplus_old+Q.

**Assumptions / quantifiers.** Curvature-induced drift is not automatically independent zero-mean process noise; errors are correlated through common iterates. Block movement alone can omit effects of other blocks.

**Transfer.** The secant-q rule is a heuristic uncertainty model, not calibrated Bayesian filtering in this training loop.

**Adversarial check.** At identical snapshot/current theta, nonzero stored estimation error remains; coupled Hessian permits gradient change from another block.

**Evidence.** scripts/math_and_design_checks.py -> math_design_output.json

**Exact replacement text:**

The Joseph update is exact for the stated independent unbiased linear-noise model. In training, q times displacement is a drift-uncertainty heuristic; its calibration and cross-block error correlations require validation.

## A03-L5.1 — SGD transmits static bias and fresh noise differently.

**Location:** 02_math/03_chorus.md / Lemma 5.1  
**Verdict:** CORRECT-BUT-IMPRECISE · S2

**Algebra / derivation.** For e_next=(1-eta h)e-eta(b+epsilon), stationary mean is -b/h and centered variance C=(1-eta h)^2 C+eta^2 v, hence C=eta v/[h(2-eta h)]. Multiplying MSE by h^2 gives b^2+eta h v/(2-eta h), approximately b^2+(eta h/2)v.

**Assumptions / quantifiers.** Scalar quadratic, iid innovations, 0<eta h<2, fixed bias.

**Transfer.** Staleness is not generally a constant bias and momentum needs a different factor. Implemented clipping prevents exact c->0 below its floor.

**Adversarial check.** eta h approaches 2 gives divergent variance; beta=0 matches the later heavy-ball formula.

**Evidence.** scripts/math_and_design_checks.py -> math_design_output.json

**Exact replacement text:**

In a stable scalar quadratic with fixed bias and iid gradient noise, the exact noise factor is eta h/(2-eta h), approximately eta h/2 for small eta h. Using this factor for nonlinear staleness-aware aggregation is heuristic.

## A03-DL — DerSimonian–Laird moments and claimed dimension-based precision.

**Location:** 02_math/03_chorus.md / section 6, tau-squared estimator  
**Verdict:** OVERSTATED · S2

**Algebra / derivation.** For u_k=1/v_k and weighted mean, Q=sum u_k(y_k-ybar_u)^2 has E Q=(K-1)+tau^2[sum u-sum u^2/sum u]. Dividing Q-(K-1) by that denominator is unbiased before positive-part clipping. With equal v and D independent coordinates, relative SD is sqrt(2/[D(K-1)])*(tau^2+v)/tau^2.

**Assumptions / quantifiers.** K>=2, positive v, independent coordinates for the quoted precision. Clipping introduces upward bias; correlated coordinates reduce effective D.

**Transfer.** At low heterogeneity a large dimension alone does not ensure a precise estimate.

**Adversarial check.** K=5,D=64,v=1,tau^2=.01 gives relative SD 8.927 rather than .0884; K=1 denominator zero.

**Evidence.** scripts/math_and_design_checks.py -> math_design_output.json

**Exact replacement text:**

The untruncated method-of-moments estimator uses the displayed DL denominator. Its precision depends on measurement noise and coordinate dependence; for equal variances and independent Gaussian coordinates its relative SD is sqrt(2/[D(K-1)])(1+v/tau^2). Positive-part clipping is biased.

## A04-T1 — Factorized influence, saturation and asymptotic fairness.

**Location:** 02_math/04_guarantees.md / Theorem 1  
**Verdict:** CORRECT-BUT-IMPRECISE · S2

**Algebra / derivation.** The factorization and ceiling follow from A03-C3.3. As all v_k/tau^2 tend to zero with every client represented, lambda_k tends to one, Lambda tends to zero and omega tends to pi.

**Assumptions / quantifiers.** tau^2>0, fixed other inputs; strict ceiling needs other informative clients.

**Transfer.** A permanent nonzero staleness variance or a variance/c-factor floor can prevent the stated limit.

**Adversarial check.** K=1 and simultaneous tau^2=v->0 invalidate unconditional strictness/fairness wording.

**Evidence.** scripts/math_and_design_checks.py -> math_design_output.json

**Exact replacement text:**

The ceiling is conditional on fixed positive tau^2 and the other inputs. Recovery of pi requires every v_k/tau^2 to vanish and every target client to be represented; it is not guaranteed by learning-rate decay alone.

## A04-T2 — MMSE, BLUP and excess risk.

**Location:** 02_math/04_guarantees.md / Theorem 2  
**Verdict:** OVERSTATED · S1

**Algebra / derivation.** Use A03-T3.1 for Gaussian posterior MMSE and A03-C3.2 for BLUP. For H=tau^2 I+diag(v), expansion around omega gives R(a)-R(omega)=(a-omega)^T H(a-omega), since the linear term is proportional to sum(a-omega)=0.

**Assumptions / quantifiers.** All-estimator statement requires Gaussian conditional model; the quadratic identity concerns fixed linear unbiased coefficients.

**Transfer.** Adaptive plug-in weights and dependent memories are outside this proof.

**Adversarial check.** Nonuniform pi with missing reports gives excess-risk residual 2.22e-16; skewed location family defeats universal MMSE claim.

**Evidence.** scripts/math_and_design_checks.py -> math_design_output.json

**Exact replacement text:**

The Gaussian conditional posterior mean is MMSE. With only the stated moments, omega is optimal among fixed linear unbiased estimators, and their excess risk is (a-omega)^T(tau^2 I+diag v)(a-omega).

## A04-T3ab — Delegated-mass L1 and chi-squared bounds.

**Location:** 02_math/04_guarantees.md / Theorem 3(a,b)  
**Verdict:** CORRECT · no defect

**Algebra / derivation.** Write omega-pi=-d+Lambda w/W with d_k=pi_k(1-lambda_k), sum d=Lambda. Triangle inequality gives ||omega-pi||1<=2Lambda. For pi_min>0, sum(omega-pi)^2/pi<=||omega-pi||1^2/pi_min<=4Lambda^2/pi_min.

**Assumptions / quantifiers.** Include missing clients with lambda=0 and positive pi on the target support.

**Transfer.** A bound on coefficient mismatch, not a proof of empirical objective convergence.

**Adversarial check.** Nonuniform pi with a missing client: .66936<=1.3267. pi_min=0 makes the chi bound undefined.

**Evidence.** scripts/math_and_design_checks.py -> math_design_output.json

## A04-T3c — The mismatch floor vanishes as variances vanish.

**Location:** 02_math/04_guarantees.md / Theorem 3(c)  
**Verdict:** OVERSTATED · S2

**Algebra / derivation.** The sufficient limit is v_k/tau^2->0, making every lambda->1. v->0 alone is insufficient if tau^2 also goes to zero; at tau=0 weights remain normalized inverse variance rather than general pi.

**Assumptions / quantifiers.** Complete coverage and compatible joint limits are needed.

**Transfer.** The code has positive numerical floors and staleness need not vanish.

**Adversarial check.** Take tau^2=v_k tending to zero with nonuniform pi; lambda stays 1/2.

**Evidence.** scripts/math_and_design_checks.py -> math_design_output.json

**Exact replacement text:**

The mismatch bound vanishes if all target clients are represented and max_k v_k/tau^2 tends to zero. No exact vanishing claim follows from v_k->0 without controlling tau^2 and implementation floors.

## A04-T4 — Dropout coefficient and aggregate perturbation bounds.

**Location:** 02_math/04_guarantees.md / Theorem 4  
**Verdict:** CORRECT-BUT-IMPRECISE · S2

**Algebra / derivation.** KKT equations at variances v and v+Delta v_j, subtracted and dotted with d=omega_new-omega_old, give tau^2||d||^2<=|Delta v_j| omega_old,j |d_j| and hence ||d||<=omega_old,j|Delta v_j|/tau^2. Add the changed measurement term and use Cauchy–Schwarz for the aggregate bound.

**Assumptions / quantifiers.** Positive tau^2 and all other inputs fixed. Finite nonnegative variances keep the quadratic convex.

**Transfer.** A real dropout can change muhat,tau estimates,memory and reporting simultaneously; fresh stochastic noise does not disappear at a stationary point.

**Adversarial check.** Independent searches found maximum full-bound ratio .92677; tau=0 gives no stated bound.

**Evidence.** scripts/math_and_design_checks.py -> math_design_output.json

**Exact replacement text:**

The perturbation bound applies when one variance and its measurement change while the other model inputs remain fixed and tau^2>0. Stationarity alone does not make stochastic report noise vanish.

## A04-T5 — Nonconvex convergence with vanishing error floor for the implementation.

**Location:** 02_math/04_guarantees.md / Theorem 5, convergence sketch  
**Verdict:** OVERSTATED · S1

**Algebra / derivation.** A descent proof can work under an explicit filtration: decompose the estimate into target gradient, conditional bias and martingale innovation; apply smoothness, Young inequalities and the chi mismatch bound, then telescope. The claimed small-mismatch condition makes gamma/4-(9gamma/4)chi(beta_dissim^2-1)>=gamma/8, consistent with the sketch constants. The proof does not establish those conditional-error properties for reused memories and current-report plug-in weights.

**Assumptions / quantifiers.** Need predictable/lagged weights or a new bias analysis, bounded relevant moments/local drift, calibrated bias/variance bounds, and a step schedule that drives all floor terms to zero. A1–A3 alone are insufficient.

**Transfer.** WORKLOG C15 correctly says sketch; treating it as a proved convergence guarantee elsewhere is unjustified.

**Adversarial check.** Current y changes tauhat and omega, so E[omega(y)epsilon|past] need not be zero. Persistent drift/noise floors survive eta decay.

**Evidence.** Independent descent/KKT analysis in this entry; code/chorus.py data-dependent hyperparameters; WORKLOG C15/E9

**Exact replacement text:**

Theorem 5 is a conditional convergence sketch for predictable coefficients and explicitly bounded bias, variance and local-drift errors. These conditions have not been proved for the implemented plug-in memory estimator, so no convergence theorem for that implementation is claimed.

## A04-P6 — Normalized innovation statistic has expectation near one.

**Location:** 02_math/04_guarantees.md / Proposition 6  
**Verdict:** CORRECT-BUT-IMPRECISE · S3

**Algebra / derivation.** For independent centered innovation components with total variance D(Pminus+v), E||innovation||^2/[D(Pminus+v)]=1. Mean bias adds ||bias||^2/[D(Pminus+v)].

**Assumptions / quantifiers.** Known/calibrated variances and independent unbiased prior/new errors.

**Transfer.** The statistic cannot distinguish dishonesty, distribution shift, curvature drift and variance misspecification.

**Adversarial check.** A nonzero mean innovation raises its expectation even with honest reports.

**Evidence.** Independent second-moment derivation here

**Exact replacement text:**

The normalized innovation has expectation one under independent unbiased errors and calibrated variances. Departures from one diagnose model mismatch, not a specific cause such as client dishonesty.

## A04-P7 — Memoryless EB sufficient statistics support secure aggregation.

**Location:** 02_math/04_guarantees.md / Proposition 7  
**Verdict:** CORRECT-BUT-IMPRECISE · S3

**Algebra / derivation.** muhat=sum w y/sum w; weighted dispersion follows from sum w||y||^2-||sum wy||^2/sum w. DL also requires counts and sums of squared precisions. These are sums and can be securely aggregated.

**Assumptions / quantifiers.** Use the complete listed statistics, positive denominators and common block layouts.

**Transfer.** Does not implement secure aggregation of per-client persistent memory; arbitrary per-client diagnostics need access or additional protocols.

**Adversarial check.** Only one reporter makes DL undefined; secure sums do not reveal the per-client histories needed by CHORUS.

**Evidence.** Independent sufficient-statistic expansion here

**Exact replacement text:**

The memoryless estimator can be computed from secure sums, including reporter counts and the required precision moments. This is not a secure-aggregation implementation of the full per-client memory algorithm.

## A06-P6.2 — Curvature-corrected memory error equals the integrated Hessian mismatch.

**Location:** 02_math/06_early_departure.md / Proposition 6.2  
**Verdict:** WRONG · S2

**Algebra / derivation.** For stored m at snapshot theta0, predicted m+Hhat(theta-theta0), the error is [m-grad F(theta0)]+integral_0^1[Hhat-H(theta0+t d)]d dt. The first term is omitted unless memory is exact.

**Assumptions / quantifiers.** Exact snapshot gradients are stronger than noisy stored gradients.

**Transfer.** The identity cannot establish accurate memory from an inaccurate initial snapshot.

**Adversarial check.** theta=theta0=0, true gradient=0, stored memory=1: actual error magnitude 1, claimed displacement error 0.

**Evidence.** scripts/math_and_design_checks.py -> math_design_output.json

**Exact replacement text:**

The prediction error equals the snapshot estimation error plus the integrated Hessian approximation error. The displacement-only bound applies only when the stored snapshot gradient is exact.

## A06-P6.3 — Staleness half-weight radius.

**Location:** 02_math/06_early_departure.md / Proposition 6.3  
**Verdict:** CORRECT-BUT-IMPRECISE · S3

**Algebra / derivation.** lambda=tau^2/(tau^2+P+kappa||d||^2/D) is at least 1/2 when P+kappa||d||^2/D<=tau^2. Since omega_k>=pi_k lambda_k, this is sufficient for omega_k>=pi_k/2. For kappa>0 and P<=tau^2 the Euclidean radius is sqrt(D*(tau^2-P)/kappa). Replacing q by r at identical P and tau enlarges that radius by sqrt(q/r).

**Assumptions / quantifiers.** Hold tau,P and curvature surrogate fixed; if P>tau^2 there is no such radius, if kappa=0 treat directly.

**Transfer.** Not a necessary condition because delegated mass can increase omega; not a guarantee of indefinite memory retention.

**Adversarial check.** P>tau^2, kappa=0 and nonzero delegated mass.

**Evidence.** Independent inequality derivation here

**Exact replacement text:**

For fixed tau^2,P and kappa>0 with P<=tau^2, ||theta-theta_snapshot||<=sqrt(D*(tau^2-P)/kappa) is sufficient for omega_k>=pi_k/2. It is not necessary, and changing uncertainty estimates invalidate an unconditional lifetime interpretation.

## A06-6.9 — Departure experiments and diagonal-curvature interpretation.

**Location:** 02_math/06_early_departure.md / section 6.9  
**Verdict:** OVERSTATED · S2

**Algebra / derivation.** Curvature transport is exact for a quadratic with its exact Hessian, which need not be diagonal. A diagonal surrogate can fail through unmodeled cross-coordinate curvature and snapshot error.

**Assumptions / quantifiers.** The diagonal toy is favorable by construction; synthetic-network results do not characterize all architectures.

**Transfer.** The negative small-net results are on file as rounded summaries, not per-seed raw outputs for E10–E13.

**Adversarial check.** A dense quadratic with exact H gives perfect transport; diagonalness is not necessary.

**Evidence.** code/results/toy_sim_v4_departure.txt, smallnet_e10_departure.txt, smallnet_e11_exit_summary.txt; independent quadratic argument

**Exact replacement text:**

Curvature and exit-summary memory worked on the favorable diagonal toy but did not retain the unique departing domain in the recorded small-net experiments. These results do not establish that such methods can work only near diagonal curvature.

## A07-T7.1 — Every coverage-restricted estimator has the displayed covariance floor.

**Location:** 02_math/07_coverage_floor.md / Theorem 7.1  
**Verdict:** OVERSTATED · S1

**Algebra / derivation.** Fix theta, an observed set N of size n>=1, and known common positive-definite Sigma. Under Gaussian offsets and a flat location prior, mu|x_N~N(xbar,Sigma/n). The target conditional mean is sum_N pi_k x_k+Pi_out xbar. Its conditional covariance is Sigma[sum_Out pi_k^2+Pi_out^2/n], because missing residuals are independent of the posterior mean uncertainty. Conditional MSE of any estimator is this trace plus its squared distance to the posterior mean. The same mean works for non-isotropic common Sigma. This is a posterior statement, not an expectation under a normalized flat prior.

**Assumptions / quantifiers.** Gaussianity is essential for all-estimator optimality from covariance alone. With only second moments the same formula is the best linear unbiased risk. Singular covariance requires a support-aware prior; heteroscedastic clients change generalized least squares weights.

**Transfer.** This calculation is fixed-parameter; it does not make a sequential-history theorem.

**Adversarial check.** Exact Exp(1)-1 offsets, K=5,n=4,pi=.2: unbiased equivariant muhat=1+min x-1/n gives risk .0425 < .05. MC .04212294 (SE .00020723). Even Gaussian pointwise any-estimator risk at mu=0 can be .04 using missing mean zero.

**Evidence.** scripts/coverage_floor_counterexample.py -> coverage_floor_counterexample_output.json; independent posterior derivation here

**Exact replacement text:**

At a fixed parameter and fixed coverage set, with iid Gaussian offsets of known common covariance Sigma and a flat location prior interpreted through its proper conditional posterior, the minimum posterior squared-error risk is tr(Sigma)[sum_Out pi_k^2+Pi_out^2/n]. It is attained by sum_N pi_k x_k+Pi_out xbar_N. Under second-moment assumptions only, this is a best-linear-unbiased risk statement; it is not a pointwise lower bound for every estimator.

## A07-C7.1a — FedNova plus any blockwise optimizer keeps the same floor through training history.

**Location:** 02_math/07_coverage_floor.md / Corollary 7.1a  
**Verdict:** WRONG · S1

**Algebra / derivation.** For fixed theta, the renormalized covered mean has error sum_N Pi_out*(pi_k/Pi_N)*beta_k-sum_Out pi_k beta_k, with risk tr(Sigma)[sum_Out pi_k^2+Pi_out^2 sum_N(pi_k/Pi_N)^2]. Cauchy–Schwarz gives sum_N(pi_k/Pi_N)^2>=1/n. This static algebra is correct. The history extension is not: construct F_k(x,z)=.5(x^2+z^2)+c*x*z+b_k(x+z), b_k iid N(0,1), c=.5. Client1 trains both blocks; client 2 only z. At theta0=0, an exact uniform FedNova step gives x1=-eta b1 and z1=-eta(b1+b2)/2. Lower reports r0=b1 and r1=(1-eta)b1+c*z1 reveal z1=(r1-(1-eta)r0)/c. Thus the target current lower gradient -eta*r0+c*z1-z1/eta is known exactly from lower report history, although client 2 never reports x.

**Assumptions / quantifiers.** At every fixed theta the offsets are iid Gaussian with common variance. Adaptive theta and cross-block dynamics violate the proof step claiming the history reveals no more than current lower reports.

**Transfer.** Specific fixed-parameter posterior floors do not imply a T-invariant training error or loss floor for momentum/Adam. The example breaks the information-class proof; it does not claim that ordinary FedNova itself achieves the reconstructed zero error.

**Adversarial check.** At eta=.1, a lower-history-measurable estimator has squared error 1.65e-30 versus nominal fixed-theta floor .5. The objectives are smooth strongly convex since |c|<1.

**Evidence.** scripts/math_and_design_checks.py -> math_design_output.json

**Exact replacement text:**

The fixed-parameter theorem does not extend automatically to adaptive training histories. No universal T-independent floor for FedNova, momentum or Adam is established here. Such a result requires an explicit sequential information model that rules out information conveyed through the shared trajectory.

## A07-P7.6 — Fixed-point gradient identity and loss-slack bounds.

**Location:** 02_math/07_coverage_floor.md / Proposition 7.6  
**Verdict:** OVERSTATED · S1

**Algebra / derivation.** Partition pi into N and Out: grad_b Fpi=(1-Pi_out)grad_b FN+Pi_out grad_b FOut. If grad_b FN=0, this equals Pi_out grad_b FOut. For the lower-only function f with top fixed, L-smoothness gives f(x)-inf f>=||grad f(x)||^2/(2L) by taking x-grad/L. A lower-block PL condition ||grad f||^2>=2mu(f-inf f) gives slack<=||grad f||^2/(2mu). Directions/constants are correct.

**Assumptions / quantifiers.** The actual covered-block field must use pi-normalized weights and be stationary; availability-normalized weights generally differ. PL must hold for the restricted objective, not merely be assumed globally without transfer.

**Transfer.** A finite-run refit is only an achieved decrease, not the true infimum; a small gradient does not imply small slack without PL.

**Adversarial check.** For 1+cos x at x=0, gradient zero but slack2. Quadratic h=3,x=2 gives both bounds6. Measured residual norm ratios .38–.80 do not establish approximate equality.

**Evidence.** scripts/math_and_design_checks.py -> math_design_output.json

**Exact replacement text:**

At a point where the pi-normalized covered-client lower gradient is zero, the partition identity reduces as stated. The smoothness lower bound and restricted-PL upper bound apply to the lower-only objective. Availability-biased iterates and finite refits do not establish those hypotheses or a loss floor for the actual training process.

## A07-T7.1prime — All observed reports leave a top-conditioned Schur-complement floor.

**Location:** 02_math/07_coverage_floor.md / Theorem 7.1′  
**Verdict:** OVERSTATED · S1

**Algebra / derivation.** Giving mu and Sigma to an estimator can only reduce Bayes risk. For iid Gaussian clients whose missing lower blocks are paired only with top observations, conditional missing residual covariance is Sigma_bb-Sigma_bt Sigma_tt^+ Sigma_tb. Summing independent residuals with pi weights gives sum_Out pi_k^2 tr(Sigma_b|t). For a general nested allocation, replace t by every observed coordinate O_k for that client. Total variance does not justify ignoring observed intermediate blocks.

**Assumptions / quantifiers.** Joint Gaussianity, known covariance oracle for the lower bound, no extra informative histories and the specified observation sets. Zero cross-covariance implies independence only under Gaussianity.

**Transfer.** Global-norm clipping of a truly restricted static observation cannot create missing information; this is not a proof covering all actual sequential/clipped training.

**Adversarial check.** SPD three-block Gaussian example beta_low=z+e, beta_mid=z, independent top, Var(e)=.01: missing client observed mid/top yields risk .005 versus stated top-only .2525. Non-Gaussian top=X,low=X^2-1 has zero covariance but exact nonlinear predictability. Singular Sigma_tt is handled by pseudoinverse.

**Evidence.** scripts/math_and_design_checks.py -> math_design_output.json

**Exact replacement text:**

In the static jointly Gaussian oracle model, the all-observations residual floor is sum_Out pi_k^2 tr(Sigma_bb-Sigma_bO_k Sigma_O_kO_k^+ Sigma_O_kb), where O_k contains every coordinate observed for missing client k. The top-only expression applies only when those clients reveal top coordinates alone. No sequential all-rules impossibility follows.

## A07-knownmu — Knowing the top mean leaves the original common-mean penalty unchanged.

**Location:** 02_math/07_coverage_floor.md / Theorem 7.1′ and Theorem 7.2, known top mean  
**Verdict:** WRONG · S2

**Algebra / derivation.** If mu_t is known, regress x_b-A(x_t-mu_t) on an intercept, A=Sigma_bt Sigma_tt^+. Its residual covariance is Sigma_b|t, so posterior covariance of mu_b becomes Sigma_b|t/n, not Sigma_bb/n. Other observation patterns yield other posterior covariances.

**Assumptions / quantifiers.** Known versus unknown top mean must be fixed consistently.

**Transfer.** Oracle residual optimality is distinct from unknown-mean/estimated-covariance attaining risk.

**Adversarial check.** Sigma_bb=Sigma_tt=1,corr=.8,n=4: mean variance .36/4=.09, not .25.

**Evidence.** scripts/math_and_design_checks.py -> math_design_output.json

**Exact replacement text:**

When mu_t is known and paired observations are available, estimating mu_b after residualizing on the top block uses covariance Sigma_b|t/n. The original Sigma_bb/n mean penalty is not generally unchanged.

## A07-T7.2 — Known-covariance borrowing is the optimal residual predictor.

**Location:** 02_math/07_coverage_floor.md / Theorem 7.2  
**Verdict:** CORRECT-BUT-IMPRECISE · S2

**Algebra / derivation.** For centered vectors, minimize E||beta_b-A beta_t||^2. Completing the square gives tr Sigma_bb-2tr A Sigma_tb+tr A Sigma_tt A^T, minimized at A=Sigma_bt Sigma_tt^+ on its support. Residual covariance is the Schur complement. Gaussian conditioning makes this the conditional mean among all predictors; with only covariances it is the best linear predictor.

**Assumptions / quantifiers.** True centered offsets and known covariance; rank support respected. Attaining the oracle residual term does not automatically attain unknown-mean total risk.

**Transfer.** Actual ridge maps fit noisy estimated/centered offsets with few clients.

**Adversarial check.** Singular top covariance: theoretical residual trace5; independent Gaussian MC5.0146. Non-Gaussian zero-covariance example shows nonlinear improvement is possible.

**Evidence.** scripts/math_and_design_checks.py -> math_design_output.json

**Exact replacement text:**

For known centered offsets and covariance, the Schur-complement map is optimal among linear predictors and among all predictors in the Gaussian model. It attains the oracle missing-offset residual risk; mean and covariance estimation contribute additional error.

## A07-P7.4 — Finite-n borrowing risk and threshold.

**Location:** 02_math/07_coverage_floor.md / Proposition 7.4  
**Verdict:** CORRECT-BUT-IMPRECISE · S2

**Algebra / derivation.** Let X have n iid N(0,I_r) rows, Y=XB^T+E with independent zero-mean Gaussian row noise covariance Sigma_e and an independent test x. For n>=r+2, Bhat-B=E^T X(X^T X)^-1 and E tr[(X^T X)^-1]=r/(n-r-1). Held-out prediction risk including new noise is tr Sigma_e[1+r/(n-r-1)]=tr Sigma_e(n-1)/(n-r-1). With signal+noise trace V and tr Sigma_e=(1-R^2)V, compare with V to get R^2>r/(n-1). For n<=r-2, row-space projection leaves signal error (1-n/r)||B||F^2 and noise contribution tr Sigma_e[1+n/(r-n-1)].

**Assumptions / quantifiers.** No intercept estimated, true centered offsets, isotropic whitened rank-r Gaussian features, independent fitting/test clients, unregularized minimum norm. Divergent expectation around interpolation assumes positive residual noise.

**Transfer.** Leave-one-client-out empirical R^2>0 for ridge/estimated offsets is not the exact population threshold theorem.

**Adversarial check.** r3 n1/7/15 predicted3.02667/1.6/1.01818; MC3.05617/1.60000/1.01277 within MC uncertainty. Noiseless n=r exactly recovers, so no universal infinite peak.

**Evidence.** scripts/math_and_design_checks.py -> math_design_output.json

**Exact replacement text:**

For iid whitened Gaussian rank-r predictors, true centered offsets, independent additive residuals and held-out clients, unregularized least squares with n>=r+2 has risk (1-R^2)(n-1)/(n-r-1) times total response variance. The population threshold is R^2>r/(n-1). The implemented ridge cross-validation guard is a heuristic related to, but not equal to, this result; the interpolation divergence requires positive residual noise.

## A07-P7.3 — Equal-cost full-depth versus top-only crossover.

**Location:** 02_math/07_coverage_floor.md / Proposition 7.3  
**Verdict:** CORRECT-BUT-IMPRECISE · S1

**Algebra / derivation.** Under the proxy, top-only risk is Dlow*tau_low^2+Dtop*vtop/(sR). With full cost twice top cost, full risk is 2(Dlow*vlow+Dtop*vtop)/(sR). Subtraction gives the claimed threshold (2Dlow*vlow+Dtop*vtop)/(s Dlow tau_low^2). For general c=ctop/cfull, threshold is [Dlow*vlow+(1-c)Dtop*vtop]/[c*s*Dlow*tau_low^2].

**Assumptions / quantifiers.** Stationary independent noise, an actual persistent bias term, a common effective horizon and compatible curvature units; s>0,tau_low^2>0.

**Transfer.** Real Hessians, changing offsets, asymmetric noise and nonstationary lr decay are not covered. Equal compute is a separate measurement claim.

**Adversarial check.** tau_low^2=0 gives no finite bias crossover; c=1 removes the top-step cost; unequal block curvature requires 1/h_b^2 weighting.

**Evidence.** scripts/math_and_design_checks.py -> math_design_output.json

**Exact replacement text:**

The crossover is exact for the stated stationary bias–variance proxy with a 2:1 step-cost ratio. For c=ctop/cfull use [Dlow*vlow+(1-c)Dtop*vtop]/[c*s*Dlow*tau_low^2]. It does not by itself predict nonlinear training gains or establish equal measured FLOPs.

## A07-P7.5-formula — Heavy-ball stationary horizon formula.

**Location:** 02_math/07_coverage_floor.md / Proposition 7.5, stationary variance  
**Verdict:** CORRECT · no defect

**Algebra / derivation.** Write e_t=(1+beta-alpha h)e_(t-1)-beta e_(t-2)-alpha epsilon_t. With a=1+beta-alpha h, lag-one covariance c1=a c0/(1+beta). Yule–Walker gives c0=a^2 c0+beta^2 c0-2a beta c1+alpha^2 v, hence c0=alpha v(1+beta)/[(1-beta)h(2(1+beta)-alpha h)]. The static bias mean is -b/h. Equating c0 to v/(h^2 R) gives the stated R.

**Assumptions / quantifiers.** |beta|<1 and 0<alpha h<2(1+beta), iid noise, scalar fixed curvature.

**Transfer.** A local quadratic stationary calculation, not an empirical convergence theorem.

**Adversarial check.** Independent discrete Lyapunov solutions agree; beta=0 reduces to (2-alpha h)/(alpha h); beta=1 has no stationary variance.

**Evidence.** scripts/math_and_design_checks.py -> math_design_output.json

## A07-P7.5-interpretation — Momentum at fixed effective step does not lengthen the horizon.

**Location:** 02_math/07_coverage_floor.md / Proposition 7.5, fixed effective step  
**Verdict:** WRONG · S1

**Algebra / derivation.** Substitute alpha=alpha_eff(1-beta): R=2/(alpha_eff h)-(1-beta)/(1+beta). Derivative with respect to beta is 2/(1+beta)^2>0. For beta in [0,1) the increase from beta=0 is less than one; the leading small-step term is unchanged.

**Assumptions / quantifiers.** Hold alpha_eff, not alpha, fixed and remain stable. Even monotonic shortening at fixed raw alpha is not universal over the entire stability region.

**Transfer.** The qualitative correction in the paper is itself mathematically false, though the improvement is small at small effective steps.

**Adversarial check.** alpha_eff*h=.1 gives R19,19.666667,19.947368 for beta 0,.5,.9. At raw alpha*h1.5, beta 0->.2 increases R .3333->.4.

**Evidence.** scripts/math_and_design_checks.py -> math_design_output.json

**Exact replacement text:**

At fixed effective step alpha_eff=alpha/(1-beta), momentum increases the exact horizon from 2/(alpha_eff h)-1 toward 2/(alpha_eff h), by less than one for 0<=beta<1. It leaves the leading small-step term unchanged; it does not provide an arbitrarily long horizon at a fixed effective step.

## AP-cap — Capped weights c_i=min(kappa,lambda p_i), kappa=gamma/|S|.

**Location:** PROJECT_PLAN.md / sections 6 and 10.3  
**Verdict:** CORRECT-BUT-IMPRECISE · S2

**Algebra / derivation.** For p_i>0 and gamma>=1, f(lambda)=sum min(kappa,lambda p_i) increases continuously from zero to |S|kappa>=1. A solution exists and the vector c is unique. With gamma=1, any sufficiently large lambda gives the same uniform vector, so lambda itself need not be unique. gamma<1 is infeasible.

**Assumptions / quantifiers.** Recompute on the intended reporting set; empty set and zero p require explicit handling.

**Transfer.** The harness caps population p first then renormalizes reporters, which is a different allocation than recapping each reporting set.

**Adversarial check.** p=(.8,.2),gamma 1: every lambda>=2.5 gives c=(.5,.5).

**Evidence.** scripts/math_and_design_checks.py -> math_design_output.json

**Exact replacement text:**

For positive p and gamma>=1 the capped weight vector is unique. The multiplier need not be unique when gamma=1. Apply the cap to the specified reporting set; pre-capping the full population and renormalizing later is a different rule.

## AP-examples — A1/A2/A3/A5 weights and step-normalized noise examples.

**Location:** PROJECT_PLAN.md / section 13.1 worked examples  
**Verdict:** CORRECT · no defect

**Algebra / derivation.** Using p=(.6,.1,.1,.1,.1), tau=(40,20,20,10,5): normalize p*tau for A1, tau for A2, and capped-p*tau for A3. The cap with gamma 1.5 is (.3,.175,.175,.175,.175). A5 cancels local work in the per-step reports and uses tau_eff=sum c*tau=21.625. If report noise scales 1/sqrt(tau), final coefficients are c*tau_eff/sqrt(tau).

**Assumptions / quantifiers.** These are the plan example inputs, not the experimental step/data vectors.

**Transfer.** The algebra does not establish calibrated stochastic gradient variances.

**Adversarial check.** Independent values A1(.813559,.067797,.067797,.033898,.016949); A2(.421053,.210526,.210526,.105263,.052632); A3(.554913,.161850,.161850,.080925,.040462); noise(1.025764,.846212,.846212,1.196724,1.692424).

**Evidence.** scripts/math_and_design_checks.py -> math_design_output.json

## N-C2 — C2 loss, controls and WIN label

**Location:** SUBMISSION.md / sections 1, 5.1, 6; WORKLOG C28′,C32  
**Verdict:** CORRECT · no defect

**Algebra / derivation.** Per-seed average over S2/REV/O/L gives n=20, mean -0.1068386101, sample SD .0580692940, 20 wins, one-sided t p=5.50604891e-8. Individual worlds reproduce the displayed means, sample SDs and 19/20,20/20,19/20,18/20 loss wins. Controls deep-minus-top-half and deep-minus-top-double average -.114840012 and -.092047025 with 20/20 each. The literal statistical/accuracy criteria are satisfied. Equal measured FLOPs is assessed separately.

**Assumptions / quantifiers.** The estimand, seed set, arm and metric must match the source. Stored summaries do not establish independent execution provenance.

**Transfer.** A reproduced synthetic result supports the tested setup; general deployment claims require new evidence.

**Adversarial check.** Independent reduction from retained per-seed records; no training rerun.

**Evidence.** scripts/recompute_results.py -> stats_output.json, recomputed_pairs.json

## N-WP2 — WP2 tables, borrowing labels and requirement measures

**Location:** SUBMISSION.md / sections 3 and 5.2–5.4; WORKLOG C39–C42,C45  
**Verdict:** CORRECT-BUT-IMPRECISE · S3

**Algebra / derivation.** The table means and paired differences reproduce from seeds 40–49. WP2b S2 FINAL-FedNova=-.1637867702,10/10. H5 is met by guarded OFS; H6,H8,H8′ fail their improvement criteria. Guarded OFS costs .0842 nats and .0217 mixture accuracy in L, so the stated roughly2-point cost is correct. FINAL-cap wins REV, explicitly an exception to any literal every-arm claim. The Delta heading is reversed relative to the prose definition.

**Assumptions / quantifiers.** The estimand, seed set, arm and metric must match the source. Stored summaries do not establish independent execution provenance.

**Transfer.** A reproduced synthetic result supports the tested setup; general deployment claims require new evidence.

**Adversarial check.** Independent reduction from retained per-seed records; no training rerun.

**Evidence.** scripts/recompute_results.py -> recomputed_aggregates.json, recomputed_pairs.json; 03_numbers_trace.md

**Exact replacement text:**

The displayed differences are COVER minus comparator. COVER improves F_pi over the listed baseline methods in S2, REV, O and L; its capped-pi variant is better in REV. H5 and H7 meet their recorded rules, while H6, H8 and H8′ do not.

## N-gap — Reported .22 gaps for FedNova and COVER

**Location:** SUBMISSION.md / section 3, data-rich accuracy gap  
**Verdict:** WRONG · S2

**Algebra / derivation.** The printed table values imply .197 and .202, both about .20, not .22. Naive FedAvg .619-.282=.337 correctly rounds .34.

**Assumptions / quantifiers.** The estimand, seed set, arm and metric must match the source. Stored summaries do not establish independent execution provenance.

**Transfer.** A reproduced synthetic result supports the tested setup; general deployment claims require new evidence.

**Adversarial check.** Independent reduction from retained per-seed records; no training rerun.

**Evidence.** scripts/recompute_results.py -> recomputed_aggregates.json; arithmetic .503-.306 and .522-.320

**Exact replacement text:**

The accuracy gaps are approximately 0.20 for top-only FedNova (0.503 versus 0.306), 0.20 for COVER (0.522 versus 0.320), and 0.34 for naive FedAvg (0.619 versus 0.282).

## N-WP3 — WP3 dose response, correlations and linear fit

**Location:** SUBMISSION.md / section 5.5; WORKLOG C43  
**Verdict:** CORRECT-BUT-IMPRECISE · S2

**Algebra / derivation.** All table means/wins reproduce. Dose Spearman .94285714, all-eight tau Spearman .80952381, excluding W0_0.4 .96428571. Fit G=-.0181876339+51.5759226*tau_low^2. Zero crossing .000352638 is descriptive. An observed heterogeneous counterexample W0_0.4 has high gradient variance but near-zero gain.

**Assumptions / quantifiers.** The estimand, seed set, arm and metric must match the source. Stored summaries do not establish independent execution provenance.

**Transfer.** A reproduced synthetic result supports the tested setup; general deployment claims require new evidence.

**Adversarial check.** Independent reduction from retained per-seed records; no training rerun.

**Evidence.** scripts/recompute_results.py -> wp3_recomputed.json

**Exact replacement text:**

On the eight tested worlds, the measured gain has Spearman correlation 0.943 with lower-layer dose over the six fixed-top-dose worlds, and 0.810 with measured lower-gradient variance across all eight worlds. The descriptive fit is G=-0.01819+51.58 tau_low^2; neither its zero crossing nor monotonic improvement is a validated deployment threshold.

## N-WP3-client — Unique weak client improves in every world, +.5–1.8 points

**Location:** SUBMISSION.md / section 5.5, unique weak device sentence  
**Verdict:** WRONG · S2

**Algebra / derivation.** The worst-client table and fixed client 4 are different estimands. In IID, worst improvement is only .000825 (0.0825 points), and fixed client 4 decreases. Thus both every-world client 4 improvement and the .5-point lower endpoint are false.

**Assumptions / quantifiers.** The estimand, seed set, arm and metric must match the source. Stored summaries do not establish independent execution provenance.

**Transfer.** A reproduced synthetic result supports the tested setup; general deployment claims require new evidence.

**Adversarial check.** Independent reduction from retained per-seed records; no training rerun.

**Evidence.** scripts/recompute_results.py -> recomputed_pairs.json (wp3_deepnet, metric c4 versus worst)

**Exact replacement text:**

Worst-client accuracy improves by about 0.08–1.8 points across the eight worlds. This is not equivalent to improvement of fixed client 4 in every world; client 4 decreases in the IID world.

## N-slack — Slack identity approximately confirmed and slack does not predict gain

**Location:** SUBMISSION.md / section 5.6; WORKLOG C44  
**Verdict:** OVERSTATED · S2

**Algebra / derivation.** Cosines .66–.92 and the negative deep-net correlation -.0238095 reproduce; small-net correlation is .7. However residual norm ratios are .38–.80, so directional alignment is not a quantitatively close identity. Finite refit loss decrease is an achieved slack lower bound. Deep-net positive differences occur4–5/5 seeds; small-net L only 3/5.

**Assumptions / quantifiers.** The estimand, seed set, arm and metric must match the source. Stored summaries do not establish independent execution provenance.

**Transfer.** A reproduced synthetic result supports the tested setup; general deployment claims require new evidence.

**Adversarial check.** Independent reduction from retained per-seed records; no training rerun.

**Evidence.** scripts/recompute_results.py -> slack_recomputed.json

**Exact replacement text:**

The measured gradients are directionally aligned (cosine 0.66–0.92), but relative residuals of approximately 0.38–0.80 do not establish the stationary identity closely. Finite lower-block refitting finds greater reducible training loss after top-only training; its difference does not predict the deep-net test gain (Spearman -0.024).

## N-C3 — C3 means and H9 WIN

**Location:** SUBMISSION.md / section 5.7; WORKLOG C46  
**Verdict:** CORRECT-BUT-IMPRECISE · S2

**Algebra / derivation.** H9 is met literally: loss differences S2/REV/O/L=-.0632448/-.0709367/-.0771034/-.0328974 with8/8/8/9 wins. S2/O worst accuracy decreases about 1 point. Sign/t significance differ: C3 S2 one-sided sign p=.0546875 despite t p=.00676785; L t p=.0962659. WIN did not require significance.

**Assumptions / quantifiers.** The estimand, seed set, arm and metric must match the source. Stored summaries do not establish independent execution provenance.

**Transfer.** A reproduced synthetic result supports the tested setup; general deployment claims require new evidence.

**Adversarial check.** Independent reduction from retained per-seed records; no training rerun.

**Evidence.** scripts/recompute_results.py -> stats_output.json and recomputed_pairs.json

**Exact replacement text:**

The simulated reduced-step arm meets H9: mean F_pi decreases with 8–9/10 wins in each heterogeneous world. This label follows the mean/win-count rule, not uniform statistical significance. Worst-client accuracy falls by about one point in S2/O. Actual checkpointing feasibility is unmeasured.

## N-R4 — Participation-model objective weights .82 and .30

**Location:** SUBMISSION.md / section 3; WORKLOG C37,C45  
**Verdict:** CORRECT-BUT-IMPRECISE · S3

**Algebra / derivation.** Independent recreation of 20 schedules gives S2 FedAvg-n top client 0=.817419 and lower=.824509; FedNova top=.292 and lower=.3939167; COVER=.30310417 every block, weak combined=.21920833. These are schedule-model coefficients, not fitted neural objective weights.

**Assumptions / quantifiers.** The estimand, seed set, arm and metric must match the source. Stored summaries do not establish independent execution provenance.

**Transfer.** A reproduced synthetic result supports the tested setup; general deployment claims require new evidence.

**Adversarial check.** Independent reduction from retained per-seed records; no training rerun.

**Evidence.** scripts/math_and_design_checks.py -> math_design_output.json, R4_weights

**Exact replacement text:**

The participation-model coefficients are about 0.82 for naive FedAvg, 0.29 top/0.39 lower for top-only FedNova, and 0.30 in each block for COVER. They describe the modeled aggregation schedule rather than a measured scalar neural objective.

## N-LM1 — GPT-2 loss and WIN interpretation

**Location:** WORKLOG.md / C47–C49 and LM1 result  
**Verdict:** CORRECT-BUT-IMPRECISE · S1

**Algebra / derivation.** All retained LM metrics reproduce from the last four stored evaluations. COVER-FedNova mean -.0370813379, sample SD .1746524020,9/10; two-sided paired t p=.5188255512. Weak mean -.2293952837, sample SD .2641440319. G1–G3 need negative means and>=8/10, so WIN is consistent. G4/G5 are separate and not completed by the X-only training file. Seed66 remains included. The initial X low/top tau ratio is 5.127; H low is aboutX/3.94; S1 low2.04e-7 is small but not zero.

**Assumptions / quantifiers.** The estimand, seed set, arm and metric must match the source. Stored summaries do not establish independent execution provenance.

**Transfer.** A reproduced synthetic result supports the tested setup; general deployment claims require new evidence.

**Adversarial check.** Independent reduction from retained per-seed records; no training rerun.

**Evidence.** scripts/recompute_results.py -> lm_checks.json and stats_output.json

**Exact replacement text:**

LM1 X meets the recorded G1–G3 mean/win-count criteria, but the mean effect is uncertain: -0.0371 ± 0.1747 nats/token, 9/10 seeds, two-sided paired t p=0.519 and bootstrap 95% interval spanning zero. Weak-domain mean CE improves by 0.2294, while the strong-domain and worst-client outcomes worsen. H/S1 training criteria remain unverified from the stored evaluation files.

## N-stale — Every experiment is a small net and no GPT-2 run exists

**Location:** SUBMISSION.md / sections 5.6, 6 item18, 8 item1, Appendix A; README.md / no-large-model statements  
**Verdict:** WRONG · S3

**Algebra / derivation.** A retained 10-seed GPT-2 X evaluation and initial heterogeneity measurements exist. Flower deployment, checkpointed LM evaluation and H/S1 full training are still not demonstrated.

**Assumptions / quantifiers.** The estimand, seed set, arm and metric must match the source. Stored summaries do not establish independent execution provenance.

**Transfer.** A reproduced synthetic result supports the tested setup; general deployment claims require new evidence.

**Adversarial check.** Independent reduction from retained per-seed records; no training rerun.

**Evidence.** code/results/lm/lm1e_w0.jsonl; WORKLOG LM1; scripts/recompute_results.py

**Exact replacement text:**

The repository includes a 10-seed GPT-2 small cross-domain evaluation and initial heterogeneity measurements. The X mean result is fragile, and no stored H/S1 confirmatory training, checkpointed-device validation or Flower deployment run is established by these artifacts.

## N-E1E16 — Historical headline numerical reproduction

**Location:** WORKLOG.md / E1–E16 and scoreboard C4–C21  
**Verdict:** UNVERIFIABLE · S2

**Algebra / derivation.** Most E2–E16 artifacts retain rounded aggregate tables without per-seed arrays; E2–E4 lack separately retained v1/v2 diagnostic outputs. E1/E7/E9 mathematical identities have independent checks in the math ledger, but original random residuals/MSEs are not new independent experimental evidence. Matching a rounded txt value is only provenance, not a fresh estimate of its mean, SD or wins.

**Assumptions / quantifiers.** The estimand, seed set, arm and metric must match the source. Stored summaries do not establish independent execution provenance.

**Transfer.** A reproduced synthetic result supports the tested setup; general deployment claims require new evidence.

**Adversarial check.** Independent reduction from retained per-seed records; no training rerun.

**Evidence.** 03_numbers_trace.md historical source register; code/results/*.txt

**Exact replacement text:**

Historical E2–E16 results are retained mainly as rounded summaries. Their displayed values can be traced where a text artifact exists, but their per-seed means, dispersions and win counts cannot all be independently recomputed from the archived files. E2–E4 numerical diagnostics are not separately archived.

## N-E17E19 — Later baseline comparisons

**Location:** WORKLOG.md / E17–E19 and C17,C20–C22,C30  
**Verdict:** CORRECT-BUT-IMPRECISE · S3

**Algebra / derivation.** E17/E18 per-seed JSON and E19 JSON support independent reductions on seeds 0–9. Momentum greatly strengthens the comparison baseline; CHORUS superiority over untuned SGD is not superiority over tuned FedNova. Per-method configurations and target pi must be matched rather than pooling all arms.

**Assumptions / quantifiers.** The estimand, seed set, arm and metric must match the source. Stored summaries do not establish independent execution provenance.

**Transfer.** A reproduced synthetic result supports the tested setup; general deployment claims require new evidence.

**Adversarial check.** Independent reduction from retained per-seed records; no training rerun.

**Evidence.** scripts/recompute_results.py -> recomputed_aggregates.json; scripts/finish_audit.py -> later_baseline_pairs.json

**Exact replacement text:**

E17–E19 compare the specified configurations on seeds 0–9. They support the reported failure of CHORUS to consistently outperform tuned FedNova with server momentum. Earlier comparisons against plain-server baselines are exploratory and must not be presented as best-baseline evidence.

## N-C1 — C1 failed coverage threshold and borrowing trade-off

**Location:** WORKLOG.md / C1 and C28,C29  
**Verdict:** CORRECT-BUT-IMPRECISE · S3

**Algebra / derivation.** The fresh10–19 seed records show deep loss wins9/8/9/7 in S2/REV/O/L, so L fails the 8/10 bar. Borrowing-with-memory gains worst accuracy in S2/O/L but incurs target-loss costs and REV harm; raw C1 pair rows retain all corresponding values. Later guard results must not be substituted for this earlier unguarded arm.

**Assumptions / quantifiers.** The estimand, seed set, arm and metric must match the source. Stored summaries do not establish independent execution provenance.

**Transfer.** A reproduced synthetic result supports the tested setup; general deployment claims require new evidence.

**Adversarial check.** Independent reduction from retained per-seed records; no training rerun.

**Evidence.** scripts/recompute_results.py -> recomputed_pairs.json (confirm_c1) and stats_output.json

**Exact replacement text:**

C1 did not meet its recorded WIN criterion because L had7/10 loss wins. Its unguarded borrowing arm had a worst-client benefit in some worlds with target-loss costs and REV harm; this remains a trade-off, not a universal improvement.

## N-K6 — Small-net prediction error identifies72–91% removable oracle floor

**Location:** 02_math/07_coverage_floor.md / section 7.3 K6 paragraph; WORKLOG C27  
**Verdict:** OVERSTATED · S1

**Algebra / derivation.** K6 itself records that pooled deviations sum to zero, so using all other centered deviations can algebraically reveal the held-out deviation. The ridge-best near-zero rows are therefore not transfer evidence. Ridge-LOO client 4 errors .0897/.0883/.1924 are not population1-R². The fresh-test target guarded errors are .2092/.1978/.2827; the smaller .1599/.1321/.1290 rows choose ridge-best using the test target. Combining these into one claimed range mixes estimands and tuning information.

**Assumptions / quantifiers.** The estimand, seed set, arm and metric must match the source. Stored summaries do not establish independent execution provenance.

**Transfer.** A reproduced synthetic result supports the tested setup; general deployment claims require new evidence.

**Adversarial check.** Independent reduction from retained per-seed records; no training rerun.

**Evidence.** code/results/k6_crossblock.txt; independent sum-of-centered-offsets identity

**Exact replacement text:**

K6 is an exploratory prediction diagnostic. Centered-offset identity makes its ridge-best in-sample rows vacuous as transfer evidence. The fresh-test ridge-new errors are approximately0.209,0.198 and 0.283 at checkpoints0,50 and 200; oracle-selected ridge-new-best is reported separately. These errors are not direct estimates of a universally removable covariance floor.

## N-K13 — Optimizer-invariant pooling negative result

**Location:** WORKLOG.md / C38 and WP6/K13  
**Verdict:** CORRECT-BUT-IMPRECISE · S3

**Algebra / derivation.** The retained toy summary ranks SGD FedNova mean MSE .1745 below unpreconditioned FedNova .2092 and unpreconditioned EB .7956; ratios are approximately1.20 and 4.56. Thus the stated kill decision follows this table. Raw per-seed moments are not retained, and no universal pooling impossibility follows.

**Assumptions / quantifiers.** The estimand, seed set, arm and metric must match the source. Stored summaries do not establish independent execution provenance.

**Transfer.** A reproduced synthetic result supports the tested setup; general deployment claims require new evidence.

**Adversarial check.** Independent reduction from retained per-seed records; no training rerun.

**Evidence.** code/results/k13_i4.txt; independent arithmetic comparison of retained table cells

**Exact replacement text:**

K13 did not find a pooling improvement over the best recorded SGD FedNova+EMA toy cell. This is an exploratory negative result from the retained aggregate table, not a proof that optimizer-invariant pooling can never help.

## N-Knegative — IPW, DR and OFS fail to improve without trade-offs

**Location:** WORKLOG.md / C31 and K1/K2/K10  
**Verdict:** CORRECT-BUT-IMPRECISE · S3

**Algebra / derivation.** Raw paired JSON supports the retained pilot comparisons and their loss/accuracy trade-offs. The exploratory ideas were selected using these0–9 seeds, so they are not independent confirmation of a general no-aggregation-improvement theorem.

**Assumptions / quantifiers.** The estimand, seed set, arm and metric must match the source. Stored summaries do not establish independent execution provenance.

**Transfer.** A reproduced synthetic result supports the tested setup; general deployment claims require new evidence.

**Adversarial check.** Independent reduction from retained per-seed records; no training rerun.

**Evidence.** scripts/recompute_results.py -> recomputed_aggregates.json/recomputed_pairs.json for k12_S2_REV_O and k10_S2_REV_O_L

**Exact replacement text:**

The tested IPW, DR and OFS configurations did not deliver a consistent benefit without trade-offs on the recorded pilot worlds. These exploratory negatives do not prove that every alternative aggregator must fail.

## D-payload — GPT-2 B payload49k→295k

**Location:** 03_design/algorithm_spec.md / section 5; SUBMISSION.md / section 8 item4 and Appendix A  
**Verdict:** WRONG · S2

**Algebra / derivation.** Each layer has B outputs2304+768+768, times rank 8=30,720 floats. Top2=61,440; all 12=368,640, fp32 full1,474,560 bytes. 49,152/294,912 count only c_attn and attention c_proj and exclude mlp.c_proj. Small-net FFA64→1,088 is correct.

**Assumptions / quantifiers.** The estimand, seed set, arm and metric must match the source. Stored summaries do not establish independent execution provenance.

**Transfer.** A reproduced synthetic result supports the tested setup; general deployment claims require new evidence.

**Adversarial check.** Independent reduction from retained per-seed records; no training rerun.

**Evidence.** scripts/math_and_design_checks.py -> math_design_output.json, design; code/lm/fedlora.py module assertions

**Exact replacement text:**

For the implemented GPT-2 target_modules=["c_attn","c_proj"], three modules per layer are adapted, so the B payload grows from 61,440 floats for the top two layers to 368,640 floats for all twelve (1,474,560 bytes in fp32, excluding metadata). The 49,152→294,912 figures apply only when MLP c_proj is excluded.

## D-cost — 0.58 and 0.704/0.751 cost ratios and equal FLOPs

**Location:** 03_design/algorithm_spec.md / section 5; SUBMISSION.md / Appendix A  
**Verdict:** OVERSTATED · S1

**Algebra / derivation.** The simplified frozen-body-only model gives (1+2/12)/2=.583333. LM analytic MAC totals give180512256/256574976=.703545836. Including the full vocabulary projection changes the ratio. Reported timing43.6/58.1=.75043 (underlying unrounded timing may yield .751). Using .704 is conservative relative to timing, not equality of time. For small nets ideal merged FFA counts12480/6208/18112 reproduce12.5k/6.2k/18.1k, but implemented dense gradients, matrix reconstruction, split passes and secants change actual work.

**Assumptions / quantifiers.** The estimand, seed set, arm and metric must match the source. Stored summaries do not establish independent execution provenance.

**Transfer.** A reproduced synthetic result supports the tested setup; general deployment claims require new evidence.

**Adversarial check.** Independent reduction from retained per-seed records; no training rerun.

**Evidence.** scripts/math_and_design_checks.py -> math_design_output.json, design; code/lm/fedlora.py

**Exact replacement text:**

The allocation uses an analytic cost proxy: 0.583 for a simplified transformer body, 0.704 for the GPT-2 calculation including its output head, and about 0.750 from the reported rounded timing. These measure different scopes. Actual equal FLOPs or elapsed time, including adapter and diagnostic overhead, has not been established.

## D-ckpt — C3 demonstrates checkpointed memory-bound-device feasibility

**Location:** 03_design/algorithm_spec.md / section 5; SUBMISSION.md / sections 1,5.7,8  
**Verdict:** UNSUPPORTED · S1

**Algebra / derivation.** The C3 code changes allocated step counts; it does not run an activation-checkpointing engine or measure memory. Ratio6.2/18.1=.342541436; a2-step budget has zero allocation probability1-2c=.314917. With crash probability d and allocated integer s>0, expected completed steps are (1-d/2)s-d/2, so rounding and crashes also affect delivered-cost equality.

**Assumptions / quantifiers.** The estimand, seed set, arm and metric must match the source. Stored summaries do not establish independent execution provenance.

**Transfer.** A reproduced synthetic result supports the tested setup; general deployment claims require new evidence.

**Adversarial check.** Independent reduction from retained per-seed records; no training rerun.

**Evidence.** code/kill/confirm_c3_ckpt.py; scripts/math_and_design_checks.py -> design

**Exact replacement text:**

C3 tests a reduced-step full-depth allocation motivated by an estimated checkpointing cost. It does not execute or measure activation checkpointing. Its 0.343 ratio and roughly31.5% zero-allocation rate for a2-step budget are model calculations; device memory feasibility and actual completed-work costs remain untested.

## D-memory — Activation estimate1.4 GB versus 0.23 GB

**Location:** 03_design/algorithm_spec.md / section 5; SUBMISSION.md / section 8 item4  
**Verdict:** CORRECT-BUT-IMPRECISE · S3

**Algebra / derivation.** For s512,b4,h768,a12 the supplied per-layer heuristic s*b*h*(34+5*a*s/h) gives 116391936 bytes/layer, hence1.396703232 decimalGB for 12 and .232783872 GB for 2. These are neither measured total VRAM nor a guarantee of checkpointing memory parity.

**Assumptions / quantifiers.** The estimand, seed set, arm and metric must match the source. Stored summaries do not establish independent execution provenance.

**Transfer.** A reproduced synthetic result supports the tested setup; general deployment claims require new evidence.

**Adversarial check.** Independent reduction from retained per-seed records; no training rerun.

**Evidence.** scripts/math_and_design_checks.py -> design

**Exact replacement text:**

The stated heuristic gives 1.397 GB for 12 layers and 0.233 GB for 2 layers. These are rough activation estimates, not measured peak device memory; optimizer state, buffers, kernels, attention implementation and checkpointing must be measured separately.

## D-server — Server memory/compute and zero extra gradients

**Location:** 03_design/algorithm_spec.md / section 5 overhead table  
**Verdict:** WRONG · S2

**Algebra / derivation.** Basic COVER stores one momentum buffer of Dtot floats and aggregates O(sum reported D) values. Checkpointing itself needs neither per-client offsets nor ridge solves; those rows describe the optional borrowing path. Conversely the actual smallnet reporting code computes secant gradients beyond the split training passes, and the LM shared SVD initialization collects full base-weight gradients. Thus zero extra gradients is not an end-to-end description.

**Assumptions / quantifiers.** The estimand, seed set, arm and metric must match the source. Stored summaries do not establish independent execution provenance.

**Transfer.** A reproduced synthetic result supports the tested setup; general deployment claims require new evidence.

**Adversarial check.** Independent reduction from retained per-seed records; no training rerun.

**Evidence.** code/smallnet.py; code/lm/fedlora.py; scripts/math_and_design_checks.py -> design

**Exact replacement text:**

Basic COVER uses a D_total-float server momentum buffer and linear aggregation over received blocks. Activation checkpointing does not add server ridge solves or per-client offsets. Those costs belong to optional borrowing. Account separately for gradient-SVD initialization and implemented variance/secant diagnostics; extra device gradients are not zero end to end.

## D-api — Flower/PEFT proposed API mapping and version assurance

**Location:** 01_research/G_tooling_flower_peft.md / Flower and PEFT notes; SUBMISSION.md / Appendix A  
**Verdict:** CORRECT-BUT-IMPRECISE · S3

**Algebra / derivation.** Official Flower Strategy docs support configure_train/aggregate_train and start with timeout3600; MetricRecord supports numeric scalars/lists, not string block names. ConfigRecord can carry configuration metadata. PEFT suffix matching supports both c_proj modules and requires correct GPT-2 Conv1D orientation. Freezing A with requires_grad is the intended FFA modification. The opened Flower latest page identifies v1.40.x, so the claimed v1.41.x historical check was not independently established.

**Assumptions / quantifiers.** The estimand, seed set, arm and metric must match the source. Stored summaries do not establish independent execution provenance.

**Transfer.** A reproduced synthetic result supports the tested setup; general deployment claims require new evidence.

**Adversarial check.** Independent reduction from retained per-seed records; no training rerun.

**Evidence.** 06_literature_claims.md official API links; source inspection

**Exact replacement text:**

This is a proposed integration against the documented Message API, not a tested Flower deployment. Use numeric block IDs in MetricRecord or string names in ConfigRecord; implement the full Strategy interface and pin tested package versions. PEFT target_modules suffix matching includes both GPT-2 c_proj modules. The claimed v1.41.x validation remains unverified.

## P-prereg — Historical preregistration and fresh confirmation

**Location:** WORKLOG.md / PRE-REGISTRATION entries and D1  
**Verdict:** UNVERIFIABLE · S2

**Algebra / derivation.** The document contains explicit protocols and the observed labels can be checked against them. A single mutable snapshot cannot prove the entries existed before results. C1 is a miss in L7/10; D1 uses those outcomes to estimate .62 power and is post hoc, not a rescue. C2 uses fresh20–39; WP3 reuses20–29 with a new generator; slack reuses20–24.

**Assumptions / quantifiers.** The estimand, seed set, arm and metric must match the source. Stored summaries do not establish independent execution provenance.

**Transfer.** A reproduced synthetic result supports the tested setup; general deployment claims require new evidence.

**Adversarial check.** Independent reduction from retained per-seed records; no training rerun.

**Evidence.** WORKLOG.md; seed_inventory.json; 04_stats_recompute.md

**Exact replacement text:**

The snapshot contains recorded pre-run protocols whose historical timing is not independently authenticated. C1 missed its L criterion; D1 is a post-hoc diagnostic. C2 is a fresh-seed replication. WP3 and slack reuse seed identifiers and should not be described as entirely fresh confirmations.

## L01 — EmbracingFL prior-work comparison

**Location:** SUBMISSION.md / section 7; 01_research/sweep/NOVELTY.md / EmbracingFL  
**Verdict:** CORRECT-BUT-IMPRECISE · S1

**Algebra / derivation.** The paper exists (2024 arXiv). Theorem 1 is an upper stationarity bound with the quoted 14/(3s) variance term. This is not an all-estimator lower bound. The separate journal/DOI metadata in research notes were not independently authenticated.

**Assumptions / quantifiers.** Source checked on 2026-10-25; preprint and publication years are different metadata.

**Transfer.** A citation comparison cannot validate the repository theorem or prove that no prior work exists.

**Adversarial check.** Checked title, mechanism and accessible theorem/proceedings text; challenged overbroad negative novelty claims.

**Evidence.** Primary source: https://arxiv.org/html/2406.15125

**Exact replacement text:**

The prior work has a method-specific upper error bound. Our distinct static lower-bound formulation requires the corrected Gaussian/posterior scope and does not establish a universal sequential impossibility.

## L02 — LEFF prior-work comparison

**Location:** SUBMISSION.md / section 7; 01_research/sweep/NOVELTY.md / LEFF  
**Verdict:** CORRECT-BUT-IMPRECISE · S1

**Algebra / derivation.** Official NeurIPS 2025 paper exists. Theorem 1/Corollary 1 contain an upper stationarity floor with average model-approximation error, heterogeneity and stochastic noise. It explicitly discusses efficiency/error trade-offs; calling it no trade-off is too broad.

**Assumptions / quantifiers.** Source checked on 2026-10-25; preprint and publication years are different metadata.

**Transfer.** A citation comparison cannot validate the repository theorem or prove that no prior work exists.

**Adversarial check.** Checked title, mechanism and accessible theorem/proceedings text; challenged overbroad negative novelty claims.

**Evidence.** Primary source: https://papers.nips.cc/paper_files/paper/2025/file/972ce3dca0f2d4a6f4bffbec859dae78-Paper-Conference.pdf

**Exact replacement text:**

LEFF provides a method-specific upper bound and discusses efficiency versus approximation error. We did not identify our exact stationary s-versus-s/2 proxy comparison there.

## L03 — InCo prior-work comparison

**Location:** SUBMISSION.md / section 7; 01_research/sweep/NOVELTY.md / InCo  
**Verdict:** CORRECT-BUT-IMPRECISE · S1

**Algebra / derivation.** Primary record confirms ICLR 2024 and intra-model cross-layer gradient mixing. This supports a mechanism distinction, not an exhaustive priority claim for missing-block prediction.

**Assumptions / quantifiers.** Source checked on 2026-10-25; preprint and publication years are different metadata.

**Transfer.** A citation comparison cannot validate the repository theorem or prove that no prior work exists.

**Adversarial check.** Checked title, mechanism and accessible theorem/proceedings text; challenged overbroad negative novelty claims.

**Evidence.** Primary source: https://arxiv.org/abs/2308.11464

**Exact replacement text:**

InCo mixes cross-layer gradients for heterogeneous-model federated learning. Our static missing-client-block prediction formulation differs, but no exhaustive novelty claim is made.

## L04 — TimelyFL prior-work comparison

**Location:** SUBMISSION.md / section 7; 01_research/sweep/NOVELTY.md / TimelyFL  
**Verdict:** CORRECT-BUT-IMPRECISE · S1

**Algebra / derivation.** The CVPR2023 FedVision workshop paper exists. Algorithm3 sets epochs=max(floor((T-tcom)/tcmp),1) and depth ratio=min(T/(tcom+tcmp),1), confirming preference for full depth before reducing below one epoch. The method is experimentally tested; no theory or test should refer only to the isolated priority/crossover, not to the entire paper.

**Assumptions / quantifiers.** Source checked on 2026-10-25; preprint and publication years are different metadata.

**Transfer.** A citation comparison cannot validate the repository theorem or prove that no prior work exists.

**Adversarial check.** Checked title, mechanism and accessible theorem/proceedings text; challenged overbroad negative novelty claims.

**Evidence.** Primary source: https://arxiv.org/pdf/2304.06947

**Exact replacement text:**

TimelyFL already prioritizes full depth while reducing local epochs toward one. Its experiments evaluate the scheduler, but we did not identify a controlled test or theorem isolating our exact equal-budget s-versus-s/2 comparison.

## L05 — SA-FL prior-work comparison

**Location:** SUBMISSION.md / section 7; 01_research/sweep/NOVELTY.md / SA-FL  
**Verdict:** CORRECT-BUT-IMPRECISE · S1

**Algebra / derivation.** Official ICML 2024/PMLR235 record confirms title, authors and worst-case PAC unlearnability under incomplete client participation, with server assistance. Never-participating clients unlearnable needs the worst-case learning setting.

**Assumptions / quantifiers.** Source checked on 2026-10-25; preprint and publication years are different metadata.

**Transfer.** A citation comparison cannot validate the repository theorem or prove that no prior work exists.

**Adversarial check.** Checked title, mechanism and accessible theorem/proceedings text; challenged overbroad negative novelty claims.

**Evidence.** Primary source: https://proceedings.mlr.press/v235/yang24r.html

**Exact replacement text:**

SA-FL establishes a worst-case PAC limitation under incomplete client participation and studies server assistance; it does not state that every absent client is unpredictable in every distribution.

## L06 — Every Parameter Matters prior-work comparison

**Location:** SUBMISSION.md / section 7; 01_research/sweep/NOVELTY.md / Every Parameter Matters  
**Verdict:** CORRECT · no defect

**Algebra / derivation.** Official NeurIPS 2023 record describes convergence dependence on a minimum coverage index and model-reduction noise, consistent with the cited contrast.

**Assumptions / quantifiers.** Source checked on 2026-10-25; preprint and publication years are different metadata.

**Transfer.** A citation comparison cannot validate the repository theorem or prove that no prior work exists.

**Adversarial check.** Checked title, mechanism and accessible theorem/proceedings text; challenged overbroad negative novelty claims.

**Evidence.** Primary source: https://proceedings.neurips.cc/paper_files/paper/2023/hash/526356453b7301c9b29aa0533f62bdef-Abstract-Conference.html

## L07 — FedRevive prior-work comparison

**Location:** SUBMISSION.md / section 7; 01_research/sweep/NOVELTY.md / FedRevive  
**Verdict:** CORRECT-BUT-IMPRECISE · S1

**Algebra / derivation.** Primary record revised October2026 reports NeurIPS 2026 acceptance. It uses a meta-learned data-free generator and knowledge distillation to exploit stale asynchronous updates. That is related to function-space memory, but is not an identity with the repository permanent-departure/public-anchor mechanism.

**Assumptions / quantifiers.** Source checked on 2026-10-25; preprint and publication years are different metadata.

**Transfer.** A citation comparison cannot validate the repository theorem or prove that no prior work exists.

**Adversarial check.** Checked title, mechanism and accessible theorem/proceedings text; challenged overbroad negative novelty claims.

**Evidence.** Primary source: https://arxiv.org/abs/2511.00655

**Exact replacement text:**

FedRevive is relevant prior work on data-free distillation of stale updates. Its mechanism overlaps with function-space memory, but exact equivalence to our departure experiment is not established.

## L08 — DepthFL prior-work comparison

**Location:** SUBMISSION.md / section 7; 01_research/sweep/NOVELTY.md / DepthFL  
**Verdict:** UNVERIFIABLE · S1

**Algebra / derivation.** An accessible primary manuscript describes depth-scaled models with knowledge distillation. The accepted-forum page returned a browser challenge; its final ICLR 2023 metadata and exact accepted version were not independently authenticated in this audit.

**Assumptions / quantifiers.** Source checked on 2026-10-25; preprint and publication years are different metadata.

**Transfer.** A citation comparison cannot validate the repository theorem or prove that no prior work exists.

**Adversarial check.** Checked title, mechanism and accessible theorem/proceedings text; challenged overbroad negative novelty claims.

**Evidence.** Primary source: https://openreview.net/references/pdf?id=EpICgSoo2J

**Exact replacement text:**

DepthFL is related depth-heterogeneous federated learning with distillation. Final venue/version verification remains pending; this citation does not establish a missing-block Bayes lower bound.

## L09 — FedPLT prior-work comparison

**Location:** SUBMISSION.md / section 7; 01_research/sweep/NOVELTY.md / FedPLT  
**Verdict:** CORRECT-BUT-IMPRECISE · S1

**Algebra / derivation.** The May2026 primary manuscript exists and describes an extension of a PIMRC 2025 paper. Its cost model is full=(alpha+beta)tau P and partial=(alpha+beta r)tau P. This does not imply a universal two-to-one cost ratio; the full journal version is described as submitted.

**Assumptions / quantifiers.** Source checked on 2026-10-25; preprint and publication years are different metadata.

**Transfer.** A citation comparison cannot validate the repository theorem or prove that no prior work exists.

**Adversarial check.** Checked title, mechanism and accessible theorem/proceedings text; challenged overbroad negative novelty claims.

**Evidence.** Primary source: https://arxiv.org/html/2605.02337

**Exact replacement text:**

FedPLT models partial-layer computation with explicit forward/backward cost parameters. Its ratio is configuration dependent; cite the 2026 preprint separately from the PIMRC 2025 predecessor.

## L10 — Belkin–Hsu–Xu prior-work comparison

**Location:** SUBMISSION.md / section 7; 01_research/sweep/NOVELTY.md / Belkin–Hsu–Xu  
**Verdict:** CORRECT-BUT-IMPRECISE · S1

**Algebra / derivation.** The primary paper and SIAM2020 publication exist. Theorem 1 studies independent standard Gaussian features, independent positive-variance Gaussian response noise and minimum-norm least squares on a fixed subset of p features. The precise regime formulas are restated below. The repository ridge/centered-gradient implementation is outside a literal application.

**Assumptions / quantifiers.** Source checked on 2026-10-25; preprint and publication years are different metadata.

**Transfer.** A citation comparison cannot validate the repository theorem or prove that no prior work exists.

**Adversarial check.** Checked title, mechanism and accessible theorem/proceedings text; challenged overbroad negative novelty claims.

**Evidence.** Primary source: https://arxiv.org/pdf/1903.07571

**Exact replacement text:**

The exact Gaussian minimum-norm risk formula is prior work. Our guard is its algebraic population consequence under matching assumptions; empirical ridge cross-validation is a separate heuristic.

## L11 — Donahue–Kleinberg prior-work comparison

**Location:** SUBMISSION.md / section 7; 01_research/sweep/NOVELTY.md / Donahue–Kleinberg  
**Verdict:** CORRECT-BUT-IMPRECISE · S1

**Algebra / derivation.** The AAAI 2021 model-sharing paper exists and treats optimal personalized fine-grained sharing and coalition stability. Personalized utility conclusions do not transfer merely by voting the optimal models into one shared model. The separate NeurIPS 2021 optimality paper must not be conflated with it.

**Assumptions / quantifiers.** Source checked on 2026-10-25; preprint and publication years are different metadata.

**Transfer.** A citation comparison cannot validate the repository theorem or prove that no prior work exists.

**Adversarial check.** Checked title, mechanism and accessible theorem/proceedings text; challenged overbroad negative novelty claims.

**Evidence.** Primary source: https://ojs.aaai.org/index.php/AAAI/article/download/16669/16476

**Exact replacement text:**

The matching personalized shrinkage weights are prior work; their pi-weighted average has our target-estimator identity. We do not inherit a coalition-stability theorem for one shared aggregate.

## L12 — FedNova prior-work comparison

**Location:** SUBMISSION.md / section 7; 01_research/sweep/NOVELTY.md / FedNova  
**Verdict:** CORRECT-BUT-IMPRECISE · S1

**Algebra / derivation.** Primary title/authors and objective-inconsistency/normalization mechanism agree; NeurIPS 2020 is supported by its proceedings context. Its normalization analysis does not by itself establish universal dropout robustness or a coverage-history floor.

**Assumptions / quantifiers.** Source checked on 2026-10-25; preprint and publication years are different metadata.

**Transfer.** A citation comparison cannot validate the repository theorem or prove that no prior work exists.

**Adversarial check.** Checked title, mechanism and accessible theorem/proceedings text; challenged overbroad negative novelty claims.

**Evidence.** Primary source: https://arxiv.org/abs/2007.07481

**Exact replacement text:**

FedNova supplies local-work normalization and the objective-inconsistency baseline. Partial-work recovery is an additional implementation assumption, and our sequential impossibility claim is withdrawn.

## L13 — MIFA prior-work comparison

**Location:** SUBMISSION.md / section 7; 01_research/sweep/NOVELTY.md / MIFA  
**Verdict:** CORRECT-BUT-IMPRECISE · S1

**Algebra / derivation.** Primary paper exists and studies memory-based federated learning with device unavailability. This is relevant to stale-report reuse. It is not proof that CHORUS dominates it under nonlinear training or that all memory policies keep the claimed sequential floor.

**Assumptions / quantifiers.** Source checked on 2026-10-25; preprint and publication years are different metadata.

**Transfer.** A citation comparison cannot validate the repository theorem or prove that no prior work exists.

**Adversarial check.** Checked title, mechanism and accessible theorem/proceedings text; challenged overbroad negative novelty claims.

**Evidence.** Primary source: https://arxiv.org/abs/2106.04159

**Exact replacement text:**

MIFA is the relevant memory-based unavailable-device baseline. Our stored experiments support only their specified configurations and do not establish universal superiority or a common sequential lower bound.

## L14 — FedVARP prior-work comparison

**Location:** SUBMISSION.md / section 7; 01_research/sweep/NOVELTY.md / FedVARP  
**Verdict:** CORRECT · no defect

**Algebra / derivation.** Official UAI 2022/PMLR180 record confirms title/authors and server-side variance reduction for partial client participation. This supports the cited control-variate relationship.

**Assumptions / quantifiers.** Source checked on 2026-10-25; preprint and publication years are different metadata.

**Transfer.** A citation comparison cannot validate the repository theorem or prove that no prior work exists.

**Adversarial check.** Checked title, mechanism and accessible theorem/proceedings text; challenged overbroad negative novelty claims.

**Evidence.** Primary source: https://proceedings.mlr.press/v180/jhunjhunwala22a.html

## L15 — FFA-LoRA prior-work comparison

**Location:** SUBMISSION.md / section 7; 01_research/sweep/NOVELTY.md / FFA-LoRA  
**Verdict:** CORRECT-BUT-IMPRECISE · S1

**Algebra / derivation.** Primary record confirms ICLR 2024, Youbang Sun et al., freezing initially nonzero A and training zero-initialized B. Shared gradient-SVD initialization is a repository variant; exact aggregation does not guarantee equal accuracy.

**Assumptions / quantifiers.** Source checked on 2026-10-25; preprint and publication years are different metadata.

**Transfer.** A citation comparison cannot validate the repository theorem or prove that no prior work exists.

**Adversarial check.** Checked title, mechanism and accessible theorem/proceedings text; challenged overbroad negative novelty claims.

**Evidence.** Primary source: https://arxiv.org/abs/2403.12313

**Exact replacement text:**

FFA-LoRA is prior work that freezes A and trains B. Our shared gradient-SVD initialization is a variant; we claim matrix-aggregation exactness, not a universal no-accuracy-loss theorem.
