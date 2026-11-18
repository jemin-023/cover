# Claim E.R3 — proof

Statement, symbols, assumptions B0–B4, B1: `E.R3_statement.md`. This re-proves `02_math/02` Prop 4 (one-step removal)
and `04` Thm 4 (CHORUS-specific) for the algorithm as coded (FedNova-uniform, renormalised over present reporters,
heavy ball, τ_eff from full budgets), at the level of the mean-field fixed point; nothing is cited.

## Lemma R3.0 (report mean in M0)
A client starting at θ runs a SGD steps x_{s+1} = x_s − η(H_k(x_s − θ_k) + ξ_s) on all blocks (COVER), x_0 = θ. Then
x_s − θ_k = (I − ηH_k)^s(θ − θ_k) − ηΣ_{i<s}(I − ηH_k)^{s−1−i}ξ_i, and the report y = (θ − x_a)/(ηa) = (1/a)Σ_{s<a}(H_k(x_s − θ_k) + ξ_s).
Taking conditional expectations (E[ξ_s | past] = 0, B2): E[y | θ, a] = (1/a)Σ_{s<a}H_k(I − ηH_k)^s(θ − θ_k) = P_k(a)∇F_k(θ), since
H_k commutes with (I − ηH_k)^s. With ηλ_max(H_k) ≤ 1 every (I − ηH_k)^s ⪰ 0, so P_k(a) ⪰ 0 and P_k(a)H_k is symmetric PSD. ∎

## Lemma R3.1 (factorisation of the participation weight)
For j fixed, on {I_j = 1}, w_j = π_j/(π_j + Σ_{i≠j}π_iI_i) is a function of the other clients' indicators only, hence
independent of (I_j, a_j) (B2). So E[w_jI_jP_j(a_j)] = E[π_j/(π_j + Σ_{i≠j}π_iI_i)] · P(I_j = 1) · E[P_j(a_j) | I_j = 1] = ρ_jP̄_j,
with ρ_j = E[w_jI_j]. ∎

## Proof of R3.1
Let (θ_t, m_t) be the state; the round-t randomness (pattern, steps, noise) is independent of it (B2, i.i.d. rounds).
The update is m_{t+1} = βm_t + Δ_t, θ_{t+1} = θ_t + η_sm_{t+1}, Δ_t = −ητ_effΣ_{j∈R}w_jy_j (B3: R ≠ ∅). By Lemmas R3.0–R3.1,
E[Δ_t | θ_t, m_t] = −ητ_effΣ_jρ_jP̄_jH_j(θ_t − θ_j) = −ητ_eff G(θ_t − θ°), with θ° := G^{-1}Σ_jρ_jP̄_jH_jθ_j (G ≻ 0, B4).
The map is affine in θ_t, so taking total expectations, (E θ_t, E m_t) follows the deterministic heavy-ball recursion
with gradient G(θ − θ°); its unique fixed point has m = 0 and G(θ − θ°) = 0, i.e. θ = θ° (independent of η_s, β, τ_eff),
and stability (B4) gives convergence. θ° = θ*_π = (Σ_jπ_jH_j)^{-1}Σ_jπ_jH_jθ_j holds e.g. when ρ_jP̄_j = κπ_jI for all j (one scalar κ); in general
it fails (simulated instance: ‖θ° − θ*_π‖ = 0.578). 
Remark (empty rounds, e.g. after dropping k = 0). Let q := P(R = ∅) > 0. With probability q the state (θ, m) is
unchanged; otherwise m' = βm + Δ, θ' = θ + η_sm'. Since E[Δ1{R ≠ ∅} | θ] = −ητ_effΣ_jρ_jP̄_j∇F_j(θ) = −ητ_effG(θ − θ°) with
ρ_j = E[w_jI_j] (zero on empty rounds), the mean recursion is
E m' = (q + (1 − q)β)m − ητ_effG(θ − θ°),   E θ' = θ + η_s[(1 − q)βm − ητ_effG(θ − θ°)],
which is still linear. At a fixed point the θ-equation gives (1 − q)βm = ητ_effG(θ − θ°), and the m-equation gives
(1 − q)(1 − β)m = −ητ_effG(θ − θ°). Adding them, (1 − q)m = 0, so m = 0 and G(θ − θ°) = 0: the fixed point is θ° as
before, and Σ_jρ_j = 1 − q < 1 does not enter it. (Stability of this recursion is assumed in B4.) ∎

## Proof of R3.2
After the drop, the same argument with members [K]∖{k} gives the fixed point θ°' with Σ_{j≠k}ρ'_jP̄_jH_j(θ°' − θ_j) = 0
(P̄_j is unchanged: client j's own step law does not depend on k). Before: Σ_jρ_jP̄_jH_j(θ° − θ_j) = 0, i.e.
Σ_jρ_jP̄_j∇F_j(θ°) = 0. Then
G'(θ°' − θ°) = Σ_{j≠k}ρ'_jP̄_jH_j(θ°' − θ°) = Σ_{j≠k}ρ'_jP̄_jH_j(θ_j − θ°) = −Σ_{j≠k}ρ'_jP̄_j∇F_j(θ°)
  = −Σ_{j≠k}(ρ'_j − ρ_j)P̄_j∇F_j(θ°) − Σ_{j≠k}ρ_jP̄_j∇F_j(θ°) = −Σ_{j≠k}(ρ'_j − ρ_j)P̄_j∇F_j(θ°) + ρ_kP̄_k∇F_k(θ°).
Multiply by G'^{-1} (B4). *Monotonicity:* for j ≠ k, pointwise w'_jI_j = π_jI_j/(Σ_{i∈R∖k}π_i) ≥ π_jI_j/(Σ_{i∈R}π_i) = w_jI_j
(when the denominators are positive), so ρ'_j ≥ ρ_j. *Sum:* Σ_{j≠k}ρ'_j = P(R∖{k} ≠ ∅) and Σ_{j≠k}ρ_j = P(R ≠ ∅) − ρ_k
(weights sum to 1 on nonempty R), giving the stated identity; on GPT-2 client 0 always reports, so both probabilities
are 1 and the sum is ρ_k exactly (checked: `num/r3_check.out`). *Full participation:* ρ_j = π_j, ρ'_j = π_j/(1 − π_k),
G' = (G − G_k)/(1 − π_k), and Σ_{j≠k}π_jP̄_j∇F_j(θ°) = −π_kP̄_k∇F_k(θ°), so the bracket equals π_kP̄_k∇F_k(θ°)/(1 − π_k). ∎

## Proof of R3.3
G' is a sum of symmetric PSD matrices (Lemma R3.0), positive definite by B4, so ‖G'^{-1}‖ = 1/λ_min(G'). The triangle
inequality on R3.2 and ρ'_j − ρ_j ≥ 0 with Σ_{j≠k}(ρ'_j − ρ_j) ≤ ρ_k give
‖bracket‖ ≤ ρ_k‖P̄_k∇F_k(θ°)‖ + ρ_k max_{j≠k}‖P̄_j∇F_j(θ°)‖. Lower bound (full participation): for symmetric M ≻ 0,
‖M^{-1}v‖ ≥ ‖v‖/λ_max(M); apply to M = G − G_k. ∎

## Proof of R3.4
*Transfer.* B1 at (θ°, θ°'): μ‖θ° − θ°'‖² ≤ ⟨D'(θ°) − D'(θ°'), θ° − θ°'⟩ = ⟨D'(θ°), θ° − θ°'⟩ ≤ ‖D'(θ°)‖‖θ° − θ°'‖, and
D'(θ°) = D'(θ°) − D(θ°) = E[A_{R∖k}(θ°) − A_R(θ°)] (the expectations are over the same round randomness with k's report
deleted; on {k ∉ R} the two aggregates coincide). Jensen: ‖E X‖ ≤ E‖X‖.
*One-round removal bound (deterministic).* If R = {k}, A_{R∖k} = 0 (no step) and ‖A_R‖ = n_k (single reporter,
factor 1). Otherwise fix reports y_j, R with k ∈ R, |R| ≥ 2; let f_j = min(1, cμ_R/n_j),
f'_j = min(1, cμ_{R∖k}/n_j), w'_j = π_j/Σ_{R∖k}π_i. Then
A_R − A_{R∖k} = w_kf_ky_k + Σ_{j≠k}(w_j − w'_j)f'_jy_j + Σ_{j≠k}w_j(f_j − f'_j)y_j.
First term: norm w_k min(n_k, cμ_R). Second: w'_j ≥ w_j and Σ_{j≠k}(w'_j − w_j) = 1 − (1 − w_k) = w_k, and
‖f'_jy_j‖ = min(n_j, cμ_{R∖k}) ≤ cμ_{R∖k}, so its norm is ≤ w_kcμ_{R∖k}. Third: ‖(f_j − f'_j)y_j‖ = |min(n_j, cμ_R) −
min(n_j, cμ_{R∖k})| ≤ c|μ_R − μ_{R∖k}| and Σ_{j≠k}w_j = 1 − w_k. Sum the three. (Checked over 20 000 adversarial random
instances, max ratio 0.983, `num/r3_check.out` (4).) ∎

## Assumption → where used
| assumption | used in |
|---|---|
| B0 quadratic, constant η, ηλ_max ≤ 1, unclipped | R3.0 (exact report mean, P_k ⪰ 0), R3.1–R3.3 |
| B2 independence, i.i.d. rounds, mean-zero noise | R3.1 (factorisation, mean recursion), R3.2 (P̄_j unchanged) |
| B3 R ≠ ∅ | R3.1 (no skipped momentum steps), sum identity in R3.2 |
| B4 G, G' ≻ 0, stability | uniqueness/convergence in R3.1, inverse in R3.2, R3.3 |
| B1 strong monotonicity of clipped mean field | R3.4 only |
