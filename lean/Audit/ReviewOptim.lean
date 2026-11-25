import Audit.Optim
import Audit.Optim2
import Audit.Misc

/-!
# Review-pass additions for `swarm/optim/theory.md` (O2, O2b, O5b, O6, O9), `07` Prop 7.5 and `04` Thm 5
(items from `lean/REVIEW_2026-11-25.md` §1.2, §3.9–3.11, §3.13).
-/

open Finset

namespace Audit.ReviewOptim

open Audit.Optim

/-! ## A11: the saturation cap for `x ∈ (1,2)` fails exactly for odd `a` -/

lemma abs_u_pow_lt (a : ℕ) (ha : 0 < a) {x : ℝ} (hx : 0 < x) (hx2 : x < 2) : |(1 - x) ^ a| < 1 := by
  have hu : |1 - x| < 1 := by rw [abs_lt]; constructor <;> linarith
  rw [abs_pow]; exact pow_lt_one₀ (abs_nonneg _) hu ha.ne'

/-- `n_eff − (2−x)/x = −2(2−x)u^a/(x(1+u^a))` (x ∈ (0,2), a ≥ 1). -/
theorem neff_sub_cap (a : ℕ) (ha : 0 < a) {x : ℝ} (hx : 0 < x) (hx2 : x < 2) :
    neff a x - (2 - x) / x = -(2 * (2 - x) * (1 - x) ^ a) / (x * (1 + (1 - x) ^ a)) := by
  have hv := abs_u_pow_lt a ha hx hx2
  have h1 : 0 < 1 + (1 - x) ^ a := by have := (abs_lt.mp hv).1; linarith
  rw [neff_closed a ha hx hx2]
  field_simp
  ring

/-- **A11 (doc fix).** For `x ∈ (1,2)`, `a ≥ 1`: the cap `n_eff ≤ (2−x)/x` fails iff `a` is odd. -/
theorem cap_fails_iff_odd (a : ℕ) (ha : 0 < a) {x : ℝ} (hx1 : 1 < x) (hx2 : x < 2) :
    (2 - x) / x < neff a x ↔ Odd a := by
  have hx : 0 < x := by linarith
  have hv := abs_u_pow_lt a ha hx hx2
  have h1 : 0 < 1 + (1 - x) ^ a := by have := (abs_lt.mp hv).1; linarith
  have hd : 0 < x * (1 + (1 - x) ^ a) := mul_pos hx h1
  have hc : 0 < 2 * (2 - x) := by linarith
  have key : (2 - x) / x < neff a x ↔ (1 - x) ^ a < 0 := by
    rw [← sub_pos, neff_sub_cap a ha hx hx2, div_pos_iff_of_pos_right hd, neg_pos]
    constructor
    · intro h; by_contra hn; push Not at hn; nlinarith [mul_nonneg hc.le hn]
    · intro h; nlinarith [mul_pos hc (neg_pos.mpr h)]
  rw [key]
  constructor
  · intro h
    by_contra hn
    rw [Nat.not_odd_iff_even] at hn
    have := (hn.pow_nonneg (1 - x))
    linarith
  · intro h
    exact (h.pow_neg_iff).mpr (by linarith)

/-- Even `a`: the cap holds (strictly) for `x ∈ (1,2)`. -/
theorem cap_holds_of_even (a : ℕ) (ha : 0 < a) (he : Even a) {x : ℝ} (hx1 : 1 < x) (hx2 : x < 2) :
    neff a x < (2 - x) / x := by
  have hx : 0 < x := by linarith
  have hv := abs_u_pow_lt a ha hx hx2
  have h1 : 0 < 1 + (1 - x) ^ a := by have := (abs_lt.mp hv).1; linarith
  have hd : 0 < x * (1 + (1 - x) ^ a) := mul_pos hx h1
  have hpos : 0 < (1 - x) ^ a := he.pow_pos (by linarith)
  rw [← sub_neg, neff_sub_cap a ha hx hx2]
  apply div_neg_of_neg_of_pos _ hd
  have : 0 < 2 * (2 - x) * (1 - x) ^ a := mul_pos (by linarith) hpos
  linarith

/-- Odd `a`: the cap fails (restatement). -/
theorem cap_fails_of_odd (a : ℕ) (ha : 0 < a) (ho : Odd a) {x : ℝ} (hx1 : 1 < x) (hx2 : x < 2) :
    (2 - x) / x < neff a x := (cap_fails_iff_odd a ha hx1 hx2).mpr ho

/-! ## O2(a),(b): `n_eff(1,x) = 1`; `n_eff ≤ a` with equality iff `a = 1` -/

theorem neff_one (x : ℝ) : neff 1 x = 1 := by
  unfold neff S Q; simp

lemma S_one_add (a : ℕ) (x : ℝ) : S (a + 1) x = S a x + (1 - x) ^ a := by
  unfold S; rw [Finset.sum_range_succ]

lemma Q_one_add (a : ℕ) (x : ℝ) : Q (a + 1) x = Q a x + ((1 - x) ^ a) ^ 2 := by
  unfold Q; rw [Finset.sum_range_succ, ← pow_mul, mul_comm a 2]

lemma Q_pos (a : ℕ) (x : ℝ) (ha : 0 < a) : 0 < Q a x := by
  unfold Q
  apply Finset.sum_pos'
  · intro i _; rw [pow_mul]; positivity
  · exact ⟨0, Finset.mem_range.mpr ha, by simp⟩

/-- Lagrange-type increment: `(a+1)Q_{a+1} − S_{a+1}² = (aQ_a − S_a²) + Σ_{i<a}(u^i − u^a)²`. -/
lemma defect_succ (a : ℕ) (x : ℝ) :
    ((a + 1 : ℕ) : ℝ) * Q (a + 1) x - S (a + 1) x ^ 2
      = (a * Q a x - S a x ^ 2) + ∑ i ∈ range a, ((1 - x) ^ i - (1 - x) ^ a) ^ 2 := by
  have e : ∑ i ∈ range a, ((1 - x) ^ i - (1 - x) ^ a) ^ 2
      = Q a x - 2 * (1 - x) ^ a * S a x + a * ((1 - x) ^ a) ^ 2 := by
    have : ∀ i, ((1 - x) ^ i - (1 - x) ^ a) ^ 2
        = ((1 - x) ^ (2 * i)) - 2 * (1 - x) ^ a * (1 - x) ^ i + ((1 - x) ^ a) ^ 2 := fun i => by
      rw [sub_sq, ← pow_mul, mul_comm i 2]; ring
    simp only [this, Finset.sum_add_distrib, Finset.sum_sub_distrib, ← Finset.mul_sum,
      Finset.sum_const, Finset.card_range, nsmul_eq_mul]
    rfl
  rw [e, S_one_add, Q_one_add]
  push_cast
  ring

/-- `a Q_a − S_a² ≥ 0` and it is `> 0` for `a ≥ 2`, `x ∈ (0,2)`. -/
lemma defect_pos (a : ℕ) (ha : 2 ≤ a) {x : ℝ} (hx : 0 < x) (_hx2 : x < 2) :
    0 < (a : ℝ) * Q a x - S a x ^ 2 := by
  induction a, ha using Nat.le_induction with
  | base =>
    have : ((2 : ℕ) : ℝ) * Q 2 x - S 2 x ^ 2 = x ^ 2 := by
      unfold Q S; norm_num [Finset.sum_range_succ]; ring
    rw [this]; positivity
  | succ n hn ih =>
    rw [defect_succ]
    have hs : 0 ≤ ∑ i ∈ range n, ((1 - x) ^ i - (1 - x) ^ n) ^ 2 :=
      Finset.sum_nonneg (fun i _ => sq_nonneg _)
    linarith

/-- **O2(b), equality case.** For `x ∈ (0,2)`, `a ≥ 1`: `n_eff(a,x) = a ↔ a = 1`. -/
theorem neff_eq_iff (a : ℕ) (ha : 0 < a) {x : ℝ} (hx : 0 < x) (hx2 : x < 2) :
    neff a x = a ↔ a = 1 := by
  constructor
  · intro h
    by_contra hne
    have h2 : 2 ≤ a := by omega
    have := defect_pos a h2 hx hx2
    have hQ := Q_pos a x ha
    unfold neff at h
    rw [div_eq_iff hQ.ne'] at h
    nlinarith
  · rintro rfl; simp [neff_one]

/-- **O2(b), strict form.** `a ≥ 2` ⇒ `n_eff < a` (x ∈ (0,2)). -/
theorem neff_lt (a : ℕ) (ha : 2 ≤ a) {x : ℝ} (hx : 0 < x) (hx2 : x < 2) : neff a x < a := by
  have hle := neff_le a x (by omega)
  refine lt_of_le_of_ne hle (fun h => ?_)
  have := (neff_eq_iff a (by omega) hx hx2).mp h
  omega

/-! ## O5b: `κ(t0,t) = 1 ↔ t = t0` (i.e. `W = 1`) -/

open Audit.Optim2 in
theorem kappa_eq_one_iff (t0 : ℕ) (ht0 : 1 ≤ t0) (t : ℕ) (ht : t0 ≤ t) :
    (t : ℝ) / ((t : ℝ) - t0 + 1) ^ 2 * ∑ m ∈ Icc t0 t, (2 * ((m : ℝ) - t0) + 1) / m = 1 ↔ t = t0 := by
  constructor
  · intro h
    by_contra hne
    have hlt : t0 < t := lt_of_le_of_ne ht (Ne.symm hne)
    have htpos : (0 : ℝ) < t := by have : 1 ≤ t := le_trans ht0 ht; exact_mod_cast this
    have hW : 0 < ((t : ℝ) - t0 + 1) ^ 2 := by
      have : (t0 : ℝ) ≤ t := by exact_mod_cast ht
      positivity
    have h1 : ∑ m ∈ Icc t0 t, (2 * ((m : ℝ) - t0) + 1) / t
        < ∑ m ∈ Icc t0 t, (2 * ((m : ℝ) - t0) + 1) / m := by
      apply Finset.sum_lt_sum
      · intro m hm
        have hm' := Finset.mem_Icc.mp hm
        have hmpos : (0 : ℝ) < m := by have : 1 ≤ m := le_trans ht0 hm'.1; exact_mod_cast this
        have hnum : 0 ≤ 2 * ((m : ℝ) - t0) + 1 := by
          have : (t0 : ℝ) ≤ m := by exact_mod_cast hm'.1
          linarith
        have : (m : ℝ) ≤ t := by exact_mod_cast hm'.2
        exact div_le_div_of_nonneg_left hnum hmpos this
      · refine ⟨t0, Finset.mem_Icc.mpr ⟨le_rfl, ht⟩, ?_⟩
        have hm0 : (0 : ℝ) < t0 := by exact_mod_cast ht0
        have hlt' : (t0 : ℝ) < t := by exact_mod_cast hlt
        simp only [sub_self, mul_zero, zero_add]
        exact one_div_lt_one_div_of_lt hm0 hlt'
    have h2 : ∑ m ∈ Icc t0 t, (2 * ((m : ℝ) - t0) + 1) / t = ((t : ℝ) - t0 + 1) ^ 2 / t := by
      simp only [div_eq_mul_inv]
      rw [← Finset.sum_mul, odd_sum t0 t ht]
    rw [h2] at h1
    have hWne : ((t : ℝ) - t0 + 1) ≠ 0 := by
      have : (t0 : ℝ) ≤ t := by exact_mod_cast ht
      linarith
    have : (1 : ℝ) < (t : ℝ) / ((t : ℝ) - t0 + 1) ^ 2 * ∑ m ∈ Icc t0 t, (2 * ((m : ℝ) - t0) + 1) / m := by
      calc (1 : ℝ) = (t : ℝ) / ((t : ℝ) - t0 + 1) ^ 2 * (((t : ℝ) - t0 + 1) ^ 2 / t) := by
            field_simp
        _ < _ := mul_lt_mul_of_pos_left h1 (by positivity)
    linarith
  · rintro rfl
    have hpos : (0 : ℝ) < t := by have : 1 ≤ t := ht0; exact_mod_cast this
    simp
    field_simp


/-! ## O2b: efficiency of the sample-weighted aggregate is `≥ 8/9` -/

lemma S_pos (a : ℕ) (ha : 0 < a) {x : ℝ} (hx1 : x ≤ 1) : 0 < S a x := by
  unfold S
  apply Finset.sum_pos'
  · intro i _; exact pow_nonneg (by linarith) i
  · exact ⟨0, Finset.mem_range.mpr ha, by simp⟩

lemma neff_pos (a : ℕ) (ha : 0 < a) {x : ℝ} (hx1 : x ≤ 1) : 0 < neff a x := by
  unfold neff
  exact div_pos (pow_pos (S_pos a ha hx1) 2) (Q_pos a x ha)

/-- Doc O2b step 7, "`Q_a/S_a` decreases as `a` grows" (closed form `(1+u^a)/(2−x)`, `u ∈ [0,1)`). -/
theorem Q_div_S_antitone {a b : ℕ} (ha : 0 < a) (hab : a ≤ b) {x : ℝ} (hx : 0 < x) (hx1 : x ≤ 1) :
    Q b x / S b x ≤ Q a x / S a x := by
  have hb : 0 < b := lt_of_lt_of_le ha hab
  rw [Q_div_S a ha hx (by linarith), Q_div_S b hb hx (by linarith)]
  have h2 : 0 < 2 - x := by linarith
  have hpow : (1 - x) ^ b ≤ (1 - x) ^ a := pow_le_pow_of_le_one (by linarith) (by linarith) hab
  have := div_le_div_of_nonneg_right (by linarith : 1 + (1 - x) ^ b ≤ 1 + (1 - x) ^ a) h2.le
  exact this

/-- **O2b (assembled).** `n` reporters `k ∈ s`, common `x ∈ (0,1]`, arbitrary step counts `a_k ≥ 1`,
noise level `σ² > 0`. Precisions `p_k = n_eff,k/σ²` (O2), coefficients `q_k = S_k` (= `a_kφ_k`).
Then `ε = (Σq)²/(Σp · Σ q²/p) ≥ 8/9`. -/
theorem O2b_efficiency {ι : Type*} (s : Finset ι) (hs : s.Nonempty) (a : ι → ℕ) (ha : ∀ k, 0 < a k)
    {x : ℝ} (hx : 0 < x) (hx1 : x ≤ 1) {σ2 : ℝ} (hσ : 0 < σ2) :
    8 / 9 ≤ (∑ k ∈ s, S (a k) x) ^ 2 /
      ((∑ k ∈ s, neff (a k) x / σ2) * ∑ k ∈ s, (S (a k) x) ^ 2 / (neff (a k) x / σ2)) := by
  set p : ι → ℝ := fun k => neff (a k) x / σ2 with hp
  set q : ι → ℝ := fun k => S (a k) x with hq
  set t : ι → ℝ := fun k => σ2 * (Q (a k) x / S (a k) x) with ht
  have hp0 : ∀ k, 0 < p k := fun k => div_pos (neff_pos (a k) (ha k) hx1) hσ
  have hS0 : ∀ k, 0 < S (a k) x := fun k => S_pos (a k) (ha k) hx1
  have hQ0 : ∀ k, 0 < Q (a k) x := fun k => Q_pos (a k) x (ha k)
  -- q = p t
  have hpt : ∀ k, p k * t k = q k := by
    intro k
    simp only [hp, hq, ht, neff]
    have := (hS0 k).ne'; have := (hQ0 k).ne'; have := hσ.ne'
    field_simp
  have hqpt : ∀ k, q k ^ 2 / p k = p k * t k ^ 2 := by
    intro k
    rw [← hpt k]; have := (hp0 k).ne'; field_simp
  -- t ∈ [m, M]
  set κ : ℝ := 2 - x with hκ
  have hκ0 : 0 < κ := by rw [hκ]; linarith
  set m : ℝ := σ2 / κ with hm
  set M : ℝ := σ2 with hM
  have hm0 : 0 < m := div_pos hσ hκ0
  have hmM : m ≤ M := by
    rw [hm, hM, div_le_iff₀ hκ0]; nlinarith
  have hbd : ∀ k, 1 / κ ≤ Q (a k) x / S (a k) x ∧ Q (a k) x / S (a k) x ≤ 1 :=
    fun k => Q_div_S_bounds (a k) (ha k) hx hx1
  have ht1 : ∀ k ∈ s, m ≤ t k := by
    intro k _
    simp only [ht, hm]
    have := mul_le_mul_of_nonneg_left (hbd k).1 hσ.le
    calc σ2 / κ = σ2 * (1 / κ) := by ring
      _ ≤ _ := this
  have ht2 : ∀ k ∈ s, t k ≤ M := by
    intro k _
    simp only [ht, hM]
    have := mul_le_mul_of_nonneg_left (hbd k).2 hσ.le
    linarith
  have hK := kantorovich s p t m M (fun k _ => hp0 k) hm0 hmM ht1 ht2
  have hB : ∑ k ∈ s, p k * t k = ∑ k ∈ s, q k := Finset.sum_congr rfl (fun k _ => hpt k)
  have hC : ∑ k ∈ s, q k ^ 2 / p k = ∑ k ∈ s, p k * t k ^ 2 := Finset.sum_congr rfl (fun k _ => hqpt k)
  have hA0 : 0 < ∑ k ∈ s, p k := Finset.sum_pos (fun k _ => hp0 k) hs
  have hC0 : 0 < ∑ k ∈ s, p k * t k ^ 2 := by
    apply Finset.sum_pos _ hs
    intro k _
    have : 0 < t k := lt_of_lt_of_le hm0 (ht1 k (by assumption))
    exact mul_pos (hp0 k) (by positivity)
  show 8 / 9 ≤ (∑ k ∈ s, q k) ^ 2 / ((∑ k ∈ s, p k) * ∑ k ∈ s, q k ^ 2 / p k)
  rw [hC, ← hB]
  have hD : 0 < (∑ k ∈ s, p k) * ∑ k ∈ s, p k * t k ^ 2 := mul_pos hA0 hC0
  have hmM2 : 0 < (m + M) ^ 2 := by have : 0 < M := hσ; positivity
  have h1 : 4 * m * M / (m + M) ^ 2 ≤ (∑ k ∈ s, p k * t k) ^ 2 /
      ((∑ k ∈ s, p k) * ∑ k ∈ s, p k * t k ^ 2) := by
    rw [div_le_div_iff₀ hmM2 hD]
    linarith [hK]
  have h2 : 4 * m * M / (m + M) ^ 2 = 4 * κ / (1 + κ) ^ 2 := by
    have hσ0 := hσ.ne'; have := hκ0.ne'
    have : 1 + κ ≠ 0 := by positivity
    simp only [hm, hM]
    field_simp
    exact div_self hσ0
  have h3 := eight_ninths κ (by rw [hκ]; linarith) (by rw [hκ]; linarith)
  rw [h2] at h1
  exact h3.trans h1

/-! ## 07 Prop 7.5 / O6(a): `hb_variance` as a corollary of `ar2_variance` -/

/-- If `(γ₀,γ₁,γ₂)` satisfy the Yule–Walker equations of the heavy-ball AR(2)
`φ₁ = 1+β−αh`, `φ₂ = −β`, `σ_ε² = α²σ²`, then `γ₀ = σ²α(1+β)/(h(1−β)(2(1+β)−αh))`.
(Yule–Walker equations themselves are hypotheses; stability/mean/bias split are not in Lean.) -/
theorem hb_variance_of_yw (α β h σ2 g0 g1 g2 : ℝ) (hα : α ≠ 0) (hh : h ≠ 0) (hβ : β ≠ 1)
    (hs : 2 * (1 + β) - α * h ≠ 0)
    (h0 : g0 = (1 + β - α * h) * g1 + (-β) * g2 + α ^ 2 * σ2)
    (h1 : g1 = (1 + β - α * h) * g0 + (-β) * g1)
    (h2 : g2 = (1 + β - α * h) * g1 + (-β) * g0) :
    g0 = σ2 * α * (1 + β) / (h * (1 - β) * (2 * (1 + β) - α * h)) := by
  have h1' : (1 - β) ≠ 0 := sub_ne_zero.mpr (Ne.symm hβ)
  have hden : (1 + (-β)) * ((1 - (-β)) ^ 2 - (1 + β - α * h) ^ 2) ≠ 0 := by
    have e : (1 - (-β)) ^ 2 - (1 + β - α * h) ^ 2 = α * h * (2 * (1 + β) - α * h) := by ring
    have e1 : (1 : ℝ) + -β = 1 - β := by ring
    rw [e, e1]
    exact mul_ne_zero h1' (mul_ne_zero (mul_ne_zero hα hh) hs)
  have := Audit.Misc.ar2_variance (1 + β - α * h) (-β) (α ^ 2 * σ2) g0 g1 g2 h0 h1 h2 hden
  rw [this]
  exact Audit.Misc.hb_variance α β h σ2 hα hh hβ hs

/-- Same, in the `R_HB` form: `γ₀ = (1/h²)(σ²/R_HB)`. -/
theorem hb_variance_RHB_of_yw (α β h σ2 g0 g1 g2 : ℝ) (hα : α ≠ 0) (hh : h ≠ 0) (hβ : β ≠ 1)
    (hβ' : 1 + β ≠ 0) (hs : 2 * (1 + β) - α * h ≠ 0)
    (h0 : g0 = (1 + β - α * h) * g1 + (-β) * g2 + α ^ 2 * σ2)
    (h1 : g1 = (1 + β - α * h) * g0 + (-β) * g1)
    (h2 : g2 = (1 + β - α * h) * g1 + (-β) * g0) :
    g0 = (1 / h ^ 2) * (σ2 / ((1 - β) * (2 * (1 + β) - α * h) / (α * h * (1 + β)))) := by
  rw [hb_variance_of_yw α β h σ2 g0 g1 g2 hα hh hβ hs h0 h1 h2]
  exact Audit.Misc.RHB_form α β h σ2 hα hh hβ hβ' hs

/-! ## O6(b): the Prop-W weights minimise the stated objective over `Σω = 1` -/

/-- Objective of O6(b): `Σ (ω_k−π_k)² m_k + ω_k² v_k`. -/
def propWObj {ι : Type*} [Fintype ι] (π m v w : ι → ℝ) : ℝ :=
  ∑ k, ((w k - π k) ^ 2 * m k + w k ^ 2 * v k)

/-- Existence of the multiplier `μ` with `Σ ω_k(μ) = 1` (needs `ι` nonempty and `m_k+v_k > 0`). -/
theorem propW_mu_exists {ι : Type*} [Fintype ι] [Nonempty ι] (π m v : ι → ℝ) (hb : ∀ k, 0 < m k + v k) :
    ∃ μ : ℝ, ∑ k, (π k * m k + μ / 2) / (m k + v k) = 1 := by
  have hB : 0 < ∑ k, 1 / (m k + v k) := Finset.sum_pos (fun k _ => one_div_pos.mpr (hb k)) Finset.univ_nonempty
  refine ⟨2 * (1 - ∑ k, π k * m k / (m k + v k)) / (∑ k, 1 / (m k + v k)), ?_⟩
  have e : ∀ μ : ℝ, ∑ k, (π k * m k + μ / 2) / (m k + v k)
      = ∑ k, π k * m k / (m k + v k) + μ / 2 * ∑ k, 1 / (m k + v k) := by
    intro μ
    rw [Finset.mul_sum, ← Finset.sum_add_distrib]
    apply Finset.sum_congr rfl; intro k _; ring
  rw [e]
  field_simp
  ring

/-- **O6(b) minimiser, with uniqueness.** If `m_k + v_k > 0`, `ω_k = (π_k m_k + μ/2)/(m_k + v_k)` and
`Σω = 1`, then for every `w` with `Σ w = 1`:
`obj(w) − obj(ω) = Σ (m_k+v_k)(w_k − ω_k)² ≥ 0`; so `ω` is the unique minimiser. -/
theorem propW_obj_sub {ι : Type*} [Fintype ι] (π m v : ι → ℝ) (hb : ∀ k, 0 < m k + v k) (μ : ℝ)
    (ω : ι → ℝ) (hω : ∀ k, ω k = (π k * m k + μ / 2) / (m k + v k)) (hω1 : ∑ k, ω k = 1)
    (w : ι → ℝ) (hw : ∑ k, w k = 1) :
    propWObj π m v w - propWObj π m v ω = ∑ k, (m k + v k) * (w k - ω k) ^ 2 := by
  unfold propWObj
  rw [← Finset.sum_sub_distrib]
  have hpt : ∀ k, ((w k - π k) ^ 2 * m k + w k ^ 2 * v k) - ((ω k - π k) ^ 2 * m k + ω k ^ 2 * v k)
      = (m k + v k) * (w k - ω k) ^ 2 + μ * (w k - ω k) := by
    intro k
    have := Audit.Misc.propW_kkt (π k) (m k) (v k) μ (ω k) (hb k) (hω k)
    linear_combination (w k - ω k) * this
  simp only [hpt, Finset.sum_add_distrib, ← Finset.mul_sum, Finset.sum_sub_distrib, hw, hω1]
  ring

theorem propW_minimiser {ι : Type*} [Fintype ι] (π m v : ι → ℝ) (hb : ∀ k, 0 < m k + v k) (μ : ℝ)
    (ω : ι → ℝ) (hω : ∀ k, ω k = (π k * m k + μ / 2) / (m k + v k)) (hω1 : ∑ k, ω k = 1)
    (w : ι → ℝ) (hw : ∑ k, w k = 1) :
    propWObj π m v ω ≤ propWObj π m v w ∧ (propWObj π m v w = propWObj π m v ω → w = ω) := by
  have h := propW_obj_sub π m v hb μ ω hω hω1 w hw
  have hnn : ∀ k ∈ (Finset.univ : Finset ι), 0 ≤ (m k + v k) * (w k - ω k) ^ 2 :=
    fun k _ => mul_nonneg (hb k).le (sq_nonneg _)
  refine ⟨by have := Finset.sum_nonneg hnn; linarith, fun heq => ?_⟩
  have hz : ∑ k, (m k + v k) * (w k - ω k) ^ 2 = 0 := by linarith
  have := (Finset.sum_eq_zero_iff_of_nonneg hnn).mp hz
  funext k
  have hk := this k (Finset.mem_univ k)
  rcases mul_eq_zero.mp hk with h0 | h0
  · exact absurd h0 (hb k).ne'
  · have := pow_eq_zero_iff (two_ne_zero) |>.mp h0
    linarith

/-! ## Thm 5 (04): closing the chain `descent_step → averaged_bound` -/

/-- Per-round composition: the conclusion of `descent_step` plus the `e₂` bound
`e₂ ≤ 3(c(κ²+b²a₂)) + 3d + 3s` gives exactly the per-round hypothesis `hF` of `averaged_bound`
(monotone substitution; `γ > 0`). -/
theorem hF_of_descent (F0 F1 γ L a2 e2 ip V c d s κ2 b2 : ℝ) (hγ : 0 < γ) (hL : 0 ≤ L)
    (hLγ : L * γ ≤ 1 / 4) (ha : 0 ≤ a2) (he : 0 ≤ e2) (hV : 0 ≤ V) (hcs : ip ^ 2 ≤ a2 * e2)
    (hraw : F1 ≤ F0 - γ * (a2 + ip) + (L * γ ^ 2 / 2) * (a2 + 2 * ip + e2 + V))
    (he2 : e2 ≤ 3 * (c * (κ2 + b2 * a2)) + 3 * d + 3 * s) :
    F1 ≤ F0 - γ / 4 * a2 + 3 * γ / 4 * (3 * (c * (κ2 + b2 * a2)) + 3 * d + 3 * s)
      + L * γ ^ 2 / 2 * V := by
  have h := Audit.Misc.descent_step F0 F1 γ L a2 e2 ip V hγ hL hLγ ha he hV hcs hraw
  have : 3 * γ / 4 * e2 ≤ 3 * γ / 4 * (3 * (c * (κ2 + b2 * a2)) + 3 * d + 3 * s) :=
    mul_le_mul_of_nonneg_left he2 (by positivity)
  linarith

/-- **Thm 5, full chain.** Per-round descent lemma (`hraw`), Cauchy–Schwarz (`hcs`) and the `e₂` split bound
(`he2`) give the averaged bound `(1/T)Σa_t ≤ 8ΔF/(γT) + 4LγV̄ + 18[χ̄²κ² + δ̄² + s̄²]`
(with `c_t = χ²(ω_t‖π)`, `b2 = β²−1`, `c_t b2 ≤ 1/18`). -/
theorem thm5_chain (F : ℕ → ℝ) (a c d s V e2 ip : ℕ → ℝ) (γ L κ2 b2 Fstar : ℝ) (T : ℕ) (hT : 0 < T)
    (hγ : 0 < γ) (hL : 0 ≤ L) (hLγ : L * γ ≤ 1 / 4)
    (ha : ∀ t, 0 ≤ a t) (hc : ∀ t, 0 ≤ c t) (hcb : ∀ t, c t * b2 ≤ 1 / 18) (hV : ∀ t, 0 ≤ V t)
    (he : ∀ t, 0 ≤ e2 t) (hcs : ∀ t, ip t ^ 2 ≤ a t * e2 t)
    (hraw : ∀ t, t < T → F (t + 1) ≤ F t - γ * (a t + ip t)
      + (L * γ ^ 2 / 2) * (a t + 2 * ip t + e2 t + V t))
    (he2 : ∀ t, e2 t ≤ 3 * (c t * (κ2 + b2 * a t)) + 3 * d t + 3 * s t)
    (hFT : Fstar ≤ F T) :
    (∑ t ∈ range T, a t) / T ≤ 8 * (F 0 - Fstar) / (γ * T) + 4 * L * γ * ((∑ t ∈ range T, V t) / T)
      + 18 * ((∑ t ∈ range T, c t * κ2) / T + (∑ t ∈ range T, d t) / T + (∑ t ∈ range T, s t) / T) :=
  Audit.Misc.averaged_bound F a c d s V γ L κ2 b2 Fstar T hT hγ hL ha hc hcb hV
    (fun t ht => hF_of_descent (F t) (F (t + 1)) γ L (a t) (e2 t) (ip t) (V t) (c t) (d t) (s t) κ2 b2
      hγ hL hLγ (ha t) (he t) (hV t) (hcs t) (hraw t ht) (he2 t)) hFT

end Audit.ReviewOptim
