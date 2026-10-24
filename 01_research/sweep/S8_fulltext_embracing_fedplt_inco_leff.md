STOP FLAG: none

## Fetches run

1. `https://arxiv.org/html/2406.15125` – EmbracingFL (Lee et al., 2024) – full HTML (Theorem 1, Remarks 1–2, Sec 3.3)
2. `https://arxiv.org/html/2605.02337` – FedPLT (Dabaja & El-Azouzi, 2026) – full HTML (Sec V Convergence Analysis, Theorems V.2–V.4, Sec VII Efficiency)
3. `https://arxiv.org/html/2308.11464v2` – InCo (Chan et al., 2024) – full HTML (Sec 3.2–3.3, Sec 4 Theorems 4.5–4.7, Appendix D)
4. `http://export.arxiv.org/api/query?search_query=ti:"Layer-wise+Efficient+Federated"+OR+(all:LEFF+AND+all:federated)` – arXiv API search – 0 results
5. `https://proceedings.neurips.cc/paper_files/paper/2025/hash/972ce3dca0f2d4a6f4bffbec859dae78-Abstract-Conference.html` – LEFF (NeurIPS 2025) – abstract page only
6. `https://r.jina.ai/https://proceedings.neurips.cc/paper_files/paper/2025/file/972ce3dca0f2d4a6f4bffbec859dae78-Paper-Conference.pdf` – LEFF full text via jina.ai extractor – full paper (Sec 4 Convergence, Theorem 1 Eq 62, Tables 4–7, Appendix B proof)

## Paper-by-paper

### 1. EmbracingFL — arXiv:2406.15125v1 (Lee, Zhang, Prakash, Niu, Avestimehr) — read level: full

**Q1 (lower bound?):** NO. Only an UPPER bound for its own method.  
**Quote (Theorem 1, Eq 2):**  
`1/T ∑_{t=0}^{T-1} 𝔼[‖∇F(x_t)‖²] ≤ 14/(3Tητ) (F(x_0)-F(x*)) + (7L_yη/(3s) + 16L_y²η²(τ-1)/3) σ_y² + (14/(3s) + 64L_y²η²τ(τ-1)/3) σ̄_y² + (7L_zη/(3m) + 8L_z²η²(τ-1)/3) σ_z² + (32L_z²η²τ(τ-1)/3) σ̄_z²`  
**Remark 1:** “Our analysis shows that the average magnitude of the gradient is bounded by a constant… The convergence is also guaranteed regardless of how many weak clients participate… regardless of how many layers are assigned to them.”  
**Remark 2:** “The heterogeneous partial model training method causes a sub-linear speedup… the 14/(3s) σ̄_y term… ends up dominating all the other terms as T increases. This implies that the model converges to a certain region close to a stationary point rather than the exact point. The more the strong clients, the closer the model approaches to the exact minimum.”

**Q2 (cross-block borrowing?):** NO. Weak clients only train top layers (z); bottom layers (y) are trained by strong clients only and averaged only across strong clients (Eq in Sec 3.1: `y_{t+1} = y_t - η/s ∑_{i=1}^s ∑ ∇f(y)`). No imputation/regression of missing lower-block gradients from top-block observations.

**Q3 (equal-compute tradeoff?):** NO. No notion of trading top-only steps for fewer full-depth steps at equal compute. The cost model does not compare `s` top-only vs `s/2` full-depth; it only analyzes convergence with fixed τ local steps.

**Q4 (experiment: weak full-depth beats top-only at equal compute?):** NO. Experiments (Tables 2–7) compare EmbracingFL (weak = top-only) vs width-reduction baselines; no experiment where weak clients train full depth with fewer steps.

**Q5 (theory assumptions):** Non-convex smooth (Assumptions 1–3): L_k-smooth per partition, unbiased stochastic gradient, bounded variance (σ_k², σ̄_k²). No convexity, full participation assumed (all m clients every round), per-layer heterogeneity via σ̄_y, σ̄_z.

---

### 2. FedPLT — arXiv:2605.02337v1 (Dabaja, El-Azouzi) — read level: full

**Q1 (lower bound?):** NO. Only UPPER bounds for its own method.  
**Quote (Corollary V.3, constant step size):** `D^t ≤ (1-zη)^t D^0 + ηB/z` — “converges geometrically to a neighborhood of W*, with asymptotic error floor ηB/z”.  
**Quote (Corollary V.4, decaying step size):** `D^t = O(1/t)` — “converges sublinearly to the exact optimum, with vanishing error over time”.  
**Proposition V.1:** Recursion `D^{t+1} ≤ (1-zη^t)D^t + (η^t)²B` where z = effective contraction, B = noise/heterogeneity/masking aggregate.

**Q2 (cross-block borrowing?):** NO. Clients train assigned sub-layers (fixed partition per client). Server aggregates per sub-layer. No regression/distillation from observed to missing blocks. The “masked gradient alignment” assumption (Assumption 2) requires alignment between masked and full gradients, but does not predict missing blocks.

**Q3 (equal-compute tradeoff?):** NO. Efficiency analysis (Sec VII) gives computation cost `Ξ_k^{plt} = (α + β r_k)τP` with β≈2α, showing backward cost scales with r_k. But no comparison of “s top-only steps vs s/2 full-depth steps” or bias-variance crossover threshold R*.

**Q4 (experiment: weak full-depth beats top-only at equal compute?):** NO. Experiments (Sec VIII) compare FedPLT (various r_k) vs FedAvg, FedPMT, HeteroFL, FedRolex, FedDrop; no equal-compute full-depth-vs-top-only ablation.

**Q5 (theory assumptions):** Strong convexity (Assumption 1), Masked Gradient Alignment (Assumption 2: `⟨∇_M F(w), ∇F(w)⟩ ≥ γ‖∇_M F(w)‖²`), bounded variance (Assumptions 3–6), bounded heterogeneity. Full participation in convergence analysis; client sampling added later (Sec VI).

---

### 3. InCo — arXiv:2308.11464v2 (Chan, Zhou, Zhao, Jiang, Ngai) — read level: full

**Q1 (lower bound?):** NO. Only UPPER bounds for its own method (InCo Aggregation).  
**Quote (Theorem 4.5, per-round drift):** `𝔼[L_{t+1,0}] ≤ 𝔼[L_{t,0}] - (η - Lη²/2)∑‖∇L_{t,e}‖² + LEη²σ²/2 + 2η(Γ+ρ²) + Lη²(2ρ²+σ²+Γ)`  
**Quote (Theorem 4.7, non-convex rate):** `T = 2κ / (Eη((2-Lη)ε - 3Lησ² - 2(2+Lη)Γ - 4(1+Lη)ρ²))` rounds to reach `1/(TE)∑𝔼[‖∇L_{t,e}‖²] ≤ ε`.

**Q2 (cross-block borrowing?):** YES — **Internal Cross-layer Gradients (InCo)**.  
**Quote (Sec 3.2):** “When a server model updates the deep layers, we combine and refine the gradients from these layers with the gradients from the shallower layers to obtain appropriately updated gradients.”  
**Quote (Theorem 3.1, Eq 2):** `g_opt^t = { g_k^t if β≥0; g_k^t - θ^t g_0^t if β<0 }` where `g_0^t` = shallow layer gradient, `g_k^t` = deep layer gradient, `θ^t = β/α`, `α = (g_0^t)^T g_0^t`, `β = (g_0^t)^T g_k^t`.  
**Difference from C2:** InCo uses **intra-model** shallow→deep gradient mixing *on the server* (same model’s Layer 0 + Layer k). C2 uses **inter-client** regression: fit a linear predictor across *full-depth clients* to predict a *weak client’s* missing lower-block offset from its *own observed top-block offset*. InCo does not condition on a weak client’s observed top-block; it mixes the server’s own shallow and deep gradients. C2’s predictor is optimal among linear predictors with error factor (1−R²); InCo solves a convex program per layer per round with no R² notion.

**Q3 (equal-compute tradeoff?):** NO. No step-tradeoff or cost model linking lowest trained layer to backprop cost.

**Q4 (experiment: weak full-depth beats top-only at equal compute?):** NO. Experiments (Sec 5, Tables 2–3) add InCo to heterogeneous baselines (HeteroFL, InclusiveFL, FedRolex, ScaleFL); no equal-compute full-depth-vs-top-only comparison.

**Q5 (theory assumptions):** Non-convex (Assumptions 4.1–4.4): L-Lipschitz smooth, unbiased gradient + bounded variance (σ²), bounded gradient expectation (ρ), bounded gradient covariance (Γ). Full participation (100 clients, sample ratio 0.1). No convexity; heterogeneity via ζ² (Assumption 3 in appendix) and Γ.

---

### 4. LEFF — NeurIPS 2025 (Shen, Cheng, Xu, Wang, Guo, Xu) — read level: full (via jina.ai extractor)

**Q1 (lower bound?):** NO. Only UPPER bound with error floor for its own method.  
**Quote (Theorem 1, Eq 62):**  
`1/T ∑_{t=0}^{T-1} 𝔼[‖∇F(Θ_g,t)‖²] ≤ C₈(F(Θ_g,0)-F*)/(ηKT) + C₉(Δ̄² + ζ² + σ²/K) + C₁₀ ηK (σ² + Δ̄² + ζ²)`  
**Text:** “This result shows that the average squared gradient norm converges to an error floor determined by the data heterogeneity (ζ²), stochastic gradient noise (σ²/K), average model approximation error (Δ̄²), and the chosen learning rate (η), at a rate of O(1/T).”  
**Note:** Δ̄² is the *model approximation error* from layer selection + compression — the direct analogue of C1’s “irreducible error floor” but derived as an *upper-bound residual*, not a *lower-bound impossibility* for a class of rules.

**Q2 (cross-block borrowing?):** NO. LEFF selects layers by importance (server-side proxy distillation) and compresses other layers; clients fine-tune only selected layers. No regression from a weak client’s observed top layers to its missing lower layers. The server distills *global* knowledge into compressed layers, not per-client imputation.

**Q3 (equal-compute tradeoff?):** NO. Efficiency analysis (App C.2, Table 5) reports trainable params & peak GPU memory; notes β≈2α implicitly (backward ≈ 2× forward). But no “s top-only steps vs s/2 full-depth steps” tradeoff or closed-form R* threshold.

**Q4 (experiment: weak full-depth beats top-only at equal compute?):** NO. Experiments (Sec 5, App C.1, C.5) compare LEFF vs FedAvg, FedLoRA, FedBitFit, SLoRA, FLoRA, FlexLoRA on GLUE/E2E/MMLU; no equal-compute full-depth-vs-top-only ablation.

**Q5 (theory assumptions):** Assumptions 1–4 (Sec 4.1): L-smoothness, unbiased gradient + bounded variance (σ²), bounded heterogeneity (ζ²), bounded model approximation error (Δ²ᵢ,ₜ). Layer sampling distribution p_i; K local steps; compression error bounded. Non-convex; full participation in analysis (N clients, A sampled per round).

---

## Verdict per contribution

### C1 (coverage floor — lower bound for any per-block aggregation rule)
- **Closest prior:** LEFF Theorem 1 (Eq 62) gives an *upper-bound error floor* containing ζ² (heterogeneity), σ²/K (variance), Δ̄² (approximation error from layer selection). EmbracingFL Remark 2 identifies a `14/(3s) σ̄_y²` floor from strong-client-only layers. FedPLT Corollary V.3 gives `ηB/z` floor with B containing masking terms. InCo Theorem 4.7 gives O(1/T) rate with constants depending on Γ, ρ, ζ.
- **Exact difference:** All four papers prove **upper bounds for their specific methods** (convergence *to* a neighborhood). **None proves a lower bound (impossibility) for a *class* of aggregation rules** (FedAvg, FedNova, MIFA, FedVARP, per-block momentum/Adam). C1’s claim is a *lower bound*: any rule whose block-b update depends only on block-b reports of clients training block b *must* incur `D_b τ_b² (∑_{k∉train b} π_k² + Π_out²/n_b)` — this is structurally different (random-effects model of client gradient offsets, explicit Π_out²/n_b term, does not shrink with rounds/local-steps/server-optimizer).
- **Risk:** **LOW**. No prior paper states or proves such a lower bound. The “error floor” language in LEFF/EmbracingFL/FedPLT refers to their own method’s upper-bound residual, not a class-wide impossibility.

### C2 (cross-block borrowing — regression from full-depth clients to impute weak client’s missing blocks)
- **Closest prior:** **InCo Theorem 3.1** (cross-layer gradients: `g_k^t - θ^t g_0^t`). This is the only paper that mixes shallow and deep gradients.
- **Exact difference:** InCo mixes **the server’s own shallow (Layer 0) and deep (Layer k) gradients** via a convex program per layer per round. C2 fits a **linear regression across *full-depth clients*** to predict *a specific weak client’s* missing lower-block gradient offset *from that weak client’s own observed top-block offset*. InCo = intra-model, server-side, same-client gradients; C2 = inter-client, per-weak-client, regression with (1−R²) optimality. No prior paper does inter-client regression for missing-block imputation.
- **Risk:** **LOW**. InCo’s mechanism is fundamentally different (shallow→deep within one model vs. across-clients regression for a weak client).

### C3 (equal-compute coverage — s top-only vs s/2 full-depth, bias-variance crossover R*)
- **Closest prior:** **FedPLT Sec VII** (computation cost `Ξ_k^{plt} = (α+βr_k)τP` with β≈2α) and **LEFF Table 5** (peak GPU memory for partial vs full). Both note backward ≈ 2× forward.
- **Exact difference:** FedPLT/LEFF quantify *per-round* computation reduction from partial training. **None** formulates the *tradeoff*: “a weak client trades s top-only steps for s/2 full-depth steps (full-depth LoRA backprop costs ~2× top-only); better iff server’s averaging horizon R exceeds closed-form R*”. This is a *round-level* bias-variance crossover (fewer rounds of higher-quality updates vs more rounds of lower-quality updates), not a per-round FLOP count.
- **Risk:** **LOW**. The cost-model ingredient (2× backprop) appears in FedPLT/LEFF, but the *tradeoff theorem* with R* is absent.

---

**Summary (max 10 lines):**  
File written: `01_research/sweep/S8_fulltext_embracing_fedplt_inco_leff.md`  
Fetches: 6 (4 full papers + 2 search/meta)  
STOP FLAG: none  
C1: LOW risk — no prior lower bound for a class of rules; only upper-bound error floors for specific methods (LEFF Δ̄², EmbracingFL σ̄_y², FedPLT ηB/z).  
C2: LOW risk — InCo does intra-model shallow→deep mixing (Thm 3.1), not inter-client regression for weak-client imputation.  
C3: LOW risk — FedPLT/LEFF note 2× backprop cost but no s vs s/2 step tradeoff or R* threshold.