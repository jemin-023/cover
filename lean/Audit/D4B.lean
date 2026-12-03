import Mathlib.Data.Real.Basic
import Mathlib.Tactic.FieldSimp
import Mathlib.Tactic.Positivity
import Mathlib.Tactic.Linarith
import Mathlib.Tactic.NormNum
import Mathlib.Tactic.Ring
import Mathlib.Tactic.LinearCombination

/-!
# D4 COVER-B (research/d4/theory_budget.md): allocation lemma and memory arithmetic

`s` stands for `√(F h a κ)` and `q` for `√(η r)`; statements are square-root free (`s ≥ 0`, `s² = F h a κ`).
-/

namespace Audit.D4B

/-- Lemma A1: `(F + h m)(a + κ/m) ≥ F a + h κ + 2 s` with `s² = F h a κ`. -/
theorem alloc_lower_bound (F h a κ m s : ℝ) (hF : 0 < F) (hh : 0 < h) (ha : 0 < a) (hκ : 0 < κ) (hm : 0 < m)
    (hs : 0 ≤ s) (hs2 : s ^ 2 = F * h * a * κ) :
    F * a + h * κ + 2 * s ≤ (F + h * m) * (a + κ / m) := by
  have hexp : (F + h * m) * (a + κ / m) = F * a + h * κ + (F * κ + h * a * m ^ 2) / m := by
    field_simp; ring
  rw [hexp]
  have hkey : 2 * s * m ≤ F * κ + h * a * m ^ 2 := by
    have hha : 0 < h * a := by positivity
    have hsq : 0 ≤ (h * a * m - s) ^ 2 := sq_nonneg _
    have : h * a * (F * κ + h * a * m ^ 2 - 2 * s * m) = (h * a * m - s) ^ 2 := by
      linear_combination (-1 : ℝ) * hs2
    nlinarith
  have : 2 * s ≤ (F * κ + h * a * m ^ 2) / m := by
    rw [le_div_iff₀ hm]; linarith
  linarith

/-- Lemma A1, equality: at `h a m² = F κ` the bound is attained with `s = h a m`. -/
theorem alloc_attained (F h a κ m : ℝ) (hm : 0 < m) (hopt : h * a * m ^ 2 = F * κ) :
    (F + h * m) * (a + κ / m) = F * a + h * κ + 2 * (h * a * m) ∧ (h * a * m) ^ 2 = F * h * a * κ := by
  constructor
  · field_simp
    linear_combination (-1 : ℝ) * hopt
  · linear_combination (h * a) * hopt

/-- Lemma A2, gain identity: with `η = hN/F`, `r = κ/(N a)` and `q = s/(F a)`,
`(F + hN)(a + κ/N) = F a (1+η)(1+r)`, `F a + h κ + 2 s = F a (1+q)²`, and `q² = η r`. -/
theorem gain_identity (F h a κ N s : ℝ) (hF : 0 < F) (ha : 0 < a) (hN : 0 < N)
    (hs2 : s ^ 2 = F * h * a * κ) :
    (F + h * N) * (a + κ / N) = F * a * (1 + h * N / F) * (1 + κ / (N * a)) ∧
    F * a + h * κ + 2 * s = F * a * (1 + s / (F * a)) ^ 2 ∧
    (s / (F * a)) ^ 2 = (h * N / F) * (κ / (N * a)) := by
  refine ⟨by field_simp, ?_, ?_⟩
  · have hFa : F * a ≠ 0 := by positivity
    field_simp
    linear_combination (-1 : ℝ) * hs2
  · rw [div_pow, hs2]; field_simp

/-- Lemma A2, `G ≥ 1` (Cauchy–Schwarz): `(1+q)² ≤ (1+η)(1+r)` when `q ≥ 0`, `q² = η r`, `η, r ≥ 0`. -/
theorem gain_ge_one (η r q : ℝ) (hη : 0 ≤ η) (hr : 0 ≤ r) (hq : 0 ≤ q) (hq2 : q ^ 2 = η * r) :
    (1 + q) ^ 2 ≤ (1 + η) * (1 + r) := by
  nlinarith [sq_nonneg (η - r), sq_nonneg (η + r - 2 * q), mul_nonneg hη hr]

/-- Lemma A2, equality case: `(1+q)² = (1+η)(1+r)` iff `η = r`. -/
theorem gain_eq_one_iff (η r q : ℝ) (hη : 0 ≤ η) (hr : 0 ≤ r) (hq : 0 ≤ q) (hq2 : q ^ 2 = η * r) :
    (1 + q) ^ 2 = (1 + η) * (1 + r) ↔ η = r := by
  have hid : (1 + η) * (1 + r) - (1 + q) ^ 2 = η + r - 2 * q := by nlinarith
  have hprod : (η + r - 2 * q) * (η + r + 2 * q) = (η - r) ^ 2 := by nlinarith
  constructor
  · intro h
    have h0 : η + r - 2 * q = 0 := by linarith
    have : (η - r) ^ 2 = 0 := by rw [← hprod, h0]; ring
    nlinarith [sq_nonneg (η - r)]
  · intro h
    subst h
    have hq' : q = η := by nlinarith [sq_nonneg (q - η), sq_nonneg (q + η)]
    subst hq'; ring

/-- Lemma A2, interior optimum: `m* ≤ N` (i.e. `F κ ≤ h a N²`) iff `r ≤ η`. -/
theorem interior_iff (F h a κ N : ℝ) (hF : 0 < F) (hh : 0 < h) (ha : 0 < a) (hN : 0 < N) :
    F * κ ≤ h * a * N ^ 2 ↔ κ / (N * a) ≤ h * N / F := by
  rw [div_le_div_iff₀ (by positivity) hF]
  constructor <;> intro h1 <;> nlinarith

/-! ## Memory schedule arithmetic (§2). Layer 72.1 MiB = (1518−797)/10, logits 652.8 MiB, block input 1.5 MiB,
recompute 0.343/12 of a full step per layer. -/

/-- The model's checkpoint-all prediction: 12·1.5 + 72.1 + 652.8 ≈ 743 MiB (measured 742) and
step ratio 0.7035/(1 + 12·0.343/12) ∈ (0.523, 0.525) (measured 0.521). -/
theorem mem_model_ckpt : (12 * 1.5 + 72.1 + 652.8 : ℝ) = 742.9 ∧
    0.523 < (0.7035 : ℝ) / (1 + 12 * (0.343 / 12)) ∧ (0.7035 : ℝ) / (1 + 12 * (0.343 / 12)) < 0.525 := by
  refine ⟨by norm_num, by norm_num, by norm_num⟩

/-- With 8 loss chunks, recomputing 4 layers fits 742 MiB, recomputing 3 does not. -/
theorem mem_budget_742 : (8 * 72.1 + 4 * 1.5 + 72.1 + 652.8 / 8 : ℝ) ≤ 742 ∧
    742 < (9 * 72.1 + 3 * 1.5 + 72.1 + 652.8 / 8 : ℝ) := by
  constructor <;> norm_num

/-- 4 recomputed layers: c = 0.7035/(1 + 4·0.343/12) > 0.63, and > 1.2 × the measured COVER-ckpt ratio 0.521. -/
theorem steps_gain : 0.63 < (0.7035 : ℝ) / (1 + 4 * (0.343 / 12)) ∧
    1.2 * 0.521 < (0.7035 : ℝ) / (1 + 4 * (0.343 / 12)) := by
  constructor <;> norm_num

end Audit.D4B
