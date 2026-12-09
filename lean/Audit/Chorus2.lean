import Audit.Chorus
import Mathlib.Tactic.LinearCombination
import Mathlib.Tactic.Ring

/-!
# Thm 2(c), Thm 3(a), Thm 4 weight-perturbation step (04_guarantees.md), Cor 3.2 KKT optimality.
-/

open Finset

namespace Audit.Chorus

variable {ι : Type*} [Fintype ι] [DecidableEq ι]
variable {J : Finset ι} {π v : ι → ℝ} {t : ℝ}

lemma om_zero_off (hk : k ∉ J) : om J π v t k = 0 := by simp [om, hk]

lemma om_nonneg (hπ0 : ∀ k, 0 ≤ π k) (hv : ∀ k ∈ J, 0 ≤ v k) (ht : 0 < t) (hJ : J.Nonempty) (k : ι) :
    0 ≤ om J π v t k := by
  by_cases hk : k ∈ J
  · have hW := Wsum_pos hv ht hJ
    simp only [om, hk, if_true]
    have h1 : 0 ≤ lam v t k := by
      unfold lam; have := hv k hk; positivity
    have := Lam_nonneg hπ0 hv ht (J := J) (π := π)
    have := w_pos hv ht hk
    have := hπ0 k
    positivity
  · simp [om_zero_off hk]

/-- risk `R(a) = τ² Σ_k (a_k − π_k)² + Σ_{k∈J} a_k² v_k` (Cor 3.2; a_k = 0 for k ∉ J). -/
noncomputable def risk (J : Finset ι) (π v : ι → ℝ) (t : ℝ) (a : ι → ℝ) : ℝ :=
  t * ∑ k, (a k - π k) ^ 2 + ∑ k ∈ J, a k ^ 2 * v k

/-- **Thm 2(c)** (exact excess risk): for `a` supported on `J` with `Σ a = 1`,
`R(a) − R(ω) = Σ_{k∈J} (a_k − ω_k)² (τ² + v_k)`. (Also Cor 3.2: ω is the minimiser of `R`.) -/
theorem excess_risk (hπ1 : ∑ k, π k = 1) (hv : ∀ k ∈ J, 0 ≤ v k) (ht : 0 < t) (hJ : J.Nonempty)
    (a : ι → ℝ) (ha0 : ∀ k, k ∉ J → a k = 0) (ha1 : ∑ k, a k = 1) :
    risk J π v t a - risk J π v t (om J π v t) = ∑ k ∈ J, (a k - om J π v t k) ^ 2 * (t + v k) := by
  set ω := om J π v t with hω
  set c := Lam J π v t / Wsum J v t with hc
  have key : ∀ k ∈ J, t * ((a k - π k) ^ 2 - (ω k - π k) ^ 2) + ((a k) ^ 2 - (ω k) ^ 2) * v k
      = (a k - ω k) ^ 2 * (t + v k) + 2 * (a k - ω k) * c := by
    intro k hk
    have := kkt (π := π) hv ht hJ hk
    rw [← hω, ← hc] at this
    linear_combination (2 * (a k - ω k)) * this
  have hsumJ : ∑ k ∈ J, (a k - ω k) = 0 := by
    have h1 : ∑ k ∈ J, a k = ∑ k, a k :=
      Finset.sum_subset (Finset.subset_univ J) (fun k _ hk => ha0 k hk)
    have h2 : ∑ k ∈ J, ω k = ∑ k, ω k :=
      Finset.sum_subset (Finset.subset_univ J) (fun k _ hk => om_zero_off hk)
    have h3 : ∑ k, ω k = 1 := sum_om hπ1 hv ht hJ
    rw [Finset.sum_sub_distrib, h1, h2, ha1, h3]; ring
  have hoff : ∀ k, k ∉ J → (a k - π k) ^ 2 - (ω k - π k) ^ 2 = 0 := by
    intro k hk; have h0 : ω k = 0 := om_zero_off hk
    rw [ha0 k hk, h0]; ring
  have hsq : ∑ k, ((a k - π k) ^ 2 - (ω k - π k) ^ 2) = ∑ k ∈ J, ((a k - π k) ^ 2 - (ω k - π k) ^ 2) :=
    (Finset.sum_subset (Finset.subset_univ J) (fun k _ hk => hoff k hk)).symm
  unfold risk
  have e1 : t * ∑ k, (a k - π k) ^ 2 + ∑ k ∈ J, a k ^ 2 * v k
      - (t * ∑ k, (ω k - π k) ^ 2 + ∑ k ∈ J, ω k ^ 2 * v k)
      = ∑ k ∈ J, (t * ((a k - π k) ^ 2 - (ω k - π k) ^ 2) + ((a k) ^ 2 - (ω k) ^ 2) * v k) := by
    rw [Finset.sum_add_distrib]
    have : t * ∑ k, (a k - π k) ^ 2 - t * ∑ k, (ω k - π k) ^ 2
        = ∑ k ∈ J, t * ((a k - π k) ^ 2 - (ω k - π k) ^ 2) := by
      rw [← mul_sub, ← Finset.sum_sub_distrib, hsq, Finset.mul_sum]
    have h2 : ∑ k ∈ J, ((a k) ^ 2 - (ω k) ^ 2) * v k
        = ∑ k ∈ J, a k ^ 2 * v k - ∑ k ∈ J, ω k ^ 2 * v k := by
      rw [← Finset.sum_sub_distrib]; apply Finset.sum_congr rfl; intro k _; ring
    linarith
  rw [e1, Finset.sum_congr rfl key, Finset.sum_add_distrib]
  have : ∑ k ∈ J, 2 * (a k - ω k) * c = 0 := by
    rw [← Finset.sum_mul, ← Finset.mul_sum, hsumJ]; ring
  rw [this, add_zero]

/-- **Thm 3(a)**: `‖ω − π‖₁ ≤ 2Λ`. The written proof sums over J only and omits `|ω_k−π_k| = π_k` for
`k ∉ J` (finding A07); the statement itself is true and proved here with that term included. -/
theorem l1_bound (hπ0 : ∀ k, 0 ≤ π k) (hv : ∀ k ∈ J, 0 ≤ v k) (ht : 0 < t) (hJ : J.Nonempty) :
    ∑ k, |om J π v t k - π k| ≤ 2 * Lam J π v t := by
  have hW := Wsum_pos hv ht hJ
  rw [← Finset.sum_add_sum_compl J]
  have hJ' : ∑ k ∈ J, |om J π v t k - π k|
      ≤ ∑ k ∈ J, (π k * (1 - lam v t k) + Lam J π v t * w v t k / Wsum J v t) := by
    apply Finset.sum_le_sum; intro k hk
    simp only [om, hk, if_true]
    have h1 : 0 ≤ π k * (1 - lam v t k) := by
      rw [one_sub_lam hv ht hk]
      have := w_pos hv ht hk; have := hv k hk; have := hπ0 k; positivity
    have h2 : 0 ≤ Lam J π v t * w v t k / Wsum J v t := by
      have := Lam_nonneg hπ0 hv ht (J := J) (π := π); have := w_pos hv ht hk; positivity
    have e : π k * lam v t k + Lam J π v t * w v t k / Wsum J v t - π k
        = -(π k * (1 - lam v t k)) + Lam J π v t * w v t k / Wsum J v t := by ring
    rw [e, abs_le]; constructor <;> linarith
  have hC : ∑ k ∈ Jᶜ, |om J π v t k - π k| = ∑ k ∈ Jᶜ, π k := by
    apply Finset.sum_congr rfl; intro k hk
    have hk' : k ∉ J := Finset.mem_compl.mp hk
    rw [om_zero_off hk']; simp [abs_of_nonneg (hπ0 k)]
  have hw : ∑ k ∈ J, (π k * (1 - lam v t k) + Lam J π v t * w v t k / Wsum J v t)
      = ∑ k ∈ J, π k * (1 - lam v t k) + Lam J π v t := by
    simp only [div_eq_mul_inv]
    rw [Finset.sum_add_distrib, ← Finset.sum_mul, ← Finset.mul_sum]
    have : Lam J π v t * Wsum J v t * (Wsum J v t)⁻¹ = Lam J π v t := by field_simp
    rw [show ∑ k ∈ J, w v t k = Wsum J v t from rfl, this]
  rw [hC]
  have hL : Lam J π v t = ∑ k ∈ J, π k * (1 - lam v t k) + ∑ k ∈ Jᶜ, π k := rfl
  linarith

/-- Weight perturbation bound (Thm 4): if the variance vectors `vp`, `va` differ only at one client `j ∈ J`,
then `Σ_k (ωᵖ_k − ωᵃ_k)² ≤ (ωᵃ_j · |vp_j − va_j| / τ²)²`.
Proof idea: the KKT identities `(τ²+vp_k) ωᵖ_k − τ²π_k = cP` and `(τ²+va_k) ωᵃ_k − τ²π_k = cA`
(`kkt`) are subtracted, and the constant difference `cP − cA` is eliminated using `Σ_k (ωᵖ_k − ωᵃ_k) = 0`. -/
theorem weight_perturbation (hπ1 : ∑ k, π k = 1) (hπ0 : ∀ k, 0 ≤ π k) (vp va : ι → ℝ)
    (hvp : ∀ k ∈ J, 0 ≤ vp k) (hva : ∀ k ∈ J, 0 ≤ va k) (ht : 0 < t) (hJ : J.Nonempty)
    (j : ι) (hj : j ∈ J) (hsame : ∀ k, k ≠ j → vp k = va k) :
    ∑ k, (om J π vp t k - om J π va t k) ^ 2
      ≤ (om J π va t j * |vp j - va j| / t) ^ 2 := by
  set oP := om J π vp t with hoP
  set oA := om J π va t with hoA
  set cP := Lam J π vp t / Wsum J vp t with hcP
  set cA := Lam J π va t / Wsum J va t with hcA
  have kP : ∀ k ∈ J, (t + vp k) * oP k - t * π k = cP := fun k hk => kkt hvp ht hJ hk
  have kA : ∀ k ∈ J, (t + va k) * oA k - t * π k = cA := fun k hk => kkt hva ht hJ hk
  set d : ι → ℝ := fun k => oP k - oA k with hd
  have hdoff : ∀ k, k ∉ J → d k = 0 := by
    intro k hk; simp only [hd, hoP, hoA, om_zero_off hk]; ring
  have hsumd : ∑ k ∈ J, d k = 0 := by
    have h1 : ∑ k ∈ J, oP k = ∑ k, oP k :=
      Finset.sum_subset (Finset.subset_univ J) (fun k _ hk => om_zero_off hk)
    have h2 : ∑ k ∈ J, oA k = ∑ k, oA k :=
      Finset.sum_subset (Finset.subset_univ J) (fun k _ hk => om_zero_off hk)
    have e1 : ∑ k, oP k = 1 := sum_om hπ1 hvp ht hJ
    have e2 : ∑ k, oA k = 1 := sum_om hπ1 hva ht hJ
    simp only [hd, Finset.sum_sub_distrib]; rw [h1, h2, e1, e2]; ring
  have hterm : ∀ k ∈ J, d k * ((t + vp k) * d k + (vp k - va k) * oA k) = d k * (cP - cA) := by
    intro k hk
    have := kP k hk; have := kA k hk
    have : (t + vp k) * d k + (vp k - va k) * oA k = cP - cA := by
      simp only [hd]; linarith
    rw [this]
  have hsum0 : ∑ k ∈ J, d k * ((t + vp k) * d k + (vp k - va k) * oA k) = 0 := by
    rw [Finset.sum_congr rfl hterm, ← Finset.sum_mul, hsumd]; ring
  have hsplit : ∑ k ∈ J, d k * ((t + vp k) * d k + (vp k - va k) * oA k)
      = ∑ k ∈ J, (t + vp k) * d k ^ 2 + (vp j - va j) * oA j * d j := by
    have h1 : ∀ k ∈ J, d k * ((t + vp k) * d k + (vp k - va k) * oA k)
        = (t + vp k) * d k ^ 2 + (vp k - va k) * oA k * d k := fun k _ => by ring
    rw [Finset.sum_congr rfl h1, Finset.sum_add_distrib]
    congr 1
    rw [Finset.sum_eq_single j]
    · intro k _ hkj; rw [hsame k hkj]; ring
    · intro hj'; exact absurd hj hj'
  have hS : t * ∑ k ∈ J, d k ^ 2 ≤ ∑ k ∈ J, (t + vp k) * d k ^ 2 := by
    rw [Finset.mul_sum]; apply Finset.sum_le_sum; intro k hk
    have := hvp k hk; nlinarith [sq_nonneg (d k)]
  have hoAj : 0 ≤ oA j := om_nonneg hπ0 hva ht hJ j
  set B := oA j * |vp j - va j| with hB
  have hB0 : 0 ≤ B := by positivity
  have hts : t * ∑ k ∈ J, d k ^ 2 ≤ B * |d j| := by
    have h1 : (vp j - va j) * oA j * d j ≤ oA j * |vp j - va j| * |d j| := by
      calc (vp j - va j) * oA j * d j = oA j * ((vp j - va j) * d j) := by ring
        _ ≤ oA j * |(vp j - va j) * d j| := mul_le_mul_of_nonneg_left (le_abs_self _) hoAj
        _ = oA j * |vp j - va j| * |d j| := by rw [abs_mul]; ring
    have h2 : (vp j - va j) * oA j * d j ≥ -(oA j * |vp j - va j| * |d j|) := by
      have := neg_abs_le ((vp j - va j) * d j)
      calc (vp j - va j) * oA j * d j = oA j * ((vp j - va j) * d j) := by ring
        _ ≥ oA j * (-|(vp j - va j) * d j|) := mul_le_mul_of_nonneg_left this hoAj
        _ = -(oA j * |vp j - va j| * |d j|) := by rw [abs_mul]; ring
    linarith
  set S := ∑ k ∈ J, d k ^ 2 with hSdef
  have hS0 : 0 ≤ S := Finset.sum_nonneg (fun k _ => sq_nonneg _)
  have hdj : d j ^ 2 ≤ S := Finset.single_le_sum (f := fun k => d k ^ 2) (fun k _ => sq_nonneg _) hj
  have hfull : ∑ k, (oP k - oA k) ^ 2 = S := by
    symm
    exact Finset.sum_subset (Finset.subset_univ J) (fun k _ hk => by rw [hdoff k hk]; ring)
  rw [hfull]
  have h1 : (t * S) ^ 2 ≤ (B * |d j|) ^ 2 := pow_le_pow_left₀ (by positivity) hts 2
  have h2 : (B * |d j|) ^ 2 ≤ B ^ 2 * S := by
    rw [mul_pow, sq_abs]; exact mul_le_mul_of_nonneg_left hdj (sq_nonneg B)
  rcases hS0.eq_or_lt with h0 | hpos
  · rw [← h0]; positivity
  · have : t ^ 2 * S ≤ B ^ 2 := by nlinarith
    rw [div_pow, le_div_iff₀ (by positivity)]
    nlinarith

end Audit.Chorus
