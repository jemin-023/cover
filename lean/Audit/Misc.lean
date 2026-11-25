import Mathlib.Data.Real.Basic
import Mathlib.Data.Real.Sqrt
import Mathlib.Algebra.BigOperators.Ring.Finset
import Mathlib.Algebra.Order.BigOperators.Ring.Finset
import Mathlib.Algebra.BigOperators.Fin
import Mathlib.Algebra.BigOperators.Field
import Mathlib.Algebra.Order.Chebyshev
import Mathlib.Tactic.FieldSimp
import Mathlib.Tactic.Positivity
import Mathlib.Tactic.Linarith
import Mathlib.Tactic.LinearCombination
import Mathlib.Tactic.NormNum

/-!
# Prop 7.5 / O6 (AR(2) variance, R_HB), Thm 5 skeleton, Prop 7.4 / Cor 7.1a algebra, T1/T2 algebra,
Cor 2a numbers.
-/

open Finset

namespace Audit.Misc

/-! ## Prop 7.5 (07) and O6 (theory.md): AR(2) stationary variance and `R_HB` -/

/-- Yule–Walker: `γ₀ = (1−φ₂)σ²/((1+φ₂)((1−φ₂)²−φ₁²))` for the AR(2) `y_t = φ₁y_{t−1} + φ₂y_{t−2} + ε_t`.
Added hypotheses: `φ₂ ≠ 1`, `(1+φ₂)((1−φ₂)²−φ₁²) ≠ 0` (doc: "stable"). -/
theorem ar2_variance (φ1 φ2 s2 g0 g1 g2 : ℝ)
    (h0 : g0 = φ1 * g1 + φ2 * g2 + s2) (h1 : g1 = φ1 * g0 + φ2 * g1) (h2 : g2 = φ1 * g1 + φ2 * g0)
    (hden : (1 + φ2) * ((1 - φ2) ^ 2 - φ1 ^ 2) ≠ 0) :
    g0 = (1 - φ2) * s2 / ((1 + φ2) * ((1 - φ2) ^ 2 - φ1 ^ 2)) := by
  rw [eq_div_iff hden]
  linear_combination (1 - φ2) * (h0 + φ2 * h2) + φ1 * (1 + φ2) * h1

/-- Specialisation to heavy ball (07 Prop 7.5): `φ₁ = 1+β−αh`, `φ₂ = −β`, `σ_ε² = α²σ²`:
`γ₀ = σ² α(1+β)/(h(1−β)(2(1+β)−αh))`. -/
theorem hb_variance (α β h σ2 : ℝ) (hα : α ≠ 0) (hh : h ≠ 0) (hβ : β ≠ 1) (hs : 2 * (1 + β) - α * h ≠ 0) :
    (1 - (-β)) * (α ^ 2 * σ2) / ((1 + (-β)) * ((1 - (-β)) ^ 2 - (1 + β - α * h) ^ 2))
      = σ2 * α * (1 + β) / (h * (1 - β) * (2 * (1 + β) - α * h)) := by
  have h1 : (1 - β) ≠ 0 := sub_ne_zero.mpr (Ne.symm hβ)
  have e : (1 - (-β)) ^ 2 - (1 + β - α * h) ^ 2 = α * h * (2 * (1 + β) - α * h) := by ring
  have e1 : (1 : ℝ) + -β = 1 - β := by ring
  have e2 : (1 : ℝ) - -β = 1 + β := by ring
  rw [e, e1, e2]
  field_simp

/-- `γ₀ = (1/h²)(σ²/R_HB)` with `R_HB = (1−β)(2(1+β)−αh)/(αh(1+β))` (07 Prop 7.5 / O6 step 2). -/
theorem RHB_form (α β h σ2 : ℝ) (hα : α ≠ 0) (hh : h ≠ 0) (hβ : β ≠ 1) (hβ' : 1 + β ≠ 0)
    (hs : 2 * (1 + β) - α * h ≠ 0) :
    σ2 * α * (1 + β) / (h * (1 - β) * (2 * (1 + β) - α * h))
      = (1 / h ^ 2) * (σ2 / ((1 - β) * (2 * (1 + β) - α * h) / (α * h * (1 + β)))) := by
  have h1 : (1 - β) ≠ 0 := sub_ne_zero.mpr (Ne.symm hβ)
  field_simp

/-- Fixed `α_eff`: `R_HB = 2/(α_eff h) − (1−β)/(1+β)` with `α = α_eff (1−β)`. -/
theorem RHB_alpha_eff (αe β h : ℝ) (hαe : αe ≠ 0) (hh : h ≠ 0) (hβ : β ≠ 1) (hβ' : 1 + β ≠ 0) :
    (1 - β) * (2 * (1 + β) - αe * (1 - β) * h) / (αe * (1 - β) * h * (1 + β))
      = 2 / (αe * h) - (1 - β) / (1 + β) := by
  have h1 : (1 - β) ≠ 0 := sub_ne_zero.mpr (Ne.symm hβ)
  field_simp

/-- Doc numbers: `α_eff h = 0.1`: `R_HB = 19, 19.667, 19.947` (β = 0, .5, .9); and `αh = 1.5`: `.333 → .4`. -/
example : (2 / (0.1 : ℝ) - (1 - 0) / (1 + 0) = 19) ∧
    (abs (2 / (0.1 : ℝ) - (1 - 0.5) / (1 + 0.5) - 19.67) < 0.01) ∧
    (abs (2 / (0.1 : ℝ) - (1 - 0.9) / (1 + 0.9) - 19.95) < 0.01) := by
  refine ⟨by norm_num, by norm_num [abs_lt], by norm_num [abs_lt]⟩

example : ((1 - 0) * (2 * (1 + 0) - 1.5) / (1.5 * (1 + 0)) : ℝ) = 1 / 3 ∧
    ((1 - 0.2) * (2 * (1 + 0.2) - 1.5) / (1.5 * (1 + 0.2)) : ℝ) = 2 / 5 := by
  constructor <;> norm_num

/-! ## Lemma 5/O6 Lagrangian: Prop W weights satisfy the KKT stationarity -/

/-- `ω_k = (π_k m_k + μ/2)/(m_k + v_k)` solves `2(ω_k − π_k)m_k + 2ω_k v_k = μ` (O6(b) step 9). -/
theorem propW_kkt (π m v μ ω : ℝ) (h : 0 < m + v) (hω : ω = (π * m + μ / 2) / (m + v)) :
    2 * (ω - π) * m + 2 * ω * v = μ := by
  subst hω
  field_simp
  ring

/-! ## Thm 5 skeleton (04): descent step and telescoping.  Abstraction: `a2 = ‖∇F_π‖²`, `e2 = ‖e_t‖²`,
`ip = ⟨∇F_π, e_t⟩`, with Cauchy–Schwarz `ip² ≤ a2·e2` (true in any real inner-product space).
The step `‖e‖² ≤ 3‖Σ(ω−π)∇F‖² + 3δ̄² + 3s̄²` and Cauchy–Schwarz with weights π are *hypotheses* here
(doc marks Thm 5 as [sketch]). -/
theorem descent_step (F0 F1 γ L a2 e2 ip V : ℝ) (hγ : 0 < γ) (hL : 0 ≤ L) (hLγ : L * γ ≤ 1 / 4)
    (ha : 0 ≤ a2) (he : 0 ≤ e2) (hV : 0 ≤ V) (hcs : ip ^ 2 ≤ a2 * e2)
    (hF : F1 ≤ F0 - γ * (a2 + ip) + (L * γ ^ 2 / 2) * (a2 + 2 * ip + e2 + V)) :
    F1 ≤ F0 - γ / 4 * a2 + 3 * γ / 4 * e2 + L * γ ^ 2 / 2 * V := by
  have hyoung : -(a2 + e2) / 2 ≤ ip := by
    by_contra hcon
    push_neg at hcon
    nlinarith [sq_nonneg (a2 - e2), sq_nonneg (ip + (a2 + e2) / 2)]
  have hm : 0 ≤ γ * (1 - L * γ) := by
    apply mul_nonneg hγ.le; linarith
  have key := mul_le_mul_of_nonneg_left hyoung hm
  nlinarith [key, mul_nonneg hL (sq_nonneg γ), mul_nonneg (mul_nonneg hL (sq_nonneg γ)) hV,
    mul_nonneg (mul_nonneg hL (sq_nonneg γ)) ha, mul_nonneg (mul_nonneg hL (sq_nonneg γ)) he,
    mul_nonneg hγ.le ha, mul_nonneg hγ.le he]

/-- Telescoped bound of Thm 5: from the per-round inequality (with `c_t(β²−1) ≤ 1/18`) get
`(1/T)Σ a_t ≤ 8(F₀−F*)/(γT) + 4Lγ V̄ + 18(χ̄²κ² + δ̄² + s̄²)`.  Constants 8, 4, 18 verified. -/
theorem averaged_bound (F : ℕ → ℝ) (a c d s V : ℕ → ℝ) (γ L κ2 b2 Fstar : ℝ) (T : ℕ) (hT : 0 < T)
    (hγ : 0 < γ) (hL : 0 ≤ L)
    (ha : ∀ t, 0 ≤ a t) (hc : ∀ t, 0 ≤ c t) (hcb : ∀ t, c t * b2 ≤ 1 / 18) (hV : ∀ t, 0 ≤ V t)
    (hF : ∀ t, t < T → F (t + 1) ≤ F t - γ / 4 * a t
      + 3 * γ / 4 * (3 * (c t * (κ2 + b2 * a t)) + 3 * d t + 3 * s t) + L * γ ^ 2 / 2 * V t)
    (hFT : Fstar ≤ F T) :
    (∑ t ∈ range T, a t) / T ≤ 8 * (F 0 - Fstar) / (γ * T) + 4 * L * γ * ((∑ t ∈ range T, V t) / T)
      + 18 * ((∑ t ∈ range T, c t * κ2) / T + (∑ t ∈ range T, d t) / T + (∑ t ∈ range T, s t) / T) := by
  have hstep : ∀ t, t < T → F (t + 1) ≤ F t - γ / 8 * a t
      + 9 * γ / 4 * (c t * κ2 + d t + s t) + L * γ ^ 2 / 2 * V t := by
    intro t ht
    have h1 := hF t ht
    have h2 : c t * (b2 * a t) ≤ a t / 18 := by
      have := mul_le_mul_of_nonneg_right (hcb t) (ha t); nlinarith
    nlinarith [mul_le_mul_of_nonneg_left h2 hγ.le]
  have hsum : F T ≤ F 0 - γ / 8 * ∑ t ∈ range T, a t
      + 9 * γ / 4 * (∑ t ∈ range T, c t * κ2 + ∑ t ∈ range T, d t + ∑ t ∈ range T, s t)
      + L * γ ^ 2 / 2 * ∑ t ∈ range T, V t := by
    have : ∀ n, n ≤ T → F n ≤ F 0 - γ / 8 * ∑ t ∈ range n, a t
        + 9 * γ / 4 * (∑ t ∈ range n, c t * κ2 + ∑ t ∈ range n, d t + ∑ t ∈ range n, s t)
        + L * γ ^ 2 / 2 * ∑ t ∈ range n, V t := by
      intro n
      induction n with
      | zero => intro _; simp
      | succ n ih =>
        intro hn
        have := hstep n (by omega)
        have := ih (by omega)
        simp only [Finset.sum_range_succ]
        nlinarith
    exact this T le_rfl
  have hTpos : (0 : ℝ) < T := by exact_mod_cast hT
  set SA := ∑ t ∈ range T, a t with hSA
  set SV := ∑ t ∈ range T, V t with hSV
  set SC := ∑ t ∈ range T, c t * κ2 with hSC
  set Sd := ∑ t ∈ range T, d t with hSd
  set Ss := ∑ t ∈ range T, s t with hSs
  have hmain : γ / 8 * SA ≤ (F 0 - Fstar) + 9 * γ / 4 * (SC + Sd + Ss) + L * γ ^ 2 / 2 * SV := by
    linarith
  have key : SA ≤ 8 * (F 0 - Fstar) / γ + 4 * L * γ * SV + 18 * (SC + Sd + Ss) := by
    have h8 := mul_le_mul_of_nonneg_left hmain (by positivity : (0 : ℝ) ≤ 8 / γ)
    have e1 : 8 / γ * (γ / 8 * SA) = SA := by field_simp
    have e2 : 8 / γ * ((F 0 - Fstar) + 9 * γ / 4 * (SC + Sd + Ss) + L * γ ^ 2 / 2 * SV)
        = 8 * (F 0 - Fstar) / γ + 4 * L * γ * SV + 18 * (SC + Sd + Ss) := by
      field_simp; ring
    linarith
  have hfin : (SA) / T ≤ (8 * (F 0 - Fstar) / γ + 4 * L * γ * SV + 18 * (SC + Sd + Ss)) / T :=
    div_le_div_of_nonneg_right key hTpos.le
  have e3 : (8 * (F 0 - Fstar) / γ + 4 * L * γ * SV + 18 * (SC + Sd + Ss)) / T
      = 8 * (F 0 - Fstar) / (γ * T) + 4 * L * γ * (SV / T) + 18 * (SC / T + Sd / T + Ss / T) := by
    field_simp
  rw [e3] at hfin
  exact hfin

/-! ## Prop 7.4 / Cor 7.1a algebra -/

/-- Prop 7.4 consequence: for `n ≥ r+2`, `(1−R²)(n−1)/(n−r−1) < 1 ⇔ R² > r/(n−1)`. -/
theorem borrow_iff (n r : ℕ) (R2 : ℝ) (hn : r + 2 ≤ n) :
    (1 - R2) * (((n : ℝ) - 1) / ((n : ℝ) - r - 1)) < 1 ↔ (r : ℝ) / ((n : ℝ) - 1) < R2 := by
  have h1 : (0 : ℝ) < (n : ℝ) - r - 1 := by
    have : (r : ℝ) + 2 ≤ n := by exact_mod_cast hn
    linarith
  have h2 : (0 : ℝ) < (n : ℝ) - 1 := by
    have : (r : ℝ) + 2 ≤ n := by exact_mod_cast hn
    have : (0 : ℝ) ≤ r := Nat.cast_nonneg r
    linarith
  rw [← mul_div_assoc, div_lt_one h1, div_lt_iff₀ h2]
  constructor <;> intro h <;> nlinarith

/-- `(n−1)/(n−r−1) = 1 + r/(n−r−1)` (Prop 7.4, line 233). -/
theorem borrow_factor (n r : ℝ) (h : n - r - 1 ≠ 0) : (n - 1) / (n - r - 1) = 1 + r / (n - r - 1) := by
  field_simp; ring

/-- Cor 7.1a: `Σ_{N} x_k² ≥ 1/n` for `Σ x_k = 1` over `n = |N|` clients (so the renormalised estimate pays
`Π_out² Σ (π_k/Π_N)² ≥ Π_out²/n`).  Added hypothesis: `N` nonempty. -/
theorem sq_sum_ge {ι : Type*} (N : Finset ι) (x : ι → ℝ) (hN : N.Nonempty) (hx : ∑ k ∈ N, x k = 1) :
    1 / (N.card : ℝ) ≤ ∑ k ∈ N, x k ^ 2 := by
  have h := sq_sum_le_card_mul_sum_sq (s := N) (f := x)
  rw [hx] at h
  have hc : (0 : ℝ) < N.card := by exact_mod_cast Finset.card_pos.mpr hN
  rw [div_le_iff₀ hc]; linarith

/-! ## T1/T2/T1c algebra (08) -/

/-- T1 fixed point (08 §2): if `Σ ν_k φ_k (θ − θ_k) = 0` then `θ = Σ ω_k θ_k`, `ω_k = ν_k φ_k/Σ ν_j φ_j`. -/
theorem t1_fixed_point {ι : Type*} [Fintype ι] (ν φ θk : ι → ℝ) (θ : ℝ)
    (hpos : 0 < ∑ j, ν j * φ j) (hfix : ∑ k, ν k * φ k * (θ - θk k) = 0) :
    θ = ∑ k, (ν k * φ k / ∑ j, ν j * φ j) * θk k := by
  have h : θ * ∑ j, ν j * φ j = ∑ k, ν k * φ k * θk k := by
    have : ∑ k, ν k * φ k * (θ - θk k) = θ * ∑ j, ν j * φ j - ∑ k, ν k * φ k * θk k := by
      simp only [mul_sub, Finset.sum_sub_distrib, Finset.mul_sum]
      congr 1; apply Finset.sum_congr rfl; intro k _; ring
    linarith
  simp only [div_mul_eq_mul_div, ← Finset.sum_div]
  rw [eq_div_iff hpos.ne']
  exact h

/-- T1c core (08): if `c_kν_kφ̄_k(x₁) = Z₁π_k` and `c_kν_kφ̄_k(x₂) = Z₂π_k` for all k (equality `ω=π` at two
curvatures), with all quantities positive, then `φ̄_k(x₁)/φ̄_k(x₂) = Z₁/Z₂` for every k: the ratio does not
depend on k.  This is exactly the doc's displayed implication.  (Finding A02: the doc's follow-up "fails whenever
the step laws differ" is correct for equality on an *interval* of curvatures — the φ_a are polynomials of degree
a−1 with φ_a(0)=1, hence linearly independent — but at only two curvatures it is true only when the ratios
actually differ, as for a 1-step vs a 40-step client.) -/
theorem t1c_ratio {ι : Type*} (c ν π f1 f2 : ι → ℝ) (Z1 Z2 : ℝ)
    (hc : ∀ k, 0 < c k) (hν : ∀ k, 0 < ν k) (hπ : ∀ k, 0 < π k) (hf2 : ∀ k, 0 < f2 k) (hZ2 : 0 < Z2)
    (h1 : ∀ k, c k * ν k * f1 k = Z1 * π k) (h2 : ∀ k, c k * ν k * f2 k = Z2 * π k) (k : ι) :
    f1 k / f2 k = Z1 / Z2 := by
  have hk1 := h1 k; have hk2 := h2 k
  have hcn : 0 < c k * ν k := mul_pos (hc k) (hν k)
  rw [div_eq_div_iff (hf2 k).ne' hZ2.ne']
  have : c k * ν k * (f1 k * Z2) = c k * ν k * (Z1 * f2 k) := by
    calc c k * ν k * (f1 k * Z2) = (c k * ν k * f1 k) * Z2 := by ring
      _ = (Z1 * π k) * Z2 := by rw [hk1]
      _ = Z1 * (Z2 * π k) := by ring
      _ = Z1 * (c k * ν k * f2 k) := by rw [hk2]
      _ = c k * ν k * (Z1 * f2 k) := by ring
  exact mul_left_cancel₀ hcn.ne' this

/-- T2 (08 §3, steps 1–2): with `δ_k = H(θ_ref − θ_k)` and `v_k = δ_k − Σπ_jδ_j` (Σπ = 1),
`H(x − θ_k) − v_k = H(x − Σπ_jθ_j)` for every `θ_ref`. -/
theorem dfc_oracle {ι : Type*} [Fintype ι] (π θ : ι → ℝ) (hπ : ∑ k, π k = 1) (H x θref : ℝ) (k : ι) :
    H * (x - θ k) - ((H * (θref - θ k)) - ∑ j, π j * (H * (θref - θ j)))
      = H * (x - ∑ j, π j * θ j) := by
  have : ∑ j, π j * (H * (θref - θ j)) = H * θref - H * ∑ j, π j * θ j := by
    have e : ∀ j, π j * (H * (θref - θ j)) = H * θref * π j - H * (π j * θ j) := fun j => by ring
    simp only [e, Finset.sum_sub_distrib, ← Finset.mul_sum, hπ]; ring
  rw [this]; ring

/-- Lemma T3: the minimiser/minimum identity is `Algebra1.shrinkage_identity`; the bound `≤ min(τ²,V)` is `Algebra1.shrinkage_min_le`.  Cor 2a (02): numbers recomputed exactly. -/
example : (36 : ℚ) / (36 + 4) = 9 / 10 := by norm_num

/-- Cor 2a half-availability: `ρ₀ = 0.762`, `w̃₀ = 0.9506` (exact rationals). -/
example :
    let ρ0 : ℚ := (1 + 4 * (6 / 7) + 6 * (3 / 4) + 4 * (2 / 3) + 3 / 5) / 16
    let ρo : ℚ := (1 / 2) * ((1 / 8) * (1 / 7) + (3 / 8) * (1 / 8) + (3 / 8) * (1 / 9) + (1 / 8) * (1 / 10))
    (0.762 < ρ0 ∧ ρ0 < 0.7625) ∧ (0.9505 < 6 * ρ0 / (6 * ρ0 + 4 * ρo) ∧ 6 * ρ0 / (6 * ρ0 + 4 * ρo) < 0.9507) := by
  norm_num

end Audit.Misc
