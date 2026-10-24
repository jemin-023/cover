# Topic 5: Active compute allocation as optimal experimental design (sweep log, 2026-10-22)

Scope: the server knows per-block posterior variances. Can it assign to each weak device which adapter blocks or
depth to train, how many local steps, or a forward-only (ZO) estimate, so as to minimise the variance of the
target update under per-device budgets? Structural fact: weak devices backprop only through the top layers, so
lower-layer adapters never see their data.

Status: the coordinator stopped the work early ("wrap up now"), and the session's WebSearch budget ran out after
about 33 queries. Items marked "(not checked)" were not opened.

## Queries run
- Optimal client sampling for FL, Chen Horváth Richtárik → WebSearch + arXiv abs + ar5iv HTML → 1 (core)
- FL layer allocation, heterogeneous devices, which layers to train, budget 2025 → WebSearch → 4 (FedPLT, Fed-HeLLo, HaloFL, Sky Computing)
- Fed-pilot LoRA allocation 2410.10200 → WebSearch + arXiv HTML v2 → 1 (core)
- A-optimal design, client selection, FL variance minimisation → WebSearch → 3 (OCS, Fraboni, multi-model OCS); no OED-named FL work
- Hybrid ZO/FO FL clients, heterogeneous memory, LLM → WebSearch → 3 (HERON-SFL, FedMeZO, ACL'26 ZO paper)
- Importance sampling block CD, arbitrary sampling (Richtárik, Takáč) → WebSearch → 3 (ALPHA/NSync, Hanzely–Richtárik ACD)
- DepthFL, InclusiveFL, FeDepth, NeFL (depth-heterogeneous) → WebSearch ×2 → 4
- OED, FL, Bayesian client selection, information gain, posterior variance → WebSearch → 2 (FedCor, Bayesian client selection with DSVGD)
- Weak devices train only top layers, lower layers starve → WebSearch → 4 (EmbracingFL, TimelyFL, FedPLT, FedPMT)
- Federated LoRA layer selection, resource allocation, convergence 2025–26 → WebSearch → 3
- Every Parameter Matters, minimum coverage index → WebSearch + arXiv HTML → 1 (core)
- Addax ZO+FO per example → WebSearch → 1
- Tyurin–Richtárik optimal time complexity, heterogeneous workers → WebSearch + arXiv abs → 2
- Fed-HeLLo 2506.12213 → WebSearch + arXiv abs → 1
- LISA layerwise importance sampling, federated BCD → WebSearch → 1 (no federated version found)
- Fraboni clustered sampling → WebSearch → 1
- Mixed ZO and FO clients, aggregation 2025 → WebSearch ×2 → 4 (CooperLLM, FedSPZO, ZOWarmUp, FedQuad)
- Adaptive layer freezing in FL, convergence → WebSearch → 3 (FedFreeze, SmartFreeze, GMFL: not checked)
- NeFL, ProgFed → WebSearch → 2
- Heterogeneous client sampling, wall-clock (Luo et al.) → WebSearch + arXiv abs → 2
- A/D-optimal design, SGD minibatch allocation → WebSearch → 0 direct (DPP minibatches only)
- EmbracingFL 2406.15125 → WebSearch + arXiv HTML → 1 (core)
- FedPLT 2605.02337 → WebSearch + full PDF read → 1 (core)
- Optimal local steps allocation, heterogeneous clients → WebSearch → 1 (2006.07402)
- Uncertainty or Kalman-aware client selection → WebSearch → 0 direct
- Unbiased layer sampling, optimal probabilities, submodel → WebSearch → 3 (DELTA, Korzhenkov–Louizos spectral sharding, FedPLT)
- FedPMT → WebSearch → 1
- Client sampling, Fisher, D-optimal → WebSearch → 1 (general theory of client sampling, Fraboni et al.)
- Distributed sub-model training convergence (Deng et al.) → WebSearch + arXiv abs → 1
- Optimal subsampling, A/L-optimality (Wang–Zhu–Ma) → WebSearch → 1 (classical OED-for-subsampling)
- Resource-aware hybrid ZO/backprop federated LoRA → WebSearch → 3 (ZOWarmUp, FedSPZO, FedQuad)
- Bandit layer selection, federated LoRA → WebSearch → 3 (Sun et al. selective layer FT, LEFF, AS-LoRA)
- CCVR layer-wise divergence → WebSearch → 1
- SEGA gradient sketching → WebSearch → 1
- ZorBA 2603.04436, ZOWarmUp 2509.03503, FedLAMA 2110.10302, Horváth–Richtárik 1809.04146 → arXiv HTML/abs fetches → 4
- Not run (budget exhausted): Bayesian OED for gradient measurements; FedLAMA follow-ups; FedFreeze/GMFL full texts; recent (2026) "depth-randomised" federated LoRA.

## Closest prior work
| paper (authors, venue year, arXiv id/URL) | what it proves or does (precise) | relevance to us |
|---|---|---|
| Chen, Horváth, Richtárik, "Optimal Client Sampling for FL", TMLR 2022, arXiv 2010.13723 (read: ar5iv) | Independent sampling, estimator Σ_{i∈S} (w_i/p_i)U_i. Minimises the sampling variance Σ_i (1−p_i)/p_i ‖w_iU_i‖² s.t. Σp_i ≤ m. Closed form: p_i ∝ ‖w_iU_i‖, capped at 1 (top set A gets p=1). Relative gain α ≤ E(Σ‖Ũ_i‖)²/(nEΣ‖Ũ_i‖²). Samples **whole clients** only; cost is uniform per client. | The template for any "variance-optimal allocation". It does not cover blocks, depth-nested costs, ZO or steps. |
| Dabaja, El-Azouzi, "FedPLT", arXiv 2605.02337, 2026 (PIMRC'25 conf. version) (full PDF read) | Static per-client layer-allocation vector Q_k, chosen to make the **contribution vector X_k as uniform as possible** (min ½‖X−1/L‖², KKT water-filling x_l*=min(x̄_l,τ)). Rotating sub-layer assignment equalises coverage. Convergence (strongly convex, plus a new "positive masked gradient alignment" assumption): D^{t+1} ≤ (1−zη)D^t + η²B. **Extends OCS to partial training**: constraint Σ r_k p_k = κ gives p_k ∝ n_k‖U_k‖/√r_k. Compute model: Ξ_k = (α+β r_k)τP, so **backward cost is linear in the trained fraction**, ignoring that depth sets backprop cost. | Closest "OCS + partial layer" paper. The allocation is heuristic (balance) and data-agnostic. The cost model is wrong for our depth constraint: any block in layer 1 forces a full backprop. |
| Lee, Zhang, Prakash, Niu, Avestimehr, "EmbracingFL", arXiv 2406.15125 (TMC 2024 per slides, not verified) (HTML read) | Weak clients train consecutive **output-side** layers z; strong clients (s of m) train all. Theorem 1 (non-convex, L-smooth): avg E‖∇F‖² ≤ O(1/(Tητ)) + … + **(14/(3s))·σ̄_y²**, a non-vanishing neighbourhood from input-side layers y averaged over strong clients only. The paper states that "this solution bias is caused by the input-side layers that are trained by the strong clients only". No allocation rule; the depth split is fixed by memory. | It states our structural problem exactly and gives an **upper** bound only, with no fix and no lower bound. This bias is what FedNova+momentum would also carry. |
| Meng, Tang, Wong, "ZorBA", arXiv 2603.04436, 2026 (HTML read) | All-ZO federated LLM tuning; the server picks a binary block-activation matrix A. Bias term increasing in Λ(A)=Σ_n 1/c̲_n² (c̲_n is the "least popularity" of client n's blocks). Λ is Schur-convex, so minimise it by max-min popularity. ε-constraint versus VRAM, solved with Dinic plus greedy; Pareto front. **Data-agnostic** (no gradient statistics). VRAM is linear in the number of blocks. | Closest "server allocates blocks under memory with a convergence-derived objective". It is a coverage criterion, not variance- or posterior-driven, and has no FO/ZO mix. |
| Zhang, Hu, Liu, Xu, "Fed-pilot", arXiv 2410.10200 v2 (2024/25) (HTML read) | Per-client knapsack over LoRA modules. The memory model is **depth-aware**: static activations are stored from min(J) upward. Value = (local ‖∇_j‖² IG score + windowed global avg)/(m+1). Greedy (NP-hard remark). ComAgg mixes the old update with the new average by the ratio of current to historical client counts. **No theorem.** | Right cost model, heuristic objective. A variance-optimal design could replace the IG score. |
| Zhou, Lan, Venkataramani, Ding, "Every Parameter Matters", NeurIPS 2023, arXiv 2310.08670 (HTML read) | Heterogeneous sub-model FL: (1/Q)ΣE‖∇F‖² ≤ G₀/√Q + V₀/(T√Q) + H₀/Q + (I₀/Γ*)·avg‖θ‖², with V₀ ∝ σ²/Γ*², H₀ ∝ 1/Γ*. Here Γ* is the **minimum coverage index** (min over rounds and regions of the number of clients holding the region) and δ² is the reduction noise. Optimal mask design is left as "highly non-trivial" future work. Full participation is assumed. | Coverage enters the bound, but no allocation algorithm is given and data heterogeneity is not resolved per block. |
| Sun, Xie, Ding, Li, Zhang, "Exploring Selective Layer Fine-Tuning in FL", arXiv 2408.15600 v3 (HTML read) | Thm 4.7 (τ=1): error floor O(ℰ₁+ℰ₂). ℰ₁ is the squared norm of the summed gradients of **unselected layers**. ℰ₂ = Σ_l χ κ_l² is the weight-deviation × gradient-diversity term. The server solves P1 per client: max Σ selected ‖g_l‖² − λ·(mask disagreement) s.t. budget (number of layers). Budget is a layer count; **backprop depth is not modelled**. | Closest "allocation from a convergence bound with gradient statistics". It is not unbiased, ignores depth nesting, and does not optimise variance. |
| Shen et al., "LEFF: LLM at Network Edge, Layer-wise Efficient Federated Fine-tuning", NeurIPS 2025 (abstract only) | Layers selected by client capacity plus importance-driven layer sampling; O(1/√T) claimed. Assumptions not checked. | A possible competitor for "importance layer sampling". Needs a full-text check. |
| Kim et al., DepthFL (ICLR 2023); Liu et al., InclusiveFL (KDD 2022); FeDepth (arXiv 2303.04887); NeFL (arXiv 2308.07761); ProgFed (ICML 2022, arXiv 2110.05323); TimelyFL (arXiv 2304.06947); FedPMT (arXiv 2311.10002) (abstract only) | Depth-truncated models plus distillation (DepthFL, InclusiveFL), block-sequential training (FeDepth), nested depth×width (NeFL), progressive growth (ProgFed), output-side partial training (TimelyFL, FedPMT; FedPMT claims O(1/T) with a constant-factor gap). None optimises allocation for variance. | Baselines. All fix the depth per device and so inherit EmbracingFL's bias. |
| Su, Li, Xue, FedRA, ECCV 2024, arXiv 2311.11227 (abstract) | Random allocation matrix per round; layer-wise write-back; no theory in the abstract. | Uniform-random baseline for idea A. |
| Deng, Qiao, Mahdavi, "Convergence and Stability of Distributed Sub-model Training", AISTATS 2026, arXiv 2511.06132 (abstract only) | Pre-partitioned sub-models shuffled by the server (versus random sampling), with a convergence rate plus a stability/generalisation gain. No lower bound for random masks in the abstract. | Cyclic versus random allocation theory. Not depth-aware. |
| Korzhenkov, Louizos, "Sampling Strategies for Spectral Model Sharding", NeurIPS 2024, arXiv 2410.24106 (abstract) | Two server-side sampling rules for SVD shards: unbiased, or minimal squared approximation error. Both are solutions to stated optimisation problems. | An unbiased-plus-optimal sub-model sampling precedent (rank axis, not depth). |
| Li et al., "Addax", ICLR 2025, arXiv 2410.06441 (abstract) | Per **example**, ZO or FO by memory cost (long sequences go to ZO); the two estimates are mixed into one direction; convergence under mild assumptions. | A ZO/FO mix allocated by memory, but per example on one machine, not per block per device. |
| ZOWarmUp (Legate, Rish, Belilovsky), arXiv 2509.03503 (HTML read) | FO warm-up by high-resource clients, then all clients switch to ZO (Rademacher, S=3 perturbations). **No theory, no allocation rule**; keeping FO on strong clients performed worse. | Weak hybrid-phase precedent. |
| HERON-SFL (arXiv 2601.09076), CooperLLM (arXiv 2601.12917) (abstract only) | ZO on clients and FO on the server (split FL), or FO in the cloud on public data correcting client ZO. | The hybrid is split by party, not by depth within a device. |
| Tyurin, Richtárik, "Optimal Time Complexities … Fixed Computation Model", arXiv 2305.12387 (NeurIPS 2023 from memory, not verified) | Minimax lower bounds plus optimal methods (Rennala/Malenia) when worker i needs fixed time τ_i per stochastic gradient. | The template for "lower bound + matching algorithm" under heterogeneous compute. It is about whole gradients, not blocks or depth. |
| Hanzely, Mishchenko, Richtárik, SEGA, NeurIPS 2018, arXiv 1809.03054 (abstract) | Variance-reduced gradient estimate built from random sketches (e.g. block coordinates) with a memory vector h; linear rate; importance and minibatch sampling supported. | The math template for "per-block partial measurements + server memory" (CHORUS's memory is SEGA-like). |
| Horváth, Richtárik, "Nonconvex VR with arbitrary sampling", ICML 2019, arXiv 1809.04146 (abstract) | Importance and minibatch arbitrary sampling for nonconvex SVRG/SAGA/SARAH. | The basis of OCS. |
| Fraboni et al., clustered sampling, ICML 2021, arXiv 2105.05883; Fraboni et al., general theory of client sampling, arXiv 2107.12211; DELTA (NeurIPS 2023, arXiv 2205.13925); Luo et al., heterogeneous client sampling, TMC, arXiv 2404.13804 (abstracts) | Lower variance of aggregation weights (clustered); convergence depends on the covariance of aggregation weights (general theory); diversity- and variance-optimal unbiased sampling (DELTA); wall-clock-optimal sampling with bandwidth allocation (Luo). | All client-level. None allocates blocks or depth. |
| Wang, Zhu, Ma, optimal subsampling for logistic regression, JASA 2018, arXiv 1702.01166 (abstract) | A/L-optimal subsampling probabilities minimise the asymptotic MSE; two-step pilot estimate. | Classical OED-for-sampling. The "A-optimal" vocabulary is absent in FL. |
| Luo et al., CCVR, NeurIPS 2021, arXiv 2106.05001 (abstract) | Under non-IID data the classifier (top) layer diverges most across clients. | **Risk for us**: if heterogeneity lives in the top layers, the lower-layer bias may be small. The toy needs covariate or input shift. |

Also seen but not opened: HaloFL, FedFreeze, SmartFreeze, GMFL (freezing with a "bounded error ∝ heterogeneity" claim), FedQuad (arXiv 2506.01001), FedSPZO (arXiv 2502.10239), FedLAMA (arXiv 2110.10302, per-layer sync interval; abstract only, no theory in the abstract), 2006.07402 (joint local steps and task size, convex program).

## What is NOT done (gaps), with confidence
1. **Variance-optimal, unbiased, randomised depth allocation under a depth-nested backprop cost.** No paper found derives inclusion probabilities π_{k,ℓ} = P(device k trains block ℓ) that are monotone in depth (the top-L_k structure), minimise the block-wise sampling variance and fit an expected-compute budget. OCS samples whole clients. FedPLT's OCS extension uses a cost linear in the trained fraction. Fed-pilot has the right cost model but a heuristic value and no theory. ZorBA is coverage-only. **Confidence: medium-high.**
2. **A matching lower bound for fixed top-layer allocation.** EmbracingFL proves an upper-bound bias floor (14/(3s))σ̄_y² from lower layers seeing only strong clients. Nobody shows it is unavoidable for any fixed-depth scheme (FedAvg, FedNova or momentum), nor that a randomised or rotated allocation removes it at a quantified variance cost. **Medium.**
3. **Per-device block-wise hybrid estimator (FO on the top L_k, ZO/forward-gradient on the lower blocks) with server-allocated perturbation counts.** Addax is per example, ZOWarmUp is per phase, HERON-SFL and CooperLLM split by party, and ZorBA is ZO only. **Medium** (the final search was blocked by the budget, so a 2025–26 paper may exist).
4. **Posterior (Bayesian / Kalman) variances as an OED criterion for allocating compute in FL.** No A- or D-optimal allocation in FL was found; selection criteria are gradient norms, coverage, Fisher or IG heuristics, or bandits. **Medium-high.**
5. **Joint allocation of steps τ_k × depth × ZO under one budget, with the effect on dominance (R4).** Not found. **Low-medium** (not searched deeply).

## Candidate ideas
**A. Depth-randomised, variance-optimal allocation ("OCS for depth")**
- **Core claim.** Each round, device k draws its training depth d_k from a distribution π_k chosen by the server, so block ℓ is trained with probability π_{k,ℓ} = P(d_k ≥ L−ℓ+1), which is monotone in ℓ. Cost is c_k(d) ≈ F(1+2d/L)·τ. Updates are inverse-probability weighted per block: Σ_k w_k 1[ℓ trained]/π_{k,ℓ} U_{k,ℓ}.
  - Theorem 1: this gives an unbiased estimator of the full-population block update.
  - Theorem 2: the variance-optimal π under E[c_k] ≤ C_k has a closed form. It is an isotonic water-filling over the depth thresholds, using the per-block second moments ‖U_{k,ℓ}‖² that the server already estimates.
  - Theorem 3 (lower bound): any deterministic or fixed-depth policy has bias ≥ Ω(Σ_{weak k} p_k‖∇_ℓF_k − ∇_ℓF_strong‖²) on the lower blocks. This makes EmbracingFL's floor tight, and the floor vanishes under A.
- **Why FedNova+momentum fails.** It averages only what was trained, so lower blocks converge to the strong-client objective. Momentum does not remove bias.
- **Closest prior work.** OCS (2010.13723), FedPLT (2605.02337), EmbracingFL (2406.15125), ZorBA, Fed-pilot.
- **Novelty risk: medium.** The OCS-style closed form is incremental. The depth-nested polymatroid constraint plus the matching lower bound is the new part.
- **Cost to test on a toy.** Low. Use a 4–6 layer MLP; weak clients have a covariate or input shift, so their lower-layer features differ (needed because of the CCVR risk). Compare with fixed top-L_k and FedRA uniform, on 10 seeds.

**B. Split estimator: FO on top, ZO on the bottom, inside one weak device**
- **Core claim.** A weak device backprops through its top L_k and sends q_{k,ℓ} SPSA probes on the lower adapter blocks. This uses inference-level memory, so it is feasible where backprop is not. The server allocates probes q to minimise the A-optimal criterion tr(Σ_post) under the forward budget. ZO variance ≈ (d_ℓ/q)‖g_ℓ‖², which is small for the r×r B-core blocks.
- **Guarantee.** An unbiased (in the smoothing limit) lower-block signal from every device, plus a closed-form probe allocation q*_ℓ ∝ √(d_ℓ·posterior weight).
- **Why FedNova+momentum fails.** It gets no lower-block signal from weak devices at all (bias, as in A).
- **Closest prior work.** Addax, ZorBA, HERON-SFL, CooperLLM, FwdLLM.
- **Novelty risk: medium.** It might exist in a recent paper; the search was cut off.
- **Cost to test on a toy.** Low to medium (numpy SPSA on the toy net).

**C. Posterior-driven sequential design: CHORUS variances as an A-optimal allocator**
- **Core claim.** Use the per-block posterior variances already present in CHORUS to choose (depth, τ_k, ZO probes) each round, greedily minimising the expected trace reduction of the posterior covariance. This is submodular for a linear-Gaussian model, so greedy is within (1−1/e).
- **Guarantee.** It also ties to R4: allocation by information, not by data share, bounds influence.
- **Why FedNova+momentum fails.** It has no notion of per-block uncertainty, so compute goes where it is cheap, not where it is informative.
- **Closest prior work.** Fed-pilot (IG score), Sun et al. P1, sensor-selection OED (Joshi–Boyd 2009, from memory, not verified).
- **Novelty risk: medium-high.** It risks being read as "importance sampling with estimated variances", and our earlier evidence shows CHORUS's estimator gains vanish under Adam.
- **Cost to test on a toy.** Medium.
