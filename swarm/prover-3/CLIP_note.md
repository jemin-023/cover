# Clipping relative to the exact recursion (prover-3, brief item 4) — DRAFT-PROOF (K1, K2), SKETCH (K3 numbers)

Clip as coded (`clip_reports`): per block l, n_k = ‖y_{k,l}‖_F, cap = c·median_{j∈R_l} n_j (numpy median), ỹ_k =
y_k·min(1, cap/n_k). It is a norm-dependent shrink, so the round map is no longer affine; the exact recursion of
A2.M0 does not apply. Write e_t := Σ_g P_g Σ_k w^g_k (y_{k} − ỹ_{k}) (the clip excess of the round, evaluated on
the clipped chain), and 𝓔_clip, 𝓔 for the lim sup of E F_π − F* of the clipped / unclipped chains.

**K1 (exact inactivity).** The clip changes nothing on a block in a round iff max_{k∈R_l} n_k ≤ c·med(n). In
particular it never binds when |R_l| ≤ 2 and c ≥ 2 (|R_l| = 1: cap = c n ≥ n; |R_l| = 2: med = (n₁+n₂)/2, cap ≥
n₁ + n₂ ≥ max), and it is inactive whenever max n / min n ≤ c (med ≥ min).

**K2 (perturbation bound; A1–A5 of A2.M0, same randomness for both chains).** Let ϱ ∈ (ϱ₂, 1), C_ϱ :=
sup_n ‖(𝒯*)ⁿ(I)‖/ϱⁿ < ∞ with 𝒯*(X) = E[𝒜ᵀX𝒜], ‖J‖ = ητ_eff(1 + η_s²)^{1/2}, ε_c² := sup_t E‖e_t‖². Then
  D := sup_t (E‖z^clip_t − z_t‖²)^{1/2} ≤ ‖J‖ √C_ϱ ε_c / (1 − √ϱ),
  |E F_π(θ^clip_t) − E F_π(θ_t)| ≤ ‖H_π‖ (½D² + D (E‖θ_t − θ*‖²)^{1/2}),
so |𝓔_clip − 𝓔| ≤ ε as soon as D ≤ −s + (s² + 2ε/‖H_π‖)^{1/2}, s := (2𝓔/λ_min(H_π))^{1/2}.
*Proof.* Both chains use the same participation draws and step noises. The unclipped report at the clipped state
is y^c_k = y_k + G_k(θ^c_t − θ_t) (Lemma 1.1, affine in the start point), so Δ^clip − Δ = −ητ_eff M(θ^c − θ) +
ητ_eff e_t, and with the same E_R (empty-block rule identical) d_{t+1} := z^c_{t+1} − z_{t+1} = 𝒜_t d_t + J'e_t,
J' = (α; ητ_eff) (‖J'‖ = ‖J‖), d_0 = 0. Hence d_t = Σ_{j<t} Φ_{t,j} J'e_j with Φ_{t,j} = 𝒜_{t−1}⋯𝒜_{j+1}, which is
independent of e_j (e_j depends on rounds ≤ j). Minkowski: ‖d_t‖_{L²} ≤ Σ_j (E[e_jᵀJ'ᵀ E(Φ_{t,j}ᵀΦ_{t,j}) J'e_j])^{1/2},
and E[ΦᵀΦ] = (𝒯*)^{t−j−1}(I) has norm ≤ C_ϱ ϱ^{t−j−1} (𝒯* has the spectrum of 𝒯, Gelfand). Summing the geometric
series gives D. For the loss, F(θ^c) − F(θ) = ½(u+d)ᵀH_π(u+d) − ½uᵀH_πu with u = θ − θ*, so |·| ≤ ‖H_π‖(½‖d‖² + ‖d‖‖u‖);
take expectations and Cauchy–Schwarz; E‖u‖² ≤ 2(E F − F*)/λ_min(H_π). ∎
ε_c is controlled by the clip tail: ε_c² ≤ sup_t Σ_g E[(Σ_k w^g_k (n_k − cap)_+)²] ≤ sup_t Σ_g E[max_k n_k² 1{B_{g,t}}],
B_{g,t} = {clip binds on g in round t}; by Cauchy–Schwarz ≤ sup_t Σ_g (E max n⁴)^{1/2} P(B_{g,t})^{1/2}.

**K3 (when does it bind: condition in (c, noise); Gaussian noise, M0-lin, isotropic σ²_g, group dimension d_g).**
Conditionally on the round's start state, n_k² = ‖g_k + ξ̄_k‖² with g_k the client's mean gradient on the block and
ξ̄_k ~ N(0, σ²_g I/a_k). Put m_k² := ‖g_k‖² + d_gσ²_g/a_k. Var(n_k²) = 2d_gσ⁴/a_k² + 4σ²‖g_k‖²/a_k ≤ (4/d_g) m_k⁴, so
by Chebyshev P(|n_k² − m_k²| > ε'm_k²) ≤ 4/(ε'²d_g). On the complement of these |R_g| events, the clip is inactive
whenever max_k m_k / med_k m_k ≤ c((1−ε')/(1+ε'))^{1/2} (median is monotone in its arguments). Hence
  **P(B_g | state) ≤ 4|R_g|/(ε'² d_g)  whenever  r*(state) := max_k m_k / med_k m_k < c √((1−ε')/(1+ε')).**
In per-coordinate terms (‖g_k‖²/d_g → τ²-like signal energy ϑ_k², the state-dependent part included):
r* = max_k (ϑ_k² + σ²/a_k)^{1/2} / med_k (ϑ_k² + σ²/a_k)^{1/2}. With GPT-2 (d_g = 30720, so the probability bound is
≤ 1e-3 for ε' = 0.25) and ϑ² ≈ τ² (stationary, mean gradient ≈ 0), weak a = 1 against the median reporter a = 10:
r* ≈ ((r+1)/(r+0.1))^{1/2}, r = τ²/σ²: X (lower blocks r ≈ 0.6–1.8) r* ≈ 1.2–1.5 < 2 ⇒ **clip inactive**;
H (r ≈ 0.15–0.36) r* ≈ 1.6–2.1 ⇒ **borderline**; S1 (r ≈ 0.01) r* ≈ 3.0 > 2 ⇒ **binds on 1-step reports**,
shrinking them by ≈ 2/3.0 ≈ 0.66. In the binding, concentrated regime the clip is (to O(d_g^{-1/2})) a deterministic
function of the step counts, i.e. a metadata-measurable reweighting w̃_k = w_k·min(1, c·med m/m_k) — a crude form of the
precision weighting of C.3 — but not normalised (Σ w̃ < 1), so the A2.M0 exact recursion applies to it with M random.

**Numerics (literal MC, `clip_check_output.txt`, d = 2+6, c = 2):** signal-dominated: clip changes the stationary
error by −0.1 % (COVER and top-only); balanced X-like (τ²/σ² = 1): +1.4 % / +0.8 %; noise-dominated S1-like
(τ²/σ² = 0.01): −29.5 % (COVER) / −13.1 % (top-only). Consistent with K3: inactive unless noise dominates, where it
removes part of COVER's 1-step-report variance penalty (COVER still loses: 0.0244 vs 0.0181).

**What this does NOT claim.** K2's constant C_ϱ is not computed in closed form (computable numerically from
E[𝒜⊗𝒜]); K3 is conditional on the state and uses Chebyshev (polynomial, not exponential, tails); no claim about
heavy-tailed noise; GPT-2 r* values use start-point τ², σ².
