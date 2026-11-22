import Audit.Chorus2
import Mathlib.Data.Matrix.Basic
import Mathlib.LinearAlgebra.Matrix.Trace
import Mathlib.Tactic.LinearCombination
import Mathlib.Tactic.Ring

/-!
# Extra items requested by the review: Thm 1 monotonicity in `v_k`, Cor 3.2 `R(ω) = Var(g_π|y)`,
Lemma 1.1 (exactness), 05 item 10 (Gram identity), Lemma 0 (unrolled local run).
-/

open Finset
open scoped Matrix

namespace Audit.Extra
open Audit.Chorus

variable {ι : Type*} [Fintype ι] [DecidableEq ι]

/-- `om` rewritten with `u = Λ/W`. -/
lemma om_eq {J : Finset ι} {π v : ι → ℝ} {t : ℝ} {k : ι} (hk : k ∈ J) :
    om J π v t k = π k * lam v t k + (Lam J π v t / Wsum J v t) * w v t k := by
  simp only [om, hk, if_true]; ring

/-- **Cor 3.2: `R(ω) = Var(g_π | y)`** i.e. `risk(ω) = Σ_J π_k² λ_k v_k + Σ_{k∉J} π_k² τ² + Λ²/W`. -/
theorem risk_eq_posterior_var {J : Finset ι} {π v : ι → ℝ} {t : ℝ}
    (hv : ∀ k ∈ J, 0 ≤ v k) (ht : 0 < t) (hJ : J.Nonempty) :
    risk J π v t (om J π v t)
      = ∑ k ∈ J, π k ^ 2 * lam v t k * v k + t * ∑ k ∈ Jᶜ, π k ^ 2 + Lam J π v t ^ 2 / Wsum J v t := by
  have hW := Wsum_pos hv ht hJ
  obtain ⟨u, hu⟩ : ∃ u, u = Lam J π v t / Wsum J v t := ⟨_, rfl⟩
  have hper : ∀ k ∈ J, t * (om J π v t k - π k) ^ 2 + (om J π v t k) ^ 2 * v k
      = w v t k * u ^ 2 + π k ^ 2 * lam v t k * v k := by
    intro k hk
    have e : om J π v t k = π k * lam v t k + u * w v t k := by rw [om_eq hk, hu]
    rw [e]
    have hvk := hv k hk
    unfold w lam
    have h1 : v k + t ≠ 0 := by positivity
    have h2 : t + v k ≠ 0 := by positivity
    field_simp
    ring
  unfold risk
  have hsplit : ∑ k, (om J π v t k - π k) ^ 2
      = ∑ k ∈ J, (om J π v t k - π k) ^ 2 + ∑ k ∈ Jᶜ, π k ^ 2 := by
    rw [← Finset.sum_add_sum_compl J]
    congr 1
    apply Finset.sum_congr rfl; intro k hk
    have hk' : k ∉ J := Finset.mem_compl.mp hk
    rw [om_zero_off hk']; ring
  rw [hsplit, mul_add, add_assoc]
  have h2 : t * ∑ k ∈ J, (om J π v t k - π k) ^ 2 + ∑ k ∈ J, om J π v t k ^ 2 * v k
      = ∑ k ∈ J, (w v t k * u ^ 2 + π k ^ 2 * lam v t k * v k) := by
    rw [Finset.mul_sum, ← Finset.sum_add_distrib]
    exact Finset.sum_congr rfl hper
  have h3 : ∑ k ∈ J, (w v t k * u ^ 2 + π k ^ 2 * lam v t k * v k)
      = u ^ 2 * Wsum J v t + ∑ k ∈ J, π k ^ 2 * lam v t k * v k := by
    rw [Finset.sum_add_distrib, ← Finset.sum_mul]
    unfold Wsum; ring
  have h4 : u ^ 2 * Wsum J v t = Lam J π v t ^ 2 / Wsum J v t := by
    rw [hu]; field_simp
  linarith

/-- **Thm 1: `ω_k` is non-increasing in the client's own variance `v_k`**, other inputs fixed:
`v' = update v k y` with `0 ≤ x ≤ y`, `v = update v k x`. -/
theorem antitone_in_vk {J : Finset ι} {π v : ι → ℝ} {t : ℝ}
    (hπ0 : ∀ k, 0 ≤ π k) (hv : ∀ k ∈ J, 0 ≤ v k) (ht : 0 < t) (hJ : J.Nonempty) {k : ι} (hk : k ∈ J)
    {x y : ℝ} (hx : 0 ≤ x) (hxy : x ≤ y) :
    om J π (Function.update v k y) t k ≤ om J π (Function.update v k x) t k := by
  have hvx : ∀ i ∈ J, 0 ≤ Function.update v k x i := by
    intro i hi; by_cases h : i = k
    · subst h; simpa using hx
    · simpa [Function.update_of_ne h] using hv i hi
  have hvy : ∀ i ∈ J, 0 ≤ Function.update v k y i := by
    intro i hi; by_cases h : i = k
    · subst h; simpa using le_trans hx hxy
    · simpa [Function.update_of_ne h] using hv i hi
  -- Wm and Lm do not depend on v_k
  set Wm := ∑ i ∈ J.erase k, w v t i with hWm
  set Lm := ∑ i ∈ J.erase k, π i * (1 - lam v t i) + ∑ i ∈ Jᶜ, π i with hLm
  have key : ∀ z : ℝ, 0 ≤ z →
      om J π (Function.update v k z) t k
        = (π k * (1 + t * Wm) + Lm) * (1 / (z + t)) / (1 / (z + t) + Wm) := by
    intro z hz
    have hvz : ∀ i ∈ J, 0 ≤ Function.update v k z i := by
      intro i hi; by_cases h : i = k
      · subst h; simpa using hz
      · simpa [Function.update_of_ne h] using hv i hi
    have hfac := factorisation (π := π) hvz ht hJ hk
    have hW1 : Wsum J (Function.update v k z) t - w (Function.update v k z) t k = Wm := by
      unfold Wsum
      have := Finset.sum_erase_add J (fun i => w (Function.update v k z) t i) hk
      have e : ∑ i ∈ J.erase k, w (Function.update v k z) t i = Wm := by
        apply Finset.sum_congr rfl; intro i hi
        have : i ≠ k := Finset.ne_of_mem_erase hi
        simp [w, Function.update_of_ne this]
      linarith
    have hL1 : Lam J π (Function.update v k z) t - π k * (1 - lam (Function.update v k z) t k) = Lm := by
      unfold Lam
      have := Finset.sum_erase_add J (fun i => π i * (1 - lam (Function.update v k z) t i)) hk
      have e : ∑ i ∈ J.erase k, π i * (1 - lam (Function.update v k z) t i)
          = ∑ i ∈ J.erase k, π i * (1 - lam v t i) := by
        apply Finset.sum_congr rfl; intro i hi
        have : i ≠ k := Finset.ne_of_mem_erase hi
        simp [lam, Function.update_of_ne this]
      simp only [hLm]
      linarith
    rw [hfac, hW1, hL1]
    simp [w]
  rw [key y (le_trans hx hxy), key x hx]
  have hWm0 : 0 ≤ Wm := Finset.sum_nonneg (fun i hi => (w_pos hv ht (Finset.mem_of_mem_erase hi)).le)
  have hLm0 : 0 ≤ Lm := by
    have h1 : 0 ≤ ∑ i ∈ J.erase k, π i * (1 - lam v t i) := by
      apply Finset.sum_nonneg; intro i hi
      have hi' := Finset.mem_of_mem_erase hi
      rw [one_sub_lam hv ht hi']
      have := w_pos hv ht hi'; have := hv i hi'; have := hπ0 i; positivity
    have h2 : 0 ≤ ∑ i ∈ Jᶜ, π i := Finset.sum_nonneg (fun i _ => hπ0 i)
    linarith
  have hC : 0 ≤ π k * (1 + t * Wm) + Lm := by have := hπ0 k; positivity
  have hx' : 0 < x + t := by linarith
  have hy' : 0 < y + t := by linarith
  have hyx : 1 / (y + t) ≤ 1 / (x + t) := one_div_le_one_div_of_le hx' (by linarith)
  have hwy : 0 < 1 / (y + t) := by positivity
  have hwx : 0 < 1 / (x + t) := by positivity
  rw [mul_div_assoc, mul_div_assoc]
  apply mul_le_mul_of_nonneg_left _ hC
  rw [div_le_div_iff₀ (by positivity) (by positivity)]
  nlinarith [mul_nonneg hWm0 (sub_nonneg.mpr hyx)]

/-- **Lemma 1.1 (exactness)**: `Σ a_k (U S_k Vᵀ) = U (Σ a_k S_k) Vᵀ` (for any weights, any matrices). -/
theorem lora_core_exact {K m n r : Type*} [Fintype K] [Fintype m] [Fintype n] [Fintype r]
    [DecidableEq m] [DecidableEq n] [DecidableEq r]
    (a : K → ℝ) (U : Matrix m r ℝ) (V : Matrix n r ℝ) (S : K → Matrix r r ℝ) :
    ∑ k, a k • (U * S k * Vᵀ) = U * (∑ k, a k • S k) * Vᵀ := by
  rw [Matrix.mul_sum, Matrix.sum_mul]
  apply Finset.sum_congr rfl; intro k _
  rw [Matrix.mul_smul, Matrix.smul_mul]

/-- **05 item 10**: `⟨B_iA_i, B_jA_j⟩_F = tr((B_iᵀB_j)(A_jA_iᵀ))`. -/
theorem gram_factored {m r n : Type*} [Fintype m] [Fintype r] [Fintype n]
    [DecidableEq m] [DecidableEq r] [DecidableEq n]
    (Bi Bj : Matrix m r ℝ) (Ai Aj : Matrix r n ℝ) :
    (∑ a, ∑ b, (Bi * Ai) a b * (Bj * Aj) a b) = Matrix.trace ((Biᵀ * Bj) * (Aj * Aiᵀ)) := by
  have h1 : (∑ a, ∑ b, (Bi * Ai) a b * (Bj * Aj) a b) = Matrix.trace ((Bi * Ai)ᵀ * (Bj * Aj)) := by
    simp only [Matrix.trace, Matrix.diag, Matrix.mul_apply, Matrix.transpose_apply]
    rw [Finset.sum_comm]
  rw [h1, Matrix.transpose_mul]
  have : Aiᵀ * Biᵀ * (Bj * Aj) = Aiᵀ * (Biᵀ * Bj * Aj) := by simp [Matrix.mul_assoc]
  rw [this, Matrix.trace_mul_comm, Matrix.mul_assoc]

/-- **Lemma 0 (unrolled local run, scalar)**: `e_{j+1} = u e_j − ηξ_j` ⇒
`e_a = u^a e_0 − η Σ_{j<a} u^{a−1−j} ξ_j`. -/
theorem unroll (u η e0 : ℝ) (ξ e : ℕ → ℝ) (h0 : e 0 = e0) (h : ∀ j, e (j + 1) = u * e j - η * ξ j)
    (a : ℕ) : e a = u ^ a * e0 - η * ∑ j ∈ range a, u ^ (a - 1 - j) * ξ j := by
  induction a with
  | zero => simp [h0]
  | succ n ih =>
    rw [h n, ih, Finset.sum_range_succ]
    have : ∑ j ∈ range n, u ^ (n + 1 - 1 - j) * ξ j = u * ∑ j ∈ range n, u ^ (n - 1 - j) * ξ j := by
      rw [Finset.mul_sum]; apply Finset.sum_congr rfl; intro j hj
      have hj' := Finset.mem_range.mp hj
      have : n + 1 - 1 - j = (n - 1 - j) + 1 := by omega
      rw [this, pow_succ]; ring
    rw [this]
    simp; ring

end Audit.Extra
