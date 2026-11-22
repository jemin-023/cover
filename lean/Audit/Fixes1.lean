import Mathlib.MeasureTheory.Integral.Bochner.Basic
import Mathlib.Topology.Order.IntermediateValue
import Mathlib.Topology.Algebra.Order.Field
import Mathlib.Analysis.Complex.Basic
import Mathlib.Data.Fintype.Powerset
import Audit.Optim
import Audit.Optim2

/-!
# Fix pass 2026-11-22, part 1: Lean checks of the corrected statements (AUDIT_DISCREPANCIES §G)

One section per audit ID. Each theorem is the statement *as now written in the documents*.
-/

open Finset MeasureTheory

namespace Audit.Fixes1

/-! ## Generic: second moment of a sum of pairwise-orthogonal terms -/

/-- `E[(Σ_k c_k X_k)²] = Σ_k c_k² E[X_k²]` when `E[X_j X_k] = 0` for `j ≠ k` (e.g. independent, mean zero). -/
theorem integral_sq_sum_orth {Ω ι : Type*} [MeasurableSpace Ω] (μ : Measure Ω) (s : Finset ι) (c : ι → ℝ)
    (X : ι → Ω → ℝ) (hint : ∀ j k, Integrable (fun ω => X j ω * X k ω) μ)
    (horth : ∀ j k, j ≠ k → ∫ ω, X j ω * X k ω ∂μ = 0) :
    ∫ ω, (∑ k ∈ s, c k * X k ω) ^ 2 ∂μ = ∑ k ∈ s, c k ^ 2 * ∫ ω, X k ω * X k ω ∂μ := by
  classical
  have e : ∀ ω, (∑ k ∈ s, c k * X k ω) ^ 2 = ∑ j ∈ s, ∑ k ∈ s, (c j * c k) * (X j ω * X k ω) := by
    intro ω; rw [sq, Finset.sum_mul_sum]
    apply Finset.sum_congr rfl; intro j _; apply Finset.sum_congr rfl; intro k _; ring
  simp_rw [e]
  rw [integral_finsetSum _ (fun j _ => integrable_finsetSum _ (fun k _ => (hint j k).const_mul _))]
  apply Finset.sum_congr rfl; intro j hj
  rw [integral_finsetSum _ (fun k _ => (hint j k).const_mul _)]
  simp_rw [integral_const_mul]
  rw [Finset.sum_eq_single j]
  · ring
  · intro k _ hk; rw [horth j k (Ne.symm hk)]; ring
  · intro h; exact absurd hj h

/-! ## A01 (`08` §4, corrected): gauge-centred fixed point and the aggregate shrinkage -/

/-- Fixed point with the gauge term: if `h(θ°−θ*) = Σ_k ν̃_k ε_k` with the centred error
`ε_k = e_k − Σ_j π_j e_j`, `e_k = −r_k`, and `Σ ν̃ = 1`, then `θ° − θ* = −(1/h) Σ_k (ν̃_k − π_k) r_k`. -/
theorem a01_fixed_point {ι : Type*} [Fintype ι] (ν π r : ι → ℝ) (h θo θs : ℝ) (hh : h ≠ 0)
    (hν : ∑ k, ν k = 1)
    (hfix : h * (θo - θs) = ∑ k, ν k * (-r k - ∑ j, π j * (-r j))) :
    θo - θs = -(1 / h) * ∑ k, (ν k - π k) * r k := by
  have g := Optim2.gauge_identity ν π (fun k => -r k) (fun k => -r k - ∑ j, π j * (-r j)) hν (fun k => rfl)
  rw [g] at hfix
  have : ∑ k, (ν k - π k) * -r k = -∑ k, (ν k - π k) * r k := by
    rw [← Finset.sum_neg_distrib]; apply Finset.sum_congr rfl; intro k _; ring
  rw [this] at hfix
  field_simp
  linarith

/-- The gauge `θ_ref` drops out: adding a common vector `g` to every residual does not change
`Σ (ν̃_k − π_k) r_k` (needs `Σν̃ = Σπ = 1`). -/
theorem a01_gauge_free {ι : Type*} [Fintype ι] (ν π r : ι → ℝ) (g : ℝ) (hν : ∑ k, ν k = 1)
    (hπ : ∑ k, π k = 1) :
    ∑ k, (ν k - π k) * (r k + g) = ∑ k, (ν k - π k) * r k := by
  have : ∀ k, (ν k - π k) * (r k + g) = (ν k - π k) * r k + g * ν k - g * π k := fun k => by ring
  simp only [this, Finset.sum_add_distrib, Finset.sum_sub_distrib, ← Finset.mul_sum, hν, hπ]; ring

/-- Global λ: with `δ̂_k = δ_k + ε_k` and `r_k = δ_k − λδ̂_k`,
`Σ(ν̃−π) r = (1−λ)Σ(ν̃−π)δ − λΣ(ν̃−π)ε`. -/
theorem a01_split {ι : Type*} [Fintype ι] (ν π δ ε : ι → ℝ) (l : ℝ) :
    ∑ k, (ν k - π k) * (δ k - l * (δ k + ε k))
      = (1 - l) * ∑ k, (ν k - π k) * δ k - l * ∑ k, (ν k - π k) * ε k := by
  rw [Finset.mul_sum, Finset.mul_sum, ← Finset.sum_sub_distrib]
  apply Finset.sum_congr rfl; intro k _; ring

/-- **A01 excess.** Offsets `δ_k = g + d_k` (common part `g`, arbitrary; centred parts `d_k` with second moment
`τ²`), memory errors `ε_k` (second moment `V_k`), all of `d_1..d_K, ε_1..ε_K` pairwise orthogonal.
Then `E[(Σ_k(ν̃_k−π_k) r_k)²] = (1−λ)²Σ(ν̃−π)²τ² + λ²Σ(ν̃−π)²V_k`, whatever `g` is.
(Multiply by `1/(2h)` for the excess `(1−λ)²T + λ²E_ε` of `08` §4.) -/
theorem a01_excess {Ω ι : Type*} [MeasurableSpace Ω] [Fintype ι] (μ : Measure Ω) (ν π V : ι → ℝ)
    (hν : ∑ k, ν k = 1) (hπ : ∑ k, π k = 1) (g : Ω → ℝ) (d ε : ι → Ω → ℝ) (l τ2 : ℝ)
    (Y : ι ⊕ ι → Ω → ℝ) (hYl : ∀ k, Y (Sum.inl k) = d k) (hYr : ∀ k, Y (Sum.inr k) = ε k)
    (hint : ∀ i j, Integrable (fun ω => Y i ω * Y j ω) μ)
    (horth : ∀ i j, i ≠ j → ∫ ω, Y i ω * Y j ω ∂μ = 0)
    (hd : ∀ k, ∫ ω, d k ω * d k ω ∂μ = τ2) (hε : ∀ k, ∫ ω, ε k ω * ε k ω ∂μ = V k) :
    ∫ ω, (∑ k, (ν k - π k) * ((g ω + d k ω) - l * ((g ω + d k ω) + ε k ω))) ^ 2 ∂μ
      = (1 - l) ^ 2 * ∑ k, (ν k - π k) ^ 2 * τ2 + l ^ 2 * ∑ k, (ν k - π k) ^ 2 * V k := by
  let c : ι ⊕ ι → ℝ := Sum.elim (fun k => (1 - l) * (ν k - π k)) (fun k => -l * (ν k - π k))
  have hpt : ∀ ω, ∑ k, (ν k - π k) * ((g ω + d k ω) - l * ((g ω + d k ω) + ε k ω))
      = ∑ i : ι ⊕ ι, c i * Y i ω := by
    intro ω
    rw [Fintype.sum_sum_type]
    simp only [c, Sum.elim_inl, Sum.elim_inr, hYl, hYr]
    have e1 : ∀ k, (ν k - π k) * ((g ω + d k ω) - l * ((g ω + d k ω) + ε k ω))
        = (1 - l) * (ν k - π k) * d k ω + -l * (ν k - π k) * ε k ω + (1 - l) * g ω * (ν k - π k) := by
      intro k; ring
    simp only [e1, Finset.sum_add_distrib, ← Finset.mul_sum, Finset.sum_sub_distrib, hν, hπ]; ring
  simp_rw [hpt]
  rw [integral_sq_sum_orth μ univ c Y hint horth, Fintype.sum_sum_type]
  simp only [c, Sum.elim_inl, Sum.elim_inr, hYl, hYr, hd, hε]
  rw [Finset.mul_sum, Finset.mul_sum]
  congr 1 <;> apply Finset.sum_congr rfl <;> intro k _ <;> ring

/-- Aggregate shrinkage: `(1−λ)²T + λ²E ≥ TE/(T+E)`, with equality at `λ = T/(T+E)`. -/
theorem a01_min (T E l : ℝ) (hT : 0 < T) (hE : 0 < E) :
    (1 - l) ^ 2 * T + l ^ 2 * E = T * E / (T + E) + (T + E) * (l - T / (T + E)) ^ 2 := by
  have : T + E ≠ 0 := by positivity
  field_simp; ring

/-! ## A03 (`08` T1, theory O8(a)): Σν = P(R ≠ ∅) -/

/-- With a law `P` on reporter sets and `ν_k = E[1{k∈R} π_k/π(R)]`, `Σ_k ν_k = Σ_{R ≠ ∅} P(R)`. -/
theorem a03_sum_nu {ι : Type*} [Fintype ι] [DecidableEq ι] (P : Finset ι → ℝ) (π : ι → ℝ)
    (hπ : ∀ k, 0 < π k) :
    ∑ k, ∑ R : Finset ι, P R * (if k ∈ R then π k / ∑ j ∈ R, π j else 0)
      = ∑ R : Finset ι, if R.Nonempty then P R else 0 := by
  rw [Finset.sum_comm]
  apply Finset.sum_congr rfl; intro R _
  have e : ∀ k, P R * (if k ∈ R then π k / ∑ j ∈ R, π j else 0)
      = if k ∈ R then P R * (π k / ∑ j ∈ R, π j) else 0 := fun k => by split_ifs <;> simp
  simp only [e]
  rw [Finset.sum_ite_mem, Finset.univ_inter, ← Finset.mul_sum, ← Finset.sum_div]
  split_ifs with hR
  · have : 0 < ∑ j ∈ R, π j := Finset.sum_pos (fun j _ => hπ j) hR
    rw [div_self this.ne', mul_one]
  · rw [Finset.not_nonempty_iff_eq_empty.mp hR]; simp

/-- On the GPT-2 law client `k0` always reports (`P R = 0` if `k0 ∉ R`), so `Σν = ΣP = 1`. -/
theorem a03_gpt2 {ι : Type*} [Fintype ι] [DecidableEq ι] (P : Finset ι → ℝ) (π : ι → ℝ)
    (hπ : ∀ k, 0 < π k) (k0 : ι) (hk0 : ∀ R, k0 ∉ R → P R = 0) (hP : ∑ R : Finset ι, P R = 1) :
    ∑ k, ∑ R : Finset ι, P R * (if k ∈ R then π k / ∑ j ∈ R, π j else 0) = 1 := by
  rw [a03_sum_nu P π hπ, ← hP]
  apply Finset.sum_congr rfl; intro R _
  split_ifs with hR
  · rfl
  · rw [Finset.not_nonempty_iff_eq_empty.mp hR]; exact (hk0 ∅ (Finset.notMem_empty k0)).symm

/-- O8(a) corrected: the fixed point of `Σ_k ν_k (θ − θ_k) = 0` is `Σνθ/Σν` (not `Σνθ` unless `Σν = 1`). -/
theorem a03_unfilter_fixed_point {ι : Type*} [Fintype ι] (ν θk : ι → ℝ) (θ : ℝ)
    (hpos : 0 < ∑ j, ν j) (hfix : ∑ k, ν k * (θ - θk k) = 0) :
    θ = (∑ k, ν k * θk k) / ∑ j, ν j := by
  rw [eq_div_iff hpos.ne']
  have : ∑ k, ν k * (θ - θk k) = θ * ∑ j, ν j - ∑ k, ν k * θk k := by
    rw [Finset.mul_sum, ← Finset.sum_sub_distrib]; apply Finset.sum_congr rfl; intro k _; ring
  linarith

/-- A03 witness: two clients, each reporting w.p. 1/2 independently, π = (1/2,1/2): Σν = 3/4 = P(R≠∅). -/
example :
    let νk : ℝ := (1/4) * 1 + (1/4) * (1/2)   -- P({k}) · 1 + P({0,1}) · 1/2
    νk + νk = 3 / 4 := by norm_num

/-! ## A04 (`08` Lemma T3, corrected): second moment needs centred offsets -/

/-- `E[(δ − λ(δ+ε))²] = (1−λ)²E[δ²] + λ²E[ε²]` when `E[δε] = 0`. `E[δ²]` is the second moment. -/
theorem a04_second_moment {Ω : Type*} [MeasurableSpace Ω] (μ : Measure Ω) (δ ε : Ω → ℝ) (l : ℝ)
    (h1 : Integrable (fun ω => δ ω * δ ω) μ) (h2 : Integrable (fun ω => ε ω * ε ω) μ)
    (h3 : Integrable (fun ω => δ ω * ε ω) μ) (horth : ∫ ω, δ ω * ε ω ∂μ = 0) :
    ∫ ω, (δ ω - l * (δ ω + ε ω)) ^ 2 ∂μ
      = (1 - l) ^ 2 * ∫ ω, δ ω * δ ω ∂μ + l ^ 2 * ∫ ω, ε ω * ε ω ∂μ := by
  have e : ∀ ω, (δ ω - l * (δ ω + ε ω)) ^ 2
      = (1 - l) ^ 2 * (δ ω * δ ω) + l ^ 2 * (ε ω * ε ω) + (-2 * (1 - l) * l) * (δ ω * ε ω) := by
    intro ω; ring
  simp_rw [e]
  have hA : Integrable (fun ω => (1 - l) ^ 2 * (δ ω * δ ω)) μ := h1.const_mul _
  have hB : Integrable (fun ω => l ^ 2 * (ε ω * ε ω)) μ := h2.const_mul _
  have hC : Integrable (fun ω => (-2 * (1 - l) * l) * (δ ω * ε ω)) μ := h3.const_mul _
  rw [integral_add ?_ hC, integral_add hA hB, integral_const_mul, integral_const_mul,
    integral_const_mul, horth]
  · ring
  · exact hA.add hB

/-- Random effects with gauge `θ_ref = c`: `δ = −h·o` is centred with second moment `h²E[o²]`. -/
theorem a04_gauge_centred {Ω : Type*} [MeasurableSpace Ω] (μ : Measure Ω) (o : Ω → ℝ) (h : ℝ)
    (ho : ∫ ω, o ω ∂μ = 0) :
    ∫ ω, -h * o ω ∂μ = 0 ∧ ∫ ω, (-h * o ω) * (-h * o ω) ∂μ = h ^ 2 * ∫ ω, o ω * o ω ∂μ := by
  constructor
  · rw [integral_const_mul, ho, mul_zero]
  · have : ∀ ω, (-h * o ω) * (-h * o ω) = h ^ 2 * (o ω * o ω) := fun ω => by ring
    simp_rw [this]; rw [integral_const_mul]

/-- A04 witness: un-centred offset. Deterministic δ ≡ 1 (variance 0), ε ≡ 0, λ = 0: the residual second
moment is 1, not `(1−λ)²·Var δ + λ²V = 0`. -/
example : ((1 : ℝ) - 0 * (1 + 0)) ^ 2 = 1 ∧ (1 - (0 : ℝ)) ^ 2 * 0 + 0 ^ 2 * 0 = 0 := by norm_num

/-- O3 Remark 1 (cited in the corrected T3): a common component `g` of the δ̂ enters as
`g·Σ(ν̃_k−π_k)λ_k`; it cancels when all λ_k are equal ... -/
theorem a04_common_cancels {ι : Type*} [Fintype ι] (ν π : ι → ℝ) (l g : ℝ) (hν : ∑ k, ν k = 1)
    (hπ : ∑ k, π k = 1) : ∑ k, (ν k - π k) * (l * g) = 0 := by
  rw [← Finset.sum_mul, Finset.sum_sub_distrib, hν, hπ]; ring

/-- ... but not for unequal λ_k (K=2, ν̃=(1/4,3/4), π=(1/2,1/2), λ=(0,1), g=1: residual 1/4). -/
example : ((1/4 : ℝ) - 1/2) * (0 * 1) + (3/4 - 1/2) * (1 * 1) = 1 / 4 := by norm_num

/-! ## A05 (`02` Cor 2a): five clients, n = (6,1,1,1,1) -/

example : let n : Fin 5 → ℚ := ![6, 1, 1, 1, 1]
    n 0 / ∑ k, n k = 6 / 10 ∧ n 0 ^ 2 / ∑ k, n k ^ 2 = 9 / 10 := by
  simp [Fin.sum_univ_five]; norm_num

/-! ## A08 (`04` Thm 5 table): χ²(w̃‖uniform) = 3.0625 (all present) and ≈ 3.521 (half-available) -/

example : let w0 : ℚ := 9 / 10; let wo : ℚ := 1 / 40
    (w0 - 1/5) ^ 2 / (1/5) + 4 * ((wo - 1/5) ^ 2 / (1/5)) = 49 / 16 := by norm_num

example :
    let ρ0 : ℚ := (1 + 4 * (6 / 7) + 6 * (3 / 4) + 4 * (2 / 3) + 3 / 5) / 16
    let ρo : ℚ := (1 / 2) * ((1 / 8) * (1 / 7) + (3 / 8) * (1 / 8) + (3 / 8) * (1 / 9) + (1 / 8) * (1 / 10))
    let Z := 6 * ρ0 + 4 * ρo
    let χ2 := (6 * ρ0 / Z - 1/5) ^ 2 / (1/5) + 4 * ((ρo / Z - 1/5) ^ 2 / (1/5))
    3.520 < χ2 ∧ χ2 < 3.522 := by norm_num

/-! ## A09 (`07` Prop 7.5): `|β| < 1` is needed -/

/-- The Jury (Schur–Cohn) conditions `|φ₂| < 1`, `|φ₁| < 1 − φ₂` of the AR(2) recursion `y_{t+1} = φ₁y_t + φ₂y_{t−1} + noise` with `φ₁ = 1+β−G`,
`φ₂ = −β` are exactly `|β| < 1 ∧ 0 < G < 2(1+β)` (G = αh). -/
theorem a09_jury (β G : ℝ) :
    (|(-β)| < 1 ∧ |1 + β - G| < 1 - (-β)) ↔ (|β| < 1 ∧ 0 < G ∧ G < 2 * (1 + β)) := by
  rw [abs_neg]
  constructor
  · rintro ⟨h1, h2⟩
    obtain ⟨h2a, h2b⟩ := abs_lt.mp h2
    exact ⟨h1, by linarith, by linarith⟩
  · rintro ⟨h1, h2, h3⟩
    exact ⟨h1, abs_lt.mpr ⟨by linarith, by linarith⟩⟩

/-- Necessity of `|β| < 1`: the characteristic polynomial `z² − φ₁z + β` has root product β, so if
`|β| ≥ 1` some root lies on or outside the unit circle, whatever `G` is. -/
theorem a09_necessary (φ1 β : ℝ) (z1 z2 : ℂ)
    (hfac : ∀ z : ℂ, z ^ 2 - φ1 * z + β = (z - z1) * (z - z2)) (hβ : 1 ≤ |β|) :
    1 ≤ ‖z1‖ ∨ 1 ≤ ‖z2‖ := by
  have h0 := hfac 0
  simp at h0
  have hprod : ‖z1‖ * ‖z2‖ = |β| := by
    rw [← norm_mul, ← h0, Complex.norm_real, Real.norm_eq_abs]
  by_contra hc
  push_neg at hc
  have : ‖z1‖ * ‖z2‖ < 1 := by
    calc ‖z1‖ * ‖z2‖ ≤ ‖z1‖ * 1 := mul_le_mul_of_nonneg_left hc.2.le (norm_nonneg _)
      _ < 1 := by linarith [hc.1]
  linarith

/-- A09 witness: β = 2, G = 1 satisfies `0 < G < 2(1+β)` but `1 + i` is a root of `z² − 2z + 2` with
`|1+i|² = 2 > 1`: unstable. -/
example : (1 + Complex.I) ^ 2 - 2 * (1 + Complex.I) + 2 = 0 ∧ Complex.normSq (1 + Complex.I) = 2 ∧
    (0 : ℝ) < 1 ∧ (1 : ℝ) < 2 * (1 + 2) := by
  refine ⟨?_, ?_, by norm_num, by norm_num⟩
  · ring_nf; rw [Complex.I_sq]; ring
  · rw [Complex.normSq_apply]; simp; norm_num

/-! ## A11 (REPORT O2 row): the cap `(2−x)/x` fails on all of `x ∈ (1,2)` (at a = 3) -/

theorem a11_cap_fails (x : ℝ) (hx1 : 1 < x) (hx2 : x < 2) : (2 - x) / x < Optim.neff 3 x := by
  unfold Optim.neff Optim.S Optim.Q
  simp only [Finset.sum_range_succ, Finset.sum_range_zero]
  set u := 1 - x with hu
  have hu0 : u < 0 := by linarith
  have hx : 0 < x := by linarith
  have hQ' : (0 : ℝ) < 0 + u ^ (2 * 0) + u ^ (2 * 1) + u ^ (2 * 2) := by norm_num; positivity
  rw [div_lt_div_iff₀ hx hQ']
  have h2x : 2 - x = 1 + u := by rw [hu]; ring
  have hxu : x = 1 - u := by rw [hu]; ring
  rw [h2x, hxu]
  have hcube : 0 < -u ^ 3 := by nlinarith [sq_nonneg u, mul_pos (neg_pos.mpr hu0) (neg_pos.mpr hu0)]
  have hq : 0 < 1 + u + u ^ 2 := by nlinarith [sq_nonneg (u + 1/2)]
  have key : (0 + u ^ 0 + u ^ 1 + u ^ 2) ^ 2 * (1 - u) - (1 + u) * (0 + u ^ (2 * 0) + u ^ (2 * 1) + u ^ (2 * 2))
      = 2 * (-u ^ 3) * (1 + u + u ^ 2) := by ring
  nlinarith [mul_pos (mul_pos (by norm_num : (0:ℝ) < 2) hcube) hq]

/-! ## A13 (theory O6(c)): water-filling — existence of μ, uniqueness of ω, optimality -/

/-- Clipped KKT weight `ω_k(μ) = min(κ, max(0, (a_k + μ/2)/b_k))`, with `a_k = π_k m_k`, `b_k = m_k + v_k`. -/
noncomputable def wf (κ a b μ : ℝ) : ℝ := min κ (max 0 ((a + μ / 2) / b))

lemma wf_mono {κ a b : ℝ} (hb : 0 < b) {μ1 μ2 : ℝ} (h : μ1 ≤ μ2) : wf κ a b μ1 ≤ wf κ a b μ2 := by
  unfold wf
  apply min_le_min_left; apply max_le_max_left
  apply div_le_div_of_nonneg_right _ hb.le; linarith

lemma wf_cont (κ a b : ℝ) (hb : 0 < b) : Continuous (fun μ => wf κ a b μ) := by
  unfold wf; fun_prop

/-- Existence of a root of `Σ_k ω_k(μ) = 1` when `κ ≥ 0` and `Kκ ≥ 1`. -/
theorem a13_exists {ι : Type*} [Fintype ι] (κ : ℝ) (a b : ι → ℝ) (hb : ∀ k, 0 < b k) (hκ : 0 ≤ κ)
    (hK : 1 ≤ (Fintype.card ι : ℝ) * κ) : ∃ μ, ∑ k, wf κ (a k) (b k) μ = 1 := by
  set lo := -2 * ∑ k, |a k|
  set hi := 2 * ∑ k, (κ * b k + |a k|)
  have hlo : ∀ k, wf κ (a k) (b k) lo = 0 := by
    intro k; unfold wf
    have : a k + lo / 2 ≤ 0 := by
      have : |a k| ≤ ∑ j, |a j| := Finset.single_le_sum (fun j _ => abs_nonneg (a j)) (Finset.mem_univ k)
      simp only [lo]; linarith [le_abs_self (a k)]
    rw [max_eq_left (div_nonpos_of_nonpos_of_nonneg this (hb k).le)]; exact min_eq_right hκ
  have hhi : ∀ k, wf κ (a k) (b k) hi = κ := by
    intro k; unfold wf
    have h1 : κ * b k + |a k| ≤ ∑ j, (κ * b j + |a j|) :=
      Finset.single_le_sum (fun j _ => add_nonneg (mul_nonneg hκ (hb j).le) (abs_nonneg (a j))) (Finset.mem_univ k)
    have : κ ≤ (a k + hi / 2) / b k := by
      rw [le_div_iff₀ (hb k)]; simp only [hi]; linarith [neg_abs_le (a k)]
    rw [max_eq_right (le_trans hκ this)]; exact min_eq_left this
  have hle : lo ≤ hi := by
    simp only [lo, hi]
    have := Finset.sum_nonneg (fun j (_ : j ∈ univ) => add_nonneg (mul_nonneg hκ (hb j).le) (abs_nonneg (a j)))
    have := Finset.sum_nonneg (fun j (_ : j ∈ univ) => abs_nonneg (a j))
    linarith
  have hc : ContinuousOn (fun μ => ∑ k, wf κ (a k) (b k) μ) (Set.Icc lo hi) :=
    (continuous_finsetSum _ (fun k _ => wf_cont κ (a k) (b k) (hb k))).continuousOn
  have hivt := intermediate_value_Icc hle hc
  have h1 : (1 : ℝ) ∈ Set.Icc (∑ k, wf κ (a k) (b k) lo) (∑ k, wf κ (a k) (b k) hi) := by
    simp only [hlo, hhi, Finset.sum_const_zero, Finset.sum_const, Finset.card_univ, nsmul_eq_mul]
    exact ⟨by norm_num, hK⟩
  obtain ⟨μ, _, hμ⟩ := hivt h1
  exact ⟨μ, hμ⟩

/-- μ need not be unique, but ω is: two roots give the same weights. -/
theorem a13_omega_unique {ι : Type*} [Fintype ι] (κ : ℝ) (a b : ι → ℝ) (hb : ∀ k, 0 < b k) (μ1 μ2 : ℝ)
    (h1 : ∑ k, wf κ (a k) (b k) μ1 = 1) (h2 : ∑ k, wf κ (a k) (b k) μ2 = 1) (k : ι) :
    wf κ (a k) (b k) μ1 = wf κ (a k) (b k) μ2 := by
  wlog h : μ1 ≤ μ2 generalizing μ1 μ2
  · exact (this μ2 μ1 h2 h1 (le_of_not_ge h)).symm
  have hle : ∀ j ∈ univ, wf κ (a j) (b j) μ1 ≤ wf κ (a j) (b j) μ2 := fun j _ => wf_mono (hb j) h
  have heq := (Finset.sum_eq_sum_iff_of_le hle).mp (by rw [h1, h2])
  exact heq k (Finset.mem_univ k)

/-- Per-coordinate: the clipped value minimises `b(w − w0)²` over `[0, κ]`. -/
lemma clamp_opt (κ w0 w : ℝ) (hκ : 0 ≤ κ) (hw0 : 0 ≤ w) (hw1 : w ≤ κ) :
    (min κ (max 0 w0) - w0) ^ 2 ≤ (w - w0) ^ 2 := by
  rcases le_total w0 0 with h | h
  · rw [max_eq_left h, min_eq_right hκ]; nlinarith
  · rw [max_eq_right h]
    rcases le_total κ w0 with h' | h'
    · rw [min_eq_left h']; nlinarith
    · rw [min_eq_right h']; simp; positivity

/-- **Optimality** of the water-filling weights for
`min Σ_k (ω_k−π_k)²m_k + ω_k²v_k` s.t. `Σω = 1`, `0 ≤ ω_k ≤ κ`. -/
theorem a13_optimal {ι : Type*} [Fintype ι] (κ μ : ℝ) (π m v : ι → ℝ) (hb : ∀ k, 0 < m k + v k)
    (hκ : 0 ≤ κ) (hμ : ∑ k, wf κ (π k * m k) (m k + v k) μ = 1)
    (w : ι → ℝ) (hw0 : ∀ k, 0 ≤ w k) (hw1 : ∀ k, w k ≤ κ) (hw : ∑ k, w k = 1) :
    ∑ k, ((wf κ (π k * m k) (m k + v k) μ - π k) ^ 2 * m k + (wf κ (π k * m k) (m k + v k) μ) ^ 2 * v k)
      ≤ ∑ k, ((w k - π k) ^ 2 * m k + w k ^ 2 * v k) := by
  set ω := fun k => wf κ (π k * m k) (m k + v k) μ
  set w0 := fun k => (π k * m k + μ / 2) / (m k + v k)
  -- objective_k(x) − μx = b_k (x − w0_k)² + const_k
  have id : ∀ k x, (x - π k) ^ 2 * m k + x ^ 2 * v k
      = (m k + v k) * (x - w0 k) ^ 2 + μ * x + (π k ^ 2 * m k - (m k + v k) * w0 k ^ 2) := by
    intro k x; simp only [w0]; have := (hb k).ne'; field_simp; ring
  have hk : ∀ k, (m k + v k) * (ω k - w0 k) ^ 2 ≤ (m k + v k) * (w k - w0 k) ^ 2 :=
    fun k => mul_le_mul_of_nonneg_left (clamp_opt κ (w0 k) (w k) hκ (hw0 k) (hw1 k)) (hb k).le
  have hsum := Finset.sum_le_sum (fun k (_ : k ∈ univ) => hk k)
  simp only [id, Finset.sum_add_distrib, ← Finset.mul_sum]
  have hω1 : ∑ k, ω k = 1 := hμ
  rw [hω1, hw]; linarith

/-! ## A16 (theory O2b Remark): the ratio is ≈ 67.5 at x = .045 and ≈ 74.8 at x = .12 -/

/-- `t_1/t_40 = 40·S_40/Q_40` (since `t_a ∝ φ_aQ_a/S_a² = Q_a/(a S_a)`). -/
example : (67.4 : ℝ) < 40 * Optim.S 40 (9 / 200) / Optim.Q 40 (9 / 200) ∧
    40 * Optim.S 40 (9 / 200) / Optim.Q 40 (9 / 200) < 67.6 := by
  rw [Optim.S_closed 40 (by norm_num), Optim.Q_closed 40 (by norm_num) (by norm_num)]
  constructor <;> norm_num

example : (74.7 : ℝ) < 40 * Optim.S 40 (3 / 25) / Optim.Q 40 (3 / 25) ∧
    40 * Optim.S 40 (3 / 25) / Optim.Q 40 (3 / 25) < 74.8 := by
  rw [Optim.S_closed 40 (by norm_num), Optim.Q_closed 40 (by norm_num) (by norm_num)]
  constructor <;> norm_num

/-! ## A17, A18, A21, A22 and the R4 correction's ω numbers: quoted arithmetic -/

/-- A17: 0.0096/0.0149 = 64 %, 0.0096/0.0144 = 67 %. -/
example : (0.64 : ℚ) < 0.0096 / 0.0149 ∧ 0.0096 / 0.0149 < (0.645 : ℚ) ∧
    (0.666 : ℚ) < 0.0096 / 0.0144 ∧ 0.0096 / 0.0144 < (0.667 : ℚ) := by norm_num

/-- A18: the S1 EB-DFC/top-only column (1.14, 1.34, 1.26, 0.99, 1.19) spans 0.99–1.34. -/
example : let l : List ℚ := [1.14, 1.34, 1.26, 0.99, 1.19]
    (∀ x ∈ l, 0.99 ≤ x ∧ x ≤ 1.34) ∧ (0.99 : ℚ) ∈ l ∧ (1.34 : ℚ) ∈ l := by
  simp only [List.mem_cons, List.not_mem_nil, or_false, forall_eq_or_imp, forall_eq]; norm_num

/-- A21: .33 → .34 is +3 %; A22: 0.36 + 0.09 = 0.45 ≠ 0.4508. -/
example : (0.0303 : ℚ) < 0.34 / 0.33 - 1 ∧ 0.34 / 0.33 - 1 < (0.0304 : ℚ) ∧
    (0.36 : ℚ) + 0.09 = 0.45 ∧ (0.36 : ℚ) + 0.09 ≠ 0.4508 := by norm_num

/-- R4 correction (SUBMISSION, ROUND1_ABSTRACT): ω_k ∝ ν_kφ̄_k with ν=(.298,.256,.217,.136,.093),
φ̄=(.21,.40,.62,.91,.98) rounds to (.12,.20,.26,.24,.18). -/
example :
    let p : Fin 5 → ℚ := ![0.298 * 0.21, 0.256 * 0.40, 0.217 * 0.62, 0.136 * 0.91, 0.093 * 0.98]
    let Z := ∑ k, p k
    |p 0 / Z - 0.12| < 0.005 ∧ |p 1 / Z - 0.20| < 0.005 ∧ |p 2 / Z - 0.26| < 0.005 ∧
    |p 3 / Z - 0.24| < 0.005 ∧ |p 4 / Z - 0.18| < 0.005 := by
  simp [Fin.sum_univ_five]; norm_num [abs_lt]

end Audit.Fixes1
