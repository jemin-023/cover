# 01 — Setup and notation

## 1.1 Clients, objectives, constitution
- Clients `k ∈ [K]` (K = 3–5 in the PS). Client k holds `n_k` samples from distribution `𝒟_k`.
- Local objective `F_k(θ) = E_{ξ∼𝒟_k} ℓ(θ; ξ)`, with θ the trainable adapter parameters only.
- **Constitution** `π ∈ Δ_K`: weights the federation *chooses* explicitly. The intended objective is

```
F_π(θ) = Σ_k π_k F_k(θ).
```

  Typical choices: one-device-one-vote `π_k = 1/K`; tempered `π_k ∝ n_k^β` (β ∈ [0,1]); capped tempered
  `π = Proj_{Δ ∩ [0,κ]^K}(n^β/‖n^β‖₁)` (water-filling). FedAvg's nominal choice is β = 1.
- "Can't quietly dominate" (PS) ⇔ the weights the algorithm *actually* optimises equal π, and no
  client can push its weight above an explicit ceiling. "Meaningfully contribute" ⇔ a weak client's
  objective keeps weight ≈ π_k.

## 1.2 Parameter blocks
θ is split into **blocks** `b ∈ [B]` (one per adapted module, e.g. one LoRA core per layer/projection),
`θ_b ∈ ℝ^{D_b}`, `D = Σ_b D_b`. Everything below is done block by block.

## 1.3 Per-round heterogeneity descriptors (round t)
| Symbol | Meaning | Source of heterogeneity |
|---|---|---|
| `I_{k,t} ∈ {0,1}` | client k reported this round | availability, crash before first step |
| `τ_{k,t}` | local steps actually completed (`≤ τ_k^max`) | compute budget, mid-round crash (partial work) |
| `𝒞_k ⊆ [B]` | blocks client k trains | depth budget (top-L_k layers), rank budget |
| `b_k` | minibatch size | memory budget |
| `η_t` | local learning rate | schedule |

## 1.4 Measurements (what a client reports)
For every trained block `b ∈ 𝒞_k`, client k returns the **work-normalised update**

```
y_{k,b} = (θ_{t,b} − θ^{end}_{k,t,b}) / (η_t τ_{k,t})
```

(for plain SGD this is exactly the average stochastic gradient along the local path; FedNova's d_i). It
also returns two scalars per block:
- `σ²_{k,b}`: per-coordinate variance of `y_{k,b}` (split-batch estimator, `03_chorus.md` §2);
- `q_{k,b}`: secant curvature `‖∇_b f(θ_end;𝔅) − ∇_b f(θ_t;𝔅)‖² / ‖θ_end,b − θ_t,b‖²` on one fixed minibatch 𝔅.

## 1.5 Assumptions used in the theory (stated once)
- **A1 (smoothness)** each F_k is L-smooth; F_π is bounded below by F*.
- **A2 (measurement)** `y_{k,b} = ∇_b F_k(θ_t) + δ_{k,b} + ε_{k,b}`, with `E[ε|θ_t] = 0`,
  `E‖ε_{k,b}‖² ≤ D_b σ²_{k,b}`, and local-drift bias `‖δ_k‖ ≤ c₀ η_t τ_k L G` (G bounds gradient norms).
- **A3 (dissimilarity)** `Σ_k π_k ‖∇F_k(θ) − ∇F_π(θ)‖² ≤ κ² + (β² − 1)‖∇F_π(θ)‖²` (FedNova's Assumption 3).
- **A4 (hierarchical model, for the estimator's derivation only)** `g_{k,b} := ∇_b F_k(θ_t) = μ_b + b_{k,b}`
  with `b_{k,b}` zero-mean, `E‖b_{k,b}‖² = D_b τ_b²`, independent across k (random effects). It is used
  to *derive* the weights. The conditional convergence sketch (Thm 5 in `04`) additionally needs predictable coefficients and its stated bias, variance and drift bounds; those are unproved for the plug-in implementation.

## 1.6 Shorthand
- `v_k`: the variance attached to client k's current information about `g_k` (fresh `σ²_k`, or a memory's
  variance including staleness drift); `w_k = 1/(v_k + τ²)`; `λ_k = τ²/(τ² + v_k)`; `W = Σ_{k∈J} w_k`.
- `J`: clients with any information about the block (fresh or remembered); `J^c` the rest.
- Delegated mass `Λ = Σ_{k∈J} π_k(1−λ_k) + Σ_{k∉J} π_k`; `Λ₋ₖ`, `W₋ₖ` exclude k.
- `χ²(ω‖π) = Σ_k (ω_k − π_k)²/π_k`.

## 1.7 Scope of the coverage results

Assume initialization and shared F are fixed independently of client perturbations. Each client report, participation decision and local choice is measurable only in the permitted gradient-oracle transcript and exogenous randomness independent of unobserved perturbations. Under this observation model and independent block-separable random functions, E||ĝ_bt−gπb(θ_t)||²≥sum_Out π_k² E trΣ_bb(θ_tb) at every round.

The missing-client term persists at each iterate to the extent that Σ_bb(θ_tb) remains positive. A positive time-uniform floor requires a positive lower bound along the trajectory. Coverage removes this term; it need not be the only way the term becomes zero.

Gaussianity, common covariance, independence across clients, the linear-tilt model, PL, and independent initialization/oracle noise have not been validated for GPT-2. Numerical checks of model identities do not establish these empirical assumptions.
