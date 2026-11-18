# A1.PL — COVER as coded (unclipped, β = 0) for L-smooth clients: PL rate and non-convex stationarity

Status (self-assessed): **DRAFT-PROOF** for β = 0 (proof `A1PL_proof.md`, every constant explicit); heavy ball (β > 0)
and clipping are **open** (only the M0 versions exist, A1.M0 (c)–(f)). Not yet numerically checked.

## Symbols (as A1.M0, plus)
| symbol | meaning |
|---|---|
| L | smoothness constant of every F_k (hence of F_π) |
| μ | PL constant of F_π: ½‖∇F_π(θ)‖² ≥ μ(F_π(θ) − F*) for all θ |
| ζ_l² | sup_θ Σ_k π_k‖∇_lF_k(θ) − ∇_lF_π(θ)‖² (block-l gradient dissimilarity) |
| ζ_top², ζ_low², ζ² | Σ over top blocks, over lower blocks, total (ζ² = ζ_top² + ζ_low²) |
| ν_k, χ²(ν‖π) | E[χ_kw_k] = π_kP^rep_kω_k (P^rep_k = report probability) and Σ_k(ν_k − π_k)²/π_k (as A1.M0; exact law in `checks/law.py`) |
| ρ_ν | max_k ν_k/π_k (GPT-2 COVER: 1.49) |
| a_max | max of the support of a_k (GPT-2: 40) |
| V_a | E[Σ_{k∈R} w_k²/a_k] (noise-variance factor of the aggregate) |
| α | η_s η τ_eff |

## Assumptions
- **P1** each F_k is differentiable and L-smooth; F_π is bounded below by F*.
- **P2** F_π satisfies μ-PL (for the PL statement only).
- **P3** stochastic gradients G_k(x, ξ) are unbiased given the past local path, E‖G_k − ∇F_k(x)‖² ≤ σ², noises independent
  across clients and steps, independent of participation draws.
- **P4** bounded block dissimilarity: the ζ_l² above are finite.
- **P5 = A1.M0 A4–A5** (participation law i.i.d. over rounds, independent across clients; some reporter each round).
- **P6** local drift small: 16η²L²a_max² ≤ 1/8; server step: Lα ≤ 1/20; frozen η (A7).

## Theorem A1.PL
Let E_bias := χ²(ν‖π) ζ² + 16η²L²a_max² ρ_ν ζ² + 4η²L²a_max σ² and E_var := (9/8)ρ_ν ζ² + σ² V_a + 4η²L²a_max σ².
(i) Under P1–P6, for all T ≥ 0: **E F_π(θ_T) − F* ≤ (1 − αμ/2)^T Δ₀ + (2/μ) E_bias + (4Lα/μ) E_var**, Δ₀ = F_π(θ_0) − F*.
(ii) Under P1, P3–P6 (no PL): (1/T)Σ_{t<T} E‖∇F_π(θ_t)‖² ≤ 4Δ₀/(αT) + 4E_bias + 8Lα E_var; with
α = min{1/(20L), (Δ₀/(2L T E_var))^{1/2}} this is ≤ 80LΔ₀/T + 8(2LΔ₀E_var/T)^{1/2} + 4E_bias.
(iii) Block split. The participation part of E_bias is χ²(ν‖π)(ζ_top² + ζ_low²) for COVER (every block has the same reporter
set). For top-only FedNova the lower blocks' reporter set excludes the weak clients W; the same proof gives
χ²(ν‖π)ζ_top² + χ²(ν^{low}‖π)ζ_low², and any ν^{low} supported off W has χ²(ν^{low}‖π) ≥ π_W/(1 − π_W) (GPT-2: π_W = 0.4,
≥ 0.667, vs COVER's 0.143). The noise factor V_a is block-independent for COVER and, for top-only's lower blocks, uses only
strong reporters. (Only upper bounds: the difference of the two bounds is NOT a theorem about which arm is better.)

## What this does NOT claim
No convergence to argmin F_π or to a stationary point of F_π: the floor (2/μ)E_bias, in particular the participation term
(2/μ)χ²(ν‖π)ζ², does not vanish with T, α or σ (A1.M0 (b) shows it is real, not an artefact, in M0). No heavy-ball or clipped
statement; no decaying-η statement; P6 is restrictive for the 40-step client (ηL ≤ 0.0088 at a_max = 40).

## Empirical status (GPT-2 X/H/S1)
P1 unmeasured (L unknown); P2 unmeasured (PL is not expected globally for an LM); P3 unmeasured; P4 partially: step-0
τ²_low per coordinate measured in LM1 (X 1.24e−5 > H 3.15e−6 > S1 2.0e−7, WORKLOG LM1 G5), which is an estimate of the
lower-block dissimilarity at θ_0 only, not the sup over θ; P5 satisfied by construction; P6 unmeasured and probably violated
for the strong clients.
