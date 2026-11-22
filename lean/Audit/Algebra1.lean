import Mathlib.Data.Real.Basic
import Mathlib.Data.Real.Sqrt
import Mathlib.Algebra.Order.Chebyshev
import Mathlib.Data.Matrix.Basic
import Mathlib.Algebra.BigOperators.Ring.Finset
import Mathlib.Algebra.Order.BigOperators.Ring.Finset
import Mathlib.Algebra.Module.BigOperators
import Mathlib.Tactic.FieldSimp
import Mathlib.Tactic.Positivity
import Mathlib.Tactic.Linarith
import Mathlib.Tactic.Module

/-!
# Algebraic statements of `02_math/02`, `03`, `06`, `07` (Lean transcription)

Each theorem is preceded by the doc statement it formalises and a list of hypotheses added
beyond what the doc states (each is recorded as a finding in `AUDIT_DISCREPANCIES.md`).
-/

open Finset

namespace Audit.Algebra1

/-! ## Prop 1 (02): FedAvg-LoRA error is a factor cross-covariance
Doc: for any p ∈ Δ_K, `Σ p_k B_k A_k − B̄ Ā = Σ p_k (B_k − B̄)(A_k − Ā)`.
Added hypothesis: none beyond `Σ p = 1` (p ∈ Δ_K); non-negativity of p is not needed. -/
theorem lora_identity {K m r n : ℕ} (p : Fin K → ℝ) (hp : ∑ k, p k = 1)
    (B : Fin K → Matrix (Fin m) (Fin r) ℝ) (A : Fin K → Matrix (Fin r) (Fin n) ℝ) :
    ∑ k, p k • (B k * A k) - (∑ k, p k • B k) * (∑ k, p k • A k)
      = ∑ k, p k • ((B k - ∑ j, p j • B j) * (A k - ∑ j, p j • A j)) := by
  set Bb := ∑ j, p j • B j with hBb
  set Ab := ∑ j, p j • A j with hAb
  have e1 : ∑ k, p k • (B k * Ab) = Bb * Ab := by
    rw [hBb, Matrix.sum_mul]; simp [Matrix.smul_mul]
  have e2 : ∑ k, p k • (Bb * A k) = Bb * Ab := by
    rw [hAb, Matrix.mul_sum]; simp [Matrix.mul_smul]
  have e3 : ∑ k, p k • (Bb * Ab) = Bb * Ab := by
    rw [← Finset.sum_smul, hp, one_smul]
  have : ∀ k, p k • ((B k - Bb) * (A k - Ab))
      = p k • (B k * A k) - p k • (B k * Ab) - p k • (Bb * A k) + p k • (Bb * Ab) := by
    intro k; rw [Matrix.sub_mul, Matrix.mul_sub, Matrix.mul_sub]; simp [smul_sub, smul_add]; abel
  simp only [this, Finset.sum_add_distrib, Finset.sum_sub_distrib, e1, e2, e3]
  abel

/-! ## Prop 4 (02): one-step removal identity
Doc: for j ∈ S with S∖{j} nonempty, `Agg(S) − Agg(S∖{j}) = (p_j/P_S)(Δ_j − Agg(S∖{j}))`.
Added hypothesis: `P_{S∖{j}} ≠ 0` and `P_S ≠ 0` (doc only says "nonempty"). -/
noncomputable def Agg {ι V : Type*} [AddCommGroup V] [Module ℝ V] (p : ι → ℝ) (Δ : ι → V)
    (S : Finset ι) : V := (∑ k ∈ S, p k)⁻¹ • ∑ k ∈ S, p k • Δ k

theorem removal_identity {ι V : Type*} [DecidableEq ι] [AddCommGroup V] [Module ℝ V]
    (p : ι → ℝ) (Δ : ι → V) (S : Finset ι) (j : ι) (hj : j ∈ S)
    (hP' : ∑ k ∈ S.erase j, p k ≠ 0) (hP : ∑ k ∈ S, p k ≠ 0) :
    Agg p Δ S - Agg p Δ (S.erase j)
      = (p j / ∑ k ∈ S, p k) • (Δ j - Agg p Δ (S.erase j)) := by
  unfold Agg
  have hs : ∑ k ∈ S, p k = p j + ∑ k ∈ S.erase j, p k := (Finset.add_sum_erase _ _ hj).symm
  have ht : ∑ k ∈ S, p k • Δ k = p j • Δ j + ∑ k ∈ S.erase j, p k • Δ k :=
    (Finset.add_sum_erase _ _ hj).symm
  set P' := ∑ k ∈ S.erase j, p k
  set T' := ∑ k ∈ S.erase j, p k • Δ k
  rw [ht]
  rw [hs] at hP ⊢
  have key : T' = P' • (P'⁻¹ • T') := by rw [smul_smul, mul_inv_cancel₀ hP', one_smul]
  set a := P'⁻¹ • T' with ha
  rw [key]
  have hc : (p j + P')⁻¹ * (p j + P') = 1 := inv_mul_cancel₀ hP
  match_scalars
  · field_simp
  · field_simp
    ring

/-! ## Lemma 5.1 (03): noise transmission of linearised SGD
Doc: `C = (1−ημ)² C + η² Σ` ⇒ `C = ηΣ/(μ(2−ημ))`, and `μ²(‖β/μ‖² + C) = ‖β‖² + c Σ`, `c = ημ/(2−ημ)`,
for `0 < ημ < 2`. Scalar (one eigen-direction / isotropic) version. -/
theorem noise_transmission (η μ Se C : ℝ) (hμ : μ ≠ 0) (h0 : 0 < η * μ) (h2 : η * μ < 2)
    (hC : C = (1 - η * μ) ^ 2 * C + η ^ 2 * Se) :
    C = η * Se / (μ * (2 - η * μ)) := by
  have h2' : (2 - η * μ) ≠ 0 := by linarith
  have hη : η ≠ 0 := by rintro rfl; simp at h0
  field_simp
  have : C * (η * μ * (2 - η * μ)) = η ^ 2 * Se := by nlinarith [hC]
  have h3 : η * (C * μ * (2 - η * μ) - η * Se) = 0 := by linarith [this]
  rcases mul_eq_zero.mp h3 with h | h
  · exact absurd h hη
  · linarith

theorem noise_transmission_mse (η μ Se β : ℝ) (hμ : μ ≠ 0) (h2 : η * μ < 2) :
    μ ^ 2 * ((β / μ) ^ 2 + η * Se / (μ * (2 - η * μ))) = β ^ 2 + (η * μ / (2 - η * μ)) * Se := by
  have h2' : (2 - η * μ) ≠ 0 := by linarith
  field_simp

/-! ## Prop 6.3 (06): sufficient protected radius
Doc: `λ = τ²/(τ²+P+κ‖δ‖²/D)`; for `0 ≤ P ≤ τ²`, `κ > 0`: `λ ≥ 1/2 ⇔ ‖δ‖ ≤ sqrt(D(τ²−P)/κ)`;
replacing κ=q by κ=r scales the radius by `sqrt(q/r)`.
Added hypotheses: `D > 0`, `τ² > 0` (implicit). -/
theorem protected_radius (τ2 P κ D s : ℝ) (hτ : 0 < τ2) (hP : 0 ≤ P) (hPτ : P ≤ τ2) (hκ : 0 < κ)
    (hD : 0 < D) (hs : 0 ≤ s) :
    (1 / 2 ≤ τ2 / (τ2 + P + κ * s ^ 2 / D)) ↔ s ≤ Real.sqrt (D * (τ2 - P) / κ) := by
  have hden : 0 < τ2 + P + κ * s ^ 2 / D := by positivity
  have hy : 0 ≤ D * (τ2 - P) / κ := div_nonneg (mul_nonneg hD.le (by linarith)) hκ.le
  rw [Real.le_sqrt hs hy, le_div_iff₀ hden]
  constructor
  · intro h
    have h1 : κ * s ^ 2 / D ≤ τ2 - P := by linarith
    rw [div_le_iff₀ hD] at h1
    rw [le_div_iff₀ hκ]; nlinarith
  · intro h
    rw [le_div_iff₀ hκ] at h
    have : κ * s ^ 2 / D ≤ τ2 - P := by rw [div_le_iff₀ hD]; nlinarith
    linarith

theorem radius_scaling (D τ2 P q r : ℝ) (hq : 0 < q) (hr : 0 < r) (hD : 0 < D) (hP : P ≤ τ2) :
    Real.sqrt (D * (τ2 - P) / r) = Real.sqrt (D * (τ2 - P) / q) * Real.sqrt (q / r) := by
  rw [← Real.sqrt_mul (by have : 0 ≤ D * (τ2 - P) := mul_nonneg hD.le (by linarith); positivity)]
  congr 1; field_simp

/-! ## Lemma T3 (08): shrinkage
Doc: `(1−λ)²τ² + λ²V` is minimised at `λ* = τ²/(τ²+V)` with minimum `τ²V/(τ²+V) ≤ min(τ²,V)`.
Added hypotheses: `τ² > 0`, `V ≥ 0` (and, for the *meaning* "second moment", E δ_k = 0 — finding A04). -/
theorem shrinkage_identity (τ2 V l : ℝ) (hτ : 0 < τ2) (hV : 0 ≤ V) :
    (1 - l) ^ 2 * τ2 + l ^ 2 * V
      = τ2 * V / (τ2 + V) + (τ2 + V) * (l - τ2 / (τ2 + V)) ^ 2 := by
  have : τ2 + V ≠ 0 := by positivity
  field_simp; ring

theorem shrinkage_min_le (τ2 V : ℝ) (hτ : 0 < τ2) (hV : 0 ≤ V) :
    τ2 * V / (τ2 + V) ≤ min τ2 V := by
  have : 0 < τ2 + V := by positivity
  apply le_min
  · rw [div_le_iff₀ this]; nlinarith
  · rw [div_le_iff₀ this]; nlinarith

/-! ## Prop 7.3 (07): equal-compute crossover
Doc: top-only `D_low τ² + D_top v_top/(sR)`; full `2(D_low v_low + D_top v_top)/(sR)`;
full better iff `R > R* := (2 D_low v_low + D_top v_top)/(s D_low τ²)`; with cost ratio `c`:
`R* = [D_low v_low + (1−c) D_top v_top]/(c s D_low τ²)`. -/
theorem crossover_half (Dl Dt vl vt τ2 s R : ℝ) (hDl : 0 < Dl) (hτ : 0 < τ2) (hs : 0 < s) (hR : 0 < R) :
    (2 * (Dl * vl + Dt * vt) / (s * R) < Dl * τ2 + Dt * vt / (s * R))
      ↔ (2 * Dl * vl + Dt * vt) / (s * Dl * τ2) < R := by
  have hsR : 0 < s * R := by positivity
  have hsDl : 0 < s * Dl * τ2 := by positivity
  rw [div_lt_iff₀ hsDl, ← sub_pos]
  have e : Dl * τ2 + Dt * vt / (s * R) - 2 * (Dl * vl + Dt * vt) / (s * R)
      = (Dl * τ2 * (s * R) - (2 * Dl * vl + Dt * vt)) / (s * R) := by field_simp; ring
  rw [e, div_pos_iff_of_pos_right hsR]
  constructor <;> intro h <;> nlinarith

theorem crossover_general (Dl Dt vl vt τ2 s R c : ℝ) (hDl : 0 < Dl) (hτ : 0 < τ2) (hs : 0 < s)
    (hR : 0 < R) (hc : 0 < c) :
    (( Dl * vl + Dt * vt) / (c * s * R) < Dl * τ2 + Dt * vt / (s * R))
      ↔ (Dl * vl + (1 - c) * Dt * vt) / (c * s * Dl * τ2) < R := by
  have hsR : 0 < c * s * R := by positivity
  have hsDl : 0 < c * s * Dl * τ2 := by positivity
  rw [div_lt_iff₀ hsDl, ← sub_pos]
  have e : Dl * τ2 + Dt * vt / (s * R) - (Dl * vl + Dt * vt) / (c * s * R)
      = (c * s * R * Dl * τ2 - (Dl * vl + (1 - c) * Dt * vt)) / (c * s * R) := by field_simp; ring
  rw [e, div_pos_iff_of_pos_right hsR]
  constructor <;> intro h <;> nlinarith

end Audit.Algebra1
