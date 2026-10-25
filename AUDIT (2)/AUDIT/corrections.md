# Proposed corrections — not applied

These replacements are scoped by claim ID and section. They are proposed wording, not edits to source files. For unresolved evidence, the replacement explicitly preserves uncertainty. Numerical-line and bibliography appendices add item-specific corrections for their separate inventories.

## 02_math/02_failure_modes.md

### A02-P1-wording — 02_math/02_failure_modes.md / Proposition 1, Bound and Hidden dominance

The error is bounded by the product of factor dispersions and is at most second order in bounded local updates. Agreement is sufficient, but not necessary, for zero error. Its magnitude need not increase monotonically with local work.

### A02-T2 — 02_math/02_failure_modes.md / Theorem 2

With rho_k=E[p_k I_k/sum_j p_j I_j], the first-order drift is -eta sum_k tau_k rho_k grad F_k. Its normalized weights are proportional to tau_k rho_k. Exact convergence to this surrogate is not established for a fixed local step size; it requires additional stochastic-approximation conditions.

### A02-C2a — 02_math/02_failure_modes.md / Corollary 2a

Quadratic data weighting holds in the epoch-based special case tau_k proportional to n_k. The experimental step budgets are not proportional to data size, so their dominance must be calculated from the actual schedule.

### A02-C2c — 02_math/02_failure_modes.md / Corollary 2c

Norm weighting can amplify clients with large local updates. Its first-order coefficient is tau_k E[I_k p_k tau_k ||grad F_k||/sum_j I_j p_j tau_j ||grad F_j||]; it is generally state-dependent and is not the earlier rho multiplied by an independent factor.

### A02-C2d — 02_math/02_failure_modes.md / Corollary 2d

Top-only clients have zero direct coefficient in a lower-block FedNova average. R4 measures this allocation effect. It does not by itself prove impossibility for every server rule or convergence to a single alternative objective.

### A02-P3 — 02_math/02_failure_modes.md / Proposition 3

In the full-participation first-order approximation, FedAvg weights coincide with inverse-variance weights if v_k is proportional to 1/(n_k tau_k). This is a statistical analogy, not an assumption enforced by FedAvg.

### A02-P4 — 02_math/02_failure_modes.md / Proposition 4

The exact one-step removal identity holds for a nonempty remaining reporting set. Persistent heterogeneity can create participation noise; its absolute magnitude need not persist under decaying step sizes or at coincident gradients.

## 02_math/03_chorus.md

### A03-capacity — 02_math/03_chorus.md / section 1, gradient-SVD initialization

A shared gradient-SVD basis gives exact matrix aggregation and a good initial rank-r projection for the sketched gradient. No general no-accuracy-loss guarantee is established; E16 is a small empirical capacity comparison.

### A03-T3.1 — 02_math/03_chorus.md / Theorem 3.1

For known independent Gaussian random effects and measurement noise, the displayed estimator is the proper conditional posterior mean under a flat location prior. Under second-moment assumptions alone it is the best linear unbiased predictor with fixed weights.

### A03-C3.3 — 02_math/03_chorus.md / Corollary 3.3

Holding the other inputs and tau^2>0 fixed, the displayed influence ceiling holds. It need not be strictly below one and does not guarantee robustness when a client can change the estimated hyperparameters.

### A03-C3.4 — 02_math/03_chorus.md / Corollary 3.4

Under the matching random-effects model the personalized optimal linear estimates have the same shrinkage form, and their pi-weighted average is the target EB estimate. Coalition stability of personalized model-sharing does not establish coalition stability of one shared aggregate.

### A03-memory — 02_math/03_chorus.md / section 4

The Joseph update is exact for the stated independent unbiased linear-noise model. In training, q times displacement is a drift-uncertainty heuristic; its calibration and cross-block error correlations require validation.

### A03-L5.1 — 02_math/03_chorus.md / Lemma 5.1

In a stable scalar quadratic with fixed bias and iid gradient noise, the exact noise factor is eta h/(2-eta h), approximately eta h/2 for small eta h. Using this factor for nonlinear staleness-aware aggregation is heuristic.

### A03-DL — 02_math/03_chorus.md / section 6, tau-squared estimator

The untruncated method-of-moments estimator uses the displayed DL denominator. Its precision depends on measurement noise and coordinate dependence; for equal variances and independent Gaussian coordinates its relative SD is sqrt(2/[D(K-1)])(1+v/tau^2). Positive-part clipping is biased.

## 02_math/04_guarantees.md

### A04-T1 — 02_math/04_guarantees.md / Theorem 1

The ceiling is conditional on fixed positive tau^2 and the other inputs. Recovery of pi requires every v_k/tau^2 to vanish and every target client to be represented; it is not guaranteed by learning-rate decay alone.

### A04-T2 — 02_math/04_guarantees.md / Theorem 2

The Gaussian conditional posterior mean is MMSE. With only the stated moments, omega is optimal among fixed linear unbiased estimators, and their excess risk is (a-omega)^T(tau^2 I+diag v)(a-omega).

### A04-T3c — 02_math/04_guarantees.md / Theorem 3(c)

The mismatch bound vanishes if all target clients are represented and max_k v_k/tau^2 tends to zero. No exact vanishing claim follows from v_k->0 without controlling tau^2 and implementation floors.

### A04-T4 — 02_math/04_guarantees.md / Theorem 4

The perturbation bound applies when one variance and its measurement change while the other model inputs remain fixed and tau^2>0. Stationarity alone does not make stochastic report noise vanish.

### A04-T5 — 02_math/04_guarantees.md / Theorem 5, convergence sketch

Theorem 5 is a conditional convergence sketch for predictable coefficients and explicitly bounded bias, variance and local-drift errors. These conditions have not been proved for the implemented plug-in memory estimator, so no convergence theorem for that implementation is claimed.

### A04-P6 — 02_math/04_guarantees.md / Proposition 6

The normalized innovation has expectation one under independent unbiased errors and calibrated variances. Departures from one diagnose model mismatch, not a specific cause such as client dishonesty.

### A04-P7 — 02_math/04_guarantees.md / Proposition 7

The memoryless estimator can be computed from secure sums, including reporter counts and the required precision moments. This is not a secure-aggregation implementation of the full per-client memory algorithm.

## 02_math/06_early_departure.md

### A06-P6.2 — 02_math/06_early_departure.md / Proposition 6.2

The prediction error equals the snapshot estimation error plus the integrated Hessian approximation error. The displacement-only bound applies only when the stored snapshot gradient is exact.

### A06-P6.3 — 02_math/06_early_departure.md / Proposition 6.3

For fixed tau^2,P and kappa>0 with P<=tau^2, ||theta-theta_snapshot||<=sqrt(D*(tau^2-P)/kappa) is sufficient for omega_k>=pi_k/2. It is not necessary, and changing uncertainty estimates invalidate an unconditional lifetime interpretation.

### A06-6.9 — 02_math/06_early_departure.md / section 6.9

Curvature and exit-summary memory worked on the favorable diagonal toy but did not retain the unique departing domain in the recorded small-net experiments. These results do not establish that such methods can work only near diagonal curvature.

## 02_math/07_coverage_floor.md

### A07-T7.1 — 02_math/07_coverage_floor.md / Theorem 7.1

At a fixed parameter and fixed coverage set, with iid Gaussian offsets of known common covariance Sigma and a flat location prior interpreted through its proper conditional posterior, the minimum posterior squared-error risk is tr(Sigma)[sum_Out pi_k^2+Pi_out^2/n]. It is attained by sum_N pi_k x_k+Pi_out xbar_N. Under second-moment assumptions only, this is a best-linear-unbiased risk statement; it is not a pointwise lower bound for every estimator.

### A07-C7.1a — 02_math/07_coverage_floor.md / Corollary 7.1a

The fixed-parameter theorem does not extend automatically to adaptive training histories. No universal T-independent floor for FedNova, momentum or Adam is established here. Such a result requires an explicit sequential information model that rules out information conveyed through the shared trajectory.

### A07-P7.6 — 02_math/07_coverage_floor.md / Proposition 7.6

At a point where the pi-normalized covered-client lower gradient is zero, the partition identity reduces as stated. The smoothness lower bound and restricted-PL upper bound apply to the lower-only objective. Availability-biased iterates and finite refits do not establish those hypotheses or a loss floor for the actual training process.

### A07-T7.1prime — 02_math/07_coverage_floor.md / Theorem 7.1′

In the static jointly Gaussian oracle model, the all-observations residual floor is sum_Out pi_k^2 tr(Sigma_bb-Sigma_bO_k Sigma_O_kO_k^+ Sigma_O_kb), where O_k contains every coordinate observed for missing client k. The top-only expression applies only when those clients reveal top coordinates alone. No sequential all-rules impossibility follows.

### A07-knownmu — 02_math/07_coverage_floor.md / Theorem 7.1′ and Theorem 7.2, known top mean

When mu_t is known and paired observations are available, estimating mu_b after residualizing on the top block uses covariance Sigma_b|t/n. The original Sigma_bb/n mean penalty is not generally unchanged.

### A07-T7.2 — 02_math/07_coverage_floor.md / Theorem 7.2

For known centered offsets and covariance, the Schur-complement map is optimal among linear predictors and among all predictors in the Gaussian model. It attains the oracle missing-offset residual risk; mean and covariance estimation contribute additional error.

### A07-P7.4 — 02_math/07_coverage_floor.md / Proposition 7.4

For iid whitened Gaussian rank-r predictors, true centered offsets, independent additive residuals and held-out clients, unregularized least squares with n>=r+2 has risk (1-R^2)(n-1)/(n-r-1) times total response variance. The population threshold is R^2>r/(n-1). The implemented ridge cross-validation guard is a heuristic related to, but not equal to, this result; the interpolation divergence requires positive residual noise.

### A07-P7.3 — 02_math/07_coverage_floor.md / Proposition 7.3

The crossover is exact for the stated stationary bias–variance proxy with a 2:1 step-cost ratio. For c=ctop/cfull use [Dlow*vlow+(1-c)Dtop*vtop]/[c*s*Dlow*tau_low^2]. It does not by itself predict nonlinear training gains or establish equal measured FLOPs.

### A07-P7.5-interpretation — 02_math/07_coverage_floor.md / Proposition 7.5, fixed effective step

At fixed effective step alpha_eff=alpha/(1-beta), momentum increases the exact horizon from 2/(alpha_eff h)-1 toward 2/(alpha_eff h), by less than one for 0<=beta<1. It leaves the leading small-step term unchanged; it does not provide an arbitrarily long horizon at a fixed effective step.

### N-K6 — 02_math/07_coverage_floor.md / section 7.3 K6 paragraph; WORKLOG C27

K6 is an exploratory prediction diagnostic. Centered-offset identity makes its ridge-best in-sample rows vacuous as transfer evidence. The fresh-test ridge-new errors are approximately0.209,0.198 and 0.283 at checkpoints0,50 and 200; oracle-selected ridge-new-best is reported separately. These errors are not direct estimates of a universally removable covariance floor.

## PROJECT_PLAN.md

### AP-cap — PROJECT_PLAN.md / sections 6 and 10.3

For positive p and gamma>=1 the capped weight vector is unique. The multiplier need not be unique when gamma=1. Apply the cap to the specified reporting set; pre-capping the full population and renormalizing later is a different rule.

## SUBMISSION.md

### N-WP2 — SUBMISSION.md / sections 3 and 5.2–5.4; WORKLOG C39–C42,C45

The displayed differences are COVER minus comparator. COVER improves F_pi over the listed baseline methods in S2, REV, O and L; its capped-pi variant is better in REV. H5 and H7 meet their recorded rules, while H6, H8 and H8′ do not.

### N-gap — SUBMISSION.md / section 3, data-rich accuracy gap

The accuracy gaps are approximately 0.20 for top-only FedNova (0.503 versus 0.306), 0.20 for COVER (0.522 versus 0.320), and 0.34 for naive FedAvg (0.619 versus 0.282).

### N-WP3 — SUBMISSION.md / section 5.5; WORKLOG C43

On the eight tested worlds, the measured gain has Spearman correlation 0.943 with lower-layer dose over the six fixed-top-dose worlds, and 0.810 with measured lower-gradient variance across all eight worlds. The descriptive fit is G=-0.01819+51.58 tau_low^2; neither its zero crossing nor monotonic improvement is a validated deployment threshold.

### N-WP3-client — SUBMISSION.md / section 5.5, unique weak device sentence

Worst-client accuracy improves by about 0.08–1.8 points across the eight worlds. This is not equivalent to improvement of fixed client 4 in every world; client 4 decreases in the IID world.

### N-slack — SUBMISSION.md / section 5.6; WORKLOG C44

The measured gradients are directionally aligned (cosine 0.66–0.92), but relative residuals of approximately 0.38–0.80 do not establish the stationary identity closely. Finite lower-block refitting finds greater reducible training loss after top-only training; its difference does not predict the deep-net test gain (Spearman -0.024).

### N-C3 — SUBMISSION.md / section 5.7; WORKLOG C46

The simulated reduced-step arm meets H9: mean F_pi decreases with 8–9/10 wins in each heterogeneous world. This label follows the mean/win-count rule, not uniform statistical significance. Worst-client accuracy falls by about one point in S2/O. Actual checkpointing feasibility is unmeasured.

### N-R4 — SUBMISSION.md / section 3; WORKLOG C37,C45

The participation-model coefficients are about 0.82 for naive FedAvg, 0.29 top/0.39 lower for top-only FedNova, and 0.30 in each block for COVER. They describe the modeled aggregation schedule rather than a measured scalar neural objective.

### N-stale — SUBMISSION.md / sections 5.6, 6 item18, 8 item1, Appendix A; README.md / no-large-model statements

The repository includes a 10-seed GPT-2 small cross-domain evaluation and initial heterogeneity measurements. The X mean result is fragile, and no stored H/S1 confirmatory training, checkpointed-device validation or Flower deployment run is established by these artifacts.

### L01 — SUBMISSION.md / section 7; 01_research/sweep/NOVELTY.md / EmbracingFL

The prior work has a method-specific upper error bound. Our distinct static lower-bound formulation requires the corrected Gaussian/posterior scope and does not establish a universal sequential impossibility.

### L02 — SUBMISSION.md / section 7; 01_research/sweep/NOVELTY.md / LEFF

LEFF provides a method-specific upper bound and discusses efficiency versus approximation error. We did not identify our exact stationary s-versus-s/2 proxy comparison there.

### L03 — SUBMISSION.md / section 7; 01_research/sweep/NOVELTY.md / InCo

InCo mixes cross-layer gradients for heterogeneous-model federated learning. Our static missing-client-block prediction formulation differs, but no exhaustive novelty claim is made.

### L04 — SUBMISSION.md / section 7; 01_research/sweep/NOVELTY.md / TimelyFL

TimelyFL already prioritizes full depth while reducing local epochs toward one. Its experiments evaluate the scheduler, but we did not identify a controlled test or theorem isolating our exact equal-budget s-versus-s/2 comparison.

### L05 — SUBMISSION.md / section 7; 01_research/sweep/NOVELTY.md / SA-FL

SA-FL establishes a worst-case PAC limitation under incomplete client participation and studies server assistance; it does not state that every absent client is unpredictable in every distribution.

### L07 — SUBMISSION.md / section 7; 01_research/sweep/NOVELTY.md / FedRevive

FedRevive is relevant prior work on data-free distillation of stale updates. Its mechanism overlaps with function-space memory, but exact equivalence to our departure experiment is not established.

### L08 — SUBMISSION.md / section 7; 01_research/sweep/NOVELTY.md / DepthFL

DepthFL is related depth-heterogeneous federated learning with distillation. Final venue/version verification remains pending; this citation does not establish a missing-block Bayes lower bound.

### L09 — SUBMISSION.md / section 7; 01_research/sweep/NOVELTY.md / FedPLT

FedPLT models partial-layer computation with explicit forward/backward cost parameters. Its ratio is configuration dependent; cite the 2026 preprint separately from the PIMRC 2025 predecessor.

### L10 — SUBMISSION.md / section 7; 01_research/sweep/NOVELTY.md / Belkin–Hsu–Xu

The exact Gaussian minimum-norm risk formula is prior work. Our guard is its algebraic population consequence under matching assumptions; empirical ridge cross-validation is a separate heuristic.

### L11 — SUBMISSION.md / section 7; 01_research/sweep/NOVELTY.md / Donahue–Kleinberg

The matching personalized shrinkage weights are prior work; their pi-weighted average has our target-estimator identity. We do not inherit a coalition-stability theorem for one shared aggregate.

### L12 — SUBMISSION.md / section 7; 01_research/sweep/NOVELTY.md / FedNova

FedNova supplies local-work normalization and the objective-inconsistency baseline. Partial-work recovery is an additional implementation assumption, and our sequential impossibility claim is withdrawn.

### L13 — SUBMISSION.md / section 7; 01_research/sweep/NOVELTY.md / MIFA

MIFA is the relevant memory-based unavailable-device baseline. Our stored experiments support only their specified configurations and do not establish universal superiority or a common sequential lower bound.

### L15 — SUBMISSION.md / section 7; 01_research/sweep/NOVELTY.md / FFA-LoRA

FFA-LoRA is prior work that freezes A and trains B. Our shared gradient-SVD initialization is a variant; we claim matrix-aggregation exactness, not a universal no-accuracy-loss theorem.

## WORKLOG.md

### N-LM1 — WORKLOG.md / C47–C49 and LM1 result

LM1 X meets the recorded G1–G3 mean/win-count criteria, but the mean effect is uncertain: -0.0371 ± 0.1747 nats/token, 9/10 seeds, two-sided paired t p=0.519 and bootstrap 95% interval spanning zero. Weak-domain mean CE improves by 0.2294, while the strong-domain and worst-client outcomes worsen. H/S1 training criteria remain unverified from the stored evaluation files.

### N-E1E16 — WORKLOG.md / E1–E16 and scoreboard C4–C21

Historical E2–E16 results are retained mainly as rounded summaries. Their displayed values can be traced where a text artifact exists, but their per-seed means, dispersions and win counts cannot all be independently recomputed from the archived files. E2–E4 numerical diagnostics are not separately archived.

### N-E17E19 — WORKLOG.md / E17–E19 and C17,C20–C22,C30

E17–E19 compare the specified configurations on seeds 0–9. They support the reported failure of CHORUS to consistently outperform tuned FedNova with server momentum. Earlier comparisons against plain-server baselines are exploratory and must not be presented as best-baseline evidence.

### N-C1 — WORKLOG.md / C1 and C28,C29

C1 did not meet its recorded WIN criterion because L had7/10 loss wins. Its unguarded borrowing arm had a worst-client benefit in some worlds with target-loss costs and REV harm; this remains a trade-off, not a universal improvement.

### N-K13 — WORKLOG.md / C38 and WP6/K13

K13 did not find a pooling improvement over the best recorded SGD FedNova+EMA toy cell. This is an exploratory negative result from the retained aggregate table, not a proof that optimizer-invariant pooling can never help.

### N-Knegative — WORKLOG.md / C31 and K1/K2/K10

The tested IPW, DR and OFS configurations did not deliver a consistent benefit without trade-offs on the recorded pilot worlds. These exploratory negatives do not prove that every alternative aggregator must fail.

### P-prereg — WORKLOG.md / PRE-REGISTRATION entries and D1

The snapshot contains recorded pre-run protocols whose historical timing is not independently authenticated. C1 missed its L criterion; D1 is a post-hoc diagnostic. C2 is a fresh-seed replication. WP3 and slack reuse seed identifiers and should not be described as entirely fresh confirmations.

## 03_design/algorithm_spec.md

### D-payload — 03_design/algorithm_spec.md / section 5; SUBMISSION.md / section 8 item4 and Appendix A

For the implemented GPT-2 target_modules=["c_attn","c_proj"], three modules per layer are adapted, so the B payload grows from 61,440 floats for the top two layers to 368,640 floats for all twelve (1,474,560 bytes in fp32, excluding metadata). The 49,152→294,912 figures apply only when MLP c_proj is excluded.

### D-cost — 03_design/algorithm_spec.md / section 5; SUBMISSION.md / Appendix A

The allocation uses an analytic cost proxy: 0.583 for a simplified transformer body, 0.704 for the GPT-2 calculation including its output head, and about 0.750 from the reported rounded timing. These measure different scopes. Actual equal FLOPs or elapsed time, including adapter and diagnostic overhead, has not been established.

### D-ckpt — 03_design/algorithm_spec.md / section 5; SUBMISSION.md / sections 1,5.7,8

C3 tests a reduced-step full-depth allocation motivated by an estimated checkpointing cost. It does not execute or measure activation checkpointing. Its 0.343 ratio and roughly31.5% zero-allocation rate for a2-step budget are model calculations; device memory feasibility and actual completed-work costs remain untested.

### D-memory — 03_design/algorithm_spec.md / section 5; SUBMISSION.md / section 8 item4

The stated heuristic gives 1.397 GB for 12 layers and 0.233 GB for 2 layers. These are rough activation estimates, not measured peak device memory; optimizer state, buffers, kernels, attention implementation and checkpointing must be measured separately.

### D-server — 03_design/algorithm_spec.md / section 5 overhead table

Basic COVER uses a D_total-float server momentum buffer and linear aggregation over received blocks. Activation checkpointing does not add server ridge solves or per-client offsets. Those costs belong to optional borrowing. Account separately for gradient-SVD initialization and implemented variance/secant diagnostics; extra device gradients are not zero end to end.

## 01_research/G_tooling_flower_peft.md

### D-api — 01_research/G_tooling_flower_peft.md / Flower and PEFT notes; SUBMISSION.md / Appendix A

This is a proposed integration against the documented Message API, not a tested Flower deployment. Use numeric block IDs in MetricRecord or string names in ConfigRecord; implement the full Strategy interface and pin tested package versions. PEFT target_modules suffix matching includes both GPT-2 c_proj modules. The claimed v1.41.x validation remains unverified.

## SUBMISSION.md — additional exact replacements

### Section8 departure observation set

After a client leaves, that client belongs to Out_b for every block b. Other still-observed clients do not thereby become members of Out_b. Historical information about the departed client requires a sequential model beyond the fixed-parameter theorem.

### Section5 introduction — tuning fairness

The proposed arm and FedNova baseline use matched server-optimizer grids on held-out tuning seeds. Other reference arms use method-specific grids: CHORUS omits Adam after an earlier negative result, FedAdam uses its Adam grid, and naive FedAvg is untuned. Local learning rates and round budgets are fixed.

### Section9 — historical reproducibility

The retained JSON/JSONL results support independent reduction of the later experiments. Many earlier experiments retain only rounded aggregate text; complete seed-level reproduction of those historical summaries is not established by the archived outputs.

## Numerical-line replacements

For each non-CORRECT numerical source line, numbers_line_inventory.json/csv gives the exact source location, governing claim ID and replacement text. Repeated references to one claim share its scoped replacement above; do not replace unrelated metrics in the same paragraph. The table in 03_numbers_trace.md gives exact corrected numerical quantities.

## Original check scripts — reporting text only

For each of the 25 check components listed in 07_checks_audit.md, replace any implication of universal verification with: “This check tests the specified finite numerical example/model only. It does not verify the assumptions in real training or prove the universal statement; see the independent audit ledger for scope and counterexamples.”

## 01_research/references.bib — unresolved entries

These annotations propose verification status rather than fabricated publication details. Do not change a year or venue to a guessed value.

- [zhang2024fedit] Bibliographic metadata pending verification against the publisher or primary manuscript; do not treat this entry as independently verified.

- [wang2024flora] Bibliographic metadata pending verification against the publisher or primary manuscript; do not treat this entry as independently verified.

- [singhal2025fedex] Bibliographic metadata pending verification against the publisher or primary manuscript; do not treat this entry as independently verified.

- [bian2025lorafair] Bibliographic metadata pending verification against the publisher or primary manuscript; do not treat this entry as independently verified.

- [guo2025fedsalora] Bibliographic metadata pending verification against the publisher or primary manuscript; do not treat this entry as independently verified.

- [chen2025rolora] Bibliographic metadata pending verification against the publisher or primary manuscript; do not treat this entry as independently verified.

- [singhal2025fedsb] Bibliographic metadata pending verification against the publisher or primary manuscript; do not treat this entry as independently verified.

- [huang2026sfedlora] Bibliographic metadata pending verification against the publisher or primary manuscript; do not treat this entry as independently verified.

- [jeon2026fedpalora] Bibliographic metadata pending verification against the publisher or primary manuscript; do not treat this entry as independently verified.

- [zhang2026fedplora] Bibliographic metadata pending verification against the publisher or primary manuscript; do not treat this entry as independently verified.

- [cho2024hetlora] Bibliographic metadata pending verification against the publisher or primary manuscript; do not treat this entry as independently verified.

- [bai2024flexlora] Bibliographic metadata pending verification against the publisher or primary manuscript; do not treat this entry as independently verified.

- [babakniya2023slora] Bibliographic metadata pending verification against the publisher or primary manuscript; do not treat this entry as independently verified.

- [fedlodrop2025] Bibliographic metadata pending verification against the publisher or primary manuscript; do not treat this entry as independently verified.

- [survey2025fedft] Bibliographic metadata pending verification against the publisher or primary manuscript; do not treat this entry as independently verified.

- [yang2025fedlorasurvey] Bibliographic metadata pending verification against the publisher or primary manuscript; do not treat this entry as independently verified.

- [hu2022lora] Bibliographic metadata pending verification against the publisher or primary manuscript; do not treat this entry as independently verified.

- [kalajdzievski2023rslora] Bibliographic metadata pending verification against the publisher or primary manuscript; do not treat this entry as independently verified.

- [hayou2024loraplus] Bibliographic metadata pending verification against the publisher or primary manuscript; do not treat this entry as independently verified.

- [liu2024dora] Bibliographic metadata pending verification against the publisher or primary manuscript; do not treat this entry as independently verified.

- [zhang2023adalora] Bibliographic metadata pending verification against the publisher or primary manuscript; do not treat this entry as independently verified.

- [meng2024pissa] Bibliographic metadata pending verification against the publisher or primary manuscript; do not treat this entry as independently verified.

- [kopiczko2024vera] Bibliographic metadata pending verification against the publisher or primary manuscript; do not treat this entry as independently verified.

- [balazy2025loraxs] Bibliographic metadata pending verification against the publisher or primary manuscript; do not treat this entry as independently verified.

- [ponkshe2024lorasb] Bibliographic metadata pending verification against the publisher or primary manuscript; do not treat this entry as independently verified.

- [diao2021heterofl] Bibliographic metadata pending verification against the publisher or primary manuscript; do not treat this entry as independently verified.

- [horvath2021fjord] Bibliographic metadata pending verification against the publisher or primary manuscript; do not treat this entry as independently verified.

- [alam2022fedrolex] Bibliographic metadata pending verification against the publisher or primary manuscript; do not treat this entry as independently verified.

- [su2024fedra] Bibliographic metadata pending verification against the publisher or primary manuscript; do not treat this entry as independently verified.

- [fedpilot2024] Bibliographic metadata pending verification against the publisher or primary manuscript; do not treat this entry as independently verified.

- [malladi2023mezo] Bibliographic metadata pending verification against the publisher or primary manuscript; do not treat this entry as independently verified.

- [qin2024fedkseed] Bibliographic metadata pending verification against the publisher or primary manuscript; do not treat this entry as independently verified.

- [xu2024fwdllm] Bibliographic metadata pending verification against the publisher or primary manuscript; do not treat this entry as independently verified.

- [panchal2024spry] Bibliographic metadata pending verification against the publisher or primary manuscript; do not treat this entry as independently verified.

- [zorba2026] Bibliographic metadata pending verification against the publisher or primary manuscript; do not treat this entry as independently verified.

- [mcmahan2017fedavg] Bibliographic metadata pending verification against the publisher or primary manuscript; do not treat this entry as independently verified.

- [li2020fedprox] Bibliographic metadata pending verification against the publisher or primary manuscript; do not treat this entry as independently verified.

- [karimireddy2020scaffold] Bibliographic metadata pending verification against the publisher or primary manuscript; do not treat this entry as independently verified.

- [wang2024fedau] Bibliographic metadata pending verification against the publisher or primary manuscript; do not treat this entry as independently verified.

- [nguyen2022fedbuff] Bibliographic metadata pending verification against the publisher or primary manuscript; do not treat this entry as independently verified.

- [reddi2021adaptive] Bibliographic metadata pending verification against the publisher or primary manuscript; do not treat this entry as independently verified.

- [jhunjhunwala2023fedexp] Bibliographic metadata pending verification against the publisher or primary manuscript; do not treat this entry as independently verified.

- [shen2025fedeve] Bibliographic metadata pending verification against the publisher or primary manuscript; do not treat this entry as independently verified.

- [li2020qffl] Bibliographic metadata pending verification against the publisher or primary manuscript; do not treat this entry as independently verified.

- [mohri2019afl] Bibliographic metadata pending verification against the publisher or primary manuscript; do not treat this entry as independently verified.

- [li2021term] Bibliographic metadata pending verification against the publisher or primary manuscript; do not treat this entry as independently verified.

- [hu2022fedmgda] Bibliographic metadata pending verification against the publisher or primary manuscript; do not treat this entry as independently verified.

- [zhang2023propfair] Bibliographic metadata pending verification against the publisher or primary manuscript; do not treat this entry as independently verified.

- [zhao2023aggregation] Bibliographic metadata pending verification against the publisher or primary manuscript; do not treat this entry as independently verified.

- [donahue2021optimality] Bibliographic metadata pending verification against the publisher or primary manuscript; do not treat this entry as independently verified.

- [yin2018byzantine] Bibliographic metadata pending verification against the publisher or primary manuscript; do not treat this entry as independently verified.

- [blanchard2017krum] Bibliographic metadata pending verification against the publisher or primary manuscript; do not treat this entry as independently verified.

- [pillutla2022rfa] Bibliographic metadata pending verification against the publisher or primary manuscript; do not treat this entry as independently verified.

- [karimireddy2021cclip] Bibliographic metadata pending verification against the publisher or primary manuscript; do not treat this entry as independently verified.

- [dersimonian1986] Bibliographic metadata pending verification against the publisher or primary manuscript; do not treat this entry as independently verified.

- [james1961] Bibliographic metadata pending verification against the publisher or primary manuscript; do not treat this entry as independently verified.

- [efron1973] Bibliographic metadata pending verification against the publisher or primary manuscript; do not treat this entry as independently verified.

- [feldman2012mta] Bibliographic metadata pending verification against the publisher or primary manuscript; do not treat this entry as independently verified.

- [kalman1960] Bibliographic metadata pending verification against the publisher or primary manuscript; do not treat this entry as independently verified.

- [mehra1970] Bibliographic metadata pending verification against the publisher or primary manuscript; do not treat this entry as independently verified.

- [alshedivat2021fedpa] Bibliographic metadata pending verification against the publisher or primary manuscript; do not treat this entry as independently verified.

- [kim2025fedhb] Bibliographic metadata pending verification against the publisher or primary manuscript; do not treat this entry as independently verified.

- [fiva2025] Bibliographic metadata pending verification against the publisher or primary manuscript; do not treat this entry as independently verified.

- [beutel2020flower] Bibliographic metadata pending verification against the publisher or primary manuscript; do not treat this entry as independently verified.

- [ye2024openfedllm] Bibliographic metadata pending verification against the publisher or primary manuscript; do not treat this entry as independently verified.

- [kuang2024fsllm] Bibliographic metadata pending verification against the publisher or primary manuscript; do not treat this entry as independently verified.

## 01_research/sweep/NOVELTY.md — additional unresolved comparisons

Replace the unverified exact-equivalence and no-prior-work conclusions with: “The additional named works are related-work leads whose exact metadata and mechanism equivalence remain unverified here. No exact match was identified in the inspected primary sources, but this is not an exhaustive priority clearance. The validated contribution must be stated within the corrected static Gaussian model and the demonstrated experimental scope.”
