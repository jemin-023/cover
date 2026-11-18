# Claim E.IMP — proof

Statement, symbols, assumptions C1, C2′, C3, C4: `E.IMP_statement.md` (revision r1). Lemmas B1.3 (conditional-variance floor), B1.4 (loss
identity) and the Gaussian-conditioning lemma are proved in `B.1_proof.md`; reused here.

## Lemma IMP.a (reports are affine; innovations)
In a round where client k starts from θ and runs a SGD steps on its trained rows O (other rows held at θ), with
oracle output (H_kx − b_k)_O + ξ_s, the trained rows evolve as x_{s+1,O} = x_{s,O} − η((H_kx_s)_O − b_{k,O} + ξ_s), an
affine recursion in (θ, b_{k,O}, ξ_0, …) with deterministic coefficients (H_k known, C1; η, a given). Hence
y = (θ_O − x_{a,O})/(ηa) = U_aθ + V_ab_{k,O} + Σ_sW_{a,s}ξ_s with deterministic U_a, V_a, W_{a,s}, and
ỹ := y − U_aθ = V_ab_{k,O} + Σ_sW_{a,s}ξ_s does not depend on θ. ∎

## Lemma IMP.b (the history is 𝒢_dep-measurable; once ψ is granted, 𝒢_dep carries no more about ε_k than 𝒵^ε_k)
(i) As in Lemma B1.2 (induction over rounds): θ_0 and server coins are in Ξ_{−k}; other clients' reports are functions
of (θ_t, b_j, Ξ_j); client k's reports before t_dep are y = U_aθ_t + ỹ; after t_dep it sends nothing (C3). So by
induction θ_t and every report are measurable w.r.t. σ(b_{−k}, Ξ_{−k}, 𝒵_k) = 𝒢_dep (given the earlier ỹ's and
θ_t, y is recovered as U_aθ_t + ỹ, and conversely). Thus ℋ_t ⊆ 𝒢_dep for every t.
(ii) (Under C2′, with ψ granted.) Given ψ, the innovations satisfy ỹ_s − V_{a_s}m_{k,O}(ψ) = V_{a_s}ε_{k,O} + (noise), so
σ(ψ) ∨ 𝒵_k = σ(ψ) ∨ 𝒵^ε_k, and 𝒢_dep ∨ σ(ψ) = σ(ψ, b_{−k}, Ξ_{−k}) ∨ 𝒵^ε_k. The pair (ε_k, 𝒵^ε_k) is a function of
(ε_k, ξ^{(k)}, k's step counts and participation times), which by C2′–C3 is independent of W := (ψ, b_{−k}, Ξ_{−k}).
For such a pair, E[f(ε_k) | σ(W) ∨ 𝒵^ε_k] = E[f(ε_k) | 𝒵^ε_k] for bounded measurable f: for A ∈ 𝒵^ε_k, B ∈ σ(W),
E[f(ε_k)1_A1_B] = E[f(ε_k)1_A]P(B) = E[E[f(ε_k)|𝒵^ε_k]1_A]P(B) = E[E[f(ε_k)|𝒵^ε_k]1_A1_B], and the sets A ∩ B form a
π-system generating σ(W) ∨ 𝒵^ε_k (Dynkin's π–λ theorem); extend to square-integrable f by truncation. Since
b_k = m_k(ψ) + ε_k with m_k(ψ) measurable w.r.t. the conditioning σ-algebra,
Cov(b_k | 𝒢_dep ∨ σ(ψ)) = Cov(ε_k | 𝒵^ε_k) = Σ^ε_post,k. Under r0's C2 (m_k constant) the same argument without ψ gives
Cov(b_k | 𝒢_dep) = Cov(b_k | 𝒵_k). ∎

## Proof of IMP.1′
θ̂ is 𝒢_dep-measurable (Lemma IMP.b(i)). ∇F_π(θ̂) = H_πθ̂ − b_π = Z − π_kb_k with Z := H_πθ̂ − Σ_{j≠k}π_jb_j
𝒢_dep-measurable. Lemma B1.3 (M = I, conditioning σ-algebra 𝒢_dep, S = π_kb_k) gives E‖∇F_π(θ̂)‖² ≥ π_k²E tr Cov(b_k|𝒢_dep).
*Decomposition.* 𝒢_dep ⊆ 𝒢_dep ∨ σ(ψ) =: 𝒢⁺. In L², b_k − E[b_k|𝒢_dep] = (b_k − E[b_k|𝒢⁺]) + (E[b_k|𝒢⁺] − E[b_k|𝒢_dep]),
and the two terms are orthogonal (the second is 𝒢⁺-measurable, the first has zero conditional mean given 𝒢⁺). So
E tr Cov(b_k|𝒢_dep) = E tr Cov(b_k|𝒢⁺) + E‖E[b_k|𝒢⁺] − E[b_k|𝒢_dep]‖², and E tr Cov(b_k|𝒢⁺) = E tr Σ^ε_post,k by IMP.b(ii).
Loss units: Lemma B1.4 gives F_π(θ̂) − F_π* = ½(Z − π_kb_k)ᵀH_π^{-1}(Z − π_kb_k); Lemma B1.3 with M = H_π^{-1}; the same
orthogonal split holds in the H_π^{-1}-weighted inner product.
*Invariance of the client-specific term.* The joint law of (ε_k, 𝒵^ε_k) is determined by k's prior for ε_k, k's step
counts and participation times before t_dep, the noise law and (V_a, W_{a,s}), which depend on H_k, η, a only (Lemma
IMP.a). None of these depends on ψ, the other clients' allocation, the server rule or anything at rounds ≥ t_dep.
*The shared term* is ≥ 0, and it is 0 iff E[b_k|𝒢⁺] is 𝒢_dep-measurable a.s. It is the only term the other clients'
reports enter. ∎

## Proof of IMP.2
θ̂* := H_π^{-1}(Σ_{j≠k}π_jb_j + π_kE[b_k|𝒢_dep]) gives Z = π_kE[b_k|𝒢_dep], the equality case of Lemma B1.3. It is
ℋ_t-measurable once the history determines b_{−k} (e.g. noiseless oracles and H known: one report per other client
suffices) and the server stores k's pre-departure innovations. ∎

## Proof of IMP.3
Write ε_k ~ N(0, Σ) for the client-specific part. Granting ψ, subtract V_am_{k,O}(ψ). At first order in η, V_a = −I and
Σ_sW_{a,s}ξ_s = (1/a)Σ_sξ_s, with covariance σ²I/a (independent noises). So the ψ-removed innovations are
−ε_{k,O} + ζ_s, ζ_s ~ N(0, σ²I/a_s), independent of each other and of ε_k. Given the step counts, the likelihood is
∝ exp(−Σ_sa_s‖·‖²/(2σ²)) = exp(−n_k‖z̄ − ε_{k,O}‖²/(2σ²)) × (a factor free of ε_k), with z̄ the a_s-weighted mean. So z̄ is
sufficient, and z̄ = ε_{k,O} + ζ with ζ ~ N(0, κI), κ := σ²/n_k, ζ ⊥ ε_k. Gaussian conditioning (B.1 proof) with u = ε_k,
v = z̄, Cov(v) = Σ_{OO} + κI and Cov(u, v) = Σ_{·O} gives Σ^ε_post,k.
*Top-only (O = t).* For the lower block, Σ^ε_post,ℓℓ = Σ_{ℓℓ} − Σ_{ℓt}(Σ_{tt} + κI)^{-1}Σ_{tℓ}. Here Σ_{tℓ} = PΣ_{tℓ}, with P
the projector onto range Σ_{tt} (B.1 proof, range argument). On that range (Σ_{tt} + κI)^{-1} has eigenvalues
1/(λ + κ) ≤ 1/λ, the eigenvalues of Σ_{tt}^+. Hence Σ_{ℓt}(Σ_{tt} + κI)^{-1}Σ_{tℓ} ⪯ Σ_{ℓt}Σ_{tt}^+Σ_{tℓ} and
Σ^ε_post,ℓℓ ⪰ Σ_{ℓ|t}, with convergence as κ → 0.
*Covered (O = all blocks).* Σ^ε_post = κΣ(Σ + κI)^{-1}, with eigenvalues κλ/(λ + κ) ≤ κ, so tr Σ^ε_post ≤ Dσ²/n_k, at first
order in η. At higher order, inverting a report y with known H gives per-round noise covariance
(Σ_{i<a}A^i)^{-1}(Σ_{j<a}A^{2j})(Σ_{i<a}A^i)^{-1}σ² ⪰ σ²I/a. This follows from y's noise term (1/a)Σ_iA^{a−1−i}ξ_i and signal
(1/a)Σ_iA^i(H_kθ − b_k), Lemma IMP.a, and Cauchy–Schwarz per eigenvalue. The bound then uses this covariance instead.
*Additive example (shared part).* b_j = μ + ε_j for every j, scalar lower block, μ_ℓ ~ N(0, σ_μ²), ε_{j,ℓ} i.i.d.
N(0, σ_ε²), independent of the top blocks, and k top-only. Then k's reports carry nothing about b_{k,ℓ}, and the
history informs μ_ℓ only through the other clients' lower offsets. If m of them are learned exactly (best case),
Var(μ_ℓ | history) = (1/σ_μ² + m/σ_ε²)^{-1} (conjugate Gaussian update), and Var(b_{k,ℓ} | history) = σ_ε² + Var(μ_ℓ | history)
because ε_{k,ℓ} ⊥ history. With m = n_S = 3 (strong clients only) or m = K − 1 = 4 (the other weak client also
covered), and σ_μ² → ∞, this is σ_ε²(1 + 1/3) against σ_ε²(1 + 1/4). ∎

## Proof of IMP.4
Under E.R3's assumptions the post-departure mean-field fixed point is θ°' = G'^{-1}Σ_{j≠k}ρ'_jP̄_jH_jθ_j (E.R3 R3.1
applied to [K]∖{k}). It is a function of (θ_j)_{j≠k}, i.e. of b_{−k} (θ_j = H_j^{-1}b_j). Lemma B1.3 with the
conditioning σ(b_{−k}) gives E‖∇F_π(θ°')‖² ≥ π_k²E tr Cov(b_k | b_{−k}). Under C2′, ε_k ⊥ (ψ, b_{−k}), so
Cov(b_k | b_{−k}) = Cov(m_k(ψ) | b_{−k}) + Cov(ε_k) (the cross-covariance vanishes). Law of total variance:
tr Cov(ε_k) = E tr Σ^ε_post,k + E‖E[ε_k|𝒵^ε_k] − Eε_k‖². ∎

## Assumption → where used
| assumption | used in |
|---|---|
| C1 M0, known H | IMP.a (affine reports, θ-free innovations), B1.4 in IMP.1′, IMP.2 implementability |
| C2′ shared + independent client-specific part | IMP.b(ii) (granting ψ, only 𝒵^ε_k matters), the decomposition in IMP.1′, IMP.4 |
| C3 exogenous departure/participation/noise, additive noise | IMP.a, IMP.b, invariance in IMP.1′, IMP.3 |
| C4 any rule | only "θ̂ is ℋ_t-measurable" |
| Gaussian prior & noise, first order in η | IMP.3 only |

## Necessity of C2′ (for the Falsifier)
Let a second client j share k's client-specific part exactly (ε_j = ε_k, a shared *domain*) and be covered. Then
ε_k ∈ σ(b_{−k}, ψ) and the floor is 0 as soon as j reports. IMP.1′'s "client-specific term" would still claim
π_k²E tr Σ^ε_post,k > 0. So the invariance fails without the independence in C2′, and coverage of the others helps with
the client-specific part exactly when they share the departed client's domain. In that case the shared domain belongs
in ψ.
