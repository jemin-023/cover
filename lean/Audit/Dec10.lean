import Audit.Strategic
import Mathlib.Analysis.InnerProductSpace.Basic
import Mathlib.Analysis.SpecialFunctions.Pow.Real
import Mathlib.Tactic.Positivity
import Mathlib.Tactic.Linarith
import Mathlib.Tactic.NormNum
import Mathlib.Tactic.Ring
import Mathlib.Tactic.Abel
import Mathlib.Tactic.FieldSimp

/-!
# Derivations still marked [derived, Lean pending] after the 2026-12-10 merges (checked 2026-12-10)

* `two_world_avg`, `two_world_max` — gap audit `research/2026-12-03_gap_audit/theory.md` T-F5 (A): flipping the
  uncovered clients' offsets leaves every report (hence the estimate `ĝ`) unchanged, so for every rule and every
  realised `S`: `max(err(S), err(−S)) ≥ ½(err(S)+err(−S)) = ‖ĝ − A‖² + ‖S‖² ≥ ‖S‖²`, with
  `err(±S) = ‖ĝ − (A ± S)‖²`. Only the norm identity and the inequalities are formalised; "reports are unchanged
  by the flip" is the doc's modelling step (the estimate is the same vector in both worlds).
* `tau_floor_composed` — `02_math/12_strategic_clients.md` Thm S4(c): the robust `τ̂²` floor composed from
  `Strategic.spread_lower` (the attacker cannot push the spread `Q` below the honest part) and a winsorised attacker
  noise term (`N_a ≤ p_a(1−p_a)V_med`, the doc's hypothesis), divided by `D = 1 − Σp² > 0`.
* `p7c_rho_ratio`, `p7c_eps_ratio`, `sqrt07_bounds` — `02_math/13_privacy_secagg.md` P7c arithmetic: zCDP linear
  in the number of data accesses gives a record-level `ρ` ratio of `0.70` for `0.70·s` accesses vs `s`, and in the
  regime `ε = 2√(ρ L)` the `ε` ratio is `√0.70 ∈ (0.836, 0.837)` (doc: "≈ ×0.84"). The randomised rounding
  `⌊ρs + u⌋` (mean `ρs`) and the zCDP composition theorem itself are cited, not formalised.
-/

open Finset BigOperators

namespace Audit.Dec10

/-! ## A. Two-world bound (gap audit T-F5 (A)) -/

section TwoWorld

variable {E : Type*} [NormedAddCommGroup E] [InnerProductSpace ℝ E]

/-- `‖x − S‖² + ‖x + S‖² = 2(‖x‖² + ‖S‖²)` (parallelogram law). -/
theorem two_world_sum (x S : E) : ‖x - S‖ ^ 2 + ‖x + S‖ ^ 2 = 2 * (‖x‖ ^ 2 + ‖S‖ ^ 2) := by
  rw [norm_sub_sq_real, norm_add_sq_real]
  ring

/-- T-F5 (A), the equality: with `err(±S) = ‖ĝ − (A ± S)‖²`, `½(err(S) + err(−S)) = ‖ĝ − A‖² + ‖S‖²`. -/
theorem two_world_avg (g A S : E) :
    (‖g - (A + S)‖ ^ 2 + ‖g - (A - S)‖ ^ 2) / 2 = ‖g - A‖ ^ 2 + ‖S‖ ^ 2 := by
  have h1 : g - (A + S) = (g - A) - S := by abel
  have h2 : g - (A - S) = (g - A) + S := by abel
  rw [h1, h2, two_world_sum]
  ring

/-- T-F5 (A), the bound: for every estimate `ĝ` (any rule), `max(err(S), err(−S)) ≥ ½(err(S)+err(−S)) ≥ ‖S‖²`. -/
theorem two_world_max (g A S : E) :
    ‖S‖ ^ 2 ≤ (‖g - (A + S)‖ ^ 2 + ‖g - (A - S)‖ ^ 2) / 2 ∧
      (‖g - (A + S)‖ ^ 2 + ‖g - (A - S)‖ ^ 2) / 2 ≤ max (‖g - (A + S)‖ ^ 2) (‖g - (A - S)‖ ^ 2) := by
  have havg := two_world_avg g A S
  have h0 : 0 ≤ ‖g - A‖ ^ 2 := sq_nonneg _
  have hl := le_max_left (‖g - (A + S)‖ ^ 2) (‖g - (A - S)‖ ^ 2)
  have hr := le_max_right (‖g - (A + S)‖ ^ 2) (‖g - (A - S)‖ ^ 2)
  constructor
  · linarith
  · linarith

/-- Corollary used in the doc's wording: `max(err(S), err(−S)) ≥ ‖S‖²`. -/
theorem two_world_floor (g A S : E) : ‖S‖ ^ 2 ≤ max (‖g - (A + S)‖ ^ 2) (‖g - (A - S)‖ ^ 2) := by
  obtain ⟨h1, h2⟩ := two_world_max g A S
  linarith

end TwoWorld

/-! ## B. Robust `τ̂²` floor (12 Thm S4(c)), composed -/

/-- Thm S4(c): `τ̂² = (Q − N_h − N_a)/D` with `Q` the full weighted spread, `N_h` the honest clients' noise term,
`N_a` the attacker's (winsorised) noise term. If `N_a ≤ p_a(1−p_a)V_med` and `D > 0`, then
`τ̂² ≥ (H − N_h − p_a(1−p_a)V_med)/D`, where `H` is the honest spread about the honest mean
(`Strategic.spread_lower`: `H ≤ Q`). Added: `D > 0` (the doc's `1 − Σp² > 0`, i.e. at least two reporters),
`Σp = 1`, `0 ≤ p_a < 1`. -/
theorem tau_floor_composed {ι : Type*} [Fintype ι] [DecidableEq ι] (p δ : ι → ℝ) (a : ι)
    (hp : ∑ k, p k = 1) (hpa0 : 0 ≤ p a) (hpa1 : p a < 1) (Nh Na Vmed D : ℝ) (hD : 0 < D)
    (hNa : Na ≤ p a * (1 - p a) * Vmed) :
    (∑ j ∈ univ.erase a, p j * (δ j - (∑ i ∈ univ.erase a, p i * δ i) / (1 - p a)) ^ 2
        - Nh - p a * (1 - p a) * Vmed) / D
      ≤ (∑ k, p k * (δ k - ∑ j, p j * δ j) ^ 2 - Nh - Na) / D := by
  have hH := Audit.Strategic.spread_lower p δ a hp hpa0 hpa1
  rw [div_le_div_iff_of_pos_right hD]
  linarith

/-! ## C. Privacy arithmetic (13 P7c) -/

/-- zCDP is linear in the number of data accesses: `0.70·s` accesses vs `s` at the same per-access `ρ₁` give a
record-level ratio of exactly `0.70`. -/
theorem p7c_rho_ratio (s ρ₁ : ℝ) (hs : 0 < s) (hρ : 0 < ρ₁) : ((0.70 * s) * ρ₁) / (s * ρ₁) = 0.70 := by
  rw [div_eq_iff (mul_ne_zero hs.ne' hρ.ne')]
  ring

/-- In the regime `ε = 2√(ρ L)`, scaling `ρ` by `0.70` scales `ε` by `√0.70`. -/
theorem p7c_eps_ratio (ρ L : ℝ) (hρ : 0 ≤ ρ) (hL : 0 ≤ L) :
    2 * Real.sqrt (0.70 * ρ * L) = Real.sqrt 0.70 * (2 * Real.sqrt (ρ * L)) := by
  have h : (0.70 : ℝ) * ρ * L = 0.70 * (ρ * L) := by ring
  rw [h, Real.sqrt_mul (by norm_num) (ρ * L)]
  ring

/-- `√0.70 ∈ (0.836, 0.837)`: the doc's "ε ≈ ×0.84". -/
theorem sqrt07_bounds : (0.836 : ℝ) < Real.sqrt 0.70 ∧ Real.sqrt 0.70 < 0.837 := by
  constructor
  · have h := Real.sqrt_lt_sqrt (by norm_num : (0 : ℝ) ≤ 0.836 ^ 2) (by norm_num : (0.836 : ℝ) ^ 2 < 0.70)
    rwa [Real.sqrt_sq (by norm_num : (0 : ℝ) ≤ 0.836)] at h
  · have h := Real.sqrt_lt_sqrt (by norm_num : (0 : ℝ) ≤ 0.70) (by norm_num : (0.70 : ℝ) < 0.837 ^ 2)
    rwa [Real.sqrt_sq (by norm_num : (0 : ℝ) ≤ 0.837)] at h

end Audit.Dec10
