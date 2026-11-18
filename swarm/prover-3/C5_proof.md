# Proofs for claim C.5 (KOMA) — prover-3

Notation and assumptions: `C5_statement.md`. Round t's **metadata** M_t = (presence, rounding, crash, probe draws of all
clients) = (R_g, n_{g,k})_{g,k}; by A3 the M_t are iid and independent of everything before round t. The state is
x_t = (θ_t, m_t, d_t) (d_t = all memories); Θ = (θ_1, …, θ_K) is fixed (or random and independent of all draws,
in which case everything below holds conditionally on Θ).

## Lemma 1 (random affine round map)
Under A1–A3 (exact M0 or M0-lin) there are matrices 𝒜(M), 𝒜^Θ(M), 𝓛(M), measurable functions of the metadata only,
such that x_{t+1} = 𝒜(M_t) x_t + 𝒜^Θ(M_t) Θ + 𝓛(M_t) n_t, where n_t stacks the report noises, E[n_t | M_t, past] = 0,
Cov(n_t | M_t) = V(M_t).
*Proof.* Reports: y_{k,g} = P_g G_k(M)(θ_t − θ_k) + n_{k,g} (A2.M0 Lemma 1.1; G_k = H_k-block in M0-lin by A7), linear in
(θ_t, Θ) with metadata-dependent coefficients, and the noise is a linear image of the round's step noises, which are
independent of the state and mean-zero (A2). KOMA's gains K_k = n/(n+λ) and weights w_k depend on M only. Every KOMA
operation (Ĉ, D, memory update, gauge subtraction, heavy ball (m ← βm − ητ_eff D on updated blocks, θ ← θ + η_s m),
the empty-block rule) is linear in (x_t, reports) with M-dependent coefficients. Compose. ∎
(Assumption used: A1 quadratic → reports affine; A2 additive noise; A3 metadata independent of state; A7 in M0-lin.)

## Lemma 2 (A5′ ⇒ mean stability) [same as A2.M0 Lemma S, re-proved for the enlarged state]
Let ϱ₂ = ρ(E[𝒜⊗𝒜]) < 1. For any vector v and t ≥ 1, by independence of M_1, …, M_t,
(E𝒜)^t v = E[𝒜(M_t)⋯𝒜(M_1) v], and by Jensen ‖E X‖² ≤ E‖X‖², so
‖(E𝒜)^t v‖² ≤ E‖𝒜(M_t)⋯𝒜(M_1)v‖² = vec(I)ᵀ (E[𝒜⊗𝒜])^t vec(vvᵀ) ≤ c_δ (ϱ₂ + δ)^t ‖v‖² for every δ > 0.
Hence ρ(E𝒜) ≤ ϱ₂^{1/2} < 1. ∎

## Theorem A (mean fixed point = θ*)
*Proof.* Step 1 (mean recursion). Taking expectations in Lemma 1 and using that 𝒜(M_t) is independent of x_t (x_t is
a function of M_1..M_{t−1}, n_1..n_{t−1}, Θ) and E[𝓛 n | M] = 0: E x_{t+1} = Ā E x_t + Ā^Θ Θ with Ā = E𝒜, Ā^Θ = E𝒜^Θ.
By Lemma 2, ρ(Ā) < 1, so E x_t → x̄, the **unique** solution of x̄ = Ā x̄ + Ā^Θ Θ.
Step 2 (exhibit the solution). Let x* = (θ*, 0, d*) with d*_{k,g} = P_g γ_k, γ_k = H_k(θ* − θ_k). It suffices to show
E[x_{t+1} | x_t = x*] = x* (the left side equals Ā x* + Ā^Θ Θ by Lemma 1). Fix a block g with R_g ≠ ∅.
(a) Reports at θ*: under A7, y_{k,g} = P_g H_k(θ* − θ_k) + n_{k,g} = d*_{k,g} + n_{k,g}.
(b) Ĉ_g = Σ_{R_g} w_k (y_{k,g} − d*_{k,g}) = Σ_{R_g} w_k n_{k,g}; E[Ĉ_g | M] = 0 because w depends on M only.
(c) D_g = Ĉ_g + Σ_k π̃^g_k P_g γ_k. Under A5′ every client reports g with positive probability (a client that never
    reports g has a memory coordinate that is never changed except by the gauge shift, which is common to all clients;
    the difference d_{k,g} − d_{0,g} then evolves as a non-decaying mode, contradicting ρ(Ā) < 1; for the unanchored rule
    the frozen memory is itself an eigenvalue-1 mode), so capable = all clients and π̃^g = π. Then
    Σ_k π_k P_g γ_k = P_g Σ_k π_k H_k(θ* − θ_k) = P_g ∇F_π(θ*) = 0. Hence E[D_g | M] = 0.
(d) Heavy ball: m'_g = β·0 − ητ_eff D_g, θ'_g = θ*_g + η_s m'_g, so E m'_g = 0, E θ'_g = θ*_g. Blocks with R_g = ∅
    are unchanged (= x*).
(e) Memory, anchored rule: for k ∈ R_g, d^{pre}_{k,g} = d*_{k,g} + K_k (n_{k,g} − Ĉ_g), with conditional mean d*_{k,g};
    for k ∉ R_g, d^{pre} = d*. Gauge: d' = d^{pre} − Σ_j π_j d^{pre}_{j,g}, whose mean is d* − Σ_j π_j P_gγ_j = d* by (c).
    Unanchored rule: d^{pre}_{k,g} = d* + K_k n_{k,g}, mean d*, no gauge.
So x* is a fixed point of the mean map; by uniqueness (Step 1), x̄ = x*: lim E θ_t = θ*, bias² = ½(θ̄−θ*)ᵀH_π(θ̄−θ*) = 0. ∎
Assumptions used: A1 (∇F_k affine, Σπ_kH_k(θ*−θ_k) = 0 defines θ*), A2 (mean-zero noise), A3 (independence of M_t),
A7 (in (a); in exact M0, y at θ* has mean P_gG_k(M)(θ* − θ_k) ≠ d* and the cancellation in (b)–(c) fails because
w, K and G_k all depend on n — this is the drift bias the "does NOT claim" line refers to), A5′ (Lemma 2, Step 1, (c)).
**Nothing estimated enters**: λ, w and K are arbitrary metadata functions; the adversarial curvature instance (any
H_k ⪰ 0, any θ_k) satisfies every assumption used, so it cannot create a tilt.

## Theorem B (exact stationary second moments)
*Proof.* From Lemma 1, x_{t+1}x_{t+1}ᵀ expanded; cross terms with 𝓛n vanish in expectation (E[n | M, past] = 0), and
𝒜(M_t), 𝒜^Θ(M_t) are independent of (x_t, Θ). With S^t_xx = E x_t x_tᵀ, S^t_xΘ = E x_t Θᵀ:
S^{t+1}_xΘ = Ā S^t_xΘ + Ā^Θ S_ΘΘ and S^{t+1}_xx = E[𝒜 S^t_xx 𝒜ᵀ] + E[𝒜 S^t_xΘ 𝒜^Θᵀ] + (transpose) + E[𝒜^Θ S_ΘΘ 𝒜^Θᵀ] + E[𝓛V𝓛ᵀ].
In vec form the S_xx map is vec S ↦ E[𝒜⊗𝒜] vec S + (affine), a contraction-in-spectrum under A5′, and the S_xΘ map has
spectral radius ρ(Ā) < 1 (Lemma 2); both converge from any start to the unique fixed points stated (S_xΘ = B S_ΘΘ).
F_π(θ) − F* = ½(θ − θ*)ᵀH_π(θ − θ*) and θ − θ* = C(x, Θ), so E F_π − F* → ½ tr(H_π C S Cᵀ). By Theorem A (M0-lin) the
mean part ½(Cx̄)ᵀH_π(Cx̄) is 0, so the limit is the variance. Finite T: iterate the same recursion with η_t
(`pp_engine.transient`, exact). ∎

## Theorem C (optimal gain)
Setting A11; write p_n = P(report, n) (Σ_n p_n = r > 0) and e⁻_t = o_t − ô_t^{prior}, e⁺_t = o_t − ô_t.
*Step 1 (error recursion).* On a report, ô_t = ô^{prior} + K(n)(o_t + v_t − ô^{prior}), so e⁺ = (1 − 1K)e⁻ − 1Kv;
then e⁻_{t+1} = e⁺_t + u_t. The indicator, n and v_t are independent of e⁻_t (which depends on the past only), so
V⁻_{t+1} = E[(1 − 1K)²] V⁻_t + E[1K²σ²/n] + q. Since 1 − E[(1−1K)²] = E[1K(2 − K)] =: D(K) > 0 is required for a
finite limit, the stationary prior MSE is V⁻(K) = N(K)/D(K), N(K) = q + Σ_n p_n K_n² σ²/n, D(K) = Σ_n p_n K_n(2 − K_n).
*Step 2 (fractional programme).* Let V* = inf_K N/D over {K : D(K) > 0}, and g(V) = inf_K [N(K) − V D(K)]. The
infimum separates over n: for p_n > 0, K_n ↦ p_n[K_n²(σ²/n + V) − 2V K_n] is strictly convex with unique minimiser
K_n = V/(V + σ²/n) and minimum −p_n V²/(V + σ²/n). Thus g(V) = q − Σ_n p_n V²/(V + σ²/n), continuous and strictly
decreasing on (0, ∞) (each V²/(V + c), c > 0, is strictly increasing), g(0+) = q > 0, g(V) → −∞. So g has a unique
zero V° > 0 when q > 0. For any admissible K, N − V*D ≥ 0 by definition of V*, hence g(V*) ≥ 0; for V > V* there is K
with N/D < V, i.e. g(V) < 0; by continuity g(V*) = 0, so V* = V°. At K°_n = V°/(V° + σ²/n), N − V°D = g(V°) = 0 i.e.
N/D = V°: the infimum is attained. Any minimiser K satisfies N(K) − V°D(K) = 0 = g(V°), so it attains the separable
infimum and by strict convexity K_n = K°_n whenever p_n > 0.
*Step 3 (root equation).* With λ* = σ²/V°, K°_n = n/(n + λ*), and g(V°) = 0 reads q = V° Σ_n p_n n/(n + λ*), i.e.
Σ_n p_n n/(n+λ*) = λ* q/σ². The left side decreases strictly from r to 0 and the right side increases strictly from 0, so
the root is unique. Monotonicity K°(1) < K°(2) < … is immediate. For q = 0: g(V) < 0 for all V > 0, so V* = 0, not
attained; N/D → 0 along K ≡ κ → 0 (N/D = κσ̄²/(2 − κ) with σ̄² = Σp_nσ²/n / r). ∎
*BLUE weights.* For unbiased uncorrelated estimates z_k of a common c with variances s_k, Σ w_k z_k with Σw_k = 1 has
variance Σ w_k² s_k, minimised (Lagrange; strictly convex) at w_k ∝ 1/s_k. With s_k = σ²/n_k + V⁻_k and V⁻_k = σ²/λ_k:
1/s_k = (λ_k/σ²)·n_k/(n_k + λ_k) = (λ_k/σ²) K*_k(n_k). ∎ (The uncorrelatedness of the d_k errors is an assumption of
this lemma only; in KOMA they are correlated through the anchor and the gauge. Theorem A does not need it.)

## Theorem D
(i) With H = hI (A8) and A7, y_{k,g} − P_gγ_k = P_g h(θ_t − θ*) + n_{k,g}, so the known-offset direction is
D_g = P_g h(θ_t − θ*) + ε_g, ε_g = Σ_{R_g}(n_{g,k}/N_g) n_{k,g}; under A9 every block is updated every round. ε_t is
white (independent across rounds, mean 0) with Cov = Σ_g σ²_g E[Σ_k (n_k/N_g)²/n_k] P_g = Σ_g σ²_g E[1/N_g] P_g
(A10: Σ_k = Σ_g σ²_g P_g). This is the M0-lin round map of A2.M0 Theorem 2 with zero gradient offsets (Γ = 0, so
ν^g, C^g drop out) and gradient-noise covariance Σ_ε = Σ_g σ²_g U^g P_g. A2.M0 Thm 2 (whose proof treats a heavy ball
driven by a white input of covariance Σ_ε with deterministic first block, `A2M0_proof.md` §Thm 2) gives
lim E F_π − F* = κ tr(Σ_ε 𝓡) = Σ_g σ²_g U^g d_g κ/(2(1+β) − αh) = (1/(2hR_HB)) Σ_g d_g σ²_g U^g. ∎
(Exact-engine check: X-like, η = .02: oracle 0.0026095847914, closed form 0.0026095847914.)
(ii) Subtract (i) from A2.M0 Cor 3 (H = hI form) for COVER. Cauchy–Schwarz, per realisation:
1 = (Σ_k w_k)² = (Σ_k (w_k/√n_k)√n_k)² ≤ (Σ_k w_k²/n_k)(Σ_k n_k), i.e. Σ_k w_k²/n_k ≥ 1/N_g, equality iff w_k ∝ n_k.
Take expectations: V^g ≥ U^g. Under the GPT-2 law COVER's weights are uniform on R_g while n_{g,0} = 40 ≠ n_{g,1} = 20,
so equality fails on an event of positive probability. ∎
(iii) Same subtraction for top-only (Cor 3 holds for any normalised metadata weights, in particular top-only's). U^g(ε)
is a finite mixture, affine in ε through the weak clients' outcome laws, hence continuous; at ε = 0 the reporter/step
law is top-only's and Cauchy–Schwarz gives U^g_top ≤ V^g_top. ∎
(iv) Not proved (open gap 1): the λ → ∞ limit is a singular perturbation (the memory eigenvalues → 1). Numerical
evidence: none yet (the λ = 128, 512 runs were stopped); the screen only shows excess decreasing in λ ≤ 32.

## Assumption → where used
| assumption | used in |
|---|---|
| A1 | Lemma 1; Thm A (a), (c) |
| A2 | Lemma 1; Thm A (b), (e); Thm B |
| A3 | Lemma 1; Lemma 2 (independence); Thm A Step 1; Thm B |
| A5′ | Lemma 2; Thm A Step 1 and (c); Thm B |
| A7 | Thm A (a); Thm D (i) |
| A8, A9, A10 | Thm D |
| A11 | Thm C |
