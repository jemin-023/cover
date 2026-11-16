# Proof of claim A2.M0 (prover-3). Statement: `A2M0_statement.md`. Code: `m0_exact.py`; checks: `check_A2.py`.

Notation as in the statement. All vectors are columns; vec is row-major, so vec(X S Yᵀ) = (X⊗Y) vec S.
No external results are cited; every step is proved here.

## Lemma 1.1 (one client's local path is affine in the start point)
Fix client k, a round, and its executed step sequence (masks S_1,…,S_a; determined by A3's draws). Let e_j = θ^{(j)} − θ_k
be the local iterate offset. By A2, e_{j+1} = A_j e_j − η P_{S_j}ξ_j with A_j = I − ηP_{S_j}H_k. By induction,
  e_a = Φ e_0 − η Σ_{j<a} Ψ_j P_{S_j} ξ_j,   Φ = A_{a−1}⋯A_0,   Ψ_j = A_{a−1}⋯A_{j+1} (Ψ_{a−1} = I).
The code's report on a reported group g is y_{k,g} = −P_g(θ^{(a)} − θ_t)/(η n_{g,k}) (`Fed.local`: rep = −d/(lr·steps), with
steps = n_{g,k} = a for every trained group in the COVER and top-only arms). Since θ^{(a)} − θ_t = e_a − e_0,
  y_k = Σ_{g rep.} P_g y_{k,g} = D_k(I − Φ)e_0/η + D_k Σ_j Ψ_j P_{S_j} ξ_j,  D_k = Σ_{g rep.} P_g/n_{g,k}.
So y_k = G_k(θ_t − θ_k) + n_k, G_k = D_k(I−Φ)/η, E[n_k | steps] = 0, Cov(n_k | steps) = D_k(Σ_j Ψ_jP_{S_j}Σ_kP_{S_j}Ψ_jᵀ)D_k
(independence of the ξ_j, A2). G_k and Cov(n_k|·) are deterministic functions of the step sequence. ∎

**Lemma 1.2 (one-phase form; drift).** If all a steps use the same mask S then, writing coordinates as (S, Sᶜ),
I − ηP_SH_k = [[A, −ηH_{SSᶜ}],[0, I]] with A = I − ηH_{SS}; by induction its i-th power is
[[A^i, −ηΣ_{j<i}A^jH_{SSᶜ}],[0, I]]. Hence I − Φ = [[I − A^a, ηΣ_{j<a}A^jH_{SSᶜ}],[0,0]] and, as
I − A^a = (Σ_{j<a}A^j)(I − A) = aφ_a(ηH_{SS})ηH_{SS},
  G_k = (1/a)·[[aφ_a(ηH_{SS})H_{SS}, aφ_a(ηH_{SS})H_{SSᶜ}],[0,0]] = φ_a(ηH_{SS}) P_S H_k  (S-rows),  zero Sᶜ-rows.
Drift bound: for x ∈ [0,1] and integer a ≥ 1, φ_a(x) = (1/a)Σ_{i<a}(1−x)^i satisfies 1 − (a−1)x/2 ≤ φ_a(x) ≤ 1
(upper: (1−x)^i ≤ 1; lower: Bernoulli (1−x)^i ≥ 1 − ix for x ≤ 1, then (1/a)Σ_{i<a} i = (a−1)/2). For a full-depth
client (S = all) G_k = φ_a(ηH_k)H_k is a function of H_k; on each eigenvalue λ ∈ [0, 1/η] the eigenvalue of H_k − G_k
is λ(1 − φ_a(ηλ)) ∈ [0, ηλ²(a−1)/2]. Averaging over a (given report): 0 ⪯ H_k − Ḡ_k ⪯ ½η(E[a|report] − 1)H_k². ∎

## Lemma 1.3 (round map)
Given the round's report pattern (which clients report which groups) and the step sequences, the code
(`run`, lines 312–330) computes for each group g with R_g ≠ ∅: Δ_g = −ητ_eff Σ_{k∈R_g} w^g_k P_g y_k,
m_g ← βm_g + Δ_g, θ_g ← θ_g + η_s m_g; groups with R_g = ∅ are skipped. With Q_k = Σ_g w^g_k P_g (diagonal, zero
off the groups k reports) and E_R = Σ_{g:R_g≠∅}P_g, and because Q_kP_g = 0 for groups k does not report:
  Δ = −ητ_eff Σ_k Q_k y_k = −ητ_eff (M̃ (θ_t;1) + N),  M̃ = Σ_k Q_k[G_k, −G_kθ_k],  N = Σ_k Q_k n_k,
  m_{t+1} = E_R(βm_t + Δ) + (I − E_R)m_t = (I − (1−β)E_R)m_t + Δ   (Δ vanishes on empty groups),
  θ_{t+1} = θ_t + η_s E_R m_{t+1} = θ_t + η_sβE_R m_t + η_sΔ     (E_R(I−(1−β)E_R) = βE_R, E_RΔ = Δ).
Substituting Δ gives z_{t+1} = 𝒜̃ z_t + 𝒩 with 𝒜̃, 𝒩 as in Theorem 1 (α = η_sητ_eff). ∎

## Lemma 1.4 (independence structure)
The round-t draws (presence, u, crash, f, step noises) are independent of z_t (z_t is a function of earlier rounds
only, A2–A3) and iid over t. 𝒜̃_t is a function of the participation draws only; 𝒩_t = −JN with E[N | participation
draws] = 0 by Lemma 1.1. Moreover, given the report pattern R (which clients report which groups), the step counts of
different clients are independent, and the conditional law of client k's step sequence given R is its law given its own
report type (clients' draws are independent, and R is the product of the clients' own type indicators). ∎

## Theorem 1 — proof
(a) Second moments. S̃_{t+1} = E[(𝒜̃z + 𝒩)(𝒜̃z + 𝒩)ᵀ] = E[𝒜̃ S̃_t 𝒜̃ᵀ] + E[𝒩𝒩ᵀ], the cross terms vanishing because
E[𝒩 | 𝒜̃, z_t] = 0 and z_t is independent of (𝒜̃, 𝒩) (Lemma 1.4). In vec form vec S̃_{t+1} = E[𝒜̃⊗𝒜̃] vec S̃_t + vec E𝒩𝒩ᵀ.
(b) Finite-sum formula (1.5). Condition on the report pattern R (finitely many values; P(R) = Π_k P(type_k)).
With B := JM̃P̃ and 𝒜̃₀(R) the deterministic part,
  E[𝒜̃⊗𝒜̃ | R] = 𝒜̃₀⊗𝒜̃₀ − 𝒜̃₀⊗(J M̄_R P̃) − (J M̄_R P̃)⊗𝒜̃₀ + (J⊗J) E[M̃⊗M̃ | R] (P̃⊗P̃),
  M̄_R = Σ_{k∈R} Q_k Ḡ̃_k,  E[M̃⊗M̃ | R] = Σ_{k≠j∈R}(Q_k⊗Q_j)(Ḡ̃_k⊗Ḡ̃_j) + Σ_{k∈R}(Q_k⊗Q_k)E[G̃_k⊗G̃_k | type_k],   (1.5)
  E[𝒩𝒩ᵀ | R] = J (Σ_{k∈R} Q_k E[Cov(n_k|·) | type_k] Q_k) Jᵀ,
where G̃_k = [G_k, −G_kθ_k] and Ḡ̃_k = E[G̃_k | type_k]; the factorisation over k ≠ j is Lemma 1.4. Summing over R with
weights P(R) gives the exact operator (implemented line by line in `m0_exact.operator`).
(c) Convergence. Order the entries of S̃ as (S = E zzᵀ restricted to (θ,m); μ = E(θ,m); 1). Because the last row of
𝒜̃ is e_lastᵀ, E[𝒜̃⊗𝒜̃] is block upper-triangular in this ordering with diagonal blocks E[𝒜⊗𝒜], E[𝒜] (twice) and 1:
  μ_{t+1} = Ā μ_t + b̄,   vec S_{t+1} = E[𝒜⊗𝒜] vec S_t + L μ_t + const,   (L linear)
with Ā = E𝒜 and b̄ = E[J M̃ e_last-part]. By A5 and Lemma S, ρ(Ā) < 1 and ρ(E𝒜⊗𝒜) < 1. For a linear recursion
x_{t+1} = T x_t + f_t with ρ(T) < 1 and f_t → f, x_t → (I − T)^{-1}f (Gelfand: ‖T^n‖ ≤ C ϱ^n for some ϱ < 1, so
x_t = T^t x_0 + Σ_{j<t} T^{t−1−j} f_j and the tail sums converge). Apply first to μ_t, then to S_t. The limit is the
unique solution of the stationary system (I − E[𝒜̃⊗𝒜̃]) vec S̃ = vec E𝒩𝒩ᵀ with S̃_{last,last} = 1 (this is what
`m0_exact.exact` solves; uniqueness from invertibility of the two diagonal blocks).
(d) Loss. F_π(θ) − F* = ½(θ − θ*)ᵀH_π(θ − θ*) (expand Σπ_kF_k around the minimiser θ* of A1), so
E F_π(θ_t) − F* = ½(Eθ_t − θ*)ᵀH_π(Eθ_t − θ*) + ½tr(H_π Cov θ_t) → the stated limit. ∎

## Lemma S — proof
Let 𝒯(Y) = E[𝒜Y𝒜ᵀ] on complex d'×d' matrices (its matrix in vec form is E[𝒜⊗𝒜], so ρ(𝒯) = ϱ₂). For Hermitian
Y ⪰ 0: 𝒯(Y) − ĀYĀ* = E[(𝒜 − Ā)Y(𝒜 − Ā)*] ⪰ 0 (𝒜 real), and 𝒯 is monotone (Y₁ ⪰ Y₂ ⇒ 𝒯Y₁ ⪰ 𝒯Y₂). By induction
𝒯ⁿ(Y) ⪰ ĀⁿYĀⁿ*. If Āv = λv with |λ| ≥ 1, v ≠ 0, then v*𝒯ⁿ(vv*)v ≥ |λ|^{2n}‖v‖⁴ ≥ ‖v‖⁴ for all n, whereas ρ(𝒯) < 1
forces 𝒯ⁿ → 0. Contradiction. ∎

## Proposition 1 — proof
Fixed point of μ_{t+1} = Āμ_t + b̄ (exists uniquely, ρ(Ā) < 1). Taking expectations in Lemma 1.3 with Ē := E E_R,
M̄ = E[M̃ first block], c̄ = −E[M̃ last column]:
  θ-rows: 0 = η_sβĒ m̄ − α(M̄θ̄ − c̄);   m-rows: 0 = −(1−β)Ē m̄ − ητ_eff(M̄θ̄ − c̄).
From the m-rows, α(M̄θ̄ − c̄) = −(1−β)η_sĒm̄ (multiply by η_s; α = η_sητ_eff). Inserting this in the θ-rows gives
η_sβĒm̄ + (1−β)η_sĒm̄ = η_sĒm̄ = 0. Ē is diagonal with entries P(R_g ≠ ∅) > 0 (A6), so m̄ = 0, and then M̄θ̄ = c̄. M̄ is invertible: if M̄v = 0, (v, 0)
would be a fixed vector of Ā, contradicting ρ(Ā) < 1. By Lemma 1.4, E[Q_kG_k] = Σ_type E[Q_k 1{type}]E[G_k|type],
i.e. M̄ = Σ_kW_kḠ_k with W_k = Σ_g ω^g_kP_g (for a client with one report type). Bias identity: M̄(θ̄ − θ*) =
c̄ − M̄θ* = Σ_kW_kḠ_k(θ_k − θ*); subtract 0 = Σ_kπ_kH_k(θ_k − θ*) (definition of θ*) and split
W_kḠ_k − π_kH_k = (W_k − π_kI)Ḡ_k + π_k(Ḡ_k − H_k). The drift bound is Lemma 1.2.
Top-only: Lemma 1.2 with S = T for a weak client gives zero B-rows and T-rows φ_s(ηH_{k,TT})P_TH_k; the B-rows of
M̄θ̄ = c̄ therefore contain only clients that report B, i.e. strong clients (ALGO_AS_CODED: R_B ⊆ strong). Common H,
M0-lin: G_k = Σ_{g rep.}P_gH, so M̄ = Σ_gP_gH(Σ_kω^g_k) = H (A9: Σ_kω^g_k = P(R_g≠∅) = 1) and c̄ = Σ_gP_gHΘν^g;
θ̄ − θ* = H^{-1}Σ_gP_gH(Θν^g − θ*) = H^{-1}Σ_gP_gHΘ̃ν^g (Σ_kν^g_k = 1). ∎

## Theorem 2 — proof
(i) Under A7–A9, every reporting client has G_k = Σ_{g rep.}P_gH, so Q_kG_k = Q_kH and M̃'s first block is
Σ_kQ_kH = Σ_gP_g(Σ_{k∈R_g}w^g_k)H = H (A9: every R_g ≠ ∅, weights sum to 1), and E_R = I. The map becomes
  m_{t+1} = βm_t − ητ_eff(Hθ_t − c_t + N_t),  θ_{t+1} = θ_t + η_s m_{t+1},  c_t = Σ_kQ_kHθ_k = Σ_gP_gHΘw^g.
With m_0 = 0 and θ_{−1} := θ_0, η_sm_t = θ_t − θ_{t−1}, so θ_{t+1} = θ_t + β(θ_t − θ_{t−1}) − α(Hθ_t − c_t + N_t).
(ii) Mean: θ̄ = H^{-1}c̄ (Prop 1). Fluctuation x_t = θ_t − Eθ_t obeys x_{t+1} = ((1+β)I − αH)x_t − βx_{t−1} + αε_t,
ε_t = (c_t − c̄) − N_t: iid, mean 0, independent of (x_s)_{s≤t}, with Cov ε = Cov(c) + E[Cov(N|·)] (cross term zero
because E[N | participation draws] = 0) = Σ_ε as stated (Cov c = Σ_{g,h}P_gHΘ̃Cov(w^g,w^h)Θ̃ᵀHP_h, using Σ_kw^g_k ≡ 1
to replace Θ by Θ̃; E Cov(N|·) = E Σ_kQ_kCov(n_k|·)Q_k by independence of different clients' noises).
(iii) Diagonalise H = UΛUᵀ, x̃ = Uᵀx: each coordinate is the scalar AR(2) x̃_{i,t+1} = φ₁x̃_{i,t} + φ₂x̃_{i,t−1} + αε̃_{i,t},
φ₁ = 1 + β − αλ_i, φ₂ = −β (coordinates are driven by correlated innovations but evolve separately).
Stability: the characteristic polynomial z² − φ₁z + β has both roots in the open unit disc iff |β| < 1 and
|φ₁| < 1 + β. [Proof (monic real quadratic p(z) = z² − φ₁z + β): if the roots are complex conjugate, |z|² = β, so both lie in the
open disc iff 0 ≤ β < 1, and then |φ₁| < 2√β ≤ 1 + β holds automatically (complex roots ⇔ φ₁² < 4β). If the roots
r₁ ≤ r₂ are real: p(1) = 1 − φ₁ + β > 0 and p(−1) = 1 + φ₁ + β > 0 mean ±1 ∉ [r₁, r₂], so [r₁, r₂] lies in (−∞,−1),
(−1,1) or (1,∞); the outer two give |r₁r₂| = |β| > 1. Hence |β| < 1 and |φ₁| < 1 + β imply both roots in (−1,1); the
converse is immediate (p(±1) = (±1 − r₁)(±1 − r₂) > 0, |β| = |r₁r₂| < 1).] |1 + β − αλ| < 1 + β ⇔
0 < αλ < 2(1+β). The (θ, m) map is deterministic-linear plus additive noise here, so A5 is exactly this condition.
(iv) Stationary variance (Yule–Walker, valid because ε̃_t is uncorrelated with x̃_{t−1}, x̃_{t−2}, and the second-moment
recursion of the stable companion system converges to its unique fixed point): with s² = α²Var ε̃_i,
γ₁ = φ₁γ₀/(1 − φ₂), γ₂ = φ₁γ₁ + φ₂γ₀, γ₀ = φ₁γ₁ + φ₂γ₂ + s² ⇒ γ₀ = s²(1 − φ₂)/((1 + φ₂)((1 − φ₂)² − φ₁²)).
Here 1 − φ₂ = 1 + β, 1 + φ₂ = 1 − β, (1+β)² − (1+β−αλ)² = αλ(2(1+β) − αλ), so
  λ_iγ₀ = α(1+β)Var ε̃_i / ((1−β)(2(1+β) − αλ_i)).
(v) ½tr(H Cov θ) = ½Σ_iλ_iγ₀(i) = κ Σ_i u_iᵀΣ_εu_i/(2(1+β) − αλ_i) = κ tr(Σ_ε𝓡). Bias: ½bᵀHb with b = θ̄ − θ*. ∎

## Corollary 3 — proof
Under A10, Γ = ZΠ with Z = [ζ_1…ζ_K], Π = I − π1ᵀ; rows of Z in different groups are independent and, within group g,
E[P_gZXZᵀP_g] = τ²_g tr(X) P_g for any fixed K×K matrix X. Then
 bias: E½uᵀH^{-1}u, u = Σ_gP_gΓν^g ⇒ ½Σ_gτ²_g‖Πν^g‖² tr(P_gH^{-1}), and ‖Πν^g‖² = ‖ν^g − π‖² because 1ᵀν^g = 1;
 participation: E tr(Σ_{g,h}P_gΓC^{gh}ΓᵀP_h𝓡) = Σ_gτ²_g tr(ΠC^{gg}Πᵀ) tr(P_g𝓡), and C^{gg}1 = Cov(w^g, 1ᵀw^g) = 0, so
 tr(ΠC^{gg}Πᵀ) = tr C^{gg};
 noise: with Σ_k = Σ_gσ²_gP_g and one-phase steps, Cov(n_k|·) = Σ_gσ²_gP_g/n_{g,k} in M0-lin, giving κΣ_gσ²_gV^g tr(P_g𝓡).
For H = hI: tr(P_gH^{-1}) = d_g/h, tr(P_g𝓡) = d_g/(2(1+β) − αh), and κ/(2(1+β) − αh) = 1/(2hR_HB), ½/h = R_HB/(2hR_HB). ∎
(The RE expectation is over the offsets only; the participation and noise expectations are exact.)

## Corollary 4 — proof
Theorem 1(a)–(b) hold round by round with η replaced by η_t (nothing in Lemmas 1.1–1.4 uses constancy of η); iterate. ∎

## Assumption → where used
| assumption | used in |
|---|---|
| A1 | Lemma 1.1 (affine gradient), Thm 1(d) (loss identity), Prop 1 (θ* definition) |
| A2 | Lemma 1.1 (noise mean 0, covariance), Lemma 1.4 |
| A3 | Lemma 1.3 (exact code map, skip of empty groups), Lemma 1.4 (factorisation in (1.5)) |
| A4 | Thm 1(c) (time-homogeneous operator); dropped in Cor 4 |
| A5 | Thm 1(c), via Lemma S for the mean |
| A6 | Prop 1 (m̄ = 0) |
| A7, A8, A9 | Thm 2(i) (deterministic M = H, E_R = I) |
| A10 | Cor 3 |
