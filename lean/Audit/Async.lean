import Mathlib.Data.Real.Basic
import Mathlib.Data.Real.Sqrt
import Mathlib.Algebra.BigOperators.Ring.Finset
import Mathlib.Algebra.Order.BigOperators.Ring.Finset
import Mathlib.Algebra.BigOperators.Field
import Mathlib.Data.Matrix.Mul
import Mathlib.Analysis.SpecialFunctions.Exp
import Mathlib.Analysis.SpecialFunctions.ExpDeriv
import Mathlib.Analysis.Calculus.Deriv.Mul
import Mathlib.Analysis.Calculus.Deriv.Inv
import Mathlib.Tactic.FieldSimp
import Mathlib.Tactic.Positivity
import Mathlib.Tactic.Linarith
import Mathlib.Tactic.LinearCombination

/-!
# `02_math/11_async_wallclock.md` (Lean transcription of the algebraic core)

Claims covered: B1 (zero of the mean field, per curvature direction), B1a (which tilt), B2 (HT weights, the
variance formulas as algebra, the inflation inequality), B3 (DC fixed point), C1 (mixed-version offset bias),
C2 (staleness-aware gain), A3a (breakpoint rule), A3b (Lambert-W stationary point), A3c (square-root law).

Not formalised (probabilistic / analytic): the renewal theorem λ_k = 1/E[job], the ergodic stochastic-approximation
averaging that turns the async recursion into its mean field, the iid-slot variance model, Polyak averaging.
These enter as the hypotheses below (the weights `w k = c k * Λ k * φ k`, the per-slot moments).
Every theorem lists the hypotheses it adds beyond the doc.
-/

open Finset

namespace Audit.Async

/-! ## B1: zero of the averaged drift, per curvature direction -/

/-- Doc B1 step 4: for positive weights `w k = c_k Λ_k φ̄_k(ηh)`, the zero of `Σ_k w_k (x − θ_k)` is
`x = Σ w_k θ_k / Σ w_k`, i.e. `ω_k = w_k / Σ w`.  Added hypotheses: `s` nonempty, `w k > 0` (doc: positive
rates, weights and `φ̄ > 0` on `(0,2)`). -/
theorem async_fixed_point {ι : Type*} (s : Finset ι) (hs : s.Nonempty) (w θ : ι → ℝ)
    (hw : ∀ k ∈ s, 0 < w k) (x : ℝ) :
    (∑ k ∈ s, w k * (x - θ k) = 0) ↔ x = (∑ k ∈ s, w k * θ k) / ∑ k ∈ s, w k := by
  have hW : 0 < ∑ k ∈ s, w k := Finset.sum_pos hw hs
  have hexp : ∑ k ∈ s, w k * (x - θ k) = x * (∑ k ∈ s, w k) - ∑ k ∈ s, w k * θ k := by
    rw [Finset.mul_sum, ← Finset.sum_sub_distrib]
    exact Finset.sum_congr rfl (fun k _ => by ring)
  rw [hexp, eq_div_iff hW.ne']
  constructor <;> intro h <;> linarith

/-- The fixed-point weights are `ω_k = c_k Λ_k φ_k / Σ_j c_j Λ_j φ_j` and sum to one. -/
theorem fp_weights {ι : Type*} (s : Finset ι) (hs : s.Nonempty) (c Λ φ : ι → ℝ)
    (hpos : ∀ k ∈ s, 0 < c k * Λ k * φ k) :
    ∑ k ∈ s, (c k * Λ k * φ k) / (∑ j ∈ s, c j * Λ j * φ j) = 1 := by
  have hW : 0 < ∑ j ∈ s, c j * Λ j * φ j := Finset.sum_pos hpos hs
  rw [← Finset.sum_div, div_self hW.ne']

/-! ## B1a: which tilt appears -/

/-- Doc B1a (fixed-step jobs): a common step tilt `φ0` cancels, `ω = cΛ / Σ cΛ`.
Added hypotheses: `φ0 > 0`, `Σ cΛ ≠ 0`. -/
theorem fixed_steps_tilt {ι : Type*} (s : Finset ι) (c Λ : ι → ℝ) (φ0 : ℝ) (hφ : 0 < φ0)
    (hS : ∑ j ∈ s, c j * Λ j ≠ 0) (k : ι) :
    c k * Λ k * φ0 / (∑ j ∈ s, c j * Λ j * φ0) = c k * Λ k / ∑ j ∈ s, c j * Λ j := by
  rw [← Finset.sum_mul]
  field_simp

/-- Doc B1a (fixed-time jobs, COVER's allocation): a common report share `Λ0` cancels, `ω = cφ / Σ cφ`.
Added hypotheses: `Λ0 > 0`, `Σ cφ ≠ 0`. -/
theorem fixed_time_tilt {ι : Type*} (s : Finset ι) (c φ : ι → ℝ) (Λ0 : ℝ) (hΛ : 0 < Λ0)
    (hS : ∑ j ∈ s, c j * φ j ≠ 0) (k : ι) :
    c k * Λ0 * φ k / (∑ j ∈ s, c j * Λ0 * φ j) = c k * φ k / ∑ j ∈ s, c j * φ j := by
  have : ∑ j ∈ s, c j * Λ0 * φ j = Λ0 * ∑ j ∈ s, c j * φ j := by
    rw [Finset.mul_sum]; exact Finset.sum_congr rfl (fun j _ => by ring)
  rw [this]
  field_simp

/-! ## B2: Horvitz–Thompson weights and their cost -/

/-- Doc B2 (i): with `c_k = π_k/(M Λ_k)` the fixed-point weights are `π_k φ_k / Σ π_j φ_j` (participation tilt
removed, step tilt kept), and the expected total weight per flush `Σ_k (M Λ_k) c_k` equals `Σ π_k`.
Added hypotheses: `M > 0`, `Λ_k > 0`, `Σ πφ ≠ 0`. -/
theorem ht_weights {ι : Type*} (s : Finset ι) (π Λ φ : ι → ℝ) (M : ℝ) (hM : 0 < M)
    (hΛ : ∀ k ∈ s, 0 < Λ k) (hS : ∑ j ∈ s, π j * φ j ≠ 0) (k : ι) (hk : k ∈ s) :
    (π k / (M * Λ k)) * Λ k * φ k / (∑ j ∈ s, (π j / (M * Λ j)) * Λ j * φ j)
        = π k * φ k / ∑ j ∈ s, π j * φ j
      ∧ ∑ j ∈ s, (M * Λ j) * (π j / (M * Λ j)) = ∑ j ∈ s, π j := by
  have key : ∀ j ∈ s, (π j / (M * Λ j)) * Λ j * φ j = (π j * φ j) / M := by
    intro j hj; have := (hΛ j hj).ne'; field_simp
  constructor
  · rw [key k hk, Finset.sum_congr rfl key, ← Finset.sum_div]
    have := hM.ne'
    field_simp
  · exact Finset.sum_congr rfl (fun j hj => by have := (hΛ j hj).ne'; field_simp)

/-- Doc B2 (ii), the algebra of the iid-slot noise variance: `M Σ_k Λ_k c_k² σ_k²` with HT weights equals
`(1/M) Σ_k π_k² σ_k² / Λ_k`; with equal weights `c = 1/M` it equals `(1/M) Σ_k Λ_k σ_k²`.
Added hypotheses: `M > 0`, `Λ_k > 0`. -/
theorem ht_noise_var {ι : Type*} (s : Finset ι) (π Λ σ2 : ι → ℝ) (M : ℝ) (hM : 0 < M)
    (hΛ : ∀ k ∈ s, 0 < Λ k) :
    M * ∑ k ∈ s, Λ k * (π k / (M * Λ k)) ^ 2 * σ2 k = (1 / M) * ∑ k ∈ s, π k ^ 2 * σ2 k / Λ k
      ∧ M * ∑ k ∈ s, Λ k * (1 / M) ^ 2 * σ2 k = (1 / M) * ∑ k ∈ s, Λ k * σ2 k := by
  constructor
  · rw [Finset.mul_sum, Finset.mul_sum]
    exact Finset.sum_congr rfl (fun k hk => by have := (hΛ k hk).ne'; have := hM.ne'; field_simp)
  · rw [Finset.mul_sum, Finset.mul_sum]
    exact Finset.sum_congr rfl (fun k _ => by have := hM.ne'; field_simp)

/-- Doc B2 (ii): with `π_k = 1/K`, common `σ²`, and `Σ Λ = 1`, the HT/equal variance ratio is
`(1/K²) Σ_k 1/Λ_k`.  Added hypotheses: `σ² > 0`, `K = card s > 0`, `Λ_k > 0`. -/
theorem ht_inflation_eq {ι : Type*} (s : Finset ι) (Λ : ι → ℝ) (σ2 : ℝ) (hσ : 0 < σ2)
    (hK : 0 < s.card) (hΛ : ∀ k ∈ s, 0 < Λ k) (hsum : ∑ k ∈ s, Λ k = 1) :
    (∑ k ∈ s, (1 / (s.card : ℝ)) ^ 2 * σ2 / Λ k) / (∑ k ∈ s, Λ k * σ2)
      = (1 / (s.card : ℝ) ^ 2) * ∑ k ∈ s, 1 / Λ k := by
  have hden : ∑ k ∈ s, Λ k * σ2 = σ2 := by rw [← Finset.sum_mul, hsum, one_mul]
  rw [hden, Finset.mul_sum, Finset.sum_div]
  refine Finset.sum_congr rfl (fun k hk => ?_)
  have := (hΛ k hk).ne'; have := hσ.ne'
  have : (s.card : ℝ) ≠ 0 := by exact_mod_cast hK.ne'
  field_simp

/-- Doc B2 (ii): `(1/K²) Σ 1/Λ_k ≥ 1` when `Σ Λ = 1` (Cauchy–Schwarz; = AM(λ)·AM(1/λ) ≥ 1).
Added hypotheses: `Λ_k > 0`. -/
theorem ht_inflation_ge_one {ι : Type*} (s : Finset ι) (Λ : ι → ℝ) (hK : 0 < s.card)
    (hΛ : ∀ k ∈ s, 0 < Λ k) (hsum : ∑ k ∈ s, Λ k = 1) :
    1 ≤ (1 / (s.card : ℝ) ^ 2) * ∑ k ∈ s, 1 / Λ k := by
  have cs := Finset.sum_mul_sq_le_sq_mul_sq s (fun k => Real.sqrt (Λ k)) (fun k => 1 / Real.sqrt (Λ k))
  have h1 : ∀ k ∈ s, Real.sqrt (Λ k) * (1 / Real.sqrt (Λ k)) = 1 := by
    intro k hk; have := Real.sqrt_pos.mpr (hΛ k hk); field_simp
  have h2 : ∀ k ∈ s, Real.sqrt (Λ k) ^ 2 = Λ k := fun k hk => Real.sq_sqrt (hΛ k hk).le
  have h3 : ∀ k ∈ s, (1 / Real.sqrt (Λ k)) ^ 2 = 1 / Λ k := by
    intro k hk; rw [div_pow, one_pow, h2 k hk]
  rw [Finset.sum_congr rfl h1, Finset.sum_congr rfl h2, Finset.sum_congr rfl h3, hsum, one_mul] at cs
  simp only [Finset.sum_const, nsmul_eq_mul, mul_one] at cs
  have hc : (0 : ℝ) < (s.card : ℝ) ^ 2 := by positivity
  rw [one_div, ← div_eq_inv_mul, le_div_iff₀ hc, one_mul]
  exact cs

/-- Doc B2 (iii): composition variance of the HT total weight under iid slots,
`M (Σ Λ c² − (Σ Λ c)²) = (1/M)(Σ π²/Λ − (Σ π)²)`; with `Σ π = 1` this is `(1/M)(Σ π²/Λ − 1)`.
Added hypotheses: `M > 0`, `Λ_k > 0`. -/
theorem ht_composition_var {ι : Type*} (s : Finset ι) (π Λ : ι → ℝ) (M : ℝ) (hM : 0 < M)
    (hΛ : ∀ k ∈ s, 0 < Λ k) (hπ : ∑ k ∈ s, π k = 1) :
    M * (∑ k ∈ s, Λ k * (π k / (M * Λ k)) ^ 2 - (∑ k ∈ s, Λ k * (π k / (M * Λ k))) ^ 2)
      = (1 / M) * (∑ k ∈ s, π k ^ 2 / Λ k - 1) := by
  have e1 : ∑ k ∈ s, Λ k * (π k / (M * Λ k)) ^ 2 = (1 / M ^ 2) * ∑ k ∈ s, π k ^ 2 / Λ k := by
    rw [Finset.mul_sum]
    exact Finset.sum_congr rfl (fun k hk => by have := (hΛ k hk).ne'; have := hM.ne'; field_simp)
  have e2 : ∑ k ∈ s, Λ k * (π k / (M * Λ k)) = 1 / M := by
    rw [show (1 / M) = (1 / M) * ∑ k ∈ s, π k by rw [hπ, mul_one], Finset.mul_sum]
    exact Finset.sum_congr rfl (fun k hk => by have := (hΛ k hk).ne'; have := hM.ne'; field_simp)
  rw [e1, e2]
  have := hM.ne'
  field_simp

/-! ## B3: DC makes the async fixed point θ* -/

/-- Doc B3: with exact offsets every corrected client targets `θ*`, so the zero of `Σ w_k (x − θ*)` is `θ*`
for any positive weights (any rates, per-report weights, step and staleness laws).
Added hypotheses: `s` nonempty, `w k > 0`. -/
theorem dc_async_fixed_point {ι : Type*} (s : Finset ι) (hs : s.Nonempty) (w : ι → ℝ)
    (hw : ∀ k ∈ s, 0 < w k) (θs x : ℝ) :
    (∑ k ∈ s, w k * (x - θs) = 0) ↔ x = θs := by
  rw [← Finset.sum_mul]
  have hW : 0 < ∑ k ∈ s, w k := Finset.sum_pos hw hs
  constructor
  · intro h; rcases mul_eq_zero.mp h with h | h
    · exact absurd h hW.ne'
    · linarith
  · intro h; rw [h, sub_self, mul_zero]

/-! ## C1: offsets measured at different versions are biased -/

/-- Doc C1: `E z_k = H(θ_s − θ_k)`, `E z_j = H(θ_s' − θ_j)`; the difference is `H(θ_j − θ_k) + H(θ_s − θ_s')`,
unbiased for the offset difference iff `H(θ_s − θ_s') = 0` (same point when `H ≻ 0`). -/
theorem offset_diff_mixed {n : Type*} [Fintype n] (H : Matrix n n ℝ) (θs θs' θk θj : n → ℝ) :
    H.mulVec (θs - θk) - H.mulVec (θs' - θj) = H.mulVec (θj - θk) + H.mulVec (θs - θs') := by
  simp only [Matrix.mulVec_sub]
  abel

/-! ## C2: staleness-aware gain -/

/-- Error variance about `δ_t` of the update `δ̂ + g(e − δ̂)` with `e` measured at `s`:
`X(g) = (1−g)² P_s + g² R + Q_τ`. -/
def staleErr (Ps R Q g : ℝ) : ℝ := (1 - g) ^ 2 * Ps + g ^ 2 * R + Q

/-- Doc C2: `X(g) − X(g*) = (P_s + R)(g − g*)²` with `g* = P_s/(P_s+R)`, so `g*` is the unique minimiser.
Added hypothesis: `P_s + R > 0`. -/
theorem stale_opt {Ps R Q : ℝ} (h : 0 < Ps + R) (g : ℝ) :
    staleErr Ps R Q g - staleErr Ps R Q (Ps / (Ps + R)) = (Ps + R) * (g - Ps / (Ps + R)) ^ 2 := by
  unfold staleErr
  have := h.ne'
  field_simp
  ring

theorem stale_unique {Ps R Q : ℝ} (h : 0 < Ps + R) (g : ℝ) (hg : g ≠ Ps / (Ps + R)) :
    staleErr Ps R Q (Ps / (Ps + R)) < staleErr Ps R Q g := by
  have e := stale_opt (Q := Q) h g
  have : 0 < (Ps + R) * (g - Ps / (Ps + R)) ^ 2 :=
    mul_pos h (by have := sub_ne_zero.mpr hg; positivity)
  linarith

/-- Doc C2: minimum value `X(g*) = P_s R/(P_s+R) + Q_τ`, and in terms of the stored `P_t = P_s + Q_τ`
the posterior `(1 − g*)(P_t − Q_τ) + Q_τ` equals it ("roll back, update, roll forward").
Added hypothesis: `P_s + R > 0`. -/
theorem stale_min {Ps R Q : ℝ} (h : 0 < Ps + R) :
    staleErr Ps R Q (Ps / (Ps + R)) = Ps * R / (Ps + R) + Q
      ∧ (1 - ((Ps + Q) - Q) / ((Ps + Q) - Q + R)) * ((Ps + Q) - Q) + Q = Ps * R / (Ps + R) + Q := by
  have := h.ne'
  constructor
  · unfold staleErr; field_simp; ring
  · simp only [add_sub_cancel_right]; field_simp; ring

/-- Doc C2: the naive gain `g_n = P_t/(P_t+R)` exceeds `g*` by `Q R/((P_s+Q+R)(P_s+R))`.
Added hypotheses: `P_s + R > 0`, `P_s + Q + R > 0`. -/
theorem naive_excess {Ps R Q : ℝ} (h1 : 0 < Ps + R) (h2 : 0 < Ps + Q + R) :
    (Ps + Q) / (Ps + Q + R) - Ps / (Ps + R) = Q * R / ((Ps + Q + R) * (Ps + R)) := by
  have := h1.ne'; have := h2.ne'
  field_simp
  ring

/-- Doc C2: the naive filter is overconfident: its stored variance `P_t R/(P_t+R)` is strictly below its true
error `X(g_n)` when `Q_τ > 0`.  Added hypotheses: `P_s ≥ 0`, `R > 0`, `Q > 0` (doc). -/
theorem naive_overconfident {Ps R Q : ℝ} (hP : 0 ≤ Ps) (hR : 0 < R) (hQ : 0 < Q) :
    (Ps + Q) * R / (Ps + Q + R) < staleErr Ps R Q ((Ps + Q) / (Ps + Q + R)) := by
  have h1 : 0 < Ps + R := by linarith
  have hmin : staleErr Ps R Q (Ps / (Ps + R)) ≤ staleErr Ps R Q ((Ps + Q) / (Ps + Q + R)) := by
    have := stale_opt (Q := Q) h1 ((Ps + Q) / (Ps + Q + R)); nlinarith [sq_nonneg ((Ps + Q) / (Ps + Q + R) - Ps / (Ps + R))]
  rw [(stale_min (Q := Q) h1).1] at hmin
  have h2 : 0 < Ps + Q + R := by linarith
  have key : (Ps + Q) * R / (Ps + Q + R) < Ps * R / (Ps + R) + Q := by
    rw [div_add' _ _ _ h1.ne', div_lt_div_iff₀ h2 h1]
    nlinarith [mul_pos hQ hR, mul_pos hQ h1, mul_nonneg hP hQ.le, mul_pos (mul_pos hQ hQ) h1, sq_nonneg Ps]
  linarith

/-! ## A3: deadline -/

/-- Doc A3a: on a piece where `τ = α + βD`, `(α+βD₂)(D₁+c) − (α+βD₁)(D₂+c) = (D₂ − D₁)(βc − α)`. -/
theorem ratio_cross (α β c D₁ D₂ : ℝ) :
    (α + β * D₂) * (D₁ + c) - (α + β * D₁) * (D₂ + c) = (D₂ - D₁) * (β * c - α) := by ring

/-- Doc A3a: hence `τ/(D+c)` is monotone on the piece: nondecreasing if `βc ≥ α`, nonincreasing if `βc ≤ α`.
Added hypotheses: `D₁ ≤ D₂`, `D₁ + c > 0`. -/
theorem ratio_mono_piece {α β c D₁ D₂ : ℝ} (hD : D₁ ≤ D₂) (hc : 0 < D₁ + c) :
    (β * c ≥ α → (α + β * D₁) / (D₁ + c) ≤ (α + β * D₂) / (D₂ + c))
      ∧ (β * c ≤ α → (α + β * D₂) / (D₂ + c) ≤ (α + β * D₁) / (D₁ + c)) := by
  have hc2 : 0 < D₂ + c := by linarith
  have e := ratio_cross α β c D₁ D₂
  constructor
  · intro h; rw [div_le_div_iff₀ hc hc2]; nlinarith [mul_nonneg (sub_nonneg.mpr hD) (sub_nonneg.mpr h)]
  · intro h; rw [div_le_div_iff₀ hc2 hc]; nlinarith [mul_nonneg (sub_nonneg.mpr hD) (sub_nonneg.mpr h)]

/-- Doc A3b: if `u e^{−u} = e^{−(1+μc)}` and `D* = (u−1)/μ − c`, then `e^{−μD*}(1 + μ(D*+c)) = 1`
(the stationarity condition).  Added hypothesis: `μ ≠ 0`. -/
theorem lambert_condition {μ c u : ℝ} (hμ : μ ≠ 0) (hu : u * Real.exp (-u) = Real.exp (-(1 + μ * c))) :
    Real.exp (-μ * ((u - 1) / μ - c)) * (1 + μ * ((u - 1) / μ - c + c)) = 1 := by
  have e1 : -μ * ((u - 1) / μ - c) = -u + (1 + μ * c) := by field_simp; ring
  have e2 : 1 + μ * ((u - 1) / μ - c + c) = u := by field_simp; ring
  rw [e1, e2, Real.exp_add, mul_comm, ← mul_assoc, hu, ← Real.exp_add]
  simp

/-- Doc A3b: the derivative of `f(D) = (1 − e^{−μD})/(D + c)` vanishes at `D*`.
Added hypotheses: `μ ≠ 0`, `D* + c ≠ 0`. -/
theorem lambert_stationary {μ c u : ℝ} (hμ : μ ≠ 0) (hu : u * Real.exp (-u) = Real.exp (-(1 + μ * c)))
    (hD : (u - 1) / μ - c + c ≠ 0) :
    HasDerivAt (fun D => (1 - Real.exp (-μ * D)) / (D + c)) 0 ((u - 1) / μ - c) := by
  set D := (u - 1) / μ - c with hDdef
  have hnum : HasDerivAt (fun D => 1 - Real.exp (-μ * D)) (μ * Real.exp (-μ * D)) D := by
    have h1 : HasDerivAt (fun D => -μ * D) (-μ) D := by
      simpa using (hasDerivAt_id D).const_mul (-μ)
    have h2 := (h1.exp).const_sub 1
    convert h2 using 1; ring
  have hden : HasDerivAt (fun D => D + c) 1 D := (hasDerivAt_id D).add_const c
  have hq := hnum.div hden hD
  convert hq using 1
  have hc := lambert_condition hμ hu
  rw [← hDdef] at hc
  have h0 : μ * Real.exp (-μ * D) * (D + c) - (1 - Real.exp (-μ * D)) * 1 = 0 := by linear_combination hc
  rw [h0, zero_div]

/-- Doc A3c: `J(D) = (D+c)(A + B/D)`; with `D* = √(cB/A)`, `J(D) − J(D*) = A (D − D*)²/D ≥ 0`.
Added hypotheses: `A, B, c, D > 0` (doc: valid on a piece where the capped set is constant). -/
theorem sqrt_law {A B c D : ℝ} (hA : 0 < A) (hB : 0 < B) (hc : 0 < c) (hD : 0 < D) :
    (D + c) * (A + B / D) - (Real.sqrt (c * B / A) + c) * (A + B / Real.sqrt (c * B / A))
      = A * (D - Real.sqrt (c * B / A)) ^ 2 / D
    ∧ 0 ≤ (D + c) * (A + B / D) - (Real.sqrt (c * B / A) + c) * (A + B / Real.sqrt (c * B / A)) := by
  set r := Real.sqrt (c * B / A) with hr
  have hr0 : 0 < r := Real.sqrt_pos.mpr (by positivity)
  have hr2 : r ^ 2 = c * B / A := Real.sq_sqrt (by positivity)
  have hr2' : A * r ^ 2 = c * B := by rw [hr2]; field_simp
  have hB' : B = A * r ^ 2 / c := by rw [hr2]; field_simp
  have e : (D + c) * (A + B / D) - (r + c) * (A + B / r) = A * (D - r) ^ 2 / D := by
    rw [hB']
    field_simp
    ring
  refine ⟨e, ?_⟩
  rw [e]; positivity

end Audit.Async
