# Lean 4 formalisation — status and faithfulness record

Toolchain: Lean 4.36.0, Mathlib `v4.36.0` (commit fc4f59e5…), project `lean/` (`lake build Audit`).
`lean/Audit/Axioms.lean` prints `#print axioms` for all 51 + 29 (Fixes1–3) + 30 (DriftMemory) + 8 (MultiModel) + 27 (DataQuantity) = 145 main theorems (count of 2026-11-25, before the review fixes; see the review section at the end) (helpers are used transitively): **every one uses only `propext`,
`Classical.choice`, `Quot.sound`**. No `sorry`, `admit`, `axiom`, `native_decide` anywhere (`grep` in `lean/Audit/`).
Memory-guarded builds only (`lean/chk.sh` wraps `tools/memguard.sh`). Final unfiltered `lake build Audit`: exit 0, 3526 jobs at the first pass, 5754 after the fix pass, 5760 at the 2026-11-25 independent rebuild (fresh Lean 4.36.0 + Mathlib cache).

Reproduce (the Mathlib sources were unpacked from GitHub archives and given a stub `.git` pointing at the pinned
commit because `git clone` ran at ~50 KB/s here; a normal `lake update && lake exe cache get` works too):
`cd lean && lake build Audit && lake env lean Audit/Axioms.lean`.

## What "formalised" means here
A Lean theorem proves *the statement written in Lean*. Where the Lean statement had to add a hypothesis the document
does not state, that is recorded below and, if it matters, in `AUDIT_DISCREPANCIES.md`. Probabilistic content (laws of
total variance, Gaussian minimax, Wishart moments, stationarity of SGD chains, Monte-Carlo claims) is **not**
formalised: only the deterministic/algebraic core is. Those parts were checked by hand and by the numeric re-checks in
`audit/numeric_checks_1.py` and the existing `code/check_*.py` outputs.

## Formalised (Lean file → doc item)
| Doc item | Lean theorem | Hypotheses added beyond the doc |
|---|---|---|
| 02 Prop 1 (FedAvg-LoRA = factor cross-covariance) | `Algebra1.lora_identity` | none (`Σp=1` is p∈Δ_K) |
| 02 Prop 4 (one-step removal identity) | `Algebra1.removal_identity` | `P_{S∖j} ≠ 0`, `P_S ≠ 0` (A06) |
| 03 Thm 3.1: `Σ_k ω_k = 1` | `Chorus.sum_om` | J nonempty, v≥0 on J, τ²>0 (doc: "assume nonempty… positive variances") |
| 03 Cor 3.3 (influence factorisation) | `Chorus.factorisation` | same |
| 04 Thm 1 floor `π_kλ_k ≤ ω_k` | `Chorus.lower_bound` | π ≥ 0 |
| 04 Thm 1 ceiling `ω_k ≤ π_k + Λ₋ₖ/(1+τ²W₋ₖ)` | `Chorus.upper_bound` | π ≥ 0 |
| 03 Cor 3.2 / 04 Thm 2(b),(c) (KKT, exact excess risk) | `Chorus.kkt`, `Chorus.excess_risk` | `a` supported on J, `Σa=1`, π∈Δ |
| 04 Thm 3(a) `‖ω−π‖₁ ≤ 2Λ` | `Chorus.l1_bound` (file `Chorus2.lean`) | π ≥ 0, v ≥ 0 on J, τ² > 0, J nonempty (the doc's standing assumptions; written chain incomplete: A07) |
| 04 Thm 4, weight step `‖ω^p−ω^a‖₂ ≤ ω_j^a|v_j^p−v_j^a|/τ²` | `Chorus.weight_perturbation` | π∈Δ, v≥0, `j∈J`; squared form proved |
| 03 Lemma 5.1 (noise transmission) | `Algebra1.noise_transmission`, `noise_transmission_mse` | `μ≠0` (redundant), `0<ημ<2` (doc); **scalar fixed-point algebra only**: the covariance recursion is the hypothesis `hC`; stationary mean, recursion derivation and trace form are hand-checked |
| 06 Prop 6.3 (protected radius, scaling √(q/r)) | `Algebra1.protected_radius`, `radius_scaling` | D>0, τ²>0, `0 ≤ P` (needed: P=−10τ², s=0 breaks the ⇔; now stated in the doc), `0 ≤ s` (s=‖δ‖) |
| 08 Lemma T3 (shrinkage; min value ≤ min(τ²,V)) | `Algebra1.shrinkage_identity`, `shrinkage_min_le` | τ²>0, V≥0 (and E δ_k=0 for the *meaning*; A04) |
| 07 Prop 7.3 (R*, general cost ratio c) | `Algebra1.crossover_half`, `crossover_general` | positivity of D_low, τ², s, R, c |
| 07 Prop 7.5 / theory O6(a) (AR(2) variance, R_HB, α_eff form, doc numbers) | `Misc.ar2_variance`, `hb_variance`, `RHB_form`, `RHB_alpha_eff` + two `example`s | nondegeneracy (`|β|<1` is used only for stability, not in the algebra: A09) |
| theory O6(b) KKT of Prop W | `Misc.propW_kkt` | `m+v>0` |
| 07 Prop 7.4 consequence `R² > r/(n−1)`, factor `(n−1)/(n−r−1)` | `Misc.borrow_iff`, `borrow_factor` | `n ≥ r+2` (doc) |
| 07 Cor 7.1a (`Σx² ≥ 1/n`) | `Misc.sq_sum_ge` | N nonempty |
| 08 T1 fixed point `ω_k ∝ ν_kφ̄_k` | `Misc.t1_fixed_point` | `Σν_jφ_j > 0` |
| 08 T1c core (ratio independent of k) | `Misc.t1c_ratio` | positivity |
| 08 T2 steps 1–2 (`g_k−v_k = ∇F_π`) | `Misc.dfc_oracle` | Σπ=1 |
| 04 Thm 5 descent step (Young, γ≤1/(4L)) and telescoped constants 8, 4, 18 | `Misc.descent_step`, `Misc.averaged_bound` | Cauchy–Schwarz and `‖e‖²≤3‖A‖²+…`, `‖A‖²≤χ²(κ²+(β²−1)‖∇F‖²)` taken as hypotheses (doc marks Thm 5 [sketch]) |
| theory O2: `n_eff ≤ a`, closed form, cap `(2−x)/x` for x∈(0,1] | `Optim.neff_le`, `neff_closed`, `neff_cap` | `a≥1`, `x∈(0,2)` / `(0,1]` |
| theory O2b: Kantorovich step, `4κ/(1+κ)² ≥ 8/9`, `Q/S=(1+u^a)/(2−x)`, bounds `[1/(2−x),1]` | `Optim.kantorovich`, `eight_ninths`, `Q_div_S`, `Q_div_S_bounds` | `m ≤ M` (implicit), `x∈(0,1]` for the bounds |
| theory O3 gauge identity | `Optim2.gauge_identity` | none |
| theory O5 averaging identity (pathwise) | `Optim2.averaging_identity` | `1 ≤ t0 ≤ t1`; `e_{−1}:=e_0` is Lean's `0−1=0` |
| theory O5b: pair-sum recursion, odd-number sum, `κ ≥ 1` | `Optim2.Tsum_closed`, `odd_sum`, `kappa_ge_one` | `t0 ≥ 1` |
| theory O9 core: monotone `g`, pair inequality (`pair sum ≥ 0`) | `Optim2.gclip_mono`, `pair_sum_nonneg` | the geometric reduction to `(α,p)` coordinates is hand-checked |
| theory O7 step 3: `deg(1−(1−ηh)^a)=a` | `Optim2.degree_P` | `η≠0`, `a≥1` |
| 04 Thm 1: `ω_k` non-increasing in own `v_k` (others fixed, via `Function.update`) | `Extra.antitone_in_vk` | π ≥ 0, v ≥ 0 on J, J nonempty, `0 ≤ x ≤ y` |
| 03 Cor 3.2: `R(ω) = Σ_J π²λv + Σ_{∉J} π²τ² + Λ²/W` (closed form) | `Extra.risk_eq_posterior_var` | as Thm 3.1. Lean proves R(ω) = closed form only; closed form = Var(g_π|y) is hand-checked (Gaussian/total variance) |
| 03 Lemma 1.1 (exactness of core aggregation) | `Extra.lora_core_exact` | none |
| 05 item 10 (`⟨B_iA_i,B_jA_j⟩_F = tr((B_iᵀB_j)(A_jA_iᵀ))`) | `Extra.gram_factored` | none |
| theory Lemma 0 (unrolled local run, scalar induction) | `Extra.unroll` | none; step 3 only (recursion ⇒ sum); steps 1, 2, 4, 5 and the matrix form hand-checked |

## After the 2026-11-22 fix pass — every changed statement checked in Lean
The documents were corrected (see `AUDIT_DISCREPANCIES.md` §G), then each change was formalised in
`Audit/Fixes1.lean`, `Fixes2.lean`, `Fixes3.lean` (29 new main theorems, plus `example`s for quoted numbers).
Full `lake build Audit`: exit 0, 5754 jobs; `Audit/Axioms.lean` now prints 80 theorems, all on
`propext, Classical.choice, Quot.sound`; no `sorry`/`admit`/`axiom`/`native_decide`.

| Fix | Lean | Hypotheses / scope |
|---|---|---|
| A01 `08` §4 gauge-centred fixed point | `Fixes1.a01_fixed_point`, `a01_gauge_free`, `a01_split` | Σν̃ = 1 (and Σπ = 1 for gauge-freeness) |
| A01 excess (1−λ)²T + λ²E_ε, minimiser T/(T+E) | `Fixes1.a01_excess` (measure-theoretic), `a01_min`, helper `integral_sq_sum_orth` | "independent, mean zero" taken as pairwise orthogonality E[Y_iY_j]=0 + integrability |
| A02 T1c(ii) interval ⇒ identical step laws | `Fixes2.t1c_interval`, `mix_inj` | bounded step counts (≤ N), c, ν, π > 0 |
| A03 Σν = P(R≠∅); GPT-2 law Σν = 1; O8(a) fixed point Σνθ/Σν | `Fixes1.a03_sum_nu`, `a03_gpt2`, `a03_unfilter_fixed_point` + witness | finite client set, π > 0 |
| A04 T3 second moment, centred gauge, common-component caveat | `Fixes1.a04_second_moment`, `a04_gauge_centred`, `a04_common_cancels` + 2 witnesses | E[δε] = 0 |
| A05, A08 numbers (0.9; χ² = 49/16 and ∈ (3.520, 3.522)) | `example`s in `Fixes1` | exact rationals |
| A06, A07 | already `Algebra1.removal_identity`, `Chorus.l1_bound` (in `Chorus2.lean`) | — |
| A09 |β|<1 needed in Prop 7.5 | `Fixes1.a09_jury` (conditions ⇔ Jury), `a09_necessary` (|β| ≥ 1 ⇒ a root with |z| ≥ 1) + witness β=2, G=1 | sufficiency of the Jury test itself is cited, not formalised |
| A11 cap fails for x ∈ (1,2) | `Fixes1.a11_cap_fails` (a = 3, every x ∈ (1,2)) | — |
| A12 O9 κ > 0 for every c > 0 | `Fixes3.kappa_pos` (+ `clip_eq`, `pairSum_nonneg`, which also formalises the reduction to `Optim2.pair_sum_nonneg`) | noise law invariant under the reflection across s^⊥ and charging every ball at 0 (implied by spherical symmetry + density positive near 0); real inner-product space, any dimension |
| A13 O6(c) existence of μ, uniqueness of ω, optimality | `Fixes1.a13_exists`, `a13_omega_unique`, `a13_optimal` | m_k+v_k > 0, κ ≥ 0, Kκ ≥ 1 |
| A14 O7 exact degree, heavy ball and Nesterov | `Fixes2.hb_degree`, `nest_degree` | η ≠ 0; β ≠ −1 for Nesterov |
| A16, A17, A18, A21, A22, R4 ω-numbers | `example`s in `Fixes1` (A16 via closed forms of S, Q) | exact rationals |
| C01 κ_p = 2(p+1)/(2p+1) (continuum double integral) | `Fixes3.kappa_p` (p ≥ 1), `kappa_0` (p = 0: value 2) + std-shortcut example | integer p (the table's p = 0, 2, 4, 8) |
| B03 step normalisation exact to first order only | `Fixes2.phiP_first_order` (φ_a = 1 − ((a−1)/2)x + O(x²)) | — |
| 09 K1 steady state: `P*=(q+√(q²+4qR))/2`, `P²−qP−qR=0`, Riccati fixed point; uniqueness of the positive root | `DriftMemory.ss_quadratic`, `ss_unique` | q, R > 0 (q = 0 is M0, excluded) |
| 09 K1 steady state: `K*=(−r+√(r²+4r))/2`, `K*²/(1−K*)=r`, `V*=K*R`, `P*=K*R/(1−K*)`, `0<K*<1` | `DriftMemory.ss_gain` | q, R > 0; r = q/R |
| 09 K1a: `V_run = gR/(2−g)` (unique fixed point of `V←(1−g)²V+g²R`); `P*/V_run=(2−g)/(1−g)`; `P*=gR/(1−g)` is the Riccati steady state for `q=g²R/(1−g)` with gain g; 3 at g=1/2, 39/19≈2 at g=1/20 | `DriftMemory.gainfloor_V`, `gainfloor_ratio`, `gainfloor_Pstar` (+ `example`s) | 0<g<1, R>0 |
| 09 §6 `-k0.5`: R=0.8s², q=0.5s² ⇒ r=5/8 ⇒ K*=(√185−5)/16 ∈ (0.5375, 0.5377) (doc corrected 2026-11-22: not the same gain as `-g0.5` unless R=s²) | `ReviewDrift.k05_ratio`, `k05_closed_form`, `sqrt185_bounds`, `k05_bounds`, `k05_gain`; `DriftMemory.k05_gain_gt_half` (K*>1/2 only) | s²>0; 0<K<1 |
| 09 K1a: the V iteration `V←(1−g)²V+g²R` converges to gR/(2−g) from any start | `ReviewDrift.gainfloor_V_tendsto` | 0<g<1. Riccati (P) iteration convergence is NOT formalised |
| 09 K1 step 5: on the simplex, `1−Σp²>0 ⇔ ∀k p_k<1 ⇔ ∃i≠j p_i,p_j>0` (≥ 2 reporters); `1−Σp²=0 ⇔ ∃k p_k=1` | `ReviewDrift.one_sub_sq_iff`, `one_sub_sq_pos_iff_two`, `one_sub_sq_eq_zero_iff` (helpers `le_one_of_simplex`, `sum_sq_le_one`) | p≥0, Σp=1; "reporter" = positive weight |
| 09 K5: `X(g)=((1−g)²q+g²R)/(g(2−g))` unique fixed point of `X=(1−g)²(X+q)+g²R`; `X(g)−K R = R(g−K)²/((1−K)g(2−g)) ≥ 0`, `X(K)=KR`, equality iff g=K (for `q=K²R/(1−K)`); minimiser is `K*(q/R)` of K1 | `DriftMemory.constgain_X`, `constgain_opt`, `constgain_min_at_Kstar` | 0<g<2 (doc: a gain), R>0, 0<K<1 |
| 09 K2: `λ(m)=τ²/(τ²+V+mq)` antitone, `λ(m)≤τ²/(mq)`, `λ→0`, `λ(m)=λ(0)/2 ⇔ mq=τ²+V`; non-constant q: antitone in m for q_r ≥ 0 | `DriftMemory.ageing_antitone`, `ageing_antitone_nat`, `ageing_bound`, `ageing_tendsto`, `ageing_half`, `ageing_antitone_seq` | τ²>0, V≥0, q>0 (antitone: q≥0); m real ≥ 0 (or ℕ) |
| 09 K3 core: `E‖Au‖²=tr(A E[uu^T]A^T)`, `E[uu^T]=cI ⇒ c‖A‖_F²`; `E‖w‖²/D_l = κM`, `κ=‖A‖_F²/D_l`, `M=‖Δθ‖²/D` | `DriftMemory.iso_trace`, `second_moment_trace` (finite law), `drift_variance_K3` | D, D_l > 0; isotropy `E[uu^T]=I/D` is the doc's own assumption. Mean-value theorem in integral form and C² not formalised |
| 09 K4 core: pooled ratio `Σw·num/Σw·den = κ` when `num_i=κ den_i`; truncation `max(0,·)`; `Σ κM_r = κΣM_r` | `DriftMemory.pooled_ratio`, `pooled_ratio_trunc`, `drift_sum` | `Σ w·den > 0`; κ ≥ 0 for truncation. The moment identity `E d² = κΣM+R+R'` itself (independence, gauge term neglected) is NOT formalised |
| 09 K1 step 5: `E Q=(1−Σp²)τ²+Σp(1−p)V`; pooled `τ̂²` unbiased before truncation | `DriftMemory.spread_expand`, `tau_moment_law` (finite law, common mean), `tau_moment_diag`, `tau_unbiased`, `one_sub_sq_pos` | Σp=1; `1−Σp²≠0` (`one_sub_sq_pos` is one direction; the iff is in `ReviewDrift`); independence encoded as diagonal second-moment matrix `C=diag(τ²+V)` |
| 09 K1 step 5 erratum (P in τ̂² biases it low by "about q") | `DriftMemory.tau_bias_eq_q` | Σp=1, `1−Σp²≠0`; the bias is **exactly q** when q is common to all clients |
| 09 §1 `R_k = s²(1−2p_k+Σp²)`; 5 equal clients ⇒ 0.8 s² | `DriftMemory.obs_noise` (+ `example`) | Σp=1; independence = diagonal covariance `s²I` |
| 09 §1 lone reporter (reporter set {k}): `e_k = δ̂_k` for every z (no information), and `R_k = s²(1−2p_k+Σp²) = 0` | `DriftMemory.lone_reporter` | none beyond `p_k=1`, `p_j=0` (j≠k); Σp=1 follows. Note: R_k=0 together with e_k=δ̂_k makes `K=P/(P+R)=1` in K1 step 2 but the innovation `e_k−δ̂_k` is 0, so the update is a no-op |
| 09 §8b mixture variance `Σμ(P+(d−d̄)²)=Σμ(P+d²)−d̄²`; `≥ ΣμP` and `≥ c` for any common lower bound `c ≤ P_m` (e.g. the min) | `MultiModel.mix_var_identity`, `mix_var_ge` | Σμ=1; μ≥0 for `mix_var_ge`; `P≥0` not needed |
| 09 §8b safety: `Σμ(δ−d_m)²−(δ−d̄)²=Σμ(d_m−d̄)²`; `(δ−d̄)² ≤ Σμ(δ−d_m)² ≤ B` if all `(δ−d_m)² ≤ B`; vector (Fin D) version | `MultiModel.mix_sqerr_exact`, `mix_sqerr_le`, `mix_sqerr_vec` | μ≥0, Σμ=1 |
| 09 §8b uniform floor `ν=(1−ε)μ+ε/M`: simplex, `ν ≥ ε/M`, `ν ≤ 1−ε+ε/M` | `MultiModel.floor_simplex` | μ in simplex, 0≤ε≤1, M≥1 |
| 09 §8b Bayes weight update `μ'=μL/ΣμL` in the simplex; equal likelihoods ⇒ `μ'=μ` | `MultiModel.bayes_update`, `bayes_update_equal` | L>0, μ in simplex, `ΣμL>0` (redundant); equal part: L≡c, c≠0, Σμ=1 |
| 10 Thm DQ1: `w*_k=(π_kτ²+μ)/(τ²+v_k)` equals the CHORUS weight `ω_k` of 03 Thm 3.1 with J = all clients | `DataQuantity.wstar_eq_om` | Σπ=1, v≥0, τ²>0, K≥1 |
| 10 Thm DQ1: `Σw*=1`; `E(w)−E(w*)=Σ(w−w*)²(τ²+v)` for Σw=1; `w*` optimal; gain `E(π)−E(w*)=Σ(π−w*)²(τ²+v)` | `DataQuantity.dq_sum_one`, `dq_excess`, `dq_optimal`, `dq_gain_pi` | Σπ=1, v≥0, τ²>0 (instances of `Chorus.sum_om`, `Chorus.excess_risk`) |
| 10 Cor DQ1b (iii) floor `π_kα_k ≤ w*_k`; (iv) ceilings `w*_k ≤ π_k+Λ₋ₖ/(1+τ²W₋ₖ)` and `w*_k−π_k ≤ Σ_{j≠k}π_j(1−α_j)`; (v) monotone in v | `DataQuantity.dq_floor`, `dq_ceiling`, `dq_ceiling_simple`, `dq_mono` | π≥0, Σπ=1, v≥0, τ²>0; mono: π_j=π_k |
| 10 Cor DQ1b (i) IID: `w*(τ²=0)=v⁻¹/Σv⁻¹`, sums to 1, optimal (`Σa²v−Σw²v=Σ(a−w)²v`), `E*=1/Σv⁻¹`; small-net ratio 131/75 | `DataQuantity.wstar_zero`, `iid_sum_one`, `iid_excess`, `iid_value`, `iid_ratio_smallnet` | v>0, K≥1 (wstar_zero: none) |
| 10 Lemma DQ1a: `θ°−θ*=Σ(w−π)o+Σwe`; per-client `θ°−θ_i=Σ(w−1_i)o+Σwe`; second moment `τ²Σa²+Σb²v`; IID per-client risk `Σw²v` for every i | `DataQuantity.excess_decomp`, `client_decomp`, `second_moment`; per-client risk `client_risk`, IID `client_risk_iid` (rewritten 2026-11-25: was a tautology `0·x+y=y`) | Σw=Σπ=1; moments stated for a finite law (E = Σ_ω p_ω·) |
| 10 DQ1d: `[Q−Σp(1−p)(V+v)]/(1−Σp²)` unbiased for τ²; 09's estimator has mean `τ²+Σp(1−p)v/(1−Σp²)` | `DataQuantity.tau_pop_unbiased`, `tau_emp_inflated` | Σp=1, 1−Σp²≠0 |
| 10 DQ1e: mean fixed point under DC with common λ is `(1−λ)Σν_kθ̂_k+λΣw_jθ̂_j` | `DataQuantity.eff_target` | per direction h≠0, Σν=1 |
| 10 DQ1 manipulation remark: `C²x ≤ A/κ` given 0≤C≤1, Cτ²≤A, τ²≥κx; ceiling input `τ²Σ_sπ(1−α) ≤ Σ_sπv` | `DataQuantity.liar_harm`, `ceiling_mul_tau_le` | κ>0, x≥0; π,v≥0, τ²>0 |
| 10 Lemma DQ2: `ΣΣc_ic_jC_ij = s/(n−1)[(n/B)Σc²−(Σc)²]`; full epoch (aB=n, c=1/a) ⇒ 0; ≥0 if aB≤n; ≤ WR variance `(s/B)Σc²` | `DataQuantity.wor_var_identity`, `wor_full_epoch_zero`, `wor_nonneg`, `wor_le_wr` | n≠1, B≠0 (identity); B>0, n>1, s≥0, aB≤n (nonneg); c≥0, B≥1 (≤WR); the WOR covariance structure itself is checked numerically (permutation MC) |

Not formalisable (citations/notation only): A10, A15, A19, A20, C02.

## After the 2026-11-25 independent review (`lean/REVIEW_2026-11-25.md`)
Nine clean-context reviewers re-derived every formalised claim: no false Lean theorem, no vacuous hypotheses, no
chain-reaction bug. The doc errors and the over-claimed citations they found were fixed as below (09 rows are inline above).

| Review item | Lean | Hypotheses / scope |
|---|---|---|
| 10 Thm DQ1 "minimised **uniquely**" | `DataQuantity.dq_unique` | Σπ=1, v≥0, τ²>0, Σa=1 |
| 10 Cor DQ1b (v) `w*_k` antitone in its own `v_k` (others fixed, `Function.update`) | `DataQuantity.dq_mono_own` (via `wstar_eq_om` + `Extra.antitone_in_vk`) | π≥0, Σπ=1, v≥0, τ²>0, 0≤x≤y; uniform π not needed |
| 10 R4 per-client risk `τ²Σ(w−1_i)²+Σw²v`; IID (τ²=0): `Σw²v` for every i | `DataQuantity.client_risk`, `client_risk_iid` | Σw=1; moments as hypotheses on a finite law |
| 10 Lemma DQ2 factorised form `Var_WOR = Var_WR·(n−B·a_eff)/(n−1)` (all ηh) | `DataQuantity.wor_factorised` | n≠1, B≠0, Σc²≠0 |
| 10 Lemma DQ2 `a_eff ≤ a` (any c), `1 ≤ a_eff` (c ≥ 0) | `DataQuantity.aeff_le`, `aeff_ge_one` | Σc²>0 |
| 10 Lemma DQ2 for the path weights `c_j=(1−ηh)^{a−1−j}/a`, **ηh ≤ 1**: c≥0, `1≤a_eff≤a`, WOR ≤ WR | `DataQuantity.cpath_dq2` | ηh≤1 (**doc corrected**: was 0<ηh<2), a>0, B≥1, n>1, s≥0 |
| 10 Lemma DQ2 is false for 1<ηh<2: a=2, B=1, n=6, ηh=3/2 ⇒ a_eff=1/5, Var_WOR=29/80 > 5/16=Var_WR | `DataQuantity.dq2_counterexample` | none (exact, from `Cwor`); numeric `swarm/dq/dq2_counterexample_check.{py,out}` |
| theory O2(c) / A11: for x∈(1,2), the cap `n_eff ≤ (2−x)/x` fails **iff a is odd** (holds strictly for even a); `n_eff−(2−x)/x = −2(2−x)u^a/(x(1+u^a))` | `ReviewOptim.cap_fails_iff_odd`, `cap_fails_of_odd`, `cap_holds_of_even`, `neff_sub_cap` | a≥1 (**doc corrected**: was "fails for x∈(1,2)") |
| theory O2(a),(b): `n_eff(1,x)=1`; `n_eff=a ⇔ a=1`; strict `<a` for a≥2 | `ReviewOptim.neff_one`, `neff_eq_iff`, `neff_lt` | x∈(0,2), a≥1 |
| theory O5b: `κ = 1 ⇔ t = t0` (W = 1) | `ReviewOptim.kappa_eq_one_iff` | 1 ≤ t0 ≤ t |
| theory O2b: efficiency `(Σq)²/((Σp)(Σq²/p)) ≥ 8/9` with p_k = n_eff,k/σ², q_k = S_k; `Q_a/S_a` antitone in a | `ReviewOptim.O2b_efficiency`, `Q_div_S_antitone` | reporter set nonempty, a_k≥1, 0<x≤1, σ²>0; ε taken as the displayed ratio (its BLUE meaning, steps 3–4, is not in Lean) |
| 07 Prop 7.5 / O6(a): γ₀ and the `σ²/R_HB` form derived from the Yule–Walker equations via `Misc.ar2_variance` | `ReviewOptim.hb_variance_of_yw`, `hb_variance_RHB_of_yw` | YW equations as hypotheses; α, h ≠ 0, β ≠ 1, 2(1+β)−αh ≠ 0 (and 1+β ≠ 0 for R_HB); stability, mean, bias split numeric only |
| theory O6(b) Prop W: μ with Σω=1 exists; `obj(w)−obj(ω)=Σ(m+v)(w−ω)²`; ω the unique minimiser | `ReviewOptim.propW_mu_exists`, `propW_obj_sub`, `propW_minimiser` | m_k+v_k>0; ι nonempty (existence); Σw=1. The MSE reduction to this objective is not in Lean |
| 04 Thm 5: the per-round hypothesis of `averaged_bound` derived from `descent_step`'s form + CS + the e₂ bound; whole chain | `ReviewOptim.hF_of_descent`, `thm5_chain` | descent lemma, e₂ split, CS and `c_t(β²−1) ≤ 1/18` as hypotheses (as in `descent_step`, `averaged_bound`) |
| theory O7 step 3 heavy ball / Nesterov | already `Fixes2.hb_degree`, `nest_degree` (doc wording corrected to cite them) | — |

Full build after these fixes: `lake build Audit` exit 0, 5764 jobs (modules built one at a time under a 5 GB RSS guard). `Audit/Axioms.lean` prints **182** theorems, all `[propext, Classical.choice, Quot.sound]`; log kept in `lean/axioms_2026-11-25.log`.

## Counterexamples / discrepancies witnessed by Lean `example`s
- A01: `Optim2` (first `example`): K=2 numbers where 08 §4's un-centred fixed-point formula gives −7/2, the true
  value (and the O3 gauge form) 1/2.
- (context for A02, not a doc claim): `Optim` `example`: `φ₃(3/2) < φ₃(19/10)` (φ_a is not decreasing for odd a ≥ 3; the doc only uses φ₄₀).
- A11: `Optim` `example`: `n_eff(3, 3/2) = 3/7 > (2−x)/x = 1/3`.
- A12 (boundary c=σ): `Optim2` `example` (pair sum strictly positive at a point); O9 self-check `example` (κ=0 for ±2 noise).

## Not formalised (hand-checked; see `AUDIT_DISCREPANCIES.md` for the outcome)
Thm 3.1 posterior law (total-variance/Gaussian conjugacy), 04 Thm 2(a), 7.1(a)(b) (independence + Gaussian minimax),
7.1s, 7.1′, 7.2 (Schur complement / Gaussian conditioning), 7.4 (inverse-Wishart moments, Belkin–Hsu–Xu), 7.6 (smoothness /
PL — trivial given the hypotheses), T1 (mean recursion under random participation), T1b/O3(ii)/O4 (second moments of
random effects), O4 Jensen/Bayes bound, O5c (continuum integrals), O6 stationarity claims, Prop 6.2 (FTC), Cor 0a (hand-checked), all Monte-Carlo and training results (empirical).
