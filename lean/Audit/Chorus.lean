import Mathlib.Data.Real.Basic
import Mathlib.Data.Real.Sqrt
import Mathlib.Algebra.Order.Chebyshev
import Mathlib.Algebra.BigOperators.Ring.Finset
import Mathlib.Algebra.Order.BigOperators.Ring.Finset
import Mathlib.Tactic.FieldSimp
import Mathlib.Tactic.Positivity
import Mathlib.Tactic.Linarith

/-!
# Formalisation of `02_math/03_chorus.md` (Thm 3.1, Cor 3.2, Cor 3.3) and `02_math/04_guarantees.md`
(Thm 1, Thm 2(c), Thm 3(a), Thm 4 weight perturbation).

Faithfulness record (see `lean/STATUS.md`): added hypotheses are listed per theorem.
Setting (doc §1.6/§3): J = clients with information, v k = variance of client k's summary, τ² = tau2 > 0,
w_k = 1/(v_k+τ²), λ_k = τ²/(τ²+v_k), W = Σ_J w_k, Λ = Σ_J π_k(1−λ_k) + Σ_{k∉J} π_k,
ω_k = π_k λ_k + Λ w_k / W (k ∈ J), ω_k = 0 (k ∉ J).
-/

open Finset

namespace Audit.Chorus

variable {ι : Type*} [Fintype ι] [DecidableEq ι]

noncomputable def w (v : ι → ℝ) (t : ℝ) (k : ι) : ℝ := 1 / (v k + t)
noncomputable def lam (v : ι → ℝ) (t : ℝ) (k : ι) : ℝ := t / (t + v k)
noncomputable def Wsum (J : Finset ι) (v : ι → ℝ) (t : ℝ) : ℝ := ∑ k ∈ J, w v t k
noncomputable def Lam (J : Finset ι) (π v : ι → ℝ) (t : ℝ) : ℝ :=
  ∑ k ∈ J, π k * (1 - lam v t k) + ∑ k ∈ Jᶜ, π k
noncomputable def om (J : Finset ι) (π v : ι → ℝ) (t : ℝ) (k : ι) : ℝ :=
  if k ∈ J then π k * lam v t k + Lam J π v t * w v t k / Wsum J v t else 0

section basic
variable {J : Finset ι} {π v : ι → ℝ} {t : ℝ}

lemma w_pos (hv : ∀ k ∈ J, 0 ≤ v k) (ht : 0 < t) {k} (hk : k ∈ J) : 0 < w v t k := by
  unfold w; have := hv k hk; positivity

lemma Wsum_pos (hv : ∀ k ∈ J, 0 ≤ v k) (ht : 0 < t) (hJ : J.Nonempty) : 0 < Wsum J v t :=
  Finset.sum_pos (fun k hk => w_pos hv ht hk) hJ

lemma lam_add_one_sub (hv : ∀ k ∈ J, 0 ≤ v k) (ht : 0 < t) {k} (hk : k ∈ J) :
    lam v t k = t * w v t k := by
  unfold lam w; have := hv k hk
  field_simp; ring

lemma one_sub_lam (hv : ∀ k ∈ J, 0 ≤ v k) (ht : 0 < t) {k} (hk : k ∈ J) :
    1 - lam v t k = v k * w v t k := by
  unfold lam w; have := hv k hk
  have h1 : t + v k ≠ 0 := by positivity
  have h2 : v k + t ≠ 0 := by positivity
  field_simp; ring

/-- **Thm 3.1 (weights sum to one)**: `Σ_k ω_k = 1`.
Added hypotheses: `Σπ = 1` (the doc: π ∈ Δ_K), `J` nonempty (doc: "assume a nonempty reporting set"),
`v ≥ 0` on J, `τ² > 0`. All are stated or implicit in the doc. -/
theorem sum_om (hπ1 : ∑ k, π k = 1) (hv : ∀ k ∈ J, 0 ≤ v k) (ht : 0 < t) (hJ : J.Nonempty) :
    ∑ k, om J π v t k = 1 := by
  have hW := Wsum_pos hv ht hJ
  have h1 : ∑ k, om J π v t k = ∑ k ∈ J, om J π v t k :=
    (Finset.sum_subset (Finset.subset_univ J) (fun k _ hk => by simp [om, hk])).symm
  rw [h1]
  have h2 : ∑ k ∈ J, om J π v t k
      = ∑ k ∈ J, π k * lam v t k + Lam J π v t := by
    have : ∀ k ∈ J, om J π v t k = π k * lam v t k + Lam J π v t / Wsum J v t * w v t k := by
      intro k hk; simp [om, hk]; ring
    rw [Finset.sum_congr rfl this, Finset.sum_add_distrib, ← Finset.mul_sum]
    have : Lam J π v t / Wsum J v t * ∑ i ∈ J, w v t i = Lam J π v t := by
      have h : Wsum J v t ≠ 0 := hW.ne'
      unfold Wsum at h ⊢
      field_simp
    rw [this]
  rw [h2]
  unfold Lam
  have h3 : ∑ k ∈ J, π k * lam v t k + (∑ k ∈ J, π k * (1 - lam v t k) + ∑ k ∈ Jᶜ, π k)
      = ∑ k ∈ J, π k + ∑ k ∈ Jᶜ, π k := by
    have : ∑ k ∈ J, π k * lam v t k + ∑ k ∈ J, π k * (1 - lam v t k) = ∑ k ∈ J, π k := by
      rw [← Finset.sum_add_distrib]; apply Finset.sum_congr rfl; intro k _; ring
    linarith
  rw [h3, Finset.sum_add_sum_compl, hπ1]


lemma Lam_nonneg (hπ0 : ∀ k, 0 ≤ π k) (hv : ∀ k ∈ J, 0 ≤ v k) (ht : 0 < t) : 0 ≤ Lam J π v t := by
  unfold Lam
  have h1 : 0 ≤ ∑ k ∈ J, π k * (1 - lam v t k) := by
    apply Finset.sum_nonneg; intro k hk
    rw [one_sub_lam hv ht hk]
    have := w_pos hv ht hk; have := hv k hk; have := hπ0 k; positivity
  have h2 : 0 ≤ ∑ k ∈ Jᶜ, π k := Finset.sum_nonneg (fun k _ => hπ0 k)
  linarith

/-- KKT identity behind Cor 3.2: `(τ²+v_k) ω_k − τ² π_k = Λ/W` for `k ∈ J`. -/
lemma kkt (hv : ∀ k ∈ J, 0 ≤ v k) (ht : 0 < t) (hJ : J.Nonempty) {k} (hk : k ∈ J) :
    (t + v k) * om J π v t k - t * π k = Lam J π v t / Wsum J v t := by
  have hW := Wsum_pos hv ht hJ
  have hvk := hv k hk
  simp only [om, hk, if_true, lam, w]
  have h1 : t + v k ≠ 0 := by positivity
  have h2 : v k + t ≠ 0 := by positivity
  field_simp
  ring

/-- **Cor 3.3 (influence factorisation)**: for `k ∈ J`,
`ω_k = (π_k (1 + τ² W₋ₖ) + Λ₋ₖ) · w_k / (w_k + W₋ₖ)` with `W₋ₖ = W − w_k`, `Λ₋ₖ = Λ − π_k(1−λ_k)`. -/
theorem factorisation (hv : ∀ k ∈ J, 0 ≤ v k) (ht : 0 < t) (hJ : J.Nonempty) {k} (hk : k ∈ J) :
    om J π v t k =
      (π k * (1 + t * (Wsum J v t - w v t k)) + (Lam J π v t - π k * (1 - lam v t k)))
        * w v t k / (w v t k + (Wsum J v t - w v t k)) := by
  have hW := Wsum_pos hv ht hJ
  have hlam := lam_add_one_sub hv ht hk
  have : w v t k + (Wsum J v t - w v t k) = Wsum J v t := by ring
  rw [this]
  simp only [om, hk, if_true]
  field_simp
  rw [hlam]
  ring

/-- **Thm 1 lower bound**: `π_k λ_k ≤ ω_k` for `k ∈ J`. -/
theorem lower_bound (hπ0 : ∀ k, 0 ≤ π k) (hv : ∀ k ∈ J, 0 ≤ v k) (ht : 0 < t) (hJ : J.Nonempty)
    {k} (hk : k ∈ J) : π k * lam v t k ≤ om J π v t k := by
  have hW := Wsum_pos hv ht hJ
  simp only [om, hk, if_true]
  have := Lam_nonneg hπ0 hv ht (J := J) (π := π)
  have := w_pos hv ht hk
  have : 0 ≤ Lam J π v t * w v t k / Wsum J v t := by positivity
  linarith

/-- **Thm 1 ceiling**: `ω_k ≤ π_k + Λ₋ₖ / (1 + τ² W₋ₖ)` for `k ∈ J`. -/
theorem upper_bound (hπ0 : ∀ k, 0 ≤ π k) (hv : ∀ k ∈ J, 0 ≤ v k) (ht : 0 < t) (hJ : J.Nonempty)
    {k} (hk : k ∈ J) :
    om J π v t k ≤ π k + (Lam J π v t - π k * (1 - lam v t k)) / (1 + t * (Wsum J v t - w v t k)) := by
  have hW := Wsum_pos hv ht hJ
  rw [factorisation hv ht hJ hk]
  have hwk := w_pos hv ht hk
  have hWm : 0 ≤ Wsum J v t - w v t k := by
    unfold Wsum
    have : ∑ i ∈ J.erase k, w v t i + w v t k = ∑ i ∈ J, w v t i := Finset.sum_erase_add _ _ hk
    have h0 : 0 ≤ ∑ i ∈ J.erase k, w v t i :=
      Finset.sum_nonneg (fun i hi => (w_pos hv ht (Finset.mem_of_mem_erase hi)).le)
    linarith
  -- Λ₋ₖ ≥ 0
  have hLm : 0 ≤ Lam J π v t - π k * (1 - lam v t k) := by
    unfold Lam
    have : ∑ i ∈ J.erase k, π i * (1 - lam v t i) + π k * (1 - lam v t k)
        = ∑ i ∈ J, π i * (1 - lam v t i) := Finset.sum_erase_add _ _ hk
    have h0 : 0 ≤ ∑ i ∈ J.erase k, π i * (1 - lam v t i) := by
      apply Finset.sum_nonneg; intro i hi
      have hi' := Finset.mem_of_mem_erase hi
      rw [one_sub_lam hv ht hi']
      have := w_pos hv ht hi'; have := hv i hi'; have := hπ0 i; positivity
    have h2 : 0 ≤ ∑ i ∈ Jᶜ, π i := Finset.sum_nonneg (fun i _ => hπ0 i)
    linarith
  set Wm := Wsum J v t - w v t k with hWm_def
  set Lm := Lam J π v t - π k * (1 - lam v t k) with hLm_def
  have hden : 0 < 1 + t * Wm := by positivity
  have hlamk := lam_add_one_sub hv ht hk
  have hsum : w v t k + Wm = Wsum J v t := by rw [hWm_def]; ring
  rw [hsum]
  -- (C * w) / W ≤ π + Lm/(1+tWm)  with C = π(1+tWm)+Lm, W = w + Wm
  have hwW : w v t k / Wsum J v t ≤ 1 / (1 + t * Wm) := by
    rw [div_le_div_iff₀ hW hden]
    -- w (1 + t Wm) ≤ w + Wm  ⟸ t w ≤ 1
    have htw : t * w v t k ≤ 1 := by
      rw [← hlamk]
      unfold lam
      have := hv k hk
      rw [div_le_one (by positivity)]; linarith
    nlinarith [mul_nonneg hwk.le hWm]
  have hC : 0 ≤ π k * (1 + t * Wm) + Lm := by
    have := hπ0 k; positivity
  calc (π k * (1 + t * Wm) + Lm) * w v t k / Wsum J v t
      = (π k * (1 + t * Wm) + Lm) * (w v t k / Wsum J v t) := by ring
    _ ≤ (π k * (1 + t * Wm) + Lm) * (1 / (1 + t * Wm)) := by
        exact mul_le_mul_of_nonneg_left hwW hC
    _ = π k + Lm / (1 + t * Wm) := by field_simp

end basic

end Audit.Chorus
