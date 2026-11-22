import Mathlib.Data.Real.Basic
import Mathlib.Data.Real.Sqrt
import Mathlib.Algebra.Order.Chebyshev
import Mathlib.Algebra.BigOperators.Ring.Finset
import Mathlib.Algebra.Order.BigOperators.Ring.Finset
import Mathlib.Algebra.Field.GeomSum
import Mathlib.Algebra.Order.Ring.GeomSum
import Mathlib.Algebra.Polynomial.Degree.Operations
import Mathlib.Tactic.FieldSimp
import Mathlib.Tactic.Positivity
import Mathlib.Tactic.Linarith

/-!
# `swarm/optim/theory.md` (O1–O9) and `02_math/08` (T1–T3): algebraic/deterministic cores in Lean.

Faithfulness record per theorem in the docstring; every added hypothesis is a finding.
-/

open Finset

namespace Audit.Optim

/-- `S_a(x) = Σ_{i<a} u^i`, `u = 1−x` (theory.md §0 "Filter"). -/
noncomputable def S (a : ℕ) (x : ℝ) : ℝ := ∑ i ∈ range a, (1 - x) ^ i
/-- `Q_a(x) = Σ_{i<a} u^{2i}`. -/
noncomputable def Q (a : ℕ) (x : ℝ) : ℝ := ∑ i ∈ range a, (1 - x) ^ (2 * i)
/-- `φ_a(x) = S_a(x)/a`. -/
noncomputable def phi (a : ℕ) (x : ℝ) : ℝ := S a x / a
/-- `n_eff(a,x) = S_a²/Q_a`. -/
noncomputable def neff (a : ℕ) (x : ℝ) : ℝ := S a x ^ 2 / Q a x

/-- doc: `S_a = (1−u^a)/x` (x ≠ 0). -/
lemma S_closed (a : ℕ) {x : ℝ} (hx : x ≠ 0) : S a x = (1 - (1 - x) ^ a) / x := by
  unfold S
  have h : (1 - x) ≠ 1 := by intro h; apply hx; linarith
  rw [geom_sum_eq h]
  field_simp
  ring

lemma Q_closed (a : ℕ) {x : ℝ} (hx : x ≠ 0) (hx2 : x ≠ 2) :
    Q a x = (1 - (1 - x) ^ (2 * a)) / (x * (2 - x)) := by
  unfold Q
  have : ∀ i, (1 - x) ^ (2 * i) = ((1 - x) ^ 2) ^ i := fun i => by rw [pow_mul]
  simp only [this]
  have h : (1 - x) ^ 2 ≠ 1 := by
    intro h
    have : x * (x - 2) = 0 := by nlinarith
    rcases mul_eq_zero.mp this with h1 | h1
    · exact hx h1
    · exact hx2 (by linarith)
  rw [geom_sum_eq h, ← pow_mul]
  have h2 : (1 - x) ^ 2 - 1 = -(x * (2 - x)) := by ring
  rw [h2]
  have : x * (2 - x) ≠ 0 := mul_ne_zero hx (by intro h; apply hx2; linarith)
  field_simp
  ring

/-- **O2(b)**: `n_eff ≤ a` (Cauchy–Schwarz).  Doc says "with equality iff a = 1" for x ∈ (0,2); only
the inequality is formalised here (the equality case is hand-checked). Added hyp: `Q_a > 0` (automatic). -/
theorem neff_le (a : ℕ) (x : ℝ) (ha : 0 < a) : neff a x ≤ a := by
  unfold neff
  have hQ : 0 < Q a x := by
    unfold Q
    apply Finset.sum_pos'
    · intro i _; rw [pow_mul]; positivity
    · exact ⟨0, Finset.mem_range.mpr ha, by simp⟩
  rw [div_le_iff₀ hQ]
  have := sq_sum_le_card_mul_sum_sq (s := range a) (f := fun i => (1 - x) ^ i)
  simp only [Finset.card_range] at this
  have e : ∑ i ∈ range a, ((1 - x) ^ i) ^ 2 = Q a x := by
    unfold Q; apply Finset.sum_congr rfl; intro i _; rw [← pow_mul, mul_comm]
  rw [e] at this
  unfold S
  linarith

/-- **O2(c) closed form**: for x ∈ (0,2), a ≥ 1: `n_eff = (2−x)(1−u^a)/(x(1+u^a))`. -/
theorem neff_closed (a : ℕ) (ha : 0 < a) {x : ℝ} (hx : 0 < x) (hx2 : x < 2) :
    neff a x = (2 - x) * (1 - (1 - x) ^ a) / (x * (1 + (1 - x) ^ a)) := by
  have hx0 : x ≠ 0 := hx.ne'
  have hx2' : x ≠ 2 := hx2.ne
  unfold neff
  rw [S_closed a hx0, Q_closed a hx0 hx2']
  have hu : |1 - x| < 1 := by rw [abs_lt]; constructor <;> linarith
  have hua : (1 - x) ^ a ≠ 1 := by
    intro h
    have : |(1 - x) ^ a| = 1 := by rw [h]; simp
    rw [abs_pow] at this
    have := pow_lt_one₀ (abs_nonneg _) hu ha.ne'
    linarith
  have hua1 : 1 + (1 - x) ^ a ≠ 0 := by
    intro h
    have : (1 - x) ^ a = -1 := by linarith
    have h2 : |(1 - x) ^ a| = 1 := by rw [this]; simp
    rw [abs_pow] at h2
    have := pow_lt_one₀ (abs_nonneg _) hu ha.ne'
    linarith
  have hsub : 1 - (1 - x) ^ a ≠ 0 := fun h => hua (by linarith)
  have h2a : (1 - x) ^ (2 * a) = ((1 - x) ^ a) ^ 2 := by rw [pow_mul']
  rw [h2a]
  have hden : 2 - x ≠ 0 := by intro h; apply hx2'; linarith
  have hsq : 1 - ((1 - x) ^ a) ^ 2 ≠ 0 := by
    have : 1 - ((1 - x) ^ a) ^ 2 = (1 - (1 - x) ^ a) * (1 + (1 - x) ^ a) := by ring
    rw [this]; exact mul_ne_zero hsub hua1
  field_simp
  ring

/-- Finding A11 (counterexample): the cap `n_eff ≤ (2−x)/x` stated without `x ≤ 1` in
`swarm/optim/REPORT.md` §3 is false for `x = 3/2, a = 3`: `n_eff = 3/7 > 1/3`. -/
example : neff 3 (3 / 2) = 3 / 7 ∧ (3 / 7 : ℝ) > (2 - 3 / 2) / (3 / 2) := by
  constructor
  · unfold neff S Q; norm_num [Finset.sum_range_succ]
  · norm_num

/-- Finding A02: `φ_a` is not decreasing on (0,2) for odd `a ≥ 3`: `φ₃(3/2) = 1/4 < φ₃(19/10)`. -/
example : phi 3 (3 / 2) < phi 3 (19 / 10) := by
  unfold phi S; norm_num [Finset.sum_range_succ]

/-- **O2(c)** cap for `x ∈ (0,1]`: `n_eff ≤ (2−x)/x`. -/
theorem neff_cap (a : ℕ) (ha : 0 < a) {x : ℝ} (hx : 0 < x) (hx1 : x ≤ 1) :
    neff a x ≤ (2 - x) / x := by
  rw [neff_closed a ha hx (by linarith)]
  have hu0 : 0 ≤ 1 - x := by linarith
  have hu1 : 0 ≤ (1 - x) ^ a := pow_nonneg hu0 a
  have hden : 0 < 1 + (1 - x) ^ a := by linarith
  have h2x : 0 < 2 - x := by linarith
  rw [div_le_div_iff₀ (by positivity) hx]
  have : (1 - (1 - x) ^ a) ≤ (1 + (1 - x) ^ a) := by linarith
  nlinarith [mul_pos h2x hx]

/-- **O2b core** (Kantorovich / Pólya–Szegő): for `p_k > 0`, `t_k ∈ [m, M]`, `m > 0`,
`(Σ p t)² · (m+M)² ≥ 4 m M (Σ p)(Σ p t²)`. -/
theorem kantorovich {ι : Type*} (s : Finset ι) (p t : ι → ℝ) (m M : ℝ)
    (hp : ∀ i ∈ s, 0 < p i) (hm : 0 < m) (hmM : m ≤ M) (ht1 : ∀ i ∈ s, m ≤ t i)
    (ht2 : ∀ i ∈ s, t i ≤ M) :
    4 * m * M * ((∑ i ∈ s, p i) * ∑ i ∈ s, p i * t i ^ 2) ≤ (m + M) ^ 2 * (∑ i ∈ s, p i * t i) ^ 2 := by
  set A := ∑ i ∈ s, p i with hA
  set B := ∑ i ∈ s, p i * t i with hB
  set C := ∑ i ∈ s, p i * t i ^ 2 with hC
  have h : 0 ≤ ∑ i ∈ s, p i * ((t i - m) * (M - t i)) :=
    Finset.sum_nonneg (fun i hi => mul_nonneg (hp i hi).le
      (mul_nonneg (by linarith [ht1 i hi]) (by linarith [ht2 i hi])))
  have e : ∑ i ∈ s, p i * ((t i - m) * (M - t i)) = (m + M) * B - C - m * M * A := by
    simp only [hA, hB, hC, Finset.mul_sum, ← Finset.sum_sub_distrib]
    apply Finset.sum_congr rfl; intro i _; ring
  have hA0 : 0 ≤ A := Finset.sum_nonneg (fun i hi => (hp i hi).le)
  have hC0 : 0 ≤ C := Finset.sum_nonneg (fun i hi => mul_nonneg (hp i hi).le (sq_nonneg _))
  have h1 : C + m * M * A ≤ (m + M) * B := by linarith
  have h2 : 0 ≤ C + m * M * A := by
    have : 0 ≤ m * M * A := by have : 0 < M := by linarith
                               positivity
    linarith
  have h3 : (C + m * M * A) ^ 2 ≤ ((m + M) * B) ^ 2 := pow_le_pow_left₀ h2 h1 2
  nlinarith [sq_nonneg (C - m * M * A)]

/-- Efficiency bound `4κ/(1+κ)² ≥ 8/9` on `κ ∈ [1,2]` (O2b step 9). -/
theorem eight_ninths (κ : ℝ) (h1 : 1 ≤ κ) (h2 : κ ≤ 2) : 8 / 9 ≤ 4 * κ / (1 + κ) ^ 2 := by
  have : 0 < (1 + κ) ^ 2 := by positivity
  rw [div_le_div_iff₀ (by norm_num) this]
  nlinarith

/-- O2b step 7: `Q_a/S_a = (1+u^a)/(1+u)` for `x ∈ (0,2)`, `a ≥ 1`. -/
theorem Q_div_S (a : ℕ) (ha : 0 < a) {x : ℝ} (hx : 0 < x) (hx2 : x < 2) :
    Q a x / S a x = (1 + (1 - x) ^ a) / (2 - x) := by
  have hx0 : x ≠ 0 := hx.ne'
  have hx2' : x ≠ 2 := hx2.ne
  rw [S_closed a hx0, Q_closed a hx0 hx2']
  have hu : |1 - x| < 1 := by rw [abs_lt]; constructor <;> linarith
  have hua : (1 - x) ^ a ≠ 1 := by
    intro h
    have : |(1 - x) ^ a| = 1 := by rw [h]; simp
    rw [abs_pow] at this
    have := pow_lt_one₀ (abs_nonneg _) hu ha.ne'
    linarith
  have hsub : 1 - (1 - x) ^ a ≠ 0 := fun h => hua (by linarith)
  have hua1 : 1 + (1 - x) ^ a ≠ 0 := by
    intro h
    have : (1 - x) ^ a = -1 := by linarith
    have h2 : |(1 - x) ^ a| = 1 := by rw [this]; simp
    rw [abs_pow] at h2
    have := pow_lt_one₀ (abs_nonneg _) hu ha.ne'
    linarith
  have h2a : (1 - x) ^ (2 * a) = ((1 - x) ^ a) ^ 2 := by rw [pow_mul']
  rw [h2a]
  have hden : 2 - x ≠ 0 := by intro h; apply hx2'; linarith
  have hsq : 1 - ((1 - x) ^ a) ^ 2 ≠ 0 := by
    have : 1 - ((1 - x) ^ a) ^ 2 = (1 - (1 - x) ^ a) * (1 + (1 - x) ^ a) := by ring
    rw [this]; exact mul_ne_zero hsub hua1
  field_simp
  ring

/-- Doc O2b step 7 says `Q_a/S_a = 1/(1+u) ... ` is between `1/(1+u)` and `1` for `u ∈ [0,1)`
(here `1+u = 2−x`): `1/(2−x) ≤ Q/S ≤ 1`. -/
theorem Q_div_S_bounds (a : ℕ) (ha : 0 < a) {x : ℝ} (hx : 0 < x) (hx1 : x ≤ 1) :
    1 / (2 - x) ≤ Q a x / S a x ∧ Q a x / S a x ≤ 1 := by
  rw [Q_div_S a ha hx (by linarith)]
  have h2 : 0 < 2 - x := by linarith
  have hu0 : 0 ≤ (1 - x) ^ a := pow_nonneg (by linarith) a
  have hule : (1 - x) ^ a ≤ 1 - x := by
    calc (1 - x) ^ a ≤ (1 - x) ^ 1 := pow_le_pow_of_le_one (by linarith) (by linarith) ha
      _ = 1 - x := pow_one _
  constructor
  · show 1 / (2 - x) ≤ (1 + (1 - x) ^ a) / (2 - x)
    gcongr
    linarith
  · rw [div_le_one h2]; linarith

end Audit.Optim
