# F. LoRA parameterisations (centralised background)

✔ = read during this research; ○ = prior knowledge.

| Method | Update ΔW | Trainable | Key point | Relevance |
|---|---|---|---|---|
| **LoRA** — Hu et al., ICLR 2022 (arXiv 2106.09685) ○ | `(α/r) B A`, B=0, A random | A, B | baseline | product ⇒ inexact FedAvg |
| **rsLoRA** — Kalajdzievski 2023 (arXiv 2312.03732) ○ | `(α/√r) B A` | A, B | rank-stable scaling | SFed-LoRA adds √N for federation |
| **LoRA+** — Hayou, Ghosh, Yu, ICML 2024 (arXiv 2402.12354) ○ | as LoRA | A, B | larger LR for B than A | factor roles differ (cf. FedSA-LoRA) |
| **DoRA** — Liu et al., ICML 2024 (arXiv 2402.09353) ○ | magnitude × direction | m, A, B | decomposed | non-linear in params |
| **AdaLoRA** — Zhang et al., ICLR 2023 (arXiv 2303.10512) ○ | `P Λ Q` (SVD-like) | P, Λ, Q | prunes singular values | importance-ordered ranks |
| **PiSSA** — Meng, Wang, Zhang, NeurIPS 2024 (arXiv 2404.02948) ○ | init A, B from top singular parts of W₀ | A, B | faster convergence | SVD-based init |
| **VeRA** — Kopiczko et al., ICLR 2024 (arXiv 2310.11454) ○ | `Λ_b B Λ_d A`, shared frozen random A, B | scaling vectors | tiny trainable set | linear in trainables ⇒ exact |
| **LoRA-XS** — Bałazy et al., ECAI 2025 (arXiv 2405.17604) ✔(abstract) | `U_r Σ_r R V_rᵀ` from SVD(W₀) | R (r×r) | >100× fewer params than LoRA at 7B | linear ⇒ exact |
| **LoRA-SB** — Ponkshe et al. (arXiv 2411.19557) ✔ (full text) | `B R A`, B, A from SVD of approx. first full-FT step | R (r×r) | best rank-r approximation of the first update; scale-free | basis of Fed-SB |

## LoRA-SB initialisation (✔ from the paper)
- `ΔW_avg = −η · sign(Σ_i ∇_W ℒ(W₀, x_i))` over ≈ 1/1000 of the training set (an AdamW-first-step proxy).
- `SVD(ΔW_avg) = U S Vᵀ` ⇒ `B = U[:, :r]`, `A = V[:r, :]` (i.e. V_rᵀ), `R = S[:r,:r]/s` (s = 1 ⇒ `R = S_r`).
  Equivalent: `B = U_r S_r`, `A = V_rᵀ`, `R = I/s`.
- With orthonormal B, A: `g_R = s Bᵀ G Aᵀ`; the equivalent full update `s B g_R A` is independent of s.
- Typical ranks: 32–96 for reasoning, 8–24 for GLUE. Commonsense (Llama-3.2-3B): LoRA r=32 (48.6M
  params) 81.30 vs LoRA-SB r=96 (1.8M) 81.92.

## How we use this
- **Exactly-linear core** `ΔW_l = U_l S_l V_lᵀ` (U, V orthonormal, fixed and shared, S trainable).
  Aggregating S linearly is exact. Uplink is r² floats per module.
- **Federated init** (our variant, implemented in `code/smallnet.py::core_bases`): the server forms the
  **π-weighted** sum of client gradients at W₀ (in deployment via a linear sketch `G Ω` with a shared seed,
  which aggregates exactly) and takes its top-r singular subspaces. Weak clients contribute only their
  top-layer gradients. The π weighting keeps the *subspace choice* itself from being dominated.
- **Nesting:** order the basis by singular value; a budget-limited client can train the leading r_k × r_k
  block of S (FjORD-style prefix). This saves communication but, per `B_*.md`, little compute.
