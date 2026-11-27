import Mathlib.Data.Real.Basic
import Mathlib.Tactic.Linarith
import Mathlib.Tactic.Positivity
import Mathlib.Tactic.FieldSimp

/-!
# LM8 server trust region (`03_design/algorithm_spec.md` §3a, `code/results/lm/prereg_lm8.md`): algebraic core

Claims covered:
* the 2×median report clip is vacuous with two reporters: for norms `a, b ≥ 0`, the median of two values is their
  mean and `max a b ≤ 2 · ((a + b) / 2)` (`clip_two_vacuous`), so neither report is ever scaled;
* the trust-region factor `f = min 1 (cap / u)` gives an accepted update norm `f · u ≤ cap` (`tr_accepted_le_cap`),
  never larger than the proposed one (`tr_accepted_le_u`), and leaves it unchanged when `u ≤ cap` (`tr_inactive`).
-/

namespace Audit.TrustRegion

/-- With two reporters the 2×median cap is at least the larger report norm (median of two = mean). -/
theorem clip_two_vacuous (a b : ℝ) (ha : 0 ≤ a) (hb : 0 ≤ b) : max a b ≤ 2 * ((a + b) / 2) := by
  rcases le_total a b with h | h
  · rw [max_eq_right h]; linarith
  · rw [max_eq_left h]; linarith

/-- The accepted update norm `min 1 (cap/u) · u` never exceeds the cap. -/
theorem tr_accepted_le_cap (u cap : ℝ) (hu : 0 < u) (hc : 0 ≤ cap) : min 1 (cap / u) * u ≤ cap := by
  have : min 1 (cap / u) * u ≤ cap / u * u := mul_le_mul_of_nonneg_right (min_le_right _ _) hu.le
  calc min 1 (cap / u) * u ≤ cap / u * u := this
    _ = cap := by field_simp

/-- The trust region only shrinks the update. -/
theorem tr_accepted_le_u (u cap : ℝ) (hu : 0 ≤ u) : min 1 (cap / u) * u ≤ u := by
  calc min 1 (cap / u) * u ≤ 1 * u := mul_le_mul_of_nonneg_right (min_le_left _ _) hu
    _ = u := one_mul u

/-- Inside the trust region the update is unchanged (factor 1). -/
theorem tr_inactive (u cap : ℝ) (hu : 0 < u) (h : u ≤ cap) : min 1 (cap / u) = 1 := by
  apply min_eq_left
  rw [le_div_iff₀ hu]; linarith

end Audit.TrustRegion
