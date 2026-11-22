import Mathlib.Algebra.Polynomial.Roots
import Mathlib.Algebra.Polynomial.Eval.Coeff
import Mathlib.Order.Interval.Set.Infinite
import Mathlib.Tactic.ComputeDegree
import Mathlib.Algebra.BigOperators.Intervals
import Audit.Optim

/-!
# Fix pass 2026-11-22, part 2: polynomial arguments (A02 T1c(ii), A14 O7 momentum, B03 first-order claim)
-/

open Polynomial Finset

namespace Audit.Fixes2

/-! ## φ_a as a polynomial in x -/

/-- `φ_a(x) = (1/a) Σ_{i<a} (1−x)^i` as a polynomial. -/
noncomputable def phiP (a : ℕ) : ℝ[X] := C (1 / (a : ℝ)) * ∑ i ∈ range a, (1 - X) ^ i

lemma phiP_eval (a : ℕ) (x : ℝ) : (phiP a).eval x = Optim.phi a x := by
  simp [phiP, Optim.phi, Optim.S, eval_finsetSum, div_eq_inv_mul]

lemma one_sub_X_natDegree_le : (1 - X : ℝ[X]).natDegree ≤ 1 := by compute_degree

lemma pow_natDegree_le (i : ℕ) : ((1 - X : ℝ[X]) ^ i).natDegree ≤ i := by
  calc ((1 - X : ℝ[X]) ^ i).natDegree ≤ i * (1 - X : ℝ[X]).natDegree := natDegree_pow_le
    _ ≤ i * 1 := Nat.mul_le_mul_left _ one_sub_X_natDegree_le
    _ = i := mul_one i

lemma pow_coeff_top (i : ℕ) : ((1 - X : ℝ[X]) ^ i).coeff i = (-1) ^ i := by
  have := coeff_pow_of_natDegree_le (m := i) one_sub_X_natDegree_le
  rw [mul_one] at this; rw [this, coeff_sub, coeff_one, coeff_X_one]; norm_num

lemma sum_natDegree_le (a : ℕ) : (∑ i ∈ range (a + 1), (1 - X : ℝ[X]) ^ i).natDegree ≤ a := by
  apply natDegree_sum_le_of_forall_le
  intro i hi; exact (pow_natDegree_le i).trans (Nat.lt_succ_iff.mp (mem_range.mp hi))

lemma sum_coeff_top (a : ℕ) : (∑ i ∈ range (a + 1), (1 - X : ℝ[X]) ^ i).coeff a = (-1) ^ a := by
  rw [finsetSum_coeff, sum_range_succ, pow_coeff_top]
  have : ∑ i ∈ range a, ((1 - X : ℝ[X]) ^ i).coeff a = 0 := by
    apply sum_eq_zero; intro i hi
    exact coeff_eq_zero_of_natDegree_lt ((pow_natDegree_le i).trans_lt (mem_range.mp hi))
  rw [this, zero_add]

lemma phiP_natDegree_le (a : ℕ) : (phiP (a + 1)).natDegree ≤ a :=
  (natDegree_C_mul_le _ _).trans (sum_natDegree_le a)

lemma phiP_coeff_top (a : ℕ) : (phiP (a + 1)).coeff a = (1 / ((a : ℝ) + 1)) * (-1) ^ a := by
  rw [phiP, coeff_C_mul, sum_coeff_top]; push_cast; ring

lemma phiP_coeff_top_ne (a : ℕ) : (phiP (a + 1)).coeff a ≠ 0 := by
  rw [phiP_coeff_top]
  apply mul_ne_zero
  · have : (0 : ℝ) < (a : ℝ) + 1 := by positivity
    exact one_div_ne_zero this.ne'
  · exact pow_ne_zero _ (by norm_num)

lemma phiP_eval_zero (a : ℕ) : (phiP (a + 1)).eval 0 = 1 := by
  simp [phiP, eval_finsetSum]
  have : (0 : ℝ) < (a : ℝ) + 1 := by positivity
  field_simp

/-! ## A02 / T1c(ii): equality on an interval forces identical conditional step laws -/

/-- Mixtures of `φ_1, …, φ_N` (weights `p a` on `φ_{a+1}`) are injective in the weights. -/
theorem mix_inj (N : ℕ) (p q : ℕ → ℝ)
    (h : ∑ a ∈ range N, C (p a) * phiP (a + 1) = ∑ a ∈ range N, C (q a) * phiP (a + 1)) :
    ∀ a < N, p a = q a := by
  induction N with
  | zero => intro a ha; omega
  | succ N ih =>
    have hlow : ∀ r : ℕ → ℝ, (∑ a ∈ range N, C (r a) * phiP (a + 1)).coeff N = 0 := by
      intro r; rw [finsetSum_coeff]; apply sum_eq_zero; intro a ha
      rw [coeff_C_mul, coeff_eq_zero_of_natDegree_lt ((phiP_natDegree_le a).trans_lt (mem_range.mp ha)),
        mul_zero]
    have htop : p N = q N := by
      have hc := congrArg (fun P => P.coeff N) h
      simp only [sum_range_succ, coeff_add, hlow, zero_add, coeff_C_mul] at hc
      exact mul_right_cancel₀ (phiP_coeff_top_ne N) hc
    have hrest : ∑ a ∈ range N, C (p a) * phiP (a + 1) = ∑ a ∈ range N, C (q a) * phiP (a + 1) := by
      rw [sum_range_succ, sum_range_succ, htop] at h; exact add_right_cancel h
    intro a ha
    rcases Nat.lt_succ_iff_lt_or_eq.mp ha with h1 | h1
    · exact ih hrest a h1
    · rw [h1]; exact htop

/-- `φ̄_k = Σ_a P(a_k = a+1 | a_k>0) φ_{a+1}` (bounded step counts `≤ N`). -/
noncomputable def phibar (N : ℕ) (p : ℕ → ℝ) : ℝ[X] := ∑ a ∈ range N, C (p a) * phiP (a + 1)

lemma phibar_eval_zero (N : ℕ) (p : ℕ → ℝ) (hp : ∑ a ∈ range N, p a = 1) : (phibar N p).eval 0 = 1 := by
  simp only [phibar, eval_finsetSum, eval_mul, eval_C, phiP_eval_zero, mul_one, hp]

/-- **T1c(ii)** (`08` Cor. T1c, as corrected). If the fixed-point weights equal π for every curvature in an
interval `(x₁, x₂)` — `c_kν_kφ̄_k(x) = π_k Z(x)` for all k — with positive `c, ν, π`, then any two clients have
the same conditional step law. -/
theorem t1c_interval {ι : Type*} (N : ℕ) (p : ι → ℕ → ℝ) (hp : ∀ k, ∑ a ∈ range N, p k a = 1)
    (c ν π : ι → ℝ) (hc : ∀ k, 0 < c k) (hν : ∀ k, 0 < ν k) (hπ : ∀ k, 0 < π k)
    (Z : ℝ → ℝ) (x1 x2 : ℝ) (hx : x1 < x2)
    (heq : ∀ k, ∀ x ∈ Set.Ioo x1 x2, c k * ν k * (phibar N (p k)).eval x = π k * Z x)
    (k j : ι) : ∀ a < N, p k a = p j a := by
  set K := (π k * (c j * ν j)) / ((c k * ν k) * π j)
  have hck : 0 < c k * ν k := mul_pos (hc k) (hν k)
  have hcj : 0 < c j * ν j := mul_pos (hc j) (hν j)
  -- the two polynomials are proportional on the interval
  have hprop : ∀ x ∈ Set.Ioo x1 x2, (phibar N (p k)).eval x = (C K * phibar N (p j)).eval x := by
    intro x hxI
    have e1 := heq k x hxI; have e2 := heq j x hxI
    rw [eval_mul, eval_C]
    have hk : (phibar N (p k)).eval x = π k * Z x / (c k * ν k) := by
      rw [eq_div_iff hck.ne']; linarith
    have hj : (phibar N (p j)).eval x = π j * Z x / (c j * ν j) := by
      rw [eq_div_iff hcj.ne']; linarith
    have := (hc j).ne'; have := (hν j).ne'; have := (hπ j).ne'; have := (hc k).ne'; have := (hν k).ne'
    rw [hk, hj]; simp only [K]; field_simp
  have hpoly : phibar N (p k) = C K * phibar N (p j) :=
    eq_of_infinite_eval_eq _ _ ((Set.Ioo_infinite hx).mono (fun x hxI => hprop x hxI))
  -- evaluate at 0: K = 1
  have hK : K = 1 := by
    have := congrArg (fun P => P.eval 0) hpoly
    simp only [eval_mul, eval_C, phibar_eval_zero N _ (hp k), phibar_eval_zero N _ (hp j), mul_one] at this
    exact this.symm
  rw [hK, C_1, one_mul] at hpoly
  exact mix_inj N (p k) (p j) hpoly

/-! ## A14 / O7 step 3: exact degree for local heavy ball and Nesterov -/

/-- Heavy-ball error polynomials `E (j+1) = e_j/e_0` per eigen-direction, `E 0 = e_{−1}/e_0 = 1`:
`e_{j+1} = (1+β−ηh)e_j − βe_{j−1}`. -/
noncomputable def hbE (η β : ℝ) : ℕ → ℝ[X]
  | 0 => 1
  | 1 => 1
  | (n + 2) => (C (1 + β) - C η * X) * hbE η β (n + 1) - C β * hbE η β n

lemma lin_natDegree_le (a b : ℝ) : (C a - C b * X : ℝ[X]).natDegree ≤ 1 := by compute_degree

lemma coeff_lin_mul (a b : ℝ) (p : ℝ[X]) (n : ℕ) :
    ((C a - C b * X) * p).coeff (n + 1) = a * p.coeff (n + 1) - b * p.coeff n := by
  have : (C a - C b * X) * p = C a * p - C b * (X * p) := by ring
  rw [this, coeff_sub, coeff_C_mul, coeff_C_mul, coeff_X_mul]

lemma hbE_spec (η β : ℝ) (j : ℕ) :
    (hbE η β j).natDegree ≤ j ∧ (hbE η β (j + 1)).natDegree ≤ j ∧
      (hbE η β (j + 1)).coeff j = (-η) ^ j := by
  induction j with
  | zero => simp [hbE]
  | succ j ih =>
    obtain ⟨h0, h1, h2⟩ := ih
    refine ⟨h1.trans (Nat.le_succ j), ?_, ?_⟩
    · show ((C (1 + β) - C η * X) * hbE η β (j + 1) - C β * hbE η β j).natDegree ≤ j + 1
      apply (natDegree_sub_le _ _).trans (max_le _ _)
      · calc _ ≤ (C (1 + β) - C η * X : ℝ[X]).natDegree + (hbE η β (j + 1)).natDegree := natDegree_mul_le
          _ ≤ 1 + j := add_le_add (lin_natDegree_le _ _) h1
          _ = j + 1 := by ring
      · exact (natDegree_C_mul_le _ _).trans (h0.trans (Nat.le_succ j))
    · show ((C (1 + β) - C η * X) * hbE η β (j + 1) - C β * hbE η β j).coeff (j + 1) = (-η) ^ (j + 1)
      rw [coeff_sub, coeff_lin_mul, coeff_C_mul, coeff_eq_zero_of_natDegree_lt (Nat.lt_succ_of_le h1),
        coeff_eq_zero_of_natDegree_lt (Nat.lt_succ_of_le h0), h2]
      ring

/-- Heavy ball: `P = 1 − e_a/e_0` has degree exactly `a` (a ≥ 1, η ≠ 0), leading coefficient `−(−η)^a`. -/
theorem hb_degree (η β : ℝ) (hη : η ≠ 0) (a : ℕ) (ha : 1 ≤ a) :
    (1 - hbE η β (a + 1)).natDegree = a ∧ (1 - hbE η β (a + 1)).coeff a = -(-η) ^ a := by
  obtain ⟨_, h1, h2⟩ := hbE_spec η β a
  have hc : (1 - hbE η β (a + 1)).coeff a = -(-η) ^ a := by
    rw [coeff_sub, h2, coeff_one, if_neg (by omega)]; ring
  refine ⟨?_, hc⟩
  apply natDegree_eq_of_le_of_coeff_ne_zero
  · exact (natDegree_sub_le _ _).trans (max_le (by simp) h1)
  · rw [hc]; exact neg_ne_zero.mpr (pow_ne_zero _ (neg_ne_zero.mpr hη))

/-- Nesterov error polynomials: `e_{j+1} = (1−ηh)((1+β)e_j − βe_{j−1})`, `e_{−1} = e_0`. -/
noncomputable def nE (η β : ℝ) : ℕ → ℝ[X]
  | 0 => 1
  | 1 => 1
  | (n + 2) => (C 1 - C η * X) * (C (1 + β) * nE η β (n + 1) - C β * nE η β n)

lemma nE_spec (η β : ℝ) (m : ℕ) :
    (nE η β (m + 1)).natDegree ≤ m ∧ (nE η β (m + 2)).natDegree ≤ m + 1 ∧
      (nE η β (m + 2)).coeff (m + 1) = (-η) * (-η * (1 + β)) ^ m := by
  induction m with
  | zero =>
    refine ⟨by simp [nE], ?_, ?_⟩
    · show ((C 1 - C η * X) * (C (1 + β) * 1 - C β * 1) : ℝ[X]).natDegree ≤ 1
      have : ((C 1 - C η * X) * (C (1 + β) * 1 - C β * 1) : ℝ[X]) = C 1 - C η * X := by
        rw [mul_one, mul_one, ← C_sub, show (1 + β - β : ℝ) = 1 by ring, C_1, mul_one]
      rw [this]; exact lin_natDegree_le _ _
    · show ((C 1 - C η * X) * (C (1 + β) * nE η β 1 - C β * nE η β 0)).coeff 1 = _
      have hl := coeff_lin_mul 1 η (C (1 + β) * nE η β 1 - C β * nE η β 0) 0
      simp only [zero_add] at hl
      rw [hl]
      simp [nE, coeff_C, coeff_one]
  | succ m ih =>
    obtain ⟨h0, h1, h2⟩ := ih
    have hp : (C (1 + β) * nE η β (m + 2) - C β * nE η β (m + 1)).natDegree ≤ m + 1 :=
      (natDegree_sub_le _ _).trans (max_le ((natDegree_C_mul_le _ _).trans h1)
        ((natDegree_C_mul_le _ _).trans (h0.trans (Nat.le_succ m))))
    refine ⟨h1, ?_, ?_⟩
    · show ((C 1 - C η * X) * (C (1 + β) * nE η β (m + 2) - C β * nE η β (m + 1))).natDegree ≤ m + 2
      calc _ ≤ (C 1 - C η * X : ℝ[X]).natDegree
            + (C (1 + β) * nE η β (m + 2) - C β * nE η β (m + 1)).natDegree := natDegree_mul_le
        _ ≤ 1 + (m + 1) := add_le_add (lin_natDegree_le _ _) hp
        _ = m + 2 := by ring
    · show ((C 1 - C η * X) * (C (1 + β) * nE η β (m + 2) - C β * nE η β (m + 1))).coeff (m + 2) = _
      rw [show m + 2 = (m + 1) + 1 from rfl, coeff_lin_mul,
        coeff_eq_zero_of_natDegree_lt (Nat.lt_succ_of_le hp), coeff_sub, coeff_C_mul, coeff_C_mul, h2,
        coeff_eq_zero_of_natDegree_lt (Nat.lt_succ_of_le h0)]
      ring

/-- Nesterov: `P = 1 − e_a/e_0` has degree exactly `a` (a ≥ 1, η ≠ 0, β ≠ −1), leading coefficient
`−(−η)(−η(1+β))^{a−1}`. -/
theorem nest_degree (η β : ℝ) (hη : η ≠ 0) (hβ : 1 + β ≠ 0) (m : ℕ) :
    (1 - nE η β (m + 2)).natDegree = m + 1 ∧
      (1 - nE η β (m + 2)).coeff (m + 1) = -((-η) * (-η * (1 + β)) ^ m) := by
  obtain ⟨_, h1, h2⟩ := nE_spec η β m
  have hc : (1 - nE η β (m + 2)).coeff (m + 1) = -((-η) * (-η * (1 + β)) ^ m) := by
    rw [coeff_sub, h2, coeff_one, if_neg (by omega)]; ring
  refine ⟨?_, hc⟩
  apply natDegree_eq_of_le_of_coeff_ne_zero
  · exact (natDegree_sub_le _ _).trans (max_le (by simp) h1)
  · rw [hc]
    exact neg_ne_zero.mpr (mul_ne_zero (neg_ne_zero.mpr hη)
      (pow_ne_zero _ (mul_ne_zero (neg_ne_zero.mpr hη) hβ)))

/-! ## B03 (R4 correction): step normalisation is consistent to first order only -/

lemma pow_coeff_one (i : ℕ) : ((1 - X : ℝ[X]) ^ i).coeff 1 = -(i : ℝ) := by
  induction i with
  | zero => rw [pow_zero, coeff_one]; simp
  | succ i ih =>
    have e : (1 - X : ℝ[X]) ^ (i + 1) = (1 - X) ^ i - (1 - X) ^ i * X := by ring
    rw [e, coeff_sub, ih, coeff_mul_X, coeff_zero_eq_eval_zero]
    simp; ring

/-- `φ_a(x) = 1 − ((a−1)/2)·x + O(x²)`: the constant term is 1 for every a (first-order consistency), but the
linear term `−(a−1)/2` depends on a, so different step counts are weighted differently beyond first order. -/
theorem phiP_first_order (a : ℕ) :
    (phiP (a + 1)).coeff 0 = 1 ∧ (phiP (a + 1)).coeff 1 = -((a : ℝ)) / 2 := by
  constructor
  · rw [coeff_zero_eq_eval_zero, phiP_eval_zero]
  · rw [phiP, coeff_C_mul, finsetSum_coeff]
    simp only [pow_coeff_one]
    rw [sum_neg_distrib, ← Nat.cast_sum]
    have h2 := Finset.sum_range_id_mul_two (a + 1)
    have h3 : (∑ i ∈ range (a + 1), i) * 2 = (a + 1) * a := by rw [h2]; simp
    have h4 : ((∑ i ∈ range (a + 1), i : ℕ) : ℝ) * 2 = ((a : ℝ) + 1) * a := by exact_mod_cast h3
    have hs : ((∑ i ∈ range (a + 1), i : ℕ) : ℝ) = ((a : ℝ) + 1) * a / 2 := by linarith
    rw [hs]; push_cast
    have : (0 : ℝ) < (a : ℝ) + 1 := by positivity
    field_simp

end Audit.Fixes2
