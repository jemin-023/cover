# B. Heterogeneous compute: ranks, widths, depths, forward-only devices

✔ = read in the paper during this research; ○ = prior knowledge / abstract only.

---

## What compute actually costs on a weak device (adapter fine-tuning)

For a transformer with LoRA, the per-step cost is dominated by the frozen backbone:
- forward ≈ 2·N·T FLOPs (N params, T tokens); backward ≈ 2× forward **through every layer above the
  lowest trainable one**; adapter weight-gradients are negligible;
- activation memory is needed only for layers at or above the lowest trainable layer.

Consequences used in our design:
1. **Rank heterogeneity saves almost no compute** (it mainly saves communication and optimizer state).
2. **Depth truncation is the real lever.** If a device trains adapters only in the top L_k layers, it
   runs the lower layers under `no_grad` and backpropagates only through L_k layers. Cost goes from
   ≈3F to ≈F(1 + 2L_k/L_total). The lowest trained layer sets the cost, so top-L_k is the
   compute-optimal pattern; random layer subsets are not.
3. Fewer local steps or smaller batches are the other levers; they change **measurement precision**,
   which CHORUS models explicitly (σ_k²).
4. Forward-only (zeroth-order) training removes backward cost and activation memory entirely, at the
   price of much noisier updates.

---

## Rank-heterogeneous LoRA

### HetLoRA — Cho et al., EMNLP 2024 (arXiv 2401.06432) ✔
- Client k uses rank r_k; server sends the first r_k columns/rows of the global B̄, Ā.
- Local **rank self-pruning** regulariser `λ‖B_{:,γr_k:r_k}‖‖A_{γr_k:r_k,:}‖`.
- **Sparsity-weighted aggregation:** `p_k = ‖B_kA_k‖_F / Σ_j ‖B_jA_j‖_F` (larger-norm updates get more weight).
- PaLM-2 XXS/XS, MSC and Reddit; HetLoRA ≈ full fine-tuning; homogeneous high rank overfits quickly,
  homogeneous low rank is slow.
- **Caution for our PS:** norm-proportional weights *reward* large updates, so a client that runs
  many steps (data-rich/strong) gains influence. This is one of the "quiet" channels in `02_math/02`.

### FlexLoRA — Bai et al., NeurIPS 2024 (arXiv 2402.11505) ✔
- Each client forms `W_k = s B_k A_k`; server averages `W_g = Σ n_k W_k / Σ n_k` (data-size weights), then
  truncated SVD redistributes rank-r_k factors: `B_g^k = U_{:r_k} Σ_{:r_k}/s`, `A_g^k = V_{:r_k}^T`.
- Fixes the "bucket effect" (strong clients held back by the weakest). Thousands of clients, generalisation bound.
- **For us:** nested truncation of one SVD is a good way to give weak devices "the most important
  directions". Data-size weighting is still FedAvg's.

### FLoRA (stacking) — see `A_*.md`. Handles heterogeneous ranks exactly.
### Fed-PLoRA (ICLR 2026) — parallel rank-1 modules + Select-N-Fold. See `A_*.md`.
### Fed-pilot — arXiv 2410.10200 ○ — optimises LoRA allocation (which layers/ranks) under device budgets (knapsack-style).

## Width / sub-model heterogeneity (pre-LLM)
- **HeteroFL** — Diao, Ding, Tarokh, ICLR 2021 (arXiv 2010.01264) ○: width-scaled sub-models; each
  parameter is averaged over the clients that hold it ("coverage-normalised averaging").
- **FjORD / Ordered Dropout** — Horváth et al., NeurIPS 2021 (arXiv 2102.13451) ○: nested sub-models
  (the first p-fraction of units), so every weak model is a prefix of the strong one.
- **FedRolex** — Alam et al., NeurIPS 2022 ○: rolling sub-model windows so every parameter is trained by
  weak clients over time.

## Depth / layer heterogeneity
- **FedRA** — Su, Li, Xue, ECCV 2024 (arXiv 2311.11227) ✔: each round, a random allocation matrix gives
  resource-limited clients a subset of layers to tune; server writes parameters back by layer. Vision only.
- **InclusiveFL** (Liu et al., KDD 2022) ○ and **DepthFL** (Kim et al., ICLR 2023) ○: weak devices get
  shallower models; distillation transfers knowledge between depths.
- **For us:** we keep the *full* forward pass on every device (frozen, cheap) and truncate only the backward
  pass ("train top L_k layers"). Missing layers are then **missing measurements** for those blocks; CHORUS
  handles them exactly like a dropout, block by block.

## Forward-only (zeroth-order / forward-mode) devices
- **MeZO** — Malladi et al., NeurIPS 2023 (arXiv 2305.17333) ✔(abstract): in-place SPSA, inference-level
  memory, works with LoRA/prefix tuning; up to 12× memory reduction. Its analysis argues the slowdown depends
  on an effective (Hessian) rank rather than the raw dimension (○ verify section).
- **FedKSeed** — Qin et al., ICML 2024 (arXiv 2312.06353) ✔(abstract): federated ZO full-parameter tuning,
  shared finite seed pool, uplink = (seed id, scalar) pairs, < 18 KB/round; probability-differentiated seeds.
- **FwdLLM** — Xu et al., USENIX ATC 2024 (arXiv 2308.13894) ✔(abstract): backprop-free "perturbed inferences"
  on phones combined with PEFT; adaptive load allocation; discriminative sampling of perturbations.
- **Spry** — Panchal et al., NeurIPS 2024 (arXiv 2405.15551) ✔(abstract): forward-mode AD, trainable weights
  split across clients; unbiased under homogeneous data, biased under heterogeneity; 1.4–7.1× memory reduction.
- **ZorBA** — arXiv 2603.04436 (2026) ✔(abstract): ZO federated tuning with heterogeneous block activation,
  up to 62% VRAM reduction.
- **HERON-SFL** — arXiv 2601.09076 ○: ZO on clients + FO on server (split FL).
- **For us (optional Tier-0 device):** in the r×r core space the dimension is tiny (e.g. 12 layers × 4 modules
  × 16² ≈ 12k). ZO estimator variance grows with dimension, so ZO becomes viable there. A ZO device's update
  is just a very noisy measurement, which CHORUS weights automatically through its reported σ².

---

## Take-aways
- Every heterogeneity mechanism (rank, width, depth, steps, batch, ZO) changes either **which blocks a
  device measures** or **how precisely**. A single aggregation rule that consumes (block coverage,
  precision) can therefore serve all of them. This is the unifying view behind CHORUS.
- The literature's aggregation weights for heterogeneous clients are ad hoc: data size (FlexLoRA),
  update norm (HetLoRA), coverage counts (HeteroFL, FedRA). None of them is derived from an estimation
  objective, and none bounds influence.
