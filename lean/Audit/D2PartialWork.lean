import Mathlib.Data.Real.Basic
import Mathlib.Algebra.BigOperators.Ring.Finset
import Mathlib.Algebra.Order.BigOperators.Group.Finset
import Mathlib.Algebra.Ring.GeomSum
import Mathlib.Analysis.Normed.Module.Basic
import Mathlib.Analysis.Normed.Group.Basic
import Mathlib.Tactic.Linarith
import Mathlib.Tactic.Positivity
import Mathlib.Tactic.Ring
import Mathlib.Tactic.NormNum
import Mathlib.Tactic.FieldSimp
import Mathlib.Tactic.GCongr

/-!
# D2 plan-normalised partial work (COVER+PW), `research/d2/2026-12-11_dropout/COVER_PW.md`: algebraic core

Model (doc §2): client `k` is allocated `τ` local steps and completes `a ≤ τ` (a crash or deadline cuts it short).
On a local quadratic with contraction `ρ = 1 - lr·h ∈ [0, 1)` the displacement after `a` steps from the same start is
`Δ(a) = (1 - ρ^a)·e` with `e = x₀ - x*`, and `1 - ρ^a = (1 - ρ)·s(a)`, `s(a) = ∑_{i<a} ρ^i`.
FedNova (SAFE2) reports `Δ(a)/a` per step and the server scales it to `τ_eff` steps: applied `(τ_eff/a)·Δ(a)`.
COVER+PW reports `Δ(a)/τ` (normalised by the plan): applied `(τ_eff/τ)·Δ(a)`.

Claims covered:
* `pw_at_plan` (PW1): `a = τ` ⇒ PW report = FedNova report (bitwise SAFE2 when nobody crashes);
* `pw_factor` (PW2): PW report = `(a/τ)` × FedNova report, factor in `(0, 1]`;
* `geom_s_mul`, `disp_eq` : `(1 - ρ)·s(a) = 1 - ρ^a`;
* `s_mono`, `avg_anti` (PW3 lemma): `s` is nondecreasing and `s(a)/a` is nonincreasing (`b·s(a) ≥ a·s(b)` for `a ≤ b`);
* `fednova_overshoot` (PW3a): `a ≤ b` ⇒ `(b/a)·(1 - ρ^a) ≥ 1 - ρ^b`: linear extrapolation of a short run overshoots;
* `overshoot_one` (PW3b): one-step report extrapolated to `τ` steps vs the true `τ`-step displacement:
  ratio `τ/s(τ) ≥ τ(1 - ρ) = τ·lr·h`;
* `pw_no_overshoot`, `pw_no_overshoot_sep` (PW3c): `1 - ρ^a ≤ 1 - ρ^τ` for `a ≤ τ`; separable version
  `‖Δ(a)‖² ≤ ‖Δ(τ)‖²` coordinatewise with every `ρᵢ ∈ [0,1)`: a cut-short report never exceeds the same client's
  complete report under PW;
* `pw_bias_bound` (PW4): linear regime (constant gradients `g_k`): the aggregate bias
  `‖∑ w_k (1 - a_k/τ_k) g_k‖ ≤ ∑ w_k (1 - a_k/τ_k) ‖g_k‖`.
-/

namespace Audit.D2PartialWork

open Finset

/-- `s(a) = ∑_{i<a} ρ^i`. -/
noncomputable def s (ρ : ℝ) (a : ℕ) : ℝ := ∑ i ∈ range a, ρ ^ i

/-- PW1: at the plan (`a = τ`) the PW report equals the FedNova report. -/
theorem pw_at_plan (Δ a τ : ℝ) (h : a = τ) : Δ / τ = Δ / a := by rw [h]

/-- PW2: the PW report is `(a/τ)` times the FedNova report; the factor lies in `(0, 1]`. -/
theorem pw_factor (Δ : ℝ) {a τ : ℝ} (ha : 0 < a) (haτ : a ≤ τ) :
    Δ / τ = (a / τ) * (Δ / a) ∧ 0 < a / τ ∧ a / τ ≤ 1 := by
  have hτ : 0 < τ := lt_of_lt_of_le ha haτ
  refine ⟨?_, div_pos ha hτ, (div_le_one hτ).2 haτ⟩
  field_simp

/-- `(1 - ρ)·s(a) = 1 - ρ^a`. -/
theorem geom_s_mul (ρ : ℝ) (a : ℕ) : (1 - ρ) * s ρ a = 1 - ρ ^ a := by
  unfold s
  have h := geom_sum_mul ρ a
  linarith [h, show (1 - ρ) * ∑ i ∈ range a, ρ ^ i = -((∑ i ∈ range a, ρ ^ i) * (ρ - 1)) by ring]

/-- The displacement `Δ(a) = (1 - ρ^a) e` equals `lr·h·s(a)·e` with `lr·h = 1 - ρ`. -/
theorem disp_eq (ρ e : ℝ) (a : ℕ) : (1 - ρ ^ a) * e = (1 - ρ) * s ρ a * e := by
  rw [geom_s_mul]

theorem s_nonneg {ρ : ℝ} (h0 : 0 ≤ ρ) (a : ℕ) : 0 ≤ s ρ a :=
  sum_nonneg fun i _ => pow_nonneg h0 i

theorem s_mono {ρ : ℝ} (h0 : 0 ≤ ρ) {a b : ℕ} (hab : a ≤ b) : s ρ a ≤ s ρ b := by
  unfold s
  exact sum_le_sum_of_subset_of_nonneg (range_mono hab) fun i _ _ => pow_nonneg h0 i

/-- `s(a) ≥ a·ρ^a` (each term `ρ^i`, `i < a`, is at least `ρ^a`). -/
theorem s_ge {ρ : ℝ} (h0 : 0 ≤ ρ) (h1 : ρ ≤ 1) (a : ℕ) : (a : ℝ) * ρ ^ a ≤ s ρ a := by
  unfold s
  have : ∀ i ∈ range a, ρ ^ a ≤ ρ ^ i := fun i hi =>
    pow_le_pow_of_le_one h0 h1 (le_of_lt (mem_range.1 hi))
  have h := card_nsmul_le_sum (range a) (fun i => ρ ^ i) (ρ ^ a) this
  simpa [nsmul_eq_mul] using h

/-- Tail `∑_{a ≤ i < b} ρ^i ≤ (b - a)·ρ^a`. -/
theorem tail_le {ρ : ℝ} (h0 : 0 ≤ ρ) (h1 : ρ ≤ 1) (a b : ℕ) :
    ∑ i ∈ Ico a b, ρ ^ i ≤ ((b - a : ℕ) : ℝ) * ρ ^ a := by
  have : ∀ i ∈ Ico a b, ρ ^ i ≤ ρ ^ a := fun i hi =>
    pow_le_pow_of_le_one h0 h1 (mem_Ico.1 hi).1
  have h := sum_le_card_nsmul (Ico a b) (fun i => ρ ^ i) (ρ ^ a) this
  simpa [nsmul_eq_mul, Nat.card_Ico] using h

/-- PW3 lemma: `s(a)/a` is nonincreasing, in the cross-multiplied form `a·s(b) ≤ b·s(a)` for `a ≤ b`. -/
theorem avg_anti {ρ : ℝ} (h0 : 0 ≤ ρ) (h1 : ρ ≤ 1) {a b : ℕ} (hab : a ≤ b) :
    (a : ℝ) * s ρ b ≤ (b : ℝ) * s ρ a := by
  have hsplit : s ρ b = s ρ a + ∑ i ∈ Ico a b, ρ ^ i := by
    unfold s; rw [sum_range_add_sum_Ico _ hab]
  have ht := tail_le h0 h1 a b
  have hs := s_ge h0 h1 a
  have hcast : ((b - a : ℕ) : ℝ) = (b : ℝ) - a := by rw [Nat.cast_sub hab]
  rw [hcast] at ht
  have hba : (0 : ℝ) ≤ (b : ℝ) - a := by
    have : (a : ℝ) ≤ b := by exact_mod_cast hab
    linarith
  have ha : (0 : ℝ) ≤ a := Nat.cast_nonneg a
  rw [hsplit]
  have e1 : (a : ℝ) * ∑ i ∈ Ico a b, ρ ^ i ≤ (a : ℝ) * (((b : ℝ) - a) * ρ ^ a) :=
    mul_le_mul_of_nonneg_left ht ha
  have e2 : ((b : ℝ) - a) * ((a : ℝ) * ρ ^ a) ≤ ((b : ℝ) - a) * s ρ a :=
    mul_le_mul_of_nonneg_left hs hba
  nlinarith [e1, e2]

/-- PW3a: linear extrapolation of an `a`-step run to `b ≥ a` steps overshoots the true `b`-step displacement:
`(b/a)(1 - ρ^a) ≥ 1 - ρ^b` (for `a > 0`, `0 ≤ ρ ≤ 1`). -/
theorem fednova_overshoot {ρ : ℝ} (h0 : 0 ≤ ρ) (h1 : ρ ≤ 1) {a b : ℕ} (ha : 0 < a) (hab : a ≤ b) :
    1 - ρ ^ b ≤ ((b : ℝ) / a) * (1 - ρ ^ a) := by
  have hA : (0 : ℝ) < a := by exact_mod_cast ha
  have key := avg_anti h0 h1 hab
  have h1ρ : 0 ≤ 1 - ρ := by linarith
  rw [← geom_s_mul, ← geom_s_mul]
  rw [div_mul_eq_mul_div, le_div_iff₀ hA]
  nlinarith [mul_le_mul_of_nonneg_left key h1ρ]

/-- PW3b: a one-step report extrapolated to `τ` steps, against the true `τ`-step displacement: the ratio
`τ/s(τ)` is at least `τ(1 - ρ) = τ·lr·h` (for `0 ≤ ρ`, `τ ≥ 1`). -/
theorem overshoot_one {ρ : ℝ} (h0 : 0 ≤ ρ) {τ : ℕ} (hτ : 1 ≤ τ) :
    (τ : ℝ) * (1 - ρ) ≤ (τ : ℝ) / s ρ τ := by
  have hs1 : 1 ≤ s ρ τ := by
    have := s_mono h0 hτ
    simpa [s] using this
  have hspos : 0 < s ρ τ := by linarith
  have hprod : (1 - ρ) * s ρ τ ≤ 1 := by
    rw [geom_s_mul]; have := pow_nonneg h0 τ; linarith
  rw [le_div_iff₀ hspos]
  have hT : (0 : ℝ) ≤ τ := Nat.cast_nonneg τ
  nlinarith [mul_le_mul_of_nonneg_left hprod hT]

/-- PW3c: under PW a cut-short report never exceeds the same client's complete report:
`0 ≤ 1 - ρ^a ≤ 1 - ρ^τ` for `a ≤ τ`, `0 ≤ ρ ≤ 1`. -/
theorem pw_no_overshoot {ρ : ℝ} (h0 : 0 ≤ ρ) (h1 : ρ ≤ 1) {a τ : ℕ} (haτ : a ≤ τ) :
    0 ≤ 1 - ρ ^ a ∧ 1 - ρ ^ a ≤ 1 - ρ ^ τ := by
  refine ⟨by have := pow_le_one₀ h0 h1 (n := a); linarith, ?_⟩
  have := pow_le_pow_of_le_one h0 h1 haτ
  linarith

/-- PW3c, separable quadratic: with every `ρᵢ ∈ [0,1]`, `‖Δ(a)‖² ≤ ‖Δ(τ)‖²` where `Δᵢ(a) = (1 - ρᵢ^a) eᵢ`. -/
theorem pw_no_overshoot_sep {n : ℕ} (ρ e : Fin n → ℝ) (h0 : ∀ i, 0 ≤ ρ i) (h1 : ∀ i, ρ i ≤ 1)
    {a τ : ℕ} (haτ : a ≤ τ) :
    ∑ i, ((1 - ρ i ^ a) * e i) ^ 2 ≤ ∑ i, ((1 - ρ i ^ τ) * e i) ^ 2 := by
  apply sum_le_sum
  intro i _
  obtain ⟨hA, hB⟩ := pw_no_overshoot (h0 i) (h1 i) haτ
  rw [mul_pow, mul_pow]
  exact mul_le_mul_of_nonneg_right (pow_le_pow_left₀ hA hB 2) (sq_nonneg _)

/-- PW4 (linear regime, constant gradients `g k`): the aggregate PW bias is bounded by the crash-weighted
gradient norms, `‖∑ w_k (1 - r_k) g_k‖ ≤ ∑ w_k (1 - r_k) ‖g_k‖` with `r_k = a_k/τ_k ∈ [0,1]`, `w_k ≥ 0`. -/
theorem pw_bias_bound {E : Type*} [SeminormedAddCommGroup E] [NormedSpace ℝ E] {ι : Type*} (S : Finset ι)
    (w r : ι → ℝ) (g : ι → E) (hw : ∀ k ∈ S, 0 ≤ w k) (hr : ∀ k ∈ S, r k ≤ 1) :
    ‖∑ k ∈ S, (w k * (1 - r k)) • g k‖ ≤ ∑ k ∈ S, w k * (1 - r k) * ‖g k‖ := by
  refine (norm_sum_le _ _).trans (le_of_eq ?_)
  refine sum_congr rfl fun k hk => ?_
  have : 0 ≤ w k * (1 - r k) := mul_nonneg (hw k hk) (by linarith [hr k hk])
  rw [norm_smul, Real.norm_of_nonneg this]

end Audit.D2PartialWork
