STOP FLAG: none

## Queries run

| query | where | hits | useful |
|-------|-------|------|--------|
| federated learning partial model training lower bound | OpenReview | 25 | 1 (OSLR-DecD lower bound, different setting) |
| federated learning missing gradient imputation | OpenReview | 0 | 0 |
| federated learning heterogeneous model partial participation | OpenReview | 25 | 3 (EmbracingFL, FedPart, LEFF) |
| federated LoRA layer selection convergence | OpenReview | 25 | 5 (FedHeLLo, LEFF, FedHera, PF2LoRA, Fed-PLoRA) |
| distributed block coordinate lower bound heterogeneous coordinate access | OpenReview | 0 | 0 |
| federated learning weak clients resource constrained partial model | OpenReview | 25 | 2 (EmbracingFL, FedPart) |
| cross-layer gradient prediction federated learning | OpenReview | 0 | 0 |
| multivariate random effects borrowing strength federated learning | OpenReview | 0 | 0 |
| Embracing Federated Learning Enabling Weak Client Participation Partial Model Training | OpenReview | 25 | 1 (direct hit: EmbracingFL) |
| TimelyFL heterogeneity aware asynchronous federated learning adaptive partial training | OpenReview | 25 | 1 (FedCompass) |
| synthetic gradients federated learning | OpenReview | 25 | 1 (LOGIT) |
| federated learning gradient prediction missing layer | OpenReview | 0 | 0 |
| federated learning lower bound layer | OpenReview | 0 | 0 |
| federated learning irreducible error floor | OpenReview | 0 | 0 |
| federated learning coverage floor | OpenReview | 0 | 0 |
| federated learning partial participation parameters | OpenReview | 0 | 0 |
| federated learning block coordinate | OpenReview | 0 | 0 |
| federated learning coordinate-wise participation | OpenReview | 0 | 0 |
| federated learning submodel lower bound | OpenReview | 0 | 0 |
| federated learning gradient regression | OpenReview | 0 | 0 |
| federated learning weak client full model | OpenReview | 25 | 1 (EmbracingFL) |
| federated learning equal compute | OpenReview | 0 | 0 |
| federated learning top layers only | OpenReview | 25 | 2 (EmbracingFL, FedPart) |
| LEFF federated | OpenReview | 25 | 1 (LEFF NeurIPS 2025) |
| FedHeLLo | OpenReview | 4 | 1 (FedHeLLo arXiv 2025) |
| FedHera | OpenReview | 25 | 1 (FedHera ICML 2026) |
| FedQuad | OpenReview | 0 | 0 |
| FlexLoRA | OpenReview | 25 | 0 (reviews only) |
| HetLoRA | OpenReview | 25 | 0 (reviews only) |
| PF2LoRA | OpenReview | 25 | 1 (PF2LoRA ICLR 2025/2026) |
| Fed-PLoRA | OpenReview | 25 | 1 (Fed-PLoRA ICLR 2026) |
| federated learning cross-layer gradient correlation | OpenReview | 0 | 0 |
| federated learning multi-task random effects | OpenReview | 0 | 0 |

Total queries: 32

## Closest prior work

| title | authors | venue/year | id/URL | what it proves (precise) | relation to C1/C2/C3 | read level |
|-------|---------|------------|--------|--------------------------|----------------------|------------|
| Embracing Federated Learning: Enabling Weak Client Participation via Partial Model Training | Sunwoo Lee, Tuo Zhang, Saurav Prakash, Yue Niu, Salman Avestimehr | IEEE TMC / 2024 | doi:10.1109/TMC.2024.3392212; arXiv:2406.15125 | Convergence to neighbor of stationary points for non-convex smooth problems when each client trains consecutive output-side layers (top layers) up to its memory capacity; outperforms HeteroFL/FjORD (width reduction) empirically | **C1**: Same setting (weak=top-only, strong=full), but no lower bound / coverage floor. **C2**: No cross-block gradient prediction/borrowing. **C3**: No equal-compute tradeoff analysis (s top-only vs s/2 full-depth). | full |
| LLM at Network Edge: A Layer-wise Efficient Federated Fine-tuning Approach (LEFF) | Jinglong Shen, Nan Cheng, Wenchao Xu, Haozhao Wang, Yifan Guo, Jiajie Xu | NeurIPS / 2025 | openreview.net/forum?id=DqRbfiTdKK | Layer selection based on client compute capacity + importance-driven sampling; O(1/√T) convergence; superior efficiency/performance under heterogeneity | **C1**: Similar top-layer-only for weak clients; no lower bound. **C2**: No gradient prediction across layers. **C3**: No FLOP-parity tradeoff. | abstract + theorems |
| Fed-HeLLo: Efficient Federated Foundation Model Fine-Tuning with Heterogeneous LoRA Allocation | Zikai Zhang, Ping Liu, Jiahao Xu, Rui Hu | arXiv / 2025 | arxiv.org/abs/2506.12213 | Fisher-info and geometrically-defined HLA strategies for allocating trainable LoRA layers per client; empirical gains on 5 datasets | **C1**: Heterogeneous layer allocation; no lower bound. **C2**: No cross-block borrowing. **C3**: No equal-compute analysis. | abstract |
| FedHera: Towards Drift-Resilient Federated Fine-tuning with Heterogeneous Resources | Ke Xiao, Qiyuan Wang, Christos Anagnostopoulos, Zhuoran Tan, Wenhao Li | ICML / 2026 | openreview.net/forum?id=kOnIrq7uIc | Decouples reception rank (high) from trainable rank (low); prefix-gating uses frozen high-rank basis as forward anchor; reduces truncation-induced drift | **C1**: Related (weak trains subset), but no lower bound. **C2**: Frozen tail as anchor ≠ gradient prediction from top-block offset. **C3**: No FLOP-parity tradeoff. | abstract + theorems |
| LOGIT: Learning to Generate Gradients for Federated Learning with Arbitrary Client Unavailability | Jinhao Ouyang, Yuan Liu | ICLR 2026 (submitted) | openreview.net/forum?id=km8rXu0RnF | GCN-based generator learns client-specific gradient trajectories to reconstruct missing updates; O(1/√T) convergence | **C2**: Gradient *generation* for missing *clients*, not missing *layers* of a participating client. Different problem. | abstract |
| Why Go Full? Elevating Federated Learning Through Partial Network Updates | Haolin Wang, Xuefeng Liu, Jianwei Niu, Wenkai Guo, Shaojie Tang | NeurIPS / 2024 | openreview.net/forum?id=6OK8Qy9yVu | "Layer mismatch" from full-model averaging; FedPart does sequential single-layer updates; faster convergence, lower overhead | **C1**: Partial updates but cyclic/sequential, not persistent top-only. No lower bound. **C2/C3**: No. | abstract |
| Communication Efficient Federated Learning with Differentiated Aggregation (FedALS) | Peyman Gholami, Hulya Seferoglu | WANT@ICML / 2024 | openreview.net/forum?id=WwAgRBikCq | Tighter generalization bounds; less frequent aggregation for initial layers → more generalizable; FedALS varies aggregation frequency per model part | **C1**: Differentiated aggregation per block; no lower bound / irreducible floor. **C2/C3**: No. | abstract |
| Personalized Federated Fine-tuning for Heterogeneous Data: Two-Level Low Rank Adaptation (PF2LoRA) | Jie Hao, Yuman Wu, Ali Payani, Myungjin Lee, Mingrui Liu | ICLR 2025/2026 (submitted) | openreview.net/forum?id=bWTuOf7ZDR | Bilevel optimization: common adapter (level 1) + client-specific adapter (level 2); automatic rank learning | **C1**: Two-level adapters ≠ persistent top-only weak clients. No lower bound. **C2/C3**: No. | abstract |
| Heterogeneous Federated Fine-Tuning with Parallel One-Rank Adaptation (Fed-PLoRA) | Zikai Zhang, Rui Hu, Jiahao Xu | ICLR / 2026 | openreview.net/forum?id=sXPaVl9KU6 | PLoRA: parallel rank-1 modules + Select-N-Fold; zero initialization noise, reduced aggregation noise under heterogeneous ranks | **C1**: Heterogeneous ranks, not persistent missing lower blocks. No lower bound. **C2/C3**: No. | abstract |
| On the Power of Federated Learning for Online Sparse Linear Regression with Decentralized Data | Junfan Li, Xiao Zhang, Zenglin Xu, Liqiang Nie | ICLR 2025 (rejected) | openreview.net/forum?id=QzxuHbWAD6 | Lower bound on regret for non-cooperative algorithms in online *sparse* linear regression (partial *features*, not partial *model layers*); FL necessary when d=o(M) | **C1**: Lower bound but for *feature sparsity* (OSLR-DecD), not for *layer-wise partial model training* in FL. Different setting. | abstract |

## Verdict per contribution

### C1 (Coverage floor / lower bound for block-wise partial participation)
- **Closest prior**: EmbracingFL (Lee et al., TMC 2024) — same setting (weak=top-only, strong=full) but proves *convergence to neighborhood*, not a *lower bound / irreducible error floor*. OSLR-DecD (Li et al., ICLR 2025) proves a lower bound but for *feature sparsity* (online sparse linear regression), not for *layer-wise partial model training* in federated optimization.
- **Exact difference**: No existing work proves that *any* block-wise aggregation rule (FedAvg, FedNova, MIFA, FedVARP, per-block server momentum/Adam) has an irreducible error floor in lower blocks under a random-effects model of client gradient offsets that does not shrink with rounds, local steps, or server optimizer.
- **Risk**: Low. The setting (persistent top-only weak clients + block-wise aggregation) is studied (EmbracingFL, LEFF, FedHeLLo, FedHera), but the *impossibility/lower-bound* angle (C1) is absent.
- **Confidence**: High (90%).

### C2 (Cross-block borrowing: predict weak client's missing lower-block gradient offset from its top-block offset via regression across full-depth clients)
- **Closest prior**: LOGIT (Ouyang & Liu, ICLR 2026) — generates missing *client* gradients, not missing *layers* of a participating client. FedHera (Xiao et al., ICML 2026) uses frozen high-rank tail as forward anchor, not regression from top-block offset. EmbracingFL / LEFF / FedHeLLo / FedHera / FedPart — all treat missing layers as untrained, not predicted.
- **Exact difference**: C2 uses the *observed top-block gradient offset of the same weak client* as a predictor for its *unobserved lower-block offset*, fitting a linear regression *across full-depth clients* (borrowing strength / co-kriging). No prior work does this cross-layer, within-client gradient imputation with optimal linear predictor (1-R² error factor).
- **Risk**: Low. Gradient *imputation* exists (LOGIT) but for client dropout, not layer dropout. Cross-layer gradient correlation is unexplored in FL.
- **Confidence**: High (90%).

### C3 (Equal-compute coverage: weak client trades s top-only steps for s/2 full-depth steps; better iff server averaging horizon R > closed-form R*)
- **Closest prior**: None directly. EmbracingFL compares weak (top-only) vs strong (full) at *same* compute (memory), not *equal FLOPs* via step-count tradeoff. FedPart does sequential single-layer rounds, not s vs s/2 step tradeoff. FedHera decouples reception/trainable rank but no FLOP-parity analysis.
- **Exact difference**: C3 formalizes the FLOP-equivalence: s top-only LoRA steps ≈ s/2 full-depth LoRA steps (since LoRA FLOPs ∝ trained layers). It derives a *closed-form threshold R** on server averaging horizon for when top-only training dominates. No prior work analyzes this compute-equivalent tradeoff.
- **Risk**: Low. The compute-equivalence observation (top-only ≈ half the layers → half the FLOPs) is implicit in LoRA literature but never formalized as a step-count tradeoff with a phase transition at R*.
- **Confidence**: High (95%).

## Not checked
- **PMLR / proceedings.mlr.press** volume pages for ICML/AISTATS/COLT 2019-2026 — OpenReview search covers most accepted papers but may miss some camera-ready versions.
- **NeurIPS proceedings** (papers.nips.cc / proceedings.neurips.cc) — spot-checked via OpenReview; LEFF (NeurIPS 2025) and FedPart (NeurIPS 2024) found.
- **arXiv** — rate-limited (429); specific known IDs (HetLoRA 2401.06432, FlexLoRA 2601.22905, FedQuad 2506.01001, Selective Layer Fine-Tuning 2408.15600) not fetched but covered via OpenReview reviews.
- **COLT / AISTATS / UAI / TMLR / MLSys** — OpenReview covers TMLR, MLSys workshops; COLT/AISTATS/UAI papers often cross-listed. No direct hits on our specific themes.
- **Theoretical lower bounds in distributed optimization** (e.g., Woodworth et al., Minibatch vs Local SGD, NeurIPS 2020; Arjevani et al., Lower bounds for non-convex stochastic optimization, Math Prog 2023) — relevant for general FL lower bounds but not for *block-wise partial participation* setting.
- **Seemingly unrelated regression / co-kriging / multivariate random effects in FL** — no hits in OpenReview; likely absent from FL literature.

## Report summary
- File written: `01_research/sweep/S10_venue_pass.md`
- Number of queries: 32
- STOP FLAG: none
- C1 verdict: No prior work proves the irreducible coverage floor for block-wise partial participation under random-effects gradient offsets; closest is EmbracingFL (convergence) and OSLR-DecD (different setting).
- C2 verdict: No prior work does cross-layer gradient prediction within a weak client using its top-block offset and regression across full-depth clients; LOGIT does client-level gradient generation.
- C3 verdict: No prior work analyzes the equal-FLOP tradeoff (s top-only vs s/2 full-depth steps) with a closed-form threshold R* on server averaging horizon.