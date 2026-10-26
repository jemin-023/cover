# Proposed corrections — not applied

Exact replacement text for every non-CORRECT ledger item, grouped by source file. For explicit errata, this text should replace the stale body paragraph; the erratum itself already corrects the substance. Bibliography uncertainties are not allegations of error.

## 02_math/02_failure_modes.md

### A02-P1-wording (CORRECT-BUT-IMPRECISE)

Location: 02_math/02_failure_modes.md / Proposition 1, Bound and Hidden dominance

> The error is bounded by the product of factor dispersions and is at most second order in bounded local updates. Agreement is sufficient, but not necessary, for zero error. Its magnitude need not increase monotonically with local work.

### A02-T2 (CORRECT-BUT-IMPRECISE)

Location: 02_math/02_failure_modes.md / Theorem 2

> With rho_k=E[p_k I_k/sum_j p_j I_j], the first-order drift is -eta sum_k tau_k rho_k grad F_k. Its normalized weights are proportional to tau_k rho_k. Exact convergence to this surrogate is not established for a fixed local step size; it requires additional stochastic-approximation conditions.

### A02-C2a (CORRECT-BUT-IMPRECISE)

Location: 02_math/02_failure_modes.md / Corollary 2a

> Quadratic data weighting holds in the epoch-based special case tau_k proportional to n_k. The experimental step budgets are not proportional to data size, so their dominance must be calculated from the actual schedule.

### A02-C2c (CORRECT-BUT-IMPRECISE)

Location: 02_math/02_failure_modes.md / Corollary 2c

> Norm weighting can amplify clients with large local updates. Its first-order coefficient is tau_k E[I_k p_k tau_k ||grad F_k||/sum_j I_j p_j tau_j ||grad F_j||]; it is generally state-dependent and is not the earlier rho multiplied by an independent factor.

### A02-C2d (CORRECT-BUT-IMPRECISE)

Location: 02_math/02_failure_modes.md / Corollary 2d

> Top-only clients have zero direct coefficient in a lower-block FedNova average. R4 measures this allocation effect. It does not by itself prove impossibility for every server rule or convergence to a single alternative objective.

### A02-P3 (CORRECT-BUT-IMPRECISE)

Location: 02_math/02_failure_modes.md / Proposition 3

> In the full-participation first-order approximation, FedAvg weights coincide with inverse-variance weights if v_k is proportional to 1/(n_k tau_k). This is a statistical analogy, not an assumption enforced by FedAvg.

### A02-P4 (CORRECT-BUT-IMPRECISE)

Location: 02_math/02_failure_modes.md / Proposition 4

> The exact one-step removal identity holds for a nonempty remaining reporting set. Persistent heterogeneity can create participation noise; its absolute magnitude need not persist under decaying step sizes or at coincident gradients.

## 02_math/03_chorus.md

### A03-capacity (CORRECT-BUT-IMPRECISE)

Location: 02_math/03_chorus.md / section 1, gradient-SVD initialization

> A shared gradient-SVD basis gives exact matrix aggregation and a good initial rank-r projection for the sketched gradient. No general no-accuracy-loss guarantee is established; E16 is a small empirical capacity comparison.

### A03-T3.1 (CORRECT-BUT-IMPRECISE)

Location: 02_math/03_chorus.md / Theorem 3.1

> For known independent Gaussian random effects and measurement noise, the displayed estimator is the proper conditional posterior mean under a flat location prior. Under second-moment assumptions alone it is the best linear unbiased predictor with fixed weights.

### A03-C3.3 (CORRECT-BUT-IMPRECISE)

Location: 02_math/03_chorus.md / Corollary 3.3

> Holding the other inputs and tau^2>0 fixed, the displayed influence ceiling holds. It need not be strictly below one and does not guarantee robustness when a client can change the estimated hyperparameters.

### A03-C3.4 (CORRECT-BUT-IMPRECISE)

Location: 02_math/03_chorus.md / Corollary 3.4

> Under the matching random-effects model the personalized optimal linear estimates have the same shrinkage form, and their pi-weighted average is the target EB estimate. Coalition stability of personalized model-sharing does not establish coalition stability of one shared aggregate.

### A03-memory (CORRECT-BUT-IMPRECISE)

Location: 02_math/03_chorus.md / section 4

> The Joseph update is exact for the stated independent unbiased linear-noise model. In training, q times displacement is a drift-uncertainty heuristic; its calibration and cross-block error correlations require validation.

### A03-L5.1 (CORRECT-BUT-IMPRECISE)

Location: 02_math/03_chorus.md / Lemma 5.1

> In a stable scalar quadratic with fixed bias and iid gradient noise, the exact noise factor is eta h/(2-eta h), approximately eta h/2 for small eta h. Using this factor for nonlinear staleness-aware aggregation is heuristic.

### A03-DL (CORRECT-BUT-IMPRECISE)

Location: 02_math/03_chorus.md / section 6, tau-squared estimator

> The untruncated method-of-moments estimator uses the displayed DL denominator. Its precision depends on measurement noise and coordinate dependence; for equal variances and independent Gaussian coordinates its relative SD is sqrt(2/[D(K-1)])(1+v/tau^2). Positive-part clipping is biased.

## 02_math/04_guarantees.md

### A04-T1 (CORRECT-BUT-IMPRECISE)

Location: 02_math/04_guarantees.md / Theorem 1

> The ceiling is conditional on fixed positive tau^2 and the other inputs. Recovery of pi requires every v_k/tau^2 to vanish and every target client to be represented; it is not guaranteed by learning-rate decay alone.

### A04-T2 (CORRECT-BUT-IMPRECISE)

Location: 02_math/04_guarantees.md / Theorem 2

> The Gaussian conditional posterior mean is MMSE. With only the stated moments, omega is optimal among fixed linear unbiased estimators, and their excess risk is (a-omega)^T(tau^2 I+diag v)(a-omega).

### A04-T3c (CORRECT-BUT-IMPRECISE)

Location: 02_math/04_guarantees.md / Theorem 3(c)

> The mismatch bound vanishes if all target clients are represented and max_k v_k/tau^2 tends to zero. No exact vanishing claim follows from v_k->0 without controlling tau^2 and implementation floors.

### A04-T4 (CORRECT-BUT-IMPRECISE)

Location: 02_math/04_guarantees.md / Theorem 4

> The perturbation bound applies when one variance and its measurement change while the other model inputs remain fixed and tau^2>0. Stationarity alone does not make stochastic report noise vanish.

### A04-T5 (CORRECT-BUT-IMPRECISE)

Location: 02_math/04_guarantees.md / Theorem 5, convergence sketch

> Theorem 5 is a conditional convergence sketch for predictable coefficients and explicitly bounded bias, variance and local-drift errors. These conditions have not been proved for the implemented plug-in memory estimator, so no convergence theorem for that implementation is claimed.

### A04-P6 (CORRECT-BUT-IMPRECISE)

Location: 02_math/04_guarantees.md / Proposition 6

> The normalized innovation has expectation one under independent unbiased errors and calibrated variances. Departures from one diagnose model mismatch, not a specific cause such as client dishonesty.

### A04-P7 (CORRECT-BUT-IMPRECISE)

Location: 02_math/04_guarantees.md / Proposition 7

> The memoryless estimator can be computed from secure sums, including reporter counts and the required precision moments. This is not a secure-aggregation implementation of the full per-client memory algorithm.

## 02_math/06_early_departure.md

### A06-P6.2 (CORRECT-BUT-IMPRECISE)

Location: 02_math/06_early_departure.md / Proposition 6.2

> The prediction error equals the snapshot estimation error plus the integrated Hessian approximation error. The displacement-only bound applies only when the stored snapshot gradient is exact.

### A06-P6.3 (CORRECT-BUT-IMPRECISE)

Location: 02_math/06_early_departure.md / Proposition 6.3

> For fixed tau^2,P and kappa>0 with P<=tau^2, ||theta-theta_snapshot||<=sqrt(D*(tau^2-P)/kappa) is sufficient for omega_k>=pi_k/2. It is not necessary, and changing uncertainty estimates invalidate an unconditional lifetime interpretation.

### A06-6.9 (CORRECT-BUT-IMPRECISE)

Location: 02_math/06_early_departure.md / section 6.9

> Curvature and exit-summary memory worked on the favorable diagonal toy but did not retain the unique departing domain in the recorded small-net experiments. These results do not establish that such methods can work only near diagonal curvature.

## 02_math/07_coverage_floor.md

### A07-C7.1a (CORRECT-BUT-IMPRECISE)

Location: 02_math/07_coverage_floor.md / Corollary 7.1a

> Under Theorem 7.1s with exogenous allowed-gradient observations, FedNova with any server optimizer retains the conditional offset floor. At a fixed parameter the renormalized estimate has risk trΣ[sum_Out π_k²+Π_out² sum_N(π_k/Π_N)²]. Random-participation weights must be derived from the actual reporter normalization, without an extra π factor.

### A07-P7.6 (WRONG)

Location: 02_math/07_coverage_floor.md / Proposition 7.6

> At a full-participation mean-field fixed point, ∇_bFπ=Π_out∇_bF_Out. L-smoothness and a finite lower infimum give ||∇_lowFπ||²/(2L)≤Δ_low; a lower-block PL inequality additionally gives Δ_low≤||∇_lowFπ||²/(2μ). Full coverage implies stationarity, not zero global slack unless PL or another global-optimality condition holds. At fixed θ, E||∇F_Out||²=||μ||²+trΣ sum_Out π²/Π_out²; an adaptive fixed point needs a separate conditional calculation.

### A07-knownmu (WRONG)

Location: 02_math/07_coverage_floor.md / Theorem 7.1′ and Theorem 7.2, known top mean

> With known μ_t, residualization gives covariance Σ_b|t/n. If μ_t is estimated by the mean of the K observed top reports, the estimator mean_N(g_b)−A[mean_N(g_t)−mean_K(g_t)] instead has covariance Σ_b|t/n + AΣ_tt Aᵀ/K. The implemented CK risk with estimated means needs its own joint-error calculation.

### A07-T7.2 (CORRECT-BUT-IMPRECISE)

Location: 02_math/07_coverage_floor.md / Theorem 7.2

> With known top offsets, common known covariance and independent clients, A=Σ_btΣ_tt^+ is the best linear predictor. Under joint Gaussianity it is the conditional mean among all predictors. Its offset risk is sum_Out π² trΣ_b|t. Mean estimation, noisy reports and fitting A are separate sources of error.

### A07-P7.4 (WRONG)

Location: 02_math/07_coverage_floor.md / Proposition 7.4

> For n≥r+2, independent Gaussian latent predictors, independent residual noise and an independent test client, OLS risk is trΣ_e(n−1)/(n−r−1); it beats the zero predictor iff R²>r/(n−1). The interpolation-regime expected risk is infinite only when trΣ_e>0. With Σ_e=0, risk is ||B||_F²(1−n/r) for n<r and zero for n≥r. A selected centered ridge cross-validation score is a heuristic guard, not this exact population guarantee.

### A07-P7.3 (CORRECT-BUT-IMPRECISE)

Location: 02_math/07_coverage_floor.md / Proposition 7.3

> Within the stationary bias/noise proxy and equal curvature, replacing s top-only steps by c s full-depth steps improves risk iff R>[D_low v_low+(1−c)D_top v_top]/(c s D_low τ_low²). This is not a transient convergence guarantee under learning-rate decay.

### N-K6 (OVERSTATED)

Location: 02_math/07_coverage_floor.md / section 7.3 K6 paragraph; WORKLOG C27

> K6 reports held-out prediction error ratios about .20–.28 with the stated fresh guard and .13–.16 under hindsight tuning. These estimates are not measurements of the population Gaussian Schur-complement floor: offsets are empirically centered, means and maps are estimated, and selection changes risk.

### R-sequential (OVERSTATED)

Location: 02_math/07_coverage_floor.md / Theorem 7.1s

> Assume initialization and shared F are fixed independently of client perturbations. Each client report, participation decision and local choice is measurable only in the permitted gradient-oracle transcript and exogenous randomness independent of unobserved perturbations. Under this observation model and independent block-separable random functions, E||ĝ_bt−gπb(θ_t)||²≥sum_Out π_k² E trΣ_bb(θ_tb) at every round.

### R-persistent (OVERSTATED)

Location: 02_math/07_coverage_floor.md / reading after Theorem 7.1s

> The missing-client term persists at each iterate to the extent that Σ_bb(θ_tb) remains positive. A positive time-uniform floor requires a positive lower bound along the trajectory. Coverage removes this term; it need not be the only way the term becomes zero.

### R-availability (WRONG)

Location: 02_math/07_coverage_floor.md / Corollary 7.1a and Proposition 7.6

> Under random availability, use the expected normalized reporter weights (or expected tau_eff-weighted coefficients for the complete update); do not multiply by π again when rho already contains π. The simple fixed-point identity here assumes full participation.

## PROJECT_PLAN.md

### AP-cap (CORRECT-BUT-IMPRECISE)

Location: PROJECT_PLAN.md / sections 6 and 10.3

> For positive p and gamma>=1 the capped weight vector is unique. The multiplier need not be unique when gamma=1. Apply the cap to the specified reporting set; pre-capping the full population and renormalizing later is a different rule.

## SUBMISSION.md

### N-WP2 (CORRECT-BUT-IMPRECISE)

Location: SUBMISSION.md / sections 3 and 5.2–5.4; WORKLOG C39–C42,C45

> The displayed differences are COVER minus comparator. COVER improves F_pi over the listed baseline methods in S2, REV, O and L; its capped-pi variant is better in REV. H5 and H7 meet their recorded rules, while H6, H8 and H8′ do not.

### N-WP3 (CORRECT-BUT-IMPRECISE)

Location: SUBMISSION.md / section 5.5; WORKLOG C43

> On the eight tested worlds, the measured gain has Spearman correlation 0.943 with lower-layer dose over the six fixed-top-dose worlds, and 0.810 with measured lower-gradient variance across all eight worlds. The descriptive fit is G=-0.01819+51.58 tau_low^2; neither its zero crossing nor monotonic improvement is a validated deployment threshold.

### N-slack (CORRECT-BUT-IMPRECISE)

Location: SUBMISSION.md / section 5.6; WORKLOG C44

> The finite-refit training slack does not predict realized test-loss gain (deep-net Spearman −0.02381); residual ratios .38–.80 indicate only rough fixed-point alignment, not verification of the exact identity at these iterates.

### N-C3 (CORRECT-BUT-IMPRECISE)

Location: SUBMISSION.md / section 5.7; WORKLOG C46

> The simulated C3 reduced-step arm meets H9 by its mean/win-count rule, not by uniform significance. Worst-client accuracy falls about one point in S2/O. Actual GPT-2 checkpointing is measured separately; its LM2 M6 training result fails the mean/win criterion.

### N-R4 (CORRECT-BUT-IMPRECISE)

Location: SUBMISSION.md / section 3; WORKLOG C37,C45

> The participation-model coefficients are about 0.82 for naive FedAvg, 0.29 top/0.39 lower for top-only FedNova, and 0.30 in each block for COVER. They describe the modeled aggregation schedule rather than a measured scalar neural objective.

### L01 (CORRECT-BUT-IMPRECISE)

Location: SUBMISSION.md / section 7; 01_research/sweep/NOVELTY.md / EmbracingFL

> The prior work has a method-specific upper error bound. Our distinct static lower-bound formulation requires the corrected Gaussian/posterior scope and does not establish a universal sequential impossibility.

### L02 (CORRECT-BUT-IMPRECISE)

Location: SUBMISSION.md / section 7; 01_research/sweep/NOVELTY.md / LEFF

> LEFF provides a method-specific upper bound and discusses efficiency versus approximation error. We did not identify our exact stationary s-versus-s/2 proxy comparison there.

### L03 (CORRECT-BUT-IMPRECISE)

Location: SUBMISSION.md / section 7; 01_research/sweep/NOVELTY.md / InCo

> InCo mixes cross-layer gradients for heterogeneous-model federated learning. Our static missing-client-block prediction formulation differs, but no exhaustive novelty claim is made.

### L04 (CORRECT-BUT-IMPRECISE)

Location: SUBMISSION.md / section 7; 01_research/sweep/NOVELTY.md / TimelyFL

> TimelyFL already prioritizes full depth while reducing local epochs toward one. Its experiments evaluate the scheduler, but we did not identify a controlled test or theorem isolating our exact equal-budget s-versus-s/2 comparison.

### L05 (CORRECT-BUT-IMPRECISE)

Location: SUBMISSION.md / section 7; 01_research/sweep/NOVELTY.md / SA-FL

> SA-FL establishes a worst-case PAC limitation under incomplete client participation and studies server assistance; it does not state that every absent client is unpredictable in every distribution.

### L07 (CORRECT-BUT-IMPRECISE)

Location: SUBMISSION.md / section 7; 01_research/sweep/NOVELTY.md / FedRevive

> FedRevive is relevant prior work on data-free distillation of stale updates. Its mechanism overlaps with function-space memory, but exact equivalence to our departure experiment is not established.

### L08 (CORRECT-BUT-IMPRECISE)

Location: SUBMISSION.md / section 7; 01_research/sweep/NOVELTY.md / DepthFL

> DepthFL (Kim, Yu, Kim and Moon, ICLR 2023) uses depthwise model scaling and self-distillation. This differs from the stated missing-offset regression; no exhaustive priority exclusion is implied.

### L09 (CORRECT-BUT-IMPRECISE)

Location: SUBMISSION.md / section 7; 01_research/sweep/NOVELTY.md / FedPLT

> FedPLT models partial-layer computation with explicit forward/backward cost parameters. Its ratio is configuration dependent; cite the 2026 preprint separately from the PIMRC 2025 predecessor.

### L10 (CORRECT-BUT-IMPRECISE)

Location: SUBMISSION.md / section 7; 01_research/sweep/NOVELTY.md / Belkin–Hsu–Xu

> The exact Gaussian minimum-norm risk formula is prior work. Our guard is its algebraic population consequence under matching assumptions; empirical ridge cross-validation is a separate heuristic.

### L11 (CORRECT-BUT-IMPRECISE)

Location: SUBMISSION.md / section 7; 01_research/sweep/NOVELTY.md / Donahue–Kleinberg

> The matching personalized shrinkage weights are prior work; their pi-weighted average has our target-estimator identity. We do not inherit a coalition-stability theorem for one shared aggregate.

### L12 (CORRECT-BUT-IMPRECISE)

Location: SUBMISSION.md / section 7; 01_research/sweep/NOVELTY.md / FedNova

> FedNova supplies local-work normalization and the objective-inconsistency baseline. Partial-work recovery is an additional implementation assumption. The unconditional sequential floor was withdrawn; its new separable/linear-tilt replacements require the stated exogenous observation model.

### L13 (CORRECT-BUT-IMPRECISE)

Location: SUBMISSION.md / section 7; 01_research/sweep/NOVELTY.md / MIFA

> MIFA is the relevant memory-based unavailable-device baseline. Our stored experiments support only their specified configurations and do not establish universal superiority or a common sequential lower bound.

### L15 (CORRECT-BUT-IMPRECISE)

Location: SUBMISSION.md / section 7; 01_research/sweep/NOVELTY.md / FFA-LoRA

> FFA-LoRA is prior work that freezes A and trains B. Our shared gradient-SVD initialization is a variant; we claim matrix-aggregation exactness, not a universal no-accuracy-loss theorem.

### R-LM2-S1 (WRONG)

Location: SUBMISSION.md / §5.10 S1 row; WORKLOG LM2 M4 row

> S1: COVER-clip − FedNova-clip is +0.024991 nats; COVER-clip − unclipped FedNova is +0.021703 nats, 0/10 wins in either comparison. M4 is not met.

### R-sketch-blowup (WRONG)

Location: SUBMISSION.md / §5.10 secondary table; WORKLOG M7 discussion

> The reach-only sketch meets M7 (−0.141831 nats,10/10 final-metric wins), but seed75 crosses the preregistered blow-up threshold before recovering; the blow-up count under that definition is 1/10.

### R-D2 (OVERSTATED)

Location: SUBMISSION.md / §5.11; README; math07 §7.6

> D2 finds strong empirical cross-block predictability when a domain is represented in the fit and little or negative transfer for held-out domains in these three diagnostics. It does not validate the Gaussian or linear-tilt assumptions of Theorem7.1′, measure its oracle floor, or exclude other predictors. The practical coverage explanation remains empirical.

### R-device (OVERSTATED)

Location: SUBMISSION.md / §5.9; math07 §7.5

> On the measured GPT-2 configurations, checkpointed full-depth steps have lower incremental peak allocated CUDA memory than top-only steps. Other devices require a configuration-specific end-to-end memory check, including sketch/setup and persistent state.

### R-rounding (CORRECT-BUT-IMPRECISE)

Location: SUBMISSION.md / §5.1 REV; §5.3 COVER L; §5.10 H

> Round directly from the raw aggregates: C2 REV ΔFπ=−0.139490; WP2b COVER L Fπ=1.681482; LM2 H ΔFπ versus clipped FedNova=+0.023490. Prefer six decimals in the trace and label coarser prose values approximate.

### R-gating (UNSUPPORTED)

Location: SUBMISSION.md / §1 and §5.10; README recommendation

> Step-0 heterogeneity is an exploratory screening diagnostic. A deployment switch or threshold requires independent validation against cost, domain harms and instability; the current evidence supports conditional X-world gains only.

### R-design-clip (CORRECT-BUT-IMPRECISE)

Location: SUBMISSION.md / §2 method diagram

> For LM2 -clip arms, first cap each reporter’s layer-block norm at twice the median norm among that layer’s reporters, preserving direction; then apply the displayed FedNova average and server momentum.

### R-sketch-platform (CORRECT-BUT-IMPRECISE)

Location: SUBMISSION.md / §5.10 platform paragraph and “honest sketch costs nothing”

> The reach-sketch comparison uses laptop seeds70–74 and Kaggle seeds75–79, with matched hardware within each pair. It shows COVER-clip beats its reach-sketch baseline10/10; it does not isolate a zero causal performance cost versus the all-sketch protocol.

## WORKLOG.md

### N-LM1 (CORRECT-BUT-IMPRECISE)

Location: WORKLOG.md / C47–C49 and LM1 result

> LM1 X meets G1–G3 by the mean/win-count rule: mean−0.037081 nats, sample SD0.174652,9/10 wins, paired t p=.518826, and a bootstrap interval spanning zero. Weak CE improves0.229395 while strong/worst domains worsen. H/S1 both lose on all ten seeds and fail harmlessness; these evaluation records are now complete.

### N-E1E16 (UNVERIFIABLE)

Location: WORKLOG.md / E1–E16 and scoreboard C4–C21

> Historical E2–E16 results are retained mainly as rounded summaries. Their displayed values can be traced where a text artifact exists, but their per-seed means, dispersions and win counts cannot all be independently recomputed from the archived files. E2–E4 numerical diagnostics are not separately archived.

### N-E17E19 (CORRECT-BUT-IMPRECISE)

Location: WORKLOG.md / E17–E19 and C17,C20–C22,C30

> E17–E19 compare the specified configurations on seeds 0–9. They support the reported failure of CHORUS to consistently outperform tuned FedNova with server momentum. Earlier comparisons against plain-server baselines are exploratory and must not be presented as best-baseline evidence.

### N-C1 (CORRECT-BUT-IMPRECISE)

Location: WORKLOG.md / C1 and C28,C29

> C1 did not meet its recorded WIN criterion because L had7/10 loss wins. Its unguarded borrowing arm had a worst-client benefit in some worlds with target-loss costs and REV harm; this remains a trade-off, not a universal improvement.

### N-K13 (CORRECT-BUT-IMPRECISE)

Location: WORKLOG.md / C38 and WP6/K13

> K13 did not find a pooling improvement over the best recorded SGD FedNova+EMA toy cell. This is an exploratory negative result from the retained aggregate table, not a proof that optimizer-invariant pooling can never help.

### N-Knegative (CORRECT-BUT-IMPRECISE)

Location: WORKLOG.md / C31 and K1/K2/K10

> The tested IPW, DR and OFS configurations did not deliver a consistent benefit without trade-offs on the recorded pilot worlds. These exploratory negatives do not prove that every alternative aggregator must fail.

### P-prereg (UNVERIFIABLE)

Location: WORKLOG.md / PRE-REGISTRATION entries and D1

> The snapshot contains recorded pre-run protocols whose historical timing is not independently authenticated. C1 missed its L criterion; D1 is a post-hoc diagnostic. C2 is a fresh-seed replication. WP3 and slack reuse seed identifiers and should not be described as entirely fresh confirmations.

## 03_design/algorithm_spec.md

### D-cost (CORRECT-BUT-IMPRECISE)

Location: 03_design/algorithm_spec.md / section 5; SUBMISSION.md / Appendix A

> At batch 8×128 on the measured T4 setup, the dominant-operation FLOP counter gives top/full=.699915. The .703546 allocation is about .52% above equality before crash rounding. Actual total work also depends on completed steps, sketch overhead and diagnostics. The small-net comparison uses an analytic cost budget.

### D-ckpt (CORRECT-BUT-IMPRECISE)

Location: 03_design/algorithm_spec.md / section 5; SUBMISSION.md / sections 1,5.7,8

> C3 validates the simulated .343-step allocator, not a checkpoint engine. On the measured GPT-2 configuration, real checkpointing has top/ckpt FLOPs .520569 and a lower measured peak; LM2 M6 nevertheless fails its mean/win criterion with three blow-ups.

### D-memory (CORRECT-BUT-IMPRECISE)

Location: 03_design/algorithm_spec.md / section 5; SUBMISSION.md / section 8 item4

> Measured peak allocated CUDA memory above the resident baseline is approximately 797 MiB top-only, 1518 MiB full-depth and 742 MiB checkpointed at batch 8×128, T4 fp16. This includes temporary tensors and gradients and is configuration-specific.

### D-server (CORRECT-BUT-IMPRECISE)

Location: 03_design/algorithm_spec.md / section 5 overhead table

> Core aggregation and momentum require linear work in received parameters and O(sum_b D_b) state. Optional memory/borrowing adds O(K sum_b D_b) storage and the stated implementation-dependent solves/products. The initial gradient sketch is an additional nonzero compute, communication and memory cost.

## 01_research/G_tooling_flower_peft.md

### D-api (CORRECT-BUT-IMPRECISE)

Location: 01_research/G_tooling_flower_peft.md / Flower and PEFT notes; SUBMISSION.md / Appendix A

> This is a proposed Flower Message-API mapping. Numeric layer IDs fit MetricRecord; string names require configuration metadata. Pin Flower/PEFT versions and run an equivalence test before claiming deployed integration.

## code/results/lm/separability.jsonl; SUBMISSION.md

### R-D2-raw (UNVERIFIABLE)

Location: code/results/lm/separability.jsonl; SUBMISSION.md / §5.11

> The retained D2 summaries reproduce the displayed algebraic noise correction. Independent reconstruction of the underlying ridge predictions is unavailable because gradient/fold sufficient statistics were not retained.

## WORKLOG LM2 preregistration; Git history

### R-prereg-LM2 (CORRECT-BUT-IMPRECISE)

Location: WORKLOG LM2 preregistration; Git history

> LM2 criteria and platform deviations precede the corresponding retained result commits in the supplied Git history. The actual launch times are not independently authenticated. Sketch pairs70–74 use the laptop and75–79 Kaggle, with both arms of each seed on the same platform.

## 01_research/references.bib

### R-bib-author (WRONG)

Location: 01_research/references.bib / yang2025fedlorasurvey; bib_verification.md

> author={Yang, Yiyuan and Long, Guodong and Lu, Qinghua and Zhu, Liming and Jiang, Jing and Zhang, Chengqi}

## Bibliography entries not independently confirmed

- **wang2024flora (UNVERIFIABLE):** [wang2024flora] Bibliographic metadata pending verification against the publisher or primary manuscript; do not treat this entry as independently verified.
- **bian2025lorafair (UNVERIFIABLE):** [bian2025lorafair] Bibliographic metadata pending verification against the publisher or primary manuscript; do not treat this entry as independently verified.
- **guo2025fedsalora (UNVERIFIABLE):** [guo2025fedsalora] Bibliographic metadata pending verification against the publisher or primary manuscript; do not treat this entry as independently verified.
- **chen2025rolora (UNVERIFIABLE):** [chen2025rolora] Bibliographic metadata pending verification against the publisher or primary manuscript; do not treat this entry as independently verified.
- **singhal2025fedsb (UNVERIFIABLE):** [singhal2025fedsb] Bibliographic metadata pending verification against the publisher or primary manuscript; do not treat this entry as independently verified.
- **huang2026sfedlora (UNVERIFIABLE):** [huang2026sfedlora] Bibliographic metadata pending verification against the publisher or primary manuscript; do not treat this entry as independently verified.
- **jeon2026fedpalora (UNVERIFIABLE):** [jeon2026fedpalora] Bibliographic metadata pending verification against the publisher or primary manuscript; do not treat this entry as independently verified.
- **zhang2026fedplora (UNVERIFIABLE):** [zhang2026fedplora] Bibliographic metadata pending verification against the publisher or primary manuscript; do not treat this entry as independently verified.
- **bai2024flexlora (UNVERIFIABLE):** [bai2024flexlora] Bibliographic metadata pending verification against the publisher or primary manuscript; do not treat this entry as independently verified.
- **babakniya2023slora (UNVERIFIABLE):** [babakniya2023slora] Bibliographic metadata pending verification against the publisher or primary manuscript; do not treat this entry as independently verified.
- **yang2025fedlorasurvey (WRONG):** author={Yang, Yiyuan and Long, Guodong and Lu, Qinghua and Zhu, Liming and Jiang, Jing and Zhang, Chengqi}
- **hu2022lora (UNVERIFIABLE):** [hu2022lora] Bibliographic metadata pending verification against the publisher or primary manuscript; do not treat this entry as independently verified.
- **kalajdzievski2023rslora (UNVERIFIABLE):** [kalajdzievski2023rslora] Bibliographic metadata pending verification against the publisher or primary manuscript; do not treat this entry as independently verified.
- **hayou2024loraplus (UNVERIFIABLE):** [hayou2024loraplus] Bibliographic metadata pending verification against the publisher or primary manuscript; do not treat this entry as independently verified.
- **liu2024dora (UNVERIFIABLE):** [liu2024dora] Bibliographic metadata pending verification against the publisher or primary manuscript; do not treat this entry as independently verified.
- **zhang2023adalora (UNVERIFIABLE):** [zhang2023adalora] Bibliographic metadata pending verification against the publisher or primary manuscript; do not treat this entry as independently verified.
- **meng2024pissa (UNVERIFIABLE):** [meng2024pissa] Bibliographic metadata pending verification against the publisher or primary manuscript; do not treat this entry as independently verified.
- **kopiczko2024vera (UNVERIFIABLE):** [kopiczko2024vera] Bibliographic metadata pending verification against the publisher or primary manuscript; do not treat this entry as independently verified.
- **balazy2025loraxs (UNVERIFIABLE):** [balazy2025loraxs] Bibliographic metadata pending verification against the publisher or primary manuscript; do not treat this entry as independently verified.
- **diao2021heterofl (UNVERIFIABLE):** [diao2021heterofl] Bibliographic metadata pending verification against the publisher or primary manuscript; do not treat this entry as independently verified.
- **horvath2021fjord (UNVERIFIABLE):** [horvath2021fjord] Bibliographic metadata pending verification against the publisher or primary manuscript; do not treat this entry as independently verified.
- **su2024fedra (UNVERIFIABLE):** [su2024fedra] Bibliographic metadata pending verification against the publisher or primary manuscript; do not treat this entry as independently verified.
- **malladi2023mezo (UNVERIFIABLE):** [malladi2023mezo] Bibliographic metadata pending verification against the publisher or primary manuscript; do not treat this entry as independently verified.
- **qin2024fedkseed (UNVERIFIABLE):** [qin2024fedkseed] Bibliographic metadata pending verification against the publisher or primary manuscript; do not treat this entry as independently verified.
- **xu2024fwdllm (UNVERIFIABLE):** [xu2024fwdllm] Bibliographic metadata pending verification against the publisher or primary manuscript; do not treat this entry as independently verified.
- **panchal2024spry (UNVERIFIABLE):** [panchal2024spry] Bibliographic metadata pending verification against the publisher or primary manuscript; do not treat this entry as independently verified.
- **mcmahan2017fedavg (UNVERIFIABLE):** [mcmahan2017fedavg] Bibliographic metadata pending verification against the publisher or primary manuscript; do not treat this entry as independently verified.
- **li2020fedprox (UNVERIFIABLE):** [li2020fedprox] Bibliographic metadata pending verification against the publisher or primary manuscript; do not treat this entry as independently verified.
- **karimireddy2020scaffold (UNVERIFIABLE):** [karimireddy2020scaffold] Bibliographic metadata pending verification against the publisher or primary manuscript; do not treat this entry as independently verified.
- **wang2024fedau (UNVERIFIABLE):** [wang2024fedau] Bibliographic metadata pending verification against the publisher or primary manuscript; do not treat this entry as independently verified.
- **nguyen2022fedbuff (UNVERIFIABLE):** [nguyen2022fedbuff] Bibliographic metadata pending verification against the publisher or primary manuscript; do not treat this entry as independently verified.
- **reddi2021adaptive (UNVERIFIABLE):** [reddi2021adaptive] Bibliographic metadata pending verification against the publisher or primary manuscript; do not treat this entry as independently verified.
- **jhunjhunwala2023fedexp (UNVERIFIABLE):** [jhunjhunwala2023fedexp] Bibliographic metadata pending verification against the publisher or primary manuscript; do not treat this entry as independently verified.
- **shen2025fedeve (UNVERIFIABLE):** [shen2025fedeve] Bibliographic metadata pending verification against the publisher or primary manuscript; do not treat this entry as independently verified.
- **li2020qffl (UNVERIFIABLE):** [li2020qffl] Bibliographic metadata pending verification against the publisher or primary manuscript; do not treat this entry as independently verified.
- **mohri2019afl (UNVERIFIABLE):** [mohri2019afl] Bibliographic metadata pending verification against the publisher or primary manuscript; do not treat this entry as independently verified.
- **li2021term (UNVERIFIABLE):** [li2021term] Bibliographic metadata pending verification against the publisher or primary manuscript; do not treat this entry as independently verified.
- **hu2022fedmgda (UNVERIFIABLE):** [hu2022fedmgda] Bibliographic metadata pending verification against the publisher or primary manuscript; do not treat this entry as independently verified.
- **zhang2023propfair (UNVERIFIABLE):** [zhang2023propfair] Bibliographic metadata pending verification against the publisher or primary manuscript; do not treat this entry as independently verified.
- **zhao2023aggregation (UNVERIFIABLE):** [zhao2023aggregation] Bibliographic metadata pending verification against the publisher or primary manuscript; do not treat this entry as independently verified.
- **donahue2021optimality (UNVERIFIABLE):** [donahue2021optimality] Bibliographic metadata pending verification against the publisher or primary manuscript; do not treat this entry as independently verified.
- **yin2018byzantine (UNVERIFIABLE):** [yin2018byzantine] Bibliographic metadata pending verification against the publisher or primary manuscript; do not treat this entry as independently verified.
- **blanchard2017krum (UNVERIFIABLE):** [blanchard2017krum] Bibliographic metadata pending verification against the publisher or primary manuscript; do not treat this entry as independently verified.
- **pillutla2022rfa (UNVERIFIABLE):** [pillutla2022rfa] Bibliographic metadata pending verification against the publisher or primary manuscript; do not treat this entry as independently verified.
- **karimireddy2021cclip (UNVERIFIABLE):** [karimireddy2021cclip] Bibliographic metadata pending verification against the publisher or primary manuscript; do not treat this entry as independently verified.
- **dersimonian1986 (UNVERIFIABLE):** [dersimonian1986] Bibliographic metadata pending verification against the publisher or primary manuscript; do not treat this entry as independently verified.
- **james1961 (UNVERIFIABLE):** [james1961] Bibliographic metadata pending verification against the publisher or primary manuscript; do not treat this entry as independently verified.
- **efron1973 (UNVERIFIABLE):** [efron1973] Bibliographic metadata pending verification against the publisher or primary manuscript; do not treat this entry as independently verified.
- **feldman2012mta (UNVERIFIABLE):** [feldman2012mta] Bibliographic metadata pending verification against the publisher or primary manuscript; do not treat this entry as independently verified.
- **kalman1960 (UNVERIFIABLE):** [kalman1960] Bibliographic metadata pending verification against the publisher or primary manuscript; do not treat this entry as independently verified.
- **mehra1970 (UNVERIFIABLE):** [mehra1970] Bibliographic metadata pending verification against the publisher or primary manuscript; do not treat this entry as independently verified.
- **alshedivat2021fedpa (UNVERIFIABLE):** [alshedivat2021fedpa] Bibliographic metadata pending verification against the publisher or primary manuscript; do not treat this entry as independently verified.
- **kim2025fedhb (UNVERIFIABLE):** [kim2025fedhb] Bibliographic metadata pending verification against the publisher or primary manuscript; do not treat this entry as independently verified.
- **beutel2020flower (UNVERIFIABLE):** [beutel2020flower] Bibliographic metadata pending verification against the publisher or primary manuscript; do not treat this entry as independently verified.
- **ye2024openfedllm (UNVERIFIABLE):** [ye2024openfedllm] Bibliographic metadata pending verification against the publisher or primary manuscript; do not treat this entry as independently verified.
- **kuang2024fsllm (CORRECT-BUT-IMPRECISE):** Full preprint title verified; publisher venue confirmation remains pending in this audit.
