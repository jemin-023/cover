# Audit corrections — 2026-10-26

Applied locally to the checkout based on `5bbb1ae2357adb14e6724356566a4c43f96995ca`. No training results were altered. This record accompanies the verified fixes and audit reports committed to the repository. The independent audit in `AUDIT/recheck_2026-10-26/` describes the pre-fix revision; its verdict counts are historical, not a post-fix score.

The theorem and result statements are narrowed to the evidence available. This does not validate previously untested Gaussian/iid/common-covariance effects, independent oracle noise/initialization, PL, linear-tilt dynamics or a deployment threshold for GPT-2. No new GPU experiment or Flower integration test is claimed. D2 underlying gradients, historical run provenance and many bibliography checks remain unavailable.

LM2 X retains its conditional win. M1–M3 and M7 pass; M4–M6 fail. Reach-sketch final-metric wins coexist with one threshold blow-up; checkpointing has three. The analyzer now prints both secondary-arm blow-up counts using the existing preregistered definition.

Validation outputs and a runnable test harness are in `AUDIT/recheck_2026-10-26/remediation/`; see [post-fix verification](AUDIT/recheck_2026-10-26/remediation/verification.md). Every non-CORRECT finding from the 95-item audit is accounted for below. “Statement corrected” means the assertion was repaired or narrowed; it does not turn an untested empirical assumption into a verified fact.

| Audit ID | Previous verdict | Disposition | Files |
|---|---|---|---|
| A02-P1-wording | CORRECT-BUT-IMPRECISE | STATEMENT CORRECTED / SCOPE NARROWED | `02_math/02_failure_modes.md` |
| A02-T2 | CORRECT-BUT-IMPRECISE | STATEMENT CORRECTED / SCOPE NARROWED | `02_math/02_failure_modes.md` |
| A02-C2a | CORRECT-BUT-IMPRECISE | STATEMENT CORRECTED / SCOPE NARROWED | `02_math/02_failure_modes.md` |
| A02-C2c | CORRECT-BUT-IMPRECISE | STATEMENT CORRECTED / SCOPE NARROWED | `02_math/02_failure_modes.md` |
| A02-C2d | CORRECT-BUT-IMPRECISE | STATEMENT CORRECTED / SCOPE NARROWED | `02_math/02_failure_modes.md` |
| A02-P3 | CORRECT-BUT-IMPRECISE | STATEMENT CORRECTED / SCOPE NARROWED | `02_math/02_failure_modes.md` |
| A02-P4 | CORRECT-BUT-IMPRECISE | STATEMENT CORRECTED / SCOPE NARROWED | `02_math/02_failure_modes.md` |
| A03-capacity | CORRECT-BUT-IMPRECISE | STATEMENT CORRECTED / SCOPE NARROWED | `02_math/03_chorus.md` |
| A03-T3.1 | CORRECT-BUT-IMPRECISE | STATEMENT CORRECTED / SCOPE NARROWED | `02_math/03_chorus.md` |
| A03-C3.3 | CORRECT-BUT-IMPRECISE | STATEMENT CORRECTED / SCOPE NARROWED | `02_math/03_chorus.md` |
| A03-C3.4 | CORRECT-BUT-IMPRECISE | STATEMENT CORRECTED / SCOPE NARROWED | `02_math/03_chorus.md` |
| A03-memory | CORRECT-BUT-IMPRECISE | STATEMENT CORRECTED / SCOPE NARROWED | `02_math/03_chorus.md` |
| A03-L5.1 | CORRECT-BUT-IMPRECISE | STATEMENT CORRECTED / SCOPE NARROWED | `02_math/03_chorus.md` |
| A03-DL | CORRECT-BUT-IMPRECISE | STATEMENT CORRECTED / SCOPE NARROWED | `02_math/03_chorus.md` |
| A04-T1 | CORRECT-BUT-IMPRECISE | STATEMENT CORRECTED / SCOPE NARROWED | `02_math/04_guarantees.md` |
| A04-T2 | CORRECT-BUT-IMPRECISE | STATEMENT CORRECTED / SCOPE NARROWED | `02_math/04_guarantees.md` |
| A04-T3c | CORRECT-BUT-IMPRECISE | STATEMENT CORRECTED / SCOPE NARROWED | `02_math/04_guarantees.md` |
| A04-T4 | CORRECT-BUT-IMPRECISE | STATEMENT CORRECTED / SCOPE NARROWED | `02_math/04_guarantees.md` |
| A04-T5 | CORRECT-BUT-IMPRECISE | STATEMENT CORRECTED / SCOPE NARROWED | `02_math/04_guarantees.md` |
| A04-P6 | CORRECT-BUT-IMPRECISE | STATEMENT CORRECTED / SCOPE NARROWED | `02_math/04_guarantees.md` |
| A04-P7 | CORRECT-BUT-IMPRECISE | STATEMENT CORRECTED / SCOPE NARROWED | `02_math/04_guarantees.md` |
| A06-P6.2 | CORRECT-BUT-IMPRECISE | STATEMENT CORRECTED / SCOPE NARROWED | `02_math/06_early_departure.md` |
| A06-P6.3 | CORRECT-BUT-IMPRECISE | STATEMENT CORRECTED / SCOPE NARROWED | `02_math/06_early_departure.md` |
| A06-6.9 | CORRECT-BUT-IMPRECISE | STATEMENT CORRECTED / SCOPE NARROWED | `02_math/06_early_departure.md` |
| A07-C7.1a | CORRECT-BUT-IMPRECISE | STATEMENT CORRECTED / SCOPE NARROWED | `02_math/07_coverage_floor.md` |
| A07-P7.6 | WRONG | STATEMENT CORRECTED / SCOPE NARROWED | `02_math/07_coverage_floor.md` |
| A07-knownmu | WRONG | STATEMENT CORRECTED / SCOPE NARROWED | `02_math/07_coverage_floor.md` |
| A07-T7.2 | CORRECT-BUT-IMPRECISE | STATEMENT CORRECTED / SCOPE NARROWED | `02_math/07_coverage_floor.md` |
| A07-P7.4 | WRONG | STATEMENT CORRECTED / SCOPE NARROWED | `02_math/07_coverage_floor.md` |
| A07-P7.3 | CORRECT-BUT-IMPRECISE | STATEMENT CORRECTED / SCOPE NARROWED | `02_math/07_coverage_floor.md` |
| AP-cap | CORRECT-BUT-IMPRECISE | STATEMENT CORRECTED / SCOPE NARROWED | `PROJECT_PLAN.md` |
| N-WP2 | CORRECT-BUT-IMPRECISE | STATEMENT CORRECTED / SCOPE NARROWED | `WORKLOG.md`, `SUBMISSION.md` |
| N-WP3 | CORRECT-BUT-IMPRECISE | STATEMENT CORRECTED / SCOPE NARROWED | `WORKLOG.md`, `SUBMISSION.md` |
| N-slack | CORRECT-BUT-IMPRECISE | STATEMENT CORRECTED / SCOPE NARROWED | `WORKLOG.md`, `SUBMISSION.md` |
| N-C3 | CORRECT-BUT-IMPRECISE | STATEMENT CORRECTED / SCOPE NARROWED | `WORKLOG.md`, `SUBMISSION.md` |
| N-R4 | CORRECT-BUT-IMPRECISE | STATEMENT CORRECTED / SCOPE NARROWED | `WORKLOG.md`, `SUBMISSION.md` |
| N-LM1 | CORRECT-BUT-IMPRECISE | STATEMENT CORRECTED / SCOPE NARROWED | `WORKLOG.md`, `SUBMISSION.md` |
| N-E1E16 | UNVERIFIABLE | LIMIT DISCLOSED; EVIDENCE STILL UNVERIFIABLE | `WORKLOG.md`, `SUBMISSION.md` |
| N-E17E19 | CORRECT-BUT-IMPRECISE | STATEMENT CORRECTED / SCOPE NARROWED | `WORKLOG.md`, `SUBMISSION.md` |
| N-C1 | CORRECT-BUT-IMPRECISE | STATEMENT CORRECTED / SCOPE NARROWED | `WORKLOG.md`, `SUBMISSION.md` |
| N-K6 | OVERSTATED | STATEMENT CORRECTED / SCOPE NARROWED | `WORKLOG.md`, `SUBMISSION.md`, `02_math/07_coverage_floor.md` |
| N-K13 | CORRECT-BUT-IMPRECISE | STATEMENT CORRECTED / SCOPE NARROWED | `WORKLOG.md`, `SUBMISSION.md` |
| N-Knegative | CORRECT-BUT-IMPRECISE | STATEMENT CORRECTED / SCOPE NARROWED | `WORKLOG.md`, `SUBMISSION.md` |
| D-cost | CORRECT-BUT-IMPRECISE | STATEMENT CORRECTED / SCOPE NARROWED | `03_design/algorithm_spec.md`, `SUBMISSION.md` |
| D-ckpt | CORRECT-BUT-IMPRECISE | STATEMENT CORRECTED / SCOPE NARROWED | `03_design/algorithm_spec.md`, `SUBMISSION.md` |
| D-memory | CORRECT-BUT-IMPRECISE | STATEMENT CORRECTED / SCOPE NARROWED | `03_design/algorithm_spec.md`, `SUBMISSION.md` |
| D-server | CORRECT-BUT-IMPRECISE | STATEMENT CORRECTED / SCOPE NARROWED | `03_design/algorithm_spec.md`, `SUBMISSION.md` |
| D-api | CORRECT-BUT-IMPRECISE | STATEMENT CORRECTED / SCOPE NARROWED | `03_design/algorithm_spec.md`, `SUBMISSION.md`, `01_research/G_tooling_flower_peft.md` |
| P-prereg | UNVERIFIABLE | LIMIT DISCLOSED; EVIDENCE STILL UNVERIFIABLE | `WORKLOG.md`, `SUBMISSION.md` |
| L01 | CORRECT-BUT-IMPRECISE | STATEMENT CORRECTED / SCOPE NARROWED | `SUBMISSION.md`, `01_research/sweep/NOVELTY.md` |
| L02 | CORRECT-BUT-IMPRECISE | STATEMENT CORRECTED / SCOPE NARROWED | `SUBMISSION.md`, `01_research/sweep/NOVELTY.md` |
| L03 | CORRECT-BUT-IMPRECISE | STATEMENT CORRECTED / SCOPE NARROWED | `SUBMISSION.md`, `01_research/sweep/NOVELTY.md` |
| L04 | CORRECT-BUT-IMPRECISE | STATEMENT CORRECTED / SCOPE NARROWED | `SUBMISSION.md`, `01_research/sweep/NOVELTY.md` |
| L05 | CORRECT-BUT-IMPRECISE | STATEMENT CORRECTED / SCOPE NARROWED | `SUBMISSION.md`, `01_research/sweep/NOVELTY.md` |
| L07 | CORRECT-BUT-IMPRECISE | STATEMENT CORRECTED / SCOPE NARROWED | `SUBMISSION.md`, `01_research/sweep/NOVELTY.md` |
| L08 | CORRECT-BUT-IMPRECISE | STATEMENT CORRECTED / SCOPE NARROWED | `SUBMISSION.md`, `01_research/sweep/NOVELTY.md` |
| L09 | CORRECT-BUT-IMPRECISE | STATEMENT CORRECTED / SCOPE NARROWED | `SUBMISSION.md`, `01_research/sweep/NOVELTY.md` |
| L10 | CORRECT-BUT-IMPRECISE | STATEMENT CORRECTED / SCOPE NARROWED | `SUBMISSION.md`, `01_research/sweep/NOVELTY.md` |
| L11 | CORRECT-BUT-IMPRECISE | STATEMENT CORRECTED / SCOPE NARROWED | `SUBMISSION.md`, `01_research/sweep/NOVELTY.md` |
| L12 | CORRECT-BUT-IMPRECISE | STATEMENT CORRECTED / SCOPE NARROWED | `SUBMISSION.md`, `01_research/sweep/NOVELTY.md` |
| L13 | CORRECT-BUT-IMPRECISE | STATEMENT CORRECTED / SCOPE NARROWED | `SUBMISSION.md`, `01_research/sweep/NOVELTY.md` |
| L15 | CORRECT-BUT-IMPRECISE | STATEMENT CORRECTED / SCOPE NARROWED | `SUBMISSION.md`, `01_research/sweep/NOVELTY.md` |
| R-sequential | OVERSTATED | STATEMENT CORRECTED / SCOPE NARROWED | `02_math/07_coverage_floor.md` |
| R-persistent | OVERSTATED | STATEMENT CORRECTED / SCOPE NARROWED | `02_math/07_coverage_floor.md` |
| R-availability | WRONG | STATEMENT CORRECTED / SCOPE NARROWED | `02_math/07_coverage_floor.md` |
| R-LM2-S1 | WRONG | STATEMENT CORRECTED / SCOPE NARROWED | `SUBMISSION.md` |
| R-sketch-blowup | WRONG | STATEMENT CORRECTED / SCOPE NARROWED | `SUBMISSION.md` |
| R-D2 | OVERSTATED | STATEMENT CORRECTED / SCOPE NARROWED | `SUBMISSION.md` |
| R-D2-raw | UNVERIFIABLE | LIMIT DISCLOSED; EVIDENCE STILL UNVERIFIABLE | `SUBMISSION.md` |
| R-device | OVERSTATED | STATEMENT CORRECTED / SCOPE NARROWED | `SUBMISSION.md` |
| R-rounding | CORRECT-BUT-IMPRECISE | STATEMENT CORRECTED / SCOPE NARROWED | `SUBMISSION.md` |
| R-prereg-LM2 | CORRECT-BUT-IMPRECISE | STATEMENT CORRECTED / SCOPE NARROWED | `WORKLOG.md`, `SUBMISSION.md` |
| R-bib-author | WRONG | STATEMENT CORRECTED / SCOPE NARROWED | `01_research/references.bib`, `01_research/bib_verification.md` |
| R-gating | UNSUPPORTED | STATEMENT CORRECTED / SCOPE NARROWED | `SUBMISSION.md` |
| R-design-clip | CORRECT-BUT-IMPRECISE | STATEMENT CORRECTED / SCOPE NARROWED | `SUBMISSION.md` |
| R-sketch-platform | CORRECT-BUT-IMPRECISE | STATEMENT CORRECTED / SCOPE NARROWED | `SUBMISSION.md` |

## Corrected claim text

### A02-P1-wording

The error is bounded by the product of factor dispersions and is at most second order in bounded local updates. Agreement is sufficient, but not necessary, for zero error. Its magnitude need not increase monotonically with local work.

### A02-T2

With rho_k=E[p_k I_k/sum_j p_j I_j], the first-order drift is -eta sum_k tau_k rho_k grad F_k. Its normalized weights are proportional to tau_k rho_k. Exact convergence to this surrogate is not established for a fixed local step size; it requires additional stochastic-approximation conditions.

### A02-C2a

Quadratic data weighting holds in the epoch-based special case tau_k proportional to n_k. The experimental step budgets are not proportional to data size, so their dominance must be calculated from the actual schedule.

### A02-C2c

Norm weighting can amplify clients with large local updates. Its first-order coefficient is tau_k E[I_k p_k tau_k ||grad F_k||/sum_j I_j p_j tau_j ||grad F_j||]; it is generally state-dependent and is not the earlier rho multiplied by an independent factor.

### A02-C2d

Top-only clients have zero direct coefficient in a lower-block FedNova average. R4 measures this allocation effect. It does not by itself prove impossibility for every server rule or convergence to a single alternative objective.

### A02-P3

In the full-participation first-order approximation, FedAvg weights coincide with inverse-variance weights if v_k is proportional to 1/(n_k tau_k). This is a statistical analogy, not an assumption enforced by FedAvg.

### A02-P4

The exact one-step removal identity holds for a nonempty remaining reporting set. Persistent heterogeneity can create participation noise; its absolute magnitude need not persist under decaying step sizes or at coincident gradients.

### A03-capacity

A shared gradient-SVD basis gives exact matrix aggregation and a good initial rank-r projection for the sketched gradient. No general no-accuracy-loss guarantee is established; E16 is a small empirical capacity comparison.

### A03-T3.1

For known independent Gaussian random effects and measurement noise, the displayed estimator is the proper conditional posterior mean under a flat location prior. Under second-moment assumptions alone it is the best linear unbiased predictor with fixed weights.

### A03-C3.3

Holding the other inputs and tau^2>0 fixed, the displayed influence ceiling holds. It need not be strictly below one and does not guarantee robustness when a client can change the estimated hyperparameters.

### A03-C3.4

Under the matching random-effects model the personalized optimal linear estimates have the same shrinkage form, and their pi-weighted average is the target EB estimate. Coalition stability of personalized model-sharing does not establish coalition stability of one shared aggregate.

### A03-memory

The Joseph update is exact for the stated independent unbiased linear-noise model. In training, q times displacement is a drift-uncertainty heuristic; its calibration and cross-block error correlations require validation.

### A03-L5.1

In a stable scalar quadratic with fixed bias and iid gradient noise, the exact noise factor is eta h/(2-eta h), approximately eta h/2 for small eta h. Using this factor for nonlinear staleness-aware aggregation is heuristic.

### A03-DL

The untruncated method-of-moments estimator uses the displayed DL denominator. Its precision depends on measurement noise and coordinate dependence; for equal variances and independent Gaussian coordinates its relative SD is sqrt(2/[D(K-1)])(1+v/tau^2). Positive-part clipping is biased.

### A04-T1

The ceiling is conditional on fixed positive tau^2 and the other inputs. Recovery of pi requires every v_k/tau^2 to vanish and every target client to be represented; it is not guaranteed by learning-rate decay alone.

### A04-T2

The Gaussian conditional posterior mean is MMSE. With only the stated moments, omega is optimal among fixed linear unbiased estimators, and their excess risk is (a-omega)^T(tau^2 I+diag v)(a-omega).

### A04-T3c

The mismatch bound vanishes if all target clients are represented and max_k v_k/tau^2 tends to zero. No exact vanishing claim follows from v_k->0 without controlling tau^2 and implementation floors.

### A04-T4

The perturbation bound applies when one variance and its measurement change while the other model inputs remain fixed and tau^2>0. Stationarity alone does not make stochastic report noise vanish.

### A04-T5

Theorem 5 is a conditional convergence sketch for predictable coefficients and explicitly bounded bias, variance and local-drift errors. These conditions have not been proved for the implemented plug-in memory estimator, so no convergence theorem for that implementation is claimed.

### A04-P6

The normalized innovation has expectation one under independent unbiased errors and calibrated variances. Departures from one diagnose model mismatch, not a specific cause such as client dishonesty.

### A04-P7

The memoryless estimator can be computed from secure sums, including reporter counts and the required precision moments. This is not a secure-aggregation implementation of the full per-client memory algorithm.

### A06-P6.2

The prediction error equals the snapshot estimation error plus the integrated Hessian approximation error. The displacement-only bound applies only when the stored snapshot gradient is exact.

### A06-P6.3

For fixed tau^2,P and kappa>0 with P<=tau^2, ||theta-theta_snapshot||<=sqrt(D*(tau^2-P)/kappa) is sufficient for omega_k>=pi_k/2. It is not necessary, and changing uncertainty estimates invalidate an unconditional lifetime interpretation.

### A06-6.9

Curvature and exit-summary memory worked on the favorable diagonal toy but did not retain the unique departing domain in the recorded small-net experiments. These results do not establish that such methods can work only near diagonal curvature.

### A07-C7.1a

Under Theorem 7.1s with exogenous allowed-gradient observations, FedNova with any server optimizer retains the conditional offset floor. At a fixed parameter the renormalized estimate has risk trΣ[sum_Out π_k²+Π_out² sum_N(π_k/Π_N)²]. Random-participation weights must be derived from the actual reporter normalization, without an extra π factor.

### A07-P7.6

At a full-participation mean-field fixed point, ∇_bFπ=Π_out∇_bF_Out. L-smoothness and a finite lower infimum give ||∇_lowFπ||²/(2L)≤Δ_low; a lower-block PL inequality additionally gives Δ_low≤||∇_lowFπ||²/(2μ). Full coverage implies stationarity, not zero global slack unless PL or another global-optimality condition holds. At fixed θ, E||∇F_Out||²=||μ||²+trΣ sum_Out π²/Π_out²; an adaptive fixed point needs a separate conditional calculation.

### A07-knownmu

With known μ_t, residualization gives covariance Σ_b|t/n. If μ_t is estimated by the mean of the K observed top reports, the estimator mean_N(g_b)−A[mean_N(g_t)−mean_K(g_t)] instead has covariance Σ_b|t/n + AΣ_tt Aᵀ/K. The implemented CK risk with estimated means needs its own joint-error calculation.

### A07-T7.2

With known top offsets, common known covariance and independent clients, A=Σ_btΣ_tt^+ is the best linear predictor. Under joint Gaussianity it is the conditional mean among all predictors. Its offset risk is sum_Out π² trΣ_b|t. Mean estimation, noisy reports and fitting A are separate sources of error.

### A07-P7.4

For n≥r+2, independent Gaussian latent predictors, independent residual noise and an independent test client, OLS risk is trΣ_e(n−1)/(n−r−1); it beats the zero predictor iff R²>r/(n−1). The interpolation-regime expected risk is infinite only when trΣ_e>0. With Σ_e=0, risk is ||B||_F²(1−n/r) for n<r and zero for n≥r. A selected centered ridge cross-validation score is a heuristic guard, not this exact population guarantee.

### A07-P7.3

Within the stationary bias/noise proxy and equal curvature, replacing s top-only steps by c s full-depth steps improves risk iff R>[D_low v_low+(1−c)D_top v_top]/(c s D_low τ_low²). This is not a transient convergence guarantee under learning-rate decay.

### AP-cap

For positive p and gamma>=1 the capped weight vector is unique. The multiplier need not be unique when gamma=1. Apply the cap to the specified reporting set; pre-capping the full population and renormalizing later is a different rule.

### N-WP2

The displayed differences are COVER minus comparator. COVER improves F_pi over the listed baseline methods in S2, REV, O and L; its capped-pi variant is better in REV. H5 and H7 meet their recorded rules, while H6, H8 and H8′ do not.

### N-WP3

On the eight tested worlds, the measured gain has Spearman correlation 0.943 with lower-layer dose over the six fixed-top-dose worlds, and 0.810 with measured lower-gradient variance across all eight worlds. The descriptive fit is G=-0.01819+51.58 tau_low^2; neither its zero crossing nor monotonic improvement is a validated deployment threshold.

### N-slack

The finite-refit training slack does not predict realized test-loss gain (deep-net Spearman −0.02381); residual ratios .38–.80 indicate only rough fixed-point alignment, not verification of the exact identity at these iterates.

### N-C3

The simulated C3 reduced-step arm meets H9 by its mean/win-count rule, not by uniform significance. Worst-client accuracy falls about one point in S2/O. Actual GPT-2 checkpointing is measured separately; its LM2 M6 training result fails the mean/win criterion.

### N-R4

The participation-model coefficients are about 0.82 for naive FedAvg, 0.29 top/0.39 lower for top-only FedNova, and 0.30 in each block for COVER. They describe the modeled aggregation schedule rather than a measured scalar neural objective.

### N-LM1

LM1 X meets G1–G3 by the mean/win-count rule: mean−0.037081 nats, sample SD0.174652,9/10 wins, paired t p=.518826, and a bootstrap interval spanning zero. Weak CE improves0.229395 while strong/worst domains worsen. H/S1 both lose on all ten seeds and fail harmlessness; these evaluation records are now complete.

### N-E1E16

Historical E2–E16 results are retained mainly as rounded summaries. Their displayed values can be traced where a text artifact exists, but their per-seed means, dispersions and win counts cannot all be independently recomputed from the archived files. E2–E4 numerical diagnostics are not separately archived.

### N-E17E19

E17–E19 compare the specified configurations on seeds 0–9. They support the reported failure of CHORUS to consistently outperform tuned FedNova with server momentum. Earlier comparisons against plain-server baselines are exploratory and must not be presented as best-baseline evidence.

### N-C1

C1 did not meet its recorded WIN criterion because L had7/10 loss wins. Its unguarded borrowing arm had a worst-client benefit in some worlds with target-loss costs and REV harm; this remains a trade-off, not a universal improvement.

### N-K6

K6 reports held-out prediction error ratios about .20–.28 with the stated fresh guard and .13–.16 under hindsight tuning. These estimates are not measurements of the population Gaussian Schur-complement floor: offsets are empirically centered, means and maps are estimated, and selection changes risk.

### N-K13

K13 did not find a pooling improvement over the best recorded SGD FedNova+EMA toy cell. This is an exploratory negative result from the retained aggregate table, not a proof that optimizer-invariant pooling can never help.

### N-Knegative

The tested IPW, DR and OFS configurations did not deliver a consistent benefit without trade-offs on the recorded pilot worlds. These exploratory negatives do not prove that every alternative aggregator must fail.

### D-cost

At batch 8×128 on the measured T4 setup, the dominant-operation FLOP counter gives top/full=.699915. The .703546 allocation is about .52% above equality before crash rounding. Actual total work also depends on completed steps, sketch overhead and diagnostics. The small-net comparison uses an analytic cost budget.

### D-ckpt

C3 validates the simulated .343-step allocator, not a checkpoint engine. On the measured GPT-2 configuration, real checkpointing has top/ckpt FLOPs .520569 and a lower measured peak; LM2 M6 nevertheless fails its mean/win criterion with three blow-ups.

### D-memory

Measured peak allocated CUDA memory above the resident baseline is approximately 797 MiB top-only, 1518 MiB full-depth and 742 MiB checkpointed at batch 8×128, T4 fp16. This includes temporary tensors and gradients and is configuration-specific.

### D-server

Core aggregation and momentum require linear work in received parameters and O(sum_b D_b) state. Optional memory/borrowing adds O(K sum_b D_b) storage and the stated implementation-dependent solves/products. The initial gradient sketch is an additional nonzero compute, communication and memory cost.

### D-api

This is a proposed Flower Message-API mapping. Numeric layer IDs fit MetricRecord; string names require configuration metadata. Pin Flower/PEFT versions and run an equivalence test before claiming deployed integration.

### P-prereg

The snapshot contains recorded pre-run protocols whose historical timing is not independently authenticated. C1 missed its L criterion; D1 is a post-hoc diagnostic. C2 is a fresh-seed replication. WP3 and slack reuse seed identifiers and should not be described as entirely fresh confirmations.

### L01

The prior work has a method-specific upper error bound. Our distinct static lower-bound formulation requires the corrected Gaussian/posterior scope and does not establish a universal sequential impossibility.

### L02

LEFF provides a method-specific upper bound and discusses efficiency versus approximation error. We did not identify our exact stationary s-versus-s/2 proxy comparison there.

### L03

InCo mixes cross-layer gradients for heterogeneous-model federated learning. Our static missing-client-block prediction formulation differs, but no exhaustive novelty claim is made.

### L04

TimelyFL already prioritizes full depth while reducing local epochs toward one. Its experiments evaluate the scheduler, but we did not identify a controlled test or theorem isolating our exact equal-budget s-versus-s/2 comparison.

### L05

SA-FL establishes a worst-case PAC limitation under incomplete client participation and studies server assistance; it does not state that every absent client is unpredictable in every distribution.

### L07

FedRevive is relevant prior work on data-free distillation of stale updates. Its mechanism overlaps with function-space memory, but exact equivalence to our departure experiment is not established.

### L08

DepthFL (Kim, Yu, Kim and Moon, ICLR 2023) uses depthwise model scaling and self-distillation. This differs from the stated missing-offset regression; no exhaustive priority exclusion is implied.

### L09

FedPLT models partial-layer computation with explicit forward/backward cost parameters. Its ratio is configuration dependent; cite the 2026 preprint separately from the PIMRC 2025 predecessor.

### L10

The exact Gaussian minimum-norm risk formula is prior work. Our guard is its algebraic population consequence under matching assumptions; empirical ridge cross-validation is a separate heuristic.

### L11

The matching personalized shrinkage weights are prior work; their pi-weighted average has our target-estimator identity. We do not inherit a coalition-stability theorem for one shared aggregate.

### L12

FedNova supplies local-work normalization and the objective-inconsistency baseline. Partial-work recovery is an additional implementation assumption. The unconditional sequential floor was withdrawn; its new separable/linear-tilt replacements require the stated exogenous observation model.

### L13

MIFA is the relevant memory-based unavailable-device baseline. Our stored experiments support only their specified configurations and do not establish universal superiority or a common sequential lower bound.

### L15

FFA-LoRA is prior work that freezes A and trains B. Our shared gradient-SVD initialization is a variant; we claim matrix-aggregation exactness, not a universal no-accuracy-loss theorem.

### R-sequential

Assume initialization and shared F are fixed independently of client perturbations. Each client report, participation decision and local choice is measurable only in the permitted gradient-oracle transcript and exogenous randomness independent of unobserved perturbations. Under this observation model and independent block-separable random functions, E||ĝ_bt−gπb(θ_t)||²≥sum_Out π_k² E trΣ_bb(θ_tb) at every round.

### R-persistent

The missing-client term persists at each iterate to the extent that Σ_bb(θ_tb) remains positive. A positive time-uniform floor requires a positive lower bound along the trajectory. Coverage removes this term; it need not be the only way the term becomes zero.

### R-availability

Under random availability, use the expected normalized reporter weights (or expected tau_eff-weighted coefficients for the complete update); do not multiply by π again when rho already contains π. The simple fixed-point identity here assumes full participation.

### R-LM2-S1

S1: COVER-clip − FedNova-clip is +0.024991 nats; COVER-clip − unclipped FedNova is +0.021703 nats, 0/10 wins in either comparison. M4 is not met.

### R-sketch-blowup

The reach-only sketch meets M7 (−0.141831 nats,10/10 final-metric wins), but seed75 crosses the preregistered blow-up threshold before recovering; the blow-up count under that definition is 1/10.

### R-D2

D2 finds strong empirical cross-block predictability when a domain is represented in the fit and little or negative transfer for held-out domains in these three diagnostics. It does not validate the Gaussian or linear-tilt assumptions of Theorem7.1′, measure its oracle floor, or exclude other predictors. The practical coverage explanation remains empirical.

### R-D2-raw

The retained D2 summaries reproduce the displayed algebraic noise correction. Independent reconstruction of the underlying ridge predictions is unavailable because gradient/fold sufficient statistics were not retained.

### R-device

On the measured GPT-2 configurations, checkpointed full-depth steps have lower incremental peak allocated CUDA memory than top-only steps. Other devices require a configuration-specific end-to-end memory check, including sketch/setup and persistent state.

### R-rounding

Round directly from the raw aggregates: C2 REV ΔFπ=−0.139490; WP2b COVER L Fπ=1.681482; LM2 H ΔFπ versus clipped FedNova=+0.023490. Prefer six decimals in the trace and label coarser prose values approximate.

### R-prereg-LM2

LM2 criteria and platform deviations precede the corresponding retained result commits in the supplied Git history. The actual launch times are not independently authenticated. Sketch pairs70–74 use the laptop and75–79 Kaggle, with both arms of each seed on the same platform.

### R-bib-author

author={Yang, Yiyuan and Long, Guodong and Lu, Qinghua and Zhu, Liming and Jiang, Jing and Zhang, Chengqi}

### R-gating

Step-0 heterogeneity is an exploratory screening diagnostic. A deployment switch or threshold requires independent validation against cost, domain harms and instability; the current evidence supports conditional X-world gains only.

### R-design-clip

For LM2 -clip arms, first cap each reporter’s layer-block norm at twice the median norm among that layer’s reporters, preserving direction; then apply the displayed FedNova average and server momentum.

### R-sketch-platform

The reach-sketch comparison uses laptop seeds70–74 and Kaggle seeds75–79, with matched hardware within each pair. It shows COVER-clip beats its reach-sketch baseline10/10; it does not isolate a zero causal performance cost versus the all-sketch protocol.
