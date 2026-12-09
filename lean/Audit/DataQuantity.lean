import Audit.Chorus
import Audit.Chorus2
import Audit.DriftMemory
import Audit.Extra
import Mathlib.Algebra.Order.Chebyshev
import Mathlib.Algebra.Order.BigOperators.Ring.Finset
import Mathlib.Tactic.LinearCombination
import Mathlib.Tactic.FieldSimp
import Mathlib.Tactic.Positivity
import Mathlib.Tactic.Linarith
import Mathlib.Tactic.NormNum

/-!
# `02_math/10_data_quantity.md` (COVER+DQ): Lean transcription of the algebraic core

Claims covered:
* Thm DQ1: the DQ target weights `w*_k = (π_kτ² + μ)/(τ² + v_k)` are exactly the CHORUS weights `Chorus.om`
  of `02_math/03` Thm 3.1 with `J = univ` (`wstar_eq_om`), so they sum to one, minimise the risk
  `E(w) = τ²Σ(w−π)² + Σw²v` with the exact expansion `E(w) − E(w*) = Σ(w−w*)²(τ²+v)` (`dq_excess`,
  `dq_optimal`, `dq_unique` (uniqueness), `dq_gain_pi`);
* Cor DQ1b: floor `π_kα_k ≤ w*_k` (`dq_floor`), domination ceiling (`dq_ceiling`, `dq_ceiling_simple`),
  monotonicity in v (`dq_mono` across clients, `dq_mono_own` in the client's own `v_k`), IID limit `τ² = 0` (`wstar_zero`, `iid_sum_one`, `iid_excess`, `iid_value`),
  the small-net number 1.7466… (`iid_ratio_smallnet`);
* Lemma DQ1a: the decomposition of the fixed-point error and its second moment (`excess_decomp`,
  `client_decomp`, `second_moment`), the per-client risk `τ²Σ(w−1_i)²+Σw²v` (`client_risk`) and its IID
  case `Σw²v` for every client i (`client_risk_iid`);
* DQ1d: the sample-noise de-biased τ̂² (`tau_pop_unbiased`, `tau_emp_inflated`);
* DQ1e: the effective target under DC with shrinkage `λ` (`eff_target`);
* DQ1 remark (manipulation): the harm bound `C²x ≤ A/κ` (`liar_harm`, `ceiling_mul_tau_le`);
* Lemma DQ2: the without-replacement variance identity (`wor_var_identity`), its value at a full epoch
  (`wor_full_epoch_zero`), nonnegativity (`wor_nonneg`) and `WOR ≤ WR` (`wor_le_wr`); the factorised form
  `Var_WR·(n − B a_eff)/(n−1)` (`wor_factorised`), `a_eff ≤ a` (`aeff_le`), `a_eff ≥ 1` for `c ≥ 0`
  (`aeff_ge_one`), the T1 path weights `c_j = (1−ηh)^{a−1−j}/a` (`cpath`): `0 < ηh ≤ 1 ⇒ c ≥ 0, 1 ≤ a_eff ≤ a,
  Var_WOR ≤ Var_WR` (`cpath_dq2`), and the exact counterexample for `ηh = 3/2` (`dq2_counterexample`;
  review 2026-11-25 §1.1: the doc's `a_eff ∈ [1,a]` and `WOR ≤ WR` are false for `1 < ηh < 2`).

Probabilistic content (random-effects expectations, the BLUP/Bayes floor DQ1c, the permutation covariance
of WOR batch means) is not formalised; expectations appear through their covariance algebra
(`second_moment`, `DriftMemory.tau_moment_diag`), which is exact by bilinearity.
Each theorem lists the hypotheses it adds beyond the doc.
-/

open Finset

namespace Audit.DataQuantity

/-! ## Thm DQ1: the DQ weights are the CHORUS weights on `J = univ` -/

section weights
variable {ι : Type*} [Fintype ι] [DecidableEq ι]

/-- `μ = (1 − Σ_j π_j α_j) / Σ_j (τ² + v_j)⁻¹` (doc Thm DQ1). -/
noncomputable def mu (π v : ι → ℝ) (t : ℝ) : ℝ :=
  (1 - ∑ j, π j * Chorus.lam v t j) / Chorus.Wsum univ v t

/-- `w*_k = (π_k τ² + μ)/(τ² + v_k)` (doc Thm DQ1). -/
noncomputable def wstar (π v : ι → ℝ) (t : ℝ) (k : ι) : ℝ := (π k * t + mu π v t) / (t + v k)

lemma Lam_univ (π v : ι → ℝ) (t : ℝ) (hπ1 : ∑ k, π k = 1) :
    Chorus.Lam univ π v t = 1 - ∑ j, π j * Chorus.lam v t j := by
  unfold Chorus.Lam
  simp only [compl_univ, sum_empty, add_zero, mul_sub, mul_one, sum_sub_distrib, hπ1]

/-- Doc Thm DQ1 = `03` Thm 3.1 with every client informative: `w*_k = ω_k`.
Added hypotheses: `Σπ = 1`, `v ≥ 0`, `τ² > 0`, at least one client. -/
theorem wstar_eq_om [Nonempty ι] {π v : ι → ℝ} {t : ℝ} (hπ1 : ∑ k, π k = 1) (hv : ∀ k, 0 ≤ v k)
    (ht : 0 < t) (k : ι) : wstar π v t k = Chorus.om univ π v t k := by
  have hW : 0 < Chorus.Wsum univ v t := Chorus.Wsum_pos (fun k _ => hv k) ht univ_nonempty
  have hvk := hv k
  simp only [Chorus.om, mem_univ, if_true]
  rw [Lam_univ π v t hπ1]
  unfold wstar mu
  have h1 : t + v k ≠ 0 := by positivity
  have h2 : v k + t ≠ 0 := by positivity
  unfold Chorus.lam Chorus.w
  field_simp
  ring

lemma wstar_fun [Nonempty ι] {π v : ι → ℝ} {t : ℝ} (hπ1 : ∑ k, π k = 1) (hv : ∀ k, 0 ≤ v k)
    (ht : 0 < t) : wstar π v t = Chorus.om univ π v t := funext (wstar_eq_om hπ1 hv ht)

/-- Doc Thm DQ1: `Σ w*_k = 1`. Added: `Σπ = 1`, `v ≥ 0`, `τ² > 0`, `ι` nonempty. -/
theorem dq_sum_one [Nonempty ι] {π v : ι → ℝ} {t : ℝ} (hπ1 : ∑ k, π k = 1) (hv : ∀ k, 0 ≤ v k)
    (ht : 0 < t) : ∑ k, wstar π v t k = 1 := by
  rw [wstar_fun hπ1 hv ht]
  exact Chorus.sum_om hπ1 (fun k _ => hv k) ht univ_nonempty

/-- Doc Thm DQ1 (exact expansion): for every `w` with `Σw = 1`,
`E(w) − E(w*) = Σ_k (w_k − w*_k)² (τ² + v_k)`, with `E(w) = τ²Σ(w−π)² + Σw²v` (`Chorus.risk univ`).
Added: `Σπ = 1`, `v ≥ 0`, `τ² > 0`. -/
theorem dq_excess [Nonempty ι] {π v : ι → ℝ} {t : ℝ} (hπ1 : ∑ k, π k = 1) (hv : ∀ k, 0 ≤ v k)
    (ht : 0 < t) (a : ι → ℝ) (ha1 : ∑ k, a k = 1) :
    Chorus.risk univ π v t a - Chorus.risk univ π v t (wstar π v t)
      = ∑ k, (a k - wstar π v t k) ^ 2 * (t + v k) := by
  rw [wstar_fun hπ1 hv ht]
  exact Chorus.excess_risk hπ1 (fun k _ => hv k) ht univ_nonempty a (fun k hk => absurd (mem_univ k) hk) ha1

/-- Doc Thm DQ1: `w*` minimises `E` over `Σw = 1`. -/
theorem dq_optimal [Nonempty ι] {π v : ι → ℝ} {t : ℝ} (hπ1 : ∑ k, π k = 1) (hv : ∀ k, 0 ≤ v k)
    (ht : 0 < t) (a : ι → ℝ) (ha1 : ∑ k, a k = 1) :
    Chorus.risk univ π v t (wstar π v t) ≤ Chorus.risk univ π v t a := by
  have h := dq_excess hπ1 hv ht a ha1
  have : 0 ≤ ∑ k, (a k - wstar π v t k) ^ 2 * (t + v k) :=
    sum_nonneg fun k _ => by have := hv k; positivity
  linarith

/-- Doc Thm DQ1, uniqueness ("minimised uniquely"): if `Σa = 1` attains the minimal risk `E(w*)` then `a = w*`.
Same added hypotheses as `dq_excess` (`Σπ = 1`, `v ≥ 0`, `τ² > 0`; `τ² + v_k > 0` is automatic). -/
theorem dq_unique [Nonempty ι] {π v : ι → ℝ} {t : ℝ} (hπ1 : ∑ k, π k = 1) (hv : ∀ k, 0 ≤ v k)
    (ht : 0 < t) (a : ι → ℝ) (ha1 : ∑ k, a k = 1)
    (hmin : Chorus.risk univ π v t a = Chorus.risk univ π v t (wstar π v t)) : a = wstar π v t := by
  have h := dq_excess hπ1 hv ht a ha1
  rw [hmin, sub_self] at h
  have hnn : ∀ k ∈ (univ : Finset ι), 0 ≤ (a k - wstar π v t k) ^ 2 * (t + v k) :=
    fun k _ => by have := hv k; positivity
  have h0 := (sum_eq_zero_iff_of_nonneg hnn).mp h.symm
  funext k
  have hk := h0 k (mem_univ k)
  have hpos : 0 < t + v k := by have := hv k; linarith
  have : (a k - wstar π v t k) ^ 2 = 0 := by
    rcases mul_eq_zero.mp hk with h1 | h1
    · exact h1
    · exact absurd h1 hpos.ne'
  have := pow_eq_zero_iff (two_ne_zero) |>.mp this
  linarith

/-- Doc Thm DQ1 (gain of DQ over the constitutional weights): `E(π) − E(w*) = Σ(π_k − w*_k)²(τ²+v_k)`. -/
theorem dq_gain_pi [Nonempty ι] {π v : ι → ℝ} {t : ℝ} (hπ1 : ∑ k, π k = 1) (hv : ∀ k, 0 ≤ v k)
    (ht : 0 < t) :
    Chorus.risk univ π v t π - Chorus.risk univ π v t (wstar π v t)
      = ∑ k, (π k - wstar π v t k) ^ 2 * (t + v k) := dq_excess hπ1 hv ht π hπ1

/-- Doc Cor DQ1b (iii), floor (R2): `π_k α_k ≤ w*_k`. Added: `π ≥ 0`, `Σπ = 1`, `v ≥ 0`, `τ² > 0`. -/
theorem dq_floor [Nonempty ι] {π v : ι → ℝ} {t : ℝ} (hπ0 : ∀ k, 0 ≤ π k) (hπ1 : ∑ k, π k = 1)
    (hv : ∀ k, 0 ≤ v k) (ht : 0 < t) (k : ι) : π k * Chorus.lam v t k ≤ wstar π v t k := by
  rw [wstar_eq_om hπ1 hv ht]
  exact Chorus.lower_bound hπ0 (fun k _ => hv k) ht univ_nonempty (mem_univ k)

/-- Doc Cor DQ1b (iv), the sharper (CHORUS) ceiling: `w*_k ≤ π_k + Λ₋ₖ/(1 + τ²W₋ₖ)`. -/
theorem dq_ceiling [Nonempty ι] {π v : ι → ℝ} {t : ℝ} (hπ0 : ∀ k, 0 ≤ π k) (hπ1 : ∑ k, π k = 1)
    (hv : ∀ k, 0 ≤ v k) (ht : 0 < t) (k : ι) :
    wstar π v t k ≤ π k + (Chorus.Lam univ π v t - π k * (1 - Chorus.lam v t k))
      / (1 + t * (Chorus.Wsum univ v t - Chorus.w v t k)) := by
  rw [wstar_eq_om hπ1 hv ht]
  exact Chorus.upper_bound hπ0 (fun k _ => hv k) ht univ_nonempty (mem_univ k)

lemma lam_le_one {v : ι → ℝ} {t : ℝ} (hv : ∀ k, 0 ≤ v k) (ht : 0 < t) (k : ι) : Chorus.lam v t k ≤ 1 := by
  unfold Chorus.lam
  have := hv k
  rw [div_le_one (by positivity)]
  linarith

/-- Doc Cor DQ1b (iv), domination ceiling as stated in 10: `w*_k − π_k ≤ Σ_{j≠k} π_j (1 − α_j)`, a bound
in which client k's own `v_k` (its data size) does not appear.
Added: `π ≥ 0`, `Σπ = 1`, `v ≥ 0`, `τ² > 0`. -/
theorem dq_ceiling_simple [Nonempty ι] {π v : ι → ℝ} {t : ℝ} (hπ0 : ∀ k, 0 ≤ π k) (hπ1 : ∑ k, π k = 1)
    (hv : ∀ k, 0 ≤ v k) (ht : 0 < t) (k : ι) :
    wstar π v t k - π k ≤ ∑ j ∈ univ.erase k, π j * (1 - Chorus.lam v t j) := by
  have hc := dq_ceiling hπ0 hπ1 hv ht k
  have hnum : Chorus.Lam univ π v t - π k * (1 - Chorus.lam v t k)
      = ∑ j ∈ univ.erase k, π j * (1 - Chorus.lam v t j) := by
    unfold Chorus.Lam
    simp only [compl_univ, sum_empty, add_zero]
    rw [← add_sum_erase univ _ (mem_univ k)]
    ring
  have hN : 0 ≤ ∑ j ∈ univ.erase k, π j * (1 - Chorus.lam v t j) :=
    sum_nonneg fun j _ => mul_nonneg (hπ0 j) (by linarith [lam_le_one hv ht j])
  have hWk : 0 ≤ Chorus.Wsum univ v t - Chorus.w v t k := by
    unfold Chorus.Wsum
    rw [← add_sum_erase univ _ (mem_univ k)]
    simp only [add_sub_cancel_left]
    exact sum_nonneg fun j _ => by unfold Chorus.w; have := hv j; positivity
  have hD : 1 ≤ 1 + t * (Chorus.Wsum univ v t - Chorus.w v t k) := by nlinarith
  rw [hnum] at hc
  have : (∑ j ∈ univ.erase k, π j * (1 - Chorus.lam v t j))
      / (1 + t * (Chorus.Wsum univ v t - Chorus.w v t k))
      ≤ ∑ j ∈ univ.erase k, π j * (1 - Chorus.lam v t j) :=
    div_le_self hN hD
  linarith

/-- Doc Cor DQ1b (v): for equal constitutional weights, more data (smaller `v`) never lowers the weight.
Added: `π ≥ 0`, `Σπ = 1`, `v ≥ 0`, `τ² > 0`, `π_j = π_k`. -/
theorem dq_mono [Nonempty ι] {π v : ι → ℝ} {t : ℝ} (hπ0 : ∀ k, 0 ≤ π k) (hπ1 : ∑ k, π k = 1)
    (hv : ∀ k, 0 ≤ v k) (ht : 0 < t) {j k : ι} (hπ : π j = π k) (hjk : v k ≤ v j) :
    wstar π v t j ≤ wstar π v t k := by
  have hmu : 0 ≤ mu π v t := by
    have hW : 0 < Chorus.Wsum univ v t := Chorus.Wsum_pos (fun k _ => hv k) ht univ_nonempty
    have hL := Chorus.Lam_nonneg (J := univ) hπ0 (fun k _ => hv k) ht (π := π)
    rw [Lam_univ π v t hπ1] at hL
    unfold mu; positivity
  unfold wstar
  rw [hπ]
  have hk := hv k
  apply div_le_div_of_nonneg_left (by have := hπ0 k; positivity) (by positivity)
  linarith

/-- Doc Cor DQ1b (v), own-`v_k` comparative statics: holding every other client's `v_j` (and `π`, `τ²`) fixed,
`w*_k` is non-increasing in client k's own variance `v_k` (`v_k = x` versus `v_k = y`, `0 ≤ x ≤ y`). Instance of
`Extra.antitone_in_vk` at `J = univ` via `wstar_eq_om`. Added: `π ≥ 0`, `Σπ = 1`, `v ≥ 0`, `τ² > 0`.
(The doc says "for uniform π"; uniformity is not needed: `π ≥ 0` suffices.) -/
theorem dq_mono_own [Nonempty ι] {π v : ι → ℝ} {t : ℝ} (hπ0 : ∀ k, 0 ≤ π k) (hπ1 : ∑ k, π k = 1)
    (hv : ∀ k, 0 ≤ v k) (ht : 0 < t) (k : ι) {x y : ℝ} (hx : 0 ≤ x) (hxy : x ≤ y) :
    wstar π (Function.update v k y) t k ≤ wstar π (Function.update v k x) t k := by
  have hvx : ∀ i, 0 ≤ Function.update v k x i := by
    intro i; by_cases h : i = k
    · subst h; simpa using hx
    · simpa [Function.update_of_ne h] using hv i
  have hvy : ∀ i, 0 ≤ Function.update v k y i := by
    intro i; by_cases h : i = k
    · subst h; simpa using le_trans hx hxy
    · simpa [Function.update_of_ne h] using hv i
  rw [wstar_eq_om hπ1 hvy ht, wstar_eq_om hπ1 hvx ht]
  exact Extra.antitone_in_vk hπ0 (fun i _ => hv i) ht univ_nonempty (mem_univ k) hx hxy

end weights

/-! ## IID limit (`τ² = 0`) -/

section iid
variable {K : ℕ}

/-- `w^iid_k = v_k⁻¹ / Σ_j v_j⁻¹` (doc Cor DQ1b (i)). -/
noncomputable def wiid (v : Fin K → ℝ) (k : Fin K) : ℝ := (1 / v k) / ∑ j, 1 / v j

/-- Doc Cor DQ1b (i): the DQ weights at `τ² = 0` are the inverse-variance weights. (No hypothesis needed:
at `τ² = 0` the formula is `μ/v_k` with `μ = 1/Σ v⁻¹`.) -/
theorem wstar_zero (π v : Fin K → ℝ) (k : Fin K) : wstar π v 0 k = wiid v k := by
  unfold wstar mu wiid Chorus.Wsum Chorus.w Chorus.lam
  simp only [zero_div, mul_zero, sum_const_zero, sub_zero, zero_add, add_zero, one_div]
  ring

theorem iid_sum_one [NeZero K] (v : Fin K → ℝ) (hv : ∀ k, 0 < v k) : ∑ k, wiid v k = 1 := by
  have hS : 0 < ∑ j, 1 / v j := sum_pos (fun j _ => by have := hv j; positivity) univ_nonempty
  unfold wiid
  rw [← sum_div, div_self hS.ne']

/-- Doc Cor DQ1b (i): for `Σa = 1`, `Σa²v − Σ(w^iid)²v = Σ(a − w^iid)² v`, so `w^iid` is optimal at `τ² = 0`. -/
theorem iid_excess [NeZero K] (v : Fin K → ℝ) (hv : ∀ k, 0 < v k) (a : Fin K → ℝ) (ha : ∑ k, a k = 1) :
    ∑ k, a k ^ 2 * v k - ∑ k, wiid v k ^ 2 * v k = ∑ k, (a k - wiid v k) ^ 2 * v k := by
  have hS : 0 < ∑ j, 1 / v j := sum_pos (fun j _ => by have := hv j; positivity) univ_nonempty
  set S := ∑ j, 1 / v j with hSdef
  have hwv : ∀ k, wiid v k * v k = 1 / S := by
    intro k; unfold wiid; rw [← hSdef]; have := hv k; field_simp
  have key : ∀ k, a k ^ 2 * v k - wiid v k ^ 2 * v k
      = (a k - wiid v k) ^ 2 * v k + 2 * (a k - wiid v k) * (1 / S) := by
    intro k; rw [← hwv k]; ring
  rw [← sum_sub_distrib, sum_congr rfl fun k _ => key k, sum_add_distrib, ← sum_mul, ← mul_sum,
    sum_sub_distrib, ha, iid_sum_one v hv]
  ring

/-- Doc Cor DQ1b (i): `E* = Σ (w^iid)² v = 1/Σ v⁻¹` (`= σ²/N` for equal σ). -/
theorem iid_value [NeZero K] (v : Fin K → ℝ) (hv : ∀ k, 0 < v k) :
    ∑ k, wiid v k ^ 2 * v k = 1 / ∑ j, 1 / v j := by
  have hS : 0 < ∑ j, 1 / v j := sum_pos (fun j _ => by have := hv j; positivity) univ_nonempty
  have : ∀ k, wiid v k ^ 2 * v k = (1 / v k) / (∑ j, 1 / v j) ^ 2 := by
    intro k; unfold wiid; have := hv k; field_simp
  rw [sum_congr rfl fun k _ => this k, ← sum_div]
  field_simp

/-- Doc Cor DQ1b (i), small-net number: `N Σ_k π_k²/n_k = 131/75 ≈ 1.747` for `n = (2000, 800, 600, 400, 200)`,
`π = 1/5`, `N = 4000` (ratio E(π)/E* in IID with equal σ). -/
theorem iid_ratio_smallnet :
    (4000 : ℝ) * ((1 / 25) * (1 / 2000 + 1 / 800 + 1 / 600 + 1 / 400 + 1 / 200)) = 131 / 75 := by
  norm_num

end iid

/-! ## Lemma DQ1a: error decomposition and second moment -/

section decomp
variable {K : ℕ}

/-- Doc Lemma DQ1a: `θ°(w) − θ* = Σ(w_k − π_k)o_k + Σ w_k e_k` (common part `c` cancels).
Fixed point `Σ w_k θ̂_k` with `θ̂_k = c + o_k + e_k`, target `Σπ_k θ_k`, `θ_k = c + o_k`. Added: `Σw = Σπ = 1`. -/
theorem excess_decomp (w π o e : Fin K → ℝ) (c : ℝ) (hw : ∑ k, w k = 1) (hπ : ∑ k, π k = 1) :
    ∑ k, w k * (c + o k + e k) - ∑ k, π k * (c + o k)
      = ∑ k, (w k - π k) * o k + ∑ k, w k * e k := by
  have h1 : ∑ k, w k * (c + o k + e k) = c * ∑ k, w k + ∑ k, w k * o k + ∑ k, w k * e k := by
    rw [mul_sum, ← sum_add_distrib, ← sum_add_distrib]; exact sum_congr rfl fun k _ => by ring
  have h2 : ∑ k, π k * (c + o k) = c * ∑ k, π k + ∑ k, π k * o k := by
    rw [mul_sum, ← sum_add_distrib]; exact sum_congr rfl fun k _ => by ring
  rw [h1, h2, hw, hπ]
  have : ∑ k, (w k - π k) * o k = ∑ k, w k * o k - ∑ k, π k * o k := by
    rw [← sum_sub_distrib]; exact sum_congr rfl fun k _ => by ring
  rw [this]; ring

/-- Doc (domination framing): the error against client `i`'s own population optimum,
`θ°(w) − θ_i = Σ_k (w_k − 1{k=i}) o_k + Σ w_k e_k`. Added: `Σw = 1`. -/
theorem client_decomp (w o e : Fin K → ℝ) (c : ℝ) (i : Fin K) (hw : ∑ k, w k = 1) :
    ∑ k, w k * (c + o k + e k) - (c + o i)
      = ∑ k, (w k - if k = i then 1 else 0) * o k + ∑ k, w k * e k := by
  have h := excess_decomp w (fun k => if k = i then 1 else 0) o e c hw (by simp)
  have h2 : ∑ k, (if k = i then (1 : ℝ) else 0) * (c + o k) = c + o i := by simp
  rw [h2] at h; exact h

/-- Doc Lemma DQ1a, second moment (covariance algebra of a finite law `p`): if `E[o_i o_j] = τ²δ_ij`,
`E[e_i e_j] = v_i δ_ij` and `E[o_i e_j] = 0`, then `E[(Σa_k o_k + Σb_k e_k)²] = τ²Σa² + Σb²v`.
Added: the moment hypotheses are stated for the finite law (expectation = `Σ_ω p_ω ·`). -/
theorem second_moment {Ω : ℕ} (p : Fin Ω → ℝ) (o e : Fin Ω → Fin K → ℝ) (a b v : Fin K → ℝ) (τ2 : ℝ)
    (hoo : ∀ i j, ∑ ω, p ω * (o ω i * o ω j) = if i = j then τ2 else 0)
    (hee : ∀ i j, ∑ ω, p ω * (e ω i * e ω j) = if i = j then v i else 0)
    (hoe : ∀ i j, ∑ ω, p ω * (o ω i * e ω j) = 0) :
    ∑ ω, p ω * (∑ k, a k * o ω k + ∑ k, b k * e ω k) ^ 2
      = τ2 * ∑ k, a k ^ 2 + ∑ k, b k ^ 2 * v k := by
  have expand : ∀ ω, p ω * (∑ k, a k * o ω k + ∑ k, b k * e ω k) ^ 2
      = ∑ i, ∑ j, a i * a j * (p ω * (o ω i * o ω j))
        + 2 * ∑ i, ∑ j, a i * b j * (p ω * (o ω i * e ω j))
        + ∑ i, ∑ j, b i * b j * (p ω * (e ω i * e ω j)) := by
    intro ω
    have e1 : (∑ k, a k * o ω k) * (∑ k, a k * o ω k)
        = ∑ i, ∑ j, a i * o ω i * (a j * o ω j) := Fintype.sum_mul_sum _ _
    have e2 : (∑ k, a k * o ω k) * (∑ k, b k * e ω k)
        = ∑ i, ∑ j, a i * o ω i * (b j * e ω j) := Fintype.sum_mul_sum _ _
    have e3 : (∑ k, b k * e ω k) * (∑ k, b k * e ω k)
        = ∑ i, ∑ j, b i * e ω i * (b j * e ω j) := Fintype.sum_mul_sum _ _
    have r1 : ∑ i, ∑ j, a i * a j * (p ω * (o ω i * o ω j))
        = p ω * ∑ i, ∑ j, a i * o ω i * (a j * o ω j) := by
      rw [mul_sum]; exact sum_congr rfl fun i _ => by rw [mul_sum]; exact sum_congr rfl fun j _ => by ring
    have r2 : ∑ i, ∑ j, a i * b j * (p ω * (o ω i * e ω j))
        = p ω * ∑ i, ∑ j, a i * o ω i * (b j * e ω j) := by
      rw [mul_sum]; exact sum_congr rfl fun i _ => by rw [mul_sum]; exact sum_congr rfl fun j _ => by ring
    have r3 : ∑ i, ∑ j, b i * b j * (p ω * (e ω i * e ω j))
        = p ω * ∑ i, ∑ j, b i * e ω i * (b j * e ω j) := by
      rw [mul_sum]; exact sum_congr rfl fun i _ => by rw [mul_sum]; exact sum_congr rfl fun j _ => by ring
    rw [r1, r2, r3, ← e1, ← e2, ← e3]; ring
  rw [sum_congr rfl fun ω _ => expand ω, sum_add_distrib, sum_add_distrib, ← mul_sum]
  have s1 : ∑ ω, ∑ i, ∑ j, a i * a j * (p ω * (o ω i * o ω j)) = τ2 * ∑ k, a k ^ 2 := by
    rw [sum_comm]
    have : ∀ i, ∑ ω, ∑ j, a i * a j * (p ω * (o ω i * o ω j)) = a i ^ 2 * τ2 := by
      intro i; rw [sum_comm]
      simp_rw [← mul_sum, hoo]
      simp [sq]
    rw [sum_congr rfl fun i _ => this i, mul_sum]; exact sum_congr rfl fun i _ => by ring
  have s2 : ∑ ω, ∑ i, ∑ j, a i * b j * (p ω * (o ω i * e ω j)) = 0 := by
    rw [sum_comm]
    refine sum_eq_zero fun i _ => ?_
    rw [sum_comm]
    simp_rw [← mul_sum, hoe]
    simp
  have s3 : ∑ ω, ∑ i, ∑ j, b i * b j * (p ω * (e ω i * e ω j)) = ∑ k, b k ^ 2 * v k := by
    rw [sum_comm]
    refine sum_congr rfl fun i _ => ?_
    rw [sum_comm]
    simp_rw [← mul_sum, hee]
    simp [sq]
  rw [s1, s2, s3]; ring

/-- Doc Lemma DQ1a + R4 (domination framing), the per-client risk. Let `θ̂_k = c + o_k + e_k` on a finite law `p`
with `E[o_i o_j] = τ²δ_ij`, `E[e_i e_j] = v_iδ_ij`, `E[o_i e_j] = 0`. Then client i's own second moment of the
error `θ°(w) − θ_i` (`θ_i = c + o_i`) is `R_i(w) = τ² Σ_k (w_k − 1{k=i})² + Σ_k w_k² v_k`
(`client_decomp` followed by `second_moment` with `a = w − 1_i`, `b = w`). Added: `Σw = 1`; moments for a
finite law. -/
theorem client_risk {Ω : ℕ} (p : Fin Ω → ℝ) (o e : Fin Ω → Fin K → ℝ) (c : Fin Ω → ℝ) (w v : Fin K → ℝ)
    (τ2 : ℝ) (i : Fin K) (hw : ∑ k, w k = 1)
    (hoo : ∀ i j, ∑ ω, p ω * (o ω i * o ω j) = if i = j then τ2 else 0)
    (hee : ∀ i j, ∑ ω, p ω * (e ω i * e ω j) = if i = j then v i else 0)
    (hoe : ∀ i j, ∑ ω, p ω * (o ω i * e ω j) = 0) :
    ∑ ω, p ω * (∑ k, w k * (c ω + o ω k + e ω k) - (c ω + o ω i)) ^ 2
      = τ2 * ∑ k, (w k - if k = i then 1 else 0) ^ 2 + ∑ k, w k ^ 2 * v k := by
  have h := second_moment p o e (fun k => w k - if k = i then 1 else 0) w v τ2 hoo hee hoe
  rw [← h]
  refine sum_congr rfl fun ω _ => ?_
  rw [client_decomp w (o ω) (e ω) (c ω) i hw]

/-- Doc R4, IID (`τ² = 0`): every client's population second moment equals the same `Σ_k w_k² v_k`; in particular
it does not depend on i, so one weight vector minimises every client's risk at once and extra weight on a
data-rich client costs no client anything. Instance of `client_risk` at `τ² = 0` (the `o`-moment hypothesis is
`E[o_i o_j] = 0`). Added: `Σw = 1`; moments for a finite law. -/
theorem client_risk_iid {Ω : ℕ} (p : Fin Ω → ℝ) (o e : Fin Ω → Fin K → ℝ) (c : Fin Ω → ℝ) (w v : Fin K → ℝ)
    (hw : ∑ k, w k = 1)
    (hoo : ∀ i j, ∑ ω, p ω * (o ω i * o ω j) = 0)
    (hee : ∀ i j, ∑ ω, p ω * (e ω i * e ω j) = if i = j then v i else 0)
    (hoe : ∀ i j, ∑ ω, p ω * (o ω i * e ω j) = 0) (i : Fin K) :
    ∑ ω, p ω * (∑ k, w k * (c ω + o ω k + e ω k) - (c ω + o ω i)) ^ 2 = ∑ k, w k ^ 2 * v k := by
  have h := client_risk p o e c w v 0 i hw (fun i j => by rw [hoo]; split_ifs <;> rfl) hee hoe
  rw [h]; ring

end decomp

/-! ## DQ1d: de-biased heterogeneity -/

/-- Doc DQ1d: with memory error `V_k` and persistent sample noise `v_k` around the population offsets,
`τ̂²_pop = [Q − Σp(1−p)(V+v)]/(1−Σp²)` is unbiased for the population heterogeneity τ². (Instance of
`09`'s `tau_unbiased` with `V ↦ V + v`.) Added: `Σp = 1`, `1 − Σp² ≠ 0`. -/
theorem tau_pop_unbiased {K : ℕ} (p : Fin K → ℝ) (hp : ∑ k, p k = 1) (hden : 1 - ∑ k, p k ^ 2 ≠ 0)
    (τ2 : ℝ) (V v : Fin K → ℝ) :
    (DriftMemory.Qexp p (fun i j => if i = j then τ2 + (V i + v i) else 0)
        - ∑ k, p k * (1 - p k) * (V k + v k)) / (1 - ∑ k, p k ^ 2) = τ2 :=
  DriftMemory.tau_unbiased p hp hden τ2 (fun k => V k + v k)

/-- Doc DQ1d: the estimator of `09` (subtracting only `V`) is inflated by the sample noise:
it has mean `τ² + Σp(1−p)v/(1−Σp²)`. Added: `Σp = 1`, `1 − Σp² ≠ 0`. -/
theorem tau_emp_inflated {K : ℕ} (p : Fin K → ℝ) (hp : ∑ k, p k = 1) (hden : 1 - ∑ k, p k ^ 2 ≠ 0)
    (τ2 : ℝ) (V v : Fin K → ℝ) :
    (DriftMemory.Qexp p (fun i j => if i = j then τ2 + (V i + v i) else 0)
        - ∑ k, p k * (1 - p k) * V k) / (1 - ∑ k, p k ^ 2)
      = τ2 + (∑ k, p k * (1 - p k) * v k) / (1 - ∑ k, p k ^ 2) := by
  rw [DriftMemory.tau_moment_diag p hp τ2 (fun k => V k + v k)]
  have : ∑ k, p k * (1 - p k) * (V k + v k) = ∑ k, p k * (1 - p k) * V k + ∑ k, p k * (1 - p k) * v k := by
    rw [← sum_add_distrib]; exact sum_congr rfl fun k _ => by ring
  rw [this]
  field_simp
  ring

/-! ## DQ1e: effective target under DC with a common shrinkage `λ` -/

/-- Doc DQ1e: per curvature direction `h ≠ 0`, with aggregation (tilt) weights `ν` and gauge weights `w`
(both summing to one), the mean fixed point of the corrected local gradients
`h(θ − θ̂_k) − λ h(θ_w − θ̂_k)`, `θ_w = Σ w_j θ̂_j`, is `θ = (1−λ)Σν_kθ̂_k + λΣw_jθ̂_j`.
Added: `h ≠ 0`, `Σν = 1`. (`Σw = 1` is not used: the identity holds for any gauge weights `w`; the doc's
normalisation of `w` is only needed for `θ_w` to be a weighted mean.) -/
theorem eff_target {K : ℕ} (ν w th : Fin K → ℝ) (h l θ : ℝ) (hh : h ≠ 0) (hν : ∑ k, ν k = 1) :
    ∑ k, ν k * (h * (θ - th k) - l * h * (∑ j, w j * th j - th k)) = 0 ↔
      θ = (1 - l) * ∑ k, ν k * th k + l * ∑ j, w j * th j := by
  set A := ∑ j, w j * th j
  have hs : ∑ k, ν k * (h * (θ - th k) - l * h * (A - th k))
      = h * (θ - ((1 - l) * ∑ k, ν k * th k + l * A)) := by
    have : ∀ k, ν k * (h * (θ - th k) - l * h * (A - th k))
        = ν k * (h * (θ - l * A)) - h * (1 - l) * (ν k * th k) := by intro k; ring
    rw [sum_congr rfl fun k _ => this k, sum_sub_distrib, ← sum_mul, ← mul_sum, hν]
    ring
  rw [hs]
  constructor
  · intro h0
    have := (mul_eq_zero.mp h0).resolve_left hh
    linarith
  · intro h0; rw [h0]; ring

/-! ## DQ1 remark: manipulation of the reported n_k -/

/-- Doc (manipulation bound), deterministic core: if a client's extra weight `C` satisfies `0 ≤ C ≤ 1` and the
ceiling `C·τ² ≤ A` (`A = Σ_{j≠k} π_j v_j`), and its offset `x = d²` raises the estimated heterogeneity to
`τ² ≥ κx`, then the harm `C²x ≤ A/κ`, whatever n_k it reports and whatever its offset. -/
theorem liar_harm {C A κ x τ2 : ℝ} (hC0 : 0 ≤ C) (hC1 : C ≤ 1) (hCA : C * τ2 ≤ A) (hκ : 0 < κ)
    (hx : 0 ≤ x) (hτ : κ * x ≤ τ2) : C ^ 2 * x ≤ A / κ := by
  have h1 : C * x ≤ A / κ := by
    rw [le_div_iff₀ hκ]
    nlinarith [mul_le_mul_of_nonneg_left hτ hC0]
  have h2 : C ^ 2 * x ≤ C * x := by nlinarith [mul_nonneg hC0 hx]
  linarith

/-- Doc (manipulation bound), the ceiling input: `τ² · Σ_{j∈s} π_j (1 − α_j) ≤ Σ_{j∈s} π_j v_j`.
Added: `τ² > 0`, `v ≥ 0`, `π ≥ 0`. -/
theorem ceiling_mul_tau_le {ι : Type*} [Fintype ι] (s : Finset ι) {π v : ι → ℝ} {t : ℝ}
    (hπ0 : ∀ k, 0 ≤ π k) (hv : ∀ k, 0 ≤ v k) (ht : 0 < t) :
    t * ∑ j ∈ s, π j * (1 - Chorus.lam v t j) ≤ ∑ j ∈ s, π j * v j := by
  rw [mul_sum]
  refine sum_le_sum fun j _ => ?_
  have hvj := hv j
  have hπj := hπ0 j
  have e : t * (π j * (1 - Chorus.lam v t j)) = π j * (v j * (t / (t + v j))) := by
    unfold Chorus.lam
    have : t + v j ≠ 0 := by positivity
    field_simp; ring
  rw [e]
  have : t / (t + v j) ≤ 1 := by rw [div_le_one (by positivity)]; linarith
  have : v j * (t / (t + v j)) ≤ v j := by nlinarith [div_nonneg ht.le (by positivity : (0:ℝ) ≤ t + v j)]
  nlinarith

/-! ## Lemma DQ2: without-replacement report noise -/

section wor
variable {a : ℕ}

/-- Covariance of the batch means of the centred sample under without-replacement sampling:
`Var ξ̄_j = (s/B)(n−B)/(n−1)`, `Cov(ξ̄_j, ξ̄_l) = −s/(n−1)` (s = finite-population variance). -/
noncomputable def Cwor (n B s : ℝ) (i j : Fin a) : ℝ :=
  if i = j then s * (n - B) / (B * (n - 1)) else -(s / (n - 1))

/-- Doc Lemma DQ2: `Var Σc_jξ̄_j = s/(n−1)·[(n/B)Σc² − (Σc)²]`. Added: `n ≠ 1`, `B ≠ 0`. -/
theorem wor_var_identity (n B s : ℝ) (hn : n - 1 ≠ 0) (hB : B ≠ 0) (c : Fin a → ℝ) :
    ∑ i, ∑ j, c i * c j * Cwor n B s i j = s / (n - 1) * ((n / B) * ∑ i, c i ^ 2 - (∑ i, c i) ^ 2) := by
  have hC : ∀ i j : Fin a, Cwor n B s i j
      = -(s / (n - 1)) + (if i = j then s * n / (B * (n - 1)) else 0) := by
    intro i j; unfold Cwor
    split_ifs
    · field_simp; ring
    · ring
  simp_rw [hC, mul_add]
  rw [sum_comm]
  simp_rw [sum_add_distrib]
  have d : ∀ j : Fin a, ∑ i, c i * c j * (if i = j then s * n / (B * (n - 1)) else 0)
      = c j ^ 2 * (s * n / (B * (n - 1))) := by
    intro j; simp [sq]
  simp_rw [d]
  have o : ∑ j : Fin a, ∑ i, c i * c j * -(s / (n - 1)) = -(s / (n - 1)) * (∑ i, c i) ^ 2 := by
    rw [sq, Fintype.sum_mul_sum, sum_comm, mul_sum]
    exact sum_congr rfl fun i _ => by rw [mul_sum]; exact sum_congr rfl fun j _ => by ring
  rw [o, ← sum_mul]
  field_simp
  ring

/-- Doc Lemma DQ2: a client whose round is exactly one epoch (`a·B = n`, equal path weights `c = 1/a`)
reports with zero sampling noise. Added: `a > 0`, `B ≠ 0`, `n ≠ 1`. -/
theorem wor_full_epoch_zero (n B s : ℝ) (hn : n - 1 ≠ 0) (hB : B ≠ 0) (ha : 0 < a)
    (hep : (a : ℝ) * B = n) :
    ∑ i, ∑ j, (fun _ : Fin a => 1 / (a : ℝ)) i * (fun _ : Fin a => 1 / (a : ℝ)) j * Cwor n B s i j = 0 := by
  rw [wor_var_identity n B s hn hB]
  simp only [sum_const, card_univ, Fintype.card_fin, nsmul_eq_mul]
  have ha' : (a : ℝ) ≠ 0 := by exact_mod_cast ha.ne'
  rw [← hep]
  field_simp
  ring

/-- Doc Lemma DQ2: the WOR variance is nonnegative when the round fits in one epoch (`a·B ≤ n`).
Added: `B > 0`, `n > 1`, `s ≥ 0`, `aB ≤ n`. -/
theorem wor_nonneg (n B s : ℝ) (hn : 1 < n) (hB : 0 < B) (hs : 0 ≤ s) (hab : (a : ℝ) * B ≤ n)
    (c : Fin a → ℝ) : 0 ≤ s / (n - 1) * ((n / B) * ∑ i, c i ^ 2 - (∑ i, c i) ^ 2) := by
  have hcs : (∑ i, c i) ^ 2 ≤ (a : ℝ) * ∑ i, c i ^ 2 := by
    have := sq_sum_le_card_mul_sum_sq (s := (univ : Finset (Fin a))) (f := c)
    simpa using this
  have hq : 0 ≤ ∑ i, c i ^ 2 := sum_nonneg fun i _ => sq_nonneg _
  have hnb : (a : ℝ) ≤ n / B := by rw [le_div_iff₀ hB]; linarith
  have : 0 ≤ (n / B) * ∑ i, c i ^ 2 - (∑ i, c i) ^ 2 := by nlinarith
  have : 0 < n - 1 := by linarith
  positivity

/-- Doc Lemma DQ2: `Var_WOR ≤ Var_WR = (s/B)Σc²` for nonnegative path weights.
Added: `c ≥ 0`, `B ≥ 1`, `n > 1`, `s ≥ 0`. -/
theorem wor_le_wr (n B s : ℝ) (hn : 1 < n) (hB : 1 ≤ B) (hs : 0 ≤ s) (c : Fin a → ℝ)
    (hc : ∀ i, 0 ≤ c i) :
    s / (n - 1) * ((n / B) * ∑ i, c i ^ 2 - (∑ i, c i) ^ 2) ≤ s / B * ∑ i, c i ^ 2 := by
  have hsq : ∑ i, c i ^ 2 ≤ (∑ i, c i) ^ 2 := sum_sq_le_sq_sum_of_nonneg fun i _ => hc i
  have hq : 0 ≤ ∑ i, c i ^ 2 := sum_nonneg fun i _ => sq_nonneg _
  have hn1 : 0 < n - 1 := by linarith
  have hB0 : 0 < B := by linarith
  set Q := ∑ i, c i ^ 2
  set P := (∑ i, c i) ^ 2
  have hQB : Q / B ≤ P := by
    rw [div_le_iff₀ hB0]; nlinarith
  have key : (n / B) * Q - P ≤ (n - 1) * (Q / B) := by
    have : (n / B) * Q = n * (Q / B) := by ring
    rw [this]; nlinarith
  have := mul_le_mul_of_nonneg_left key hs
  rw [div_mul_eq_mul_div, div_le_iff₀ hn1]
  calc s * ((n / B) * Q - P) ≤ s * ((n - 1) * (Q / B)) := this
    _ = s / B * Q * (n - 1) := by ring

/-- Effective number of independent batches `a_eff = (Σc)²/Σc²` (doc Lemma DQ2). -/
noncomputable def aeff (c : Fin a → ℝ) : ℝ := (∑ i, c i) ^ 2 / ∑ i, c i ^ 2

/-- Doc Lemma DQ2, factorised form: `Var_WOR = Var_WR · (n − B·a_eff)/(n − 1)` with `Var_WR = (s/B)Σc²`.
Added: `n ≠ 1`, `B ≠ 0`, `Σc² ≠ 0`. -/
theorem wor_factorised (n B s : ℝ) (hn : n - 1 ≠ 0) (hB : B ≠ 0) (c : Fin a → ℝ)
    (hQ : ∑ i, c i ^ 2 ≠ 0) :
    s / (n - 1) * ((n / B) * ∑ i, c i ^ 2 - (∑ i, c i) ^ 2)
      = (s / B * ∑ i, c i ^ 2) * ((n - B * aeff c) / (n - 1)) := by
  unfold aeff
  field_simp

/-- Doc Lemma DQ2: `a_eff ≤ a` (Cauchy–Schwarz), for every `c` (any sign) with `Σc² > 0`. -/
theorem aeff_le (c : Fin a → ℝ) (hQ : 0 < ∑ i, c i ^ 2) : aeff c ≤ a := by
  have hcs : (∑ i, c i) ^ 2 ≤ (a : ℝ) * ∑ i, c i ^ 2 := by
    have := sq_sum_le_card_mul_sum_sq (s := (univ : Finset (Fin a))) (f := c)
    simpa using this
  unfold aeff
  rw [div_le_iff₀ hQ]; exact hcs

/-- Doc Lemma DQ2: `a_eff ≥ 1` for nonnegative `c` with `Σc² > 0`. -/
theorem aeff_ge_one (c : Fin a → ℝ) (hc : ∀ i, 0 ≤ c i) (hQ : 0 < ∑ i, c i ^ 2) : 1 ≤ aeff c := by
  have hsq : ∑ i, c i ^ 2 ≤ (∑ i, c i) ^ 2 := sum_sq_le_sq_sum_of_nonneg fun i _ => hc i
  unfold aeff
  rw [le_div_iff₀ hQ]; linarith

/-- The T1 path weights `c_j = (1 − ηh)^{a−1−j}/a`, with `x = ηh` (doc Lemma DQ2). -/
noncomputable def cpath (x : ℝ) (a : ℕ) (j : Fin a) : ℝ := (1 - x) ^ (a - 1 - (j : ℕ)) / a

lemma cpath_nonneg {x : ℝ} (hx : x ≤ 1) (j : Fin a) : 0 ≤ cpath x a j := by
  unfold cpath; have : 0 ≤ 1 - x := by linarith
  positivity

lemma cpath_sq_pos (x : ℝ) (ha : 0 < a) : 0 < ∑ i, cpath x a i ^ 2 := by
  have hlast : cpath x a ⟨a - 1, by omega⟩ = 1 / (a : ℝ) := by
    unfold cpath; simp
  have h1 : cpath x a ⟨a - 1, by omega⟩ ^ 2 ≤ ∑ i, cpath x a i ^ 2 :=
    single_le_sum (f := fun i => cpath x a i ^ 2) (fun i _ => sq_nonneg _) (mem_univ _)
  have h2 : 0 < cpath x a ⟨a - 1, by omega⟩ ^ 2 := by
    rw [hlast]; have : (0 : ℝ) < a := by exact_mod_cast ha
    positivity
  linarith

/-- Doc Lemma DQ2 (corrected setting `0 < ηh ≤ 1`): for the T1 path weights `c_j = (1−ηh)^{a−1−j}/a`,
`c ≥ 0`, `1 ≤ a_eff ≤ a`, and `Var_WOR ≤ Var_WR`. Added: `0 < ηh ≤ 1` (the doc's `0 < ηh < 2` is too wide,
see `dq2_counterexample`), `a > 0`, `B ≥ 1`, `n > 1`, `s ≥ 0`. -/
theorem cpath_dq2 (x : ℝ) (hx : x ≤ 1) (ha : 0 < a) (n B s : ℝ) (hn : 1 < n) (hB : 1 ≤ B) (hs : 0 ≤ s) :
    (∀ j, 0 ≤ cpath x a j) ∧ 1 ≤ aeff (cpath x a) ∧ aeff (cpath x a) ≤ a ∧
      s / (n - 1) * ((n / B) * ∑ i, cpath x a i ^ 2 - (∑ i, cpath x a i) ^ 2)
        ≤ s / B * ∑ i, cpath x a i ^ 2 :=
  ⟨cpath_nonneg hx, aeff_ge_one _ (cpath_nonneg hx) (cpath_sq_pos x ha), aeff_le _ (cpath_sq_pos x ha),
    wor_le_wr n B s hn hB hs _ (cpath_nonneg hx)⟩

/-- Doc Lemma DQ2, exact counterexample for `1 < ηh < 2`: `a = 2`, `B = 1`, `n = 6`, `s = 1`, `ηh = 3/2` gives
`c = (−1/4, 1/2)`, `a_eff = 1/5 < 1`, `Var_WOR = 29/80 > 5/16 = Var_WR` (computed from the covariance matrix
`Cwor` itself). So `a_eff ∈ [1,a]` and `Var_WOR ≤ Var_WR` need `ηh ≤ 1`. -/
theorem dq2_counterexample :
    (∀ i : Fin 2, cpath (3 / 2) 2 i = if i = 0 then -1 / 4 else 1 / 2) ∧
    aeff (cpath (3 / 2) 2) = 1 / 5 ∧
    ∑ i, ∑ j, cpath (3 / 2) 2 i * cpath (3 / 2) 2 j * Cwor 6 1 1 i j = 29 / 80 ∧
    (1 : ℝ) / 1 * ∑ i, cpath (3 / 2) 2 i ^ 2 = 5 / 16 ∧
    (1 : ℝ) / 1 * ∑ i, cpath (3 / 2) 2 i ^ 2 < ∑ i, ∑ j, cpath (3 / 2) 2 i * cpath (3 / 2) 2 j * Cwor 6 1 1 i j := by
  have c0 : cpath (3 / 2) 2 0 = -1 / 4 := by unfold cpath; norm_num
  have c1 : cpath (3 / 2) 2 1 = 1 / 2 := by unfold cpath; norm_num
  have hQ : ∑ i, cpath (3 / 2 : ℝ) 2 i ^ 2 = 5 / 16 := by
    simp only [Fin.sum_univ_two, c0, c1]; norm_num
  have hP : ∑ i, cpath (3 / 2 : ℝ) 2 i = 1 / 4 := by
    simp only [Fin.sum_univ_two, c0, c1]; norm_num
  have hV : ∑ i, ∑ j, cpath (3 / 2) 2 i * cpath (3 / 2) 2 j * Cwor 6 1 1 i j = 29 / 80 := by
    rw [wor_var_identity 6 1 1 (by norm_num) (by norm_num), hQ, hP]; norm_num
  refine ⟨?_, ?_, hV, ?_, ?_⟩
  · intro i; fin_cases i
    · simpa using c0
    · simpa using c1
  · unfold aeff; rw [hQ, hP]; norm_num
  · rw [hQ]; norm_num
  · rw [hV, hQ]; norm_num

end wor

end Audit.DataQuantity
