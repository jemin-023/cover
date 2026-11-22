import Mathlib.Data.Real.Basic
import Mathlib.Data.Real.Sqrt
import Mathlib.Algebra.BigOperators.Ring.Finset
import Mathlib.Algebra.Order.BigOperators.Ring.Finset
import Mathlib.Algebra.Polynomial.Degree.Operations
import Mathlib.Tactic.FieldSimp
import Mathlib.Tactic.Positivity
import Mathlib.Tactic.Linarith
import Mathlib.Tactic.LinearCombination
import Mathlib.Tactic.ComputeDegree
import Mathlib.Tactic.NormNum
import Mathlib.Algebra.BigOperators.Fin
import Mathlib.Algebra.BigOperators.Field

/-!
# O3 gauge identity, O5 averaging identity, O5b recursion, O9 clipping core, O7 degree.
-/

open Finset

namespace Audit.Optim2

/-- **O3 gauge identity** (theory.md O3(i)): if `ε_k = e_k − Σ_j π_j e_j`, `Σν̃ = 1` (scalar, one eigen-direction)
then `Σ_k ν̃_k ε_k = Σ_k (ν̃_k − π_k) e_k`.  (`Σ π = 1` is not needed for this identity when
ν̃ sums to 1). No added hypotheses. -/
theorem gauge_identity {ι : Type*} [Fintype ι] (ν π e ε : ι → ℝ) (hν : ∑ k, ν k = 1)
    (hε : ∀ k, ε k = e k - ∑ j, π j * e j) :
    ∑ k, ν k * ε k = ∑ k, (ν k - π k) * e k := by
  have : ∀ k, ν k * ε k = ν k * e k - ν k * ∑ j, π j * e j := fun k => by rw [hε k]; ring
  simp only [this, Finset.sum_sub_distrib, ← Finset.sum_mul, hν, one_mul]
  simp only [sub_mul, Finset.sum_sub_distrib]

/-- Finding A01 (numerical counterexample to `08` §4's un-centred formula).  K=2, π=(1/2,1/2), θ=(0,2),
θ_ref=5, δ_k=θ_ref−θ_k=(5,3), λ=0 (COVER), effective weights ω=(1/4,3/4).
True `θ° − θ* = Σω_kθ_k − Σπ_kθ_k = 1/2`; the corrected formula `−Σ(ω_k−π_k)δ_k = 1/2` agrees,
the formula printed in 08 (`−Σ ω_k δ_k`) gives `−7/2`. -/
example :
    let θ : Fin 2 → ℝ := ![0, 2]
    let π : Fin 2 → ℝ := ![1/2, 1/2]
    let ω : Fin 2 → ℝ := ![1/4, 3/4]
    let δ : Fin 2 → ℝ := fun k => 5 - θ k
    (∑ k, ω k * θ k - ∑ k, π k * θ k = 1/2) ∧
    (-(∑ k, (ω k - π k) * δ k) = 1/2) ∧ (-(∑ k, ω k * δ k) = -7/2) := by
  simp [Fin.sum_univ_two]; norm_num

/-- **O5 averaging identity** (theory.md O5): if `e_{s+1} − e_s = β(e_s − e_{s−1}) − G_s e_s − ζ_s` for all s
(with `e_{−1} := e_0`, which Lean's truncated subtraction `0 - 1 = 0` encodes), then for `1 ≤ t0 ≤ t1`
`Σ_{s=t0}^{t1} G_s e_s = −Σ ζ_s − B`, `B = (e_{t1+1} − e_{t0}) − β(e_{t1} − e_{t0−1})`. -/
theorem averaging_identity (e G ζ : ℕ → ℝ) (β : ℝ)
    (h : ∀ s, e (s + 1) - e s = β * (e s - e (s - 1)) - G s * e s - ζ s)
    (t0 t1 : ℕ) (ht0 : 1 ≤ t0) (h01 : t0 ≤ t1) :
    ∑ s ∈ Icc t0 t1, G s * e s
      = -(∑ s ∈ Icc t0 t1, ζ s) - ((e (t1 + 1) - e t0) - β * (e t1 - e (t0 - 1))) := by
  induction t1, h01 using Nat.le_induction with
  | base =>
    simp only [Finset.Icc_self, Finset.sum_singleton]
    have := h t0
    linarith
  | succ n hn ih =>
    rw [Finset.sum_Icc_succ_top (by omega), Finset.sum_Icc_succ_top (by omega), ih]
    have := h (n + 1)
    simp only [Nat.add_sub_cancel] at this
    linarith

/-- **O5b recursion**: `T(t0,t) = Σ_{s,u ∈ [t0,t]} 1/max(s,u)` satisfies
`T(t0,t) = Σ_{m=t0}^{t} (2(m−t0)+1)/m` (doc step 3–4: pairs grouped by their maximum). -/
noncomputable def Tsum (t0 t : ℕ) : ℝ := ∑ s ∈ Icc t0 t, ∑ u ∈ Icc t0 t, (1 : ℝ) / (max s u : ℕ)

theorem Tsum_closed (t0 : ℕ) (ht0 : 1 ≤ t0) (t : ℕ) (ht : t0 ≤ t) :
    Tsum t0 t = ∑ m ∈ Icc t0 t, (2 * ((m : ℝ) - t0) + 1) / m := by
  induction t, ht using Nat.le_induction with
  | base => simp [Tsum]
  | succ n hn ih =>
    have hle : t0 ≤ n + 1 := by omega
    have hn1 : ((n : ℝ) + 1) ≠ 0 := by positivity
    have hc : ((n + 1 - t0 : ℕ) : ℝ) = (n : ℝ) + 1 - t0 := by
      rw [Nat.cast_sub (by omega)]; push_cast; ring
    have e1 : ∀ s ∈ Icc t0 n, ∑ u ∈ Icc t0 (n + 1), (1 : ℝ) / (max s u : ℕ)
        = ∑ u ∈ Icc t0 n, (1 : ℝ) / (max s u : ℕ) + 1 / ((n : ℝ) + 1) := by
      intro s hs
      rw [Finset.sum_Icc_succ_top hle]
      have : max s (n + 1) = n + 1 := by have := (Finset.mem_Icc.mp hs).2; omega
      rw [this]; push_cast; ring
    have e2 : ∑ u ∈ Icc t0 (n + 1), (1 : ℝ) / (max (n + 1) u : ℕ)
        = (((n : ℝ) + 1) - t0 + 1) * (1 / ((n : ℝ) + 1)) := by
      rw [Finset.sum_Icc_succ_top hle]
      have : ∀ u ∈ Icc t0 n, (1 : ℝ) / (max (n + 1) u : ℕ) = 1 / ((n : ℝ) + 1) := by
        intro u hu
        have : max (n + 1) u = n + 1 := by have := (Finset.mem_Icc.mp hu).2; omega
        rw [this]; push_cast; ring
      rw [Finset.sum_congr rfl this, Finset.sum_const, Nat.card_Icc, nsmul_eq_mul, max_self]
      push_cast
      have hc' : ((n + 1 - t0 : ℕ) : ℝ) = (n : ℝ) + 1 - t0 := hc
      rw [hc']; ring
    unfold Tsum at *
    rw [Finset.sum_Icc_succ_top hle, Finset.sum_congr rfl e1, Finset.sum_add_distrib, ih, e2,
      Finset.sum_const, Nat.card_Icc, nsmul_eq_mul, Finset.sum_Icc_succ_top hle]
    push_cast
    have hc' : ((n + 1 - t0 : ℕ) : ℝ) = (n : ℝ) + 1 - t0 := hc
    rw [hc']
    field_simp
    ring

/-- Sum of the first W odd numbers: `Σ_{m=t0}^{t} (2(m−t0)+1) = (t−t0+1)²`. -/
theorem odd_sum (t0 t : ℕ) (ht : t0 ≤ t) :
    ∑ m ∈ Icc t0 t, (2 * ((m : ℝ) - t0) + 1) = ((t : ℝ) - t0 + 1) ^ 2 := by
  induction t, ht using Nat.le_induction with
  | base => simp
  | succ n hn ih =>
    rw [Finset.sum_Icc_succ_top (by omega), ih]; push_cast; ring

/-- **O5b**: `κ(t0,t) = (t/W²) Σ_m (2(m−t0)+1)/m ≥ 1` with `W = t − t0 + 1` (doc: "κ ≥ 1"). -/
theorem kappa_ge_one (t0 : ℕ) (ht0 : 1 ≤ t0) (t : ℕ) (ht : t0 ≤ t) :
    1 ≤ (t : ℝ) / ((t : ℝ) - t0 + 1) ^ 2 * ∑ m ∈ Icc t0 t, (2 * ((m : ℝ) - t0) + 1) / m := by
  have htpos : (0 : ℝ) < t := by have : 1 ≤ t := le_trans ht0 ht; exact_mod_cast this
  have hW : 0 < ((t : ℝ) - t0 + 1) ^ 2 := by
    have : (t0 : ℝ) ≤ t := by exact_mod_cast ht
    positivity
  have h1 : ∑ m ∈ Icc t0 t, (2 * ((m : ℝ) - t0) + 1) / t ≤ ∑ m ∈ Icc t0 t, (2 * ((m : ℝ) - t0) + 1) / m := by
    apply Finset.sum_le_sum; intro m hm
    have hm' := Finset.mem_Icc.mp hm
    have hmpos : (0 : ℝ) < m := by have : 1 ≤ m := le_trans ht0 hm'.1; exact_mod_cast this
    have hnum : 0 ≤ 2 * ((m : ℝ) - t0) + 1 := by
      have : (t0 : ℝ) ≤ m := by exact_mod_cast hm'.1
      linarith
    have : (m : ℝ) ≤ t := by exact_mod_cast hm'.2
    exact div_le_div_of_nonneg_left hnum hmpos this
  have h2 : ∑ m ∈ Icc t0 t, (2 * ((m : ℝ) - t0) + 1) / t = ((t : ℝ) - t0 + 1) ^ 2 / t := by
    simp only [div_eq_mul_inv]
    rw [← Finset.sum_mul, odd_sum t0 t ht]
  rw [h2] at h1
  have hWne : ((t : ℝ) - t0 + 1) ≠ 0 := by
    have : (t0 : ℝ) ≤ t := by exact_mod_cast ht
    linarith
  calc (1 : ℝ) = (t : ℝ) / ((t : ℝ) - t0 + 1) ^ 2 * (((t : ℝ) - t0 + 1) ^ 2 / t) := by
        field_simp
    _ ≤ _ := mul_le_mul_of_nonneg_left h1 (by positivity)

/-! ## O9 clipping core -/

/-- Component along `s` of the clipped vector `min(1,c/‖s+n‖)(s+n)` when `n` has component `x−‖s‖` along
`s` and perpendicular norm `p`: `g(x) = x · min(1, c/√(x²+p²))` (x is the component of `s+n` along `s`). -/
noncomputable def gclip (c p x : ℝ) : ℝ := x * min 1 (c / Real.sqrt (x ^ 2 + p ^ 2))

lemma gclip_nonneg {c p x : ℝ} (hc : 0 < c) (hx : 0 ≤ x) : 0 ≤ gclip c p x := by
  unfold gclip
  apply mul_nonneg hx
  apply le_min (by norm_num)
  positivity

lemma gclip_odd (c p x : ℝ) : gclip c p (-x) = - gclip c p x := by
  unfold gclip; simp [neg_sq]

/-- **O9 core (monotonicity)**: `x ↦ g(x)` is nondecreasing on `[0,∞)`. -/
theorem gclip_mono {c p x y : ℝ} (hc : 0 < c) (hx : 0 ≤ x) (hxy : x ≤ y) :
    gclip c p x ≤ gclip c p y := by
  unfold gclip
  have hy : 0 ≤ y := le_trans hx hxy
  rcases hx.eq_or_lt with h0 | hxpos
  · rw [← h0]; simp
    exact mul_nonneg hy (le_min (by norm_num) (by positivity))
  · have hrx : 0 < Real.sqrt (x ^ 2 + p ^ 2) := Real.sqrt_pos.mpr (by positivity)
    have hry : 0 < Real.sqrt (y ^ 2 + p ^ 2) := Real.sqrt_pos.mpr (by nlinarith [sq_nonneg p])
    rw [mul_min_of_nonneg _ _ hy]
    apply le_min
    · calc x * min 1 (c / Real.sqrt (x ^ 2 + p ^ 2)) ≤ x * 1 :=
          mul_le_mul_of_nonneg_left (min_le_left _ _) hx
        _ ≤ y * 1 := by linarith
    · have h1 : x * min 1 (c / Real.sqrt (x ^ 2 + p ^ 2)) ≤ x * (c / Real.sqrt (x ^ 2 + p ^ 2)) :=
        mul_le_mul_of_nonneg_left (min_le_right _ _) hx
      have h2 : x * (c / Real.sqrt (x ^ 2 + p ^ 2)) ≤ y * (c / Real.sqrt (y ^ 2 + p ^ 2)) := by
        have hxr : x * Real.sqrt (y ^ 2 + p ^ 2) ≤ y * Real.sqrt (x ^ 2 + p ^ 2) := by
          have : (x * Real.sqrt (y ^ 2 + p ^ 2)) ^ 2 ≤ (y * Real.sqrt (x ^ 2 + p ^ 2)) ^ 2 := by
            rw [mul_pow, mul_pow, Real.sq_sqrt (by positivity), Real.sq_sqrt (by positivity)]
            nlinarith [sq_nonneg p, mul_nonneg (sq_nonneg p) (sub_nonneg.mpr (pow_le_pow_left₀ hx hxy 2))]
          exact abs_le_of_sq_le_sq' this (by positivity) |>.2
        rw [mul_div_assoc', mul_div_assoc', div_le_div_iff₀ hrx hry]
        nlinarith [hxr, hc]
      exact h1.trans h2

/-- **O9 pair inequality** (steps 4–9 of the proof of the lemma): for `σ ≥ 0`, `α ≥ 0`, `p ≥ 0`,
`⟨f(n)+f(n′),s⟩/σ = g(σ+α) + g(σ−α) ≥ 0`. -/
theorem pair_sum_nonneg {c p σ α : ℝ} (hc : 0 < c) (hσ : 0 ≤ σ) (hα : 0 ≤ α) :
    0 ≤ gclip c p (σ + α) + gclip c p (σ - α) := by
  rcases le_or_gt α σ with h | h
  · exact add_nonneg (gclip_nonneg hc (by linarith)) (gclip_nonneg hc (by linarith))
  · have e : σ - α = -(α - σ) := by ring
    rw [e, gclip_odd]
    have := gclip_mono (c := c) (p := p) (x := α - σ) (y := σ + α) hc (by linarith) (by linarith)
    linarith

/-- Finding A12 (boundary case): when `c = ‖s‖` (= σ here) the event used in step 10 is empty, but the
conclusion κ>0 still holds because the pair sum is strictly positive for small `α` (checked at a point). -/
example : (0 : ℝ) < gclip 1 0 (1 + 1/10) + gclip 1 0 (1 - 1/10) := by
  unfold gclip
  have h1 : Real.sqrt ((1 + 1/10 : ℝ) ^ 2 + 0 ^ 2) = 11 / 10 := by
    rw [show ((1 + 1/10 : ℝ) ^ 2 + 0 ^ 2) = (11/10) ^ 2 by norm_num]; exact Real.sqrt_sq (by norm_num)
  have h2 : Real.sqrt ((1 - 1/10 : ℝ) ^ 2 + 0 ^ 2) = 9 / 10 := by
    rw [show ((1 - 1/10 : ℝ) ^ 2 + 0 ^ 2) = (9/10) ^ 2 by norm_num]; exact Real.sqrt_sq (by norm_num)
  rw [h1, h2]; norm_num [min_def]

/-- Finding (O9 self-check): 1-D two-point noise `n = ±2`, `s = 1`, `c = 1` gives `E f = 0` (κ = 0). -/
example : (min 1 (1 / |(3 : ℝ)|)) * 3 + (min 1 (1 / |(-1 : ℝ)|)) * (-1) = 0 := by
  norm_num [min_def]

/-! ## O7: exact degree of the local-run polynomial -/
open Polynomial in
/-- `P_a(h) = 1 − (1 − ηh)^a` has degree exactly `a` when `η ≠ 0` (theory.md O7, step 3). -/
theorem degree_P (η : ℝ) (hη : η ≠ 0) (a : ℕ) (ha : 0 < a) :
    ((1 : ℝ[X]) - (1 - C η * X) ^ a).natDegree = a := by
  have h1 : (1 - C η * X : ℝ[X]).natDegree = 1 := by
    have : (1 - C η * X : ℝ[X]) = C (-η) * X + C 1 := by simp [map_neg]; ring
    rw [this, natDegree_linear (by simpa using hη)]
  have h2 : ((1 - C η * X : ℝ[X]) ^ a).natDegree = a := by
    rw [natDegree_pow, h1, mul_one]
  rw [natDegree_sub_eq_right_of_natDegree_lt]
  · exact h2
  · simpa [h2] using ha

end Audit.Optim2
