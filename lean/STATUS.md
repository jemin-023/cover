# Lean 4 formalisation — status and faithfulness record

Toolchain: Lean 4.36.0, Mathlib `v4.36.0` (commit fc4f59e5…), project `lean/` (`lake build Audit`).
`lean/Audit/Axioms.lean` prints `#print axioms` for every main theorem of every Audit file (386 on 2026-12-11 = 375 + 11 in `D2PartialWork`, log `lean/axioms_2026-12-11_d2.log`; 375 on 2026-12-11 = 364 + 11 in `D1Bounce`, log `lean/axioms_2026-12-11.log`; 364 on 2026-12-10 = 356 + 8 in `Dec10`, log `lean/axioms_2026-12-10.log`; 356 on 2026-12-09 = 290 after merging the independent review + 66 in `Dec09`, log `lean/axioms_2026-12-09.log`; earlier tallies: 145 at 2026-11-25 = 51 + 29 (Fixes1–3) + 30 (DriftMemory) + 8 (MultiModel) + 27 (DataQuantity), then +21 Async, +23 Strategic, +26 Privacy and the TrustRegion/RobustTR/D1Trc/D4/D4B rows below) (helpers are used transitively): **every one uses only `propext`,
`Classical.choice`, `Quot.sound`**. No `sorry`, `admit`, `axiom`, `native_decide` anywhere (`grep` in `lean/Audit/`).
Memory-guarded builds only (`lean/chk.sh` wraps `tools/memguard.sh`). Final unfiltered `lake build Audit`: exit 0, 3526 jobs at the first pass, 5754 after the fix pass, 5760 at the 2026-11-25 independent rebuild (fresh Lean 4.36.0 + Mathlib cache).

Reproduce (the Mathlib sources were unpacked from GitHub archives and given a stub `.git` pointing at the pinned
commit because `git clone` ran at ~50 KB/s here; a normal `lake update && lake exe cache get` works too):
`cd lean && lake build Audit && lake env lean Audit/Axioms.lean`.

## What "formalised" means here
A Lean theorem proves *the statement written in Lean*. Where the Lean statement had to add a hypothesis the document
does not state, that is recorded below and, if it matters, in `docs/AUDIT_DISCREPANCIES.md`. Probabilistic content (laws of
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
The documents were corrected (see `docs/AUDIT_DISCREPANCIES.md` §G), then each change was formalised in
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
| 11 B1: zero of the mean field per curvature direction (fixed-point identity) | `Audit.Async.async_fixed_point` | s nonempty, w, θ on s (algebraic core; the step from the async recursion to its mean field is standard SA averaging, not formalised) |
| 11 B1a: which tilt the fixed point picks (fixed steps, fixed time) | `Audit.Async.fixed_steps_tilt`, `fixed_time_tilt` | φ0>0 and Σc_jΛ_j≠0 (steps); Λ0>0 and Σc_jφ_j≠0 (time) |
| 11 B1 weights `w_k=c_kΛ_kφ_k` normalised | `Audit.Async.fp_weights` | adds w>0 and s nonempty |
| 11 B2: HT weights `π_k` and noise variance formulas | `Audit.Async.ht_weights`, `ht_noise_var` | adds M>0, Λ_k>0; ht_weights also Σπ_jφ_j≠0 |
| 11 B2: HT inflation `=` formula and `≥1` | `Audit.Async.ht_inflation_eq`, `ht_inflation_ge_one` | adds Λ_k>0, ΣΛ=1, s.card>0; eq also σ²>0 |
| 11 B2: composition variance | `Audit.Async.ht_composition_var` | adds M>0, Λ_k>0, Σπ=1 |
| 11 B3: DC fixed point under asynchrony | `Audit.Async.dc_async_fixed_point` | s nonempty, w on s |
| 11 C1: mixed-version offset difference bias | `Audit.Async.offset_diff_mixed` | H a real matrix; identity only, no extra hypothesis |
| 11 C2: staleness-aware gain is the optimum; unique; minimum value | `Audit.Async.stale_opt`, `stale_unique`, `stale_min` | adds P_s+R>0 (and P_s≥0, R>0, Q>0 for the naive case below) |
| 11 C2: naive gain excess and overconfidence | `Audit.Async.naive_excess`, `naive_overconfident` | adds P_s+R>0 and P_s+Q+R>0 (excess); P_s≥0, R>0, Q>0 (overconfident) |
| 11 A3a: breakpoint rule (ratio crossing and monotone piece) | `Audit.Async.ratio_cross`, `ratio_mono_piece` | adds D₁≤D₂ and D₁+c>0 (mono piece) |
| 11 A3b: Lambert-W stationary point, stationarity only (maximality is numeric) | `Audit.Async.lambert_condition`, `lambert_stationary` | adds μ≠0 and u·exp(−u)=exp(−(1+μc)); lambert_stationary also (u−1)/μ−c+c≠0 |
| 11 A3c: square-root law | `Audit.Async.sqrt_law` | adds A,B,c,D>0 |
| 12 S0: fixed point of the shifted weighted-moment equation | `Audit.Strategic.fp_shift` | s nonempty, m>0 on s, h≠0 |
| 12 S0a: covered-displacement bound, clipped response | `Audit.Strategic.clip_displacement_cover` | s nonempty, m>0 on s, h>0, ν≥0; adds |y|≤C (not in doc) |
| 12 S6/S7: clipped displacement bound | `Audit.Strategic.clip_displacement` | s nonempty, m>0 on s, h>0, ν≥0; adds \|y\|≤C and \|β\|≤B (not in doc) |
| 12 S1: DC effective weight lies between ν and π | `Audit.Strategic.dc_eff_between` | λ∈[0,1] |
| 12 S1: DC effective weight at λ=1 | `Audit.Strategic.dc_eff_exact` | none |
| 12 S2: capture threshold (rest-noise clamp to 0) | `Audit.Strategic.capture_threshold` | D>0, rest≥0; adds Q ≤ pa(1−pa)Va (not in doc as stated) |
| 12 S2: DQ capture weight `1/(1+εW)` and linear floor | `Audit.Strategic.dq_capture` | ε>0, W≥0 |
| 12 S3: strictly decreasing report weight gives strict gain | `Audit.Strategic.report_gain_strict` | w StrictAnti, d>0, r<r0 |
| 12 S4: capped gain bound | `Audit.Strategic.cap_gain` | adds wa ≤ c·pa (cap hypothesis; not listed among the doc premises, not yet logged in docs/AUDIT_DISCREPANCIES.md) |
| 12 S4(b): DQ τ̂² floor ceiling (Lean variable `t` = τ̂²) | `Audit.Strategic.dq_floor_ceiling` | Σπ=1, π≥0, v≥0, 0<τ_f≤t; Nonempty ι (redundant given a) |
| 12 S4(c): spread decomposition | `Audit.Strategic.spread_decomp` | Σp=1; 1−p_a≠0 |
| 12 S4(c): spread lower bound | `Audit.Strategic.spread_lower` | Σp=1; 0≤p_a<1 |
| 12 S5: φ(n,x)≤1 | `Audit.Strategic.phi_le_one` | 0<x≤2, n≥1 |
| 12 S5: step weight maximum | `Audit.Strategic.step_weight_max` | ν,M>0; 0<φ≤1 |
| 12 S5: scale capture | `Audit.Strategic.scale_capture` | A,M,c>0 |
| 12 S5: HT rate cancellation | `Audit.Strategic.ht_rate_proof` | r≠0 |
| 12 S5: Sybil share identity | `Audit.Strategic.sybil_share` | K−1+m>0 |
| 12 S6: memory-lie fixed point | `Audit.Strategic.memory_lie_fixed` | γ≠0 |
| 12 S6: self-lie cancellation | `Audit.Strategic.zlie_self_cancel` | Σν=1 |
| 12 S6: EWMA residual decay | `Audit.Strategic.ewma_residual` | none (recursion is the hypothesis) |
| 12 S8: exaggeration weight | `Audit.Strategic.exaggeration_weight` | 1+κπ≠0; H is the fixed-point equation |
| 12 S8: static exaggeration identity | `Audit.Strategic.exaggeration_static` | none |
| 12 S9: gate deterrence | `Audit.Strategic.gate_deterrence` | ω>0; adds 1−π/ω ≤ q (not in doc as stated) |
| 13 P1 (metadata determinism; ageing closed form) | `Audit.Privacy.age_closed` | none |
| 13 P2: z-lie is a common shift of the gradient estimate | `Audit.Privacy.chat_shift` | Σ_s π≠0, a∈s |
| 13 P2: centred memory keeps `Σπg(w−ĉ)` = minus the sum noise | `Audit.Privacy.centred_invariant` | Σ_s c≠0 |
| 13 P3: delta-maintained secure sums | `Audit.Privacy.delta_sum` | d' = d off s (Fintype ι) |
| 13 P3: weighted variance identity | `Audit.Privacy.weighted_var_identity` | Σ_s p=1 |
| 13 P4: gauge fixed point with uncentred correction | `Audit.Privacy.gauge_shift` | Σν=1, Σπ=1, H (the gauge fixed-point equation Σν(h(x−θ)−v)=0) |
| 13 P4(b): pooled λ makes the gauge a secure sum | `Audit.Privacy.pooled_gauge` | none |
| 13 P4(d): lagged-gauge error bound | `Audit.Privacy.lagged_gauge_bound` | π_k≥0 on s |
| 13 P5: price of pooling λ (complete square) | `Audit.Privacy.shrink_complete_square` | 0<t+V |
| 13 P5: price of pooling λ (sum form) | `Audit.Privacy.pooling_price` | 0<t+V_k for all k∈s |
| 13 P6c: DP noise folded into shrinkage, optimal bound | `Audit.Privacy.dp_optimal_shrink` | 0<t+V, σ²≥0 |
| 13 P6c: naive DP penalty identity | `Audit.Privacy.dp_naive_penalty` | 0<t+V, σ²≥0 |
| 13 P6c: residual monotone in V | `Audit.Privacy.residual_mono` | t≥0, 0≤V1≤V2, 0<t+V1 |
| 13 P6c: residual at most min(t, V) | `Audit.Privacy.residual_le_min` | t≥0, V≥0, 0<t+V |
| 13 P6c: DC gain `t²/(t+V)` | `Audit.Privacy.dc_gain` | 0<t+V |
| 13 P6c: amplified λ with DP noise Γ/κ | `Audit.Privacy.gauge_amplified_lambda` | κ>0, t+V+Γ/κ≠0 |
| 13 P6c: Kalman steady-state monotone in R | `Audit.Privacy.kalman_ss_mono` | q>0, 0≤R1≤R2, P1,P2>0, P_i² = qP_i + qR_i (steady-state equations as hypotheses) |
| 13 P7a: first-step gradient as a sum of local gradients | `Audit.Privacy.path_sum` | recursion x_{j+1}=x_j−η(g_j+v), x_0=θ (the local SGD model is the hypothesis) |
| 13 P7a: path average | `Audit.Privacy.path_average` | same recursion; η≠0, a>0 |
| 13 P7b: first-step shift as a geometric sum | `Audit.Privacy.first_step_shift` | none |
| 13 P7b: first-step shift bounded by the input shift | `Audit.Privacy.first_step_shift_le` | 0≤ηh≤2 |
| 13 P6b: zCDP budget split (inequality) | `Audit.Privacy.budget_split` | P>0, Q>0 |
| 13 P6b: zCDP budget split (equality at equal scale) | `Audit.Privacy.budget_split_eq` | α,β,c>0 |
| 13 P9a: secure-aggregation transfer invariance | `Audit.Privacy.secagg_transfer` | a,k∈s |
| 13 P9a: no per-round attribution under SecAgg | `Audit.Privacy.secagg_no_attribution` | a,k∈s; F arbitrary (any function of the secure sum) |
| 13 P9d: DQ cap as a verifiable norm bound | `Audit.Privacy.cap_norm_bound` | 0≤w, w≤c·π, \|y\|≤C (the bound on y is a hypothesis, not derived) |
| spec §3a / prereg_lm8: 2×median clip vacuous with 2 reporters | `Audit.TrustRegion.clip_two_vacuous` | a,b≥0 (report norms) |
| spec §3a: trust-region accepted norm ≤ cap | `Audit.TrustRegion.tr_accepted_le_cap` | u>0, cap≥0 (u = 0: no update, nothing to cap) |
| spec §3a: trust region only shrinks | `Audit.TrustRegion.tr_accepted_le_u` | u≥0 |
| spec §3a: factor 1 inside the region | `Audit.TrustRegion.tr_inactive` | u>0, u≤cap |
| spec §3b / prereg_lm9: robust TR unchanged inside the region | `Audit.RobustTR.acc_inside` | u≤cρ |
| spec §3b: robust TR accepted norm ≤ cρ | `Audit.RobustTR.acc_le_cap` | ρ>0, c≥1 |
| spec §3b: robust TR only shrinks | `Audit.RobustTR.acc_le_u` | ρ>0, c≥1 |
| spec §3b: robust TR moves at least min(u, ρ) (no stall) | `Audit.RobustTR.acc_ge_min` | none |
| spec §3b: redescending outside the region | `Audit.RobustTR.acc_antitone` | ρ>0, c≥1, cρ<u≤u' |
| spec §3b: median of an even window ≤ bound | `Audit.RobustTR.mid_le` | a,b≤B |
| spec §3b: no ratchet (stored entries ≤ bound of uncapped proposals) | `Audit.RobustTR.stored_le_bound` | the reference is abstracted: ρ_t≤B whenever every earlier stored entry is ≤B (holds for the window median, an element or midpoint `mid_le`; not proved for numpy's median itself) |
| spec §3b: no ratchet for the reference | `Audit.RobustTR.ref_le_bound` | same as stored_le_bound |
| spec §3b: round-0 reference ≤ any full reporter's norm | `Audit.RobustTR.r0_le_reporter` | report norms a≥0; h reports every layer; nonempty reporter sets |
| D1 TRC (`research/d1/D1_TRC.md` L1): TRC cap ≤ in-round cap and ≤ κ·ref; equals the in-round cap when med ≤ ref | `Audit.D1Trc.cap_le_inround`, `cap_le_ref`, `cap_eq_inround` | κ ≥ 0 (eq) |
| D1 TRC L2: a clipped report has norm ≤ cap | `Audit.D1Trc.clipped_le_cap` | n > 0, cap ≥ 0 |
| D1 TRC L3: two reporters: in-round 2×median never binds, TRC binds when b > κ·ref | `Audit.D1Trc.two_reporters_nonvacuous` | 0 ≤ a ≤ b, κ ≥ 0, ref ≥ 0 (norms) |
| D1 TRC L4: stored entry ≤ raw median, ≤ κ·ref; ref ≤ B ⇒ stored ≤ κB | `Audit.D1Trc.stored_le_med`, `stored_le_ref`, `stored_growth` | κ ≥ 0 (growth). The reference itself (numpy median of history ∪ {med}) is abstracted as `ref` |
| D4 theory §1: top-only / full-depth step cost in (0.703, 0.704) | `Audit.D4.cost_top_full_ratio` | the cost formula itself is `fedlora.macs_per_token` (an analytic model; measured FLOPs 0.700 in `bench_cost.jsonl`) |
| D4 theory §1: rank 2 vs 8 changes a full-depth step by < 1 % | `Audit.D4.cost_rank_small` | same cost model |
| D4 theory §1: any depth 2 ≤ d buys < 1/0.703 × the full-depth steps | `Audit.D4.cost_depth_gain_bound` | 0 ≤ r ≤ 8 |
| D4 theory §1: upload full depth = 6 × top-only, rank 8 = 4 × rank 2 | `Audit.D4.up_ratios` | none |
| D4 theory §2 (R2): stationary variance γs/(h(2−γh)) | `Audit.D4.stationary_variance` | the fixed-point equation V = (1−γh)²V + γ²s is assumed (stationarity of the chain is not formalised); γ>0, h>0, γh<2 |
| D4 theory §2 (R4): weight gap m/(KS) | `Audit.D4.weight_gap` | K = S + m, S>0, m≥0 |
| D4 theory §2 (R4): inclusion rule (iff) | `Audit.D4.inclusion_rule` | S>0, m>0, c>0; the excess expressions E_in, E_ex are taken from (R2)+(R3) (the random-effects expectation in R3 is numeric only, `research/d4/toy_rank.out`) |
| D4 theory §2 (R4): threshold form τ > τ* | `Audit.D4.inclusion_threshold` | as inclusion_rule |
| D4 COVER-B A1: (F+hm)(a+κ/m) ≥ Fa+hκ+2√(Fhaκ) | `Audit.D4B.alloc_lower_bound` | √ written as s ≥ 0, s² = Fhaκ; F,h,a,κ,m > 0 |
| D4 COVER-B A1: equality at m* | `Audit.D4B.alloc_attained` | stated as h a m² = Fκ ⇒ equality with s = h a m |
| D4 COVER-B A2: gain identity G = (1+η)(1+r)/(1+√(ηr))² | `Audit.D4B.gain_identity` | √ written as q = s/(Fa); F,a,N > 0 |
| D4 COVER-B A2: G ≥ 1 | `Audit.D4B.gain_ge_one` | η,r,q ≥ 0, q² = ηr |
| D4 COVER-B A2: G = 1 iff η = r | `Audit.D4B.gain_eq_one_iff` | same |
| D4 COVER-B A2: m* ≤ N iff r ≤ η | `Audit.D4B.interior_iff` | F,h,a,N > 0 |
| D4 COVER-B §2: memory model reproduces checkpoint-all (742.9 MiB, c ∈ (0.523, 0.525)) | `Audit.D4B.mem_model_ckpt` | arithmetic on measured inputs (797/1518 MiB, FLOP shares); the model itself is not formalised |
| D4 COVER-B §2: 4 recomputed layers + 8 loss chunks fit 742 MiB, 3 do not | `Audit.D4B.mem_budget_742` | same |
| D4 COVER-B §2: c > 0.63 > 1.2 × 0.521 | `Audit.D4B.steps_gain` | same |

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

## 2026-12-09 Dec09: derivations written 2026-12-05 .. 07 (`lean/Audit/Dec09.lean`)
Sources: Workstream B (`research/2026-12-05_b_workstream`), the failure-regimes pass (`lean_wishlist.md` L1-L6, branch
`research/failure-regimes-2026-12-06`), the 2026-12-03 gap audit (clip envelope, amplification) and the LM11/LM12
preregistrations. Only algebraic cores; probabilistic/analytic parts and measured numbers are listed below the table.
Build: `lake build Audit` exit 0, 5784 jobs; `Audit/Axioms.lean` 356 theorems incl. the merged review (log `axioms_2026-12-09.log`).

| Doc item | Lean theorem | Hypotheses added beyond the doc |
|---|---|---|
| B D3 / L5: `Σ_k s_k = 1`, `s_k = ⟨w_k u_k, Δ⟩/‖Δ‖²` | `Dec09.share_sum_one` | `Δ ≠ 0` (shares undefined otherwise) |
| B D3: `s_k‖Δ‖² = w_k²‖u_k‖² + Σ_{j≠k} w_k w_j⟨u_k,u_j⟩` | `Dec09.share_decomp` | `Δ ≠ 0` |
| B D3: `s_k ≈ q_k` (squared-norm share), so `ρ_0 ≈ n_t q_0`, weight enters squared | `Dec09.share_orthogonal`, `norm_Delta_sq_orth` | **exactly** orthogonal updates (the doc's "nearly orthogonal" approximation is numeric: r = 0.965 / 0.97) |
| B D3: coalition utility of a quadratic loss `U(S) = Σ_S a_k + ½Σ_{S×S} b_kj` | `Dec09.utilL_eq_qgame`, `attrB_symm` | loss **exactly** quadratic (Taylor remainder `o(‖Δ‖²)` not formalised); `b` symmetric needs self-adjoint `H` |
| B D3: round-LOO `= a_k + ½b_kk + Σ_{j≠k} b_kj` | `Dec09.qgame_loo` | `b` symmetric |
| B D3: Shapley `= a_k + ½b_kk + ½Σ_{j≠k} b_kj` (subset-weight form `s!(n-1-s)!/n!`) | `Dec09.qgame_shapley` (+ `sw_total`, `sw_half`) | `b` symmetric |
| B D3: Shapley sums to the round's utility, LOO overshoots by `½Σ_kΣ_{j≠k} b_kj` | `Dec09.qgame_shapley_sum`, `qgame_loo_sum` | `b` symmetric |
| B D3: LOO = Shapley = `a_k` at first order | `Dec09.first_order_coincide` | only Shapley and LOO (the note's "any semivalue" is not proved) |
| B D3: renormalised first-order LOO `a_k − (w_k/(1−w_k))Σ_{j≠k} a_j`; factor 4 at `w_0 = 0.8`; sign flip | `Dec09.renorm_loo`, `renorm_factor_08`, `renorm_loo_flip` | `Σw = 1`, `w_k < 1`; flip needs `0<w_k`, `a_k>0` and `Σ_{j≠k}a_j > (1−w_k)a_k/w_k` (stated threshold) |
| B D5: GPT-2 FLOP decomposition (520.5 / 367.5 / 699 GFLOP; Kaplan 521.8; LM head ≈ 31 %) | `Dec09.gpt2_flops`, `gpt2_nonemb`, `kaplan_cancellation`, `kaplan_cancellation_numbers`, `lm_head_fraction` | exact rational arithmetic at `L=12, d=768, V=50257, T=1024, ctx=128`; which FLOPs a LoRA step counts is the note's model |
| B D5: agreement with measured T4 GFLOP (523.3 / 366.3 / 703.6) | `Dec09.gpt2_flops_vs_measured` | measured values are inputs; within 0.6 / 0.4 / 0.7 % |
| B D5/D7: `|B| = rΣd_out = 221184`, 884736 B, 4423680 B for 5 clients; FedProx axpy ≪ 0.1 % of a step | `Dec09.lora_b_memory`, `prox_cost_fraction` | arithmetic; step FLOPs from the analytic model |
| B D6: WAIT-E round `= E/r_min·D`; DROP-E reporters `= {i : E ≤ r_i}`; COVER within `D`; table (3 / 4 / 1 / 5 reporters, `E/1.41` deadlines) | `Dec09.wait_round_time`, `drop_reporter_iff`, `cover_within_deadline`, `drop_reporters_table`, `drop_loses_iff`, `wait_table` | the time model `E/r_i·D` itself (a definition); speeds 40/20/10/2.81/1.41 are the harness budgets. `wait_table`: `40/1.41 ∈ (28.3, 28.4)` (script prints 28.32) |
| B D7: FedProx deviation `(1−ημ)e − ηg`; saturation `≤ ‖g‖/μ`; `1−ημK ≤ (1−ημ)^K ≤ exp(−ημK)`; cap `exp(−c)` | `Dec09.proxIter_closed`, `prox_saturation`, `prox_contraction`, `prox_cap` | constant gradient `g` of `f`; `0 ≤ ημ ≤ 1`; doc's "saturates near" is the bound `≤` |
| B D7: FedAdam regimes (`|Δ|≪τ`: SGD-like; `|Δ|≫τ`: sign-like) | `Dec09.adam_bounds`, `adam_sgd_regime`, `adam_sign_regime` | first bias-corrected step `m = Δ`, `v = Δ²`; the multi-round β2 / non-bias-corrected discussion is not formalised |
| B D7: MIFA stored update `K_s/K_w` times larger, removed by `G_i/K_i` | `Dec09.mifa_normalised` | common mean gradient `g` (stored update `K_i g`) |
| B D11: ppl ratio `exp(Δ CE)`; mean ppl = geometric mean | `Dec09.ppl_ratio`, `mean_ppl_geometric` | `n > 0` |
| B D13 / prereg LM11-12: sign-test p-values (18/20 passes 0.05/41, 17/20 fails; 16/20 needed with Holm over 3 at n=20, 9/10 at n=10, 6/6 at n=6), order-statistic CI coverage 0.9586, FWER(41) = 0.878, one-sided CP bounds 0/20 → 0.139, 19/20 → 0.7839 | `Dec09.sign_test_facts`, `sign_test_values`, `order_stat_coverage`, `fwer_41`, `cp_zero_of_twenty`, `cp_19_of_20` | exact rationals / interval checks; the preregistered test is Wilcoxon (needs fewer wins when shifts are large): the win counts are sign-test thresholds |
| L2: weak-only share `Σ_{k∈W}C_kd/Σ_kC_kd`, `C_kd = n_k(ρ1[k=d]+(1−ρ)/5)`: X 1, H 13/30 and 8/25 (legal + code 21/55 ≈ 0.38), IID 3/20 | `Dec09.strat_total`, `weak_share_table` | `n = (2000,800,600,400,200)`, weak = clients 3, 4; ±1-block remainder ignored (as the doc) |
| L3: clipped report contributes `≤ ητ_eff κ·med/m`; unclipped n-weighted `(n_a/N)‖raw‖` | `Dec09.clip_pull_bound`, `nweight_pull` | `‖y‖ ≤ κ·med` (what the clip gives); `m > 0` |
| L4: amplification `A_k = w_kτ_eff/i_k`; ratio `i_k/i_j` (20× between the 40- and 2-step devices) | `Dec09.amplification_identity`, `amplification_ratio` | `i ≠ 0` |
| L6: clip envelope `pull ≤ nκ²/(κ²+n−1)` = 16/7 (n=4), 5/2 (n=5); attained; `κ² = 4/3` (n=5) or `15/11` (n=4) for pull 1.25 | `Dec09.envelope_pull`, `envelope_attained`, `envelope_numbers` | **equal-norm** case: others have norm ≥ c, clipped ≤ κc, orthogonal updates, equal voices `1/n`, `n ≥ 2` |
| L6 caveat: a median clip alone does not give that bound (n=5, norms (κc,c,c,0,0): pull 10/3 > 5/2) | `Dec09.envelope_needs_equal_norm` | arithmetic counterexample; the median condition on the norms is checked by hand |
| L1 / 07 Thm 7.1(a): error `≥ Σ_Out π_k² E‖β_k‖²` | `Dec09.pythagoras_floor`, `weighted_offset_variance`, `offset_floor` | finite law; independence + mean 0 replaced by the two orthogonality facts it implies (`E⟨β_j,β_k⟩=0`, `E⟨X,Σπβ⟩=0`) |
| L1 / 07 Thm 7.1′: no linear predictor beats the Schur complement, `tr(A−C Bᵀ−B Cᵀ+C D Cᵀ) ≥ tr(A−B D⁻¹Bᵀ)` | `Dec09.schur_error_identity`, `schur_trace_floor` | `D` positive semidefinite **and invertible** (doc: pseudo-inverse `Σ^+`) |
| LM12 C5: inclusion probability `K/N` of a client (`1/4` for 20, 5); 2 sampled weak devices per round on average; X20 totals; `τ_eff = 15.2` | `Dec09.sample_inclusion`, `sample_inclusion_c5`, `x20_world` | uniform sampling without replacement |

Not formalised (hand-checked / numeric): Gaussian minimax (07 Thm 7.1(b)), Gaussian conditioning and total variance for
7.1′, the through-training arguments (7.1s, 7.1′ second part); the Taylor remainder of a general loss and the
`s_k ≈ q_k` approximation (D3); the bandwidth Monte Carlo and every measured/simulated table (D5, D6, regimes R0-R7, toy
runs); the per-client time model `T_i` (a definition); binomial/Clopper-Pearson values beyond `cp_zero_of_twenty` and
`cp_19_of_20` (18/20, two-sided and Wilson intervals: `scripts/b7_rigour_checks.out`); experiment preregistration
design choices (grids, thresholds, seeds). Items in `owner-a-deliverables` D6/D10 and the midway report are inventories or
measured numbers, with no derivation to formalise.

## 2026-12-10 Dec10: items still marked [derived, Lean pending] after the 10 Dec merges (`lean/Audit/Dec10.lean`)
Built on a Kaggle CPU kernel (`pandeyysurabhi/iitb-lean-build`, kernel `code/lean_kaggle/kernel.py`; Lean 4.36.0, pinned Mathlib via
`lake exe cache get`): `lake build Audit` exit 0, 5786 jobs; `Audit/Axioms.lean` 364 theorems, all on a subset of
`[propext, Classical.choice, Quot.sound]`; no `sorry`/`admit`/`axiom`/`native_decide` in `Audit/` (log `axioms_2026-12-10.log`).

| Doc item | Lean theorem | Hypotheses added beyond the doc |
|---|---|---|
| gap audit theory.md T-F5 (A): `max(err(S), err(−S)) ≥ ½(err(S)+err(−S)) = ‖ĝ−A‖² + ‖S‖² ≥ ‖S‖²`, `err(±S) = ‖ĝ−(A±S)‖²` | `Dec10.two_world_sum`, `two_world_avg`, `two_world_max`, `two_world_floor` | none for the algebra (real inner-product space); "flipping the Out offsets leaves every report unchanged" is the doc's modelling step, so ĝ is the same vector in both worlds |
| 12 Thm S4(c): composed floor `τ̂² ≥ [Σ_{j≠a}p_j(δ̂_j − m₋ₐ)² − N_h − p_a(1−p_a)V_med]/(1−Σp²)` | `Dec10.tau_floor_composed` (from `Strategic.spread_lower`) | `D = 1−Σp² > 0`; `Σp = 1`, `0 ≤ p_a < 1`; the winsorised attacker noise term `N_a ≤ p_a(1−p_a)V_med` is a hypothesis (what winsorising at the median gives) |
| 13 P7c: record-level ρ × 0.70; ε ≈ × 0.84 in the regime ε = 2√(ρ L) | `Dec10.p7c_rho_ratio`, `p7c_eps_ratio`, `sqrt07_bounds` (√0.70 ∈ (0.836, 0.837)) | zCDP linear in the number of accesses is taken as the per-access model (the composition theorem is cited); the randomised rounding ⌊ρs+u⌋ (mean ρs) is not formalised; `p7c_eps_ratio` carries two unused nonnegativity hypotheses |

## 2026-12-11 D1Bounce: COVER+SC bounce-back step control (`research/d1/2026-12-11_stability/COVER_SC.md`, `lean/Audit/D1Bounce.lean`)
Built on the laptop (Lean 4.36.0, local Mathlib cache): `lake build Audit` exit 0, 5790 jobs; `Audit/Axioms.lean` 375 theorems
(364 + 11), all on a subset of `[propext, Classical.choice, Quot.sound]`; no `sorry`/`admit`/`axiom`/`native_decide` (log `axioms_2026-12-11.log`).

| Doc item | Lean theorem | Hypotheses added beyond the doc |
|---|---|---|
| SC1: B = ⟪∇f(x'), u⟫ = −α Σ hᵢ²(1 − αhᵢ)xᵢ² | `D1Bounce.bounce_identity` | none (separable quadratic over `Fin n`, minimiser at 0, as in the doc) |
| SC1 (1-D): B > 0 ⇔ αh > 1; B > 0 ⇒ αh > 1 | `D1Bounce.bounce_iff_1d`, `bounce_imp` | α, h > 0, x ≠ 0 (iff); α ≥ 0 (imp) |
| SC2: all αhᵢ ≤ 1 ⇒ B ≤ 0 (no false alarm) | `D1Bounce.no_false_alarm` | α ≥ 0 |
| SC3: all αhᵢ ≥ 1 ⇒ B ≥ 0; strict with one αhⱼ > 1, hⱼxⱼ ≠ 0 | `D1Bounce.detects_overshoot`, `detects_overshoot_strict` | α ≥ 0 (α > 0 strict) |
| SC4: decrease-only controller, 1-D: α_t = γ^{b_t}α₀, b_t ≤ N when γ^N α₀h ≤ 1 (N exists), \|x_t\| ≤ max(1, α₀h − 1)^N \|x₀\| | `D1Bounce.sc_invariant`, `sc_bounces_le`, `sc_bounded`, `sc_N_exists` | h > 0, 0 < γ < 1, α₀ > 0, exact gradients, no floor m_min, threshold c0 = 0 (doc states these as the model) |
| SC5: no controller ⇒ \|x_t\| = \|αh − 1\|^t \|x₀\| | `D1Bounce.no_control_diverges` | none |

## Counterexamples / discrepancies witnessed by Lean `example`s
- A01: `Optim2` (first `example`): K=2 numbers where 08 §4's un-centred fixed-point formula gives −7/2, the true
  value (and the O3 gauge form) 1/2.
- (context for A02, not a doc claim): `Optim` `example`: `φ₃(3/2) < φ₃(19/10)` (φ_a is not decreasing for odd a ≥ 3; the doc only uses φ₄₀).
- A11: `Optim` `example`: `n_eff(3, 3/2) = 3/7 > (2−x)/x = 1/3`.
- A12 (boundary c=σ): `Optim2` `example` (pair sum strictly positive at a point); O9 self-check `example` (κ=0 for ±2 noise).

## Not formalised (hand-checked; see `docs/AUDIT_DISCREPANCIES.md` for the outcome)
Thm 3.1 posterior law (total-variance/Gaussian conjugacy), 04 Thm 2(a), 7.1(a)(b) (independence + Gaussian minimax; the orthogonality core of 7.1(a) is `Dec09.offset_floor`),
7.1s, 7.1′, 7.2 (Gaussian conditioning; the Schur-complement identity is `Dec09.schur_error_identity`), 7.4 (inverse-Wishart moments, Belkin–Hsu–Xu), 7.6 (smoothness /
PL — trivial given the hypotheses), T1 (mean recursion under random participation), T1b/O3(ii)/O4 (second moments of
random effects), O4 Jensen/Bayes bound, O5c (continuum integrals), O6 stationarity claims, Prop 6.2 (FTC), Cor 0a (hand-checked), all Monte-Carlo and training results (empirical).

## 2026-12-11 D2PartialWork: COVER+PW plan-normalised partial work (`research/d2/2026-12-11_dropout/COVER_PW.md`, `lean/Audit/D2PartialWork.lean`)
Built on the laptop (Lean 4.36.0, local Mathlib cache): `lake build Audit` exit 0, 5792 jobs; `Audit/Axioms.lean` 386 theorems
(375 + 11), all on a subset of `[propext, Classical.choice, Quot.sound]`; no `sorry`/`admit`/`axiom`/`native_decide` (log `axioms_2026-12-11_d2.log`).
First compile passed (one import path fix, one unused hypothesis dropped from `overshoot_one`); no doc error found.

| Doc item | Lean theorem | Hypotheses added beyond the doc |
|---|---|---|
| PW1: a = τ ⇒ PW report = FedNova report | `D2PartialWork.pw_at_plan` | none |
| PW2: PW report = (a/τ) × FedNova report, factor in (0,1] | `D2PartialWork.pw_factor` | 0 < a ≤ τ (doc states a ≤ τ, a ≥ 1) |
| Δ(a) = (1 − ρ^a)e = (1 − ρ)s(a)e | `D2PartialWork.geom_s_mul`, `disp_eq` | none |
| PW3 lemma: s nondecreasing, a·s(b) ≤ b·s(a) for a ≤ b | `D2PartialWork.s_mono`, `avg_anti` | 0 ≤ ρ ≤ 1 (doc: ρ ∈ [0,1)) |
| PW3a: (b/a)(1 − ρ^a) ≥ 1 − ρ^b | `D2PartialWork.fednova_overshoot` | 0 < a ≤ b, 0 ≤ ρ ≤ 1 |
| PW3b: τ/s(τ) ≥ τ(1 − ρ) | `D2PartialWork.overshoot_one` | ρ ≥ 0, τ ≥ 1 |
| PW3c: 0 ≤ 1 − ρ^a ≤ 1 − ρ^τ; separable ‖Δ(a)‖² ≤ ‖Δ(τ)‖² | `D2PartialWork.pw_no_overshoot`, `pw_no_overshoot_sep` | every ρᵢ ∈ [0,1], a ≤ τ, same start point (doc model) |
| PW4: ‖Σ w_k(1 − r_k)g_k‖ ≤ Σ w_k(1 − r_k)‖g_k‖ | `D2PartialWork.pw_bias_bound` | w_k ≥ 0, r_k = a_k/τ_k ≤ 1, any real normed space |
Not formalised (stated in the doc): stochastic gradients, the oscillating regime lr·h ∈ (1,2), nonconvex dynamics (small-net test).

## 2026-12-11 D3Guard: COVER+AG anti-consensus guard (`research/d3/2026-12-11_influence/COVER_AG.md`, `lean/Audit/D3Guard.lean`)
Built on the laptop (Lean 4.36.0, local Mathlib cache): `lake build Audit` exit 0, 5794 jobs; `Audit/Axioms.lean` 401 theorems
(386 + 15), all on a subset of `[propext, Classical.choice, Quot.sound]`; no `sorry`/`admit`/`axiom`/`native_decide` (log `axioms_2026-12-11_d3.log`).
First compile: two proof-script fixes (IPM case, aggregate identity via `module`); no maths or doc error found.

| Doc item | Lean theorem | Hypotheses added beyond the doc |
|---|---|---|
| AG1: ⟨guard(y,r), r⟩ ≥ 0; = 0 when it fires | `D3Guard.guard_inner_nonneg`, `guard_fire_orth` | none (any real inner-product space) |
| AG2: ‖guard(y,r)‖ ≤ ‖y‖ | `D3Guard.guard_norm_sq_le`, `guard_norm_le` | none |
| AG3: ⟨y,r⟩ ≥ 0 ⇒ guard = y; pairwise cooperative reports ⇒ D′ = D | `D3Guard.guard_of_nonneg`, `coop_nonneg`, `guard_round_coop` | w_j ≥ 0 |
| AG4: guard(−εr, r) = 0 | `D3Guard.guard_ipm` | ε > 0 (doc states it) |
| AG5: guard(y, cr) = guard(y, r), c > 0 | `D3Guard.guard_smul` | none |
| AG6: ⟨w·guard(y,r) + (1−w)r, r⟩ ≥ (1−w)‖r‖² | `D3Guard.consensus_floor` | w ≥ 0 |
| AG7: r_k = D − w_k y_k; client scalars; D′ = (1 − Σw_kα_k)D + Σw_k²α_k y_k; guard = y − αr | `D3Guard.loo_sum`, `secagg_inner`, `secagg_normsq`, `secagg_aggregate`, `guard_eq_alpha` | k ∈ S |
Not formalised: multi-round dynamics, the effect on loss, attack outcomes (small-net test).

### 2026-12-11 D3Cert: influence certificate, D3 runner-up (`research/d3/2026-12-11_influence/COVER_CERT.md`, `lean/Audit/D3Cert.lean`)
Full rebuild after adding it: `lake build Audit` exit 0, 5796 jobs; **404 theorems** (401 + 3), standard axioms only (log `axioms_2026-12-11_d3.log`, overwritten with the 404-theorem run). Compiled first try after one import-path fix.

| Doc item | Lean theorem | Hypotheses added beyond the doc |
|---|---|---|
| CERT1: buffers agree before s, differ by β^j c δ at s+1+j | `D3Cert.hb_eq_before`, `hb_single` | aggregates equal at every round ≠ s (open loop, doc states it) |
| CERT2: Σ_{j<N} ‖Δb_{s+1+j}‖ ≤ c‖δ‖/(1−β) | `D3Cert.cert_path` | 0 ≤ β < 1, c ≥ 0 |

## 2026-12-13 D8Gate: COVER+NR no-regret step-0 gate (`research/d8/2026-12-12_alike/COVER_NR.md`, `lean/Audit/D8Gate.lean`)
Built as ONE module on the Kaggle CPU Lean kernel `alibabawan/iitb-d8-lean` (Lean 4.36.0 + Mathlib v4.36.0, `lake build Audit.D8Gate` rc 0; the
WSL Mathlib cache was stalled at 38 %): **13 theorems, standard axioms only** (log `lean/axioms_2026-12-13_d8.log`), no sorry/admit/axiom/
native_decide. First build: two errors (`gated` needed `noncomputable`; implicit K in `tauHat_const`), proof-script only, no maths change.
Not yet part of a full `lake build Audit` run (import and Axioms lines added; next full build should confirm).

| Doc item | Lean theorem | Hypotheses added beyond the doc |
|---|---|---|
| NR1: R ≤ κ ⇒ NR run (every iterate) = baseline run; R > κ ⇒ = COVER run | `D8Gate.gated_closed`, `gated_open`, `gated_traj_closed` | none (decision taken once, as the doc states) |
| NR2: Σ_s (F_NR − F_B) = Σ_{open s} (F_C − F_B); weighted (expected) form; no open seed ⇒ 0 | `D8Gate.paired_cost`, `paired_cost_w`, `cost_zero_of_closed` | none |
| NR3: cost ≤ #open × max per-seed COVER cost | `D8Gate.cost_le_card` | per-seed cost ≤ g on the open seeds |
| NR4: plug-in decision = true decision when error < margin | `D8Gate.decision_open_margin`, `decision_closed_margin` | κ ≥ 0, μ̂² > 0 (doc states both) |
| NR5: identical half-means ⇒ τ̂² = 0; τ̂² bilinear (signal + cross terms) | `D8Gate.tauHat_const`, `cmean_add`, `tauHat_add` | K > 0. E[cross terms] = 0 is NOT in Lean: numerically checked (`nr_numeric_check.txt`) |
| NR6: same probe law, opposite gaps g1, g2 > 0 ⇒ max regret ≥ g1g2/(g1+g2) | `D8Gate.pretest_lower` | none (doc's p ∈ [0,1] not needed) |

## 2026-12-13 D10SecureClip: COVER-SA, the deployed COVER under secure aggregation (`research/d10/2026-12-12_privacy/COVER_SA.md`, `lean/Audit/D10SecureClip.lean`)
Built as ONE module on a Kaggle CPU Lean kernel (v4 = `pandeyysurabhi/iitb-d10-lean`; Lean 4.36.0 + Mathlib v4.36.0, `lake build Audit.D10SecureClip`
rc 0; WSL Mathlib cache stalled): **18 theorems, standard axioms only** (log `lean/axioms_2026-12-13_d10.log`), no sorry/admit/axiom/native_decide.
Builds v1-v3 failed on proof-script/API issues only (noncomputable defs, a shadowed name, `Matrix.transpose_sum` absent, a `rw` pattern); no
statement changed. Not yet part of a full `lake build Audit` run (import and Axioms lines added; next full build should confirm).

| Doc item | Lean theorem | Hypotheses added beyond the doc |
|---|---|---|
| SA1: count c(x) monotone, ≤ K, invariant under relabelling clients | `D10SecureClip.cnt_mono`, `cnt_le`, `cnt_perm`, `cnt_at_max` | none |
| SA2: j-th order statistic is determined by counts | `D10SecureClip.orderstat_count` | 1 ≤ j ≤ K (doc states it) |
| SA3: bisection keeps the bracket, width (hi−lo)/2^N, upper end within that of an order statistic; transcript permutation-invariant | `D10SecureClip.bis_bracket`, `bis_orderstat`, `bis_perm` | starting bracket c(lo) < j ≤ c(hi) (doc's step 2) |
| SA4: clip 1-Lipschitz in the cap; median error w ⇒ clipped report error ≤ κw; even-n median error ≤ w | `D10SecureClip.clip_lipschitz`, `secure_clip_error`, `median_avg_err` | κ ≥ 0 (added to doc) |
| SA5: range-finder passes from secure sums equal passes on the pooled gradient | `D10SecureClip.rf_range`, `rf_power`, `rf_project` | none. Subspace accuracy NOT in Lean: measured (overlap 0.988 on GPT-2) |
| SA6: message sizes 56,623,104 → 3,244,032 floats, ratio in (17, 18) | `D10SecureClip.sketch_full_size`, `rf_size`, `rf_ratio` | none |
| SA7: a secure sum over one reporter is that reporter's vector | `D10SecureClip.single_reporter` | none |
