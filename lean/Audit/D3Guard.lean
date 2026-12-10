import Mathlib.Analysis.InnerProductSpace.Basic
import Mathlib.Tactic.Module
import Mathlib.Algebra.BigOperators.Group.Finset.Basic
import Mathlib.Tactic.Linarith
import Mathlib.Tactic.Positivity
import Mathlib.Tactic.Ring
import Mathlib.Tactic.FieldSimp

/-!
# D3 anti-consensus guard (COVER+AG), `research/d3/2026-12-11_influence/COVER_AG.md`: deterministic core

`guard y r = y - (⟪y, r⟫ / ‖r‖²) • r` when `⟪y, r⟫ < 0`, else `y`; `r` = leave-self-out sum of the other clipped
reports. Claims AG1-AG7 of the doc, in any real inner-product space.
-/

open Finset

namespace Audit.D3Guard

variable {E : Type*} [NormedAddCommGroup E] [InnerProductSpace ℝ E]

local notation "⟪" x ", " y "⟫" => @inner ℝ _ _ x y

/-- The anti-consensus guard. -/
noncomputable def guard (y r : E) : E :=
  if ⟪y, r⟫ < 0 then y - (⟪y, r⟫ / ‖r‖ ^ 2) • r else y

lemma ne_zero_of_neg {y r : E} (h : ⟪y, r⟫ < 0) : r ≠ 0 := by
  rintro rfl; simp at h

/-- AG1 (fired case): the guarded report is orthogonal to the consensus. -/
theorem guard_fire_orth (y r : E) (h : ⟪y, r⟫ < 0) : ⟪guard y r, r⟫ = 0 := by
  have hr : r ≠ 0 := ne_zero_of_neg h
  have hn : ‖r‖ ^ 2 ≠ 0 := by positivity
  simp only [guard, if_pos h, inner_sub_left, inner_smul_left, real_inner_self_eq_norm_sq]
  simp only [RCLike.conj_to_real]
  field_simp
  ring

/-- AG1: the guarded report never points against the consensus. -/
theorem guard_inner_nonneg (y r : E) : 0 ≤ ⟪guard y r, r⟫ := by
  by_cases h : ⟪y, r⟫ < 0
  · rw [guard_fire_orth y r h]
  · simp only [guard, if_neg h]; linarith [not_lt.mp h]

/-- AG3: no change when the report is already cooperative. -/
theorem guard_of_nonneg {y r : E} (h : 0 ≤ ⟪y, r⟫) : guard y r = y := by
  simp [guard, not_lt.mpr h]

/-- AG2: the guard never increases the squared norm (exact decrease `⟪y,r⟫²/‖r‖²` when it fires). -/
theorem guard_norm_sq_le (y r : E) : ‖guard y r‖ ^ 2 ≤ ‖y‖ ^ 2 := by
  by_cases h : ⟪y, r⟫ < 0
  · have hr : r ≠ 0 := ne_zero_of_neg h
    have hn : 0 < ‖r‖ ^ 2 := by positivity
    have key : ‖guard y r‖ ^ 2 = ‖y‖ ^ 2 - ⟪y, r⟫ ^ 2 / ‖r‖ ^ 2 := by
      simp only [guard, if_pos h]
      rw [@norm_sub_sq_real, inner_smul_right, norm_smul, mul_pow, Real.norm_eq_abs, sq_abs]
      field_simp
      ring
    rw [key]
    have : 0 ≤ ⟪y, r⟫ ^ 2 / ‖r‖ ^ 2 := by positivity
    linarith
  · simp [guard, if_neg h]

theorem guard_norm_le (y r : E) : ‖guard y r‖ ≤ ‖y‖ := by
  have := guard_norm_sq_le y r
  exact (pow_le_pow_iff_left₀ (norm_nonneg _) (norm_nonneg _) (by norm_num)).mp this

/-- AG4: the inner-product-manipulation report `-ε r` is zeroed. -/
theorem guard_ipm (r : E) {ε : ℝ} (hε : 0 < ε) : guard (-(ε • r)) r = 0 := by
  by_cases hr : r = 0
  · subst hr; simp [guard]
  · have hn : 0 < ‖r‖ ^ 2 := by positivity
    have hneg : ⟪-(ε • r), r⟫ < 0 := by
      rw [inner_neg_left, inner_smul_left, real_inner_self_eq_norm_sq]
      simp only [RCLike.conj_to_real]
      nlinarith
    simp only [guard, inner_neg_left, inner_smul_left, real_inner_self_eq_norm_sq,
      RCLike.conj_to_real]
    rw [if_pos (by nlinarith)]
    rw [neg_div, mul_div_assoc, div_self hn.ne', mul_one, neg_smul, sub_neg_eq_add, neg_add_cancel]

/-- AG5: scale invariance in the consensus vector. -/
theorem guard_smul (y r : E) {c : ℝ} (hc : 0 < c) : guard y (c • r) = guard y r := by
  have hi : ⟪y, c • r⟫ = c * ⟪y, r⟫ := by rw [inner_smul_right]
  unfold guard
  rw [hi]
  by_cases h : ⟪y, r⟫ < 0
  · have h' : c * ⟪y, r⟫ < 0 := mul_neg_of_pos_of_neg hc h
    rw [if_pos h', if_pos h]
    have hr : r ≠ 0 := ne_zero_of_neg h
    have hn : 0 < ‖r‖ ^ 2 := by positivity
    congr 1
    rw [norm_smul, Real.norm_of_nonneg hc.le, smul_smul]
    congr 1
    field_simp
  · have h' : ¬ c * ⟪y, r⟫ < 0 := by
      have : 0 ≤ ⟪y, r⟫ := not_lt.mp h
      exact not_lt.mpr (mul_nonneg hc.le this)
    rw [if_neg h', if_neg h]

/-- AG3 (sum form): nonnegative pairwise inner products give a cooperative leave-self-out sum. -/
theorem coop_nonneg {ι : Type*} (S : Finset ι) (a : ι → ℝ) (x : ι → E) (y : E)
    (ha : ∀ j ∈ S, 0 ≤ a j) (hx : ∀ j ∈ S, 0 ≤ ⟪y, x j⟫) :
    0 ≤ ⟪y, ∑ j ∈ S, a j • x j⟫ := by
  rw [inner_sum]
  refine sum_nonneg fun j hj => ?_
  rw [inner_smul_right]
  exact mul_nonneg (ha j hj) (hx j hj)

/-- AG3 (round form): pairwise cooperative reports leave the aggregate unchanged by the guard. -/
theorem guard_round_coop {ι : Type*} [DecidableEq ι] (S : Finset ι) (w : ι → ℝ) (y : ι → E)
    (hw : ∀ j ∈ S, 0 ≤ w j) (hc : ∀ k ∈ S, ∀ j ∈ S, j ≠ k → 0 ≤ ⟪y k, y j⟫) :
    ∑ k ∈ S, w k • guard (y k) (∑ j ∈ S.erase k, w j • y j) = ∑ k ∈ S, w k • y k := by
  refine sum_congr rfl fun k hk => ?_
  rw [guard_of_nonneg]
  exact coop_nonneg _ _ _ _ (fun j hj => hw j (mem_of_mem_erase hj))
    (fun j hj => hc k hk j (mem_of_mem_erase hj) (ne_of_mem_erase hj))

/-- AG6: consensus floor with one guarded client of weight `w ≥ 0`. -/
theorem consensus_floor (y r : E) {w : ℝ} (hw : 0 ≤ w) :
    (1 - w) * ‖r‖ ^ 2 ≤ ⟪w • guard y r + (1 - w) • r, r⟫ := by
  rw [inner_add_left, inner_smul_left, inner_smul_left, real_inner_self_eq_norm_sq]
  simp only [RCLike.conj_to_real]
  have := mul_nonneg hw (guard_inner_nonneg y r)
  linarith

/-- Leave-self-out sum = aggregate minus own weighted report. -/
theorem loo_sum {ι : Type*} [DecidableEq ι] (S : Finset ι) (w : ι → ℝ) (y : ι → E) {k : ι}
    (hk : k ∈ S) : ∑ j ∈ S.erase k, w j • y j = (∑ j ∈ S, w j • y j) - w k • y k := by
  rw [← add_sum_erase S _ hk]; abel

/-- AG7 (client scalars): `⟪y, D - w y⟫` and `‖D - w y‖²` from `⟪y, D⟫`, `‖y‖²`, `‖D‖²`. -/
theorem secagg_inner (y D : E) (w : ℝ) : ⟪y, D - w • y⟫ = ⟪y, D⟫ - w * ‖y‖ ^ 2 := by
  rw [inner_sub_right, inner_smul_right, real_inner_self_eq_norm_sq]

theorem secagg_normsq (y D : E) (w : ℝ) :
    ‖D - w • y‖ ^ 2 = ‖D‖ ^ 2 - 2 * w * ⟪y, D⟫ + w ^ 2 * ‖y‖ ^ 2 := by
  rw [@norm_sub_sq_real, inner_smul_right, norm_smul, mul_pow, Real.norm_eq_abs, sq_abs,
    real_inner_comm]
  ring

/-- AG7 (aggregate): `∑ w_k (y_k - α_k (D - w_k y_k)) = (1 - ∑ w_k α_k) D + ∑ w_k² α_k y_k`. -/
theorem secagg_aggregate {ι : Type*} (S : Finset ι) (w α : ι → ℝ) (y : ι → E) :
    ∑ k ∈ S, w k • (y k - α k • ((∑ j ∈ S, w j • y j) - w k • y k)) =
      (1 - ∑ k ∈ S, w k * α k) • (∑ j ∈ S, w j • y j) + ∑ k ∈ S, (w k ^ 2 * α k) • y k := by
  set D := ∑ j ∈ S, w j • y j
  have h1 : ∀ k ∈ S, w k • (y k - α k • (D - w k • y k)) =
      w k • y k - (w k * α k) • D + (w k ^ 2 * α k) • y k := by
    intro k _
    module
  rw [sum_congr rfl h1, sum_add_distrib, sum_sub_distrib, ← sum_smul, sub_smul, one_smul]

/-- AG7 (guard = SecAgg form): the guard is `y - α r` with `α = ⟪y,r⟫/‖r‖²` when it fires, `0` otherwise. -/
theorem guard_eq_alpha (y r : E) :
    guard y r = y - (if ⟪y, r⟫ < 0 then ⟪y, r⟫ / ‖r‖ ^ 2 else 0) • r := by
  unfold guard; split_ifs <;> simp

end Audit.D3Guard
