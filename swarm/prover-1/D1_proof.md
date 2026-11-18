# D.1 — proof (prover-1). Statement: `D1_statement.md`.

## (a) Amplification factor
Code (`fedlora.local`, `run` @ a4d4cbc): rep = −raw/(lr·steps) with raw = θ^{(k)}_end − θ_t; `delta = −lr·tau_eff·Σ w_i y_i`,
optionally after `clip_reports` (factor min(1, cap/n) per block). Substituting, delta = τ_eff Σ_k w_k f_{k,l} raw_{k,l}/a_k,
f the clip factor (ALGO addendum item 3: the local lr cancels). With (η_s, β) the buffer update is buf ← β buf + delta,
θ ← θ + η_s buf, so the round-t contribution of client k to θ_{t+1} − θ_t is η_s w_k f_{k,l}(τ_eff/a_k) raw_{k,l}. Weighted
averaging of local displacements (FedAvg with weights w) would contribute η_s w_k raw_{k,l}; the ratio is τ_eff/a_k
(f = 1). τ_eff = (40+20+10+4+2)/5 = 15.2. Along a shared direction v (A8) with σ = 0 and θ_k − θ̄ ⊥ v, Lemma 1 of A1.M0
gives ⟨v, raw_k⟩ = −(1 − (1 − x)^{a_k}) e_t = −a_kφ_{a_k}(x)e_t, hence ⟨v, θ_{t+1} − θ_t⟩ (β = 0) = −η_s τ_eff Σ_R w_kφ_{a_k}(x)e_t
= −α_tA_te_t. φ_a(1) = 1/a. φ_1(x)/φ_40(x) = x·40/(1 − (1−x)^40). ∎

## (b) Mean-square region
Along v the recursion is scalar: e_{t+1} = (1+β−αA_t)e_t − βe_{t−1} − αζ_t with (A_t, ζ_t) i.i.d. over t and independent of
F_t (A4); this is the commuting case of A1.M0 restricted to v.
*Sufficiency.* A1.M0 Lemma 7: if the mean recursion is stable and N_1 = α²γ_1(Ā)Var(A) < 1, the second moments converge
and ρ(𝓛) < 1.
*Necessity.* (i) If the deterministic AR(2) with s = 1+β−αĀ, φ₂ = −β is not stable, E e_t (which follows it, A1.M0 (a)) does
not tend to 0 for generic e_0, and E e_t² ≥ (E e_t)². The AR(2) stability triangle |φ₂| < 1, φ₂ ± φ₁ < 1 reads |β| < 1,
0 < αĀ < 2(1+β). (ii) Take ζ ≡ 0 (the homogeneous part; instability of it implies MS-instability of the forced system for
generic initial conditions). Write e_t = ẽ_t + Σ_{s<t} g_{t−1−s}w_s, ẽ the deterministic free response, w_s := −α(A_s − Ā)e_s a
martingale difference (A_s independent of e_s). Orthogonality of martingale differences gives the renewal identity
u_t := E e_t² = ẽ_t² + c Σ_{s<t} g_{t−1−s}² u_s, c := α²Var(A). Summing over t ≥ 0: if Σ_t u_t < ∞ then
Σ_t u_t = Σ_t ẽ_t² + cγ_1 Σ_s u_s with γ_1 = Σ_j g_j², so (1 − cγ_1)Σu = Σẽ² ≥ e_0² > 0 forces cγ_1 < 1. Hence cγ_1 ≥ 1 ⇒
Σu_t = ∞ ⇒ not MS-stable. (iii) cγ_1 < 1 with γ_1 = (1+β)/((1−β)αĀ(2(1+β) − αĀ)) is the stated inequality after
multiplying by the positive denominator. Symbolic check: the value at z = 1 of the characteristic polynomial of the exact
3×3 second-moment map [[E s², −2βE s, β²],[E s, −β, 0],[1, 0, 0]] equals −α·(margin) identically (`checks/check_ms_sympy.py`),
and 20 000 random parameter draws show no mismatch between "spectral radius < 1" and the stated conditions.
*η_s form.* α A = η_s·(ητ_eff A) with ητ_eff A = τ_eff Σ w φ, so αĀ = η_s m_1 and α²Var A = η_s² v_1. The inequality becomes
η_s[(1+β)v_1 + (1−β)m_1²] < 2(1−β²)m_1. At the bound, η_s m_1 ≤ 2(1−β²)m_1²/((1−β)m_1²) = 2(1+β), so the deterministic
conditions are implied. For β = 0 it is η_s < 2m_1/(v_1 + m_1²) = 2E[A]/E[A²] (units η_s = 1).
*Clip under A9.* Along v the block report of k is y_k = φ_{a_k}(x)e_t/η (common factor), so n_k ∝ φ_{a_k}(x)|e_t| and the clip
factor min(1, c·median φ/φ_k) does not depend on e_t: the clipped recursion is the same linear recursion with A^c_t, i.i.d.
Everything above applies with A^c. ∎
*Numbers.* `checks/check_d1.py` enumerates the exact round law (`checks/law.py`; 2 772 configurations for COVER) and evaluates
m_1, v_1 per x; FedNova's lower block uses reporters ⊆ {0, 1, 2} (their crash laws included: a crashed strong client can
report 1 step, which is why FedNova's unclipped (1, .5) becomes MS-unstable at x = 1.5).

## (c) Finite-time excursions
From rest (e_{t−1} = e_t) the heavy-ball step gives e_{t+1} = (1+β−α_tA_t)e_t − βe_t = (1 − α_tA_t)e_t, for every β.
For β = 0 the product formula is immediate; for β > 0 write the 2×2 companion form. The round draws are independent
across t (A4), so {α_tA_t ≥ 1+G} are independent events with probabilities p_t(G), and the probability that at least one occurs
is 1 − Π_t(1 − p_t(G)). The example: P(R = {0,4}, a_4 = 1) = P(a_4 = 1)·Π_{j=1,2,3}(1 − P^rep_j) = 0.238·0.1023·0.208·0.4656
= 0.00236 (law.py); α_tA_t = η_s τ_eff(½φ_40(1) + ½φ_1(1)) = 15.2·0.5125 = 7.79 at η_s = 1; Lemma 9(ii) of A1.M0 (|R| = 2,
c = 2) means the clip leaves it unchanged. The table is a Monte-Carlo of the exact recursion with x_t = x_0/(1+t/20),
20 000 runs, seed 1004 (`checks/check_d1.out`). ∎

## (d) Heuristic account — what is and is not derived
Derived (in the model): (a)–(c) and the table. Not derived: that GPT-2's lower blocks contain a shared direction with
η_0h ∈ [1, 1.5]; that the scalar model transfers to per-block clipping of 3 matrices with non-commuting client Hessians;
the effect of noise on the clip (A9 excludes it); the loss nonlinearity (the excursion is reversed in M0 because the
model is linear; in GPT-2 the recovery is observed, not derived). The qualitative pattern (unclipped undamped diverges,
damped stable, clipped rare transient, FedNova stable) is reproduced at x_0 ∈ [1, 1.5]; the 1-in-30 rate is matched in
order of magnitude only (1–2 % per run in the model).

## Assumption → where used
| assumption | used in |
|---|---|
| A1–A3 (A1.M0) | report formula along v; linear recursion |
| A4 | i.i.d. coefficients; independence of rounds in (c); martingale differences in (b) |
| A5 | no empty rounds (GPT-2: client 0) |
| A8 | decoupling of the v-coordinate |
| A9 | clip factor independent of e_t (clip statements only) |

## Open gaps
D-G1 multi-direction / per-block clip with non-commuting H_k (only the sufficient N_1 condition of A1.M0 is available, and
without the clip). D-G2 a measured proxy for x: the per-round realised curvature α_tA_t is observable along the update
direction from logged report norms (ratio ‖raw_k‖/(a_k‖raw from a 1-step probe‖)); proposed for Track F. D-G3 noise-dominated
clip regime.
