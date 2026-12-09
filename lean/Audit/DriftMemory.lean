import Mathlib.Data.Real.Basic
import Mathlib.Data.Real.Sqrt
import Mathlib.Algebra.BigOperators.Ring.Finset
import Mathlib.Algebra.Order.BigOperators.Ring.Finset
import Mathlib.Algebra.BigOperators.Field
import Mathlib.Algebra.BigOperators.Fin
import Mathlib.Data.Matrix.Basic
import Mathlib.LinearAlgebra.Matrix.Trace
import Mathlib.Analysis.SpecificLimits.Basic
import Mathlib.Tactic.FieldSimp
import Mathlib.Tactic.Positivity
import Mathlib.Tactic.Linarith
import Mathlib.Tactic.LinearCombination
import Mathlib.Tactic.NormNum

/-!
# `02_math/09_drift_aware_memory.md` (Lean transcription of the algebraic core)

Claims covered: K1 steady state, K1a, K2, K3 (core), K4 (core), K5, the τ̂² moment identity of K1 step 5,
the observation-noise formula of §1, and the erratum of K1 step 5.  Probabilistic content (that the
Kalman recursion is the MMSE filter, the mean-value theorem in integral form, independence of noises,
Monte-Carlo agreement) is NOT formalised; expectations are replaced by their covariance-algebra
form (`second_moment_trace`, `tau_moment`), which is exact by bilinearity of expectation.

Each theorem is preceded by the doc statement and a list of hypotheses added beyond the doc.
-/

open Finset
open scoped Matrix

namespace Audit.DriftMemory

/-! ## K1 steady state: P² − qP − qR = 0, gain, V* = K*R -/

/-- Doc (K1 steady state): the predicted variance solves `P² − qP − qR = 0`, `P* = (q + √(q²+4qR))/2`,
and it is the fixed point of the Riccati map `P ↦ PR/(P+R) + q`.
Added hypotheses: `q > 0`, `R > 0` (doc: variances; `q = 0` is the M0 case, excluded here). -/
theorem ss_quadratic {q R P : ℝ} (hq : 0 < q) (hR : 0 < R)
    (hP : P = (q + Real.sqrt (q ^ 2 + 4 * q * R)) / 2) :
    0 < P ∧ P ^ 2 - q * P - q * R = 0 ∧ P = P * R / (P + R) + q := by
  have hnn : 0 ≤ q ^ 2 + 4 * q * R := by positivity
  have hs : Real.sqrt (q ^ 2 + 4 * q * R) ^ 2 = q ^ 2 + 4 * q * R := Real.sq_sqrt hnn
  have hs0 : 0 ≤ Real.sqrt (q ^ 2 + 4 * q * R) := Real.sqrt_nonneg _
  have hPpos : 0 < P := by rw [hP]; positivity
  have hquad : P ^ 2 - q * P - q * R = 0 := by
    rw [hP]; linear_combination (1 / 4) * hs
  refine ⟨hPpos, hquad, ?_⟩
  have : P + R ≠ 0 := by positivity
  field_simp
  linear_combination hquad

/-- The positive root of the Riccati equation is unique (so "the steady state" is well defined). -/
theorem ss_unique {q R P : ℝ} (hq : 0 < q) (hR : 0 < R) (hP : 0 < P)
    (hquad : P ^ 2 - q * P - q * R = 0) :
    P = (q + Real.sqrt (q ^ 2 + 4 * q * R)) / 2 := by
  have hnn : 0 ≤ q ^ 2 + 4 * q * R := by positivity
  have h : Real.sqrt (q ^ 2 + 4 * q * R) = 2 * P - q := by
    rw [show q ^ 2 + 4 * q * R = (2 * P - q) ^ 2 by linear_combination (-4) * hquad]
    exact Real.sqrt_sq (by nlinarith [mul_pos hq hR])
  rw [h]; ring

/-- Doc (K1 steady state): with `r = q/R`, `K* = P/(P+R) = (−r + √(r²+4r))/2`, `K*²/(1−K*) = r`,
`V* = (1−K*)P* = K*R`, `P* = K*R/(1−K*)`, and `0 < K* < 1`.
Added hypotheses: `q, R > 0`. -/
theorem ss_gain {q R P r K : ℝ} (hq : 0 < q) (hR : 0 < R)
    (hP : P = (q + Real.sqrt (q ^ 2 + 4 * q * R)) / 2) (hr : r = q / R) (hK : K = P / (P + R)) :
    K = (-r + Real.sqrt (r ^ 2 + 4 * r)) / 2 ∧ K ^ 2 / (1 - K) = r ∧ (1 - K) * P = K * R ∧
      P = K * R / (1 - K) ∧ 0 < K ∧ K < 1 := by
  obtain ⟨hPpos, hquad, -⟩ := ss_quadratic hq hR hP
  have hPR : 0 < P + R := by positivity
  have h1K : 1 - K = R / (P + R) := by rw [hK]; field_simp; ring
  have h1Kpos : 0 < 1 - K := by rw [h1K]; positivity
  have hrpos : 0 < r := by rw [hr]; positivity
  refine ⟨?_, ?_, ?_, ?_, ?_, ?_⟩
  · -- closed form
    have hnn : 0 ≤ q ^ 2 + 4 * q * R := by positivity
    have hs : Real.sqrt (q ^ 2 + 4 * q * R) ^ 2 = q ^ 2 + 4 * q * R := Real.sq_sqrt hnn
    have hs0 : 0 ≤ Real.sqrt (q ^ 2 + 4 * q * R) := Real.sqrt_nonneg _
    have hsq : Real.sqrt (r ^ 2 + 4 * r) = Real.sqrt (q ^ 2 + 4 * q * R) / R := by
      have : r ^ 2 + 4 * r = (Real.sqrt (q ^ 2 + 4 * q * R) / R) ^ 2 := by
        rw [div_pow, hs, hr]; field_simp
      rw [this]; exact Real.sqrt_sq (by positivity)
    rw [hsq, hK, hr, hP]
    generalize Real.sqrt (q ^ 2 + 4 * q * R) = s at hs hs0 ⊢
    have hRne : R ≠ 0 := hR.ne'
    have hden : (q + s) / 2 + R ≠ 0 := by
      have : 0 < (q + s) / 2 + R := by positivity
      exact this.ne'
    field_simp
    linear_combination (-1) * hs
  · rw [div_eq_iff h1Kpos.ne', hr, hK]
    have : P + R ≠ 0 := hPR.ne'
    field_simp
    linear_combination R * hquad
  · rw [h1K]; rw [hK]; field_simp
  · rw [h1K, hK]; field_simp
  · rw [hK]; positivity
  · rw [hK, div_lt_one hPR]; linarith

/-- Doc (K1 steady state, "Check: r = 0.5 gives P* = R, K* = 0.5"): `K = 1/2` has `K²/(1−K) = 1/2`. -/
example : (1 / 2 : ℝ) ^ 2 / (1 - 1 / 2) = 1 / 2 := by norm_num

/-! ## K1a: what the gain floor g got wrong -/

/-- Doc (K1a): the constant-gain recursion `V ← (1−g)²V + g²R` has fixed point `V_run = gR/(2−g)`, and it
is the only fixed point.
Added hypotheses: `0 < g < 1`, `R > 0` (uniqueness only needs `0 < g < 2`). -/
theorem gainfloor_V {g R : ℝ} (hg0 : 0 < g) (hg1 : g < 1) (hR : 0 < R) :
    (g * R / (2 - g) = (1 - g) ^ 2 * (g * R / (2 - g)) + g ^ 2 * R) ∧
    (∀ V : ℝ, V = (1 - g) ^ 2 * V + g ^ 2 * R → V = g * R / (2 - g)) := by
  have h2 : (2 - g) ≠ 0 := by linarith
  refine ⟨?_, ?_⟩
  · field_simp; ring
  · intro V hV
    rw [eq_div_iff h2]
    have : V * (g * (2 - g)) = g ^ 2 * R := by linear_combination hV
    have hg : g ≠ 0 := hg0.ne'
    apply mul_left_cancel₀ hg
    linear_combination this

/-- Doc (K1a): `P*/V_run = (2−g)/(1−g)` with `P* = gR/(1−g)`, `V_run = gR/(2−g)`.
Added hypotheses: `0 < g < 1`, `R > 0`. -/
theorem gainfloor_ratio {g R : ℝ} (hg0 : 0 < g) (hg1 : g < 1) (hR : 0 < R) :
    (g * R / (1 - g)) / (g * R / (2 - g)) = (2 - g) / (1 - g) := by
  have h1 : (1 - g) ≠ 0 := by linarith
  have h2 : (2 - g) ≠ 0 := by linarith
  have : g * R ≠ 0 := by positivity
  field_simp

/-- Doc (K1a): "if the offsets drift with `q = g²R/(1−g)` (the drift for which `g` is optimal), the true
predicted error variance is `P* = gR/(1−g)`": the Riccati steady state for that `q` is exactly `gR/(1−g)`,
and the steady-state gain is `g`.
Added hypotheses: `0 < g < 1`, `R > 0`. -/
theorem gainfloor_Pstar {g R q : ℝ} (hg0 : 0 < g) (hg1 : g < 1) (hR : 0 < R)
    (hq : q = g ^ 2 * R / (1 - g)) :
    (q + Real.sqrt (q ^ 2 + 4 * q * R)) / 2 = g * R / (1 - g) ∧
    (g * R / (1 - g)) / (g * R / (1 - g) + R) = g := by
  have h1 : (1 - g) ≠ 0 := by linarith
  have h1p : 0 < 1 - g := by linarith
  have hqpos : 0 < q := by rw [hq]; positivity
  have hP : 0 < g * R / (1 - g) := by positivity
  have hquad : (g * R / (1 - g)) ^ 2 - q * (g * R / (1 - g)) - q * R = 0 := by
    rw [hq]; field_simp; ring
  refine ⟨(ss_unique hqpos hR hP hquad).symm, ?_⟩
  have : g * R / (1 - g) + R = R / (1 - g) := by field_simp; ring
  rw [this]; field_simp

/-- Doc (K1a numbers): the factor is `3` at `g = 1/2` and `≈ 2` at `g = 1/20` (`39/19 ≈ 2.05`). -/
example : (2 - (1 / 2 : ℝ)) / (1 - 1 / 2) = 3 := by norm_num
example : (2 - (1 / 20 : ℝ)) / (1 - 1 / 20) = 39 / 19 := by norm_num

/-- Doc (§6): with 5 equal reporters `R = 0.8 s²`, so `-k0.5` (`q = 0.5 s²`) has `r = q/R = 5/8` and steady-state
gain `K* = (√185 − 5)/16 ≈ 0.538`, strictly above `1/2` (this theorem proves only `K* > 1/2`; the closed form and the
bounds `0.5375 < K* < 0.5377` are `Audit.ReviewDrift.k05_closed_form`, `k05_bounds`, `k05_gain`).
History: an earlier doc claimed `-k0.5` has "the same steady-state gain as `-g0.5`"; corrected, it is the same only
when `R = s²`. -/
theorem k05_gain_gt_half {K : ℝ} (h0 : 0 < K) (h1 : K < 1) (h : K ^ 2 / (1 - K) = 5 / 8) :
    1 / 2 < K := by
  have h1K : 0 < 1 - K := by linarith
  rw [div_eq_iff h1K.ne'] at h
  by_contra hle
  push_neg at hle
  nlinarith

/-! ## K5: constant-gain error variance and its optimality -/

/-- Doc (K5): `X(g) = ((1−g)²q + g²R)/(g(2−g))` is the fixed point of `X = (1−g)²(X+q) + g²R`, and the only one.
Added hypotheses: `0 < g < 2` (doc: a gain; `g ≤ 1` in practice). -/
theorem constgain_X {g q R : ℝ} (hg0 : 0 < g) (hg2 : g < 2) :
    (((1 - g) ^ 2 * q + g ^ 2 * R) / (g * (2 - g))
        = (1 - g) ^ 2 * (((1 - g) ^ 2 * q + g ^ 2 * R) / (g * (2 - g)) + q) + g ^ 2 * R) ∧
    (∀ X : ℝ, X = (1 - g) ^ 2 * (X + q) + g ^ 2 * R →
        X = ((1 - g) ^ 2 * q + g ^ 2 * R) / (g * (2 - g))) := by
  have h2 : (2 - g) ≠ 0 := by linarith
  have hg : g ≠ 0 := hg0.ne'
  have hd : g * (2 - g) ≠ 0 := mul_ne_zero hg h2
  refine ⟨?_, ?_⟩
  · field_simp; ring
  · intro X hX
    rw [eq_div_iff hd]
    linear_combination hX

/-- Doc (K5 optimality): with `0<K<1`, `q = K²R/(1−K)`, `X(g) − K·R = R(g−K)²/((1−K)g(2−g)) ≥ 0`,
so `X(g) ≥ X(K) = K R`, with equality iff `g = K`.
Added hypotheses: `R > 0`, `0 < g < 2`. -/
theorem constgain_opt {K g q R : ℝ} (hK0 : 0 < K) (hK1 : K < 1) (hR : 0 < R)
    (hq : q = K ^ 2 * R / (1 - K)) (hg0 : 0 < g) (hg2 : g < 2) :
    ((1 - g) ^ 2 * q + g ^ 2 * R) / (g * (2 - g)) - K * R
        = R * (g - K) ^ 2 / ((1 - K) * (g * (2 - g))) ∧
    K * R ≤ ((1 - g) ^ 2 * q + g ^ 2 * R) / (g * (2 - g)) ∧
    ((1 - K) ^ 2 * q + K ^ 2 * R) / (K * (2 - K)) = K * R ∧
    (((1 - g) ^ 2 * q + g ^ 2 * R) / (g * (2 - g)) = K * R ↔ g = K) := by
  have h1K : 0 < 1 - K := by linarith
  have h2g : 0 < 2 - g := by linarith
  have h2K : 0 < 2 - K := by linarith
  have hd : 0 < g * (2 - g) := by positivity
  have key : ((1 - g) ^ 2 * q + g ^ 2 * R) / (g * (2 - g)) - K * R
        = R * (g - K) ^ 2 / ((1 - K) * (g * (2 - g))) := by
    rw [hq]; field_simp; ring
  have hnn : 0 ≤ R * (g - K) ^ 2 / ((1 - K) * (g * (2 - g))) := by positivity
  refine ⟨key, by linarith, ?_, ?_⟩
  · rw [hq]; field_simp; ring
  · constructor
    · intro h
      have h0 : R * (g - K) ^ 2 / ((1 - K) * (g * (2 - g))) = 0 := by linarith
      rw [div_eq_zero_iff] at h0
      rcases h0 with h0 | h0
      · have : (g - K) ^ 2 = 0 := by
          rcases mul_eq_zero.mp h0 with h | h
          · exact absurd h hR.ne'
          · exact h
        have := pow_eq_zero_iff (two_ne_zero) |>.mp this
        linarith
      · exact absurd h0 (by positivity)
    · intro h; subst h
      have := key
      simp at this
      linarith

/-- Doc (K5, "minimised at `g = K*(q/R)` of K1"): combining K1 and K5. For `q, R > 0` with
`P* = (q+√(q²+4qR))/2`, `K* = P*/(P*+R)`, every gain `0<g<2` has `X(g) ≥ K*R`, with equality iff `g = K*`.
Added hypotheses: `q, R > 0`, `0 < g < 2`. -/
theorem constgain_min_at_Kstar {q R P K g : ℝ} (hq : 0 < q) (hR : 0 < R)
    (hP : P = (q + Real.sqrt (q ^ 2 + 4 * q * R)) / 2) (hK : K = P / (P + R))
    (hg0 : 0 < g) (hg2 : g < 2) :
    K * R ≤ ((1 - g) ^ 2 * q + g ^ 2 * R) / (g * (2 - g)) ∧
    (((1 - g) ^ 2 * q + g ^ 2 * R) / (g * (2 - g)) = K * R ↔ g = K) := by
  obtain ⟨-, hr, -, -, hK0, hK1⟩ := ss_gain (r := q / R) hq hR hP rfl hK
  have h1K : 0 < 1 - K := by linarith
  have hq' : q = K ^ 2 * R / (1 - K) := by
    rw [eq_div_iff h1K.ne']
    rw [div_eq_iff h1K.ne'] at hr
    field_simp at hr
    linarith
  obtain ⟨-, h2, -, h4⟩ := constgain_opt hK0 hK1 hR hq' hg0 hg2
  exact ⟨h2, h4⟩

/-! ## K2: continuous ageing -/

/-- `λ(m) = τ²/(τ² + V + m q)`: shrinkage after `m` absent rounds with constant drift `q`. -/
noncomputable def lam (τ2 V q m : ℝ) : ℝ := τ2 / (τ2 + V + m * q)

/-- Doc (K2): `λ` is antitone in the number of absent rounds `m` (real `m ≥ 0`; the natural-number
version is `ageing_antitone_nat`).
Added hypotheses: `q ≥ 0` (weaker than the doc's `q>0`), `τ² > 0`, `V ≥ 0`. -/
theorem ageing_antitone {τ2 V q : ℝ} (hτ : 0 < τ2) (hV : 0 ≤ V) (hq : 0 ≤ q) :
    AntitoneOn (lam τ2 V q) (Set.Ici 0) := by
  intro a ha b hb hab
  have ha' : 0 ≤ a := ha
  unfold lam
  apply div_le_div_of_nonneg_left hτ.le (by positivity)
  nlinarith [mul_le_mul_of_nonneg_right hab hq]

theorem ageing_antitone_nat {τ2 V q : ℝ} (hτ : 0 < τ2) (hV : 0 ≤ V) (hq : 0 ≤ q) :
    Antitone (fun m : ℕ => lam τ2 V q m) := by
  intro a b hab
  exact ageing_antitone hτ hV hq (Set.mem_Ici.mpr (Nat.cast_nonneg a))
    (Set.mem_Ici.mpr (Nat.cast_nonneg b)) (by exact_mod_cast hab)

/-- Doc (K2): `λ(m) ≤ τ²/(m q)` for `m > 0` ("decays like `τ̂²/(mq)`").
Added hypotheses: `q > 0`, `m > 0`. -/
theorem ageing_bound {τ2 V q m : ℝ} (hτ : 0 < τ2) (hV : 0 ≤ V) (hq : 0 < q) (hm : 0 < m) :
    lam τ2 V q m ≤ τ2 / (m * q) := by
  unfold lam
  apply div_le_div_of_nonneg_left hτ.le (by positivity)
  linarith

/-- Doc (K2): `λ_k → 0` as the absent-round count `m → ∞` (constant `q > 0`). -/
theorem ageing_tendsto {τ2 V q : ℝ} (hτ : 0 < τ2) (hV : 0 ≤ V) (hq : 0 < q) :
    Filter.Tendsto (fun m : ℕ => lam τ2 V q m) Filter.atTop (nhds 0) := by
  have h0 : Filter.Tendsto (fun m : ℕ => (τ2 / q) / (m : ℝ)) Filter.atTop (nhds 0) :=
    tendsto_const_div_atTop_nhds_zero_nat (τ2 / q)
  refine squeeze_zero' (Filter.Eventually.of_forall fun m => ?_) ?_ h0
  · unfold lam; positivity
  · filter_upwards [Filter.eventually_ge_atTop 1] with m hm
    have hm' : (0 : ℝ) < m := by exact_mod_cast hm
    calc lam τ2 V q m ≤ τ2 / (m * q) := ageing_bound hτ hV hq hm'
      _ = (τ2 / q) / (m : ℝ) := by field_simp

/-- Doc (K2): `λ(m) = λ(0)/2 ⇔ m q = τ² + V`, so `m_½ = (τ²+V)/q`.
Added hypotheses: `τ² > 0`, `V ≥ 0`, `q > 0`, `m ≥ 0` (real `m`; the doc's `m_½` need not be an integer). -/
theorem ageing_half {τ2 V q m : ℝ} (hτ : 0 < τ2) (hV : 0 ≤ V) (hq : 0 < q) (hm : 0 ≤ m) :
    lam τ2 V q m = lam τ2 V q 0 / 2 ↔ m * q = τ2 + V := by
  unfold lam
  have h1 : 0 < τ2 + V + m * q := by positivity
  have h2 : 0 < τ2 + V + 0 * q := by positivity
  rw [div_eq_iff h1.ne']
  have : τ2 / (τ2 + V + 0 * q) / 2 * (τ2 + V + m * q) = τ2 * (τ2 + V + m * q) / (2 * (τ2 + V)) := by
    field_simp; ring
  rw [this, eq_div_iff (by positivity)]
  constructor
  · intro h
    have : τ2 * (2 * (τ2 + V)) = τ2 * (τ2 + V + m * q) := by linarith
    have := mul_left_cancel₀ hτ.ne' this
    linarith
  · intro h
    rw [show τ2 + V + m * q = 2 * (τ2 + V) by linarith]

/-- Doc (K2, non-constant `q`): with absent-round drifts `q_r ≥ 0`, `λ = τ²/(τ² + V + Σ_{r<m} q_r)` is
antitone in `m`. -/
theorem ageing_antitone_seq {τ2 V : ℝ} (hτ : 0 < τ2) (hV : 0 ≤ V) (q : ℕ → ℝ) (hq : ∀ r, 0 ≤ q r) :
    Antitone (fun m : ℕ => τ2 / (τ2 + V + ∑ r ∈ range m, q r)) := by
  intro a b hab
  have hsum : ∑ r ∈ range a, q r ≤ ∑ r ∈ range b, q r :=
    Finset.sum_le_sum_of_subset_of_nonneg (range_mono hab) (fun i _ _ => hq i)
  have h0 : 0 ≤ ∑ r ∈ range a, q r := Finset.sum_nonneg fun i _ => hq i
  show τ2 / (τ2 + V + ∑ r ∈ range b, q r) ≤ τ2 / (τ2 + V + ∑ r ∈ range a, q r)
  apply div_le_div_of_nonneg_left hτ.le (by positivity)
  linarith

/-! ## K3 core: isotropic second moment -/

/-- Doc (K3 proof): `E‖A u‖² = tr(A E[uu^T] A^T)`; for `E[uu^T] = c·I` (c = 1/D): `tr(A (c I) A^T) = c ‖A‖_F²`.
Added hypotheses: none. -/
theorem iso_trace {n D : ℕ} (A : Matrix (Fin n) (Fin D) ℝ) (c : ℝ) :
    Matrix.trace (A * (c • (1 : Matrix (Fin D) (Fin D) ℝ)) * Aᵀ) = c * ∑ i, ∑ j, A i j ^ 2 := by
  rw [Matrix.mul_smul, Matrix.mul_one, Matrix.smul_mul, Matrix.trace_smul]
  simp [Matrix.trace, Matrix.mul_apply, sq, smul_eq_mul]

/-- Doc (K3 proof, first equality): for a finite law `(p_s, u_s)`, `E‖A u‖² = tr(A E[uu^T] A^T)`, where
`E[uu^T] = Σ_s p_s u_s u_s^T`.  (This is bilinearity of expectation, written for a finite sample space.)
Added hypotheses: none. -/
theorem second_moment_trace {n D S : ℕ} (A : Matrix (Fin n) (Fin D) ℝ) (p : Fin S → ℝ)
    (u : Fin S → Fin D → ℝ) :
    ∑ s, p s * ∑ i, (∑ j, A i j * u s j) ^ 2
      = Matrix.trace (A * (∑ s, p s • Matrix.vecMulVec (u s) (u s)) * Aᵀ) := by
  have inner : ∀ i : Fin n, ∑ s, p s * (∑ j, A i j * u s j) ^ 2
      = ∑ j, ∑ k, A i j * A i k * ∑ s, p s * (u s j * u s k) := by
    intro i
    have step : ∀ s, p s * (∑ j, A i j * u s j) ^ 2
        = ∑ j, ∑ k, p s * ((A i j * u s j) * (A i k * u s k)) := by
      intro s
      rw [sq, Finset.sum_mul_sum, Finset.mul_sum]
      refine Finset.sum_congr rfl fun j _ => ?_
      rw [Finset.mul_sum]
    simp_rw [step]
    rw [Finset.sum_comm]
    refine Finset.sum_congr rfl fun j _ => ?_
    rw [Finset.sum_comm]
    refine Finset.sum_congr rfl fun k _ => ?_
    rw [Finset.mul_sum]
    exact Finset.sum_congr rfl fun s _ => by ring
  calc ∑ s, p s * ∑ i, (∑ j, A i j * u s j) ^ 2
      = ∑ i, ∑ s, p s * (∑ j, A i j * u s j) ^ 2 := by
        simp_rw [Finset.mul_sum]; rw [Finset.sum_comm]
    _ = ∑ i, ∑ j, ∑ k, A i j * A i k * ∑ s, p s * (u s j * u s k) :=
        Finset.sum_congr rfl fun i _ => inner i
    _ = _ := by
        simp only [Matrix.trace, Matrix.diag, Matrix.mul_apply, Matrix.sum_apply, Matrix.smul_apply,
          Matrix.vecMulVec_apply, Matrix.transpose_apply, smul_eq_mul]
        refine Finset.sum_congr rfl fun i _ => ?_
        simp only [Finset.sum_mul]
        refine Finset.sum_congr rfl fun j _ => ?_
        refine Finset.sum_congr rfl fun k _ => ?_
        have hc : ∑ c, p c * (u c k * u c j) = ∑ s, p s * (u s j * u s k) :=
          Finset.sum_congr rfl fun c _ => by ring
        rw [hc]; ring

/-- Doc (K3): for a finite law of directions `u_s` (weights `p_s`) with `E[uu^T] = I/D`, and a movement
`Δθ = ‖Δθ‖·u` (`nrm = ‖Δθ‖`), the drift `w = A Δθ` satisfies
`E‖w‖²/D_l = κ·M`, with `κ = ‖A‖_F²/D_l` (`D_l = n` rows of block `l`) and `M = ‖Δθ‖²/D`.
Added hypotheses: `D > 0`, `n > 0` (division); the isotropy hypothesis `E[uu^T] = I/D` is the doc's own
assumption (stated as `hu`). -/
theorem drift_variance_K3 {n D S : ℕ} (hn : 0 < n) (hD : 0 < D) (A : Matrix (Fin n) (Fin D) ℝ)
    (p : Fin S → ℝ) (u : Fin S → Fin D → ℝ) (nrm : ℝ)
    (hu : ∑ s, p s • Matrix.vecMulVec (u s) (u s) = (1 / (D : ℝ)) • (1 : Matrix (Fin D) (Fin D) ℝ)) :
    (∑ s, p s * ∑ i, (∑ j, A i j * (nrm * u s j)) ^ 2) / n
      = ((∑ i, ∑ j, A i j ^ 2) / n) * (nrm ^ 2 / D) := by
  have h1 : ∑ s, p s * ∑ i, (∑ j, A i j * (nrm * u s j)) ^ 2
      = nrm ^ 2 * ∑ s, p s * ∑ i, (∑ j, A i j * u s j) ^ 2 := by
    rw [Finset.mul_sum]
    refine Finset.sum_congr rfl fun s _ => ?_
    have : ∀ i : Fin n, (∑ j, A i j * (nrm * u s j)) ^ 2 = nrm ^ 2 * (∑ j, A i j * u s j) ^ 2 := by
      intro i
      rw [← mul_pow]
      congr 1
      rw [Finset.mul_sum]
      exact Finset.sum_congr rfl fun j _ => by ring
    simp_rw [this]
    rw [← Finset.mul_sum]; ring
  rw [h1, second_moment_trace, hu, iso_trace]
  field_simp

/-! ## K4 core: method-of-moments ratio -/

/-- Doc (K4): `κ̂ = N/D` is the pooled ratio `(Σ w_i num_i)/(Σ w_i den_i)`; if every report has
`num_i = κ·den_i` (the expected-value identity `E[d²] − R − R' = κ ΣM`) then the pooled ratio is exactly `κ`
(whatever the nonnegative forgetting weights `w_i`, e.g. `ρ^age`).
Added hypotheses: `Σ w_i den_i > 0` (denominator); `w_i ≥ 0` is not needed (dropped). -/
theorem pooled_ratio {ι : Type*} (s : Finset ι) (w num den : ι → ℝ) (κ : ℝ)
    (hden : 0 < ∑ i ∈ s, w i * den i) (h : ∀ i ∈ s, num i = κ * den i) :
    (∑ i ∈ s, w i * num i) / (∑ i ∈ s, w i * den i) = κ := by
  have : ∑ i ∈ s, w i * num i = κ * ∑ i ∈ s, w i * den i := by
    rw [Finset.mul_sum]
    exact Finset.sum_congr rfl fun i hi => by rw [h i hi]; ring
  rw [this, mul_div_assoc, div_self hden.ne', mul_one]

/-- Doc (K4, truncation `κ̂ = max(0, N/D)`): when the true `κ ≥ 0` the truncation does not change the
exact ratio. Added hypotheses: as `pooled_ratio`, plus `κ ≥ 0` (the doc: κ is a squared norm). -/
theorem pooled_ratio_trunc {ι : Type*} (s : Finset ι) (w num den : ι → ℝ) (κ : ℝ) (hκ : 0 ≤ κ)
    (hden : 0 < ∑ i ∈ s, w i * den i) (h : ∀ i ∈ s, num i = κ * den i) :
    max 0 ((∑ i ∈ s, w i * num i) / (∑ i ∈ s, w i * den i)) = κ := by
  rw [pooled_ratio s w num den κ hden h]; exact max_eq_right hκ

/-- Doc (K4): "the drift `κ Σ_{r=t'}^{t−1} M_r`": a sum of per-round variances `κ M_r` is `κ` times the sum
of the `M_r` (so the denominator accumulator `Σ M_r` is the right regressor). -/
theorem drift_sum {t' t : ℕ} (κ : ℝ) (M : ℕ → ℝ) :
    ∑ r ∈ Finset.Ico t' t, κ * M r = κ * ∑ r ∈ Finset.Ico t' t, M r := by
  rw [Finset.mul_sum]

/-! ## K1 step 5 and §1: pooled τ̂², observation noise -/

/-- `Σ_k p_k (x_k − x̄)²` with `x̄ = Σ_j p_j x_j` (the spread `Q` of `swarm/bayes`). -/
noncomputable def spread {K : ℕ} (p x : Fin K → ℝ) : ℝ := ∑ k, p k * (x k - ∑ j, p j * x j) ^ 2

theorem spread_expand {K : ℕ} (p x : Fin K → ℝ) (hp : ∑ k, p k = 1) :
    spread p x = ∑ k, p k * x k ^ 2 - (∑ k, p k * x k) ^ 2 := by
  unfold spread
  set a := ∑ j, p j * x j with ha
  have : ∀ k, p k * (x k - a) ^ 2 = p k * x k ^ 2 - 2 * a * (p k * x k) + a ^ 2 * p k := by
    intro k; ring
  simp_rw [this]
  rw [Finset.sum_add_distrib, Finset.sum_sub_distrib, ← Finset.mul_sum, ← Finset.mul_sum, hp, ← ha]
  ring

/-- Second-moment form of the spread's expectation: `Σ_k p_k C_kk − Σ_i Σ_j p_i p_j C_ij`. -/
noncomputable def Qexp {K : ℕ} (p : Fin K → ℝ) (C : Fin K → Fin K → ℝ) : ℝ :=
  ∑ k, p k * C k k - ∑ i, ∑ j, p i * p j * C i j

/-- Doc (K1 step 5, "E Q = …"), first half: for a finite law `(w_ω)` and `x_k = m + y_k` (common mean `m`),
`E[Q] = Σ p_k C_kk − ΣΣ p_i p_j C_ij` with `C_ij = E[y_i y_j]`.  (Expectation is `Σ_ω w_ω ·`.)
Added hypotheses: `Σ p = 1`; common mean `m` (the doc: errors "around δ_{k,t}", offsets iid). -/
theorem tau_moment_law {K Ω : ℕ} (p : Fin K → ℝ) (hp : ∑ k, p k = 1) (w : Fin Ω → ℝ) (m : ℝ)
    (y : Fin Ω → Fin K → ℝ) :
    ∑ ω, w ω * spread p (fun k => m + y ω k)
      = Qexp p (fun i j => ∑ ω, w ω * (y ω i * y ω j)) := by
  have shift : ∀ ω, spread p (fun k => m + y ω k) = spread p (y ω) := by
    intro ω
    unfold spread
    have : ∑ j, p j * (m + y ω j) = m + ∑ j, p j * y ω j := by
      simp_rw [mul_add]; rw [Finset.sum_add_distrib, ← Finset.sum_mul, hp]; ring
    simp_rw [this]
    refine Finset.sum_congr rfl fun k _ => ?_
    ring
  simp_rw [shift, spread_expand _ _ hp]
  unfold Qexp
  have e1 : ∀ ω, (∑ k, p k * y ω k) ^ 2 = ∑ i, ∑ j, p i * p j * (y ω i * y ω j) := by
    intro ω
    rw [sq, Finset.sum_mul_sum]
    refine Finset.sum_congr rfl fun i _ => Finset.sum_congr rfl fun j _ => by ring
  simp_rw [e1, mul_sub, Finset.sum_sub_distrib]
  congr 1
  · simp_rw [Finset.mul_sum]
    rw [Finset.sum_comm]
    refine Finset.sum_congr rfl fun k _ => ?_
    exact Finset.sum_congr rfl fun ω _ => by ring
  · simp_rw [Finset.mul_sum]
    rw [Finset.sum_comm]
    refine Finset.sum_congr rfl fun i _ => ?_
    rw [Finset.sum_comm]
    refine Finset.sum_congr rfl fun j _ => ?_
    exact Finset.sum_congr rfl fun ω _ => by ring

/-- Doc (K1 step 5): for independent errors, `C_ij = δ_ij (τ² + V_i)`, and
`E Q = (1 − Σ p²) τ² + Σ p_k (1 − p_k) V_k`.  Added hypotheses: `Σ p = 1`. -/
theorem tau_moment_diag {K : ℕ} (p : Fin K → ℝ) (hp : ∑ k, p k = 1) (τ2 : ℝ) (V : Fin K → ℝ) :
    Qexp p (fun i j => if i = j then τ2 + V i else 0)
      = (1 - ∑ k, p k ^ 2) * τ2 + ∑ k, p k * (1 - p k) * V k := by
  unfold Qexp
  have e : ∀ i, ∑ j, p i * p j * (if i = j then τ2 + V i else 0) = p i ^ 2 * (τ2 + V i) := by
    intro i
    simp [Finset.sum_ite_eq, sq]
  simp_rw [e, if_true]
  have : ∑ k, p k * (τ2 + V k) - ∑ i, p i ^ 2 * (τ2 + V i)
      = ∑ k, (p k * (1 - p k) * τ2 + p k * (1 - p k) * V k) := by
    rw [← Finset.sum_sub_distrib]
    exact Finset.sum_congr rfl fun k _ => by ring
  rw [this, Finset.sum_add_distrib, ← Finset.sum_mul]
  have h2 : ∑ k, p k * (1 - p k) = 1 - ∑ k, p k ^ 2 := by
    simp_rw [mul_sub, mul_one, Finset.sum_sub_distrib, hp, sq]
  rw [h2]

/-- Doc (K1 step 5): the pooled form `τ̂² = [Q − Σ p(1−p)V]/(1 − Σp²)` is unbiased before truncation:
if `E Q` has the form above, `(E Q − Σ p_k(1−p_k)V_k)/(1 − Σp²) = τ²`.
Added hypotheses: `Σ p = 1`, `1 − Σp² ≠ 0` (see `one_sub_sq_pos`: it holds iff at least two reporters). -/
theorem tau_unbiased {K : ℕ} (p : Fin K → ℝ) (hp : ∑ k, p k = 1) (hden : 1 - ∑ k, p k ^ 2 ≠ 0)
    (τ2 : ℝ) (V : Fin K → ℝ) :
    (Qexp p (fun i j => if i = j then τ2 + V i else 0) - ∑ k, p k * (1 - p k) * V k)
      / (1 - ∑ k, p k ^ 2) = τ2 := by
  rw [tau_moment_diag p hp]
  field_simp
  ring

/-- For `p` in the simplex with every `p_k < 1` (at least two reporters), `1 − Σp² > 0`. -/
theorem one_sub_sq_pos {K : ℕ} (p : Fin K → ℝ) (hp0 : ∀ k, 0 ≤ p k) (hp : ∑ k, p k = 1)
    (hlt : ∀ k, p k < 1) : 0 < 1 - ∑ k, p k ^ 2 := by
  have hex : ∃ k, 0 < p k := by
    by_contra h
    push_neg at h
    have : ∑ k, p k ≤ 0 := Finset.sum_nonpos fun k _ => h k
    linarith
  obtain ⟨k0, hk0⟩ := hex
  have : ∑ k, p k ^ 2 < ∑ k, p k := by
    apply Finset.sum_lt_sum
    · intro k _
      have := hp0 k; have := hlt k
      nlinarith
    · exact ⟨k0, Finset.mem_univ _, by have := hlt k0; nlinarith⟩
  linarith

/-- Doc (K1 step 5, erratum): using `P_k = V_k + q` (same `q` for all clients of the block) in the pooled
`τ̂²` instead of `V_k` lowers it by exactly `q` ("biased low by about q": it is exactly `q`).
Added hypotheses: `Σ p = 1`, `1 − Σp² ≠ 0`. -/
theorem tau_bias_eq_q {K : ℕ} (p : Fin K → ℝ) (hp : ∑ k, p k = 1) (hden : 1 - ∑ k, p k ^ 2 ≠ 0)
    (Q q : ℝ) (V : Fin K → ℝ) :
    (Q - ∑ k, p k * (1 - p k) * (V k + q)) / (1 - ∑ k, p k ^ 2)
      = (Q - ∑ k, p k * (1 - p k) * V k) / (1 - ∑ k, p k ^ 2) - q := by
  have h2 : ∑ k, p k * (1 - p k) = 1 - ∑ k, p k ^ 2 := by
    simp_rw [mul_sub, mul_one, Finset.sum_sub_distrib, hp, sq]
  have h3 : ∑ k, p k * (1 - p k) * (V k + q) = ∑ k, p k * (1 - p k) * V k + q * (1 - ∑ k, p k ^ 2) := by
    simp_rw [mul_add, Finset.sum_add_distrib, ← Finset.sum_mul, h2]; ring
  rw [h3]
  field_simp
  ring

/-- Doc (§1): `R_{k} = Var(ε_k − Σ_j p_j ε_j) = s²(1 − 2p_k + Σ p_j²)` for independent equal-variance noises:
the squared coefficients `Σ_j (δ_kj − p_j)²` equal `1 − 2p_k + Σp²`, and
`ΣΣ a_i a_j C_ij = s² Σ a_i²` for `C = s² I`.  Added hypotheses: `Σ p = 1`. -/
theorem obs_noise {K : ℕ} (p : Fin K → ℝ) (hp : ∑ k, p k = 1) (k : Fin K) (s2 : ℝ) :
    ∑ i, ∑ j, ((if i = k then 1 else 0) - p i) * ((if j = k then 1 else 0) - p j)
        * (if i = j then s2 else 0)
      = s2 * (1 - 2 * p k + ∑ j, p j ^ 2) := by
  have e : ∀ i, ∑ j, ((if i = k then (1:ℝ) else 0) - p i) * ((if j = k then (1:ℝ) else 0) - p j)
        * (if i = j then s2 else 0) = ((if i = k then (1:ℝ) else 0) - p i) ^ 2 * s2 := by
    intro i
    simp [Finset.sum_ite_eq, sq]
  simp_rw [e]
  have : ∀ i, ((if i = k then (1:ℝ) else 0) - p i) ^ 2 * s2
      = s2 * ((if i = k then (1:ℝ) else 0) - 2 * (if i = k then p i else 0) + p i ^ 2) := by
    intro i
    by_cases h : i = k
    · simp [h]; ring
    · simp [h]; ring
  simp_rw [this, ← Finset.mul_sum, Finset.sum_add_distrib, Finset.sum_sub_distrib, ← Finset.mul_sum]
  simp [Finset.sum_ite_eq]

/-- Doc (§1): with 5 equal clients `R = 0.8 s²`. -/
example : (1 - 2 * (1 / 5 : ℝ) + ∑ _j : Fin 5, (1 / 5 : ℝ) ^ 2) = 4 / 5 := by
  simp; norm_num

/-- Doc (§1, lone reporter): if the reporter set is `{k}` (`p_k = 1`, `p_j = 0` for `j ≠ k`; then `Σp = 1`
automatically), then (a) `e_k = z_k − ĉ = δ̂_k` for every `z` (`ĉ = Σ_j p_j (z_j − δ̂_j)`), so the
measurement carries no information; (b) the observation-noise variance `s²(1 − 2p_k + Σp²)` is `0`, and
so is the full covariance form of `obs_noise`.
Added hypotheses: none beyond the definition of a lone reporter. -/
theorem lone_reporter {K : ℕ} (p z dh : Fin K → ℝ) (k : Fin K) (hk : p k = 1)
    (hz : ∀ j, j ≠ k → p j = 0) (s2 : ℝ) :
    z k - ∑ j, p j * (z j - dh j) = dh k ∧
    s2 * (1 - 2 * p k + ∑ j, p j ^ 2) = 0 ∧
    ∑ i, ∑ j, ((if i = k then (1 : ℝ) else 0) - p i) * ((if j = k then (1 : ℝ) else 0) - p j)
        * (if i = j then s2 else 0) = 0 := by
  have hsum : ∑ j, p j = 1 := by
    rw [Finset.sum_eq_single k (fun j _ hj => hz j hj) (fun h => absurd (Finset.mem_univ k) h), hk]
  have hsq : ∑ j, p j ^ 2 = 1 := by
    rw [Finset.sum_eq_single k (fun j _ hj => by rw [hz j hj]; ring)
      (fun h => absurd (Finset.mem_univ k) h), hk]; norm_num
  have hc : ∑ j, p j * (z j - dh j) = z k - dh k := by
    rw [Finset.sum_eq_single k (fun j _ hj => by rw [hz j hj]; ring)
      (fun h => absurd (Finset.mem_univ k) h), hk]; ring
  have hb : s2 * (1 - 2 * p k + ∑ j, p j ^ 2) = 0 := by rw [hk, hsq]; ring
  refine ⟨by rw [hc]; ring, hb, ?_⟩
  rw [obs_noise p hsum k s2]; exact hb

end Audit.DriftMemory
