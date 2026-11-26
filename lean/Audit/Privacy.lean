import Mathlib.Data.Real.Basic
import Mathlib.Algebra.Order.BigOperators.Ring.Finset
import Mathlib.Algebra.BigOperators.Field
import Mathlib.Algebra.Ring.GeomSum
import Mathlib.Tactic.LinearCombination
import Mathlib.Tactic.FieldSimp
import Mathlib.Tactic.Positivity
import Mathlib.Tactic.Linarith

/-!
# `02_math/13_privacy_secagg.md` (COVER+DC under secure aggregation and differential privacy): algebraic core

Claims covered (doc numbering):
* P1  absent-client ageing of the Kalman variance is a function of metadata only (`age_closed`);
* P2  client-side memory from secure sums: a z-lie is a common shift of the common-gradient estimate
  (`chat_shift`); centred memory keeps `Σ π g (w − ĉ)` equal to minus the sum noise (`centred_invariant`);
* P3  τ̂² from delta-maintained secure sums (`delta_sum`, `weighted_var_identity`);
* P4  the gauge: fixed point with an uncentred correction (`gauge_shift`), pooled λ makes the gauge a secure sum
  (`pooled_gauge`), lagged-gauge error bound (`lagged_gauge_bound`);
* P5  price of pooling λ (`shrink_complete_square`, `pooling_price`);
* P6  DP noise folded into the shrinkage (`dp_optimal_shrink`, `dp_naive_penalty`, `residual_mono`,
  `residual_le_min`, `dc_gain`, `gauge_amplified_lambda`, `kalman_ss_mono`);
* P7  record-level DP: the report and the first-step gradient are functions of the local noisy gradients
  (`path_average`); per-record sensitivity of the report vs the first-step gradient (`first_step_shift`,
  `first_step_shift_le`);
* P8  zCDP budget split between the report and the first-step gradient (`budget_split`, `budget_split_eq`);
* P9  secure aggregation is invariant under transfers between reporters (`secagg_transfer`,
  `secagg_no_attribution`); the DQ cap as a verifiable norm bound (`cap_norm_bound`).

Not formalised: the Gaussian mechanism, zCDP composition and conversion (Bun–Steinke 2016), the hypothesis-testing
reading of DP (Kairouz–Oh–Viswanath 2015), the MMSE property of the Kalman filter, the stochastic-approximation step
from the noisy recursion to its mean field, identifiability by participation patterns (ordinary least squares), and
every numerical claim (`swarm/privacy`). Everything is per coordinate (one eigen-direction, real scalars).
-/

open Finset

namespace Audit.Privacy

/-! ## P1: ageing is metadata -/

/-- Doc P1: `m` absent rounds of the prediction step `P ↦ P + q` give `P₀ + m q`. -/
theorem age_closed (q P0 : ℝ) (m : ℕ) : (fun P => P + q)^[m] P0 = P0 + m * q := by
  induction m generalizing P0 with
  | zero => simp
  | succ n ih =>
    rw [Function.iterate_succ_apply, ih]; push_cast; ring

/-! ## P2: client-side memory from secure sums -/

/-- Doc P2 (S6 under SecAgg): a client `a ∈ s` that adds `b` to its secure-sum input `π_a w_a` moves the common
gradient estimate `ĉ = Σ π w / Σ π` by `π_a b / Σ π`, the same for every reporter.  Added: `Σ_s π ≠ 0`. -/
theorem chat_shift {ι : Type*} [DecidableEq ι] (s : Finset ι) (π w : ι → ℝ) {a : ι} (ha : a ∈ s) (b : ℝ)
    (hπ : ∑ k ∈ s, π k ≠ 0) :
    (∑ k ∈ s, π k * (w k + if k = a then b else 0)) / ∑ k ∈ s, π k
      = (∑ k ∈ s, π k * w k) / ∑ k ∈ s, π k + π a * b / ∑ k ∈ s, π k := by
  have : ∑ k ∈ s, π k * (w k + if k = a then b else 0) = ∑ k ∈ s, π k * w k + π a * b := by
    simp only [mul_add, sum_add_distrib, mul_ite, mul_zero, sum_ite_eq' s a, if_pos ha]
  rw [this, add_div]

/-- Doc P2 (centred memory): with gain weights `c k = π_k g_k`, `Σ c ≠ 0` and the noisy secure sum
`Σ c w + ξ`, the change of the memory sum `Σ c (w − ĉ)` is exactly `−ξ`; without noise the π-sum of the
memories never moves. -/
theorem centred_invariant {ι : Type*} (s : Finset ι) (c w : ι → ℝ) (ξ : ℝ) (hc : ∑ k ∈ s, c k ≠ 0) :
    ∑ k ∈ s, c k * (w k - (∑ j ∈ s, c j * w j + ξ) / ∑ j ∈ s, c j) = -ξ := by
  simp only [mul_sub, sum_sub_distrib, ← sum_mul]
  field_simp
  ring

/-! ## P3: τ̂² from delta-maintained secure sums -/

/-- Doc P3: if only the clients in `s` change their memories (`d' k = d k` off `s`), the server's running
sum `Σ π d` is updated exactly by the secure sum `Σ_{k∈s} π (d' − d)` of the reporters' deltas. -/
theorem delta_sum {ι : Type*} [Fintype ι] (s : Finset ι) (π d d' : ι → ℝ) (hoff : ∀ k ∉ s, d' k = d k) :
    ∑ k, π k * d' k = ∑ k, π k * d k + ∑ k ∈ s, π k * (d' k - d k) := by
  have h1 : ∑ k ∈ s, π k * (d' k - d k) = ∑ k, π k * (d' k - d k) := by
    apply sum_subset (subset_univ s)
    intro k _ hk; rw [hoff k hk]; ring
  rw [h1, ← sum_add_distrib]
  exact sum_congr rfl fun k _ => by ring

/-- Doc P3: with `Σ p = 1`, the weighted spread is `Σ p d² − d̄²`, so `Q` needs only the two secure sums
`Σ π d` and `Σ π d²` (and the public `Σ_seen π`). -/
theorem weighted_var_identity {ι : Type*} (s : Finset ι) (p d : ι → ℝ) (hp : ∑ k ∈ s, p k = 1) :
    ∑ k ∈ s, p k * (d k - ∑ j ∈ s, p j * d j) ^ 2
      = ∑ k ∈ s, p k * d k ^ 2 - (∑ j ∈ s, p j * d j) ^ 2 := by
  set m := ∑ j ∈ s, p j * d j
  have e : ∀ k ∈ s, p k * (d k - m) ^ 2 = p k * d k ^ 2 - 2 * m * (p k * d k) + m ^ 2 * p k :=
    fun k _ => by ring
  rw [sum_congr rfl e, sum_add_distrib, sum_sub_distrib, ← mul_sum, ← mul_sum, hp]
  ring

/-! ## P4: the gauge -/

/-- Doc P4: client `k` runs on `h (x − θ_k) − v_k`; the mean fixed point with normalised weights `ν`
(`Σ ν = 1`) satisfies `h (x − θ*) = −Σ (ν − π) r + Σ π v`, with `θ* = Σ π θ` (`Σ π = 1`),
`δ_k = h (θ* − θ_k)` and residual `r_k = δ_k − v_k`.  So an error `ΔG` in the common (gauge) part of the
corrections moves the fixed point by `ΔG / h`, whatever the weights. -/
theorem gauge_shift {ι : Type*} (s : Finset ι) (ν π θ v : ι → ℝ) (h x : ℝ)
    (hν : ∑ k ∈ s, ν k = 1) (hπ : ∑ k ∈ s, π k = 1)
    (H : ∑ k ∈ s, ν k * (h * (x - θ k) - v k) = 0) :
    h * (x - ∑ k ∈ s, π k * θ k)
      = -∑ k ∈ s, (ν k - π k) * (h * (∑ j ∈ s, π j * θ j - θ k) - v k) + ∑ k ∈ s, π k * v k := by
  set T := ∑ j ∈ s, π j * θ j
  have e1 : ∑ k ∈ s, ν k * (h * (x - θ k) - v k)
      = h * x * ∑ k ∈ s, ν k - h * ∑ k ∈ s, ν k * θ k - ∑ k ∈ s, ν k * v k := by
    rw [mul_sum, mul_sum, ← sum_sub_distrib, ← sum_sub_distrib]
    exact sum_congr rfl fun k _ => by ring
  have e2 : ∑ k ∈ s, (ν k - π k) * (h * (T - θ k) - v k)
      = h * T * ∑ k ∈ s, ν k - h * T * ∑ k ∈ s, π k - h * ∑ k ∈ s, ν k * θ k + h * T
        - ∑ k ∈ s, ν k * v k + ∑ k ∈ s, π k * v k := by
    have ex : ∀ k ∈ s, (ν k - π k) * (h * (T - θ k) - v k) = h * T * ν k - h * T * π k
        - h * (ν k * θ k) + h * (π k * θ k) - ν k * v k + π k * v k := fun k _ => by ring
    rw [sum_congr rfl ex]
    simp only [sum_add_distrib, sum_sub_distrib, ← mul_sum]
    rfl
  rw [e1, hν] at H
  rw [e2, hν, hπ]
  linear_combination H

/-- Doc P4: with one λ for every client the gauge `Σ π λ δ̂` is `λ · Σ π δ̂`, a secure sum. -/
theorem pooled_gauge {ι : Type*} (s : Finset ι) (π d : ι → ℝ) (l : ℝ) :
    ∑ k ∈ s, π k * (l * d k) = l * ∑ k ∈ s, π k * d k := by
  rw [mul_sum]; exact sum_congr rfl fun k _ => by ring

/-- Doc P4: if the server's gauge uses an old `μ_k` instead of the current `λ_k` for the clients in `s`
(absent since their last report), the gauge error is at most `Σ π |λ − μ| |δ̂|`.  Added: `π ≥ 0`. -/
theorem lagged_gauge_bound {ι : Type*} (s : Finset ι) (π l μ d : ι → ℝ) (hπ : ∀ k ∈ s, 0 ≤ π k) :
    |∑ k ∈ s, π k * l k * d k - ∑ k ∈ s, π k * μ k * d k|
      ≤ ∑ k ∈ s, π k * |l k - μ k| * |d k| := by
  rw [← sum_sub_distrib]
  refine (abs_sum_le_sum_abs _ _).trans (sum_le_sum fun k hk => ?_)
  rw [show π k * l k * d k - π k * μ k * d k = π k * (l k - μ k) * d k by ring, abs_mul, abs_mul,
    abs_of_nonneg (hπ k hk)]

/-! ## P5: the price of pooling λ -/

/-- Doc P5 (= `08` T3 by completing the square): `(1−λ)²τ² + λ²V = (τ²+V)(λ − λ*)² + τ²V/(τ²+V)`,
`λ* = τ²/(τ²+V)`.  Added: `τ² + V > 0`. -/
theorem shrink_complete_square {t V l : ℝ} (h : 0 < t + V) :
    (1 - l) ^ 2 * t + l ^ 2 * V = (t + V) * (l - t / (t + V)) ^ 2 + t * V / (t + V) := by
  field_simp
  ring

/-- Doc P5: a pooled λ instead of the per-client `λ*_k` costs exactly `Σ c_k (τ² + V_k)(λ − λ*_k)²` in the
weighted residual (`c_k = (ν̃_k − π_k)²` in the fixed-point excess).  Added: `τ² + V_k > 0`. -/
theorem pooling_price {ι : Type*} (s : Finset ι) (c V : ι → ℝ) {t l : ℝ} (h : ∀ k ∈ s, 0 < t + V k) :
    ∑ k ∈ s, c k * ((1 - l) ^ 2 * t + l ^ 2 * V k)
      = ∑ k ∈ s, c k * (t * V k / (t + V k)) + ∑ k ∈ s, c k * (t + V k) * (l - t / (t + V k)) ^ 2 := by
  rw [← sum_add_distrib]
  refine sum_congr rfl fun k hk => ?_
  rw [shrink_complete_square (h k hk)]; ring

/-! ## P6: DP noise in the shrinkage -/

/-- Doc P6: with DP noise of variance `σ² ≥ 0` added to the memory error `V`, no λ beats
`λ*_DP = τ²/(τ²+V+σ²)`, whose residual is `τ²(V+σ²)/(τ²+V+σ²)`.  Added: `τ² + V > 0`. -/
theorem dp_optimal_shrink {t V σ2 : ℝ} (h : 0 < t + V) (hσ : 0 ≤ σ2) (l : ℝ) :
    t * (V + σ2) / (t + (V + σ2)) ≤ (1 - l) ^ 2 * t + l ^ 2 * (V + σ2) := by
  have h' : 0 < t + (V + σ2) := by linarith
  rw [shrink_complete_square h']
  have : 0 ≤ (t + (V + σ2)) * (l - t / (t + (V + σ2))) ^ 2 := by positivity
  linarith

/-- Doc P6: a DP-naive rule that ignores `σ²` (λ_n = τ²/(τ²+V)) pays exactly
`τ⁴σ⁴ / ((τ²+V)² (τ²+V+σ²))` more than the DP-aware rule.  Added: `τ² + V > 0`, `σ² ≥ 0`. -/
theorem dp_naive_penalty {t V σ2 : ℝ} (h : 0 < t + V) (hσ : 0 ≤ σ2) :
    ((1 - t / (t + V)) ^ 2 * t + (t / (t + V)) ^ 2 * (V + σ2)) - t * (V + σ2) / (t + (V + σ2))
      = t ^ 2 * σ2 ^ 2 / ((t + V) ^ 2 * (t + V + σ2)) := by
  have h' : 0 < t + V + σ2 := by linarith
  have h'' : t + (V + σ2) = t + V + σ2 := by ring
  rw [h'']
  field_simp
  ring

/-- Doc P6: the optimal residual `m(V) = τ²V/(τ²+V)` is non-decreasing in the memory error (so in σ²).
Added: `τ² ≥ 0`, `0 ≤ V₁ ≤ V₂`, `τ² + V₁ > 0`. -/
theorem residual_mono {t V1 V2 : ℝ} (ht : 0 ≤ t) (h1 : 0 ≤ V1) (h12 : V1 ≤ V2) (hp : 0 < t + V1) :
    t * V1 / (t + V1) ≤ t * V2 / (t + V2) := by
  have hp2 : 0 < t + V2 := by linarith
  rw [div_le_div_iff₀ hp hp2]
  nlinarith [mul_nonneg ht ht, mul_le_mul_of_nonneg_left h12 (mul_nonneg ht ht)]

/-- Doc P6 (= `08` T3): the optimal residual is at most both COVER's (`τ²`) and full correction's (`V`).
Added: `τ², V ≥ 0`, `τ² + V > 0`. -/
theorem residual_le_min {t V : ℝ} (ht : 0 ≤ t) (hV : 0 ≤ V) (hp : 0 < t + V) :
    t * V / (t + V) ≤ t ∧ t * V / (t + V) ≤ V := by
  constructor <;> rw [div_le_iff₀ hp] <;> nlinarith [mul_nonneg ht hV, mul_nonneg ht ht, mul_nonneg hV hV]

/-- Doc P6: the gain of DP-aware DC over COVER in the residual is `τ⁴/(τ²+V_DP)`: positive and → 0 as the
noise grows.  Added: `τ² + V > 0`. -/
theorem dc_gain {t V : ℝ} (hp : 0 < t + V) : t - t * V / (t + V) = t ^ 2 / (t + V) := by
  field_simp; ring

/-- Doc P6 (gauge amplification): when the gauge carries noise of variance `Γ` and the offset residuals enter
with total tilt weight `κ = Σ (ν̃ − π)²`, the excess `(1−λ)²τ²κ + λ²(Vκ + Γ)` is minimised at
`τ²κ/(τ²κ + Vκ + Γ) = τ²/(τ² + V + Γ/κ)`: gauge noise counts `1/κ` times (≈ 35 on the GPT-2 law).
Added: `κ > 0`, `τ² + V + Γ/κ ≠ 0`. -/
theorem gauge_amplified_lambda {t V Γ κ : ℝ} (hκ : 0 < κ) (hd : t + V + Γ / κ ≠ 0) :
    t * κ / (t * κ + V * κ + Γ) = t / (t + V + Γ / κ) := by
  have hd' : t * κ + V * κ + Γ ≠ 0 := by
    intro h0; apply hd; field_simp; linarith
  rw [div_eq_div_iff hd' hd]
  field_simp

/-- Doc P6: the steady-state predicted Kalman variance `P` (root of `P² = qP + qR`) is non-decreasing in the
observation noise `R`, so DP noise on the common-gradient estimate raises `V` and lowers `λ`.
Added: `q > 0`, `0 ≤ R₁ ≤ R₂`, `P_i > 0`. -/
theorem kalman_ss_mono {q R1 R2 P1 P2 : ℝ} (hq : 0 < q) (hR1 : 0 ≤ R1) (h12 : R1 ≤ R2)
    (hP1 : 0 < P1) (hP2 : 0 < P2) (e1 : P1 ^ 2 = q * P1 + q * R1) (e2 : P2 ^ 2 = q * P2 + q * R2) :
    P1 ≤ P2 := by
  have hq2 : q ≤ P2 := by nlinarith [mul_nonneg hq.le hR1]
  by_contra hc
  push_neg at hc
  nlinarith [mul_pos (sub_pos.mpr hc) hP2]

/-! ## P7: record-level DP: what the report reveals -/

/-- Doc P7: local SGD `x_{j+1} = x_j − η (g_j + v)` from `x_0 = θ` gives `θ − x_n = η Σ_{j<n} (g_j + v)`. -/
theorem path_sum (θ η v : ℝ) (g x : ℕ → ℝ) (h0 : x 0 = θ) (hs : ∀ j, x (j + 1) = x j - η * (g j + v))
    (n : ℕ) : θ - x n = η * ∑ j ∈ range n, (g j + v) := by
  induction n with
  | zero => simp [h0]
  | succ n ih => rw [hs, sum_range_succ]; linear_combination ih

/-- Doc P7: the report `y = (θ − x_a)/(η a)` is the mean of the (noisy) local gradients plus the public
correction; with `z = g_0` the pair `(y, z)` is a function of the local gradient sequence, so under DP-SGD
(record-level) the extra first-step report is post-processing and costs no privacy.  Added: `η ≠ 0`, `a ≥ 1`. -/
theorem path_average (θ η v : ℝ) (g x : ℕ → ℝ) (h0 : x 0 = θ) (hs : ∀ j, x (j + 1) = x j - η * (g j + v))
    (hη : η ≠ 0) {a : ℕ} (ha : 0 < a) :
    (θ - x a) / (η * a) = (∑ j ∈ range a, g j) / a + v := by
  rw [path_sum θ η v g x h0 hs a, sum_add_distrib, sum_const, card_range, nsmul_eq_mul]
  have ha' : (a : ℝ) ≠ 0 := by exact_mod_cast ha.ne'
  field_simp

/-- Doc P7 (quadratic model, curvature `h`, step `η`): a perturbation `Δ` of the first minibatch gradient changes
the first-step gradient `z` by `Δ` and the summed report `a·y` by `Δ (1 − ηh)^{a−1}`: the direct term `Δ` plus the
downstream terms `h e_j`, `e_j = −ηΔ(1−ηh)^{j−1}`.  With `m = a − 1`. -/
theorem first_step_shift (Δ η h : ℝ) (m : ℕ) :
    Δ + ∑ i ∈ range m, h * (-(η * Δ) * (1 - η * h) ^ i) = Δ * (1 - η * h) ^ m := by
  have g := mul_neg_geom_sum (1 - η * h) m
  have e : ∑ i ∈ range m, h * (-(η * Δ) * (1 - η * h) ^ i)
      = -(Δ * ((1 - (1 - η * h)) * ∑ i ∈ range m, (1 - η * h) ^ i)) := by
    rw [mul_sum, mul_sum, ← sum_neg_distrib]; exact sum_congr rfl fun i _ => by ring
  rw [e, g]; ring

/-- Doc P7: so the per-record sensitivity of the report `y` to the first minibatch is `|Δ|(1−ηh)^{a−1}/a ≤ |Δ|/a`
for `0 ≤ ηh ≤ 2`, against `|Δ|` for `z`: the first-step gradient is `a` times more sensitive. -/
theorem first_step_shift_le (Δ η h : ℝ) (m : ℕ) (h0 : 0 ≤ η * h) (h2 : η * h ≤ 2) :
    |Δ * (1 - η * h) ^ m| ≤ |Δ| := by
  rw [abs_mul, abs_pow]
  have : |1 - η * h| ≤ 1 := abs_le.mpr ⟨by linarith, by linarith⟩
  calc |Δ| * |1 - η * h| ^ m ≤ |Δ| * 1 := by
        apply mul_le_mul_of_nonneg_left _ (abs_nonneg _)
        exact pow_le_one₀ (abs_nonneg _) this
    _ = |Δ| := mul_one _

/-! ## P8: zCDP budget split between `y` and `z` -/

/-- Doc P8 (Sedrakyan / Cauchy–Schwarz): with `P = a u`, `Q = b w` the shares of the zCDP budget given to the
two releases (`u, w` = inverse noise variances, `a, b` = squared sensitivities) and costs `α²/P + β²/Q`
(`α² = aA`, `β² = bB`), the cost is at least `(α + β)²/(P + Q)`.  Added: `P, Q > 0`. -/
theorem budget_split {α β P Q : ℝ} (hP : 0 < P) (hQ : 0 < Q) :
    (α + β) ^ 2 / (P + Q) ≤ α ^ 2 / P + β ^ 2 / Q := by
  rw [div_add_div _ _ hP.ne' hQ.ne', div_le_div_iff₀ (by positivity) (by positivity)]
  nlinarith [sq_nonneg (α * Q - β * P), mul_pos hP hQ]

/-- Doc P8: equality at the split `P : Q = α : β` (the budget share of the z release is `β/(α+β)`).
Added: `α, β > 0`, `P = α c`, `Q = β c`, `c > 0`. -/
theorem budget_split_eq {α β c : ℝ} (hα : 0 < α) (hβ : 0 < β) (hc : 0 < c) :
    α ^ 2 / (α * c) + β ^ 2 / (β * c) = (α + β) ^ 2 / (α * c + β * c) := by
  field_simp

/-! ## P9: what secure aggregation hides -/

/-- Doc P9: moving a perturbation `Δ` from reporter `a` to reporter `k` leaves the secure sum unchanged. -/
theorem secagg_transfer {ι : Type*} [DecidableEq ι] (s : Finset ι) (m : ι → ℝ) {a k : ι} (ha : a ∈ s)
    (hk : k ∈ s) (Δ : ℝ) :
    ∑ i ∈ s, (m i + if i = a then Δ else 0) = ∑ i ∈ s, (m i + if i = k then Δ else 0) := by
  simp only [sum_add_distrib, sum_ite_eq' s a, sum_ite_eq' s k, if_pos ha, if_pos hk]

/-- Doc P9 (no per-round attribution): any server decision `F` that sees only the secure sum takes the same value
in the world where `a` lies by `Δ` and the world where `k` lies by `Δ`; so it flags the honest `a` in the second
world exactly when it flags the liar `a` in the first. -/
theorem secagg_no_attribution {ι O : Type*} [DecidableEq ι] (s : Finset ι) (m : ι → ℝ) {a k : ι}
    (ha : a ∈ s) (hk : k ∈ s) (Δ : ℝ) (F : ℝ → O) :
    F (∑ i ∈ s, (m i + if i = a then Δ else 0)) = F (∑ i ∈ s, (m i + if i = k then Δ else 0)) := by
  rw [secagg_transfer s m ha hk Δ]

/-- Doc P9 (DQ cap under SecAgg): the cap `w ≤ c π` with a clipped report `|y| ≤ C` is the norm bound
`|w y| ≤ c π C` on the secure-sum input, which input validation can check.  Added: `0 ≤ w`. -/
theorem cap_norm_bound {w c π y C : ℝ} (hw : 0 ≤ w) (hcap : w ≤ c * π) (hy : |y| ≤ C) :
    |w * y| ≤ c * π * C := by
  rw [abs_mul, abs_of_nonneg hw]
  exact mul_le_mul hcap hy (abs_nonneg _) (hw.trans hcap)

end Audit.Privacy
