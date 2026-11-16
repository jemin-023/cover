# A1.PL — proof (prover-1). Statement: `A1PL_statement.md`.

Round t, F_t as in A1.M0. Client k ∈ R_t runs x_0 = θ_t, x_{j+1} = x_j − ηG_k(x_j, ξ_j), j < a := a_k, and reports
y_k = (1/a)Σ_{j<a}G_k(x_j, ξ_j) = ∇F_k(θ_t) + d_k + n_k, with d_k := (1/a)Σ_j(∇F_k(x_j) − ∇F_k(θ_t)) (drift) and
n_k := (1/a)Σ_j(G_k(x_j, ξ_j) − ∇F_k(x_j)) (noise). ĝ_t = Σ_{R_t} w_k y_k, θ_{t+1} = θ_t − αĝ_t.

**Lemma P1 (noise).** E[n_k | F_t, round participation] = 0 and E‖n_k‖² ≤ σ²/a: the summands are martingale differences
w.r.t. the local path filtration (P3), so they are orthogonal and each has second moment ≤ σ². For j ≠ k in R_t the noises
are independent and zero-mean, so E‖Σ_R w_kn_k‖² = E Σ_R w_k² E‖n_k‖² ≤ σ² V_a.

**Lemma P2 (local drift).** If 4η²a²L² ≤ ½ then D_a := max_{j≤a} E‖x_j − θ_t‖² ≤ 8η²a²‖∇F_k(θ_t)‖² + 4η²aσ² and
E‖d_k‖² ≤ L² D_a.
*Proof.* x_j − θ_t = −ηΣ_{i<j}∇F_k(x_i) − ηΣ_{i<j}(G_i − ∇F_k(x_i)); (u+v)² ≤ 2u² + 2v², Cauchy–Schwarz on the first sum and
orthogonality on the second: E‖x_j − θ_t‖² ≤ 2η²jΣ_{i<j}E‖∇F_k(x_i)‖² + 2η²jσ². By P1, ‖∇F_k(x_i)‖² ≤ 2‖∇F_k(θ_t)‖² + 2L²‖x_i − θ_t‖².
Hence for j ≤ a, E‖x_j − θ_t‖² ≤ 4η²a²‖∇F_k(θ_t)‖² + 4η²a²L²D_a + 2η²aσ² ≤ 4η²a²‖∇F_k‖² + ½D_a + 2η²aσ²; take the max
over j ≤ a and rearrange. Finally ‖d_k‖ ≤ (L/a)Σ_j‖x_j − θ_t‖, so ‖d_k‖² ≤ (L²/a)Σ_j‖x_j − θ_t‖² by Cauchy–Schwarz. ∎
P6 gives 4η²a²L² ≤ 16η²a_max²L²/4 ≤ 1/32 ≤ ½ for every a in the support.

**Lemma P3 (aggregate moments).** Write ∇F := ∇F_π(θ_t), u_k := ∇F_k(θ_t) − ∇F. Then
(a) E[Σ_R w_k u_k | F_t] = Σ_k(ν_k − π_k)u_k (since E[χ_kw_k] = ν_k and Σπ_ku_k = 0), with
‖Σ_k(ν_k − π_k)u_k‖² ≤ χ²(ν‖π)Σ_kπ_k‖u_k‖² ≤ χ²(ν‖π)ζ² (Cauchy–Schwarz as in A1.M0 Lemma 3; P4).
(b) E Σ_R w_k‖u_k‖² = Σ_kν_k‖u_k‖² ≤ ρ_ν ζ².
(c) D̄ := E[Σ_R w_k‖d_k‖² | F_t] ≤ Σ_kν_k(8η²L²a_max²‖∇F_k(θ_t)‖² + 4η²L²a_maxσ²)
≤ 16η²L²a_max²(‖∇F‖² + ρ_νζ²) + 4η²L²a_maxσ² (use ‖∇F_k‖² ≤ 2‖∇F‖² + 2‖u_k‖², Σν_k = 1, (b)).
(d) b_t := E[ĝ_t | F_t] − ∇F = Σ_k(ν_k − π_k)u_k + E[Σ_R w_kd_k|F_t] (noise mean zero), ‖b_t‖² ≤ 2χ²(ν‖π)ζ² + 2D̄
(Jensen: ‖E Σ_R w_kd_k‖² ≤ E Σ_R w_k‖d_k‖², weights sum to 1).
(e) E[‖ĝ_t‖² | F_t] ≤ 4‖∇F‖² + 4ρ_νζ² + 4D̄ + 4σ²V_a (‖Σ_{i=1}^4 v_i‖² ≤ 4Σ‖v_i‖², Jensen on the first two random sums, Lemma P1).

**Descent.** L-smoothness of F_π: F_π(θ_{t+1}) ≤ F_π(θ_t) − α⟨∇F, ĝ_t⟩ + (Lα²/2)‖ĝ_t‖². Conditional expectation and
−⟨∇F, ∇F + b⟩ ≤ −½‖∇F‖² + ½‖b‖²:
E[F_π(θ_{t+1})|F_t] ≤ F_π(θ_t) − (α/2)‖∇F‖² + α(χ²ζ² + D̄) + 2Lα²(‖∇F‖² + ρ_νζ² + D̄ + σ²V_a).
Insert (c). The coefficient of ‖∇F‖² is −α/2 + 16αη²L²a_max² + 2Lα²(1 + 16η²L²a_max²) ≤ −α/2 + α/8 + 2·(1/20)·(9/8)α
= −0.2625α ≤ −α/4 under P6. The remaining terms are ≤ αE_bias + 2Lα²E_var with E_bias, E_var as in the statement
(collect: α·16η²L²a²ρ_νζ² + α·4η²L²aσ² + αχ²ζ² = αE_bias; 2Lα²[(1 + 16η²L²a²)ρ_νζ² + σ²V_a + 4η²L²aσ²] ≤ 2Lα²E_var). So
E[F_π(θ_{t+1})|F_t] − F* ≤ F_π(θ_t) − F* − (α/4)‖∇F_π(θ_t)‖² + αE_bias + 2Lα²E_var.   (★)
**(i)** PL: −(α/4)‖∇F‖² ≤ −(αμ/2)(F_π(θ_t) − F*); αμ/2 ≤ Lα/2 < 1. Unroll the linear recursion: Σ_{t}(1 − αμ/2)^t ≤ 2/(αμ). ∎
**(ii)** Sum (★) over t < T, total expectation, F_π(θ_T) ≥ F*: (α/4)Σ_tE‖∇F‖² ≤ Δ₀ + TαE_bias + 2TLα²E_var; divide by αT/4.
For the tuned α, let α_o := (Δ₀/(2LTE_var))^{1/2}. If α = α_o ≤ 1/(20L): 4Δ₀/(α_oT) = 8Lα_oE_var = 4(2LΔ₀E_var/T)^{1/2},
sum 8(2LΔ₀E_var/T)^{1/2}. Otherwise α = 1/(20L) < α_o: 4Δ₀/(αT) = 80LΔ₀/T and 8LαE_var < 8Lα_oE_var = 4(2LΔ₀E_var/T)^{1/2}.
In both cases the sum is ≤ 80LΔ₀/T + 8(2LΔ₀E_var/T)^{1/2}. ∎
**(iii)** Under top-only, the lower-block aggregate is a renormalised mean over R_t ∩ S (S = strong clients); Lemma P3(a)
applied blockwise with the lower-block effective weights ν^{low}_k = E[χ_k1{k∈S}π_k/π(R∩S)] gives the lower-block bias
coefficient χ²(ν^{low}‖π)ζ_low². Since ν^{low} is supported on S with Σν^{low} = 1 (client 0 always reports),
Σ_{k∈S}(ν_k^{low})²/π_k ≥ (Σν^{low})²/π(S) = 1/(1 − π_W) by Cauchy–Schwarz, so χ² = Σν²/π − 1 ≥ π_W/(1 − π_W). The top-only
weak clients' top-block reports are computed with frozen lower blocks; their drift bound is the same with L restricted to
the top blocks (not needed for the bias coefficient). ∎

## Assumption → where used
P1: Lemma P2, descent; P2: (i); P3: Lemma P1; P4: Lemma P3(a)(b); P5: E[χ_kw_k] = ν_k, Σν = 1, independence of rounds;
P6: Lemma P2 and the ‖∇F‖² coefficient.

## Open gaps
PL-G1 heavy ball (β > 0): the averaged-iterate z_t = θ_t + (β/(1−β))(θ_t − θ_{t−1}) obeys z_{t+1} = z_t − (α/(1−β))ĝ_t exactly
(checked algebraically: z_{t+1} − z_t = (θ_{t+1} − θ_t)/(1−β) − β(θ_t − θ_{t−1})/(1−β) = −αĝ_t/(1−β)); the remaining work is to
bound ‖θ_t − z_t‖ = (β/(1−β))‖θ_t − θ_{t−1}‖ in the descent step. PL-G2 clipping (as A1.M0 G2). PL-G3 decaying η_t. PL-G4 the
constants (9/8, 16, 1/20) are not optimised; P6 is far from the GPT-2 regime for a = 40 — the exact M0 analysis (A1.M0) does
not need it, which suggests the drift handling here is loose.
