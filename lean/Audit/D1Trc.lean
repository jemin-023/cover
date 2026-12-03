import Mathlib.Data.Real.Basic
import Mathlib.Tactic.Linarith
import Mathlib.Tactic.Positivity
import Mathlib.Tactic.FieldSimp

/-!
# D1 temporal reference clip (TRC), `research/d1/D1_TRC.md`: algebraic core

Per block and round: the in-round clip caps each report at `κ · med` (`med` = median of this round's report norms,
`fedlora.clip_reports`, κ = 2). TRC also caps at `κ · ref`, where `ref` is a reference built from earlier rounds plus
`med`: `cap = min (κ · med) (κ · ref)`. The stored history entry is `min med (κ · ref)`.

Claims covered (κ ≥ 0, norms ≥ 0):
* `cap_le_inround`: TRC never loosens the in-round clip; `cap_le_ref`: the cap is at most `κ · ref`;
* `cap_eq_inround`: with a calm history (`med ≤ ref`) TRC is exactly the in-round clip;
* `clipped_le_cap`: a clipped report has norm `≤ cap` (any number of reporters);
* `two_reporters_nonvacuous`: with two reporters the in-round clip never binds (`Audit.TrustRegion.clip_two_vacuous`),
  but TRC scales the larger report whenever its norm exceeds `κ · ref` (factor `< 1`);
* `stored_le_med`, `stored_le_ref`: the stored entry is at most this round's raw median (so the reference can always
  come down with the reports: no freezing above them) and at most `κ · ref`; `stored_growth`: if `ref ≤ B` then the
  stored entry is `≤ κ · B` (one round raises the stored scale by at most a factor κ).
What is NOT here: any claim about loss, stability or convergence (only checked in the toy model / GPT-2 smoke runs).
-/

namespace Audit.D1Trc

/-- TRC cap for one block -/
noncomputable def cap (κ med ref : ℝ) : ℝ := min (κ * med) (κ * ref)

/-- stored history entry -/
noncomputable def stored (κ med ref : ℝ) : ℝ := min med (κ * ref)

theorem cap_le_inround (κ med ref : ℝ) : cap κ med ref ≤ κ * med := min_le_left _ _

theorem cap_le_ref (κ med ref : ℝ) : cap κ med ref ≤ κ * ref := min_le_right _ _

theorem cap_eq_inround (κ med ref : ℝ) (hκ : 0 ≤ κ) (h : med ≤ ref) : cap κ med ref = κ * med :=
  min_eq_left (mul_le_mul_of_nonneg_left h hκ)

/-- a report of norm `n > 0` scaled by `min 1 (c / n)` has norm at most `c` (for `c ≥ 0`) -/
theorem clipped_le_cap (n c : ℝ) (hn : 0 < n) (hc : 0 ≤ c) : min 1 (c / n) * n ≤ c := by
  have : min 1 (c / n) * n ≤ c / n * n := mul_le_mul_of_nonneg_right (min_le_right _ _) hn.le
  calc min 1 (c / n) * n ≤ c / n * n := this
    _ = c := by field_simp

/-- Two reporters `a ≤ b`: the in-round cap `κ · (a+b)/2` with κ = 2 is `≥ b` (never binds), while the TRC factor of the
larger report is `< 1` as soon as `b > κ · ref`. -/
theorem two_reporters_nonvacuous (a b κ ref : ℝ) (ha : 0 ≤ a) (hab : a ≤ b) (hκ : 0 ≤ κ) (href : 0 ≤ ref)
    (hb : κ * ref < b) : b ≤ 2 * ((a + b) / 2) ∧ min 1 (cap κ ((a + b) / 2) ref / b) < 1 := by
  refine ⟨by linarith, ?_⟩
  have hbpos : 0 < b := lt_of_le_of_lt (mul_nonneg hκ href) hb
  have hc : cap κ ((a + b) / 2) ref < b := lt_of_le_of_lt (cap_le_ref κ _ ref) hb
  have : cap κ ((a + b) / 2) ref / b < 1 := by rw [div_lt_one hbpos]; exact hc
  exact lt_of_le_of_lt (min_le_right _ _) this

theorem stored_le_med (κ med ref : ℝ) : stored κ med ref ≤ med := min_le_left _ _

theorem stored_le_ref (κ med ref : ℝ) : stored κ med ref ≤ κ * ref := min_le_right _ _

theorem stored_growth (κ med ref B : ℝ) (hκ : 0 ≤ κ) (h : ref ≤ B) : stored κ med ref ≤ κ * B :=
  le_trans (stored_le_ref κ med ref) (mul_le_mul_of_nonneg_left h hκ)

end Audit.D1Trc
