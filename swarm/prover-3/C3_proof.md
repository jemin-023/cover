# Proof of Theorem C3 (prover-3)

**Step 0 (stationary excess for weights in 𝒲).** Re-run A2.M0 Thm 2 with w^g(ω) in place of the code's weights:
(a) A9 and Σ_kw^g_k = 1 give Σ_kQ_kH = H, so the (θ,m) map is still deterministic and Thm 2(iii)–(v) apply verbatim;
(b) c_t = Σ_gP_gHΘw^g(ω_t) and N_t = Σ_kQ_k n_k with E[n_k | ω] = 0, Cov(n_k | ω) = Σ_gσ²_gP_g/n_{g,k} (M0-lin, Lemma 1.1
with Ψ = I), so Σ_ε = Σ_{g,h}P_gΓCov(w^g,w^h)ΓᵀP_h + Σ_gσ²_gP_g E Σ_k(w^g_k)²/n_{g,k}; (c) Prop 1's mean is
θ̄ = H^{-1}Σ_gP_gHΘν^g. Cor 3's RE averaging uses only these three facts and 1ᵀν^g = 1, C^g1 = 0 (both hold for any
w ∈ 𝒲). With H = hI and per-block τ²_l, σ²_l summed within groups (C1 proof, Step 1):
𝓔 = (D_b/(2hR_HB)) Σ_g [T2_g(R‖ν^g − π‖² + E‖w^g‖² − ‖ν^g‖²) + S2_g E Σ_k (w^g_k)²/n_{g,k}] = (D_b/(2hR_HB)) Σ_g J_g.
Groups decouple (J_g depends only on w^g), so each is minimised separately.

**Step 1 (convexity).** ω takes finitely many values (finite enumeration of A3 draws), so w^g is a finite vector and
J_g a quadratic polynomial. For a feasible direction δ (Σ_kδ_k(ω) = 0 for every ω, δ_k = 0 off R_g):
J_g(w + δ) − J_g(w) − ⟨∇J_g(w), δ⟩ = Q(δ) := T2(R − 1)‖Eδ‖² + E Σ_k(T2 + S2/n_k)δ_k².
If R ≥ 1, Q(δ) ≥ E Σ_k (S2/n_k)δ_k² > 0 for δ ≠ 0. If R < 1, T2(R−1)‖Eδ‖² ≥ −T2‖Eδ‖² ≥ −T2 E‖δ‖² (Jensen), so again
Q(δ) ≥ E Σ_k(S2/n_k)δ_k² > 0. Hence J_g is strictly convex on the affine set 𝒲 and coercive (Q grows quadratically),
so a unique minimiser exists, characterised by the KKT conditions (affine constraints: necessary and sufficient).
**Step 2 (KKT).** ∂J_g/∂w_k(ω) = P(ω)[2T2R(ν_k − π_k) − 2T2ν_k + 2(T2 + S2/n_k)w_k(ω)] for k ∈ R_g(ω). With a multiplier
2P(ω)λ(ω) for the constraint Σ_{k∈R_g}w_k(ω) = 1: (T2 + S2/n_k)w_k = λ(ω) + b_k, b_k := T2Rπ_k − T2(R − 1)ν_k. So
w_k = h_k(λ + b_k), and the constraint gives λ = (1 − Σ_Rh_jb_j)/H_R.
**Step 3 (the K×K system).** Taking expectations, ν = E w = m + Lb with m, L as stated (E[1_kh_k(1 − Σ_jh_jb_j)/H_R] +
E[1_kh_k]b_k). Substituting b = T2Rπ − T2(R − 1)ν gives (I + T2(R − 1)L)ν = m + T2RLπ. Existence: the minimiser of
Step 1 satisfies Steps 2–3, so the system has a solution. Uniqueness: any solution ν defines through Step 2 a
feasible w whose mean is ν (by the same computation) and which satisfies KKT, hence equals the unique minimiser; so
the solution ν is unique, and a square linear system with a unique solution is nonsingular.
**Step 4 (no regret).** COVER = (𝔞_COVER, uniform-π weights) and top-only FedNova = (𝔞_top, uniform-π weights) are
elements of 𝔄 × 𝒲 (the code's weights π_k/Σ_{R_g}π are metadata-measurable and normalised). Hence
min_𝔞 J(𝔞, w*_𝔞) ≤ both. Strictness: if uniform weights differ from w*_𝔞 for the minimising 𝔞, Step 1 gives a strict inequality.
**Step 5 (plug-in).** ŵ − w* is feasible; by Step 1, J(ŵ) − J(w*) = ⟨∇J(w*), ŵ − w*⟩ + Q(ŵ − w*), and the first term
vanishes: ∇J(w*) restricted to ω is 2P(ω)λ(ω)·1 on R_g(ω) (Step 2), orthogonal to every feasible δ.
**Step 6 (gate).** For a fixed candidate, J = T2(R‖ν − π‖² + tr C) + S2·V is affine in (T2, T2R, S2) with
coefficients that are exact participation moments (known to the server: they depend only on p, q, s, ρ, π and the
weights), so |Ĵ − J| ≤ |T̂2R̂ − T2R|‖ν − π‖² + |T̂2 − T2| tr C + |Ŝ2 − S2|V =: e. If ĉ minimises Ĵ and b* is the
better of COVER/top-only, J(ĉ) ≤ Ĵ(ĉ) + e ≤ Ĵ(b*) + e ≤ J(b*) + 2e. ∎

| assumption | used in |
|---|---|
| A1–A4, A7–A9 | Step 0 (Thm 2 with general weights) |
| A10, C-A1 | Step 0 (Cor 3, H = hI) |
| σ²_g > 0 | Step 1 (strict convexity) |
| finite ω | Steps 1–3 (finite-dimensional KKT) |
