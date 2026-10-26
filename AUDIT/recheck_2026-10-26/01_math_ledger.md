# Independent revision audit: claim ledger

Revision `5bbb1ae2357adb14e6724356566a4c43f96995ca`. Original inventory IDs are retained; new claims use R-. Every row separates algebra, assumptions, transfer and an adversarial test. Explicit superseding errata count as corrections; stale body text is an editorial finding, not a repeated unqualified theorem. Raw old derivations are retained where still applicable, and numerical scripts were rerun against this revision.

| ID | Location | Verdict | Severity | Fix disposition |
| --- | --- | --- | --- | --- |
| A02-P1 | 02_math/02_failure_modes.md / Proposition 1 | CORRECT | — | UNCHANGED / RETESTED |
| A02-P1-wording | 02_math/02_failure_modes.md / Proposition 1, Bound and Hidden dominance | CORRECT-BUT-IMPRECISE | S3 | RESOLVED BY ERRATUM; BODY STALE |
| A02-T2 | 02_math/02_failure_modes.md / Theorem 2 | CORRECT-BUT-IMPRECISE | S3 | RESOLVED BY ERRATUM; BODY STALE |
| A02-C2a | 02_math/02_failure_modes.md / Corollary 2a | CORRECT-BUT-IMPRECISE | S3 | RESOLVED BY ERRATUM; BODY STALE |
| A02-C2b | 02_math/02_failure_modes.md / Corollary 2b | CORRECT | — | UNCHANGED / RETESTED |
| A02-C2c | 02_math/02_failure_modes.md / Corollary 2c | CORRECT-BUT-IMPRECISE | S3 | RESOLVED BY ERRATUM; BODY STALE |
| A02-C2d | 02_math/02_failure_modes.md / Corollary 2d | CORRECT-BUT-IMPRECISE | S3 | RESOLVED BY ERRATUM; BODY STALE |
| A02-P3 | 02_math/02_failure_modes.md / Proposition 3 | CORRECT-BUT-IMPRECISE | S3 | RESOLVED BY ERRATUM; BODY STALE |
| A02-P4 | 02_math/02_failure_modes.md / Proposition 4 | CORRECT-BUT-IMPRECISE | S3 | RESOLVED BY ERRATUM; BODY STALE |
| A03-L1.1 | 02_math/03_chorus.md / Lemma 1.1 | CORRECT | — | UNCHANGED / RETESTED |
| A03-capacity | 02_math/03_chorus.md / section 1, gradient-SVD initialization | CORRECT-BUT-IMPRECISE | S3 | RESOLVED BY ERRATUM; BODY STALE |
| A03-T3.1 | 02_math/03_chorus.md / Theorem 3.1 | CORRECT-BUT-IMPRECISE | S3 | RESOLVED BY ERRATUM; BODY STALE |
| A03-C3.2 | 02_math/03_chorus.md / Corollary 3.2 | CORRECT | — | UNCHANGED / RETESTED |
| A03-C3.3 | 02_math/03_chorus.md / Corollary 3.3 | CORRECT-BUT-IMPRECISE | S3 | RESOLVED BY ERRATUM; BODY STALE |
| A03-C3.4 | 02_math/03_chorus.md / Corollary 3.4 | CORRECT-BUT-IMPRECISE | S3 | RESOLVED BY ERRATUM; BODY STALE |
| A03-memory | 02_math/03_chorus.md / section 4 | CORRECT-BUT-IMPRECISE | S3 | RESOLVED BY ERRATUM; BODY STALE |
| A03-L5.1 | 02_math/03_chorus.md / Lemma 5.1 | CORRECT-BUT-IMPRECISE | S3 | RESOLVED BY ERRATUM; BODY STALE |
| A03-DL | 02_math/03_chorus.md / section 6, tau-squared estimator | CORRECT-BUT-IMPRECISE | S3 | RESOLVED BY ERRATUM; BODY STALE |
| A04-T1 | 02_math/04_guarantees.md / Theorem 1 | CORRECT-BUT-IMPRECISE | S3 | RESOLVED BY ERRATUM; BODY STALE |
| A04-T2 | 02_math/04_guarantees.md / Theorem 2 | CORRECT-BUT-IMPRECISE | S3 | RESOLVED BY ERRATUM; BODY STALE |
| A04-T3ab | 02_math/04_guarantees.md / Theorem 3(a,b) | CORRECT | — | UNCHANGED / RETESTED |
| A04-T3c | 02_math/04_guarantees.md / Theorem 3(c) | CORRECT-BUT-IMPRECISE | S3 | RESOLVED BY ERRATUM; BODY STALE |
| A04-T4 | 02_math/04_guarantees.md / Theorem 4 | CORRECT-BUT-IMPRECISE | S3 | RESOLVED BY ERRATUM; BODY STALE |
| A04-T5 | 02_math/04_guarantees.md / Theorem 5, convergence sketch | CORRECT-BUT-IMPRECISE | S3 | RESOLVED BY ERRATUM; BODY STALE |
| A04-P6 | 02_math/04_guarantees.md / Proposition 6 | CORRECT-BUT-IMPRECISE | S3 | RESOLVED BY ERRATUM; BODY STALE |
| A04-P7 | 02_math/04_guarantees.md / Proposition 7 | CORRECT-BUT-IMPRECISE | S3 | RESOLVED BY ERRATUM; BODY STALE |
| A06-P6.2 | 02_math/06_early_departure.md / Proposition 6.2 | CORRECT-BUT-IMPRECISE | S3 | RESOLVED BY ERRATUM; BODY STALE |
| A06-P6.3 | 02_math/06_early_departure.md / Proposition 6.3 | CORRECT-BUT-IMPRECISE | S3 | RESOLVED BY ERRATUM; BODY STALE |
| A06-6.9 | 02_math/06_early_departure.md / section 6.9 | CORRECT-BUT-IMPRECISE | S3 | RESOLVED BY ERRATUM; BODY STALE |
| A07-T7.1 | 02_math/07_coverage_floor.md / Theorem 7.1 | CORRECT | — | RESOLVED |
| A07-C7.1a | 02_math/07_coverage_floor.md / Corollary 7.1a | CORRECT-BUT-IMPRECISE | S3 | PARTIAL |
| A07-P7.6 | 02_math/07_coverage_floor.md / Proposition 7.6 | WRONG | S1 | PARTIAL |
| A07-T7.1prime | 02_math/07_coverage_floor.md / Theorem 7.1′ | CORRECT | — | RESOLVED |
| A07-knownmu | 02_math/07_coverage_floor.md / Theorem 7.1′ and Theorem 7.2, known top mean | WRONG | S2 | PARTIAL |
| A07-T7.2 | 02_math/07_coverage_floor.md / Theorem 7.2 | CORRECT-BUT-IMPRECISE | S3 | PARTIAL |
| A07-P7.4 | 02_math/07_coverage_floor.md / Proposition 7.4 | WRONG | S2 | PARTIAL |
| A07-P7.3 | 02_math/07_coverage_floor.md / Proposition 7.3 | CORRECT-BUT-IMPRECISE | S3 | PARTIAL |
| A07-P7.5-formula | 02_math/07_coverage_floor.md / Proposition 7.5, stationary variance | CORRECT | — | UNCHANGED / RETESTED |
| A07-P7.5-interpretation | 02_math/07_coverage_floor.md / Proposition 7.5, fixed effective step | CORRECT | — | RESOLVED |
| AP-cap | PROJECT_PLAN.md / sections 6 and 10.3 | CORRECT-BUT-IMPRECISE | S3 | RESOLVED BY ERRATUM; BODY STALE |
| AP-examples | PROJECT_PLAN.md / section 13.1 worked examples | CORRECT | — | UNCHANGED / RETESTED |
| N-C2 | SUBMISSION.md / sections 1, 5.1, 6; WORKLOG C28′,C32 | CORRECT | — | UNCHANGED / RETESTED |
| N-WP2 | SUBMISSION.md / sections 3 and 5.2–5.4; WORKLOG C39–C42,C45 | CORRECT-BUT-IMPRECISE | S3 | UNCHANGED / RETESTED |
| N-gap | SUBMISSION.md / section 3, data-rich accuracy gap | CORRECT | — | RESOLVED |
| N-WP3 | SUBMISSION.md / section 5.5; WORKLOG C43 | CORRECT-BUT-IMPRECISE | S3 | PARTIAL |
| N-WP3-client | SUBMISSION.md / section 5.5, unique weak device sentence | CORRECT | — | RESOLVED |
| N-slack | SUBMISSION.md / section 5.6; WORKLOG C44 | CORRECT-BUT-IMPRECISE | S3 | PARTIAL |
| N-C3 | SUBMISSION.md / section 5.7; WORKLOG C46 | CORRECT-BUT-IMPRECISE | S3 | PARTIAL |
| N-R4 | SUBMISSION.md / section 3; WORKLOG C37,C45 | CORRECT-BUT-IMPRECISE | S3 | UNCHANGED / RETESTED |
| N-LM1 | WORKLOG.md / C47–C49 and LM1 result | CORRECT-BUT-IMPRECISE | S3 | PARTIAL / H-S1 VERIFIED |
| N-stale | SUBMISSION.md / sections 5.6, 6 item18, 8 item1, Appendix A; README.md / no-large-model statements | CORRECT | — | RESOLVED |
| N-E1E16 | WORKLOG.md / E1–E16 and scoreboard C4–C21 | UNVERIFIABLE | S2 | UNCHANGED / RETESTED |
| N-E17E19 | WORKLOG.md / E17–E19 and C17,C20–C22,C30 | CORRECT-BUT-IMPRECISE | S3 | UNCHANGED / RETESTED |
| N-C1 | WORKLOG.md / C1 and C28,C29 | CORRECT-BUT-IMPRECISE | S3 | UNCHANGED / RETESTED |
| N-K6 | 02_math/07_coverage_floor.md / section 7.3 K6 paragraph; WORKLOG C27 | OVERSTATED | S2 | PARTIAL |
| N-K13 | WORKLOG.md / C38 and WP6/K13 | CORRECT-BUT-IMPRECISE | S3 | UNCHANGED / RETESTED |
| N-Knegative | WORKLOG.md / C31 and K1/K2/K10 | CORRECT-BUT-IMPRECISE | S3 | UNCHANGED / RETESTED |
| D-payload | 03_design/algorithm_spec.md / section 5; SUBMISSION.md / section 8 item4 and Appendix A | CORRECT | — | RESOLVED |
| D-cost | 03_design/algorithm_spec.md / section 5; SUBMISSION.md / Appendix A | CORRECT-BUT-IMPRECISE | S3 | PARTIAL |
| D-ckpt | 03_design/algorithm_spec.md / section 5; SUBMISSION.md / sections 1,5.7,8 | CORRECT-BUT-IMPRECISE | S3 | PARTIAL |
| D-memory | 03_design/algorithm_spec.md / section 5; SUBMISSION.md / section 8 item4 | CORRECT-BUT-IMPRECISE | S3 | PARTIAL |
| D-server | 03_design/algorithm_spec.md / section 5 overhead table | CORRECT-BUT-IMPRECISE | S3 | PARTIAL |
| D-api | 01_research/G_tooling_flower_peft.md / Flower and PEFT notes; SUBMISSION.md / Appendix A | CORRECT-BUT-IMPRECISE | S3 | PARTIAL |
| P-prereg | WORKLOG.md / PRE-REGISTRATION entries and D1 | UNVERIFIABLE | S2 | UNCHANGED / RETESTED |
| L01 | SUBMISSION.md / section 7; 01_research/sweep/NOVELTY.md / EmbracingFL | CORRECT-BUT-IMPRECISE | S1 | UNCHANGED / RETESTED |
| L02 | SUBMISSION.md / section 7; 01_research/sweep/NOVELTY.md / LEFF | CORRECT-BUT-IMPRECISE | S1 | UNCHANGED / RETESTED |
| L03 | SUBMISSION.md / section 7; 01_research/sweep/NOVELTY.md / InCo | CORRECT-BUT-IMPRECISE | S1 | UNCHANGED / RETESTED |
| L04 | SUBMISSION.md / section 7; 01_research/sweep/NOVELTY.md / TimelyFL | CORRECT-BUT-IMPRECISE | S1 | UNCHANGED / RETESTED |
| L05 | SUBMISSION.md / section 7; 01_research/sweep/NOVELTY.md / SA-FL | CORRECT-BUT-IMPRECISE | S1 | UNCHANGED / RETESTED |
| L06 | SUBMISSION.md / section 7; 01_research/sweep/NOVELTY.md / Every Parameter Matters | CORRECT | — | UNCHANGED / RETESTED |
| L07 | SUBMISSION.md / section 7; 01_research/sweep/NOVELTY.md / FedRevive | CORRECT-BUT-IMPRECISE | S1 | UNCHANGED / RETESTED |
| L08 | SUBMISSION.md / section 7; 01_research/sweep/NOVELTY.md / DepthFL | CORRECT-BUT-IMPRECISE | S3 | PARTIAL / VENUE RESOLVED |
| L09 | SUBMISSION.md / section 7; 01_research/sweep/NOVELTY.md / FedPLT | CORRECT-BUT-IMPRECISE | S1 | UNCHANGED / RETESTED |
| L10 | SUBMISSION.md / section 7; 01_research/sweep/NOVELTY.md / Belkin–Hsu–Xu | CORRECT-BUT-IMPRECISE | S1 | UNCHANGED / RETESTED |
| L11 | SUBMISSION.md / section 7; 01_research/sweep/NOVELTY.md / Donahue–Kleinberg | CORRECT-BUT-IMPRECISE | S1 | UNCHANGED / RETESTED |
| L12 | SUBMISSION.md / section 7; 01_research/sweep/NOVELTY.md / FedNova | CORRECT-BUT-IMPRECISE | S1 | UNCHANGED / RETESTED |
| L13 | SUBMISSION.md / section 7; 01_research/sweep/NOVELTY.md / MIFA | CORRECT-BUT-IMPRECISE | S1 | UNCHANGED / RETESTED |
| L14 | SUBMISSION.md / section 7; 01_research/sweep/NOVELTY.md / FedVARP | CORRECT | — | UNCHANGED / RETESTED |
| L15 | SUBMISSION.md / section 7; 01_research/sweep/NOVELTY.md / FFA-LoRA | CORRECT-BUT-IMPRECISE | S1 | UNCHANGED / RETESTED |
| R-sequential | 02_math/07_coverage_floor.md / Theorem 7.1s | OVERSTATED | S1 | NEW |
| R-persistent | 02_math/07_coverage_floor.md / reading after Theorem 7.1s | OVERSTATED | S1 | NEW |
| R-availability | 02_math/07_coverage_floor.md / Corollary 7.1a and Proposition 7.6 | WRONG | S2 | NEW |
| R-LM2 | SUBMISSION.md / §5.10; WORKLOG LM2 M1–M7 | CORRECT | — | NEW |
| R-LM2-S1 | SUBMISSION.md / §5.10 S1 row; WORKLOG LM2 M4 row | WRONG | S2 | NEW |
| R-sketch-blowup | SUBMISSION.md / §5.10 secondary table; WORKLOG M7 discussion | WRONG | S2 | NEW |
| R-D2 | SUBMISSION.md / §5.11; README; math07 §7.6 | OVERSTATED | S1 | NEW |
| R-D2-raw | code/results/lm/separability.jsonl; SUBMISSION.md / §5.11 | UNVERIFIABLE | S2 | NEW |
| R-device | SUBMISSION.md / §5.9; math07 §7.5 | OVERSTATED | S1 | NEW |
| R-rounding | SUBMISSION.md / §5.1 REV; §5.3 COVER L; §5.10 H | CORRECT-BUT-IMPRECISE | S3 | NEW |
| R-prereg-LM2 | WORKLOG LM2 preregistration; Git history | CORRECT-BUT-IMPRECISE | S3 | NEW |
| R-checks | code/check_identities.py; code/check_07_coverage.py | CORRECT | — | NEW |
| R-bib-author | 01_research/references.bib / yang2025fedlorasurvey; bib_verification.md | WRONG | S3 | NEW |
| R-gating | SUBMISSION.md / §1 and §5.10; README recommendation | UNSUPPORTED | S1 | NEW |
| R-design-clip | SUBMISSION.md / §2 method diagram | CORRECT-BUT-IMPRECISE | S3 | NEW |
| R-sketch-platform | SUBMISSION.md / §5.10 platform paragraph and “honest sketch costs nothing” | CORRECT-BUT-IMPRECISE | S3 | NEW |

## A02-P1 — Factor averaging error equals weighted factor cross-covariance.

**Location:** 02_math/02_failure_modes.md / Proposition 1

**Verdict:** CORRECT; severity none. **Revision assessment:** Original derivation and counterexample retained; checked against the new source and independently rerun numerical evidence where applicable.

**Algebra / independent derivation:** Expand sum p(B-Bbar)(A-Abar): the two mixed terms each equal Bbar Abar and the final term adds it back. The result is sum pBA-Bbar Abar. Submultiplicativity followed by weighted Cauchy–Schwarz gives the stated norm bound.

**Assumptions:** Common shapes and weights summing to one; no statistical independence required.

**Transfer to training:** An identity about weight matrices, not prediction error or accuracy.

**Adversarial test:** Unequal rectangular factors and nonuniform p: residual 4.49e-16; bound has positive slack 4.15756.

**Evidence:** scripts/math_and_design_checks.py -> math_design_output.json

## A02-P1-wording — Revised by explicit erratum: The error is bounded by the product of factor dispersions and is at most second order in bounded local updates. Agreement is sufficient, but not necessary, for zero error. Its magnitude need not increase monotonically with local work.

**Location:** 02_math/02_failure_modes.md / Proposition 1, Bound and Hidden dominance

**Verdict:** CORRECT-BUT-IMPRECISE; severity S3. **Revision assessment:** The opening erratum explicitly supersedes the stronger body. It addresses the substantive earlier finding. The body remains stale; quote the erratum when citing this result.

**Algebra / independent derivation:** Retained first-pass derivation/counterexample explaining this correction (references to incorrect wording refer to the original revision): If all A_k=A, unequal B_k still give exactly zero error. Cross-covariance can also cancel across clients. The bound is quadratic in bounded local increments but gives neither monotonic error growth nor an ordering of individual contributions.

**Assumptions:** A common initialization and bounded local gradient increments give an O(eta^2 tau_max^2) upper bound.

**Transfer to training:** E6a is an observed trend, not an identity forcing accuracy loss.

**Adversarial test:** Shared A and unequal B is an exact counterexample.

**Evidence:** scripts/math_and_design_checks.py -> math_design_output.json

**Exact proposed replacement:**

> The error is bounded by the product of factor dispersions and is at most second order in bounded local updates. Agreement is sufficient, but not necessary, for zero error. Its magnitude need not increase monotonically with local work.

## A02-T2 — Revised by explicit erratum: With rho_k=E[p_k I_k/sum_j p_j I_j], the first-order drift is -eta sum_k tau_k rho_k grad F_k. Its normalized weights are proportional to tau_k rho_k. Exact convergence to this surrogate is not established for a fixed local step size; it requires additional stochastic-approximation conditions.

**Location:** 02_math/02_failure_modes.md / Theorem 2

**Verdict:** CORRECT-BUT-IMPRECISE; severity S3. **Revision assessment:** The opening erratum explicitly supersedes the stronger body. It addresses the substantive earlier finding. The body remains stale; quote the erratum when citing this result.

**Algebra / independent derivation:** Retained first-pass derivation/counterexample explaining this correction (references to incorrect wording refer to the original revision): Write Delta_k=-eta tau_k grad F_k(theta)+R_k. Smoothness and bounded local gradients give ||R_k||<=eta^2 L G tau_k(tau_k-1)/2. Independence of selection and local noise gives E Delta=-eta sum tau_k rho_k grad F_k+O(eta^2 tau_max^2 LG). Normalize tau_k rho_k to obtain the first-order mean vector field. This expansion alone does not establish convergence to its exact stationary points at fixed eta.

**Assumptions:** rho already includes p. A bounded-gradient/moment condition and suitable stochastic-approximation step schedule are additional requirements for a limit-point theorem.

**Transfer to training:** The scoreboard p*tau*rho double-counts p under the document definition. Real schedules also correlate completed work and reporting after crashes.

**Adversarial test:** Two scalar quadratics with eta=.1 have actual FedAvg fixed point .5128205 versus first-order surrogate .5. q=0 yields zero share.

**Evidence:** scripts/math_and_design_checks.py -> math_design_output.json

**Exact proposed replacement:**

> With rho_k=E[p_k I_k/sum_j p_j I_j], the first-order drift is -eta sum_k tau_k rho_k grad F_k. Its normalized weights are proportional to tau_k rho_k. Exact convergence to this surrogate is not established for a fixed local step size; it requires additional stochastic-approximation conditions.

## A02-C2a — Revised by explicit erratum: Quadratic data weighting holds in the epoch-based special case tau_k proportional to n_k. The experimental step budgets are not proportional to data size, so their dominance must be calculated from the actual schedule.

**Location:** 02_math/02_failure_modes.md / Corollary 2a

**Verdict:** CORRECT-BUT-IMPRECISE; severity S3. **Revision assessment:** The opening erratum explicitly supersedes the stronger body. It addresses the substantive earlier finding. The body remains stale; quote the erratum when citing this result.

**Algebra / independent derivation:** Retained first-pass derivation/counterexample explaining this correction (references to incorrect wording refer to the original revision): With all clients present, rho=p and tau_k proportional to n_k, so tau_k rho_k normalized is n_k^2/sum n_j^2. For (.6,.1,.1,.1,.1), .36/(.36+.04)=.9. Enumeration of 16 masks with client 0 always on gives rho0=.76220238 and effective weight .95057222.

**Assumptions:** Requires tau proportional to data size and the stated selection model.

**Transfer to training:** The actual 40/20/10/4/2 steps divided by 2000/800/600/400/200 are .02/.025/.016667/.01/.01, not constant.

**Adversarial test:** Enumerated all masks; compared actual work/data ratios.

**Evidence:** scripts/math_and_design_checks.py -> math_design_output.json

**Exact proposed replacement:**

> Quadratic data weighting holds in the epoch-based special case tau_k proportional to n_k. The experimental step budgets are not proportional to data size, so their dominance must be calculated from the actual schedule.

## A02-C2b — Uniform nominal weights retain work/availability bias.

**Location:** 02_math/02_failure_modes.md / Corollary 2b

**Verdict:** CORRECT; severity none. **Revision assessment:** Original derivation and counterexample retained; checked against the new source and independently rerun numerical evidence where applicable.

**Algebra / independent derivation:** Substitute p_k=1/K into rho: rho_k=E[I_k/|S|]. Then the drift coefficients remain tau_k rho_k. Equal nominal weights cancel neither unequal tau nor unequal reporting probability.

**Assumptions:** Same first-order conditions as T2.

**Transfer to training:** Actual participation-model calculation gives FedAvg-uniform client-0 top weight .623540.

**Adversarial test:** Full participation still leaves tau-weighting; equal tau still leaves availability weighting.

**Evidence:** scripts/math_and_design_checks.py -> math_design_output.json

## A02-C2c — Revised by explicit erratum: Norm weighting can amplify clients with large local updates. Its first-order coefficient is tau_k E[I_k p_k tau_k ||grad F_k||/sum_j I_j p_j tau_j ||grad F_j||]; it is generally state-dependent and is not the earlier rho multiplied by an independent factor.

**Location:** 02_math/02_failure_modes.md / Corollary 2c

**Verdict:** CORRECT-BUT-IMPRECISE; severity S3. **Revision assessment:** The opening erratum explicitly supersedes the stronger body. It addresses the substantive earlier finding. The body remains stale; quote the erratum when citing this result.

**Algebra / independent derivation:** Retained first-pass derivation/counterexample explaining this correction (references to incorrect wording refer to the original revision): If gradients are fixed and nonzero, Delta approximately -eta tau g. But the normalizing denominator for norm weighting is itself gradient-dependent and random: E[I_k ||Delta_k||/sum_j I_j ||Delta_j||] cannot generally be expressed using the old rho.

**Assumptions:** Only a heuristic scaling under fixed directions, small local drift, and controlled denominators.

**Transfer to training:** Does not define a fixed surrogate objective in a nonlinear network.

**Adversarial test:** At a zero gradient the proposed factor vanishes; changing another client norm changes all denominators.

**Evidence:** scripts/math_and_design_checks.py -> math_design_output.json

**Exact proposed replacement:**

> Norm weighting can amplify clients with large local updates. Its first-order coefficient is tau_k E[I_k p_k tau_k ||grad F_k||/sum_j I_j p_j tau_j ||grad F_j||]; it is generally state-dependent and is not the earlier rho multiplied by an independent factor.

## A02-C2d — Revised by explicit erratum: Top-only clients have zero direct coefficient in a lower-block FedNova average. R4 measures this allocation effect. It does not by itself prove impossibility for every server rule or convergence to a single alternative objective.

**Location:** 02_math/02_failure_modes.md / Corollary 2d

**Verdict:** CORRECT-BUT-IMPRECISE; severity S3. **Revision assessment:** The opening erratum explicitly supersedes the stronger body. It addresses the substantive earlier finding. The body remains stale; quote the erratum when citing this result.

**Algebra / independent derivation:** Retained first-pass derivation/counterexample explaining this correction (references to incorrect wording refer to the original revision): The block indicator is identically zero for an uncovered client; its coefficient in the direct blockwise weighted sum is zero. Different block weights need not be the gradient of any single scalar objective: F1=(x^2+z^2)/2, F2=F1+c*x*z, lower observed only from client 1, top from both gives cross-partials 0 and c/2.

**Assumptions:** A direct per-block aggregation statement, not an information-theoretic statement about all history.

**Transfer to training:** R4 coefficients reproduce, but cross-block information and adaptive trajectories need separate treatment.

**Adversarial test:** Zero lower coefficient and unequal cross-partials tested; adaptive-history counterexample below.

**Evidence:** scripts/math_and_design_checks.py -> math_design_output.json

**Exact proposed replacement:**

> Top-only clients have zero direct coefficient in a lower-block FedNova average. R4 measures this allocation effect. It does not by itself prove impossibility for every server rule or convergence to a single alternative objective.

## A02-P3 — Revised by explicit erratum: In the full-participation first-order approximation, FedAvg weights coincide with inverse-variance weights if v_k is proportional to 1/(n_k tau_k). This is a statistical analogy, not an assumption enforced by FedAvg.

**Location:** 02_math/02_failure_modes.md / Proposition 3

**Verdict:** CORRECT-BUT-IMPRECISE; severity S3. **Revision assessment:** The opening erratum explicitly supersedes the stronger body. It addresses the substantive earlier finding. The body remains stale; quote the erratum when citing this result.

**Algebra / independent derivation:** Retained first-pass derivation/counterexample explaining this correction (references to incorrect wording refer to the original revision): Inverse variance weights with v_k=C/(n_k tau_k) normalize to n_k tau_k/sum n_j tau_j, exactly the full-participation first-order FedAvg coefficients.

**Assumptions:** The variance relation is imposed, not inferred from FedAvg; partial participation changes the coefficients.

**Transfer to training:** An algebraic analogy does not show real gradient measurements have these variances or no heterogeneity.

**Adversarial test:** Equal n, unequal tau; unequal n, equal tau; and q=0 break an unconditional equivalence.

**Evidence:** scripts/math_and_design_checks.py -> math_design_output.json

**Exact proposed replacement:**

> In the full-participation first-order approximation, FedAvg weights coincide with inverse-variance weights if v_k is proportional to 1/(n_k tau_k). This is a statistical analogy, not an assumption enforced by FedAvg.

## A02-P4 — Revised by explicit erratum: The exact one-step removal identity holds for a nonempty remaining reporting set. Persistent heterogeneity can create participation noise; its absolute magnitude need not persist under decaying step sizes or at coincident gradients.

**Location:** 02_math/02_failure_modes.md / Proposition 4

**Verdict:** CORRECT-BUT-IMPRECISE; severity S3. **Revision assessment:** The opening erratum explicitly supersedes the stronger body. It addresses the substantive earlier finding. The body remains stale; quote the erratum when citing this result.

**Algebra / independent derivation:** Retained first-pass derivation/counterexample explaining this correction (references to incorrect wording refer to the original revision): Let P=sum_S p. Agg(S)=p_j Delta_j/P+(P-p_j)Agg(S\j)/P. Subtraction gives (p_j/P)(Delta_j-Agg(S\j)). For common tau and small eta this has the stated gradient form.

**Assumptions:** S\j must be nonempty; perpetual nonzero perturbation requires persistent heterogeneity and nonvanishing step sizes.

**Transfer to training:** Forgetting/stability outcomes need dynamics and cannot be deduced from this one-step identity.

**Adversarial test:** All client gradients identical gives zero; eta tending to zero removes absolute jitter.

**Evidence:** scripts/math_and_design_checks.py -> math_design_output.json

**Exact proposed replacement:**

> The exact one-step removal identity holds for a nonempty remaining reporting set. Persistent heterogeneity can create participation noise; its absolute magnitude need not persist under decaying step sizes or at coincident gradients.

## A03-L1.1 — Fixed-basis adapter aggregation is exactly linear.

**Location:** 02_math/03_chorus.md / Lemma 1.1

**Verdict:** CORRECT; severity none. **Revision assessment:** Original derivation and counterexample retained; checked against the new source and independently rerun numerical evidence where applicable.

**Algebra / independent derivation:** For fixed U,V, sum a_k U S_k V^T=U(sum a_k S_k)V^T by distributivity. The same identity for fixed A and variable B gives sum a_k B_k A=(sum a_k B_k)A.

**Assumptions:** Every client must use the identical bases and scaling.

**Transfer to training:** No statement of linearity of the entire network, nor equality of optimum accuracy to trainable A,B.

**Adversarial test:** Unequal weights and unequal client S; if client bases differ the identity no longer applies.

**Evidence:** Independent distributive-law derivation here; scripts/math_and_design_checks.py factor_covariance

## A03-capacity — Revised by explicit erratum: A shared gradient-SVD basis gives exact matrix aggregation and a good initial rank-r projection for the sketched gradient. No general no-accuracy-loss guarantee is established; E16 is a small empirical capacity comparison.

**Location:** 02_math/03_chorus.md / section 1, gradient-SVD initialization

**Verdict:** CORRECT-BUT-IMPRECISE; severity S3. **Revision assessment:** The opening erratum explicitly supersedes the stronger body. It addresses the substantive earlier finding. The body remains stale; quote the erratum when citing this result.

**Algebra / independent derivation:** Retained first-pass derivation/counterexample explaining this correction (references to incorrect wording refer to the original revision): A rank-r right singular subspace optimizes the Frobenius projection of the particular sketched matrix. It cannot represent arbitrary later updates outside its row space.

**Assumptions:** Full target-weighted gradient access and persistent suitable subspaces are not guaranteed.

**Transfer to training:** E16 supports a small measured comparison only. LM sketch uses full-depth gradients from all clients, including weak clients, creating extra startup access.

**Adversarial test:** Choose a later gradient orthogonal to A: its projection is zero.

**Evidence:** scripts/math_and_design_checks.py -> math_design_output.json

**Exact proposed replacement:**

> A shared gradient-SVD basis gives exact matrix aggregation and a good initial rank-r projection for the sketched gradient. No general no-accuracy-loss guarantee is established; E16 is a small empirical capacity comparison.

## A03-T3.1 — Revised by explicit erratum: For known independent Gaussian random effects and measurement noise, the displayed estimator is the proper conditional posterior mean under a flat location prior. Under second-moment assumptions alone it is the best linear unbiased predictor with fixed weights.

**Location:** 02_math/03_chorus.md / Theorem 3.1

**Verdict:** CORRECT-BUT-IMPRECISE; severity S3. **Revision assessment:** The opening erratum explicitly supersedes the stronger body. It addresses the substantive earlier finding. The body remains stale; quote the erratum when citing this result.

**Algebra / independent derivation:** Retained first-pass derivation/counterexample explaining this correction (references to incorrect wording refer to the original revision): For known Gaussian beta_k~N(0,tau^2 I), independent epsilon_k~N(0,v_k I), set w_k=1/(tau^2+v_k), W=sum observed w, muhat=sum w y/W, lambda=tau^2 w. Conditional client mean is lambda*y+(1-lambda)*muhat; missing clients have mean muhat. Thus target weights are pi_k lambda_k+Lambda w_k/W, Lambda=1-sum observed pi lambda.

**Assumptions:** A flat prior is an improper location prior; the posterior is proper when W>0. Moment assumptions alone imply BLUP, not all-estimator posterior optimality.

**Transfer to training:** Empirical tau, correlated memory, current-report weights and non-Gaussian gradients void automatic MMSE transfer.

**Adversarial test:** One missing client, nonuniform pi, diffuse Gaussian prior covariance calculation: .30646635 agrees with independent KKT risk .3064663545.

**Evidence:** scripts/math_and_design_checks.py -> math_design_output.json

**Exact proposed replacement:**

> For known independent Gaussian random effects and measurement noise, the displayed estimator is the proper conditional posterior mean under a flat location prior. Under second-moment assumptions alone it is the best linear unbiased predictor with fixed weights.

## A03-C3.2 — Linear risk and constrained optimum.

**Location:** 02_math/03_chorus.md / Corollary 3.2

**Verdict:** CORRECT; severity none. **Revision assessment:** Original derivation and counterexample retained; checked against the new source and independently rerun numerical evidence where applicable.

**Algebra / independent derivation:** For sum a=1, the unknown mean cancels from sum a y-sum pi theta. Independence yields R(a)=tau^2||a-pi||^2+sum a_k^2 v_k (with a=0 for missing observations). Lagrange differentiation yields (tau^2+v_k)a_k=tau^2 pi_k+c; summing gives c=Lambda/W. This is the displayed omega.

**Assumptions:** Fixed nonrandom coefficients; known variance; zero-mean independent effects/noise.

**Transfer to training:** Current-data plug-in weights are not covered by this fixed-weight optimization.

**Adversarial test:** KKT residual 5.55e-17 with a missing client and nonuniform pi.

**Evidence:** scripts/math_and_design_checks.py -> math_design_output.json

## A03-C3.3 — Revised by explicit erratum: Holding the other inputs and tau^2>0 fixed, the displayed influence ceiling holds. It need not be strictly below one and does not guarantee robustness when a client can change the estimated hyperparameters.

**Location:** 02_math/03_chorus.md / Corollary 3.3

**Verdict:** CORRECT-BUT-IMPRECISE; severity S3. **Revision assessment:** The opening erratum explicitly supersedes the stronger body. It addresses the substantive earlier finding. The body remains stale; quote the erratum when citing this result.

**Algebra / independent derivation:** Retained first-pass derivation/counterexample explaining this correction (references to incorrect wording refer to the original revision): Let w=1/(tau^2+v_k). Rearranging omega_k=[pi_k(1+tau^2 W_-k)+Lambda_-k]w/(w+W_-k). For tau^2>0, w<=1/tau^2, giving omega_k<=pi_k+Lambda_-k/(1+tau^2 W_-k).

**Assumptions:** Other variances and tau must stay fixed. For K=1 the ceiling is 1; tau=0 requires separate limiting treatment.

**Transfer to training:** An estimated tau can change after a report; this is not full manipulation or Byzantine robustness.

**Adversarial test:** v_k to zero, one observer, and tau to zero.

**Evidence:** scripts/math_and_design_checks.py -> math_design_output.json

**Exact proposed replacement:**

> Holding the other inputs and tau^2>0 fixed, the displayed influence ceiling holds. It need not be strictly below one and does not guarantee robustness when a client can change the estimated hyperparameters.

## A03-C3.4 — Revised by explicit erratum: Under the matching random-effects model the personalized optimal linear estimates have the same shrinkage form, and their pi-weighted average is the target EB estimate. Coalition stability of personalized model-sharing does not establish coalition stability of one shared aggregate.

**Location:** 02_math/03_chorus.md / Corollary 3.4

**Verdict:** CORRECT-BUT-IMPRECISE; severity S3. **Revision assessment:** The opening erratum explicitly supersedes the stronger body. It addresses the substantive earlier finding. The body remains stale; quote the erratum when citing this result.

**Algebra / independent derivation:** Retained first-pass derivation/counterexample explaining this correction (references to incorrect wording refer to the original revision): Each personalized posterior mean has own-data coefficient lambda and pooled coefficient 1-lambda. Weighting those means by pi gives the target posterior mean, by linearity of conditional expectation. Equality of these weights to a personalized model-sharing optimum is algebraic; stability of personalized outcomes does not imply stability of a single voted model.

**Assumptions:** The Donahue–Kleinberg utility and personalized allocation are separate assumptions.

**Transfer to training:** Clients receiving one shared nonlinear model do not receive their individually optimal models.

**Adversarial test:** Two clients with different preferred means generally prefer different personalized shrinkage estimates.

**Evidence:** scripts/math_and_design_checks.py -> math_design_output.json

**Exact proposed replacement:**

> Under the matching random-effects model the personalized optimal linear estimates have the same shrinkage form, and their pi-weighted average is the target EB estimate. Coalition stability of personalized model-sharing does not establish coalition stability of one shared aggregate.

## A03-memory — Revised by explicit erratum: The Joseph update is exact for the stated independent unbiased linear-noise model. In training, q times displacement is a drift-uncertainty heuristic; its calibration and cross-block error correlations require validation.

**Location:** 02_math/03_chorus.md / section 4

**Verdict:** CORRECT-BUT-IMPRECISE; severity S3. **Revision assessment:** The opening erratum explicitly supersedes the stronger body. It addresses the substantive earlier finding. The body remains stale; quote the erratum when citing this result.

**Algebra / independent derivation:** Retained first-pass derivation/counterexample explaining this correction (references to incorrect wording refer to the original revision): For independent unbiased prior error variance Pminus and new noise v, combining with gain K gives Pplus=(1-K)^2 Pminus+K^2 v; minimizing gives K=Pminus/(Pminus+v). Adding independent zero-mean process noise Q gives Pminus=Pplus_old+Q.

**Assumptions:** Curvature-induced drift is not automatically independent zero-mean process noise; errors are correlated through common iterates. Block movement alone can omit effects of other blocks.

**Transfer to training:** The secant-q rule is a heuristic uncertainty model, not calibrated Bayesian filtering in this training loop.

**Adversarial test:** At identical snapshot/current theta, nonzero stored estimation error remains; coupled Hessian permits gradient change from another block.

**Evidence:** scripts/math_and_design_checks.py -> math_design_output.json

**Exact proposed replacement:**

> The Joseph update is exact for the stated independent unbiased linear-noise model. In training, q times displacement is a drift-uncertainty heuristic; its calibration and cross-block error correlations require validation.

## A03-L5.1 — Revised by explicit erratum: In a stable scalar quadratic with fixed bias and iid gradient noise, the exact noise factor is eta h/(2-eta h), approximately eta h/2 for small eta h. Using this factor for nonlinear staleness-aware aggregation is heuristic.

**Location:** 02_math/03_chorus.md / Lemma 5.1

**Verdict:** CORRECT-BUT-IMPRECISE; severity S3. **Revision assessment:** The opening erratum explicitly supersedes the stronger body. It addresses the substantive earlier finding. The body remains stale; quote the erratum when citing this result.

**Algebra / independent derivation:** Retained first-pass derivation/counterexample explaining this correction (references to incorrect wording refer to the original revision): For e_next=(1-eta h)e-eta(b+epsilon), stationary mean is -b/h and centered variance C=(1-eta h)^2 C+eta^2 v, hence C=eta v/[h(2-eta h)]. Multiplying MSE by h^2 gives b^2+eta h v/(2-eta h), approximately b^2+(eta h/2)v.

**Assumptions:** Scalar quadratic, iid innovations, 0<eta h<2, fixed bias.

**Transfer to training:** Staleness is not generally a constant bias and momentum needs a different factor. Implemented clipping prevents exact c->0 below its floor.

**Adversarial test:** eta h approaches 2 gives divergent variance; beta=0 matches the later heavy-ball formula.

**Evidence:** scripts/math_and_design_checks.py -> math_design_output.json

**Exact proposed replacement:**

> In a stable scalar quadratic with fixed bias and iid gradient noise, the exact noise factor is eta h/(2-eta h), approximately eta h/2 for small eta h. Using this factor for nonlinear staleness-aware aggregation is heuristic.

## A03-DL — Revised by explicit erratum: The untruncated method-of-moments estimator uses the displayed DL denominator. Its precision depends on measurement noise and coordinate dependence; for equal variances and independent Gaussian coordinates its relative SD is sqrt(2/[D(K-1)])(1+v/tau^2). Positive-part clipping is biased.

**Location:** 02_math/03_chorus.md / section 6, tau-squared estimator

**Verdict:** CORRECT-BUT-IMPRECISE; severity S3. **Revision assessment:** The opening erratum explicitly supersedes the stronger body. It addresses the substantive earlier finding. The body remains stale; quote the erratum when citing this result.

**Algebra / independent derivation:** Retained first-pass derivation/counterexample explaining this correction (references to incorrect wording refer to the original revision): For u_k=1/v_k and weighted mean, Q=sum u_k(y_k-ybar_u)^2 has E Q=(K-1)+tau^2[sum u-sum u^2/sum u]. Dividing Q-(K-1) by that denominator is unbiased before positive-part clipping. With equal v and D independent coordinates, relative SD is sqrt(2/[D(K-1)])*(tau^2+v)/tau^2.

**Assumptions:** K>=2, positive v, independent coordinates for the quoted precision. Clipping introduces upward bias; correlated coordinates reduce effective D.

**Transfer to training:** At low heterogeneity a large dimension alone does not ensure a precise estimate.

**Adversarial test:** K=5,D=64,v=1,tau^2=.01 gives relative SD 8.927 rather than .0884; K=1 denominator zero.

**Evidence:** scripts/math_and_design_checks.py -> math_design_output.json

**Exact proposed replacement:**

> The untruncated method-of-moments estimator uses the displayed DL denominator. Its precision depends on measurement noise and coordinate dependence; for equal variances and independent Gaussian coordinates its relative SD is sqrt(2/[D(K-1)])(1+v/tau^2). Positive-part clipping is biased.

## A04-T1 — Revised by explicit erratum: The ceiling is conditional on fixed positive tau^2 and the other inputs. Recovery of pi requires every v_k/tau^2 to vanish and every target client to be represented; it is not guaranteed by learning-rate decay alone.

**Location:** 02_math/04_guarantees.md / Theorem 1

**Verdict:** CORRECT-BUT-IMPRECISE; severity S3. **Revision assessment:** The opening erratum explicitly supersedes the stronger body. It addresses the substantive earlier finding. The body remains stale; quote the erratum when citing this result.

**Algebra / independent derivation:** Retained first-pass derivation/counterexample explaining this correction (references to incorrect wording refer to the original revision): The factorization and ceiling follow from A03-C3.3. As all v_k/tau^2 tend to zero with every client represented, lambda_k tends to one, Lambda tends to zero and omega tends to pi.

**Assumptions:** tau^2>0, fixed other inputs; strict ceiling needs other informative clients.

**Transfer to training:** A permanent nonzero staleness variance or a variance/c-factor floor can prevent the stated limit.

**Adversarial test:** K=1 and simultaneous tau^2=v->0 invalidate unconditional strictness/fairness wording.

**Evidence:** scripts/math_and_design_checks.py -> math_design_output.json

**Exact proposed replacement:**

> The ceiling is conditional on fixed positive tau^2 and the other inputs. Recovery of pi requires every v_k/tau^2 to vanish and every target client to be represented; it is not guaranteed by learning-rate decay alone.

## A04-T2 — Revised by explicit erratum: The Gaussian conditional posterior mean is MMSE. With only the stated moments, omega is optimal among fixed linear unbiased estimators, and their excess risk is (a-omega)^T(tau^2 I+diag v)(a-omega).

**Location:** 02_math/04_guarantees.md / Theorem 2

**Verdict:** CORRECT-BUT-IMPRECISE; severity S3. **Revision assessment:** The opening erratum explicitly supersedes the stronger body. It addresses the substantive earlier finding. The body remains stale; quote the erratum when citing this result.

**Algebra / independent derivation:** Retained first-pass derivation/counterexample explaining this correction (references to incorrect wording refer to the original revision): Use A03-T3.1 for Gaussian posterior MMSE and A03-C3.2 for BLUP. For H=tau^2 I+diag(v), expansion around omega gives R(a)-R(omega)=(a-omega)^T H(a-omega), since the linear term is proportional to sum(a-omega)=0.

**Assumptions:** All-estimator statement requires Gaussian conditional model; the quadratic identity concerns fixed linear unbiased coefficients.

**Transfer to training:** Adaptive plug-in weights and dependent memories are outside this proof.

**Adversarial test:** Nonuniform pi with missing reports gives excess-risk residual 2.22e-16; skewed location family defeats universal MMSE claim.

**Evidence:** scripts/math_and_design_checks.py -> math_design_output.json

**Exact proposed replacement:**

> The Gaussian conditional posterior mean is MMSE. With only the stated moments, omega is optimal among fixed linear unbiased estimators, and their excess risk is (a-omega)^T(tau^2 I+diag v)(a-omega).

## A04-T3ab — Delegated-mass L1 and chi-squared bounds.

**Location:** 02_math/04_guarantees.md / Theorem 3(a,b)

**Verdict:** CORRECT; severity none. **Revision assessment:** Original derivation and counterexample retained; checked against the new source and independently rerun numerical evidence where applicable.

**Algebra / independent derivation:** Write omega-pi=-d+Lambda w/W with d_k=pi_k(1-lambda_k), sum d=Lambda. Triangle inequality gives ||omega-pi||1<=2Lambda. For pi_min>0, sum(omega-pi)^2/pi<=||omega-pi||1^2/pi_min<=4Lambda^2/pi_min.

**Assumptions:** Include missing clients with lambda=0 and positive pi on the target support.

**Transfer to training:** A bound on coefficient mismatch, not a proof of empirical objective convergence.

**Adversarial test:** Nonuniform pi with a missing client: .66936<=1.3267. pi_min=0 makes the chi bound undefined.

**Evidence:** scripts/math_and_design_checks.py -> math_design_output.json

## A04-T3c — Revised by explicit erratum: The mismatch bound vanishes if all target clients are represented and max_k v_k/tau^2 tends to zero. No exact vanishing claim follows from v_k->0 without controlling tau^2 and implementation floors.

**Location:** 02_math/04_guarantees.md / Theorem 3(c)

**Verdict:** CORRECT-BUT-IMPRECISE; severity S3. **Revision assessment:** The opening erratum explicitly supersedes the stronger body. It addresses the substantive earlier finding. The body remains stale; quote the erratum when citing this result.

**Algebra / independent derivation:** Retained first-pass derivation/counterexample explaining this correction (references to incorrect wording refer to the original revision): The sufficient limit is v_k/tau^2->0, making every lambda->1. v->0 alone is insufficient if tau^2 also goes to zero; at tau=0 weights remain normalized inverse variance rather than general pi.

**Assumptions:** Complete coverage and compatible joint limits are needed.

**Transfer to training:** The code has positive numerical floors and staleness need not vanish.

**Adversarial test:** Take tau^2=v_k tending to zero with nonuniform pi; lambda stays 1/2.

**Evidence:** scripts/math_and_design_checks.py -> math_design_output.json

**Exact proposed replacement:**

> The mismatch bound vanishes if all target clients are represented and max_k v_k/tau^2 tends to zero. No exact vanishing claim follows from v_k->0 without controlling tau^2 and implementation floors.

## A04-T4 — Revised by explicit erratum: The perturbation bound applies when one variance and its measurement change while the other model inputs remain fixed and tau^2>0. Stationarity alone does not make stochastic report noise vanish.

**Location:** 02_math/04_guarantees.md / Theorem 4

**Verdict:** CORRECT-BUT-IMPRECISE; severity S3. **Revision assessment:** The opening erratum explicitly supersedes the stronger body. It addresses the substantive earlier finding. The body remains stale; quote the erratum when citing this result.

**Algebra / independent derivation:** Retained first-pass derivation/counterexample explaining this correction (references to incorrect wording refer to the original revision): KKT equations at variances v and v+Delta v_j, subtracted and dotted with d=omega_new-omega_old, give tau^2||d||^2<=|Delta v_j| omega_old,j |d_j| and hence ||d||<=omega_old,j|Delta v_j|/tau^2. Add the changed measurement term and use Cauchy–Schwarz for the aggregate bound.

**Assumptions:** Positive tau^2 and all other inputs fixed. Finite nonnegative variances keep the quadratic convex.

**Transfer to training:** A real dropout can change muhat,tau estimates,memory and reporting simultaneously; fresh stochastic noise does not disappear at a stationary point.

**Adversarial test:** Independent searches found maximum full-bound ratio .92677; tau=0 gives no stated bound.

**Evidence:** scripts/math_and_design_checks.py -> math_design_output.json

**Exact proposed replacement:**

> The perturbation bound applies when one variance and its measurement change while the other model inputs remain fixed and tau^2>0. Stationarity alone does not make stochastic report noise vanish.

## A04-T5 — Revised by explicit erratum: Theorem 5 is a conditional convergence sketch for predictable coefficients and explicitly bounded bias, variance and local-drift errors. These conditions have not been proved for the implemented plug-in memory estimator, so no convergence theorem for that implementation is claimed.

**Location:** 02_math/04_guarantees.md / Theorem 5, convergence sketch

**Verdict:** CORRECT-BUT-IMPRECISE; severity S3. **Revision assessment:** The opening erratum explicitly supersedes the stronger body. It addresses the substantive earlier finding. The body remains stale; quote the erratum when citing this result.

**Algebra / independent derivation:** Retained first-pass derivation/counterexample explaining this correction (references to incorrect wording refer to the original revision): A descent proof can work under an explicit filtration: decompose the estimate into target gradient, conditional bias and martingale innovation; apply smoothness, Young inequalities and the chi mismatch bound, then telescope. The claimed small-mismatch condition makes gamma/4-(9gamma/4)chi(beta_dissim^2-1)>=gamma/8, consistent with the sketch constants. The proof does not establish those conditional-error properties for reused memories and current-report plug-in weights.

**Assumptions:** Need predictable/lagged weights or a new bias analysis, bounded relevant moments/local drift, calibrated bias/variance bounds, and a step schedule that drives all floor terms to zero. A1–A3 alone are insufficient.

**Transfer to training:** WORKLOG C15 correctly says sketch; treating it as a proved convergence guarantee elsewhere is unjustified.

**Adversarial test:** Current y changes tauhat and omega, so E[omega(y)epsilon|past] need not be zero. Persistent drift/noise floors survive eta decay.

**Evidence:** Independent descent/KKT analysis in this entry; code/chorus.py data-dependent hyperparameters; WORKLOG C15/E9

**Exact proposed replacement:**

> Theorem 5 is a conditional convergence sketch for predictable coefficients and explicitly bounded bias, variance and local-drift errors. These conditions have not been proved for the implemented plug-in memory estimator, so no convergence theorem for that implementation is claimed.

## A04-P6 — Revised by explicit erratum: The normalized innovation has expectation one under independent unbiased errors and calibrated variances. Departures from one diagnose model mismatch, not a specific cause such as client dishonesty.

**Location:** 02_math/04_guarantees.md / Proposition 6

**Verdict:** CORRECT-BUT-IMPRECISE; severity S3. **Revision assessment:** The opening erratum explicitly supersedes the stronger body. It addresses the substantive earlier finding. The body remains stale; quote the erratum when citing this result.

**Algebra / independent derivation:** Retained first-pass derivation/counterexample explaining this correction (references to incorrect wording refer to the original revision): For independent centered innovation components with total variance D(Pminus+v), E||innovation||^2/[D(Pminus+v)]=1. Mean bias adds ||bias||^2/[D(Pminus+v)].

**Assumptions:** Known/calibrated variances and independent unbiased prior/new errors.

**Transfer to training:** The statistic cannot distinguish dishonesty, distribution shift, curvature drift and variance misspecification.

**Adversarial test:** A nonzero mean innovation raises its expectation even with honest reports.

**Evidence:** Independent second-moment derivation here

**Exact proposed replacement:**

> The normalized innovation has expectation one under independent unbiased errors and calibrated variances. Departures from one diagnose model mismatch, not a specific cause such as client dishonesty.

## A04-P7 — Revised by explicit erratum: The memoryless estimator can be computed from secure sums, including reporter counts and the required precision moments. This is not a secure-aggregation implementation of the full per-client memory algorithm.

**Location:** 02_math/04_guarantees.md / Proposition 7

**Verdict:** CORRECT-BUT-IMPRECISE; severity S3. **Revision assessment:** The opening erratum explicitly supersedes the stronger body. It addresses the substantive earlier finding. The body remains stale; quote the erratum when citing this result.

**Algebra / independent derivation:** Retained first-pass derivation/counterexample explaining this correction (references to incorrect wording refer to the original revision): muhat=sum w y/sum w; weighted dispersion follows from sum w||y||^2-||sum wy||^2/sum w. DL also requires counts and sums of squared precisions. These are sums and can be securely aggregated.

**Assumptions:** Use the complete listed statistics, positive denominators and common block layouts.

**Transfer to training:** Does not implement secure aggregation of per-client persistent memory; arbitrary per-client diagnostics need access or additional protocols.

**Adversarial test:** Only one reporter makes DL undefined; secure sums do not reveal the per-client histories needed by CHORUS.

**Evidence:** Independent sufficient-statistic expansion here

**Exact proposed replacement:**

> The memoryless estimator can be computed from secure sums, including reporter counts and the required precision moments. This is not a secure-aggregation implementation of the full per-client memory algorithm.

## A06-P6.2 — Revised by explicit erratum: The prediction error equals the snapshot estimation error plus the integrated Hessian approximation error. The displacement-only bound applies only when the stored snapshot gradient is exact.

**Location:** 02_math/06_early_departure.md / Proposition 6.2

**Verdict:** CORRECT-BUT-IMPRECISE; severity S3. **Revision assessment:** The opening erratum explicitly supersedes the stronger body. It addresses the substantive earlier finding. The body remains stale; quote the erratum when citing this result.

**Algebra / independent derivation:** Retained first-pass derivation/counterexample explaining this correction (references to incorrect wording refer to the original revision): For stored m at snapshot theta0, predicted m+Hhat(theta-theta0), the error is [m-grad F(theta0)]+integral_0^1[Hhat-H(theta0+t d)]d dt. The first term is omitted unless memory is exact.

**Assumptions:** Exact snapshot gradients are stronger than noisy stored gradients.

**Transfer to training:** The identity cannot establish accurate memory from an inaccurate initial snapshot.

**Adversarial test:** theta=theta0=0, true gradient=0, stored memory=1: actual error magnitude 1, claimed displacement error 0.

**Evidence:** scripts/math_and_design_checks.py -> math_design_output.json

**Exact proposed replacement:**

> The prediction error equals the snapshot estimation error plus the integrated Hessian approximation error. The displacement-only bound applies only when the stored snapshot gradient is exact.

## A06-P6.3 — Revised by explicit erratum: For fixed tau^2,P and kappa>0 with P<=tau^2, ||theta-theta_snapshot||<=sqrt(D*(tau^2-P)/kappa) is sufficient for omega_k>=pi_k/2. It is not necessary, and changing uncertainty estimates invalidate an unconditional lifetime interpretation.

**Location:** 02_math/06_early_departure.md / Proposition 6.3

**Verdict:** CORRECT-BUT-IMPRECISE; severity S3. **Revision assessment:** The opening erratum explicitly supersedes the stronger body. It addresses the substantive earlier finding. The body remains stale; quote the erratum when citing this result.

**Algebra / independent derivation:** Retained first-pass derivation/counterexample explaining this correction (references to incorrect wording refer to the original revision): lambda=tau^2/(tau^2+P+kappa||d||^2/D) is at least 1/2 when P+kappa||d||^2/D<=tau^2. Since omega_k>=pi_k lambda_k, this is sufficient for omega_k>=pi_k/2. For kappa>0 and P<=tau^2 the Euclidean radius is sqrt(D*(tau^2-P)/kappa). Replacing q by r at identical P and tau enlarges that radius by sqrt(q/r).

**Assumptions:** Hold tau,P and curvature surrogate fixed; if P>tau^2 there is no such radius, if kappa=0 treat directly.

**Transfer to training:** Not a necessary condition because delegated mass can increase omega; not a guarantee of indefinite memory retention.

**Adversarial test:** P>tau^2, kappa=0 and nonzero delegated mass.

**Evidence:** Independent inequality derivation here

**Exact proposed replacement:**

> For fixed tau^2,P and kappa>0 with P<=tau^2, ||theta-theta_snapshot||<=sqrt(D*(tau^2-P)/kappa) is sufficient for omega_k>=pi_k/2. It is not necessary, and changing uncertainty estimates invalidate an unconditional lifetime interpretation.

## A06-6.9 — Revised by explicit erratum: Curvature and exit-summary memory worked on the favorable diagonal toy but did not retain the unique departing domain in the recorded small-net experiments. These results do not establish that such methods can work only near diagonal curvature.

**Location:** 02_math/06_early_departure.md / section 6.9

**Verdict:** CORRECT-BUT-IMPRECISE; severity S3. **Revision assessment:** The opening erratum explicitly supersedes the stronger body. It addresses the substantive earlier finding. The body remains stale; quote the erratum when citing this result.

**Algebra / independent derivation:** Retained first-pass derivation/counterexample explaining this correction (references to incorrect wording refer to the original revision): Curvature transport is exact for a quadratic with its exact Hessian, which need not be diagonal. A diagonal surrogate can fail through unmodeled cross-coordinate curvature and snapshot error.

**Assumptions:** The diagonal toy is favorable by construction; synthetic-network results do not characterize all architectures.

**Transfer to training:** The negative small-net results are on file as rounded summaries, not per-seed raw outputs for E10–E13.

**Adversarial test:** A dense quadratic with exact H gives perfect transport; diagonalness is not necessary.

**Evidence:** code/results/toy_sim_v4_departure.txt, smallnet_e10_departure.txt, smallnet_e11_exit_summary.txt; independent quadratic argument

**Exact proposed replacement:**

> Curvature and exit-summary memory worked on the favorable diagonal toy but did not retain the unique departing domain in the recorded small-net experiments. These results do not establish that such methods can work only near diagonal curvature.

## A07-T7.1 — Fixed-parameter offset floor for any independent finite-variance offsets; common-mean penalty in Gaussian minimax risk, n_b≥1.

**Location:** 02_math/07_coverage_floor.md / Theorem 7.1

**Verdict:** CORRECT; severity none. **Revision assessment:** The non-Gaussian counterexample is now acknowledged; pointwise offset and Gaussian minimax parts are separated. Audit scope assumes n_b≥1 for the displayed mean term.

**Algebra / independent derivation:** Let Y be the noiseless covering reports, q=Π_out, S=sum_Out πβ, and A=sum_N πY. S is independent of Y and mean zero. Risk=E||ĝ−A−qμ||²+trΣ sum_Out π². For Gaussian Y, use μ~N(0,vI): Bayes risk is trΣ sum_Out π²+q² tr[(v^-1 I+nΣ^-1)^-1]. Every supremum risk is at least this Bayes risk. Let v→∞ to obtain the minimax lower bound; ĝ=A+q mean(Y) attains it. Use the range of Σ for singular covariance. For n=0 and q>0, unknown-mean minimax risk is infinite. Out empty gives zero noiseless risk.

**Assumptions:** Gaussianity is essential for all-estimator optimality from covariance alone. With only second moments the same formula is the best linear unbiased risk. Singular covariance requires a support-aware prior; heteroscedastic clients change generalized least squares weights.

**Transfer to training:** This calculation is fixed-parameter; it does not make a sequential-history theorem.

**Adversarial test:** Exact Exp(1)-1 offsets, K=5,n=4,pi=.2: unbiased equivariant muhat=1+min x-1/n gives risk .0425 < .05. MC .04212294 (SE .00020723). Even Gaussian pointwise any-estimator risk at mu=0 can be .04 using missing mean zero.

**Evidence:** scripts/new_theory_checks.py -> new_theory_output.json; scripts/math_and_design_checks.py -> math_design_output.json

## A07-C7.1a — Under the separable, exogenous-oracle model, FedNova/momentum retains the offset floor; static renormalization has the stated variance.

**Location:** 02_math/07_coverage_floor.md / Corollary 7.1a

**Verdict:** CORRECT-BUT-IMPRECISE; severity S3. **Revision assessment:** The universal history claim is withdrawn and replaced by a conditional separability corollary. Remaining random-availability parenthesis still multiplies π by a rho that already includes weights; see R-availability.

**Algebra / independent derivation:** For fixed theta, the renormalized covered mean has error sum_N Pi_out*(pi_k/Pi_N)*beta_k-sum_Out pi_k beta_k, with risk tr(Sigma)[sum_Out pi_k^2+Pi_out^2 sum_N(pi_k/Pi_N)^2]. Cauchy–Schwarz gives sum_N(pi_k/Pi_N)^2>=1/n. This static algebra is correct. The earlier unconditional history extension was false; the revised separability assumption excludes the following counterexample: construct F_k(x,z)=.5(x^2+z^2)+c*x*z+b_k(x+z), b_k iid N(0,1), c=.5. Client1 trains both blocks; client 2 only z. At theta0=0, an exact uniform FedNova step gives x1=-eta b1 and z1=-eta(b1+b2)/2. Lower reports r0=b1 and r1=(1-eta)b1+c*z1 reveal z1=(r1-(1-eta)r0)/c. Thus the target current lower gradient -eta*r0+c*z1-z1/eta is known exactly from lower report history, although client 2 never reports x.

**Assumptions:** The revised sequential corollary needs the independent separable-oracle model of R-sequential. The fixed-parameter variance identity needs independent clients and common covariance; the mean-field identity additionally needs full participation.

**Transfer to training:** Specific fixed-parameter posterior floors do not imply a T-invariant training error or loss floor for momentum/Adam. The example breaks the information-class proof; it does not claim that ordinary FedNova itself achieves the reconstructed zero error.

**Adversarial test:** At eta=.1, a lower-history-measurable estimator has squared error 1.65e-30 versus nominal fixed-theta floor .5. The objectives are smooth strongly convex since |c|<1.

**Evidence:** scripts/math_and_design_checks.py -> math_design_output.json

**Exact proposed replacement:**

> Under Theorem 7.1s with exogenous allowed-gradient observations, FedNova with any server optimizer retains the conditional offset floor. At a fixed parameter the renormalized estimate has risk trΣ[sum_Out π_k²+Π_out² sum_N(π_k/Π_N)²]. Random-participation weights must be derived from the actual reporter normalization, without an extra π factor.

## A07-P7.6 — Fixed-point gradient identity and loss-slack bounds.

**Location:** 02_math/07_coverage_floor.md / Proposition 7.6, line 161

**Verdict:** WRONG; severity S1. **Revision assessment:** The descent/PL inequalities are sound, but the text still infers zero slack from stationarity without PL and equates a gradient second moment with offset variance. Empirical alignment caveat is improved.

**Algebra / independent derivation:** Retained first-pass derivation/counterexample explaining this correction (references to incorrect wording refer to the original revision): Partition pi into N and Out: grad_b Fpi=(1-Pi_out)grad_b FN+Pi_out grad_b FOut. If grad_b FN=0, this equals Pi_out grad_b FOut. For the lower-only function f with top fixed, L-smoothness gives f(x)-inf f>=||grad f(x)||^2/(2L) by taking x-grad/L. A lower-block PL condition ||grad f||^2>=2mu(f-inf f) gives slack<=||grad f||^2/(2mu). Directions/constants are correct.

**Assumptions:** The actual covered-block field must use pi-normalized weights and be stationary; availability-normalized weights generally differ. PL must hold for the restricted objective, not merely be assumed globally without transfer.

**Transfer to training:** A finite-run refit is only an achieved decrease, not the true infimum; a small gradient does not imply small slack without PL.

**Adversarial test:** For 1+cos x at x=0, gradient zero but slack2. Quadratic h=3,x=2 gives both bounds6. Measured residual norm ratios .38–.80 do not establish approximate equality.

**Evidence:** scripts/math_and_design_checks.py -> math_design_output.json

**Exact proposed replacement:**

> At a full-participation mean-field fixed point, ∇_bFπ=Π_out∇_bF_Out. L-smoothness and a finite lower infimum give ||∇_lowFπ||²/(2L)≤Δ_low; a lower-block PL inequality additionally gives Δ_low≤||∇_lowFπ||²/(2μ). Full coverage implies stationarity, not zero global slack unless PL or another global-optimality condition holds. At fixed θ, E||∇F_Out||²=||μ||²+trΣ sum_Out π²/Π_out²; an adaptive fixed point needs a separate conditional calculation.

## A07-T7.1prime — Gaussian residual offset floor conditioned on all O_k, at fixed theta or throughout an exogenous linear-tilt gradient protocol.

**Location:** 02_math/07_coverage_floor.md / Theorem 7.1′

**Verdict:** CORRECT; severity none. **Revision assessment:** Conditioning now includes every observed block. The linear-tilt training extension is valid under the same exogenous observation model, independent initialization, fixed shared F and no hidden side channel.

**Algebra / independent derivation:** For each missing client, decompose β_kb=A_k β_kO+e_k using the Moore–Penrose conditional regression. For a positive semidefinite joint covariance, the cross-covariance lies in the observed covariance range; e_k is independent of β_kO and Var(e_k)=Σ_b|O. Give the estimator all covering offsets and observed offsets as a genie. Their independent residuals contribute sum_Out π² trΣ_b|O to conditional target variance. A noiseless oracle conditional mean attains this static bound. With F_k=F+β_k·θ and exogenous observation randomness, every training query/report/iterate is measurable in the genie variables and independent coins. Residuals remain independent of the whole history, so conditioning proves the same bound at adaptive θ. No claim is made for general nonlinear client deviations.

**Assumptions:** Joint Gaussianity, known covariance oracle for the lower bound, no extra informative histories and the specified observation sets. Zero cross-covariance implies independence only under Gaussianity.

**Transfer to training:** Global-norm clipping of a truly restricted static observation cannot create missing information; this is not a proof covering all actual sequential/clipped training.

**Adversarial test:** The old top-only bound failed when a middle block was observed: risk .005 rather than .2525. The revised O_k conditioning gives .005 and handles this test. Non-Gaussian top=X,lower=X²−1 has zero covariance but exact nonlinear predictability, showing why Gaussianity is necessary. Singular observed covariance uses its pseudoinverse.

**Evidence:** math_design_output.json intermediate_block, borrowing_singular; independent derivation here; new_theory_output.json

## A07-knownmu — Estimating μ_t from all K clients gives the same Σ_b|t/n lower-mean covariance as knowing μ_t.

**Location:** 02_math/07_coverage_floor.md / Theorem 7.1′ and Theorem 7.2, known top mean, line 206

**Verdict:** WRONG; severity S2. **Revision assessment:** Known μ_t is distinguished from plain lower-mean estimation, but the new parenthetical wrongly gives the same covariance if μ_t is estimated from all K clients.

**Algebra / independent derivation:** Write β_b=Aβ_t+e. The estimator error is mean_N(e)+A mean_K(β_t). These are independent, giving Σ_e/n+AΣ_tt Aᵀ/K. For n=4,K=5,unit variances and correlation .8 this is .09+.128=.218, not .09.

**Assumptions:** Known versus unknown top mean must be fixed consistently.

**Transfer to training:** Oracle residual optimality is distinct from unknown-mean/estimated-covariance attaining risk.

**Adversarial test:** Sigma_bb=Sigma_tt=1,corr=.8,n=4: mean variance .36/4=.09, not .25.

**Evidence:** scripts/new_theory_checks.py -> new_theory_output.json estimated_top_mean

**Exact proposed replacement:**

> With known μ_t, residualization gives covariance Σ_b|t/n. If μ_t is estimated by the mean of the K observed top reports, the estimator mean_N(g_b)−A[mean_N(g_t)−mean_K(g_t)] instead has covariance Σ_b|t/n + AΣ_tt Aᵀ/K. The implemented CK risk with estimated means needs its own joint-error calculation.

## A07-T7.2 — Known-covariance borrowing is the optimal residual predictor.

**Location:** 02_math/07_coverage_floor.md / Theorem 7.2

**Verdict:** CORRECT-BUT-IMPRECISE; severity S3. **Revision assessment:** The oracle offset formula remains valid; the mean-penalty paragraph is separately wrong in A07-knownmu and the empirical R² reading remains overextended in N-K6.

**Algebra / independent derivation:** Retained first-pass derivation/counterexample explaining this correction (references to incorrect wording refer to the original revision): For centered vectors, minimize E||beta_b-A beta_t||^2. Completing the square gives tr Sigma_bb-2tr A Sigma_tb+tr A Sigma_tt A^T, minimized at A=Sigma_bt Sigma_tt^+ on its support. Residual covariance is the Schur complement. Gaussian conditioning makes this the conditional mean among all predictors; with only covariances it is the best linear predictor.

**Assumptions:** True centered offsets and known covariance; rank support respected. Attaining the oracle residual term does not automatically attain unknown-mean total risk.

**Transfer to training:** Actual ridge maps fit noisy estimated/centered offsets with few clients.

**Adversarial test:** Singular top covariance: theoretical residual trace5; independent Gaussian MC5.0146. Non-Gaussian zero-covariance example shows nonlinear improvement is possible.

**Evidence:** scripts/math_and_design_checks.py -> math_design_output.json

**Exact proposed replacement:**

> With known top offsets, common known covariance and independent clients, A=Σ_btΣ_tt^+ is the best linear predictor. Under joint Gaussianity it is the conditional mean among all predictors. Its offset risk is sum_Out π² trΣ_b|t. Mean estimation, noisy reports and fitting A are separate sources of error.

## A07-P7.4 — Finite-n borrowing risk and threshold.

**Location:** 02_math/07_coverage_floor.md / Proposition 7.4, line 241

**Verdict:** WRONG; severity S2. **Revision assessment:** The positive-noise Wishart formulas are correct, but the displayed unconditional +infinity branch is false at zero residual noise. The empirical ridge guard is still called a finite-sample version of an exact population threshold.

**Algebra / independent derivation:** Retained first-pass derivation/counterexample explaining this correction (references to incorrect wording refer to the original revision): Let X have n iid N(0,I_r) rows, Y=XB^T+E with independent zero-mean Gaussian row noise covariance Sigma_e and an independent test x. For n>=r+2, Bhat-B=E^T X(X^T X)^-1 and E tr[(X^T X)^-1]=r/(n-r-1). Held-out prediction risk including new noise is tr Sigma_e[1+r/(n-r-1)]=tr Sigma_e(n-1)/(n-r-1). With signal+noise trace V and tr Sigma_e=(1-R^2)V, compare with V to get R^2>r/(n-1). For n<=r-2, row-space projection leaves signal error (1-n/r)||B||F^2 and noise contribution tr Sigma_e[1+n/(r-n-1)].

**Assumptions:** No intercept estimated, true centered offsets, isotropic whitened rank-r Gaussian features, independent fitting/test clients, unregularized minimum norm. Divergent expectation around interpolation assumes positive residual noise.

**Transfer to training:** Leave-one-client-out empirical R^2>0 for ridge/estimated offsets is not the exact population threshold theorem.

**Adversarial test:** r3 n1/7/15 predicted3.02667/1.6/1.01818; MC3.05617/1.60000/1.01277 within MC uncertainty. Noiseless n=r exactly recovers, so no universal infinite peak.

**Evidence:** math_design_output.json plugin_regression; new_theory_output.json noiseless_interpolation; https://arxiv.org/pdf/1903.07571

**Exact proposed replacement:**

> For n≥r+2, independent Gaussian latent predictors, independent residual noise and an independent test client, OLS risk is trΣ_e(n−1)/(n−r−1); it beats the zero predictor iff R²>r/(n−1). The interpolation-regime expected risk is infinite only when trΣ_e>0. With Σ_e=0, risk is ||B||_F²(1−n/r) for n<r and zero for n≥r. A selected centered ridge cross-validation score is a heuristic guard, not this exact population guarantee.

## A07-P7.3 — Equal-cost full-depth versus top-only crossover.

**Location:** 02_math/07_coverage_floor.md / Proposition 7.3

**Verdict:** CORRECT-BUT-IMPRECISE; severity S3. **Revision assessment:** General cost-ratio formula and ideal-versus-executed distinction are added. The proxy does not imply late-training dominance for arbitrary time-varying neural dynamics.

**Algebra / independent derivation:** Retained first-pass derivation/counterexample explaining this correction (references to incorrect wording refer to the original revision): Under the proxy, top-only risk is Dlow*tau_low^2+Dtop*vtop/(sR). With full cost twice top cost, full risk is 2(Dlow*vlow+Dtop*vtop)/(sR). Subtraction gives the claimed threshold (2Dlow*vlow+Dtop*vtop)/(s Dlow tau_low^2). For general c=ctop/cfull, threshold is [Dlow*vlow+(1-c)Dtop*vtop]/[c*s*Dlow*tau_low^2].

**Assumptions:** Stationary independent noise, an actual persistent bias term, a common effective horizon and compatible curvature units; s>0,tau_low^2>0.

**Transfer to training:** Real Hessians, changing offsets, asymmetric noise and nonstationary lr decay are not covered. Equal compute is a separate measurement claim.

**Adversarial test:** tau_low^2=0 gives no finite bias crossover; c=1 removes the top-step cost; unequal block curvature requires 1/h_b^2 weighting.

**Evidence:** scripts/math_and_design_checks.py -> math_design_output.json

**Exact proposed replacement:**

> Within the stationary bias/noise proxy and equal curvature, replacing s top-only steps by c s full-depth steps improves risk iff R>[D_low v_low+(1−c)D_top v_top]/(c s D_low τ_low²). This is not a transient convergence guarantee under learning-rate decay.

## A07-P7.5-formula — Heavy-ball stationary horizon formula.

**Location:** 02_math/07_coverage_floor.md / Proposition 7.5, stationary variance

**Verdict:** CORRECT; severity none. **Revision assessment:** Original derivation and counterexample retained; checked against the new source and independently rerun numerical evidence where applicable.

**Algebra / independent derivation:** Write e_t=(1+beta-alpha h)e_(t-1)-beta e_(t-2)-alpha epsilon_t. With a=1+beta-alpha h, lag-one covariance c1=a c0/(1+beta). Yule–Walker gives c0=a^2 c0+beta^2 c0-2a beta c1+alpha^2 v, hence c0=alpha v(1+beta)/[(1-beta)h(2(1+beta)-alpha h)]. The static bias mean is -b/h. Equating c0 to v/(h^2 R) gives the stated R.

**Assumptions:** |beta|<1 and 0<alpha h<2(1+beta), iid noise, scalar fixed curvature.

**Transfer to training:** A local quadratic stationary calculation, not an empirical convergence theorem.

**Adversarial test:** Independent discrete Lyapunov solutions agree; beta=0 reduces to (2-alpha h)/(alpha h); beta=1 has no stationary variance.

**Evidence:** scripts/math_and_design_checks.py -> math_design_output.json

## A07-P7.5-interpretation — For 0≤β<1 at fixed positive α_eff h, R increases by less than one from its β=0 value and remains below 2/(α_eff h).

**Location:** 02_math/07_coverage_floor.md / Proposition 7.5, fixed effective step

**Verdict:** CORRECT; severity none. **Revision assessment:** The sign is fixed, the exact dependence is printed, and the raw-step nonmonotonic edge case is acknowledged.

**Algebra / independent derivation:** Substitute α=α_eff(1−β): R=2/(α_eff h)−(1−β)/(1+β). Its derivative is 2/(1+β)²>0, and its increment from β=0 is 2β/(1+β)<1. This is a stable stationary scalar-quadratic statement; transient decaying-step neural training is heuristic.

**Assumptions:** Hold alpha_eff, not alpha, fixed and remain stable. Even monotonic shortening at fixed raw alpha is not universal over the entire stability region.

**Transfer to training:** The corrected stationary scalar-quadratic interpretation is sound. It does not prove late-time superiority for every nonlinear training trajectory.

**Adversarial test:** alpha_eff*h=.1 gives R19,19.666667,19.947368 for beta 0,.5,.9. At raw alpha*h1.5, beta 0->.2 increases R .3333->.4.

**Evidence:** scripts/math_and_design_checks.py -> math_design_output.json

## AP-cap — Revised by explicit erratum: For positive p and gamma>=1 the capped weight vector is unique. The multiplier need not be unique when gamma=1. Apply the cap to the specified reporting set; pre-capping the full population and renormalizing later is a different rule.

**Location:** PROJECT_PLAN.md / sections 6 and 10.3

**Verdict:** CORRECT-BUT-IMPRECISE; severity S3. **Revision assessment:** The opening erratum explicitly supersedes the stronger body. It addresses the substantive earlier finding. The body remains stale; quote the erratum when citing this result.

**Algebra / independent derivation:** Retained first-pass derivation/counterexample explaining this correction (references to incorrect wording refer to the original revision): For p_i>0 and gamma>=1, f(lambda)=sum min(kappa,lambda p_i) increases continuously from zero to |S|kappa>=1. A solution exists and the vector c is unique. With gamma=1, any sufficiently large lambda gives the same uniform vector, so lambda itself need not be unique. gamma<1 is infeasible.

**Assumptions:** Recompute on the intended reporting set; empty set and zero p require explicit handling.

**Transfer to training:** The harness caps population p first then renormalizes reporters, which is a different allocation than recapping each reporting set.

**Adversarial test:** p=(.8,.2),gamma 1: every lambda>=2.5 gives c=(.5,.5).

**Evidence:** scripts/math_and_design_checks.py -> math_design_output.json

**Exact proposed replacement:**

> For positive p and gamma>=1 the capped weight vector is unique. The multiplier need not be unique when gamma=1. Apply the cap to the specified reporting set; pre-capping the full population and renormalizing later is a different rule.

## AP-examples — A1/A2/A3/A5 weights and step-normalized noise examples.

**Location:** PROJECT_PLAN.md / section 13.1 worked examples

**Verdict:** CORRECT; severity none. **Revision assessment:** Original derivation and counterexample retained; checked against the new source and independently rerun numerical evidence where applicable.

**Algebra / independent derivation:** Using p=(.6,.1,.1,.1,.1), tau=(40,20,20,10,5): normalize p*tau for A1, tau for A2, and capped-p*tau for A3. The cap with gamma 1.5 is (.3,.175,.175,.175,.175). A5 cancels local work in the per-step reports and uses tau_eff=sum c*tau=21.625. If report noise scales 1/sqrt(tau), final coefficients are c*tau_eff/sqrt(tau).

**Assumptions:** These are the plan example inputs, not the experimental step/data vectors.

**Transfer to training:** The algebra does not establish calibrated stochastic gradient variances.

**Adversarial test:** Independent values A1(.813559,.067797,.067797,.033898,.016949); A2(.421053,.210526,.210526,.105263,.052632); A3(.554913,.161850,.161850,.080925,.040462); noise(1.025764,.846212,.846212,1.196724,1.692424).

**Evidence:** scripts/math_and_design_checks.py -> math_design_output.json

## N-C2 — C2 loss, controls and WIN label

**Location:** SUBMISSION.md / sections 1, 5.1, 6; WORKLOG C28′,C32

**Verdict:** CORRECT; severity none. **Revision assessment:** Original derivation and counterexample retained; checked against the new source and independently rerun numerical evidence where applicable.

**Algebra / independent derivation:** Per-seed average over S2/REV/O/L gives n=20, mean -0.1068386101, sample SD .0580692940, 20 wins, one-sided t p=5.50604891e-8. Individual worlds reproduce the displayed means, sample SDs and 19/20,20/20,19/20,18/20 loss wins. Controls deep-minus-top-half and deep-minus-top-double average -.114840012 and -.092047025 with 20/20 each. The literal statistical/accuracy criteria are satisfied. Equal measured FLOPs is assessed separately.

**Assumptions:** The estimand, seed set, arm and metric must match the source. Stored summaries do not establish independent execution provenance.

**Transfer to training:** A reproduced synthetic result supports the tested setup; general deployment claims require new evidence.

**Adversarial test:** Independent reduction from retained per-seed records; no training rerun.

**Evidence:** scripts/recompute_results.py -> stats_output.json, recomputed_pairs.json

## N-WP2 — WP2 tables, borrowing labels and requirement measures

**Location:** SUBMISSION.md / sections 3 and 5.2–5.4; WORKLOG C39–C42,C45

**Verdict:** CORRECT-BUT-IMPRECISE; severity S3. **Revision assessment:** Original derivation and counterexample retained; checked against the new source and independently rerun numerical evidence where applicable.

**Algebra / independent derivation:** The table means and paired differences reproduce from seeds 40–49. WP2b S2 FINAL-FedNova=-.1637867702,10/10. H5 is met by guarded OFS; H6,H8,H8′ fail their improvement criteria. Guarded OFS costs .0842 nats and .0217 mixture accuracy in L, so the stated roughly2-point cost is correct. FINAL-cap wins REV, explicitly an exception to any literal every-arm claim. The Delta heading is reversed relative to the prose definition.

**Assumptions:** The estimand, seed set, arm and metric must match the source. Stored summaries do not establish independent execution provenance.

**Transfer to training:** A reproduced synthetic result supports the tested setup; general deployment claims require new evidence.

**Adversarial test:** Independent reduction from retained per-seed records; no training rerun.

**Evidence:** scripts/recompute_results.py -> recomputed_aggregates.json, recomputed_pairs.json; 03_numbers_trace.md

**Exact proposed replacement:**

> The displayed differences are COVER minus comparator. COVER improves F_pi over the listed baseline methods in S2, REV, O and L; its capped-pi variant is better in REV. H5 and H7 meet their recorded rules, while H6, H8 and H8′ do not.

## N-gap — Accuracy gaps are approximately .20 for FedNova and COVER.

**Location:** SUBMISSION.md / section 3, data-rich accuracy gap

**Verdict:** CORRECT; severity none. **Revision assessment:** The .22 values were corrected. Raw gaps .197537 and .201825 agree.

**Algebra / independent derivation:** Retained first-pass derivation/counterexample explaining this correction (references to incorrect wording refer to the original revision): The printed table values imply .197 and .202, both about .20, not .22. Naive FedAvg .619-.282=.337 correctly rounds .34.

**Assumptions:** The estimand, seed set, arm and metric must match the source. Stored summaries do not establish independent execution provenance.

**Transfer to training:** A reproduced synthetic result supports the tested setup; general deployment claims require new evidence.

**Adversarial test:** Independent reduction from retained per-seed records; no training rerun.

**Evidence:** scripts/recompute_results.py -> recomputed_aggregates.json; arithmetic .503-.306 and .522-.320

## N-WP3 — WP3 dose response, correlations and linear fit

**Location:** SUBMISSION.md / section 5.5; WORKLOG C43

**Verdict:** CORRECT-BUT-IMPRECISE; severity S3. **Revision assessment:** Client/worst distinction and unvalidated-threshold caveat are fixed. The dose correlation uses six worlds, whereas the prose collectively calls correlations eight-world statistics.

**Algebra / independent derivation:** Retained first-pass derivation/counterexample explaining this correction (references to incorrect wording refer to the original revision): All table means/wins reproduce. Dose Spearman .94285714, all-eight tau Spearman .80952381, excluding W0_0.4 .96428571. Fit G=-.0181876339+51.5759226*tau_low^2. Zero crossing .000352638 is descriptive. An observed heterogeneous counterexample W0_0.4 has high gradient variance but near-zero gain.

**Assumptions:** The estimand, seed set, arm and metric must match the source. Stored summaries do not establish independent execution provenance.

**Transfer to training:** A reproduced synthetic result supports the tested setup; general deployment claims require new evidence.

**Adversarial test:** Independent reduction from retained per-seed records; no training rerun.

**Evidence:** scripts/recompute_results.py -> wp3_recomputed.json

**Exact proposed replacement:**

> On the eight tested worlds, the measured gain has Spearman correlation 0.943 with lower-layer dose over the six fixed-top-dose worlds, and 0.810 with measured lower-gradient variance across all eight worlds. The descriptive fit is G=-0.01819+51.58 tau_low^2; neither its zero crossing nor monotonic improvement is a validated deployment threshold.

## N-WP3-client — Client 4 gains in seven heterogeneous worlds and loses .4 points in IID; worst-client metric is different.

**Location:** SUBMISSION.md / section 5.5, unique weak device sentence

**Verdict:** CORRECT; severity none. **Revision assessment:** The mistaken all-worlds client-4 claim is corrected.

**Algebra / independent derivation:** Retained first-pass derivation/counterexample explaining this correction (references to incorrect wording refer to the original revision): The worst-client table and fixed client 4 are different estimands. In IID, worst improvement is only .000825 (0.0825 points), and fixed client 4 decreases. Thus both every-world client 4 improvement and the .5-point lower endpoint are false.

**Assumptions:** The estimand, seed set, arm and metric must match the source. Stored summaries do not establish independent execution provenance.

**Transfer to training:** A reproduced synthetic result supports the tested setup; general deployment claims require new evidence.

**Adversarial test:** Independent reduction from retained per-seed records; no training rerun.

**Evidence:** scripts/recompute_results.py -> recomputed_pairs.json (wp3_deepnet, metric c4 versus worst)

## N-slack — Slack identity approximately confirmed and slack does not predict gain

**Location:** SUBMISSION.md / section 5.6; WORKLOG C44

**Verdict:** CORRECT-BUT-IMPRECISE; severity S3. **Revision assessment:** Reported cosines/residuals and failed slack predictor are now candid; the measurement is finite refitting, not an exact global infimum.

**Algebra / independent derivation:** Retained first-pass derivation/counterexample explaining this correction (references to incorrect wording refer to the original revision): Cosines .66–.92 and the negative deep-net correlation -.0238095 reproduce; small-net correlation is .7. However residual norm ratios are .38–.80, so directional alignment is not a quantitatively close identity. Finite refit loss decrease is an achieved slack lower bound. Deep-net positive differences occur4–5/5 seeds; small-net L only 3/5.

**Assumptions:** The estimand, seed set, arm and metric must match the source. Stored summaries do not establish independent execution provenance.

**Transfer to training:** A reproduced synthetic result supports the tested setup; general deployment claims require new evidence.

**Adversarial test:** Independent reduction from retained per-seed records; no training rerun.

**Evidence:** scripts/recompute_results.py -> slack_recomputed.json

**Exact proposed replacement:**

> The finite-refit training slack does not predict realized test-loss gain (deep-net Spearman −0.02381); residual ratios .38–.80 indicate only rough fixed-point alignment, not verification of the exact identity at these iterates.

## N-C3 — C3 means and H9 WIN

**Location:** SUBMISSION.md / section 5.7; WORKLOG C46

**Verdict:** CORRECT-BUT-IMPRECISE; severity S3. **Revision assessment:** C3 is now explicitly described as a step-budget simulation; actual GPT-2 checkpointing is separately measured and fails LM2 M6.

**Algebra / independent derivation:** Retained first-pass derivation/counterexample explaining this correction (references to incorrect wording refer to the original revision): H9 is met literally: loss differences S2/REV/O/L=-.0632448/-.0709367/-.0771034/-.0328974 with8/8/8/9 wins. S2/O worst accuracy decreases about 1 point. Sign/t significance differ: C3 S2 one-sided sign p=.0546875 despite t p=.00676785; L t p=.0962659. WIN did not require significance.

**Assumptions:** The estimand, seed set, arm and metric must match the source. Stored summaries do not establish independent execution provenance.

**Transfer to training:** C3 is an allocation simulation. New measured GPT-2 checkpoint implementation and its unstable training outcomes are separate experiments.

**Adversarial test:** Independent reduction from retained per-seed records; no training rerun.

**Evidence:** scripts/recompute_results.py -> stats_output.json and recomputed_pairs.json

**Exact proposed replacement:**

> The simulated C3 reduced-step arm meets H9 by its mean/win-count rule, not by uniform significance. Worst-client accuracy falls about one point in S2/O. Actual GPT-2 checkpointing is measured separately; its LM2 M6 training result fails the mean/win criterion.

## N-R4 — Participation-model objective weights .82 and .30

**Location:** SUBMISSION.md / section 3; WORKLOG C37,C45

**Verdict:** CORRECT-BUT-IMPRECISE; severity S3. **Revision assessment:** Original derivation and counterexample retained; checked against the new source and independently rerun numerical evidence where applicable.

**Algebra / independent derivation:** Independent recreation of 20 schedules gives S2 FedAvg-n top client 0=.817419 and lower=.824509; FedNova top=.292 and lower=.3939167; COVER=.30310417 every block, weak combined=.21920833. These are schedule-model coefficients, not fitted neural objective weights.

**Assumptions:** The estimand, seed set, arm and metric must match the source. Stored summaries do not establish independent execution provenance.

**Transfer to training:** A reproduced synthetic result supports the tested setup; general deployment claims require new evidence.

**Adversarial test:** Independent reduction from retained per-seed records; no training rerun.

**Evidence:** scripts/math_and_design_checks.py -> math_design_output.json, R4_weights

**Exact proposed replacement:**

> The participation-model coefficients are about 0.82 for naive FedAvg, 0.29 top/0.39 lower for top-only FedNova, and 0.30 in each block for COVER. They describe the modeled aggregation schedule rather than a measured scalar neural objective.

## N-LM1 — GPT-2 loss and WIN interpretation

**Location:** WORKLOG.md / C47–C49 and LM1 result

**Verdict:** CORRECT-BUT-IMPRECISE; severity S3. **Revision assessment:** The X statistics are now labeled correctly. H/S1 evaluation data are complete in this revision and independently reduced; older audit uncertainty about their completion is resolved.

**Algebra / independent derivation:** Independent last-four-history means exactly reproduce every retained LM1 CE metric. X mean−.0370813378522,SD.174652402035,9/10; two-sided t .5188255512. H and S1 each have positive paired means and0/10 wins, recorded in new_results.json.

**Assumptions:** The estimand, seed set, arm and metric must match the source. Stored summaries do not establish independent execution provenance.

**Transfer to training:** Conditional X-world success; complete H/S1 data show harm. No stable or generally harmless deployment result.

**Adversarial test:** Independent reduction from retained per-seed records; no training rerun.

**Evidence:** new_results.json lm1e/H and lm1e/S1; stats_output.json LM1_X; scripts/recheck_new_results.py

**Exact proposed replacement:**

> LM1 X meets G1–G3 by the mean/win-count rule: mean−0.037081 nats, sample SD0.174652,9/10 wins, paired t p=.518826, and a bootstrap interval spanning zero. Weak CE improves0.229395 while strong/worst domains worsen. H/S1 both lose on all ten seeds and fail harmlessness; these evaluation records are now complete.

## N-stale — GPT-2 LM1/LM2 evidence is present; Flower remains unrun.

**Location:** SUBMISSION.md / sections 5.6, 6 item18, 8 item1, Appendix A; README.md / no-large-model statements

**Verdict:** CORRECT; severity none. **Revision assessment:** README and SUBMISSION no longer say no large-model experiment exists.

**Algebra / independent derivation:** Retained first-pass derivation/counterexample explaining this correction (references to incorrect wording refer to the original revision): A retained 10-seed GPT-2 X evaluation and initial heterogeneity measurements exist. Flower deployment, checkpointed LM evaluation and H/S1 full training are still not demonstrated.

**Assumptions:** The estimand, seed set, arm and metric must match the source. Stored summaries do not establish independent execution provenance.

**Transfer to training:** A reproduced synthetic result supports the tested setup; general deployment claims require new evidence.

**Adversarial test:** Independent reduction from retained per-seed records; no training rerun.

**Evidence:** code/results/lm/lm1e_w0.jsonl; WORKLOG LM1; scripts/recompute_results.py

## N-E1E16 — Historical headline numerical reproduction

**Location:** WORKLOG.md / E1–E16 and scoreboard C4–C21

**Verdict:** UNVERIFIABLE; severity S2. **Revision assessment:** Original derivation and counterexample retained; checked against the new source and independently rerun numerical evidence where applicable.

**Algebra / independent derivation:** Most E2–E16 artifacts retain rounded aggregate tables without per-seed arrays; E2–E4 lack separately retained v1/v2 diagnostic outputs. E1/E7/E9 mathematical identities have independent checks in the math ledger, but original random residuals/MSEs are not new independent experimental evidence. Matching a rounded txt value is only provenance, not a fresh estimate of its mean, SD or wins.

**Assumptions:** The estimand, seed set, arm and metric must match the source. Stored summaries do not establish independent execution provenance.

**Transfer to training:** A reproduced synthetic result supports the tested setup; general deployment claims require new evidence.

**Adversarial test:** Independent reduction from retained per-seed records; no training rerun.

**Evidence:** 03_numbers_trace.md historical source register; code/results/*.txt

**Exact proposed replacement:**

> Historical E2–E16 results are retained mainly as rounded summaries. Their displayed values can be traced where a text artifact exists, but their per-seed means, dispersions and win counts cannot all be independently recomputed from the archived files. E2–E4 numerical diagnostics are not separately archived.

## N-E17E19 — Later baseline comparisons

**Location:** WORKLOG.md / E17–E19 and C17,C20–C22,C30

**Verdict:** CORRECT-BUT-IMPRECISE; severity S3. **Revision assessment:** Original derivation and counterexample retained; checked against the new source and independently rerun numerical evidence where applicable.

**Algebra / independent derivation:** E17/E18 per-seed JSON and E19 JSON support independent reductions on seeds 0–9. Momentum greatly strengthens the comparison baseline; CHORUS superiority over untuned SGD is not superiority over tuned FedNova. Per-method configurations and target pi must be matched rather than pooling all arms.

**Assumptions:** The estimand, seed set, arm and metric must match the source. Stored summaries do not establish independent execution provenance.

**Transfer to training:** A reproduced synthetic result supports the tested setup; general deployment claims require new evidence.

**Adversarial test:** Independent reduction from retained per-seed records; no training rerun.

**Evidence:** scripts/recompute_results.py -> recomputed_aggregates.json; scripts/legacy_protocol_checks.py -> later_baseline_pairs.json

**Exact proposed replacement:**

> E17–E19 compare the specified configurations on seeds 0–9. They support the reported failure of CHORUS to consistently outperform tuned FedNova with server momentum. Earlier comparisons against plain-server baselines are exploratory and must not be presented as best-baseline evidence.

## N-C1 — C1 failed coverage threshold and borrowing trade-off

**Location:** WORKLOG.md / C1 and C28,C29

**Verdict:** CORRECT-BUT-IMPRECISE; severity S3. **Revision assessment:** Original derivation and counterexample retained; checked against the new source and independently rerun numerical evidence where applicable.

**Algebra / independent derivation:** The fresh10–19 seed records show deep loss wins9/8/9/7 in S2/REV/O/L, so L fails the 8/10 bar. Borrowing-with-memory gains worst accuracy in S2/O/L but incurs target-loss costs and REV harm; raw C1 pair rows retain all corresponding values. Later guard results must not be substituted for this earlier unguarded arm.

**Assumptions:** The estimand, seed set, arm and metric must match the source. Stored summaries do not establish independent execution provenance.

**Transfer to training:** A reproduced synthetic result supports the tested setup; general deployment claims require new evidence.

**Adversarial test:** Independent reduction from retained per-seed records; no training rerun.

**Evidence:** scripts/recompute_results.py -> recomputed_pairs.json (confirm_c1) and stats_output.json

**Exact proposed replacement:**

> C1 did not meet its recorded WIN criterion because L had7/10 loss wins. Its unguarded borrowing arm had a worst-client benefit in some worlds with target-loss costs and REV harm; this remains a trade-off, not a universal improvement.

## N-K6 — Empirical small-net prediction errors identify72–80% removable population oracle floor.

**Location:** 02_math/07_coverage_floor.md / section 7.3 K6 paragraph; WORKLOG C27

**Verdict:** OVERSTATED; severity S2. **Revision assessment:** Fresh/cross-validated .20–.28 errors are separated from .13–.16 hindsight tuning, but the text still interprets empirical centered-offset prediction errors as population oracle-floor removal.

**Algebra / independent derivation:** Retained first-pass derivation/counterexample explaining this correction (references to incorrect wording refer to the original revision): K6 itself records that pooled deviations sum to zero, so using all other centered deviations can algebraically reveal the held-out deviation. The ridge-best near-zero rows are therefore not transfer evidence. Ridge-LOO client 4 errors .0897/.0883/.1924 are not population1-R². The fresh-test target guarded errors are .2092/.1978/.2827; the smaller .1599/.1321/.1290 rows choose ridge-best using the test target. Combining these into one claimed range mixes estimands and tuning information.

**Assumptions:** The estimand, seed set, arm and metric must match the source. Stored summaries do not establish independent execution provenance.

**Transfer to training:** A reproduced synthetic result supports the tested setup; general deployment claims require new evidence.

**Adversarial test:** Independent reduction from retained per-seed records; no training rerun.

**Evidence:** code/results/k6_crossblock.txt; independent sum-of-centered-offsets identity

**Exact proposed replacement:**

> K6 reports held-out prediction error ratios about .20–.28 with the stated fresh guard and .13–.16 under hindsight tuning. These estimates are not measurements of the population Gaussian Schur-complement floor: offsets are empirically centered, means and maps are estimated, and selection changes risk.

## N-K13 — Optimizer-invariant pooling negative result

**Location:** WORKLOG.md / C38 and WP6/K13

**Verdict:** CORRECT-BUT-IMPRECISE; severity S3. **Revision assessment:** Original derivation and counterexample retained; checked against the new source and independently rerun numerical evidence where applicable.

**Algebra / independent derivation:** The retained toy summary ranks SGD FedNova mean MSE .1745 below unpreconditioned FedNova .2092 and unpreconditioned EB .7956; ratios are approximately1.20 and 4.56. Thus the stated kill decision follows this table. Raw per-seed moments are not retained, and no universal pooling impossibility follows.

**Assumptions:** The estimand, seed set, arm and metric must match the source. Stored summaries do not establish independent execution provenance.

**Transfer to training:** A reproduced synthetic result supports the tested setup; general deployment claims require new evidence.

**Adversarial test:** Independent reduction from retained per-seed records; no training rerun.

**Evidence:** code/results/k13_i4.txt; independent arithmetic comparison of retained table cells

**Exact proposed replacement:**

> K13 did not find a pooling improvement over the best recorded SGD FedNova+EMA toy cell. This is an exploratory negative result from the retained aggregate table, not a proof that optimizer-invariant pooling can never help.

## N-Knegative — IPW, DR and OFS fail to improve without trade-offs

**Location:** WORKLOG.md / C31 and K1/K2/K10

**Verdict:** CORRECT-BUT-IMPRECISE; severity S3. **Revision assessment:** Original derivation and counterexample retained; checked against the new source and independently rerun numerical evidence where applicable.

**Algebra / independent derivation:** Raw paired JSON supports the retained pilot comparisons and their loss/accuracy trade-offs. The exploratory ideas were selected using these0–9 seeds, so they are not independent confirmation of a general no-aggregation-improvement theorem.

**Assumptions:** The estimand, seed set, arm and metric must match the source. Stored summaries do not establish independent execution provenance.

**Transfer to training:** A reproduced synthetic result supports the tested setup; general deployment claims require new evidence.

**Adversarial test:** Independent reduction from retained per-seed records; no training rerun.

**Evidence:** scripts/recompute_results.py -> recomputed_aggregates.json/recomputed_pairs.json for k12_S2_REV_O and k10_S2_REV_O_L

**Exact proposed replacement:**

> The tested IPW, DR and OFS configurations did not deliver a consistent benefit without trade-offs on the recorded pilot worlds. These exploratory negatives do not prove that every alternative aggregator must fail.

## D-payload — GPT-2 r=8 B uplink has 61,440 top-two or 368,640 full-depth floats.

**Location:** 03_design/algorithm_spec.md / section 5; SUBMISSION.md / section 8 item4 and Appendix A

**Verdict:** CORRECT; severity none. **Revision assessment:** The third module per layer is included, and checkpointing uplink is labeled correctly.

**Algebra / independent derivation:** Retained first-pass derivation/counterexample explaining this correction (references to incorrect wording refer to the original revision): Each layer has B outputs2304+768+768, times rank 8=30,720 floats. Top2=61,440; all 12=368,640, fp32 full1,474,560 bytes. 49,152/294,912 count only c_attn and attention c_proj and exclude mlp.c_proj. Small-net FFA64→1,088 is correct.

**Assumptions:** The estimand, seed set, arm and metric must match the source. Stored summaries do not establish independent execution provenance.

**Transfer to training:** A reproduced synthetic result supports the tested setup; general deployment claims require new evidence.

**Adversarial test:** Independent reduction from retained per-seed records; no training rerun.

**Evidence:** scripts/math_and_design_checks.py -> math_design_output.json, design; code/lm/fedlora.py module assertions

## D-cost — GPT-2 benchmark top/full FLOP ratio is .699915; allocator uses .703546. Small-net costs are analytic, not executed measurements.

**Location:** 03_design/algorithm_spec.md / section 5; SUBMISSION.md / Appendix A

**Verdict:** CORRECT-BUT-IMPRECISE; severity S3. **Revision assessment:** The major model/implementation discrepancy is acknowledged and measured GPT-2 ratios reproduce. Exact executed equality remains too strong.

**Algebra / independent derivation:** Retained first-pass derivation/counterexample explaining this correction (references to incorrect wording refer to the original revision): The simplified frozen-body-only model gives (1+2/12)/2=.583333. LM analytic MAC totals give180512256/256574976=.703545836. Including the full vocabulary projection changes the ratio. Reported timing43.6/58.1=.75043 (underlying unrounded timing may yield .751). Using .704 is conservative relative to timing, not equality of time. For small nets ideal merged FFA counts12480/6208/18112 reproduce12.5k/6.2k/18.1k, but implemented dense gradients, matrix reconstruction, split passes and secants change actual work.

**Assumptions:** The estimand, seed set, arm and metric must match the source. Stored summaries do not establish independent execution provenance.

**Transfer to training:** A reproduced synthetic result supports the tested setup; general deployment claims require new evidence.

**Adversarial test:** Independent reduction from retained per-seed records; no training rerun.

**Evidence:** new_results.json cost; math_design_output.json design; code/lm/bench_cost.py

**Exact proposed replacement:**

> At batch 8×128 on the measured T4 setup, the dominant-operation FLOP counter gives top/full=.699915. The .703546 allocation is about .52% above equality before crash rounding. Actual total work also depends on completed steps, sketch overhead and diagnostics. The small-net comparison uses an analytic cost budget.

## D-ckpt — Checkpointing is measured on GPT-2 and actually runs in LM2; the C3 experiment only simulates its step budget.

**Location:** 03_design/algorithm_spec.md / section 5; SUBMISSION.md / sections 1,5.7,8

**Verdict:** CORRECT-BUT-IMPRECISE; severity S3. **Revision assessment:** Real checkpointing implementation, measured peak-memory evidence and LM2 M6 results are now supplied. C3 remains an allocator simulation; universal feasibility is separately R-device.

**Algebra / independent derivation:** Retained first-pass derivation/counterexample explaining this correction (references to incorrect wording refer to the original revision): The C3 code changes allocated step counts; it does not run an activation-checkpointing engine or measure memory. Ratio6.2/18.1=.342541436; a2-step budget has zero allocation probability1-2c=.314917. With crash probability d and allocated integer s>0, expected completed steps are (1-d/2)s-d/2, so rounding and crashes also affect delivered-cost equality.

**Assumptions:** The estimand, seed set, arm and metric must match the source. Stored summaries do not establish independent execution provenance.

**Transfer to training:** A reproduced synthetic result supports the tested setup; general deployment claims require new evidence.

**Adversarial test:** Independent reduction from retained per-seed records; no training rerun.

**Evidence:** code/kill/confirm_c3_ckpt.py; scripts/math_and_design_checks.py -> design

**Exact proposed replacement:**

> C3 validates the simulated .343-step allocator, not a checkpoint engine. On the measured GPT-2 configuration, real checkpointing has top/ckpt FLOPs .520569 and a lower measured peak; LM2 M6 nevertheless fails its mean/win criterion with three blow-ups.

## D-memory — Benchmark peak allocated CUDA-memory increments are about 797/1518/742 MiB for top/full/checkpointed at 8×128.

**Location:** 03_design/algorithm_spec.md / section 5; SUBMISSION.md / section 8 item4

**Verdict:** CORRECT-BUT-IMPRECISE; severity S3. **Revision assessment:** The old .23/1.4 GB estimate is explicitly withdrawn. New peak increments reproduce, but these include temporary tensors/gradients rather than only activations.

**Algebra / independent derivation:** Retained first-pass derivation/counterexample explaining this correction (references to incorrect wording refer to the original revision): For s512,b4,h768,a12 the supplied per-layer heuristic s*b*h*(34+5*a*s/h) gives 116391936 bytes/layer, hence1.396703232 decimalGB for 12 and .232783872 GB for 2. These are neither measured total VRAM nor a guarantee of checkpointing memory parity.

**Assumptions:** The estimand, seed set, arm and metric must match the source. Stored summaries do not establish independent execution provenance.

**Transfer to training:** A reproduced synthetic result supports the tested setup; general deployment claims require new evidence.

**Adversarial test:** Independent reduction from retained per-seed records; no training rerun.

**Evidence:** new_results.json cost; code/lm/bench_cost.py measure

**Exact proposed replacement:**

> Measured peak allocated CUDA memory above the resident baseline is approximately 797 MiB top-only, 1518 MiB full-depth and 742 MiB checkpointed at batch 8×128, T4 fp16. This includes temporary tensors and gradients and is configuration-specific.

## D-server — Core server aggregation is linear in received parameters; optional borrowing stores client offsets and fits maps; the sketch has nonzero setup cost.

**Location:** 03_design/algorithm_spec.md / section 5 overhead table

**Verdict:** CORRECT-BUT-IMPRECISE; severity S3. **Revision assessment:** Separate checkpointing and borrowing columns and nonzero sketch cost fix the main errors; dense cross-block products are an implementation description rather than a necessary optimal cost.

**Algebra / independent derivation:** Retained first-pass derivation/counterexample explaining this correction (references to incorrect wording refer to the original revision): Basic COVER stores one momentum buffer of Dtot floats and aggregates O(sum reported D) values. Checkpointing itself needs neither per-client offsets nor ridge solves; those rows describe the optional borrowing path. Conversely the actual smallnet reporting code computes secant gradients beyond the split training passes, and the LM shared SVD initialization collects full base-weight gradients. Thus zero extra gradients is not an end-to-end description.

**Assumptions:** The estimand, seed set, arm and metric must match the source. Stored summaries do not establish independent execution provenance.

**Transfer to training:** A reproduced synthetic result supports the tested setup; general deployment claims require new evidence.

**Adversarial test:** Independent reduction from retained per-seed records; no training rerun.

**Evidence:** code/smallnet.py; code/lm/fedlora.py; scripts/math_and_design_checks.py -> design

**Exact proposed replacement:**

> Core aggregation and momentum require linear work in received parameters and O(sum_b D_b) state. Optional memory/borrowing adds O(K sum_b D_b) storage and the stated implementation-dependent solves/products. The initial gradient sketch is an additional nonzero compute, communication and memory cost.

## D-api — Flower/PEFT proposed API mapping and version assurance

**Location:** 01_research/G_tooling_flower_peft.md / Flower and PEFT notes; SUBMISSION.md / Appendix A

**Verdict:** CORRECT-BUT-IMPRECISE; severity S3. **Revision assessment:** MetricRecord block indices now numeric; proposed Flower wiring is explicitly unrun. Current docs support the API shape, not a pinned integration test.

**Algebra / independent derivation:** Retained first-pass derivation/counterexample explaining this correction (references to incorrect wording refer to the original revision): Official Flower Strategy docs support configure_train/aggregate_train and start with timeout3600; MetricRecord supports numeric scalars/lists, not string block names. ConfigRecord can carry configuration metadata. PEFT suffix matching supports both c_proj modules and requires correct GPT-2 Conv1D orientation. Freezing A with requires_grad is the intended FFA modification. The opened Flower latest page identifies v1.40.x, so the claimed v1.41.x historical check was not independently established.

**Assumptions:** The estimand, seed set, arm and metric must match the source. Stored summaries do not establish independent execution provenance.

**Transfer to training:** A reproduced synthetic result supports the tested setup; general deployment claims require new evidence.

**Adversarial test:** Independent reduction from retained per-seed records; no training rerun.

**Evidence:** https://flower.ai/docs/framework/ref-api/flwr.app.MetricRecord.html ; https://huggingface.co/docs/peft/en/package_reference/lora ; source/code/lm/fedlora.py

**Exact proposed replacement:**

> This is a proposed Flower Message-API mapping. Numeric layer IDs fit MetricRecord; string names require configuration metadata. Pin Flower/PEFT versions and run an equivalence test before claiming deployed integration.

## P-prereg — Historical preregistration and fresh confirmation

**Location:** WORKLOG.md / PRE-REGISTRATION entries and D1

**Verdict:** UNVERIFIABLE; severity S2. **Revision assessment:** Original derivation and counterexample retained; checked against the new source and independently rerun numerical evidence where applicable.

**Algebra / independent derivation:** The document contains explicit protocols and the observed labels can be checked against them. A single mutable snapshot cannot prove the entries existed before results. C1 is a miss in L7/10; D1 uses those outcomes to estimate .62 power and is post hoc, not a rescue. C2 uses fresh20–39; WP3 reuses20–29 with a new generator; slack reuses20–24.

**Assumptions:** The estimand, seed set, arm and metric must match the source. Stored summaries do not establish independent execution provenance.

**Transfer to training:** A reproduced synthetic result supports the tested setup; general deployment claims require new evidence.

**Adversarial test:** Independent reduction from retained per-seed records; no training rerun.

**Evidence:** WORKLOG.md; seed_inventory.json; 04_stats_recompute.md

**Exact proposed replacement:**

> The snapshot contains recorded pre-run protocols whose historical timing is not independently authenticated. C1 missed its L criterion; D1 is a post-hoc diagnostic. C2 is a fresh-seed replication. WP3 and slack reuse seed identifiers and should not be described as entirely fresh confirmations.

## L01 — EmbracingFL prior-work comparison

**Location:** SUBMISSION.md / section 7; 01_research/sweep/NOVELTY.md / EmbracingFL

**Verdict:** CORRECT-BUT-IMPRECISE; severity S1. **Revision assessment:** Original derivation and counterexample retained; checked against the new source and independently rerun numerical evidence where applicable.

**Algebra / independent derivation:** The paper exists (2024 arXiv). Theorem 1 is an upper stationarity bound with the quoted 14/(3s) variance term. This is not an all-estimator lower bound. The separate journal/DOI metadata in research notes were not independently authenticated.

**Assumptions:** Source checked on 2026-10-25; preprint and publication years are different metadata.

**Transfer to training:** A citation comparison cannot validate the repository theorem or prove that no prior work exists.

**Adversarial test:** Checked title, mechanism and accessible theorem/proceedings text; challenged overbroad negative novelty claims.

**Evidence:** Primary source: https://arxiv.org/html/2406.15125

**Exact proposed replacement:**

> The prior work has a method-specific upper error bound. Our distinct static lower-bound formulation requires the corrected Gaussian/posterior scope and does not establish a universal sequential impossibility.

## L02 — LEFF prior-work comparison

**Location:** SUBMISSION.md / section 7; 01_research/sweep/NOVELTY.md / LEFF

**Verdict:** CORRECT-BUT-IMPRECISE; severity S1. **Revision assessment:** Original derivation and counterexample retained; checked against the new source and independently rerun numerical evidence where applicable.

**Algebra / independent derivation:** Official NeurIPS 2025 paper exists. Theorem 1/Corollary 1 contain an upper stationarity floor with average model-approximation error, heterogeneity and stochastic noise. It explicitly discusses efficiency/error trade-offs; calling it no trade-off is too broad.

**Assumptions:** Source checked on 2026-10-25; preprint and publication years are different metadata.

**Transfer to training:** A citation comparison cannot validate the repository theorem or prove that no prior work exists.

**Adversarial test:** Checked title, mechanism and accessible theorem/proceedings text; challenged overbroad negative novelty claims.

**Evidence:** Primary source: https://papers.nips.cc/paper_files/paper/2025/file/972ce3dca0f2d4a6f4bffbec859dae78-Paper-Conference.pdf

**Exact proposed replacement:**

> LEFF provides a method-specific upper bound and discusses efficiency versus approximation error. We did not identify our exact stationary s-versus-s/2 proxy comparison there.

## L03 — InCo prior-work comparison

**Location:** SUBMISSION.md / section 7; 01_research/sweep/NOVELTY.md / InCo

**Verdict:** CORRECT-BUT-IMPRECISE; severity S1. **Revision assessment:** Original derivation and counterexample retained; checked against the new source and independently rerun numerical evidence where applicable.

**Algebra / independent derivation:** Primary record confirms ICLR 2024 and intra-model cross-layer gradient mixing. This supports a mechanism distinction, not an exhaustive priority claim for missing-block prediction.

**Assumptions:** Source checked on 2026-10-25; preprint and publication years are different metadata.

**Transfer to training:** A citation comparison cannot validate the repository theorem or prove that no prior work exists.

**Adversarial test:** Checked title, mechanism and accessible theorem/proceedings text; challenged overbroad negative novelty claims.

**Evidence:** Primary source: https://arxiv.org/abs/2308.11464

**Exact proposed replacement:**

> InCo mixes cross-layer gradients for heterogeneous-model federated learning. Our static missing-client-block prediction formulation differs, but no exhaustive novelty claim is made.

## L04 — TimelyFL prior-work comparison

**Location:** SUBMISSION.md / section 7; 01_research/sweep/NOVELTY.md / TimelyFL

**Verdict:** CORRECT-BUT-IMPRECISE; severity S1. **Revision assessment:** Original derivation and counterexample retained; checked against the new source and independently rerun numerical evidence where applicable.

**Algebra / independent derivation:** The CVPR2023 FedVision workshop paper exists. Algorithm3 sets epochs=max(floor((T-tcom)/tcmp),1) and depth ratio=min(T/(tcom+tcmp),1), confirming preference for full depth before reducing below one epoch. The method is experimentally tested; no theory or test should refer only to the isolated priority/crossover, not to the entire paper.

**Assumptions:** Source checked on 2026-10-25; preprint and publication years are different metadata.

**Transfer to training:** A citation comparison cannot validate the repository theorem or prove that no prior work exists.

**Adversarial test:** Checked title, mechanism and accessible theorem/proceedings text; challenged overbroad negative novelty claims.

**Evidence:** Primary source: https://arxiv.org/pdf/2304.06947

**Exact proposed replacement:**

> TimelyFL already prioritizes full depth while reducing local epochs toward one. Its experiments evaluate the scheduler, but we did not identify a controlled test or theorem isolating our exact equal-budget s-versus-s/2 comparison.

## L05 — SA-FL prior-work comparison

**Location:** SUBMISSION.md / section 7; 01_research/sweep/NOVELTY.md / SA-FL

**Verdict:** CORRECT-BUT-IMPRECISE; severity S1. **Revision assessment:** Original derivation and counterexample retained; checked against the new source and independently rerun numerical evidence where applicable.

**Algebra / independent derivation:** Official ICML 2024/PMLR235 record confirms title, authors and worst-case PAC unlearnability under incomplete client participation, with server assistance. Never-participating clients unlearnable needs the worst-case learning setting.

**Assumptions:** Source checked on 2026-10-25; preprint and publication years are different metadata.

**Transfer to training:** A citation comparison cannot validate the repository theorem or prove that no prior work exists.

**Adversarial test:** Checked title, mechanism and accessible theorem/proceedings text; challenged overbroad negative novelty claims.

**Evidence:** Primary source: https://proceedings.mlr.press/v235/yang24r.html

**Exact proposed replacement:**

> SA-FL establishes a worst-case PAC limitation under incomplete client participation and studies server assistance; it does not state that every absent client is unpredictable in every distribution.

## L06 — Every Parameter Matters prior-work comparison

**Location:** SUBMISSION.md / section 7; 01_research/sweep/NOVELTY.md / Every Parameter Matters

**Verdict:** CORRECT; severity none. **Revision assessment:** Original derivation and counterexample retained; checked against the new source and independently rerun numerical evidence where applicable.

**Algebra / independent derivation:** Official NeurIPS 2023 record describes convergence dependence on a minimum coverage index and model-reduction noise, consistent with the cited contrast.

**Assumptions:** Source checked on 2026-10-25; preprint and publication years are different metadata.

**Transfer to training:** A citation comparison cannot validate the repository theorem or prove that no prior work exists.

**Adversarial test:** Checked title, mechanism and accessible theorem/proceedings text; challenged overbroad negative novelty claims.

**Evidence:** Primary source: https://proceedings.neurips.cc/paper_files/paper/2023/hash/526356453b7301c9b29aa0533f62bdef-Abstract-Conference.html

## L07 — FedRevive prior-work comparison

**Location:** SUBMISSION.md / section 7; 01_research/sweep/NOVELTY.md / FedRevive

**Verdict:** CORRECT-BUT-IMPRECISE; severity S1. **Revision assessment:** Original derivation and counterexample retained; checked against the new source and independently rerun numerical evidence where applicable.

**Algebra / independent derivation:** Primary record revised October2026 reports NeurIPS 2026 acceptance. It uses a meta-learned data-free generator and knowledge distillation to exploit stale asynchronous updates. That is related to function-space memory, but is not an identity with the repository permanent-departure/public-anchor mechanism.

**Assumptions:** Source checked on 2026-10-25; preprint and publication years are different metadata.

**Transfer to training:** A citation comparison cannot validate the repository theorem or prove that no prior work exists.

**Adversarial test:** Checked title, mechanism and accessible theorem/proceedings text; challenged overbroad negative novelty claims.

**Evidence:** Primary source: https://arxiv.org/abs/2511.00655

**Exact proposed replacement:**

> FedRevive is relevant prior work on data-free distillation of stale updates. Its mechanism overlaps with function-space memory, but exact equivalence to our departure experiment is not established.

## L08 — DepthFL is an ICLR 2023 accepted paper using depthwise models and distillation.

**Location:** SUBMISSION.md / section 7; 01_research/sweep/NOVELTY.md / DepthFL

**Verdict:** CORRECT-BUT-IMPRECISE; severity S3. **Revision assessment:** ICLR official accepted-poster page resolves the earlier venue uncertainty. OpenReview remains challenged; no exhaustive theorem-absence assertion is warranted.

**Algebra / independent derivation:** Retained first-pass derivation/counterexample explaining this correction (references to incorrect wording refer to the original revision): An accessible primary manuscript describes depth-scaled models with knowledge distillation. The accepted-forum page returned a browser challenge; its final ICLR 2023 metadata and exact accepted version were not independently authenticated in this audit.

**Assumptions:** Source checked on 2026-10-25; preprint and publication years are different metadata.

**Transfer to training:** A citation comparison cannot validate the repository theorem or prove that no prior work exists.

**Adversarial test:** Checked title, mechanism and accessible theorem/proceedings text; challenged overbroad negative novelty claims.

**Evidence:** https://iclr.cc/virtual/2023/poster/11878 ; prior accessible manuscript https://openreview.net/references/pdf?id=EpICgSoo2J

**Exact proposed replacement:**

> DepthFL (Kim, Yu, Kim and Moon, ICLR 2023) uses depthwise model scaling and self-distillation. This differs from the stated missing-offset regression; no exhaustive priority exclusion is implied.

## L09 — FedPLT prior-work comparison

**Location:** SUBMISSION.md / section 7; 01_research/sweep/NOVELTY.md / FedPLT

**Verdict:** CORRECT-BUT-IMPRECISE; severity S1. **Revision assessment:** Original derivation and counterexample retained; checked against the new source and independently rerun numerical evidence where applicable.

**Algebra / independent derivation:** The May2026 primary manuscript exists and describes an extension of a PIMRC 2025 paper. Its cost model is full=(alpha+beta)tau P and partial=(alpha+beta r)tau P. This does not imply a universal two-to-one cost ratio; the full journal version is described as submitted.

**Assumptions:** Source checked on 2026-10-25; preprint and publication years are different metadata.

**Transfer to training:** A citation comparison cannot validate the repository theorem or prove that no prior work exists.

**Adversarial test:** Checked title, mechanism and accessible theorem/proceedings text; challenged overbroad negative novelty claims.

**Evidence:** Primary source: https://arxiv.org/html/2605.02337

**Exact proposed replacement:**

> FedPLT models partial-layer computation with explicit forward/backward cost parameters. Its ratio is configuration dependent; cite the 2026 preprint separately from the PIMRC 2025 predecessor.

## L10 — Belkin–Hsu–Xu prior-work comparison

**Location:** SUBMISSION.md / section 7; 01_research/sweep/NOVELTY.md / Belkin–Hsu–Xu

**Verdict:** CORRECT-BUT-IMPRECISE; severity S1. **Revision assessment:** Original derivation and counterexample retained; checked against the new source and independently rerun numerical evidence where applicable.

**Algebra / independent derivation:** The primary paper and SIAM2020 publication exist. Theorem 1 studies independent standard Gaussian features, independent positive-variance Gaussian response noise and minimum-norm least squares on a fixed subset of p features. The precise regime formulas are restated below. The repository ridge/centered-gradient implementation is outside a literal application.

**Assumptions:** Source checked on 2026-10-25; preprint and publication years are different metadata.

**Transfer to training:** A citation comparison cannot validate the repository theorem or prove that no prior work exists.

**Adversarial test:** Checked title, mechanism and accessible theorem/proceedings text; challenged overbroad negative novelty claims.

**Evidence:** Primary source: https://arxiv.org/pdf/1903.07571

**Exact proposed replacement:**

> The exact Gaussian minimum-norm risk formula is prior work. Our guard is its algebraic population consequence under matching assumptions; empirical ridge cross-validation is a separate heuristic.

## L11 — Donahue–Kleinberg prior-work comparison

**Location:** SUBMISSION.md / section 7; 01_research/sweep/NOVELTY.md / Donahue–Kleinberg

**Verdict:** CORRECT-BUT-IMPRECISE; severity S1. **Revision assessment:** Original derivation and counterexample retained; checked against the new source and independently rerun numerical evidence where applicable.

**Algebra / independent derivation:** The AAAI 2021 model-sharing paper exists and treats optimal personalized fine-grained sharing and coalition stability. Personalized utility conclusions do not transfer merely by voting the optimal models into one shared model. The separate NeurIPS 2021 optimality paper must not be conflated with it.

**Assumptions:** Source checked on 2026-10-25; preprint and publication years are different metadata.

**Transfer to training:** A citation comparison cannot validate the repository theorem or prove that no prior work exists.

**Adversarial test:** Checked title, mechanism and accessible theorem/proceedings text; challenged overbroad negative novelty claims.

**Evidence:** Primary source: https://ojs.aaai.org/index.php/AAAI/article/download/16669/16476

**Exact proposed replacement:**

> The matching personalized shrinkage weights are prior work; their pi-weighted average has our target-estimator identity. We do not inherit a coalition-stability theorem for one shared aggregate.

## L12 — FedNova prior-work comparison

**Location:** SUBMISSION.md / section 7; 01_research/sweep/NOVELTY.md / FedNova

**Verdict:** CORRECT-BUT-IMPRECISE; severity S1. **Revision assessment:** Original derivation and counterexample retained; checked against the new source and independently rerun numerical evidence where applicable.

**Algebra / independent derivation:** Primary title/authors and objective-inconsistency/normalization mechanism agree; NeurIPS 2020 is supported by its proceedings context. Its normalization analysis does not by itself establish universal dropout robustness or a coverage-history floor.

**Assumptions:** Source checked on 2026-10-25; preprint and publication years are different metadata.

**Transfer to training:** A citation comparison cannot validate the repository theorem or prove that no prior work exists.

**Adversarial test:** Checked title, mechanism and accessible theorem/proceedings text; challenged overbroad negative novelty claims.

**Evidence:** Primary source: https://arxiv.org/abs/2007.07481

**Exact proposed replacement:**

> FedNova supplies local-work normalization and the objective-inconsistency baseline. Partial-work recovery is an additional implementation assumption. The unconditional sequential floor was withdrawn; its new separable/linear-tilt replacements require the stated exogenous observation model.

## L13 — MIFA prior-work comparison

**Location:** SUBMISSION.md / section 7; 01_research/sweep/NOVELTY.md / MIFA

**Verdict:** CORRECT-BUT-IMPRECISE; severity S1. **Revision assessment:** Original derivation and counterexample retained; checked against the new source and independently rerun numerical evidence where applicable.

**Algebra / independent derivation:** Primary paper exists and studies memory-based federated learning with device unavailability. This is relevant to stale-report reuse. It is not proof that CHORUS dominates it under nonlinear training or that all memory policies keep the claimed sequential floor.

**Assumptions:** Source checked on 2026-10-25; preprint and publication years are different metadata.

**Transfer to training:** A citation comparison cannot validate the repository theorem or prove that no prior work exists.

**Adversarial test:** Checked title, mechanism and accessible theorem/proceedings text; challenged overbroad negative novelty claims.

**Evidence:** Primary source: https://arxiv.org/abs/2106.04159

**Exact proposed replacement:**

> MIFA is the relevant memory-based unavailable-device baseline. Our stored experiments support only their specified configurations and do not establish universal superiority or a common sequential lower bound.

## L14 — FedVARP prior-work comparison

**Location:** SUBMISSION.md / section 7; 01_research/sweep/NOVELTY.md / FedVARP

**Verdict:** CORRECT; severity none. **Revision assessment:** Original derivation and counterexample retained; checked against the new source and independently rerun numerical evidence where applicable.

**Algebra / independent derivation:** Official UAI 2022/PMLR180 record confirms title/authors and server-side variance reduction for partial client participation. This supports the cited control-variate relationship.

**Assumptions:** Source checked on 2026-10-25; preprint and publication years are different metadata.

**Transfer to training:** A citation comparison cannot validate the repository theorem or prove that no prior work exists.

**Adversarial test:** Checked title, mechanism and accessible theorem/proceedings text; challenged overbroad negative novelty claims.

**Evidence:** Primary source: https://proceedings.mlr.press/v180/jhunjhunwala22a.html

## L15 — FFA-LoRA prior-work comparison

**Location:** SUBMISSION.md / section 7; 01_research/sweep/NOVELTY.md / FFA-LoRA

**Verdict:** CORRECT-BUT-IMPRECISE; severity S1. **Revision assessment:** Original derivation and counterexample retained; checked against the new source and independently rerun numerical evidence where applicable.

**Algebra / independent derivation:** Primary record confirms ICLR 2024, Youbang Sun et al., freezing initially nonzero A and training zero-initialized B. Shared gradient-SVD initialization is a repository variant; exact aggregation does not guarantee equal accuracy.

**Assumptions:** Source checked on 2026-10-25; preprint and publication years are different metadata.

**Transfer to training:** A citation comparison cannot validate the repository theorem or prove that no prior work exists.

**Adversarial test:** Checked title, mechanism and accessible theorem/proceedings text; challenged overbroad negative novelty claims.

**Evidence:** Primary source: https://arxiv.org/abs/2403.12313

**Exact proposed replacement:**

> FFA-LoRA is prior work that freezes A and trains B. Our shared gradient-SVD initialization is a variant; we claim matrix-aggregation exactness, not a universal no-accuracy-loss theorem.

## R-sequential — The offset bound holds throughout any permitted federated history, with arbitrary noise and local choices.

**Location:** 02_math/07_coverage_floor.md / Theorem 7.1s, line 90

**Verdict:** OVERSTATED; severity S1. **Revision assessment:** Added in this independent revision audit.

**Algebra / independent derivation:** Let Z be missing perturbation functions. The proof works if initialization, shared F, exogenous coins and every observed oracle are independent of Z conditional on the allowed history. Induction makes θ_t and the target known part W-measurable; conditioning gives E[S_t|W]=0 and Var(S_t|W)=sum_Out π²Σ_bb(θ_tb). Arbitrary noise is too broad: hidden e=±1 can determine whether unbiased top noise has magnitude 1 or 2; a single report then identifies e and violates the putative .25 floor. This does not invalidate the intended independent-oracle theorem.

**Assumptions:** Explicit measurability, integrability, exogenous observation randomness, no loss/metadata side channel and initialization independent of hidden perturbations.

**Transfer to training:** Noisy stochastic gradients on a finite client dataset need not satisfy the independent hidden-information assumption merely because expected losses separate.

**Adversarial test:** Noise-encoding edge case; covariance changing with θ; constant independent linear tilts.

**Evidence:** new_theory_output.json oracle_independence_requirement; independent filtration proof below

**Exact proposed replacement:**

> Assume initialization and shared F are fixed independently of client perturbations. Each client report, participation decision and local choice is measurable only in the permitted gradient-oracle transcript and exogenous randomness independent of unobserved perturbations. Under this observation model and independent block-separable random functions, E||ĝ_bt−gπb(θ_t)||²≥sum_Out π_k² E trΣ_bb(θ_tb) at every round.

## R-persistent — Only changing allocation can remove the floor.

**Location:** 02_math/07_coverage_floor.md / reading after Theorem 7.1s, line 109

**Verdict:** OVERSTATED; severity S1. **Revision assessment:** Added in this independent revision audit.

**Algebra / independent derivation:** Take shared F(θ)=||θ||² and h_kb(x)=ε_kb x²/2, with independent Rademacher ε. Then Σ_bb(x)=x². Fixed allocation and θ_tb=2^-t give a bound .25·4^-t tending to zero. All objectives remain convex.

**Assumptions:** A uniform positive variance lower bound is needed for a positive time-uniform floor.

**Transfer to training:** Coverage removes the missing-information term; it does not guarantee a loss or accuracy gain.

**Adversarial test:** t=0 gives .25; t=20 gives 2.27e-13, allocation unchanged.

**Evidence:** new_theory_output.json separable_nonconstant_floor

**Exact proposed replacement:**

> The missing-client term persists at each iterate to the extent that Σ_bb(θ_tb) remains positive. A positive time-uniform floor requires a positive lower bound along the trajectory. Coverage removes this term; it need not be the only way the term becomes zero.

## R-availability — Random-availability weights are proportional to π_k ρ_k, citing the earlier rho definition.

**Location:** 02_math/07_coverage_floor.md / Corollary 7.1a and Proposition 7.6, line 121

**Verdict:** WRONG; severity S2. **Revision assessment:** Added in this independent revision audit.

**Algebra / independent derivation:** With ρ_k=E[π_k I_k/sum_j π_j I_j], weights already contain π. When everyone reports, ρ=π and πρ would incorrectly give π². With shared random tau_eff the full drift needs E[tau_eff I_k π_k/sum_reporters π_j].

**Assumptions:** Nonempty reporter set and exact normalization; correlation with completed work matters.

**Transfer to training:** The corrected p-double-count was not propagated to this active theorem.

**Adversarial test:** Full participation with nonuniform π immediately distinguishes π from π².

**Evidence:** math_design_output.json dominance and R4_weights; definitions in 02_math/02

**Exact proposed replacement:**

> Under random availability, use the expected normalized reporter weights (or expected tau_eff-weighted coefficients for the complete update); do not multiply by π again when rho already contains π. The simple fixed-point identity here assumes full participation.

## R-LM2 — LM2 is a WIN in X only; M1–M3/M7 met, M4–M6 not met.

**Location:** SUBMISSION.md / §5.10; WORKLOG LM2 M1–M7

**Verdict:** CORRECT; severity none. **Revision assessment:** Added in this independent revision audit.

**Algebra / independent derivation:** Independent reductions from all retained per-seed JSONL and last-four evaluation histories give X mean −.1158632484, 9/10, t two-sided .0129368234, Wilcoxon one-sided .0419921875. Every M criterion was reapplied without importing the project analyzer. M7 −.1418311792,10/10; checkpointed +.2570917694,7/10.

**Assumptions:** Paired seed units, prescribed directions, same hardware within each pair; count rule is separate from universal efficacy.

**Transfer to training:** Conditional X success; no general harmlessness or stability.

**Adversarial test:** Keep seed75 and all checkpoint failures; no duplicate or missing evaluation keys. All CE history reduction errors exactly zero.

**Evidence:** scripts/recheck_new_results.py -> new_results.json criteria and pairs

## R-LM2-S1 — S1 COVER-clip minus unclipped FedNova is +.024 nats.

**Location:** SUBMISSION.md / §5.10 S1 row; WORKLOG LM2 M4 row, line 442

**Verdict:** WRONG; severity S2. **Revision assessment:** Added in this independent revision audit.

**Algebra / independent derivation:** Stored paired mean is +.0217032917894, not +.024. Project lm2_analysis.txt itself prints +.0217. The +.0249913 comparison is against FedNova-clip.

**Assumptions:** Ten seeds70–79, separate comparator arms.

**Transfer to training:** M4 still fails; the error does not change the conditional WIN label.

**Adversarial test:** Rebuilt means from the per-client last-four-history averages.

**Evidence:** new_results.json lm2e/S1/COVER-clip-FedNova/xent

**Exact proposed replacement:**

> S1: COVER-clip − FedNova-clip is +0.024991 nats; COVER-clip − unclipped FedNova is +0.021703 nats, 0/10 wins in either comparison. M4 is not met.

## R-sketch-blowup — Reach-only sketch has zero blow-ups.

**Location:** SUBMISSION.md / §5.10 secondary table; WORKLOG M7 discussion, line 455

**Verdict:** WRONG; severity S2. **Revision assessment:** Added in this independent revision audit.

**Algebra / independent derivation:** Applying the written M5 definition (any recorded Fπ above pretrained Fπ) identifies sketch seed75. Recovery by the final metric does not erase the earlier threshold crossing.

**Assumptions:** Use one definition consistently across arms; M7 itself only requires mean/win criterion.

**Transfer to training:** M7 remains met; zero divergence/final failure is a different statement.

**Adversarial test:** Compared every recorded history point with each run own base_pc mean.

**Evidence:** new_results.json blowups lm2s/X/COVER-clip; code/results/lm/lm2s_wk*.jsonl

**Exact proposed replacement:**

> The reach-only sketch meets M7 (−0.141831 nats,10/10 final-metric wins), but seed75 crosses the preregistered blow-up threshold before recovering; the blow-up count under that definition is 1/10.

## R-D2 — D2 proves the Gaussian all-rules theorem applies to GPT-2 and its oracle residual floor is 8–17%.

**Location:** SUBMISSION.md / §5.11; README; math07 §7.6, line 484

**Verdict:** OVERSTATED; severity S1. **Revision assessment:** Added in this independent revision audit.

**Algebra / independent derivation:** Held-out empirical ridge prediction across20 domain-related shards is not conditional Gaussian covariance. It estimates noisy finite-sample prediction error. Gaussianity, iid client effects, common covariance and linear-tilt dynamics are not tested. Finite predictor failure on held-out domains is not impossibility for every rule.

**Assumptions:** D2 is exploratory and grouped by domain; n=20 shards is not20 independent domains.

**Transfer to training:** Evidence against cross-block independence at sampled points, not proof of a universal GPT-2 floor or validated deployment threshold.

**Adversarial test:** Seed61 unseen-domain CV residual is1.233799 (worse than predicting its fit mean), although the document only gives an optimistic ≥.94 bound.

**Evidence:** code/lm/separability.py; new_results.json d2; B01/B02/B06

**Exact proposed replacement:**

> D2 finds strong empirical cross-block predictability when a domain is represented in the fit and little or negative transfer for held-out domains in these three diagnostics. It does not validate the Gaussian or linear-tilt assumptions of Theorem7.1′, measure its oracle floor, or exclude other predictors. The practical coverage explanation remains empirical.

## R-D2-raw — The D2 residual statistics can be independently recomputed from retained gradients.

**Location:** code/results/lm/separability.jsonl; SUBMISSION.md / §5.11

**Verdict:** UNVERIFIABLE; severity S2. **Revision assessment:** Added in this independent revision audit.

**Algebra / independent derivation:** JSONL retains ratios, chosen lambdas and noise fractions, but not xA,zB,nu or fold-level sufficient statistics. The transformation err_sig=(err−noise_share)/(1−noise_share) reproduces exactly; the underlying prediction errors cannot be regenerated without gradients/model/data.

**Assumptions:** A full raw-data audit requires gradients or sufficient Gram/cross-product statistics and fold mappings.

**Transfer to training:** Not a GPU rerun or independent reproduction of D2 scientific effect.

**Adversarial test:** Inspected all three records and code serialization.

**Evidence:** code/lm/separability.py shard_grads/evaluate; new_results.json d2

**Exact proposed replacement:**

> The retained D2 summaries reproduce the displayed algebraic noise correction. Independent reconstruction of the underlying ridge predictions is unavailable because gradient/fold sufficient statistics were not retained.

## R-device — Any device that fits top-only training can therefore run checkpointed coverage.

**Location:** SUBMISSION.md / §5.9; math07 §7.5, line 394

**Verdict:** OVERSTATED; severity S1. **Revision assessment:** Added in this independent revision audit.

**Algebra / independent derivation:** Measured incremental peaks are lower on the tested model/shapes/precision/hardware; this does not cover other runtimes, parameter buffers, optimizer state, reach-sketch setup or device support. Benchmarks measure one step, not full distributed lifecycle.

**Assumptions:** Exact configuration, checkpoint support, model state and setup memory.

**Transfer to training:** GPT-2 feasibility demonstrated for measured configurations only; LM2 stability still fails.

**Adversarial test:** Checked all six benchmark rows; ratios change with sequence length and wall-clock ratios differ.

**Evidence:** new_results.json cost; code/lm/bench_cost.py

**Exact proposed replacement:**

> On the measured GPT-2 configurations, checkpointed full-depth steps have lower incremental peak allocated CUDA memory than top-only steps. Other devices require a configuration-specific end-to-end memory check, including sketch/setup and persistent state.

## R-rounding — Displayed three-decimal summaries use direct rounding of raw means.

**Location:** SUBMISSION.md / §5.1 REV; §5.3 COVER L; §5.10 H

**Verdict:** CORRECT-BUT-IMPRECISE; severity S3. **Revision assessment:** Added in this independent revision audit.

**Algebra / independent derivation:** Several cells appear double-rounded: C2 REV −.139489964 should print −.139 (currently −.140); COVER L1.6814818 should print1.681 (currently1.682); LM2 H .023489924 should print .023 (currently .024). These do not alter results.

**Assumptions:** Use full precision for tests and one final rounding step.

**Transfer to training:** No significance or verdict change.

**Adversarial test:** Compared raw values with displayed cells and four-decimal intermediate logs.

**Evidence:** stats_output.json; recomputed_aggregates.json; new_results.json

**Exact proposed replacement:**

> Round directly from the raw aggregates: C2 REV ΔFπ=−0.139490; WP2b COVER L Fπ=1.681482; LM2 H ΔFπ versus clipped FedNova=+0.023490. Prefer six decimals in the trace and label coarser prose values approximate.

## R-prereg-LM2 — LM2 preregistration and deviations were committed before their corresponding result files.

**Location:** WORKLOG LM2 preregistration; Git history

**Verdict:** CORRECT-BUT-IMPRECISE; severity S3. **Revision assessment:** Added in this independent revision audit.

**Algebra / independent derivation:** 7848265 contains M1–M7 before retained LM2 evaluation files. 31a0c3e records platform deviation with partial X data already available; d3a9e61 adds the sketch seed split before retained sketch results. Git order is checkable; mutable commits/timestamps are not independently timestamped launch records.

**Assumptions:** Distinguish commit-before-result-retention from authenticated commit-before-execution.

**Transfer to training:** Substantially stronger provenance than historic C1–C3; neither cryptographic run attestation nor immutable external registration.

**Adversarial test:** Read ancestor snapshots; compare first result commits and tuning/eval seed sets.

**Evidence:** provenance.json Git history and commit snapshots

**Exact proposed replacement:**

> LM2 criteria and platform deviations precede the corresponding retained result commits in the supplied Git history. The actual launch times are not independently authenticated. Sketch pairs70–74 use the laptop and75–79 Kaggle, with both arms of each seed on the same platform.

## R-checks — The supplied checks now fail with nonzero exit status and test the corrected HB interpretation.

**Location:** code/check_identities.py; code/check_07_coverage.py

**Verdict:** CORRECT; severity none. **Revision assessment:** Added in this independent revision audit.

**Algebra / independent derivation:** Inspected fail accumulation and exit behavior. Ran isolated verbatim copies so project outputs remain untouched; both exit0/all PASS. New[1d] checks skewed-offset counterexample and[7] finite linear-history Gaussian conditioning.

**Assumptions:** Finite numerical checks only; not validation of neural data assumptions.

**Transfer to training:** Improved automation signal; independent evidence remains separate.

**Adversarial test:** Independent Lyapunov calculation, nonGaussian and intermediate-block counterexamples retained; check[5] zero-noise edge remains outside its tested grid.

**Evidence:** project_checks.json; check_identities.py.log; check_07_coverage.py.log

## R-bib-author — The repaired IJCAI survey author list is complete and all metadata fixes are verified.

**Location:** 01_research/references.bib / yang2025fedlorasurvey; bib_verification.md, line 20

**Verdict:** WRONG; severity S3. **Revision assessment:** Added in this independent revision audit.

**Algebra / independent derivation:** Official IJCAI record has six authors, ending Chengqi Zhang. The repaired entry and verification note list five and omit him.

**Assumptions:** Conference entry must use conference author list, not an earlier preprint list.

**Transfer to training:** This disproves the blanket all-correct metadata assurance, not the paper existence.

**Adversarial test:** Compared official proceedings BibTeX with the exact new entry.

**Evidence:** https://ijcai.org/proceedings/2025/1196

**Exact proposed replacement:**

> author={Yang, Yiyuan and Long, Guodong and Lu, Qinghua and Zhu, Liming and Jiang, Jing and Zhang, Chengqi}

## R-gating — Step-0 lower-gradient heterogeneity is a validated deployment switch for COVER.

**Location:** SUBMISSION.md / §1 and §5.10; README recommendation, line 62

**Verdict:** UNSUPPORTED; severity S1. **Revision assessment:** Added in this independent revision audit.

**Algebra / independent derivation:** Three LM worlds show a conditional association, not a calibrated threshold or prospective deployment policy. WP3 W0_0.4 has larger measured lower heterogeneity yet near-zero gain; slack also fails as predictor.

**Assumptions:** Separate exploratory correlate from predictive policy with held-out deployment validation.

**Transfer to training:** Useful screening diagnostic, not a guaranteed safe switch; strong-domain harm and instability remain.

**Adversarial test:** Compare top-only teacher shift world to lower-shift worlds with smaller tau.

**Evidence:** wp3_recomputed.json; new_results.json; SUBMISSION §5.5 and5.10

**Exact proposed replacement:**

> Step-0 heterogeneity is an exploratory screening diagnostic. A deployment switch or threshold requires independent validation against cost, domain harms and instability; the current evidence supports conditional X-world gains only.

## R-design-clip — The displayed main method includes the stabilizer used for LM2 results.

**Location:** SUBMISSION.md / §2 method diagram

**Verdict:** CORRECT-BUT-IMPRECISE; severity S3. **Revision assessment:** Added in this independent revision audit.

**Algebra / independent derivation:** LM2 applies per-layer reporter-norm clipping before the uniform average. The main diagram still shows only the raw FedNova average. The detailed spec includes clipping.

**Assumptions:** Report norm is joint over the three tensors within one layer; it is not a global norm over all layers.

**Transfer to training:** Readers implementing only the diagram reproduce LM1-style aggregation, not LM2.

**Adversarial test:** Traced arm suffix through allocation, clipping and aggregation.

**Evidence:** code/lm/fedlora.py clip_reports and run; algorithm_spec §1

**Exact proposed replacement:**

> For LM2 -clip arms, first cap each reporter’s layer-block norm at twice the median norm among that layer’s reporters, preserving direction; then apply the displayed FedNova average and server momentum.

## R-sketch-platform — The entire sketch ablation ran on the laptop and directly measures the causal cost of changing only the sketch.

**Location:** SUBMISSION.md / §5.10 platform paragraph and “honest sketch costs nothing”

**Verdict:** CORRECT-BUT-IMPRECISE; severity S3. **Revision assessment:** Added in this independent revision audit.

**Algebra / independent derivation:** The records and launchers split seeds70–74 on laptop and75–79 on Kaggle. Pairs are internally matched. Comparing pooled reach results with all-sketch X results changes platform for half the seeds; lack of performance cost is not an isolated ablation contrast.

**Assumptions:** Same hardware per pair does not imply same hardware across two experiments.

**Transfer to training:** Reach-only protocol still beats its matched baseline10/10.

**Adversarial test:** Checked file origins, sketch flags, hyperparameters and all paired seed IDs.

**Evidence:** new_results.json inventory; code/lm/laptop_lm2b.sh and kaggle_lm2b.sh

**Exact proposed replacement:**

> The reach-sketch comparison uses laptop seeds70–74 and Kaggle seeds75–79, with matched hardware within each pair. It shows COVER-clip beats its reach-sketch baseline10/10; it does not isolate a zero causal performance cost versus the all-sketch protocol.
