# Claim E.IMP — proof

Statement, symbols, assumptions C1–C4: `E.IMP_statement.md`. Lemmas B1.3 (conditional-variance floor), B1.4 (loss
identity) and the Gaussian-conditioning lemma are proved in `B.1_proof.md`; reused here.

## Lemma IMP.a (reports are affine; innovations)
In a round where client k starts from θ and runs a SGD steps on its trained rows O (other rows held at θ), with
oracle output (H_kx − b_k)_O + ξ_s, the trained rows evolve as x_{s+1,O} = x_{s,O} − η((H_kx_s)_O − b_{k,O} + ξ_s), an
affine recursion in (θ, b_{k,O}, ξ_0, …) with deterministic coefficients (H_k known, C1; η, a given). Hence
y = (θ_O − x_{a,O})/(ηa) = U_aθ + V_ab_{k,O} + Σ_sW_{a,s}ξ_s with deterministic U_a, V_a, W_{a,s}, and
ỹ := y − U_aθ = V_ab_{k,O} + Σ_sW_{a,s}ξ_s does not depend on θ. ∎

## Lemma IMP.b (the history is 𝒢_dep-measurable, and 𝒢_dep carries no more about b_k than 𝒵_k)
(i) As in Lemma B1.2 (induction over rounds): θ_0 and server coins are in Ξ_{−k}; other clients' reports are functions
of (θ_t, b_j, Ξ_j); client k's reports before t_dep are y = U_aθ_t + ỹ; after t_dep it sends nothing (C3). So by
induction θ_t and every report are measurable w.r.t. σ(b_{−k}, Ξ_{−k}, 𝒵_k) = 𝒢_dep (given the earlier ỹ's and
θ_t, y is recovered as U_aθ_t + ỹ, and conversely). Thus ℋ_t ⊆ 𝒢_dep for every t.
(ii) (b_k, 𝒵_k) is a function of (b_k, ξ^{(k)}, k's step counts and participation times), which by C2–C3 is independent
of (b_{−k}, Ξ_{−k}). For such a pair, E[f(b_k) | σ(b_{−k}, Ξ_{−k}) ∨ 𝒵_k] = E[f(b_k) | 𝒵_k] for bounded measurable f:
for A ∈ 𝒵_k, B ∈ σ(b_{−k}, Ξ_{−k}), E[f(b_k)1_A1_B] = E[f(b_k)1_A]P(B) = E[E[f(b_k)|𝒵_k]1_A]P(B) =
E[E[f(b_k)|𝒵_k]1_A1_B], and sets A ∩ B form a π-system generating 𝒢_dep (Dynkin's π–λ theorem). Extending to
square-integrable f by truncation, Cov(b_k | 𝒢_dep) = Cov(b_k | 𝒵_k) = Σ_post,k. ∎

## Proof of IMP.1
θ̂ is 𝒢_dep-measurable (Lemma IMP.b(i)). ∇F_π(θ̂) = H_πθ̂ − b_π = Z − π_kb_k with Z := H_πθ̂ − Σ_{j≠k}π_jb_j
𝒢_dep-measurable. Lemma B1.3 (M = I, conditioning σ-algebra 𝒢_dep, S = π_kb_k):
E‖∇F_π(θ̂)‖² ≥ π_k²E tr Cov(b_k | 𝒢_dep) = π_k²E tr Σ_post,k (Lemma IMP.b(ii)). Loss units: Lemma B1.4 gives
F_π(θ̂) − F_π* = ½(Z − π_kb_k)ᵀH_π^{-1}(Z − π_kb_k); Lemma B1.3 with M = H_π^{-1}. *Invariance:* the joint law of
(b_k, 𝒵_k) is determined by k's prior, k's step counts and participation times before t_dep, the noise law and
(U_a, V_a, W_{a,s}), which depend on H_k, η, a only (Lemma IMP.a). None of these depends on the other clients'
allocation or on anything at rounds ≥ t_dep, so neither does E tr Σ_post,k. ∎

## Proof of IMP.2
θ̂* := H_π^{-1}(Σ_{j≠k}π_jb_j + π_kE[b_k|𝒵_k]) gives Z = π_kE[b_k|𝒵_k] = π_kE[b_k|𝒢_dep], the equality case of Lemma
B1.3. It is ℋ_t-measurable once the history determines b_{−k} (e.g. noiseless oracles and H known: one report per
other client suffices) and E[b_k|𝒵_k] (a function of k's own pre-departure innovations, which the server can store). ∎

## Proof of IMP.3
First order in η: V_a = −I, Σ_sW_{a,s}ξ_s = (1/a)Σ_sξ_s with covariance σ²I/a (independent noises). So the innovations
are ỹ_s = −b_{k,O} + ε_s, ε_s ~ N(0, σ²I/a_s) independent of each other and of b_k. Given the step counts, the
likelihood is ∝ exp(−Σ_sa_s‖ỹ_s + b_{k,O}‖²/(2σ²)) = exp(−n_k‖z̄ − b_{k,O}‖²/(2σ²))·(factor free of b), z̄ := −Σ_sa_sỹ_s/n_k,
so z̄ is sufficient and z̄ = b_{k,O} + ε, ε ~ N(0, (σ²/n_k)I) ⊥ b_k. Gaussian conditioning (B.1 proof) with u = b_k, v = z̄,
Cov(v) = Σ_{OO} + (σ²/n_k)I, Cov(u, v) = Σ_{·O} gives Σ_post,k as stated.
*Top-only (O = t).* Lower block: Σ_post,ℓℓ = Σ_{ℓℓ} − Σ_{ℓt}(Σ_{tt} + εI)^{-1}Σ_{tℓ}, ε = σ²/n_k. Σ_{tℓ} = PΣ_{tℓ} with P the
projector onto range Σ_{tt} (B.1 proof, range argument); on that range (Σ_{tt} + εI)^{-1} has eigenvalues 1/(λ + ε) ≤ 1/λ,
the eigenvalues of Σ_{tt}^+, so Σ_{ℓt}(Σ_{tt} + εI)^{-1}Σ_{tℓ} ⪯ Σ_{ℓt}Σ_{tt}^+Σ_{tℓ} and Σ_post,ℓℓ ⪰ Σ_{ℓ|t}, with convergence as
ε → 0. The top block: Σ_post,tt = εΣ_{tt}(Σ_{tt} + εI)^{-1} → 0. Then tr Σ_post ≥ tr Σ_{ℓ|t} = r_kD_ℓτ²_{low,k}.
*Covered (O = all blocks).* Σ_post = Σ − Σ(Σ + εI)^{-1}Σ = εΣ(Σ + εI)^{-1}, eigenvalues ελ/(λ + ε) ≤ ε, so
tr Σ_post ≤ Dσ²/n_k. ∎

## Proof of IMP.4
Under E.R3's assumptions the post-departure mean-field fixed point is θ°' = G'^{-1}Σ_{j≠k}ρ'_jP̄_jH_jθ_j (E.R3 R3.1
applied to [K]∖{k}), a function of (θ_j)_{j≠k}, i.e. of b_{−k} (θ_j = H_j^{-1}b_j). b_k ⊥ b_{−k} (C2), so Lemma B1.3
with conditioning σ(b_{−k}) gives E‖∇F_π(θ°')‖² ≥ π_k² tr Cov(b_k | b_{−k}) = π_k² tr Cov(b_k). Law of total variance:
tr Cov(b_k) = E tr Cov(b_k|𝒵_k) + E‖E[b_k|𝒵_k] − E b_k‖². ∎

## Assumption → where used
| assumption | used in |
|---|---|
| C1 M0, known H | IMP.a (affine reports, θ-free innovations), B1.4 in IMP.1, IMP.2 implementability |
| C2 unique domain | IMP.b(ii) (independence ⇒ only 𝒵_k matters), IMP.4 |
| C3 exogenous departure/participation/noise, additive noise | IMP.a, IMP.b, invariance in IMP.1, IMP.3 |
| C4 any rule | only "θ̂ is ℋ_t-measurable" |
| Gaussian prior & noise, first order in η | IMP.3 only |

## Necessity of C2 (for the Falsifier)
Let a second client j share k's domain exactly (b_j = b_k) and be covered. Then b_k ∈ σ(b_{−k}) and the floor is 0 as
soon as j reports, while IMP.1 with C2 dropped would still claim π_k²E tr Σ_post,k > 0: the claim fails without C2,
and "coverage of the others" helps exactly when they share the departed client's domain.
