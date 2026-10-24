STOP FLAG: none

## Fetches run

| # | URL / Query | Result |
|---|-------------|--------|
| 1 | https://arxiv.org/html/2202.08036 | InclusiveFL (KDD 2022) - full HTML read |
| 2 | https://arxiv.org/html/2310.08670 | Every Parameter Matters (NeurIPS 2023) - full HTML read |
| 3 | https://arxiv.org/html/2212.01548 | FedRolex (2023) - full HTML read |
| 4 | https://arxiv.org/html/2010.01264 | HeteroFL (2021) - full HTML read |
| 5 | https://arxiv.org/html/2403.18375 | SALF (2024) - full HTML read |
| 6 | https://arxiv.org/html/2512.23200 | FedOLF (2025) - full HTML read |
| 7 | https://arxiv.org/html/2303.04887 | FeDepth (2025) - full HTML read |
| 8 | https://arxiv.org/html/2308.07761 | NeFL (2024) - full HTML read |
| 9 | https://arxiv.org/html/2311.11227 | FedRA (2024) - full HTML read |
| 10 | https://arxiv.org/html/2511.06132 | Deng/Qiao/Mahdavi (2025) - full HTML read |
| 11 | https://arxiv.org/html/2511.00655 | FedRevive (2026) - full HTML read |
| 12 | https://iclr.cc/virtual/2023/poster/11878 | DepthFL (ICLR 2023) - abstract only (OpenReview PDF blocked by verification) |
| 13 | Search: "layer-wise heterogeneous federated lower bound" | No direct lower-bound theorem found; related work on layer-wise quantization, FedLWS, FedLCD |
| 14 | Search: "submodel federated learning impossibility" | No impossibility results; partial model averaging, Federated Reconstruction, lower bounds for personalization |
| 15 | Search: "partial training federated lower bound" | NeurIPS 2024 "Why Go Full?" poster on partial updates; lower bounds for communication steps with clipping |
| 16 | Search: "split-depth federated" | SplitFL / split learning literature; U-shaped SFL, SplitAVG, SplitFed - not depth-heterogeneous FL |
| 17 | Search: "depth-wise federated weak clients theorem" | DepthFL (ICLR 2023), FeDepth, DepthFL cited in NeFL as special case; no lower-bound theorem found |

## Paper-by-paper

### 1. InclusiveFL (Liu et al., KDD 2022, arXiv:2202.08036)
- **Venue/ID**: KDD 2022, arXiv:2202.08036v2
- **Read level**: Full text (theory + method + experiments)

**Q1 (Lower bound)**: No lower bound. Only empirical results. The paper proposes momentum distillation to "compensate for the gradient of shallow models" (Sec 3.2) but provides no theoretical floor on lower-block error.

**Q2 (Cross-block borrowing)**: Yes — "momentum distillation" (Algorithm 1, lines 15-17): the top-layer gradient of a smaller model is replaced with β·mₜ₋₁ᵏ + (1-β)·gₜ^{j,Lⱼ} where mₜ₋₁ᵏ is the average gradient over layers Lⱼ..Lₖ from the *larger* model group k. Differs from C2: InclusiveFL uses *cross-client* averaging (larger clients' gradients → smaller clients), not *intra-client* regression from the same client's top-block offset to predict its missing lower-block offset.

**Q3 (Equal-compute tradeoff)**: Not studied. No analysis of trading top-only steps for fewer full-depth steps at equal compute.

**Q4 (Full-depth fewer steps beats top-only)**: Not evaluated. Experiments compare InclusiveFL vs HeteroFL/AllSmall/ExclusiveFL at fixed communication rounds.

**Q5 (Assumptions)**: Standard FL (FedAdam server, SGD clients). No formal assumptions on gradient offsets or random-effects model. Layer-wise sharing assumes bottom layers are "most critical for retaining pre-trained knowledge" (citing Sajjad et al. 2020).

---

### 2. Every Parameter Matters (Zhou et al., NeurIPS 2023, arXiv:2310.08670)
- **Venue/ID**: NeurIPS 2023, arXiv:2310.08670v2
- **Read level**: Full text (theory + method + appendix)

**Q1 (Lower bound)**: No lower bound. Theorem 1 & 2 give *upper bounds* on convergence to a neighborhood of stationary point of standard FL. The gap depends on model-reduction noise δ² and minimum coverage index Γ_min (Def. 8: min_{q,i} |N_q(i)|). If a parameter is never covered (Γ_min=0), convergence is to a *different* global model (the "largest common model"). No irreducible error floor for a class of aggregation rules.

**Q2 (Cross-block borrowing)**: No. The framework uses masks m_{q,n} for arbitrary pruning/submodel extraction. No imputation of missing block updates via regression or distillation.

**Q3 (Equal-compute tradeoff)**: Not studied.

**Q4 (Full-depth fewer steps beats top-only)**: Not evaluated.

**Q5 (Assumptions)**: L-smoothness (A1), bounded model-reduction noise ‖θ_q - θ_q⊙m_{q,n}‖² ≤ δ²‖θ_q‖² (A2), bounded gradient (A3), bounded gradient noise for IID (A4) or non-IID (A5). Γ_min ≥ 1 required.

---

### 3. FedRolex (Alam et al., 2023, arXiv:2212.01548)
- **Venue/ID**: arXiv:2212.01548v2 (conference not specified in PDF)
- **Read level**: Full text (method + experiments + appendix)

**Q1 (Lower bound)**: No lower bound. Statistical analysis (Appendix A.1) shows FedRolex's rolling scheme has *smaller expected rounds* to cover all parameters than Federated Dropout (I log I + I(m-1) log log I vs mI), but no error floor theorem.

**Q2 (Cross-block borrowing)**: No. Rolling sub-model extraction cycles through all layer blocks over rounds. No prediction/imputation of missing blocks within a round.

**Q3 (Equal-compute tradeoff)**: Not studied.

**Q4 (Full-depth fewer steps beats top-only)**: Not evaluated.

**Q5 (Assumptions)**: Selective averaging aggregation (Algorithm 1, line 10). Uniform client sampling. Rolling window advances by step size (hyperparameter). Compatible with secure aggregation.

---

### 4. HeteroFL (Diao et al., 2021, arXiv:2010.01264)
- **Venue/ID**: arXiv:2010.01264v3 (pre-dates conference publications)
- **Read level**: Full text (method + experiments + appendix)

**Q1 (Lower bound)**: No lower bound. No convergence theory. "Masking Trick" for balanced non-IID. Static width-scaling (upper-left submatrices).

**Q2 (Cross-block borrowing)**: No. Sub-models are width-pruned; aggregation averages overlapping submatrices. No cross-block prediction.

**Q3 (Equal-compute tradeoff)**: Not studied.

**Q4 (Full-depth fewer steps beats top-only)**: Not evaluated.

**Q5 (Assumptions)**: Static Batch Normalization (sBN), Scaler module for width-scaled models. Fixed sub-network per capability level.

---

### 5. SALF (Lang et al., 2024, arXiv:2403.18375)
- **Venue/ID**: arXiv:2403.18375v1
- **Read level**: Full text (theory + method + experiments)

**Q1 (Lower bound)**: No lower bound. Theorem III.1 gives *upper bound* on convergence gap: 𝔼[F(w̃_t)] - F(w_opt) ≤ κ/(γ+t-1) × (2(B+C)/ρ_c + ...). Constant C (Eq 16b) grows with L (layers) and depends on straggler statistics. No irreducible floor for blocks some clients never train.

**Q2 (Cross-block borrowing)**: No. SALF does layer-wise aggregation where stragglers contribute partial gradients (last layers only). Each layer aggregated independently with different client sets 𝒰_t^l. No imputation of missing layers.

**Q3 (Equal-compute tradeoff)**: Not studied.

**Q4 (Full-depth fewer steps beats top-only)**: Not evaluated.

**Q5 (Assumptions)**: AS1: ρ_c-strongly convex, ρ_s-smooth local objectives. AS2: bounded gradient variance σ_u². AS3: bounded gradient norm G². AS4: straggler depth 0pt ~ Uniform{1..L+1} i.i.d. across clients/rounds.

---

### 6. FedOLF (Niu et al., 2025, arXiv:2512.23200)
- **Venue/ID**: arXiv:2512.23200v1
- **Read level**: Full text (method + convergence analysis + experiments)

**Q1 (Lower bound)**: No lower bound. Theorem 1 & 2 give *upper bounds* on convergence to ε-critical point. ε₁ = D(ηL-1) + √(...) / (3-2ηL) for 1/L < η < 3/(2L); ε₂ = D+γ for η ≤ 1/L. D bounds gradient divergence from layer freezing (‖∇f'_k - ∇f_k‖ ≤ D). No class-wide lower bound.

**Q2 (Cross-block borrowing)**: No. "Ordered layer freezing" freezes *bottom* layers, trains top layers. Frozen layers' representations are "borrowed" from server (trained by stronger clients) — but this is *cross-client* (server provides frozen layers), not *intra-client* regression from top to bottom.

**Q3 (Equal-compute tradeoff)**: Not studied.

**Q4 (Full-depth fewer steps beats top-only)**: Not evaluated.

**Q5 (Assumptions)**: A1: L-smoothness. A2: bounded gradient variance γ². A3: bounded freezing divergence D². Non-convex setting.

---

### 7. FeDepth (Zhang et al., 2025, arXiv:2303.04887v3)
- **Venue/ID**: arXiv:2303.04887v3
- **Read level**: Full text (method + experiments)

**Q1 (Lower bound)**: No lower bound. Empirical only. "Partial training strategy" skips first few blocks if too large for memory. Claims early layers learn similar representations (CKA/CCA evidence, Fig 5).

**Q2 (Cross-block borrowing)**: Two strategies: (1) Skip connection from each block to classifier; (2) Auxiliary classifiers per block. Also mm-FeDepth uses *mutual knowledge distillation* (MKD) between full-depth and depth-wise models on capable clients. Differs from C2: MKD is *cross-model* (different submodels on same client), not *intra-client regression* from top-block offset to predict lower-block offset.

**Q3 (Equal-compute tradeoff)**: Not studied.

**Q4 (Full-depth fewer steps beats top-only)**: Not evaluated.

**Q5 (Assumptions)**: Memory-adaptive decomposition (blocks fit memory budget). Sequential block-wise training with skip connections/auxiliary classifiers. Early layers have high CKA similarity across clients.

---

### 8. NeFL (Kang et al., 2024, arXiv:2308.07761)
- **Venue/ID**: arXiv:2308.07761v3
- **Read level**: Full text (method + convergence appendix + experiments)

**Q1 (Lower bound)**: No lower bound. Appendix C provides convergence analysis for non-convex (Theorem in Appendix C-C). Bound depends on "inconsistent parameters" (learnable step sizes, depth-skipped blocks). No irreducible floor.

**Q2 (Cross-block borrowing)**: "Learnable step sizes" s_j compensate for omitted depth blocks (ODE-inspired). Inconsistent parameters (step sizes, width-pruned channels) are averaged *per-submodel-group* (FedAvg), consistent parameters across all groups (NeFedAvg). No intra-client regression from top to bottom.

**Q3 (Equal-compute tradeoff)**: Not studied.

**Q4 (Full-depth fewer steps beats top-only)**: Not evaluated.

**Q5 (Assumptions)**: ODE-inspired residual block scaling. Widthwise (Eckart-Young-Mirsky) + depthwise scaling. Learnable step sizes initialized to 1.

---

### 9. FedRA (Su et al., 2024, arXiv:2311.11227)
- **Venue/ID**: arXiv:2311.11227v2
- **Read level**: Full text (method + convergence + experiments)

**Q1 (Lower bound)**: Theorem 1 gives *upper bound* with Γ* = min_{t,l} Γ_t^l (min clients allocated to layer l). Larger Γ* → smaller bound. In DepthFL/InclusiveFL, Γ* depends only on top layer (few resource-rich clients). FedRA's random allocation increases Γ* for all layers. No *lower* bound / impossibility.

**Q2 (Cross-block borrowing)**: No. Random allocation matrix M ∈ {0,1}^{N×L} assigns random layer subsets per round. Server aggregates LoRA parameters per layer via weighted average over clients that got that layer. No prediction of missing layers.

**Q3 (Equal-compute tradeoff)**: Not studied.

**Q4 (Full-depth fewer steps beats top-only)**: Not evaluated.

**Q5 (Assumptions)**: Transformer with residual connections (LoRA fine-tuning). Lipschitz continuity (h), bounded variance (σ²), bounded heterogeneity (δ²). Random allocation M_ij i.i.d. per round with P(M_ij=1)=L_i/L.

---

### 10. Deng, Qiao, Mahdavi: "Convergence and Stability of Distributed Sub-model Training" (2025, arXiv:2511.06132)
- **Venue/ID**: arXiv:2511.06132v1
- **Read level**: Full text (theory + experiments)

**Q1 (Lower bound)**: Theorems 1-4 give *upper bounds* for random masking (FedAvg+Bernoulli) and rolling masking (FedRolex-style). Residual error terms: convex: (5L/2μ̄+4/L)(2G²+2W²L²)/N Σ d(1-p_i); nonconvex: similar. Residual error vanishes if p_i=1 (full training). *No lower bound* proving this residual is unavoidable for a class of aggregation rules.

**Q2 (Cross-block borrowing)**: No. Random/rolling masking only. No imputation.

**Q3 (Equal-compute tradeoff)**: Not studied.

**Q4 (Full-depth fewer steps beats top-only)**: Not evaluated.

**Q5 (Assumptions)**: Standard: L-smooth, μ-strongly convex (convex case); bounded variance, bounded domain, bounded gradient. Masked heterogeneity σ*² at optimum.

---

### 11. FedRevive (Askin et al., NeurIPS 2026, arXiv:2511.00655)
- **Venue/ID**: NeurIPS 2026, arXiv:2511.00655v3
- **Read level**: Full text (method + experiments)

**Q1 (Lower bound)**: No lower bound. Asynchronous FL with data-free KD to revive stale updates. Not relevant to depth-heterogeneous lower bounds.

**Q2 (Cross-block borrowing)**: No. DFKD uses stale client models as teachers for current server model. Not block-level.

**Q3 (Equal-compute tradeoff)**: Not studied.

**Q4 (Full-depth fewer steps beats top-only)**: Not evaluated.

**Q5 (Assumptions)**: Asynchronous FL, staleness τ_i^t. Meta-learned generator for DFKD. Multi-teacher distillation with class-proportion proxies from early uploads.

---

### 12. DepthFL (Kim et al., ICLR 2023, OpenReview: pf8RIZTMU58)
- **Venue/ID**: ICLR 2023
- **Read level**: Abstract + references from NeFL/FedRA/FeDepth (OpenReview PDF blocked by verification)

**Q1 (Lower bound)**: Not available (not read). NeFL (Appendix) states: "DepthFL uses fixed step sizes set to one and employs distinct classifiers for each submodel." FedRA cites DepthFL as baseline with feature imbalance problem (top layers trained by few clients).

**Q2 (Cross-block borrowing)**: "Mutual self-distillation of knowledge among the classifiers of various depths within a local model" (ICLR abstract). This is *intra-client* distillation across depths — closest to C2 but: (a) uses *classifiers* at each depth, not gradient offsets; (b) distillation loss, not regression on gradient offsets; (c) no (1-R²) error factor analysis.

**Q3 (Equal-compute tradeoff)**: Not in abstract/references.

**Q4 (Full-depth fewer steps beats top-only)**: Not in abstract/references.

**Q5 (Assumptions)**: Depth scaling by pruning deepest layers. Bottleneck layer + independent classifier per submodel. Self-distillation among classifiers.

---

## Verdict per contribution

| Contribution | Closest Prior | Exact Difference | Risk |
|--------------|---------------|------------------|------|
| **C1: Coverage floor (lower bound)** | *None* — Every Parameter Matters (Thm 1/2), SALF (Thm III.1), Deng et al. (Thm 1-4), FedOLF (Thm 1/2) all give *upper bounds* with residual error terms that vanish at full coverage. FedRA (Thm 1) shows Γ* (min coverage) affects upper bound but no lower bound. No paper proves an *irreducible error floor* D_b τ_b² (Σ_{k∉b} π_k² + Π_out²/n_b) for a class of block-wise aggregation rules under a random-effects gradient-offset model. | C1 is a *lower bound* (impossibility) for a *class of aggregation rules* (FedAvg, FedNova, MIFA, FedVARP, per-block momentum/Adam) under a *specific random-effects model of client gradient offsets*. Prior work only gives upper bounds for specific algorithms or shows residual error vanishes with full coverage. | **Low** — No prior lower bound of this form exists. |
| **C2: Cross-block borrowing (regression on gradient offsets)** | DepthFL (self-distillation across depth classifiers), InclusiveFL (momentum distillation from larger clients), FedOLF (frozen bottom layers from server), FeDepth (skip connections / MKD). | C2 predicts a *weak client's missing lower-block gradient offset* from its *own top-block offset* via a *regression fitted across full-depth clients* (cross-client fitting, intra-client prediction). Error factor (1-R²). Prior work: (a) DepthFL: self-distillation among *classifiers* (not gradient offsets), no regression, no R² analysis; (b) InclusiveFL: cross-client (larger→smaller), not intra-client; (c) FedOLF: cross-client (server→weak), frozen layers not predicted; (d) FeDepth: skip connections / MKD, not regression on offsets. | **Medium** — DepthFL's self-distillation is conceptually adjacent (intra-client, across depths). Must clearly differentiate: gradient-offset regression vs. classifier distillation; cross-client fitting vs. self-distillation; (1-R²) factor. |
| **C3: Equal-compute coverage tradeoff** | *None* — No prior work analyzes trading s top-only steps for s/2 full-depth steps at equal compute, or a bias-variance crossover horizon R*. FedRA/DepthFL/InclusiveFL compare heterogeneous vs homogeneous at fixed rounds. FeDepth/NeFL vary depth/width but not step-count tradeoff at fixed compute. | C3 introduces a *compute-equivalent* tradeoff: weak client does s top-only local steps vs s/2 full-depth steps; shows full-depth wins iff averaging horizon R > R* (bias-variance crossover). No prior work formulates or evaluates this. | **Low** — No prior art on equal-compute step tradeoffs in depth-heterogeneous FL. |

---

## Summary

- **Fetches**: 12 papers (11 full texts + 1 abstract), 5 search queries.
- **STOP FLAG**: none — no prior work proves C1, C2, or C3.
- **C1 verdict**: Novel lower bound for a class of aggregation rules under random-effects gradient-offset model. Risk: Low.
- **C2 verdict**: Cross-client regression on gradient offsets (intra-client prediction, (1-R²) factor) differs from DepthFL's self-distillation on classifiers, InclusiveFL's cross-client momentum, FedOLF's frozen-layer borrowing. Risk: Medium (DepthFL is closest conceptually).
- **C3 verdict**: Equal-compute step tradeoff with bias-variance crossover horizon R* is unstudied. Risk: Low.