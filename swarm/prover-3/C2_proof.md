# Proof of Theorem C2 (prover-3)

**Step 1 (which moments depend on ρ).** Under C2-R a present weak client always reports both groups with
n_{B,w} = n_F = ρs_w ≥ 1 and n_{T,w} = n_F + n_T = s_w(1 − κ_cρ) (since ρs_w + (1 − ρ/c)s_w = s_w(1 + ρ − ρ/c)), and it
never crashes; strong clients are unchanged. So the report pattern R, hence w^T = w^B (same reporters), ν^g and C^g,
does not depend on ρ. By A2.M0 Cor 3 (H = hI, isotropic per-block noise; the mixed sequence has two phases, and in
M0-lin the lower-group noise is the mean of the n_F full-step noises restricted to B, the top-group noise the mean of
all n_F + n_T noises restricted to T; Lemma 1.1 with Ψ_j = I in M0-lin gives Cov(n_w) = Σ_g σ²_g P_g / n_{g,w}),
V^B(ρ) = V^B_str + Σ_w E[w_w²]/(ρs_w), V^T(ρ) = V^T_str + Σ_w E[w_w²]/(s_w(1 − κ_cρ)) (E[w_w²] includes the presence
indicator; w_w is independent of ρ by Step 1). Substituting in C1 Step 1 gives 𝓔(ρ) as stated.
**Step 2 (convexity, minimiser).** f(ρ) = A/ρ + B/(1 − κ_cρ), A = ΩS2_low > 0, B = ΩS2_top ≥ 0:
f'' = 2A/ρ³ + 2Bκ_c²/(1 − κ_cρ)³ > 0 on (0, 1/κ_c). f'(ρ) = 0 ⇔ Bκ_cρ² = A(1 − κ_cρ)² ⇔ ρ√(Bκ_c) = √A(1 − κ_cρ)
(both sides ≥ 0 on the domain) ⇔ ρ = 1/(κ_c + √(κ_cB/A)) = ρ_u. A strictly convex function on an interval is minimised
at the projection of its unconstrained minimiser onto the interval. ρ_u ≥ c ⇔ κ_c + √(κ_cB/A) ≤ 1/c ⇔
√(κ_cB/A) ≤ 1/c − (1−c)/c = 1 ⇔ B/A ≤ 1/κ_c = c/(1−c). ∎
**Remark (rounding of n_F alone).** E[1/⌊x + u⌋] for x ≥ 1 equals the linear interpolation of n ↦ 1/n between
consecutive integers (⌊x+u⌋ = ⌊x⌋+1 w.p. frac(x), else ⌊x⌋), which is convex because 1/n is a convex sequence; so the
lower-block part stays convex with rounding. The top part with an independent second rounding is not proved convex
(numerics only).

| assumption | used in |
|---|---|
| A1–A4, A7–A10, C-A1 | Step 1 (Cor 3) |
| C2-R | Step 1 (ρ-independent participation, real-valued step counts) |
