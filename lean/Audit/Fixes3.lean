import Mathlib.Analysis.InnerProductSpace.Basic
import Mathlib.MeasureTheory.Integral.Bochner.Basic
import Mathlib.MeasureTheory.Integral.IntegrableOn
import Mathlib.MeasureTheory.Constructions.BorelSpace.Basic
import Mathlib.MeasureTheory.Integral.IntervalIntegral.Basic
import Mathlib.Analysis.SpecialFunctions.Integrals.Basic
import Mathlib.Analysis.SpecialFunctions.Integrability.Basic
import Audit.Optim2

/-!
# Fix pass 2026-11-22, part 3: O9 strict positivity (A12) and the continuum κ_p of O5c (C01)
-/

open MeasureTheory Real

namespace Audit.Fixes3

/-! ## A12 (theory O9 step 10, corrected): κ > 0 for every cap c > 0, including c = ‖s‖ -/

lemma min_div_eq {c r : ℝ} (hc : 0 < c) (hr : 0 < r) : min 1 (c / r) = c / max r c := by
  rcases le_total r c with h | h
  · rw [max_eq_right h, div_self hc.ne']
    exact min_eq_left ((one_le_div hr).mpr h)
  · rw [max_eq_left h]
    exact min_eq_right ((div_le_one (lt_of_lt_of_le hc h)).mpr h)

variable {E : Type*} [NormedAddCommGroup E] [InnerProductSpace ℝ E]

local notation "⟪" x ", " y "⟫" => @inner ℝ _ _ x y

/-- The clipped report, written so that it is visibly continuous: `(c / max(‖z‖, c)) • z`. -/
noncomputable def clip (c : ℝ) (z : E) : E := (c / max ‖z‖ c) • z

/-- Faithfulness: this is the document's `f(z) = min(1, c/‖z‖)·z` (c > 0). -/
lemma clip_eq {c : ℝ} (hc : 0 < c) (z : E) : min 1 (c / ‖z‖) • z = clip c z := by
  unfold clip
  rcases eq_or_ne z 0 with h | h
  · simp [h]
  · rw [min_div_eq hc (norm_pos_iff.mpr h)]

/-- Reflection across `s^⊥`: `n′ = n − 2(⟪n,s⟫/‖s‖²)s`. -/
noncomputable def refl (s n : E) : E := n - (2 * ⟪n, s⟫ / ‖s‖ ^ 2) • s

variable {s : E}

lemma refl_inner (hs : s ≠ 0) (n : E) : ⟪refl s n, s⟫ = -⟪n, s⟫ := by
  have h : ‖s‖ ^ 2 ≠ 0 := pow_ne_zero _ (norm_ne_zero_iff.mpr hs)
  unfold refl
  rw [inner_sub_left, real_inner_smul_left, real_inner_self_eq_norm_sq]
  field_simp; ring

lemma refl_norm_sq (hs : s ≠ 0) (n : E) : ‖refl s n‖ ^ 2 = ‖n‖ ^ 2 := by
  have h : ‖s‖ ^ 2 ≠ 0 := pow_ne_zero _ (norm_ne_zero_iff.mpr hs)
  unfold refl
  rw [norm_sub_sq_real, real_inner_smul_right, norm_smul, mul_pow, Real.norm_eq_abs, sq_abs]
  field_simp; ring

lemma refl_refl (hs : s ≠ 0) (n : E) : refl s (refl s n) = n := by
  have h : ‖s‖ ^ 2 ≠ 0 := pow_ne_zero _ (norm_ne_zero_iff.mpr hs)
  show refl s n - (2 * ⟪refl s n, s⟫ / ‖s‖ ^ 2) • s = n
  rw [refl_inner hs]
  unfold refl
  rw [sub_sub, ← add_smul]
  have : 2 * ⟪n, s⟫ / ‖s‖ ^ 2 + 2 * -⟪n, s⟫ / ‖s‖ ^ 2 = 0 := by field_simp; ring
  rw [this, zero_smul, sub_zero]

lemma refl_continuous : Continuous (refl s) := by
  unfold refl; fun_prop

lemma clip_continuous {c : ℝ} (hc : 0 < c) : Continuous (clip (E := E) c) := by
  unfold clip
  refine Continuous.smul ?_ continuous_id
  exact continuous_const.div (continuous_norm.max continuous_const)
    (fun z => ne_of_gt (lt_of_lt_of_le hc (le_max_right _ _)))

lemma inner_clip (c : ℝ) (z : E) : ⟪clip c z, s⟫ = c / max ‖z‖ c * ⟪z, s⟫ := by
  unfold clip; rw [real_inner_smul_left]

lemma norm_clip_le {c : ℝ} (hc : 0 < c) (z : E) : ‖clip c z‖ ≤ c := by
  unfold clip
  have hm : 0 < max ‖z‖ c := lt_of_lt_of_le hc (le_max_right _ _)
  rw [norm_smul, Real.norm_eq_abs, abs_of_pos (div_pos hc hm), div_mul_eq_mul_div, div_le_iff₀ hm]
  exact mul_le_mul_of_nonneg_left (le_max_left _ _) hc.le

/-- The pair sum `P(n) = ⟪f(s+n) + f(s+n′), s⟫`. -/
noncomputable def pairSum (c : ℝ) (s n : E) : ℝ := ⟪clip c (s + n), s⟫ + ⟪clip c (s + refl s n), s⟫

/-- Reduction to the coordinates `(α, p)` of the existing `Optim2.pair_sum_nonneg`: `P(n) ≥ 0` everywhere. -/
theorem pairSum_nonneg {c : ℝ} (hc : 0 < c) (hs : s ≠ 0) (n : E) : 0 ≤ pairSum c s n := by
  have hσ : 0 < ‖s‖ := norm_pos_iff.mpr hs
  obtain ⟨t, ht⟩ : ∃ t : ℝ, t = ⟪n, s⟫ / ‖s‖ := ⟨_, rfl⟩
  have hA : ⟪n, s⟫ = ‖s‖ * t := by rw [ht]; field_simp
  have hCS : t ^ 2 ≤ ‖n‖ ^ 2 := by
    have h1 := abs_real_inner_le_norm n s
    have h2 : ⟪n, s⟫ ^ 2 ≤ (‖n‖ * ‖s‖) ^ 2 := by
      rw [← sq_abs]; exact pow_le_pow_left₀ (abs_nonneg _) h1 2
    rw [hA] at h2
    have : ‖s‖ ^ 2 * t ^ 2 ≤ ‖s‖ ^ 2 * ‖n‖ ^ 2 := by nlinarith [h2]
    exact le_of_mul_le_mul_left this (by positivity)
  obtain ⟨p, hp⟩ : ∃ p : ℝ, p = Real.sqrt (‖n‖ ^ 2 - t ^ 2) := ⟨_, rfl⟩
  have hp2 : p ^ 2 = ‖n‖ ^ 2 - t ^ 2 := by rw [hp]; exact Real.sq_sqrt (by linarith)
  have hss : ⟪s, s⟫ = ‖s‖ ^ 2 := real_inner_self_eq_norm_sq s
  -- each clipped inner product is ‖s‖ · gclip(‖s‖ ± t)
  have key : ∀ (m : E) (τ : ℝ), ⟪m, s⟫ = ‖s‖ * τ → ‖m‖ ^ 2 = ‖n‖ ^ 2 → τ ^ 2 = t ^ 2 →
      ⟪clip c (s + m), s⟫ = ‖s‖ * Optim2.gclip c p (‖s‖ + τ) := by
    intro m τ hm hmn hτ
    have hsq : ‖s + m‖ ^ 2 = (‖s‖ + τ) ^ 2 + p ^ 2 := by
      rw [norm_add_sq_real, real_inner_comm m s, hm, hp2, hmn]; nlinarith [hτ]
    have hnorm : ‖s + m‖ = Real.sqrt ((‖s‖ + τ) ^ 2 + p ^ 2) := by
      rw [← hsq, Real.sqrt_sq (norm_nonneg _)]
    rw [inner_clip, inner_add_left, hss, hm, Optim2.gclip, ← hnorm]
    rcases eq_or_ne (‖s‖ + τ) 0 with h0 | h0
    · have : ‖s‖ ^ 2 + ‖s‖ * τ = ‖s‖ * (‖s‖ + τ) := by ring
      rw [this, h0]; ring
    · have hpos : 0 < ‖s + m‖ := by
        have h3 : 0 < (‖s‖ + τ) ^ 2 := lt_of_le_of_ne (sq_nonneg _) (Ne.symm (pow_ne_zero 2 h0))
        have h4 : 0 < ‖s + m‖ ^ 2 := by rw [hsq]; nlinarith [sq_nonneg p]
        rcases (norm_nonneg (s + m)).eq_or_lt with h5 | h5
        · rw [← h5] at h4; norm_num at h4
        · exact h5
      rw [min_div_eq hc hpos]; ring
  have h1 := key n t hA rfl rfl
  have h2 := key (refl s n) (-t) (by rw [refl_inner hs, hA]; ring) (refl_norm_sq hs n) (by ring)
  unfold pairSum
  rw [h1, h2, ← mul_add]
  apply mul_nonneg hσ.le
  rcases le_total 0 t with ht0 | ht0
  · rw [← sub_eq_add_neg]; exact Optim2.pair_sum_nonneg hc hσ.le ht0
  · have := Optim2.pair_sum_nonneg (c := c) (p := p) hc hσ.le (neg_nonneg.mpr ht0)
    rw [sub_neg_eq_add] at this; linarith

lemma pairSum_zero {c : ℝ} (hc : 0 < c) (hs : s ≠ 0) : 0 < pairSum c s 0 := by
  have hσ : 0 < ‖s‖ := norm_pos_iff.mpr hs
  have hr : refl s (0 : E) = 0 := by simp [refl]
  unfold pairSum
  rw [hr, add_zero, inner_clip, real_inner_self_eq_norm_sq]
  have hm : 0 < max ‖s‖ c := lt_of_lt_of_le hc (le_max_right _ _)
  have : 0 < c / max ‖s‖ c * ‖s‖ ^ 2 := by positivity
  linarith

lemma pairSum_continuous {c : ℝ} (hc : 0 < c) : Continuous (pairSum (E := E) c s) := by
  unfold pairSum
  have hcl := clip_continuous (E := E) hc
  exact ((hcl.comp (continuous_const.add continuous_id)).inner continuous_const).add
    ((hcl.comp (continuous_const.add refl_continuous)).inner continuous_const)

/-- **O9, κ > 0 (corrected step 10).** For a probability law μ of the noise that is invariant under the reflection
across `s^⊥` (true for spherically symmetric noise) and charges every ball around 0, and any cap `c > 0`
(no condition relating c and ‖s‖), `E⟪f(s+n), s⟫ > 0`, i.e. κ = E⟪f,s⟫/‖s‖² > 0. -/
theorem kappa_pos [MeasurableSpace E] [BorelSpace E] (μ : Measure E) [IsProbabilityMeasure μ]
    {c : ℝ} (hc : 0 < c) (hs : s ≠ 0) (hR : MeasurePreserving (refl s) μ μ)
    (hball : ∀ r > 0, 0 < μ (Metric.ball 0 r)) :
    0 < ∫ n, ⟪clip c (s + n), s⟫ ∂μ := by
  set F : E → ℝ := fun n => ⟪clip c (s + n), s⟫
  have hFc : Continuous F :=
    ((clip_continuous hc).comp (continuous_const.add continuous_id)).inner continuous_const
  have hbound : ∀ z : E, ‖⟪clip c z, s⟫‖ ≤ c * ‖s‖ := fun z => by
    rw [Real.norm_eq_abs]
    exact (abs_real_inner_le_norm _ _).trans (mul_le_mul_of_nonneg_right (norm_clip_le hc z) (norm_nonneg _))
  have hFi : Integrable F μ :=
    Integrable.of_bound hFc.aestronglyMeasurable (c * ‖s‖) (Filter.Eventually.of_forall fun n => hbound _)
  have hGc : Continuous (fun n => F (refl s n)) := hFc.comp refl_continuous
  have hGi : Integrable (fun n => F (refl s n)) μ :=
    Integrable.of_bound hGc.aestronglyMeasurable (c * ‖s‖) (Filter.Eventually.of_forall fun n => hbound _)
  let hom : E ≃ₜ E :=
    { toFun := refl s, invFun := refl s, left_inv := refl_refl hs, right_inv := refl_refl hs,
      continuous_toFun := refl_continuous, continuous_invFun := refl_continuous }
  have hsym : ∫ n, F (refl s n) ∂μ = ∫ n, F n ∂μ := hR.integral_comp hom.measurableEmbedding F
  have hP : ∫ n, pairSum c s n ∂μ = 2 * ∫ n, F n ∂μ := by
    have : (fun n => pairSum c s n) = fun n => F n + F (refl s n) := rfl
    rw [this, integral_add hFi hGi, hsym]; ring
  have hPpos : 0 < ∫ n, pairSum c s n ∂μ := by
    have hPc := pairSum_continuous (E := E) (s := s) hc
    have hPi : Integrable (pairSum c s) μ := by
      have : pairSum c s = fun n => F n + F (refl s n) := rfl
      rw [this]; exact hFi.add hGi
    rw [integral_pos_iff_support_of_nonneg (fun n => pairSum_nonneg hc hs n) hPi]
    have hopen : IsOpen {n : E | 0 < pairSum c s n} := isOpen_lt continuous_const hPc
    obtain ⟨r, hr, hball_sub⟩ := Metric.isOpen_iff.mp hopen 0 (pairSum_zero hc hs)
    refine lt_of_lt_of_le (hball r hr) (measure_mono ?_)
    intro n hn; exact ne_of_gt (hball_sub hn)
  linarith

/-! ## C01 (tex O5b/O5c, as corrected): κ_p = ∫∫ s^p u^p / max(s,u) / (∫ s^p)² = 2(p+1)/(2p+1) -/

/-- Inner integral for p = q+1 ≥ 1 and 0 < u ≤ 1. -/
theorem inner_int (q : ℕ) {u : ℝ} (hu : 0 < u) (hu1 : u ≤ 1) :
    ∫ s in (0 : ℝ)..1, s ^ (q + 1) * u ^ (q + 1) / max s u
      = u ^ q * (u ^ (q + 2) / ((q : ℝ) + 2)) + u ^ (q + 1) * ((1 - u ^ (q + 1)) / ((q : ℝ) + 1)) := by
  have hf : Continuous (fun s : ℝ => s ^ (q + 1) * u ^ (q + 1) / max s u) :=
    (continuous_pow _ |>.mul continuous_const).div (continuous_id.max continuous_const)
      (fun s => ne_of_gt (lt_of_lt_of_le hu (le_max_right _ _)))
  rw [← intervalIntegral.integral_add_adjacent_intervals (hf.intervalIntegrable 0 u) (hf.intervalIntegrable u 1)]
  have e1 : ∫ s in (0 : ℝ)..u, s ^ (q + 1) * u ^ (q + 1) / max s u = ∫ s in (0 : ℝ)..u, u ^ q * s ^ (q + 1) := by
    apply intervalIntegral.integral_congr
    intro s hs
    rw [Set.uIcc_of_le hu.le] at hs
    simp only
    rw [max_eq_right hs.2]; field_simp; ring
  have e2 : ∫ s in u..1, s ^ (q + 1) * u ^ (q + 1) / max s u = ∫ s in u..1, u ^ (q + 1) * s ^ q := by
    apply intervalIntegral.integral_congr
    intro s hs
    rw [Set.uIcc_of_le hu1] at hs
    have hs0 : 0 < s := lt_of_lt_of_le hu hs.1
    simp only
    rw [max_eq_left hs.1]; field_simp; ring
  rw [e1, e2, intervalIntegral.integral_const_mul, intervalIntegral.integral_const_mul, integral_pow, integral_pow]
  push_cast; ring_nf

/-- Outer integral: `∫₀¹∫₀¹ s^p u^p / max(s,u) = 2/((p+1)(2p+1))` for p = q+1. -/
theorem double_int (q : ℕ) :
    ∫ u in (0 : ℝ)..1, (∫ s in (0 : ℝ)..1, s ^ (q + 1) * u ^ (q + 1) / max s u)
      = 2 / (((q : ℝ) + 2) * (2 * q + 3)) := by
  have hq1 : (0 : ℝ) < (q : ℝ) + 1 := by positivity
  have hq2 : (0 : ℝ) < (q : ℝ) + 2 := by positivity
  rw [intervalIntegral.integral_congr_ae (g := fun u => (1 / ((q : ℝ) + 2)) * u ^ (2 * q + 2)
      + (1 / ((q : ℝ) + 1)) * u ^ (q + 1) - (1 / ((q : ℝ) + 1)) * u ^ (2 * q + 2))]
  · have i1 : IntervalIntegrable (fun u : ℝ => 1 / ((q : ℝ) + 2) * u ^ (2 * q + 2)) volume 0 1 :=
      (continuous_const.mul (continuous_pow _)).intervalIntegrable _ _
    have i2 : IntervalIntegrable (fun u : ℝ => 1 / ((q : ℝ) + 1) * u ^ (q + 1)) volume 0 1 :=
      (continuous_const.mul (continuous_pow _)).intervalIntegrable _ _
    have i3 : IntervalIntegrable (fun u : ℝ => 1 / ((q : ℝ) + 1) * u ^ (2 * q + 2)) volume 0 1 :=
      (continuous_const.mul (continuous_pow _)).intervalIntegrable _ _
    rw [intervalIntegral.integral_sub (i1.add i2) i3, intervalIntegral.integral_add i1 i2,
      intervalIntegral.integral_const_mul, intervalIntegral.integral_const_mul,
      intervalIntegral.integral_const_mul, integral_pow, integral_pow]
    push_cast; field_simp; ring
  · refine Filter.Eventually.of_forall (fun u hu => ?_)
    rw [Set.uIoc_of_le zero_le_one] at hu
    rw [inner_int q hu.1 hu.2]
    field_simp; ring

/-- **κ_p = 2(p+1)/(2p+1)** for every integer p ≥ 1 (p = q+1). -/
theorem kappa_p (q : ℕ) :
    (∫ u in (0 : ℝ)..1, (∫ s in (0 : ℝ)..1, s ^ (q + 1) * u ^ (q + 1) / max s u))
        / (∫ s in (0 : ℝ)..1, s ^ (q + 1)) ^ 2 = 2 * ((q : ℝ) + 2) / (2 * q + 3) := by
  rw [double_int, integral_pow]
  have hq2 : (0 : ℝ) < (q : ℝ) + 2 := by positivity
  push_cast; field_simp; ring

/-- p = 0 (uniform averaging): inner integral `1 − log u` for 0 < u ≤ 1. -/
theorem inner_int0 {u : ℝ} (hu : 0 < u) (hu1 : u ≤ 1) :
    ∫ s in (0 : ℝ)..1, 1 / max s u = 1 - Real.log u := by
  have hf : Continuous (fun s : ℝ => 1 / max s u) :=
    continuous_const.div (continuous_id.max continuous_const)
      (fun s => ne_of_gt (lt_of_lt_of_le hu (le_max_right _ _)))
  rw [← intervalIntegral.integral_add_adjacent_intervals (hf.intervalIntegrable 0 u) (hf.intervalIntegrable u 1)]
  have e1 : ∫ s in (0 : ℝ)..u, 1 / max s u = ∫ s in (0 : ℝ)..u, 1 / u := by
    apply intervalIntegral.integral_congr; intro s hs
    rw [Set.uIcc_of_le hu.le] at hs; simp only; rw [max_eq_right hs.2]
  have e2 : ∫ s in u..1, 1 / max s u = ∫ s in u..1, 1 / s := by
    apply intervalIntegral.integral_congr; intro s hs
    rw [Set.uIcc_of_le hu1] at hs; simp only; rw [max_eq_left hs.1]
  rw [e1, e2, intervalIntegral.integral_const, integral_one_div_of_pos hu one_pos, smul_eq_mul,
    Real.log_div one_ne_zero hu.ne', Real.log_one]
  field_simp; ring

/-- **κ_0 = 2**: uniform averaging doubles the variance of a running-mean bias (∫ s⁰ = 1). -/
theorem kappa_0 : ∫ u in (0 : ℝ)..1, (∫ s in (0 : ℝ)..1, 1 / max s u) = 2 := by
  rw [intervalIntegral.integral_congr_ae (g := fun u => 1 - Real.log u)]
  · rw [intervalIntegral.integral_sub intervalIntegrable_const intervalIntegral.intervalIntegrable_log', integral_log]
    simp
    norm_num
  · refine Filter.Eventually.of_forall (fun u hu => ?_)
    rw [Set.uIoc_of_le zero_le_one] at hu
    exact inner_int0 hu.1 hu.2

/-- The tex's earlier std-averaging shortcut gives `(p+1)/(p+½)`; read as a variance factor it would be its
square, 4 at p = 0, not κ_0 = 2. -/
example : ((0 + 1 : ℝ) / (0 + 1 / 2)) ^ 2 = 4 := by norm_num

end Audit.Fixes3
