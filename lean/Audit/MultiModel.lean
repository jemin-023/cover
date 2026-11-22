import Audit.DriftMemory

/-!
# `02_math/09_drift_aware_memory.md` §8b: multiple-model memory (Lean transcription of the algebraic core)

`M` models (`Fin M`), mixture weights `μ` in the simplex, model estimates `d_m`, model variances `P_m`,
combined estimate `d̄ = Σ μ_m d_m`.  Only deterministic identities and inequalities are formalised.
-/

open Finset

namespace Audit.MultiModel

/-- Doc (§8b): mixture variance identity
`Σ μ_m (P_m + (d_m − d̄)²) = Σ μ_m (P_m + d_m²) − d̄²` with `d̄ = Σ μ_m d_m`.
Added hypotheses: `Σ μ = 1` (non-negativity not needed). -/
theorem mix_var_identity {M : ℕ} (μ d P : Fin M → ℝ) (hμ : ∑ m, μ m = 1) :
    ∑ m, μ m * (P m + (d m - ∑ j, μ j * d j) ^ 2)
      = ∑ m, μ m * (P m + d m ^ 2) - (∑ j, μ j * d j) ^ 2 := by
  have h := DriftMemory.spread_expand μ d hμ
  unfold DriftMemory.spread at h
  simp_rw [mul_add, Finset.sum_add_distrib]
  rw [h]; ring

/-- Doc (§8b): the mixture variance is at least the mixture of the model variances, and at least any common
lower bound `c ≤ P_m` (in particular the minimum over models).
Added hypotheses: `μ ≥ 0`, `Σ μ = 1`. (`P ≥ 0` is not needed.) -/
theorem mix_var_ge {M : ℕ} (μ d P : Fin M → ℝ) (hμ0 : ∀ m, 0 ≤ μ m) (hμ : ∑ m, μ m = 1) :
    ∑ m, μ m * P m ≤ ∑ m, μ m * (P m + (d m - ∑ j, μ j * d j) ^ 2) ∧
    ∀ c : ℝ, (∀ m, c ≤ P m) →
      c ≤ ∑ m, μ m * (P m + (d m - ∑ j, μ j * d j) ^ 2) := by
  have h1 : ∑ m, μ m * P m ≤ ∑ m, μ m * (P m + (d m - ∑ j, μ j * d j) ^ 2) := by
    apply Finset.sum_le_sum
    intro m _
    have := hμ0 m
    nlinarith [sq_nonneg (d m - ∑ j, μ j * d j)]
  refine ⟨h1, fun c hc => le_trans ?_ h1⟩
  calc c = ∑ m, μ m * c := by rw [← Finset.sum_mul, hμ, one_mul]
    _ ≤ ∑ m, μ m * P m := Finset.sum_le_sum fun m _ => mul_le_mul_of_nonneg_left (hc m) (hμ0 m)

/-- Doc (§8b, key safety statement), exact form:
`Σ μ_m (δ − d_m)² − (δ − d̄)² = Σ μ_m (d_m − d̄)²`.  Added hypotheses: `Σ μ = 1`. -/
theorem mix_sqerr_exact {M : ℕ} (μ d : Fin M → ℝ) (δ : ℝ) (hμ : ∑ m, μ m = 1) :
    ∑ m, μ m * (δ - d m) ^ 2 - (δ - ∑ j, μ j * d j) ^ 2
      = ∑ m, μ m * (d m - ∑ j, μ j * d j) ^ 2 := by
  have h := DriftMemory.spread_expand μ (fun m => δ - d m) hμ
  unfold DriftMemory.spread at h
  have hs : ∑ j, μ j * (δ - d j) = δ - ∑ j, μ j * d j := by
    simp_rw [mul_sub, Finset.sum_sub_distrib, ← Finset.sum_mul, hμ]; ring
  rw [hs] at h
  have e : ∀ m, μ m * ((δ - d m) - (δ - ∑ j, μ j * d j)) ^ 2
      = μ m * (d m - ∑ j, μ j * d j) ^ 2 := fun m => by ring
  simp only [e] at h
  linarith

/-- Doc (§8b, key safety statement): the combined estimate is never worse than the mixture of the model
errors, hence never worse than a uniform bound: `(δ − d̄)² ≤ Σ μ_m (δ − d_m)²`, and if `(δ − d_m)² ≤ B`
for all `m` then `(δ − d̄)² ≤ B`.
Added hypotheses: `μ ≥ 0`, `Σ μ = 1`. -/
theorem mix_sqerr_le {M : ℕ} (μ d : Fin M → ℝ) (δ : ℝ) (hμ0 : ∀ m, 0 ≤ μ m) (hμ : ∑ m, μ m = 1) :
    (δ - ∑ j, μ j * d j) ^ 2 ≤ ∑ m, μ m * (δ - d m) ^ 2 ∧
    ∀ B : ℝ, (∀ m, (δ - d m) ^ 2 ≤ B) → (δ - ∑ j, μ j * d j) ^ 2 ≤ B := by
  have hnn : 0 ≤ ∑ m, μ m * (d m - ∑ j, μ j * d j) ^ 2 :=
    Finset.sum_nonneg fun m _ => mul_nonneg (hμ0 m) (sq_nonneg _)
  have h1 : (δ - ∑ j, μ j * d j) ^ 2 ≤ ∑ m, μ m * (δ - d m) ^ 2 := by
    have := mix_sqerr_exact μ d δ hμ
    linarith
  refine ⟨h1, fun B hB => le_trans h1 ?_⟩
  calc ∑ m, μ m * (δ - d m) ^ 2 ≤ ∑ m, μ m * B :=
        Finset.sum_le_sum fun m _ => mul_le_mul_of_nonneg_left (hB m) (hμ0 m)
    _ = B := by rw [← Finset.sum_mul, hμ, one_mul]

/-- Vector version of `mix_sqerr_exact`/`mix_sqerr_le` (coordinates `Fin D`, as in the code):
with `d̄_i = Σ_m μ_m d_{m,i}`,
`Σ_i (δ_i − d̄_i)² ≤ Σ_m μ_m Σ_i (δ_i − d_{m,i})²`, the exact gap is `Σ_m μ_m Σ_i (d_{m,i} − d̄_i)²`,
and a uniform bound `B` on the model errors `Σ_i (δ_i − d_{m,i})²` bounds the combined error.
Added hypotheses: `μ ≥ 0`, `Σ μ = 1`. -/
theorem mix_sqerr_vec {M D : ℕ} (μ : Fin M → ℝ) (d : Fin M → Fin D → ℝ) (δ : Fin D → ℝ)
    (hμ0 : ∀ m, 0 ≤ μ m) (hμ : ∑ m, μ m = 1) :
    (∑ i, (δ i - ∑ j, μ j * d j i) ^ 2 ≤ ∑ m, μ m * ∑ i, (δ i - d m i) ^ 2) ∧
    (∑ m, μ m * ∑ i, (δ i - d m i) ^ 2 - ∑ i, (δ i - ∑ j, μ j * d j i) ^ 2
      = ∑ m, μ m * ∑ i, (d m i - ∑ j, μ j * d j i) ^ 2) ∧
    ∀ B : ℝ, (∀ m, ∑ i, (δ i - d m i) ^ 2 ≤ B) → ∑ i, (δ i - ∑ j, μ j * d j i) ^ 2 ≤ B := by
  have swap : ∀ f : Fin M → Fin D → ℝ,
      ∑ m, μ m * ∑ i, f m i = ∑ i, ∑ m, μ m * f m i := by
    intro f
    simp_rw [Finset.mul_sum]
    exact Finset.sum_comm
  have hex : ∑ m, μ m * ∑ i, (δ i - d m i) ^ 2 - ∑ i, (δ i - ∑ j, μ j * d j i) ^ 2
      = ∑ m, μ m * ∑ i, (d m i - ∑ j, μ j * d j i) ^ 2 := by
    rw [swap (fun m i => (δ i - d m i) ^ 2), swap (fun m i => (d m i - ∑ j, μ j * d j i) ^ 2),
      ← Finset.sum_sub_distrib]
    exact Finset.sum_congr rfl fun i _ => mix_sqerr_exact μ (fun m => d m i) (δ i) hμ
  have hnn : 0 ≤ ∑ m, μ m * ∑ i, (d m i - ∑ j, μ j * d j i) ^ 2 :=
    Finset.sum_nonneg fun m _ =>
      mul_nonneg (hμ0 m) (Finset.sum_nonneg fun i _ => sq_nonneg _)
  have h1 : ∑ i, (δ i - ∑ j, μ j * d j i) ^ 2 ≤ ∑ m, μ m * ∑ i, (δ i - d m i) ^ 2 := by
    linarith
  refine ⟨h1, hex, fun B hB => le_trans h1 ?_⟩
  calc ∑ m, μ m * ∑ i, (δ i - d m i) ^ 2 ≤ ∑ m, μ m * B :=
        Finset.sum_le_sum fun m _ => mul_le_mul_of_nonneg_left (hB m) (hμ0 m)
    _ = B := by rw [← Finset.sum_mul, hμ, one_mul]

/-- Doc (§8b): mixing with a uniform floor `ν_m = (1−ε) μ_m + ε/M` stays in the simplex, with
`ε/M ≤ ν_m ≤ 1 − ε + ε/M`.
Added hypotheses: `0 ≤ μ`, `Σ μ = 1`, `0 ≤ ε ≤ 1`, `M ≥ 1`. -/
theorem floor_simplex {M : ℕ} (hM : 0 < M) (μ : Fin M → ℝ) (hμ0 : ∀ m, 0 ≤ μ m)
    (hμ : ∑ m, μ m = 1) {ε : ℝ} (hε0 : 0 ≤ ε) (hε1 : ε ≤ 1) :
    (∀ m, 0 ≤ (1 - ε) * μ m + ε / M) ∧
    ∑ m, ((1 - ε) * μ m + ε / M) = 1 ∧
    (∀ m, ε / M ≤ (1 - ε) * μ m + ε / M) ∧
    (∀ m, (1 - ε) * μ m + ε / M ≤ 1 - ε + ε / M) := by
  have hMr : (0 : ℝ) < M := by exact_mod_cast hM
  have hμle : ∀ m, μ m ≤ 1 := by
    intro m
    rw [← hμ]
    exact Finset.single_le_sum (fun j _ => hμ0 j) (Finset.mem_univ m)
  have h1ε : 0 ≤ 1 - ε := by linarith
  refine ⟨fun m => ?_, ?_, fun m => ?_, fun m => ?_⟩
  · have := hμ0 m; positivity
  · rw [Finset.sum_add_distrib, ← Finset.mul_sum, hμ, Finset.sum_const, Finset.card_univ,
      Fintype.card_fin, nsmul_eq_mul]
    field_simp; ring
  · have := hμ0 m; nlinarith
  · have := hμle m
    nlinarith

/-- Doc (§8b): Bayes update of the model weights, `μ'_m = μ_m L_m / Σ_j μ_j L_j`, stays in the simplex;
and if all likelihoods are equal (`L_m = c`), `μ' = μ` (no information, no change).
Added hypotheses: `L_m > 0`, `μ ≥ 0`, `Σ μ = 1`, `Σ μ_j L_j > 0` (this last follows from the others, but is
stated as in the brief; the equal-likelihood part needs only `Σ μ = 1` and `c ≠ 0`). -/
theorem bayes_update {M : ℕ} (μ L : Fin M → ℝ) (hμ0 : ∀ m, 0 ≤ μ m) (hμ : ∑ m, μ m = 1)
    (hL : ∀ m, 0 < L m) (hden : 0 < ∑ j, μ j * L j) :
    (∀ m, 0 ≤ μ m * L m / ∑ j, μ j * L j) ∧
    ∑ m, μ m * L m / ∑ j, μ j * L j = 1 := by
  refine ⟨fun m => ?_, ?_⟩
  · have := mul_nonneg (hμ0 m) (hL m).le
    positivity
  · rw [← Finset.sum_div, div_self hden.ne']

theorem bayes_update_equal {M : ℕ} (μ L : Fin M → ℝ) (hμ : ∑ m, μ m = 1) (c : ℝ) (hc : c ≠ 0)
    (hLc : ∀ m, L m = c) :
    ∀ m, μ m * L m / ∑ j, μ j * L j = μ m := by
  intro m
  have : ∑ j, μ j * L j = c := by
    simp_rw [hLc, ← Finset.sum_mul, hμ, one_mul]
  rw [this, hLc m]
  field_simp

end Audit.MultiModel
