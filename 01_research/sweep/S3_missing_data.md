# Topic 3: Client participation, dropout and departure as missing data. Sweep log (2026-10-22)

Cut short by the coordinator (budget). Items marked "(abstract only)" or "(not verified)" were not read in full.
"Verified" means I read the theorem text in the arXiv PDF or HTML.

## Queries run
- federated learning doubly robust aggregation client participation missing data propensity → web → 3 (FedAU, agnostic FedAvg, FedeRage)
- FedAU "unknown participation statistics" Wang Ji → web/arXiv → 1 (FedAU; HTML v3 read, verified)
- "arbitrary client participation" convergence "cyclic" → web → 2 (Wang & Ji NeurIPS'22, Cho et al. ICML'23)
- client departure / leaving permanently / knowledge retention → web → 0 on retention (all hits are federated *unlearning*, which has the opposite goal)
- FedPBC postponed broadcast non-stationary availability → web/arXiv → 1 (abstract only)
- "doubly robust" FL partial participation stochastic gradient → web → 0 doubly-robust FL aggregation papers found
- FL "missing not at random" clients informative dropout → web → 2 (FLOSS, SA-FL)
- Anarchic FL → web → 1 (abstract only)
- correlated / adversarial availability lower bound → web → 3 (CA-Fed, Sun et al. ICLR'25, Su et al. adversarial)
- federated continual learning client churn → web → 0 directly relevant
- "inverse probability weighting" FL availability → web → 2 (FedIPW 2026, CA-Fed)
- lower bound partial participation heterogeneous availability → web → 1 (Crawshaw et al., but its topic is different)
- Ruan "Towards Flexible Device Participation" departing devices → arXiv PDF → 1 (verified)
- stale updates memory control variate SAGA AIPW connection → web → 1 (FedStale; no AIPW link found)
- participation depends on model loss / state → web → 1 (Power-of-Choice; this is server-chosen selection, not MNAR)
- Xiang et al. non-stationary unavailability NeurIPS'24 → arXiv HTML → 1 (verified)
- impute missing client updates → web → 3 (MimiC, FL-FDMS, FedAR)
- doubly robust stochastic gradient missing data → web/arXiv PDF → 1 (SDRG; verified)
- retain knowledge of leaving clients → web → 0 (unlearning only)
- MIFA arbitrary device unavailability → web → 1 (abstract only)
- dynamic client population join/leave → web/arXiv → 1 (Chang et al., abstract only)
- "doubly robust" federated causal inference → web → 3 (false friends; listed so they are not confused with our problem)
- Crawshaw lower bound client subsampling → web → 1 (not about availability)
- Markov availability depends on data / Heckman → web → 2 (Sun et al. ICLR'25, Su et al. adversarial); Heckman-style FL: 0 found
- FedStale Rodio Neglia → web/arXiv → 1

## Closest prior work
| paper (authors, venue year, arXiv id/URL) | what it proves / does (1–2 lines, precise) | relevance to us |
|---|---|---|
| FedAU: Wang & Ji, ICLR 2024, arXiv 2306.03401 (verified, HTML v3) | Thm 1: with Bernoulli(p_n) participation and fixed weights ω_n, FedAvg minimises Σ ω_n p_n F_n / Σ ω_n p_n; ω_n = 1/p_n recovers f. The online ω_n is the mean participation interval, truncated at K. Thm 2/3: stationarity bound with a weight-error term O(K log T/T + (1/N)Σ(1−p_n)^{2K}); Cor 4 gives O(log²T/T) with linear speedup. **Assumption 4: participation is independent across rounds and clients and independent of gradient noise. The authors state the proof breaks if participation depends on the past.** | Pure IPW arm, no outcome or memory arm. Excludes MNAR and permanent departure (p_n = 0 means ω_n → ∞ or a cutoff). |
| Wang & Ji, NeurIPS 2022, arXiv 2205.13648 (abstract only) | Unified upper bound for generalised FedAvg (update amplification every P rounds) under arbitrary, including non-stochastic, participation; the effect of participation sits in a single term; matches SGD lower bound in special cases. | Baseline theory for arbitrary participation; not a missing-data framing. |
| Cho et al., ICML 2023, arXiv 2302.03109 (abstract only) | FedAvg with cyclic participation (GD/SGD/shuffled SGD local solvers); can be asymptotically faster than uniform participation. | Deterministic availability. |
| MIFA: Gu, Huang, Zhang, Huang, NeurIPS 2021, arXiv 2106.04159 (abstract only) | The server keeps each device's latest update as a surrogate when the device is offline; claims minimax-optimal rates for strongly convex and non-convex objectives under arbitrary unavailability. The bounded-inactive-period dependence was **not verified**. | This is the "outcome-model" arm with m_k = stale update and no propensity correction. Fails on permanent departure because the stale update never refreshes. |
| FedVARP: Jhunjhunwala et al., UAI 2022, arXiv 2207.14130 (in our notes) and FedStale: Rodio & Neglia, arXiv 2405.04171 / IOS Press FAIA240849 (abstract and snippets) | FedVARP is SAGA on the server: Σ_k m_k + (N/|S|)Σ_{k∈S}(Δ_k − m_k) under uniform sampling. FedStale takes a convex combination of the FedAvg and FedVARP weightings. Its analysis says the least-participating client drives the error, and stale updates help less when participation heterogeneity is high relative to data heterogeneity. | **FedVARP is already an AIPW estimator with known π = |S|/N.** FedStale shows that naive stale mixing fails under heterogeneous q_k, which a DR estimator with the correct π_k would fix. |
| Stochastic Doubly Robust Gradient (SDRG): Lee et al., arXiv 1812.08997, unpublished (verified) | Estimator w_i∇f_i(θ) − w_i g_i(θ̃) + E_p[g(θ̃)]. "Thm 1" (an informal two-line proof) says it is unbiased if either the importance weight w or the control variate g is correct. Prop 1: momentum is the special case with constant weights, and the paper calls momentum a *biased* control variate. Not FL; no convergence theorem. | **The AIPW = control-variate (SAGA) identity is already stated in print.** Any "DR aggregation" claim must go beyond this, e.g. a product-error rate or MNAR. |
| Su, Xiang, Xu, Yang, arXiv 2305.19971 v2 2024 (verified, text) | Adaptive, fully informed adversary drops at most an ε fraction of the sampled data points per round (Assump. 3.2), under (B,G)-dissimilarity. Simple FedAvg/FedProx variants reach error O(ε(G²+σ²)) for non-convex objectives (Thm 4.3), O(ε(G²+σ²)/μ²) for strongly convex (Thm 4.5), with O(1/√T) and O(1/T) rates. Thm 6.1: **every** first-order algorithm incurs at least ε(G²+σ²)/8. | Worst-case MNAR minimax. It is the upper end of any MNAR sensitivity curve. I did not check whether server memory is inside their algorithm class. |
| SA-FL: Yang, Qiu, Khanduri, Fang, Liu, ICML 2024, arXiv 2405.02745 (verified Thm 1) | Thm 1: for any learner there exist a participation process with capacity ω = m/M, a distribution P, and a realizable concept such that Pr[R_P > (1−ω)/8] > 1/20, independent of n. Clients never participate in this construction. Auxiliary server data from P restores PAC-learnability under an "(α,β)-positively-related" condition; SAFARI gets linear speedup. | Impossibility for never-seen clients. It does not cover a client seen for τ₀ rounds that then leaves. |
| Ruan, Zhang, Liang, Joe-Wong, AISTATS 2021, arXiv 2006.06954 (verified) | Departure of device l at τ₀ leaves two options. Keeping the objective leaves a structural-bias floor D/E. Excluding the device shifts the optimum by ‖w*−w̃*‖ ≤ 2√2 L n_l √Γ̃_l /(μ n) (Thm 3.2), after which a restarted rate applies (Cor 3.2.1). Cor 4.0.3: exclude if T−τ₀ ≥ O(√(Γ_l τ₀)), under simplifications. Scheme C (weights ∝ E/s_k) is the only scheme that converges under heterogeneous incomplete work. | **Closest prior work on permanent departure.** It is keep-vs-drop only: no retention mechanism, no lower bound, no memory or momentum. |
| FedAWE: Xiang, Ioannidis, Yeh, Joe-Wong, Su, NeurIPS 2024, arXiv 2409.17446 (verified) | Assumption 1: p_i^t ≥ δ > 0, independent across clients and rounds. The server echoes innovation × (t − τ_i(t)) with O(1) memory and implicit gossip. Rate ≈ 1/√(sδmT); noise and heterogeneity terms scale as 1/δ²; mixing ρ ≤ 1 − δ⁴(…)²/8. **p_i^t = 0 is explicitly left as future work.** | Non-stationary but MCAR-like. Departure is excluded by its assumption. |
| FedPBC: Xiang et al., arXiv 2306.00280 (abstract only) | Postponed broadcast leads to implicit gossip; converges to a stationary point of the original objective under unknown, time-varying p_i^t without a balancedness condition. The lower-bound-on-p assumption was **not verified**. | Same group as FedAWE. |
| Sun, Zhang, Xu, Joshi, Sharma, Wei, ICLR 2025, arXiv 2410.01209 (abstract only) | Markov-chain participation with minimum separation R. Larger R provably reduces bias. A debiased FedAvg converges to the unbiased optimum under an unknown availability distribution. | Correlated but exogenous availability. |
| CA-Fed: Rodio et al., arXiv 2301.04632 (snippet only) | Correlated availability slows convergence; reweighting trades bias against speed; may drop low-availability, high-correlation clients. | Accepting bias in exchange for variance; relates to the DR variance trade-off. |
| FedIPW: Morishita, arXiv 2604.26604, Apr 2026 (abstract only) | IPW for two-stage enrollment and participation selection. Under ignorability and positivity it recovers the target mean update; residual weighting error leaves a bias floor. No outcome model or DR. | Newest IPW-in-FL paper; confirms the DR arm is still absent. |
| Chang, Han, Hosseinalipour, Chiang, Brinton, arXiv 2410.05662 v4 2026 (abstract only) | Convergence with dynamic arrival and departure; the objective tracks the *active* set (a departed client's data is dropped); gradient-similarity initial-model construction. | Opposite design choice to retention. |
| MimiC (Sun, Mao, Zhang, arXiv 2306.12212, IEEE TMC DOI) and FedAR (Jiang et al., ECML 2024, arXiv 2407.19103) (abstract only) | Server-side correction or imputation of missing updates from past updates. Claims: the aggregate-to-central gap vanishes (MimiC); "optimal rates" (FedAR). | Heuristic outcome-model arms without propensity. |
| Agnostic FedAvg (Rahimi Herlock & Kalogerias, arXiv 2507.10325, CAMSAP); FedeRage (arXiv 2609.21057, snippet); Anarchic FL (Yang, Zhang, Khanduri, Liu, ICML 2022); Power-of-Choice (Cho, Wang, Joshi, AISTATS 2022); F3AST (Ribero et al., arXiv 2205.06730); FLOSS (arXiv 2507.23115, empirical, mentions MNAR) (all abstract only) | Agnostic FedAvg: O(1/√T) convex convergence without knowing participation probabilities. FedeRage: CVaR weighting that implicitly up-weights rarely participating clients. AFL: clients choose when to join and how many steps. PoC: loss-biased *server* selection. | Peripheral. |
| False friends: Xiong et al. Stat Med 2023 (arXiv 2107.11732); FACE (Han et al., arXiv 2112.09313); Khellaf, Bellet, Josse (arXiv 2505.17961) | Doubly robust (AIPW) estimators of treatment effects across sites. | Not about aggregation under participation missingness. |
| Federated unlearning: FedQUIT (arXiv 2408.07587); Wu, Zhu, Mitra (arXiv 2201.09441); Halimi et al. 2022 | Remove a departing client's influence. | Opposite goal to retention. |

## What is NOT done (gaps), with confidence
1. **No FL paper found that states a DR/AIPW aggregator with a product-error guarantee** (high-med confidence). The target is bias ≤ ‖1 − π/π̂‖ · ‖Δ − m‖, so the aggregate is unbiased if either the availability model π̂ or the memory model m is correct, plus a convergence rate carrying that product term. FedVARP and MIFA are the m-arm, with π known or ignored; FedAU and FedIPW are the π̂-arm with m = 0. **However, SDRG (2018) already writes the either-correct identity for SGD, and FedVARP is literally AIPW with known π.** The bare estimator is therefore close to folklore. Only the rate, the estimated-π̂-plus-memory combination under heterogeneous q_k, and the MNAR extension are open.
2. **MNAR / state-dependent participation between the two extremes** (med confidence). FedAU and FedAWE assume participation independent of gradients and model, which gives zero bias. Su et al. give the adversarial minimax ε(G²+σ²). Nothing found in between: a sensitivity-model result (participation odds depend on local loss by at most a factor Γ) with a matching bound and an estimator that attains it. I did not search "marginal sensitivity model federated" directly.
3. **Permanent departure of a client whose data is unique, after τ₀ rounds of contribution** (med confidence). Ruan et al. only decide keep vs drop. Yang et al. prove impossibility only for never-seen clients. FedAWE assumes δ > 0. MIFA and FedVARP memories go stale, so their bias grows like L‖w_t − w_{τ₀}‖. No result found on how much of a departed client's objective can be retained with O(d) or O(d·r) server state, and no lower bound in τ₀. Not checked: FCL theory, federated Laplace/EWC-style posterior summaries, and one-shot FL with sufficient statistics.
4. Not checked at all: whether the minimax class in Su et al. allows server memory; FedPBC's p-lower-bound assumption; MIFA's inactive-period dependence; Crawshaw et al.'s lower-bound details; Cho et al. 2023 theorem constants.

## Candidate ideas
**A. DR aggregation with a product-error rate (DR-Agg).**
- Core claim: Δ̂_t = Σ_k p_k [m_k + (I_k/π̂_k)(Δ_k − m_k)], with m_k a work-normalised memory (stale update or Kalman prediction, i.e. the CHORUS memory) and π̂_k from FedAU-style interval estimates. Theorem: the bias is at most Σ p_k |1 − π_k/π̂_k| · ‖Δ_k − m_k‖, a product of the two errors. The stationarity rate inherits this product term and a variance term Σ p_k²(1/π_k − 1)‖Δ_k − m_k‖².
- Why FedNova+momentum fails: under heterogeneous q_k, FedNova+momentum converges to the q-weighted objective Σ q_k p_k F_k (FedAU Thm 1). Momentum is a constant-weight, biased control variate (SDRG Prop 1) and does not remove this objective mismatch.
- Closest prior work: FedVARP, MIFA, FedAU, FedStale, SDRG.
- Novelty risk: **high** for the estimator alone; medium if the product-rate theorem and a misspecification experiment (one arm wrong at a time) are the contribution.
- Cost: low. Numpy quadratic or MLP toy with heterogeneous Bernoulli q_k; misspecify π̂ or m in turn; 10 seeds.

**B. MNAR sensitivity frontier.**
- Core claim: if participation odds may depend on the client's current local loss or gradient by at most a factor Γ (marginal-sensitivity model), the minimax stationarity error is Θ(f(Γ)·(G²+σ²)). The curve runs from 0 at Γ = 1 (FedAU) to Su et al.'s ε(G²+σ²) in the adversarial limit. A Γ-robust DR aggregator attains it, with memory shrinking the term to ‖Δ − m‖ in place of G.
- Why FedNova+momentum fails: when weak devices drop out exactly when their loss is high (battery or thermal coupling), the momentum aggregate converges to a loss-tilted objective. The DR memory term removes the first-order bias.
- Closest prior work: Su et al. 2305.19971, FedAU, Power-of-Choice.
- Novelty risk: **medium**.
- Cost: low-medium. Toy with q_k(t) = σ(a − b·loss_k(t)).

**C. Retention after permanent departure (curvature-aware memory).**
- Core claim: after client k leaves at τ₀, any server keeping only g_k(w_{τ₀}) (MIFA/FedVARP memory) or a momentum trace (decays as β^{t−τ₀}) has excess loss on F_k growing with ‖w_t − w_{τ₀}‖. Storing a low-rank curvature summary g_k + H_k(w − w_{τ₀}) gives exact retention for quadratic losses: for a linear LoRA-B adapter with squared loss, (XᵀX, Xᵀy) is a sufficient statistic. For general smooth losses the residual is O(L₃‖w − w_{τ₀}‖²). A lower bound for O(d)-state methods in terms of τ₀ and the uniqueness of k's data (Γ_k from Ruan et al.) would complete it.
- Why FedNova+momentum fails: momentum forgets geometrically, and stale memory is a zeroth-order Taylor proxy.
- Closest prior work: Ruan et al. AISTATS'21, Yang et al. ICML'24 impossibility, MIFA, EWC/Laplace-style continual learning (FL versions not checked).
- Novelty risk: **medium-high**, because second-order or sufficient-statistic FL work was not searched.
- Cost: low. Exact on our linear adapter toy.
