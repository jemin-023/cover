# A1.M0 — proof (prover-1, Lyapunov approach). Statement and symbols: `A1M0_statement.md`.

Conventions: ⪯ is the Loewner order; ‖·‖ is the Euclidean / operator norm; for a symmetric matrix X and a function f,
f(X) is the spectral function. F_t = σ(θ_0, …, θ_t, m_t). "Round draws" = (χ_{t,k}, a_{t,k})_k and the noises ξ_{t,k,·}.
By A3–A4 the round-t draws are independent of F_t.

## Lemma 0 (empty rounds; justifies A5)
In `fedlora.run`, a block with no reporter is skipped (`if not ks: continue`), so neither the buffer nor θ changes. Under
COVER every reporter trains every block (alloc returns lowest = 0), so R_{t,l} = R_t for all l and an empty R_t skips the
whole round. With η frozen (A7) the state (θ, m) after an empty round equals the state before it, and the round draws are
i.i.d.; hence the sequence of states at non-empty rounds is the same Markov chain as the model with the round law
conditioned on {R ≠ ∅}. ∎ (With the decaying η_t of the code an empty round also advances the lr clock; not covered.)

## Lemma 1 (report formula and spectral facts)
(i) y_{t,k} = M_{k,a}(θ_t − θ_k) + n_{t,k} with M_{k,a}, n_{t,k} as defined. (ii) Under A2, with x = ηh for h ∈ spec(H_k)
⊂ [0, Λ]: M_{k,a} has eigenvalues φ_a(x)/η, φ_a(x) = (1 − (1−x)^a)/a; S_{k,a} has eigenvalues c_a(x) := (1/a)Σ_{j<a}(1−x)^j,
and c_a(ηΛ) ≤ c_a(x) ≤ 1, 1 − c_a(x) ≤ min{1, (a−1)x/2}. Hence c_a(ηΛ)H_k ⪯ M_{k,a} ⪯ H_k, 0 ⪯ I − S_{k,a} ⪯ min{1,(a−1)ηΛ/2} I,
‖M_{k,a}‖ ≤ φ_a(ηΛ)/η ≤ Λ. (iii) E[n_{t,k} | F_t, round participation draws] = 0 and E‖n_{t,k}‖² ≤ σ²/a.
*Proof.* (i) By induction on j, x_j − θ_k = (I − ηH_k)^j(θ_t − θ_k) − η Σ_{i<j}(I − ηH_k)^{j−1−i} ξ_i (j = 0 trivial; the step
x_{j+1} − θ_k = (I − ηH_k)(x_j − θ_k) − ηξ_j gives j+1). Then θ_t − x_a = (I − (I−ηH_k)^a)(θ_t − θ_k) + ηΣ_{i<a}(I−ηH_k)^{a−1−i}ξ_i;
divide by ηa. Also I − (I − ηH)^a = ηH Σ_{j<a}(I − ηH)^j, so M = HS = SH.
(ii) For x ∈ [0, 1] each (1−x)^j is nonincreasing in x, so c_a is nonincreasing on [0,1]; since spec(ηH_k) ⊂ [0, ηΛ] ⊂ [0,1],
c_a(ηΛ) ≤ c_a(x) ≤ c_a(0) = 1. Bernoulli, (1−x)^j ≥ 1 − jx on [0,1], gives c_a(x) ≥ 1 − x(a−1)/2; and c_a ≥ 0. M's eigenvalue
is h c_a(ηh) = φ_a(x)/η; φ_a is nondecreasing on [0,1] (φ_a' = (1−x)^{a−1} ≥ 0) and φ_a(x) ≤ x, so ‖M‖ ≤ φ_a(ηΛ)/η ≤ Λ.
(iii) The ξ_i are independent of F_t and of the participation draws, zero-mean and mutually independent, so cross terms
vanish: E‖n‖² = a^{-2} Σ_i E‖(I − ηH)^{a−1−i}ξ_i‖² ≤ a^{-2}·a·σ² since ‖I − ηH‖ ≤ 1. ∎

## Lemma 2 (exact conditional mean; part (a))
Since χ_k w_k = χ_k π_k/(π_k + π(R_{−k})) and R_{−k} is a function of (χ_j)_{j≠k}, which by A4 is independent of (χ_k, a_k):
E[χ_k w_k M_{k,a_k}] = π_k E[χ_k M_{k,a_k}] E[1/(π_k + π(R_{−k}))] = π_k ω_k M̄_k. With Lemma 1(iii) and θ_t ∈ F_t,
E[ĝ_t | F_t] = Σ_k π_kω_kM̄_k(θ_t − θ_k) = Āθ_t − b̄ = Ā(θ_t − θ̄). Ā is an expectation of symmetric matrices, hence symmetric.
By Lemma 1(ii), M̄_k ⪰ E[χ_k c_{a_k}(ηΛ)] H_k and M̄_k ⪯ P^rep_k H_k, so κ_lo H_π ⪯ Ā ⪯ (max_k ω_kP^rep_k) H_π; κ_lo > 0 because
P(R ≠ ∅) = 1 forces P^rep_k > 0 for some k … more precisely κ_lo > 0 iff every k has P^rep_k > 0 (assumed implicitly; if P^rep_k = 0
drop client k from the sum and the bound reads with the remaining H_k — then θ̄ need not be unique unless the remaining
Σ ⪰ 0 is ≻ 0). Also Σ_k ν_k = Σ_k E[χ_k w_k] = E[Σ_{k∈R} w_k] = P(R ≠ ∅) = 1 (A5).
Taking expectations in θ_{t+1} = θ_t − αĝ_t + β(θ_t − θ_{t−1}) and using E ĝ_t = E E[ĝ_t|F_t] = Ā ē_t gives the mean recursion. ∎

## Lemma 3 (fixed-point bias; part (b))
θ̄ − θ* = Ā^{-1}(b̄ − Āθ*) = Ā^{-1}Σ_kπ_kω_kM̄_k(θ_k − θ*). Since M_{k,a}(θ_k − θ*) = S_{k,a}H_k(θ_k − θ*) = −S_{k,a} g_k*,
M̄_k(θ_k − θ*) = −S̄_k g_k* with S̄_k := E[χ_k S_{k,a_k}] = P^rep_k I − D_k. So Σ_kπ_kω_kS̄_kg_k* = Σ_kν_kg_k* − Σ_kπ_kω_kD_kg_k*, and
Σ_kν_kg_k* = Σ_k(ν_k − π_k)g_k* because Σ_kπ_kg_k* = ∇F_π(θ*) = 0. This is the exact formula. Bounds: Cauchy–Schwarz,
‖Σ_k(ν_k − π_k)g_k*‖ ≤ Σ_k (|ν_k − π_k|/√π_k)(√π_k‖g_k*‖) ≤ √χ²(ν‖π)·ζ*; and ‖D_k‖ ≤ δ_k (Lemma 1(ii), averaged). Let v be the
bracket; B_fp = ½ vᵀĀ^{-1}H_πĀ^{-1}v. From Ā ⪰ κ_loH_π: H_π ⪯ Ā/κ_lo, so Ā^{-1}H_πĀ^{-1} ⪯ Ā^{-1}/κ_lo ⪯ H_π^{-1}/κ_lo² ⪯ I/(κ_lo²μ). ∎
*Sanity cases.* Full participation with identical deterministic step counts and common H: A_k = π_k M_a(H), Ā = M_a(H) and
θ̄ = θ*. If all g_k* = 0 (no heterogeneity), θ̄ = θ*. Numerically (`checks/check_m0.out`): ‖θ̄ − θ*‖ = 0.290, the long-run
simulated mean is within 0.002 of θ̄ and 0.289 from θ*.

## Lemma 4 (zero-mean decomposition)
ĝ_t = 𝐀_t e_t + ζ_t (add and subtract Σ_R w_kM_{k,a_k}θ̄). E𝐀_t = Ā, Eζ_t = Āθ̄ − b̄ = 0; (𝐀_t, ζ_t) is a function of the
round-t draws, hence independent of F_t. E‖ζ_t‖² = V_het + V_noise: the cross term is zero because E[n | participation] = 0.
V_het ≤ E Σ_{k∈R} w_k ‖M_{k,a_k}(θ̄ − θ_k)‖² (Jensen, Σ_R w_k = 1) ≤ Σ_k ν_k ‖H_k(θ̄ − θ_k)‖² because ‖Mv‖ = ‖S Hv‖ ≤ ‖Hv‖
and E[χ_kw_k] = ν_k; H_k(θ̄ − θ_k) = ∇F_k(θ̄). V_noise = E Σ_R w_k² E‖n_k‖² (clients' noises independent, zero mean)
≤ σ² E Σ_R w_k²/a_k. ∎

## Lemma 5 (deterministic heavy ball: discounted observability Gramian)
Let 𝒯̄ = [[Σ, −βI],[I, 0]] with Σ := (1+β)I − αĀ, 𝒥 := [I; 0] ∈ ℝ^{2d×d}. Write G_j := g_j(Ā), g_0 = 1, g_1(λ) = s(λ),
g_{j+1} = s g_j − β g_{j−1} (G_{−1} := 0). For r ∈ (ρ̄², 1] define P_r := Σ_{j≥0} r^{−j} (𝒯̄ᵀ)^j 𝒥𝒥ᵀ 𝒯̄^j. Then:
(i) the series converges; (ii) 𝒯̄ᵀP_r𝒯̄ = r(P_r − 𝒥𝒥ᵀ); (iii) P_r ⪰ 𝒥𝒥ᵀ; (iv) 𝒯̄^j𝒥 = [G_j; G_{j−1}] and 𝒥ᵀP_r𝒥 = Σ_j r^{−j}G_j²
= Γ_r = γ_r(Ā) with the closed form of the statement; (v) for x_0 = (e_0, e_0), x_0ᵀP_rx_0 ≤ C_0(r).
*Proof.* Σ is a polynomial in the symmetric Ā, so in an orthonormal eigenbasis of Ā, 𝒯̄ is a direct sum of 2×2 blocks
T(λ) = [[s(λ), −β],[1, 0]] with characteristic polynomial z² − s z + β. (i) ρ(𝒯̄) = ρ̄ < √r, so ‖𝒯̄^j‖ ≤ C(ρ̄+ε)^j with
ρ̄ + ε < √r (Gelfand's formula); the series converges absolutely. (ii) Shift the summation index:
𝒯̄ᵀP_r𝒯̄ = Σ_{j≥0} r^{−j}(𝒯̄ᵀ)^{j+1}𝒥𝒥ᵀ𝒯̄^{j+1} = r Σ_{j≥1} r^{−j}(𝒯̄ᵀ)^j𝒥𝒥ᵀ𝒯̄^j = r(P_r − 𝒥𝒥ᵀ). (iii) the j = 0 term is 𝒥𝒥ᵀ and the
others are ⪰ 0. (iv) Induction: 𝒯̄[G_j; G_{j−1}] = [ΣG_j − βG_{j−1}; G_j] = [G_{j+1}; G_j]; base 𝒥 = [G_0; G_{−1}]. Hence
𝒥ᵀ𝒯̄^j𝒥 = G_j (symmetric) and 𝒥ᵀP_r𝒥 = Σ r^{−j}G_j². Per eigenvalue, h_j := r^{−j/2}g_j(λ) satisfies h_{j+1} = φ₁h_j + φ₂h_{j−1}
with φ₁ = s/√r, φ₂ = −β/r, whose characteristic roots are z_i/√r, inside the unit disk. Σ_j h_j² is the stationary variance
of the AR(2) Y_{t+1} = φ₁Y_t + φ₂Y_{t−1} + ε_t with unit white noise (Y_{t+1} = Σ_j h_j ε_{t−j}). Yule–Walker: with γ_i = E Y_tY_{t−i},
γ₁ = φ₁γ₀ + φ₂γ₁, γ₂ = φ₁γ₁ + φ₂γ₀, γ₀ = φ₁γ₁ + φ₂γ₂ + 1, whence γ₀ = (1 − φ₂)/((1 + φ₂)((1 − φ₂)² − φ₁²)). Substituting φ₁, φ₂ and
multiplying through by r³ gives γ_r(λ) = r²(r+β)/((r−β)((r+β)² − r s²)) (checked: `checks/check_ms_sympy.py`, rel. error 1e−13).
At r = 1 it is (1+β)/((1−β) αλ (2(1+β) − αλ)), the gain in `02_math/07` Prop 7.5. (v) 𝒯̄^j[0; I] = 𝒯̄^{j−1}[−βI; 0]
= −β[G_{j−1}; G_{j−2}], so 𝒥ᵀ𝒯̄^j x_0 = (G_j − βG_{j−1})e_0, and x_0ᵀP_rx_0 = Σ_j r^{−j}‖(G_j − βG_{j−1})e_0‖². By
‖u − v‖² ≤ (1+ε)‖u‖² + (1+1/ε)‖v‖² and Σ_j r^{−j}‖G_{j−1}e_0‖² = r^{−1}‖e_0‖²_{Γ_r}, this is ≤ ((1+ε) + (1+1/ε)β²/r)‖e_0‖²_{Γ_r};
ε = β/√r gives (1 + β/√r)². ∎

## Lemma 6 (one-step Lyapunov inequality for the random system; part (c))
With x_t := (e_t, e_{t−1}), the unclipped COVER error obeys x_{t+1} = 𝒯_t x_t − α𝒥ζ_t, 𝒯_t := 𝒯̄ − α𝒥E_t𝒥ᵀ
(because e_{t+1} = (1+β)e_t − βe_{t−1} − α(𝐀_te_t + ζ_t) and 𝐀_t = Ā + E_t). For V := xᵀP_rx and every δ > 0:
E[V(x_{t+1}) | F_t] ≤ r V(x_t) − (r − (1+δ)N_r)‖e_t‖² + (1 + 1/δ) Z_r.
*Proof.* Expand V(𝒯_tx − α𝒥ζ) and take E[·|F_t]; (E_t, ζ_t) is independent of F_t, E E_t = 0, E ζ_t = 0.
Quadratic term: E[𝒯_tᵀP_r𝒯_t] = 𝒯̄ᵀP_r𝒯̄ + α²𝒥E[E_tΓ_rE_t]𝒥ᵀ (the linear-in-E_t terms vanish) = r(P_r − 𝒥𝒥ᵀ) + α²𝒥E[EΓE]𝒥ᵀ.
Cross term: E[𝒯_tᵀP_r𝒥ζ_t] = 𝒯̄ᵀP_r𝒥E[ζ_t] − α𝒥E[E_tΓ_rζ_t] = −α𝒥c, c := E[E_tΓ_rζ_t]; it contributes +2α²e_tᵀc.
Constant term: α²E[ζᵀΓ_rζ] = Z_r. So E[V_{t+1}|F_t] = rV_t − r‖e_t‖² + α²e_tᵀE[EΓE]e_t + 2α²e_tᵀc + Z_r.
Since Γ_r ⪰ 0, Cauchy–Schwarz for the semi-inner product (u,v) ↦ E[uᵀΓ_rv] gives |e_tᵀc| = |E[(E_te_t)ᵀΓ_rζ_t]|
≤ (e_tᵀE[EΓE]e_t)^{1/2}(E ζᵀΓζ)^{1/2}, and 2ab ≤ δa² + b²/δ. Finally e_tᵀE[EΓE]e_t ≤ (N_r/α²)‖e_t‖². ∎
*Part (c).* If (1+δ)N_r ≤ r: E V_{t+1} ≤ r E V_t + (1+1/δ)Z_r; iterate: E V_T ≤ r^T V_0 + (1+1/δ)Z_r/(1−r). Lemma 5(iii) gives
‖e_T‖² ≤ V_T and 5(v) gives V_0 ≤ C_0(r). The mean ē obeys x̄_{t+1} = 𝒯̄x̄_t, so V(x̄_{t+1}) = r(V(x̄_t) − ‖ē_t‖²) ≤ rV(x̄_t). ∎
*Check:* `checks/check_m0.py` (d = 6, 3 dense blocks, GPT-2 law, η = 0.02, (η_s, β) = (1, 0.5)): bound 3.86 vs Monte-Carlo
E‖e_T‖² = 0.42 ± 0.06 (holds; loose by the factor (1+1/δ)/(1−r)).

## Lemma 7 (stationary level; part (d))
Assume ρ̄ < 1 and N_1 < 1. Use Lemma 6's exact identity at r = 1 (no Young step), take full expectations, and use
E[e_t] = ē_t: E V_{t+1} = E V_t − E‖e_t‖² + α²E[e_tᵀE[EΓ_1E]e_t] + 2α²ē_tᵀc + Z_1 ≤ E V_t − (1 − N_1)E‖e_t‖² + 2α²‖c‖‖ē_t‖ + Z_1.
Summing over t < T: (1 − N_1)Σ_{t<T}E‖e_t‖² ≤ V_0 + T Z_1 + 2α²‖c‖Σ_t‖ē_t‖, and Σ_t‖ē_t‖ < ∞ by part (c)'s deterministic bound
with any r ∈ (ρ̄², 1). So limsup_T T^{−1}Σ_{t<T}E‖e_t‖² ≤ Z_1/(1 − N_1). Existence of the limit: for the homogeneous system
(ζ ≡ 0) the same identity gives E V_{t+1} ≤ E V_t − (1 − N_1)E‖e_t‖², so Σ_t E‖e_t‖² < ∞ and E‖x_t‖² → 0 for every initial
x_0; hence the second-moment operator 𝓛(X) := E[𝒯_tX𝒯_tᵀ] satisfies 𝓛^t(X_0) → 0 on the PSD cone, which spans the symmetric
matrices, so ρ(𝓛) < 1. The inhomogeneous second moments E[x_tx_tᵀ] obey an affine recursion driven by 𝓛 with forcing terms
that are constant (α²E[𝒥ζζᵀ𝒥ᵀ]) or decay geometrically (terms linear in E x_t), so they converge; the Cesàro bound is then a
bound on the limit. *Commuting case.* If all H_k commute, all M_{k,a}, 𝐀_t, Ā, Γ_1 are diagonal in one orthonormal basis,
and coordinate i obeys the scalar recursion e_{i,t+1} = s_i e_{i,t} − βe_{i,t−1} + w_{i,t}, w_{i,t} := −α(E_{ii,t}e_{i,t} + ζ_{i,t}),
a martingale-difference input. By orthogonality of martingale differences, E e_{i,t}² = (transient) + Σ_s g_{t−1−s}(λ_i)² E w_{i,s}²,
and E w_{i,s}² = α²(Var(A_ii)E e_{i,s}² + 2E[E_{ii}ζ_i]E e_{i,s} + E ζ_i²) (e_{i,s} is independent of round-s draws). In the limit
E e_{i,s} → 0, giving E e_{i,∞}² = α²γ_1(λ_i)Eζ_i²/(1 − α²γ_1(λ_i)Var(A_ii)), i.e. equality per direction. ∎

## Lemma 8 (rate; part (e))
For 0 ≤ β < 1 and 0 < αλ ≤ (1+√β)²: ρ₂(1+β−αλ, β) ≤ max{√β, 1 − αλ/(1−β)}.
*Proof.* Let s = 1+β−αλ, roots z_±, z_+z_− = β, z_+ + z_− = s, (1 − z_+)(1 − z_−) = 1 − s + β = αλ. If s² < 4β the roots are
complex conjugate and |z|² = z_+z_− = β. If s² ≥ 4β and s ≥ 0 (i.e. αλ ≤ (1 − √β)²), the roots are real and nonnegative;
both are < 1 (if z_+ ≥ 1 then (1−z_+)(1−z_−) = αλ > 0 forces z_− > 1 too, so z_+z_− > 1 > β, contradiction). Then
z_− = β/z_+ ≥ β, so 1 − z_− ≤ 1 − β and 1 − z_+ = αλ/(1 − z_−) ≥ αλ/(1−β). At αλ = (1+√β)², s = −2√β and the double root
is −√β. The bound is nonincreasing in λ, so ρ̄ ≤ max{√β, 1 − αλ_min(Ā)/(1−β)} and λ_min(Ā) ≥ κ_loμ (Lemma 2). ∎
*Loss decomposition.* E F_π(θ_T) − F* = ½E‖e_T + (θ̄ − θ*)‖²_{H_π}; expand, use E e_T = ē_T, ‖·‖_{H_π}² ≤ L_π‖·‖², part (c). ∎
*Noise-level bounds.* E[EΓE] ⪯ ‖Γ‖E[E²] and E ζᵀΓζ ≤ ‖Γ‖E‖ζ‖²; then Lemma 4. ∎

## Lemma 9 (clipping; part (f), (f′))
(i) ‖b_{t,l}‖ = ‖Σ_R w_k(ỹ_{k,l} − y_{k,l})‖ ≤ Σ_R w_k n_{k,l}(1 − min(1, c m_l/n_{k,l})) = Σ_R w_k (n_{k,l} − c m_l)_+ = τ_{t,l}(c).
(ii) |R| = 1: m = n, so cm ≥ n iff c ≥ 1. |R| = 2: numpy's median is (n_1+n_2)/2, so c m ≥ n_1 + n_2 ≥ max for c ≥ 2.
(iii) If more than |R|/2 reporters have n ≤ Y: for |R| = 2j+1 at least j+1 values are ≤ Y, so the middle order statistic is
≤ Y; for |R| = 2j at least j+1 are ≤ Y, so both middle order statistics and their mean are ≤ Y. Each clipped norm is
min(n, cm) ≤ cm ≤ cY.
(iv) β = 0. The clipped error obeys e_{t+1} = h_t − αb_t, h_t := (I − α𝐀_t)e_t − αζ_t, where 𝐀_t, ζ_t are built from the
unclipped reports at the (clipped) iterate θ_t, so Lemma 4 applies verbatim. E[(I − α𝐀)²] = I − 2αĀ + α²E𝐀²; 𝐀 ⪰ 0 gives
𝐀² ⪯ ‖𝐀‖𝐀 ⪯ Λ_𝐀𝐀, so E[(I−α𝐀)²] ⪯ I − α(2 − αΛ_𝐀)Ā ⪯ (1 − c_0)I. Cross term: E[(I − α𝐀_t)ζ_t] = −αE[E_tζ_t], so
−2αe_tᵀE[(I−α𝐀)ζ] = 2α²e_tᵀE[Eζ] ≤ (c_0/2)‖e_t‖² + 2α⁴‖E[Eζ]‖²/c_0. So E[‖h_t‖²|F_t] ≤ (1 − c_0/2)‖e_t‖² + Q,
Q := α²V_ζ + 2α⁴‖E[E_tζ_t]‖²/c_0. Pointwise ‖h − αb‖² ≤ (1+ε)‖h‖² + (1+1/ε)α²‖b‖² with ε = c_0/4, and
(1 + c_0/4)(1 − c_0/2) ≤ 1 − c_0/4: E‖e_{t+1}‖² ≤ (1 − c_0/4)E‖e_t‖² + (1 + c_0/4)Q + (1 + 4/c_0)α²E‖b_t‖², with
‖b_t‖² = Σ_l‖b_{t,l}‖² ≤ Σ_l τ_{t,l}(c)². Unroll. ∎ (With b ≡ 0 this is also a Euclidean β = 0 bound for unclipped COVER.)
(v) β > 0. Pointwise V(𝒯x − α𝒥ζ − α𝒥b) ≤ (1+ε)V(𝒯x − α𝒥ζ) + (1+1/ε)α² bᵀΓ_r b; E[V(𝒯_tx_t − α𝒥ζ_t)|F_t] ≤ rV_t + (1+1/δ)Z_r by
Lemma 6; ε = (1−r)/(2r). Unroll. ∎
**Remark 7 (why the clip bound is left conditional).** Clipping only shrinks, so ‖b_t‖² ≤ Σ_R w_k‖y_k‖² ≤ 2Λ_M²‖e_t‖² + (terms
without e), Λ_M := max over the support of ‖M_{k,a}‖. Inserting this in (iv) needs 2(1 + 4/c_0)α²Λ_M² < c_0/4, i.e. roughly
Λ_M < (2 − αΛ_𝐀)λ_min(Ā)/(4√2); but Λ_M ≥ ‖Ā‖ ≥ λ_min(Ā), so it never holds. A primitive-only bound on B_T is open; D.1
analyses the clip exactly in the regime where it matters (signal-dominated excursions).

## Assumption → where used
| assumption | used in |
|---|---|
| A1 | Lemma 1(i) (linear gradients), 3 (g_k*, θ*), 4 |
| A2 | Lemma 1(ii)-(iii) (spectral bounds, ‖I − ηH‖ ≤ 1), hence κ_lo, δ_k, Λ_𝐀 |
| A3 | Lemma 1(iii), 2 (noise mean zero), 4 (V_noise, zero cross term) |
| A4 | Lemma 2 (factorisation giving ω_k), 4 and 6 (round draws independent of F_t, i.i.d. over t) |
| A5 | Lemma 0, Σν_k = 1, w well defined |
| A6 | Lemma 5(i) (Gramian converges), 7, 8 |
| A7 | Lemma 0, constancy of M_{k,a}, Ā, θ̄ over rounds |

## Open gaps (to be closed or narrowed)
G1. Decaying η_t (A7): Ā, θ̄ move with t; needs a two-time-scale or per-stage argument. D.1(c) covers finite-time excursions.
G2. Clip bound in primitives (Remark 7).
G3. Part (c) is loose (factor ≈ 9 in the check) because of (1+1/δ)/(1−r); part (d) is the sharp stationary statement.
G4. κ_lo > 0 needs P^rep_k > 0 for every client; with a never-reporting client the bias formula still holds on the reduced sum.
