import Mathlib.Data.Real.Basic
import Mathlib.Tactic.FieldSimp
import Mathlib.Tactic.Positivity
import Mathlib.Tactic.Linarith
import Mathlib.Tactic.NormNum
import Mathlib.Tactic.Ring
import Mathlib.Tactic.LinearCombination

/-!
# D4 (research/d4/theory.md): weak-device compute allocation

* §1 cost model of a GPT-2 small FFA-LoRA training step (per token MACs) as a function of the backprop depth `d` and
  the LoRA rank `r`, and the upload size of a report;
* §2 (R2) stationary variance of the server recursion, (R4) the weight identity and the per-direction inclusion rule.

Only the algebraic core is formalised. The random-effects expectation in (R3) and the Monte-Carlo agreement are
numerically checked (`research/d4/toy_rank.out`).
-/

namespace Audit.D4

/-! ## §1 Cost model (same formula as `code/lm/fedlora.macs_per_token`, SEQ 128, D 768, V 50257, L 12) -/

/-- Per-token MACs of one training step with backprop through the top `d` layers, LoRA rank `r`. -/
noncomputable def macs (d r : ℝ) : ℝ :=
  12 * (12 * 768 * 768 + 2 * 128 * 768 + r * (11 * 768)) + 2 * (768 * 50257)
    + d * (12 * 768 * 768 + 4 * 128 * 768 + 2 * r * (11 * 768))

/-- Upload bytes of one report: float32 B blocks of `d` layers, each `(2304 + 768 + 768) × r`. -/
noncomputable def up (d r : ℝ) : ℝ := 4 * d * r * 3840

/-- Top-only (2 layers) costs between 0.703 and 0.704 of a full-depth step (`C_RATIO_MACS = 0.7035`). -/
theorem cost_top_full_ratio : 0.703 * macs 12 8 < macs 2 8 ∧ macs 2 8 < 0.704 * macs 12 8 := by
  unfold macs; constructor <;> norm_num

/-- Rank is not a compute knob: rank 2 instead of 8 at full depth saves less than 1 % of the step. -/
theorem cost_rank_small : macs 12 8 - macs 12 2 < 0.01 * macs 12 8 ∧ macs 12 2 < macs 12 8 := by
  unfold macs; constructor <;> norm_num

/-- Any depth `2 ≤ d ≤ 12` buys at most `1/0.703` (< 1.43) times the full-depth step count:
`0.703 · macs 12 r ≤ macs d r` for `r ∈ [0, 8]`. -/
theorem cost_depth_gain_bound (d r : ℝ) (hd : 2 ≤ d) (hr0 : 0 ≤ r) (hr : r ≤ 8) :
    0.703 * macs 12 r ≤ macs d r := by
  unfold macs; nlinarith [mul_nonneg (sub_nonneg.2 hd) hr0]

/-- Full depth uploads 6× top-only; rank 2 uploads a quarter of rank 8. -/
theorem up_ratios : up 12 8 = 6 * up 2 8 ∧ up 12 8 = 4 * up 12 2 := by
  unfold up; constructor <;> ring

/-! ## §2 Per-direction inclusion rule -/

/-- (R2) Stationary variance of `θ⁺ = (1 − γh)θ − γ Σ w_k ξ_k`: if `V = (1−γh)² V + γ² s` with `γ > 0`, `h > 0`,
`γh < 2`, then `V = γ s / (h (2 − γh))`. -/
theorem stationary_variance (γ h s V : ℝ) (hγ : 0 < γ) (hh : 0 < h) (hs : γ * h < 2)
    (hV : V = (1 - γ * h) ^ 2 * V + γ ^ 2 * s) : V = γ * s / (h * (2 - γ * h)) := by
  have h2 : 0 < 2 - γ * h := by linarith
  have hne : h * (2 - γ * h) ≠ 0 := by positivity
  rw [eq_div_iff hne]
  have : V * (γ * h * (2 - γ * h)) = γ ^ 2 * s := by linear_combination hV
  have hγne : γ ≠ 0 := hγ.ne'
  apply mul_left_cancel₀ hγne
  linear_combination this

/-- (R4) weight identity: excluding the `m` weak clients under uniform `π` (`K = S + m`), the squared weight
distance is `S (1/S − 1/K)² + m (1/K)² = m / (K S)`. -/
theorem weight_gap (S m : ℝ) (hS : 0 < S) (hm : 0 ≤ m) :
    S * (1 / S - 1 / (S + m)) ^ 2 + m * (1 / (S + m)) ^ 2 = m / ((S + m) * S) := by
  have hK : 0 < S + m := by linarith
  field_simp
  ring

/-- (R4) inclusion rule. With `c = γ/(h(2−γh)) > 0`, uniform weights, `K = S + m`, per-client report variances `σs`
(strong) and `σw` (weak) and heterogeneity variance `τ ≥ 0` (all are variances), the stationary excess (without the
common factor `h/2`) is `E_in = c (S σs + m σw)/K²` when the weak clients report the direction and
`E_ex = τ m/(K S) + c σs / S` when they do not. Including them is better iff `σw < (K/S) τ / c + (1 + K/S) σs`. -/
theorem inclusion_rule (S m c τ σs σw : ℝ) (hS : 0 < S) (hm : 0 < m) (hc : 0 < c) :
    c * (S * σs + m * σw) / (S + m) ^ 2 < τ * m / ((S + m) * S) + c * σs / S ↔
      σw < (S + m) / S * τ / c + (1 + (S + m) / S) * σs := by
  have hK : 0 < S + m := by linarith
  have key : τ * m / ((S + m) * S) + c * σs / S - c * (S * σs + m * σw) / (S + m) ^ 2
      = m * c / (S + m) ^ 2 * ((S + m) / S * τ / c + (1 + (S + m) / S) * σs - σw) := by
    field_simp
    ring
  have hf : 0 < m * c / (S + m) ^ 2 := by positivity
  constructor
  · intro h
    have h1 : 0 < m * c / (S + m) ^ 2 * ((S + m) / S * τ / c + (1 + (S + m) / S) * σs - σw) := by
      rw [← key]; linarith
    have := (pos_iff_pos_of_mul_pos h1).1 hf
    linarith
  · intro h
    have h1 : 0 < m * c / (S + m) ^ 2 * ((S + m) / S * τ / c + (1 + (S + m) / S) * σs - σw) :=
      mul_pos hf (by linarith)
    rw [← key] at h1; linarith

/-- (R4) threshold form: including is better iff `τ > τ* = (σw − (1 + K/S) σs) · c S / K`. -/
theorem inclusion_threshold (S m c τ σs σw : ℝ) (hS : 0 < S) (hm : 0 < m) (hc : 0 < c) :
    c * (S * σs + m * σw) / (S + m) ^ 2 < τ * m / ((S + m) * S) + c * σs / S ↔
      (σw - (1 + (S + m) / S) * σs) * c * S / (S + m) < τ := by
  rw [inclusion_rule S m c τ σs σw hS hm hc]
  have hK : 0 < S + m := by linarith
  have e : (σw - (1 + (S + m) / S) * σs) * c * S / (S + m) < τ ↔
      σw - (1 + (S + m) / S) * σs < τ * (S + m) / (c * S) := by
    rw [div_lt_iff₀ hK, lt_div_iff₀ (by positivity)]
    constructor <;> intro h <;> nlinarith
  rw [e]
  have : (S + m) / S * τ / c = τ * (S + m) / (c * S) := by field_simp
  rw [this]
  constructor <;> intro h <;> linarith

end Audit.D4
