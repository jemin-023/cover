import Audit.DriftMemory

/-!
# Review fixes for `02_math/09_drift_aware_memory.md` (review 2026-11-25, §3.6, §3.7)

* `k05_*`: the closed form `K* = (√185 − 5)/16 ≈ 0.5376` that doc 09 §6 quotes (the older
  `DriftMemory.k05_gain_gt_half` proves only `K* > 1/2`).
* `one_sub_sq_iff`, `one_sub_sq_eq_zero_iff`, `one_sub_sq_pos_iff_two`: the full equivalence
  "`1 − Σp² > 0` iff no single client has all the weight iff at least two reporters have positive weight".
-/

namespace Audit.ReviewDrift

open Finset Audit

/-! ## §6: the `-k0.5` steady-state gain -/

/-- Doc §6: with 5 equal reporters `R/s² = 1 − 2p + Σp² = 4/5`, and with `q = s²/2` the ratio is `r = q/R = 5/8`. -/
theorem k05_ratio {s2 : ℝ} (hs : 0 < s2) :
    (1 - 2 * (1 / 5 : ℝ) + 5 * (1 / 5 : ℝ) ^ 2 = 4 / 5) ∧ ((1 / 2 * s2) / (4 / 5 * s2) = 5 / 8) := by
  refine ⟨by norm_num, ?_⟩
  field_simp
  norm_num

/-- Doc §6: if `0 < K < 1` and `K²/(1−K) = 5/8` then `K = (√185 − 5)/16`. -/
theorem k05_closed_form {K : ℝ} (h0 : 0 < K) (h1 : K < 1) (h : K ^ 2 / (1 - K) = 5 / 8) :
    K = (Real.sqrt 185 - 5) / 16 := by
  have h1K : 0 < 1 - K := by linarith
  rw [div_eq_iff h1K.ne'] at h
  have hsq : (16 * K + 5) ^ 2 = 185 := by nlinarith
  have hpos : 0 ≤ 16 * K + 5 := by linarith
  have : Real.sqrt 185 = 16 * K + 5 := by
    rw [← hsq]; exact Real.sqrt_sq hpos
  linarith

/-- `13.6 < √185 < 13.602`, by squaring rational bounds. -/
theorem sqrt185_bounds : (13.6 : ℝ) < Real.sqrt 185 ∧ Real.sqrt 185 < 13.602 := by
  constructor
  · apply Real.lt_sqrt_of_sq_lt; norm_num
  · rw [Real.sqrt_lt' (by norm_num)]; norm_num

/-- Doc §6: `K* = (√185−5)/16` lies in `(0.5375, 0.5377)`, so `K* ≈ 0.538` (and `K* > 1/2`). -/
theorem k05_bounds {K : ℝ} (h0 : 0 < K) (h1 : K < 1) (h : K ^ 2 / (1 - K) = 5 / 8) :
    (0.5375 : ℝ) < K ∧ K < 0.5377 := by
  rw [k05_closed_form h0 h1 h]
  obtain ⟨hl, hu⟩ := sqrt185_bounds
  constructor <;> linarith

/-- Doc §6, whole chain: `q = s²/2`, `R = 0.8 s²` (5 equal reporters), `P` the positive root of
`P² − qP − qR = 0` and `K = P/(P+R)` give `K = (√185−5)/16 ∈ (0.5375, 0.5377)`.
Added hypothesis: `s² > 0`. -/
theorem k05_gain {s2 P K : ℝ} (hs : 0 < s2)
    (hP : P = (1 / 2 * s2 + Real.sqrt ((1 / 2 * s2) ^ 2 + 4 * (1 / 2 * s2) * (4 / 5 * s2))) / 2)
    (hK : K = P / (P + 4 / 5 * s2)) :
    K = (Real.sqrt 185 - 5) / 16 ∧ (0.5375 : ℝ) < K ∧ K < 0.5377 := by
  have hq : 0 < 1 / 2 * s2 := by positivity
  have hR : 0 < 4 / 5 * s2 := by positivity
  obtain ⟨-, hr, -, -, h0, h1⟩ :=
    DriftMemory.ss_gain (r := 5 / 8) hq hR hP (by rw [(k05_ratio hs).2]) hK
  have hr' : K ^ 2 / (1 - K) = 5 / 8 := hr
  exact ⟨k05_closed_form h0 h1 hr', k05_bounds h0 h1 hr'⟩

/-! ## K1a: convergence of the constant-gain variance iteration -/

/-- Doc K1a: the iteration `V ← (1−g)²V + g²R` converges to `V_run = gR/(2−g)` from any start
(`DriftMemory.gainfloor_V` gives the fixed point; this adds convergence since `(1−g)² < 1`).
Added hypotheses: `0 < g < 1`, `R > 0`.  (Convergence of the *Riccati* iteration for `P` is not formalised.) -/
theorem gainfloor_V_tendsto {g R : ℝ} (hg0 : 0 < g) (hg1 : g < 1) (V : ℕ → ℝ)
    (hV : ∀ n, V (n + 1) = (1 - g) ^ 2 * V n + g ^ 2 * R) :
    Filter.Tendsto V Filter.atTop (nhds (g * R / (2 - g))) := by
  have h2 : (2 - g) ≠ 0 := by linarith
  have hfix : g * R / (2 - g) = (1 - g) ^ 2 * (g * R / (2 - g)) + g ^ 2 * R := by
    field_simp; ring
  have hform : ∀ n, V n - g * R / (2 - g) = ((1 - g) ^ 2) ^ n * (V 0 - g * R / (2 - g)) := by
    intro n
    induction n with
    | zero => simp
    | succ n ih =>
      rw [hV n]
      have : (1 - g) ^ 2 * V n + g ^ 2 * R - g * R / (2 - g)
          = (1 - g) ^ 2 * (V n - g * R / (2 - g)) := by
        nth_rewrite 1 [hfix]; ring
      rw [this, ih, pow_succ]; ring
  have hlt : (1 - g) ^ 2 < 1 := by nlinarith
  have hnn : 0 ≤ (1 - g) ^ 2 := sq_nonneg _
  have hlim := (tendsto_pow_atTop_nhds_zero_of_lt_one hnn hlt).mul_const (V 0 - g * R / (2 - g))
  rw [zero_mul] at hlim
  have h3 : Filter.Tendsto (fun n => V n - g * R / (2 - g)) Filter.atTop (nhds 0) := by
    simpa [funext hform] using hlim
  simpa using h3.add_const (g * R / (2 - g))

/-! ## `1 − Σp² > 0` iff at least two reporters -/

section simplex
variable {K : ℕ} (p : Fin K → ℝ)

/-- On the simplex every weight is `≤ 1`. -/
theorem le_one_of_simplex (hp0 : ∀ k, 0 ≤ p k) (hp : ∑ k, p k = 1) (k : Fin K) : p k ≤ 1 := by
  have := Finset.single_le_sum (fun j _ => hp0 j) (Finset.mem_univ k)
  linarith

/-- On the simplex `Σp² ≤ 1`. -/
theorem sum_sq_le_one (hp0 : ∀ k, 0 ≤ p k) (hp : ∑ k, p k = 1) : ∑ k, p k ^ 2 ≤ 1 := by
  rw [← hp]
  apply Finset.sum_le_sum
  intro k _
  have := hp0 k; have := le_one_of_simplex p hp0 hp k
  nlinarith

/-- Doc 09 K1 step 5: for `p` in the simplex, `1 − Σp² > 0` iff no client has all the weight. -/
theorem one_sub_sq_iff (hp0 : ∀ k, 0 ≤ p k) (hp : ∑ k, p k = 1) :
    0 < 1 - ∑ k, p k ^ 2 ↔ ∀ k, p k < 1 := by
  constructor
  · intro h k
    by_contra hk
    push Not at hk
    have h1 : p k ^ 2 ≤ ∑ j, p j ^ 2 :=
      Finset.single_le_sum (f := fun j => p j ^ 2) (fun j _ => sq_nonneg _) (Finset.mem_univ k)
    nlinarith
  · exact fun hlt => DriftMemory.one_sub_sq_pos p hp0 hp hlt

/-- On the simplex, `1 − Σp² = 0` iff one client has weight 1. -/
theorem one_sub_sq_eq_zero_iff (hp0 : ∀ k, 0 ≤ p k) (hp : ∑ k, p k = 1) :
    1 - ∑ k, p k ^ 2 = 0 ↔ ∃ k, p k = 1 := by
  have hnn := sum_sq_le_one p hp0 hp
  constructor
  · intro h
    by_contra hex
    push Not at hex
    have hlt : ∀ k, p k < 1 := fun k => lt_of_le_of_ne (le_one_of_simplex p hp0 hp k) (hex k)
    have := (one_sub_sq_iff p hp0 hp).2 hlt
    linarith
  · rintro ⟨k, hk⟩
    have h1 : p k ^ 2 ≤ ∑ j, p j ^ 2 :=
      Finset.single_le_sum (f := fun j => p j ^ 2) (fun j _ => sq_nonneg _) (Finset.mem_univ k)
    rw [hk] at h1
    linarith

/-- "At least two reporters": on the simplex, `1 − Σp² > 0` iff two distinct clients have positive weight. -/
theorem one_sub_sq_pos_iff_two (hp0 : ∀ k, 0 ≤ p k) (hp : ∑ k, p k = 1) :
    0 < 1 - ∑ k, p k ^ 2 ↔ ∃ i j, i ≠ j ∧ 0 < p i ∧ 0 < p j := by
  rw [one_sub_sq_iff p hp0 hp]
  constructor
  · intro hlt
    have hex : ∃ i, 0 < p i := by
      by_contra h
      push Not at h
      have : ∑ k, p k ≤ 0 := Finset.sum_nonpos fun k _ => h k
      linarith
    obtain ⟨i, hi⟩ := hex
    by_contra hno
    push Not at hno
    have hz : ∀ j ∈ (Finset.univ : Finset (Fin K)), j ≠ i → p j = 0 := by
      intro j _ hji
      exact le_antisymm (hno j i hji |> fun h => by
        by_contra hc; push Not at hc; exact absurd (h hc) (not_le.2 hi)) (hp0 j)
    have := Finset.sum_eq_single i hz (fun h => absurd (Finset.mem_univ i) h)
    have := hlt i
    linarith
  · rintro ⟨i, j, hij, hi, hj⟩ k
    have hpair : ∀ a b : Fin K, a ≠ b → p a + p b ≤ 1 := by
      intro a b hab
      rw [← hp, ← Finset.sum_pair hab]
      exact Finset.sum_le_sum_of_subset_of_nonneg (Finset.subset_univ _) (fun j _ _ => hp0 j)
    by_cases hki : k = i
    · subst hki; have := hpair k j hij; linarith
    · have := hpair k i hki; linarith

end simplex

end Audit.ReviewDrift
