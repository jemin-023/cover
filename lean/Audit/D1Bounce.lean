import Mathlib.Data.Real.Basic
import Mathlib.Algebra.BigOperators.Ring.Finset
import Mathlib.Algebra.Order.Archimedean.Basic
import Mathlib.Data.Real.Archimedean
import Mathlib.Algebra.Order.BigOperators.Group.Finset
import Mathlib.Tactic.Linarith
import Mathlib.Tactic.Positivity
import Mathlib.Tactic.Ring
import Mathlib.Tactic.NormNum

/-!
# D1 bounce-back step control (COVER+SC), `research/d1/2026-12-11_stability/COVER_SC.md`: algebraic core

Model: a separable quadratic `f(x) = ∑ᵢ hᵢ/2 · xᵢ²` (minimiser shifted to 0), server step `u = -α ∇f(x)`,
`x' = x + u`. The bounce statistic is `B = ⟪∇f(x'), u⟫`, computed by the server from the next round's aggregated report
(gradient at the new point) and its own last step.

Claims covered:
* `bounce_identity` (SC1): `B = -α ∑ᵢ hᵢ² (1 - α hᵢ) xᵢ²`;
* `no_false_alarm` (SC2): if `α ≥ 0` and every `α hᵢ ≤ 1` then `B ≤ 0` (the controller never fires in the stable regime);
* `detects_overshoot` (SC3): if `α ≥ 0` and every `α hᵢ ≥ 1` then `B ≥ 0`;
  `detects_overshoot_strict`: strictly, if moreover `α > 0` and some `i` has `α hᵢ > 1`, `hᵢ xᵢ ≠ 0`;
* `bounce_iff_1d` (SC1, 1-D): with `α, h > 0`, `x ≠ 0`: `B > 0 ↔ α h > 1`;
* SC4, the decrease-only controller in 1-D (`scStep`, `scIter`): `α ← γ α` on a bounce round, else unchanged.
  `sc_invariant`: `α_t = γ^{b_t} α₀`, `|x_t| ≤ M^{b_t} |x₀|` with `M = max 1 (α₀ h - 1)`, and every counted bounce
  had `α h > 1`; `sc_bounces_le`: `b_t ≤ N` whenever `γ^N α₀ h ≤ 1`; `sc_bounded`: hence `|x_t| ≤ M^N |x₀|` for all `t`
  (no divergence, whatever the initial step `α₀`);
* `no_control_diverges` (SC5): without the controller and `α h > 2`, `|x_t| = (α h - 1)^t |x₀|`.
-/

namespace Audit.D1Bounce

open Finset

/-- SC1: bounce statistic of a gradient step on a separable quadratic. -/
theorem bounce_identity {n : ℕ} (h x : Fin n → ℝ) (α : ℝ) :
    ∑ i, (h i * (x i - α * h i * x i)) * (-(α * h i * x i))
      = -α * ∑ i, (h i) ^ 2 * (1 - α * h i) * (x i) ^ 2 := by
  rw [mul_sum]
  refine sum_congr rfl fun i _ => ?_
  ring

/-- SC2: no false alarm in the stable regime. -/
theorem no_false_alarm {n : ℕ} (h x : Fin n → ℝ) (α : ℝ) (hα : 0 ≤ α)
    (hs : ∀ i, α * h i ≤ 1) :
    ∑ i, (h i * (x i - α * h i * x i)) * (-(α * h i * x i)) ≤ 0 := by
  rw [bounce_identity]
  have : 0 ≤ ∑ i, (h i) ^ 2 * (1 - α * h i) * (x i) ^ 2 :=
    sum_nonneg fun i _ => by
      have := hs i
      have h1 : 0 ≤ 1 - α * h i := by linarith
      positivity
  nlinarith

/-- SC3: every direction overshooting gives a nonnegative statistic. -/
theorem detects_overshoot {n : ℕ} (h x : Fin n → ℝ) (α : ℝ) (hα : 0 ≤ α)
    (hs : ∀ i, 1 ≤ α * h i) :
    0 ≤ ∑ i, (h i * (x i - α * h i * x i)) * (-(α * h i * x i)) := by
  rw [bounce_identity]
  have : ∑ i, (h i) ^ 2 * (1 - α * h i) * (x i) ^ 2 ≤ 0 :=
    sum_nonpos fun i _ => by
      have := hs i
      have h1 : 0 ≤ α * h i - 1 := by linarith
      have : 0 ≤ (h i) ^ 2 * (α * h i - 1) * (x i) ^ 2 := by positivity
      nlinarith
  nlinarith

/-- SC3, strict form. -/
theorem detects_overshoot_strict {n : ℕ} (h x : Fin n → ℝ) (α : ℝ) (hα : 0 < α)
    (hs : ∀ i, 1 ≤ α * h i) (j : Fin n) (hj : 1 < α * h j) (hx : h j * x j ≠ 0) :
    0 < ∑ i, (h i * (x i - α * h i * x i)) * (-(α * h i * x i)) := by
  rw [bounce_identity]
  have hneg : ∑ i, (h i) ^ 2 * (1 - α * h i) * (x i) ^ 2 < 0 := by
    have key : ∑ i, (h i) ^ 2 * (1 - α * h i) * (x i) ^ 2 < ∑ _i : Fin n, (0:ℝ) := by
      refine sum_lt_sum (fun i _ => ?_) ⟨j, mem_univ _, ?_⟩
      · show (h i) ^ 2 * (1 - α * h i) * (x i) ^ 2 ≤ 0
        have := hs i
        have h1 : 0 ≤ α * h i - 1 := by linarith
        have : 0 ≤ (h i) ^ 2 * (α * h i - 1) * (x i) ^ 2 := by positivity
        nlinarith
      · show (h j) ^ 2 * (1 - α * h j) * (x j) ^ 2 < 0
        have hp : 0 < (h j * x j) ^ 2 := by positivity
        have h1 : 0 < α * h j - 1 := by linarith
        have : 0 < (h j * x j) ^ 2 * (α * h j - 1) := mul_pos hp h1
        nlinarith
    simpa using key
  nlinarith

/-- 1-D statistic. -/
def stat (α h x : ℝ) : ℝ := h * ((1 - α * h) * x) * ((1 - α * h) * x - x)

theorem stat_eq (α h x : ℝ) : stat α h x = -α * h ^ 2 * (1 - α * h) * x ^ 2 := by
  unfold stat; ring

/-- SC1 in 1-D: bounce iff overshoot (`α h > 1`). -/
theorem bounce_iff_1d (α h x : ℝ) (hα : 0 < α) (hh : 0 < h) (hx : x ≠ 0) :
    0 < stat α h x ↔ 1 < α * h := by
  rw [stat_eq]
  have hp : 0 < α * h ^ 2 * x ^ 2 := by positivity
  constructor
  · intro H
    by_contra hc
    push_neg at hc
    have : 0 ≤ α * h ^ 2 * x ^ 2 * (1 - α * h) := mul_nonneg hp.le (by linarith)
    nlinarith
  · intro H
    have : 0 < α * h ^ 2 * x ^ 2 * (α * h - 1) := mul_pos hp (by linarith)
    nlinarith

/-- 1-D bounce means overshoot (no `x ≠ 0` needed: `x = 0` gives statistic 0). -/
theorem bounce_imp (α h x : ℝ) (hα : 0 ≤ α) (H : 0 < stat α h x) : 1 < α * h := by
  rw [stat_eq] at H
  by_contra hc
  push_neg at hc
  have : 0 ≤ α * h ^ 2 * x ^ 2 * (1 - α * h) := by
    have h1 : 0 ≤ 1 - α * h := by linarith
    positivity
  nlinarith

/-- SC4: one round of the decrease-only controller. State `(α, x, b)`: current step, iterate, bounce count. -/
noncomputable def scStep (h γ : ℝ) (s : ℝ × ℝ × ℕ) : ℝ × ℝ × ℕ :=
  if 0 < stat s.1 h s.2.1 then (γ * s.1, (1 - s.1 * h) * s.2.1, s.2.2 + 1)
  else (s.1, (1 - s.1 * h) * s.2.1, s.2.2)

noncomputable def scIter (h γ α₀ x₀ : ℝ) : ℕ → ℝ × ℝ × ℕ
  | 0 => (α₀, x₀, 0)
  | t + 1 => scStep h γ (scIter h γ α₀ x₀ t)

/-- SC4 invariant. -/
theorem sc_invariant (h γ α₀ x₀ : ℝ) (hh : 0 < h) (hγ0 : 0 < γ) (hγ1 : γ ≤ 1) (hα : 0 < α₀) (t : ℕ) :
    let s := scIter h γ α₀ x₀ t
    s.1 = γ ^ s.2.2 * α₀ ∧ |s.2.1| ≤ (max 1 (α₀ * h - 1)) ^ s.2.2 * |x₀| ∧
      (s.2.2 = 0 ∨ 1 < γ ^ (s.2.2 - 1) * α₀ * h) := by
  induction t with
  | zero => simp [scIter]
  | succ t ih =>
    obtain ⟨h1, h2, h3⟩ := ih
    set s := scIter h γ α₀ x₀ t with hs
    set M := max 1 (α₀ * h - 1)
    have hM1 : 1 ≤ M := le_max_left _ _
    have hM0 : 0 ≤ M := by linarith
    have hαs : 0 < s.1 := by rw [h1]; positivity
    have hαle : s.1 ≤ α₀ := by
      rw [h1]; exact mul_le_of_le_one_left hα.le (pow_le_one₀ hγ0.le hγ1)
    have hpowM : 0 ≤ M ^ s.2.2 * |x₀| := by positivity
    show (scStep h γ s).1 = γ ^ (scStep h γ s).2.2 * α₀ ∧
      |(scStep h γ s).2.1| ≤ M ^ (scStep h γ s).2.2 * |x₀| ∧
      ((scStep h γ s).2.2 = 0 ∨ 1 < γ ^ ((scStep h γ s).2.2 - 1) * α₀ * h)
    unfold scStep
    split_ifs with hb
    · have ho : 1 < s.1 * h := bounce_imp _ _ _ hαs.le hb
      refine ⟨?_, ?_, ?_⟩
      · simp only; rw [h1, pow_succ]; ring
      · simp only
        rw [abs_mul, pow_succ]
        have e1 : |1 - s.1 * h| = s.1 * h - 1 := by
          rw [abs_of_neg (by linarith)]; ring
        rw [e1]
        have e2 : s.1 * h - 1 ≤ M := by
          have : s.1 * h ≤ α₀ * h := mul_le_mul_of_nonneg_right hαle hh.le
          have : α₀ * h - 1 ≤ M := le_max_right _ _
          linarith
        have e3 : 0 ≤ s.1 * h - 1 := by linarith
        calc (s.1 * h - 1) * |s.2.1| ≤ M * (M ^ s.2.2 * |x₀|) :=
              mul_le_mul e2 h2 (abs_nonneg _) hM0
          _ = M ^ s.2.2 * M * |x₀| := by ring
      · right; simp only [Nat.add_sub_cancel]; rw [← h1]; linarith
    · refine ⟨h1, ?_, h3⟩
      simp only
      rw [abs_mul]
      by_cases hx : s.2.1 = 0
      · rw [hx]; simp; positivity
      · have hnot : ¬ (1 < s.1 * h) := fun ho => hb ((bounce_iff_1d _ _ _ hαs hh hx).mpr ho)
        push_neg at hnot
        have e1 : |1 - s.1 * h| ≤ 1 := by
          rw [abs_le]; constructor <;> nlinarith [mul_pos hαs hh]
        calc |1 - s.1 * h| * |s.2.1| ≤ 1 * (M ^ s.2.2 * |x₀|) :=
              mul_le_mul e1 h2 (abs_nonneg _) zero_le_one
          _ = M ^ s.2.2 * |x₀| := one_mul _

/-- SC4: the number of bounces is at most any `N` with `γ^N α₀ h ≤ 1`. -/
theorem sc_bounces_le (h γ α₀ x₀ : ℝ) (hh : 0 < h) (hγ0 : 0 < γ) (hγ1 : γ < 1) (hα : 0 < α₀)
    (N : ℕ) (hN : γ ^ N * α₀ * h ≤ 1) (t : ℕ) : (scIter h γ α₀ x₀ t).2.2 ≤ N := by
  obtain ⟨-, -, h3⟩ := sc_invariant h γ α₀ x₀ hh hγ0 hγ1.le hα t
  rcases h3 with h3 | h3
  · omega
  · by_contra hc
    push_neg at hc
    have hle : γ ^ ((scIter h γ α₀ x₀ t).2.2 - 1) ≤ γ ^ N :=
      pow_le_pow_of_le_one hγ0.le hγ1.le (by omega)
    have : γ ^ ((scIter h γ α₀ x₀ t).2.2 - 1) * α₀ * h ≤ γ ^ N * α₀ * h := by
      have := mul_le_mul_of_nonneg_right hle hα.le
      exact mul_le_mul_of_nonneg_right this hh.le
    linarith

/-- SC4: bounded iterates for every initial step size. -/
theorem sc_bounded (h γ α₀ x₀ : ℝ) (hh : 0 < h) (hγ0 : 0 < γ) (hγ1 : γ < 1) (hα : 0 < α₀)
    (N : ℕ) (hN : γ ^ N * α₀ * h ≤ 1) (t : ℕ) :
    |(scIter h γ α₀ x₀ t).2.1| ≤ (max 1 (α₀ * h - 1)) ^ N * |x₀| := by
  obtain ⟨-, h2, -⟩ := sc_invariant h γ α₀ x₀ hh hγ0 hγ1.le hα t
  have hb := sc_bounces_le h γ α₀ x₀ hh hγ0 hγ1 hα N hN t
  have hM1 : 1 ≤ max 1 (α₀ * h - 1) := le_max_left _ _
  have : (max 1 (α₀ * h - 1)) ^ (scIter h γ α₀ x₀ t).2.2 ≤ (max 1 (α₀ * h - 1)) ^ N :=
    pow_le_pow_right₀ hM1 hb
  calc _ ≤ _ := h2
    _ ≤ _ := mul_le_mul_of_nonneg_right this (abs_nonneg _)

/-- SC4: such an `N` always exists (`γ < 1`), so the bound is unconditional in `α₀`. -/
theorem sc_N_exists (h γ α₀ : ℝ) (hγ0 : 0 < γ) (hγ1 : γ < 1) :
    ∃ N : ℕ, γ ^ N * α₀ * h ≤ 1 := by
  obtain ⟨N, hN⟩ := exists_pow_lt_of_lt_one (show (0:ℝ) < 1 / (|α₀ * h| + 1) by positivity) hγ1
  refine ⟨N, ?_⟩
  have hp : 0 ≤ γ ^ N := by positivity
  have h1 : γ ^ N * (|α₀ * h| + 1) < 1 := by
    rwa [lt_div_iff₀ (by positivity)] at hN
  have h2 : α₀ * h ≤ |α₀ * h| := le_abs_self _
  have : γ ^ N * (α₀ * h) ≤ γ ^ N * (|α₀ * h| + 1) := mul_le_mul_of_nonneg_left (by linarith) hp
  nlinarith

/-- SC5: without the controller the iterate grows geometrically when `α h > 2`. -/
theorem no_control_diverges (α h x₀ : ℝ) (t : ℕ) :
    |(1 - α * h) ^ t * x₀| = |α * h - 1| ^ t * |x₀| := by
  rw [abs_mul, abs_pow, abs_sub_comm]

end Audit.D1Bounce
