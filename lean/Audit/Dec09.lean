import Mathlib.Analysis.InnerProductSpace.Basic
import Mathlib.Analysis.SpecialFunctions.Exp
import Mathlib.Analysis.SpecialFunctions.Pow.Real
import Mathlib.Data.Nat.Choose.Sum
import Mathlib.Data.Nat.Choose.Basic
import Mathlib.Algebra.BigOperators.Ring.Finset
import Mathlib.LinearAlgebra.Matrix.PosDef
import Mathlib.LinearAlgebra.Matrix.SchurComplement
import Mathlib.Tactic.FieldSimp
import Mathlib.Tactic.Positivity
import Mathlib.Tactic.Linarith
import Mathlib.Tactic.NormNum
import Mathlib.Tactic.Ring

/-!
# Derivations written after the 2026-11-28 Lean pass (2026-12-05 .. 2026-12-07), checked 2026-12-09

Sources: Workstream B (`research/2026-12-05_b_workstream`, D3 influence, D5/D6 cost and wall-clock, D7 baselines,
D13 rigour), the failure-regimes pass (`research/2026-12-06_failure_regimes/lean_wishlist.md`, L1-L6), the
gap audit of 2026-12-03 (clip envelope, update amplification) and the LM11/LM12 preregistrations.
Only the deterministic / algebraic core is formalised; the probabilistic, analytic and numeric parts are listed in
`lean/STATUS.md` (section "2026-12-09 Dec09").
-/

open Finset BigOperators

namespace Audit.Dec09

/-! ## A. Influence accounting (B report D3) -/

section Influence

variable {ι : Type*} [Fintype ι] [DecidableEq ι]
variable {E : Type*} [NormedAddCommGroup E] [InnerProductSpace ℝ E]

local notation "⟪" x ", " y "⟫" => @inner ℝ _ _ x y

/-- Server step `Δ = Σ_j w_j u_j`. -/
noncomputable def Delta (w : ι → ℝ) (u : ι → E) : E := ∑ j, w j • u j

/-- Update share `s_k = ⟨w_k u_k, Δ⟩ / ‖Δ‖²`. -/
noncomputable def share (w : ι → ℝ) (u : ι → E) (k : ι) : ℝ :=
  ⟪w k • u k, Delta w u⟫ / ‖Delta w u‖ ^ 2

/-- D3: `Σ_k s_k = 1` exactly (for `Δ ≠ 0`). -/
theorem share_sum_one (w : ι → ℝ) (u : ι → E) (hΔ : Delta w u ≠ 0) :
    ∑ k, share w u k = 1 := by
  unfold share
  rw [← Finset.sum_div, ← sum_inner]
  have h : ∑ i, w i • u i = Delta w u := rfl
  rw [h, real_inner_self_eq_norm_sq]
  exact div_self (pow_ne_zero 2 (norm_ne_zero_iff.mpr hΔ))

/-- D3: self-term / cross-term decomposition
`s_k ‖Δ‖² = w_k² ‖u_k‖² + Σ_{j≠k} w_k w_j ⟨u_k,u_j⟩`. -/
theorem share_decomp (w : ι → ℝ) (u : ι → E) (hΔ : Delta w u ≠ 0) (k : ι) :
    share w u k * ‖Delta w u‖ ^ 2 =
      w k ^ 2 * ‖u k‖ ^ 2 + ∑ j ∈ univ.erase k, w k * w j * ⟪u k, u j⟫ := by
  have hn : ‖Delta w u‖ ^ 2 ≠ 0 := pow_ne_zero 2 (norm_ne_zero_iff.mpr hΔ)
  unfold share
  rw [div_mul_cancel₀ _ hn]
  unfold Delta
  rw [inner_sum, ← Finset.add_sum_erase _ _ (mem_univ k)]
  congr 1
  · rw [real_inner_smul_left, real_inner_smul_right, real_inner_self_eq_norm_sq]; ring
  · refine Finset.sum_congr rfl fun j _ => ?_
    rw [real_inner_smul_left, real_inner_smul_right]; ring

/-- For orthogonal updates `‖Δ‖² = Σ_j w_j² ‖u_j‖²`. -/
theorem norm_Delta_sq_orth (w : ι → ℝ) (u : ι → E)
    (horth : ∀ i j, i ≠ j → ⟪u i, u j⟫ = 0) : ‖Delta w u‖ ^ 2 = ∑ j, w j ^ 2 * ‖u j‖ ^ 2 := by
  have h1 : ‖Delta w u‖ ^ 2 = ⟪Delta w u, Delta w u⟫ := (real_inner_self_eq_norm_sq _).symm
  rw [h1]
  unfold Delta
  rw [sum_inner]
  refine Finset.sum_congr rfl fun i _ => ?_
  rw [inner_sum, ← Finset.add_sum_erase _ _ (mem_univ i)]
  have : ∑ j ∈ univ.erase i, ⟪w i • u i, w j • u j⟫ = 0 := by
    refine Finset.sum_eq_zero fun j hj => ?_
    rw [real_inner_smul_left, real_inner_smul_right, horth i j (Finset.ne_of_mem_erase hj).symm]; ring
  rw [this, add_zero, real_inner_smul_left, real_inner_smul_right, real_inner_self_eq_norm_sq]; ring

/-- D3, exactly orthogonal updates: `s_k = q_k`, the squared-norm share. (The near-orthogonal case
`s_k ≈ q_k` of the note is an approximation and stays numeric.) -/
theorem share_orthogonal (w : ι → ℝ) (u : ι → E) (hΔ : Delta w u ≠ 0)
    (horth : ∀ i j, i ≠ j → ⟪u i, u j⟫ = 0) (k : ι) :
    share w u k = w k ^ 2 * ‖u k‖ ^ 2 / ∑ j, w j ^ 2 * ‖u j‖ ^ 2 := by
  have hn : ‖Delta w u‖ ^ 2 ≠ 0 := pow_ne_zero 2 (norm_ne_zero_iff.mpr hΔ)
  have hsq := norm_Delta_sq_orth w u horth
  have hd := share_decomp w u hΔ k
  have : ∑ j ∈ univ.erase k, w k * w j * ⟪u k, u j⟫ = 0 :=
    Finset.sum_eq_zero fun j hj => by rw [horth k j (Finset.ne_of_mem_erase hj).symm]; ring
  rw [this, add_zero] at hd
  rw [← hsq]
  exact (eq_div_iff hn).mpr hd

/-! ### Quadratic coalition game: Shapley vs leave-one-out -/

/-- Quadratic game `U(S) = Σ_{k∈S} a_k + ½ Σ_{k,j∈S} b_{kj}` with `b` symmetric. -/
noncomputable def qgame (a : ι → ℝ) (b : ι → ι → ℝ) (S : Finset ι) : ℝ :=
  ∑ k ∈ S, a k + (1 / 2) * ∑ k ∈ S, ∑ j ∈ S, b k j

/-- Marginal contribution of `k` to a coalition `S ∌ k`. -/
theorem qgame_marginal (a : ι → ℝ) (b : ι → ι → ℝ) (hb : ∀ i j, b i j = b j i)
    (S : Finset ι) (k : ι) (hk : k ∉ S) :
    qgame a b (insert k S) - qgame a b S = a k + (1 / 2) * b k k + ∑ j ∈ S, b k j := by
  unfold qgame
  rw [Finset.sum_insert hk, Finset.sum_insert hk, Finset.sum_insert hk]
  have h2 : ∑ x ∈ S, b x k = ∑ j ∈ S, b k j := Finset.sum_congr rfl fun x _ => hb x k
  simp only [Finset.sum_insert hk, Finset.sum_add_distrib, h2]
  ring

/-- Leave-one-out value of `k` in the quadratic game: `a_k + ½ b_kk + Σ_{j≠k} b_kj`. -/
theorem qgame_loo (a : ι → ℝ) (b : ι → ι → ℝ) (hb : ∀ i j, b i j = b j i) (k : ι) :
    qgame a b univ - qgame a b (univ.erase k) = a k + (1 / 2) * b k k + ∑ j ∈ univ.erase k, b k j := by
  have h := qgame_marginal a b hb (univ.erase k) k (by simp)
  rwa [Finset.insert_erase (mem_univ k)] at h

/-- weight function `w(s) = s! (n-1-s)! / n!` (the document's `s!(n-s-1)!/n!`, `n-1-s = n-s-1` in ℕ). -/
noncomputable def sw (n s : ℕ) : ℝ := (s.factorial : ℝ) * ((n - 1 - s).factorial : ℝ) / (n.factorial : ℝ)

/-- Shapley value (subset-weight form). -/
noncomputable def shapley (U : Finset ι → ℝ) (k : ι) : ℝ :=
  ∑ S ∈ (univ.erase k).powerset, sw (Fintype.card ι) S.card * (U (insert k S) - U S)

/-- the weights sum to one over the subsets of the other `n-1` players. -/
lemma sw_total (T : Finset ι) (k : ι) (hT : T = univ.erase k) :
    ∑ S ∈ T.powerset, sw (Fintype.card ι) S.card = 1 := by
  set n := Fintype.card ι with hn
  have hn1 : 1 ≤ n := Fintype.card_pos_iff.mpr ⟨k⟩
  have hTc : T.card = n - 1 := by rw [hT, Finset.card_erase_of_mem (mem_univ k), Finset.card_univ]
  rw [Finset.sum_powerset_apply_card (fun s => sw n s), hTc]
  have hterm : ∀ m ∈ range (n - 1 + 1), ((n - 1).choose m) • sw n m = (1 : ℝ) / n := by
    intro m hm
    have hmle : m ≤ n - 1 := by simpa [Nat.lt_succ_iff] using hm
    have hc := Nat.choose_mul_factorial_mul_factorial hmle
    have hfac : (n.factorial : ℝ) = n * (n - 1).factorial := by
      exact_mod_cast (Nat.mul_factorial_pred (by omega : n ≠ 0)).symm
    have hpos : (0 : ℝ) < n := by exact_mod_cast hn1
    have hcR : (((n - 1).choose m : ℕ) : ℝ) * (m.factorial : ℝ) * ((n - 1 - m).factorial : ℝ)
        = ((n - 1).factorial : ℝ) := by exact_mod_cast hc
    rw [nsmul_eq_mul]; unfold sw
    rw [hfac]
    have hf0 : ((n - 1).factorial : ℝ) ≠ 0 := by positivity
    field_simp
    exact hcR
  rw [Finset.sum_congr rfl hterm, Finset.sum_const, Finset.card_range, nsmul_eq_mul]
  have hpos : (n : ℝ) ≠ 0 := by exact_mod_cast hn1.trans_lt' Nat.zero_lt_one |>.ne'
  have : n - 1 + 1 = n := Nat.sub_add_cancel hn1
  rw [this]; field_simp

/-- by complementation inside `T`, the subsets containing a fixed `j ∈ T` carry weight ½. -/
lemma sw_half (k j : ι) (hjk : j ≠ k) :
    ∑ S ∈ (univ.erase k).powerset.filter (fun S => j ∈ S), sw (Fintype.card ι) S.card = 1 / 2 := by
  set T : Finset ι := univ.erase k with hT
  set n := Fintype.card ι with hn
  have hjT : j ∈ T := by simp [hT, hjk]
  have hTc : T.card = n - 1 := by rw [hT, Finset.card_erase_of_mem (mem_univ k), Finset.card_univ]
  have htot := sw_total T k hT
  rw [← Finset.sum_filter_add_sum_filter_not _ (fun S => j ∈ S)] at htot
  have hsym : ∑ S ∈ T.powerset.filter (fun S => j ∈ S), sw n S.card
      = ∑ S ∈ T.powerset.filter (fun S => j ∉ S), sw n S.card := by
    refine Finset.sum_nbij' (fun S => T \ S) (fun S => T \ S) ?_ ?_ ?_ ?_ ?_
    · intro S hS
      simp only [Finset.mem_filter, Finset.mem_powerset] at hS ⊢
      exact ⟨Finset.sdiff_subset, by simp [hjT, hS.2]⟩
    · intro S hS
      simp only [Finset.mem_filter, Finset.mem_powerset] at hS ⊢
      exact ⟨Finset.sdiff_subset, by simp [hjT, hS.2]⟩
    · intro S hS
      simp only [Finset.mem_filter, Finset.mem_powerset] at hS
      exact Finset.sdiff_sdiff_eq_self hS.1
    · intro S hS
      simp only [Finset.mem_filter, Finset.mem_powerset] at hS
      exact Finset.sdiff_sdiff_eq_self hS.1
    · intro S hS
      simp only [Finset.mem_filter, Finset.mem_powerset] at hS
      have hc : (T \ S).card = n - 1 - S.card := by
        rw [Finset.card_sdiff_of_subset hS.1, hTc]
      have hle : S.card ≤ n - 1 := hTc ▸ Finset.card_le_card hS.1
      unfold sw
      rw [hc]
      have : n - 1 - (n - 1 - S.card) = S.card := by omega
      rw [this]; ring
  linarith

/-- Shapley value of the quadratic game: `a_k + ½ b_kk + ½ Σ_{j≠k} b_kj`. -/
theorem qgame_shapley (a : ι → ℝ) (b : ι → ι → ℝ) (hb : ∀ i j, b i j = b j i) (k : ι) :
    shapley (qgame a b) k = a k + (1 / 2) * b k k + (1 / 2) * ∑ j ∈ univ.erase k, b k j := by
  set T : Finset ι := univ.erase k with hT
  have hmarg : ∀ S ∈ T.powerset, sw (Fintype.card ι) S.card * (qgame a b (insert k S) - qgame a b S)
      = sw (Fintype.card ι) S.card * (a k + (1 / 2) * b k k)
        + ∑ j ∈ T, (if j ∈ S then sw (Fintype.card ι) S.card * b k j else 0) := by
    intro S hS
    have hST : S ⊆ T := Finset.mem_powerset.mp hS
    have hkS : k ∉ S := fun h => by simpa [hT] using hST h
    rw [qgame_marginal a b hb S k hkS, mul_add]
    congr 1
    rw [Finset.sum_ite_mem, Finset.inter_eq_right.mpr hST, Finset.mul_sum]
  unfold shapley
  rw [Finset.sum_congr rfl hmarg, Finset.sum_add_distrib, ← Finset.sum_mul, sw_total T k hT, one_mul]
  rw [Finset.sum_comm]
  have : ∀ j ∈ T, ∑ S ∈ T.powerset, (if j ∈ S then sw (Fintype.card ι) S.card * b k j else 0)
      = (1 / 2) * b k j := by
    intro j hj
    have hjk : j ≠ k := by simpa [hT] using hj
    rw [← Finset.sum_filter, ← Finset.sum_mul, sw_half k j hjk]
  rw [Finset.sum_congr rfl this, ← Finset.mul_sum]

/-- Shapley values sum to the grand-coalition utility (efficiency), `U(∅)=0` here. -/
theorem qgame_shapley_sum (a : ι → ℝ) (b : ι → ι → ℝ) (hb : ∀ i j, b i j = b j i) :
    ∑ k, shapley (qgame a b) k = qgame a b univ := by
  simp only [qgame_shapley a b hb]
  unfold qgame
  have h : ∀ k : ι, ∑ j ∈ univ.erase k, b k j = ∑ j, b k j - b k k := fun k => by
    rw [← Finset.add_sum_erase _ _ (mem_univ k)]; ring
  simp only [h, Finset.sum_add_distrib, ← Finset.mul_sum, Finset.sum_sub_distrib]
  ring

/-- LOO values do not sum to the round's utility: they overshoot by `½ Σ_k Σ_{j≠k} b_kj`. -/
theorem qgame_loo_sum (a : ι → ℝ) (b : ι → ι → ℝ) (hb : ∀ i j, b i j = b j i) :
    ∑ k, (qgame a b univ - qgame a b (univ.erase k)) =
      qgame a b univ + (1 / 2) * ∑ k, ∑ j ∈ univ.erase k, b k j := by
  simp only [qgame_loo a b hb]
  rw [← qgame_shapley_sum a b hb]
  simp only [qgame_shapley a b hb, Finset.sum_add_distrib, ← Finset.mul_sum]
  ring

/-- First order (`b = 0`): the game is additive and Shapley = LOO = `a_k`. -/
theorem first_order_coincide (a : ι → ℝ) (k : ι) :
    shapley (qgame a (fun _ _ => 0)) k = a k ∧
      qgame a (fun _ _ => 0) univ - qgame a (fun _ _ => 0) (univ.erase k) = a k := by
  have hb : ∀ i j : ι, (fun _ _ => (0 : ℝ)) i j = (fun _ _ => (0 : ℝ)) j i := fun _ _ => rfl
  refine ⟨?_, ?_⟩
  · rw [qgame_shapley a _ hb]; simp
  · rw [qgame_loo a _ hb]; simp

/-- Coalition utility of an exactly quadratic validation loss `L(w+x) - L(w) = ⟨g,x⟩ + ½⟨x,Hx⟩` with fixed
weights: `U(S) = -[⟨g, v_S⟩ + ½⟨v_S, H v_S⟩]`, `v_S = Σ_{k∈S} w_k u_k`. -/
noncomputable def utilL (g : E) (H : E →ₗ[ℝ] E) (w : ι → ℝ) (u : ι → E) (S : Finset ι) : ℝ :=
  -(⟪g, ∑ k ∈ S, w k • u k⟫ + (1 / 2) * ⟪∑ k ∈ S, w k • u k, H (∑ k ∈ S, w k • u k)⟫)

/-- `a_k = -⟨g, w_k u_k⟩`. -/
noncomputable def attrA (g : E) (w : ι → ℝ) (u : ι → E) (k : ι) : ℝ := -⟪g, w k • u k⟫

/-- `b_kj = -w_k w_j u_kᵀ H u_j` (written with the scaled updates). -/
noncomputable def attrB (H : E →ₗ[ℝ] E) (w : ι → ℝ) (u : ι → E) (k j : ι) : ℝ :=
  -⟪w k • u k, H (w j • u j)⟫

/-- D3: for an exactly quadratic loss the coalition utility is the quadratic game with `a`, `b` above
(`b` is symmetric when `H` is self-adjoint: `attrB_symm`). The `o(‖Δ‖²)` Taylor remainder of a general loss
is not formalised. -/
theorem utilL_eq_qgame (g : E) (H : E →ₗ[ℝ] E)
    (w : ι → ℝ) (u : ι → E) (S : Finset ι) :
    utilL g H w u S = qgame (attrA g w u) (attrB H w u) S := by
  unfold utilL qgame attrA attrB
  rw [inner_sum, sum_inner]
  simp only [map_sum, inner_sum, sum_inner, Finset.sum_neg_distrib, ← Finset.mul_sum]
  ring

theorem attrB_symm (H : E →ₗ[ℝ] E) (hH : ∀ x y : E, ⟪H x, y⟫ = ⟪x, H y⟫)
    (w : ι → ℝ) (u : ι → E) (k j : ι) : attrB H w u k j = attrB H w u j k := by
  unfold attrB
  rw [← hH, real_inner_comm]

/-- Renormalised first-order LOO (what a retrained leave-one-out run measures): with total weight `1` and
`w_k < 1`, `LOO_k = U(N) - U(N∖k) = a_k - (w_k/(1-w_k)) Σ_{j≠k} a_j`,
where `U(S) = (Σ_{k∈S} a_k) / W_S`. -/
theorem renorm_loo (a w : ι → ℝ) (hw : ∑ j, w j = 1) (k : ι) (hk : w k < 1) :
    (∑ j, a j) / (∑ j, w j) - (∑ j ∈ univ.erase k, a j) / (∑ j ∈ univ.erase k, w j)
      = a k - (w k / (1 - w k)) * ∑ j ∈ univ.erase k, a j := by
  have hW : ∑ j ∈ univ.erase k, w j = 1 - w k := by
    rw [← Finset.add_sum_erase _ _ (mem_univ k)] at hw; linarith
  have hA : ∑ j, a j = a k + ∑ j ∈ univ.erase k, a j := (Finset.add_sum_erase _ _ (mem_univ k)).symm
  rw [hw, hW, hA]
  have : (1 - w k) ≠ 0 := by linarith
  field_simp
  ring

/-- Sign flip: if client `k` has positive first-order attribution `a_k` but the others' total exceeds
`(1-w_k) a_k / w_k`, the renormalised LOO of `k` is negative. -/
theorem renorm_loo_flip (a w : ι → ℝ) (hw : ∑ j, w j = 1) (k : ι) (hk0 : 0 < w k) (hk : w k < 1)
    (hpos : 0 < a k) (hbig : (1 - w k) * a k / w k < ∑ j ∈ univ.erase k, a j) :
    (∑ j, a j) / (∑ j, w j) - (∑ j ∈ univ.erase k, a j) / (∑ j ∈ univ.erase k, w j) < 0 := by
  rw [renorm_loo a w hw k hk]
  have h1 : 0 < 1 - w k := by linarith
  have : (1 - w k) * a k < w k * ∑ j ∈ univ.erase k, a j := by
    rw [div_lt_iff₀ hk0] at hbig; linarith
  have h2 : a k < (w k / (1 - w k)) * ∑ j ∈ univ.erase k, a j := by
    rw [div_mul_eq_mul_div, lt_div_iff₀ h1]; linarith
  linarith

/-- D3: for the data-rich client with `w_0 = 0.8` the renormalisation factor `w/(1-w)` is 4. -/
theorem renorm_factor_08 : (4 / 5 : ℚ) / (1 - 4 / 5) = 4 := by norm_num

end Influence

/-! ## B. Cost, wall-clock and baseline-regime arithmetic (B report D5, D6, D7, D11, D13) -/

section Cost

/-- GPT-2 small FLOP decomposition (B note D5): non-embedding weights `12 L d²`. -/
def nNonemb (L d : ℚ) : ℚ := 12 * L * d ^ 2
/-- forward matmul FLOPs: `2 (N_nonemb + V d) T` (tied LM head `V d`). -/
def fwdMM (L d V T : ℚ) : ℚ := 2 * (nNonemb L d + V * d) * T
/-- forward attention-score FLOPs (QKᵀ and AV): `4 T ctx d` per layer. -/
def fwdAttn (L d T ctx : ℚ) : ℚ := L * (4 * T * ctx * d)
/-- LoRA full-depth step: forward + activation-gradient backward (weight gradients skipped). -/
def fullStep (L d V T ctx : ℚ) : ℚ := fwdMM L d V T + fwdAttn L d T ctx + fwdMM L d V T + 2 * fwdAttn L d T ctx
/-- top-`k` step: forward + LM-head backward + `k`-block activation backward + `k` layers of attention backward. -/
def topStep (L d V T ctx k : ℚ) : ℚ :=
  fwdMM L d V T + fwdAttn L d T ctx + 2 * V * d * T + 2 * k * (12 * d ^ 2) * T + k * (8 * T * ctx * d)
/-- activation-checkpointed step: full step + recompute of all block forwards (+ attention). -/
def ckptStep (L d V T ctx : ℚ) : ℚ :=
  fullStep L d V T ctx + 2 * L * (12 * d ^ 2) * T + fwdAttn L d T ctx
/-- naive Kaplan `6 N_nonemb T`. -/
def kaplan (L d T : ℚ) : ℚ := 6 * nNonemb L d * T

theorem gpt2_nonemb : nNonemb 12 768 = 84934656 := by unfold nNonemb; norm_num

/-- D5: the decomposition reproduces the note's numbers (GFLOP at `L=12, d=768, V=50257, T=1024, ctx=128`). -/
theorem gpt2_flops :
    (520.48 : ℚ) < fullStep 12 768 50257 1024 128 / 10 ^ 9 ∧ fullStep 12 768 50257 1024 128 / 10 ^ 9 < 520.49 ∧
    (367.47 : ℚ) < topStep 12 768 50257 1024 128 2 / 10 ^ 9 ∧ topStep 12 768 50257 1024 128 2 / 10 ^ 9 < 367.48 ∧
    (699.26 : ℚ) < ckptStep 12 768 50257 1024 128 / 10 ^ 9 ∧ ckptStep 12 768 50257 1024 128 / 10 ^ 9 < 699.27 ∧
    (521.83 : ℚ) < kaplan 12 768 1024 / 10 ^ 9 ∧ kaplan 12 768 1024 / 10 ^ 9 < 521.84 := by
  simp only [fullStep, topStep, ckptStep, kaplan, fwdMM, fwdAttn, nNonemb]
  norm_num

/-- D5: agreement with the measured T4 numbers (523.3, 366.3, 703.6 GFLOP) within 0.7 %. -/
theorem gpt2_flops_vs_measured :
    |fullStep 12 768 50257 1024 128 / 10 ^ 9 - 523.3| < 0.006 * 523.3 ∧
    |topStep 12 768 50257 1024 128 2 / 10 ^ 9 - 366.3| < 0.004 * 366.3 ∧
    |ckptStep 12 768 50257 1024 128 / 10 ^ 9 - 703.6| < 0.007 * 703.6 := by
  simp only [fullStep, topStep, ckptStep, fwdMM, fwdAttn, nNonemb]
  refine ⟨?_, ?_, ?_⟩ <;> rw [abs_lt] <;> constructor <;> norm_num

/-- D5: the Kaplan figure matches the full-depth step only by cancellation:
`full - 6NT = 4VdT - 2NT + 3·attn`, with `4VdT ≈ 158.1` and `2NT ≈ 173.9` GFLOP. -/
theorem kaplan_cancellation (L d V T ctx : ℚ) :
    fullStep L d V T ctx - kaplan L d T = 4 * V * d * T - 2 * nNonemb L d * T + 3 * fwdAttn L d T ctx := by
  unfold fullStep kaplan fwdMM; ring

theorem kaplan_cancellation_numbers :
    (158.09 : ℚ) < 4 * 50257 * 768 * 1024 / 10 ^ 9 ∧ 4 * 50257 * 768 * 1024 / (10 : ℚ) ^ 9 < 158.10 ∧
    (173.9 : ℚ) < 2 * nNonemb 12 768 * 1024 / 10 ^ 9 ∧ 2 * nNonemb 12 768 * 1024 / (10 : ℚ) ^ 9 < 174 := by
  unfold nNonemb; norm_num

/-- D5: the LM head is about 31 % of the forward matmul FLOPs. -/
theorem lm_head_fraction :
    (0.312 : ℚ) < (50257 * 768) / (nNonemb 12 768 + 50257 * 768) ∧
      (50257 * 768) / (nNonemb 12 768 + 50257 * 768) < (0.313 : ℚ) := by
  unfold nNonemb; norm_num

/-- D5/D7 memory: `|B| = r Σ d_out`; GPT-2 `c_attn` (`d_out = 2304`), 12 layers, `r = 8`:
221184 parameters, 884736 bytes (fp32), 4423680 bytes for 5 clients. -/
theorem lora_b_memory :
    (8 * 2304 * 12 : ℕ) = 221184 ∧ 4 * (8 * 2304 * 12 : ℕ) = 884736 ∧ 5 * (4 * (8 * 2304 * 12 : ℕ)) = 4423680 := by
  norm_num

/-- D7: FedProx's extra work (one axpy of size `|B|` per step) is far below 0.1 % of a full step. -/
theorem prox_cost_fraction :
    (2 * 221184 : ℚ) < 0.001 * fullStep 12 768 50257 1024 128 := by
  unfold fullStep fwdMM fwdAttn nNonemb; norm_num

/-! ### Wall-clock model (D6) -/

variable {ι : Type*} [Fintype ι] [DecidableEq ι]

/-- client `i` with speed `r i` (full-depth steps per deadline `D`) needs `E / r i · D` seconds for `E` steps. -/
noncomputable def tRun (r : ι → ℝ) (E D : ℝ) (i : ι) : ℝ := E / r i * D

/-- WAIT-E: the round lasts `E / r_min · D` (waiting for the slowest device). -/
theorem wait_round_time (r : ι → ℝ) (hr : ∀ i, 0 < r i) (E D : ℝ) (hE : 0 ≤ E) (hD : 0 ≤ D)
    (i0 : ι) (hmin : ∀ i, r i0 ≤ r i) : ∀ i, tRun r E D i ≤ E / r i0 * D := by
  intro i
  unfold tRun
  apply mul_le_mul_of_nonneg_right _ hD
  exact div_le_div_of_nonneg_left hE (hr i0) (hmin i)

/-- Reporting by the deadline: client `i` finishes `E` steps within `D` iff `E ≤ r i` (DROP-E reporters). -/
theorem drop_reporter_iff (r : ι → ℝ) (hr : ∀ i, 0 < r i) (E D : ℝ) (hD : 0 < D) (i : ι) :
    tRun r E D i ≤ D ↔ E ≤ r i := by
  unfold tRun
  rw [mul_le_iff_le_one_left hD, div_le_one (hr i)]

/-- the harness speeds (full-depth steps per deadline): 40 / 20 / 10 / 2.81 / 1.41, a 28x spread. -/
def spd : Fin 5 → ℝ := ![40, 20, 10, 2.81, 1.41]

theorem spd_pos : ∀ i, 0 < spd i := by
  intro i; fin_cases i <;> simp [spd] <;> norm_num

/-- D6 table: DROP-10 keeps three reporters (news, wiki, dialog), DROP-2 four, DROP-40 one, DROP-1 all five. -/
theorem drop_reporters_table :
    (univ.filter (fun i : Fin 5 => (10 : ℝ) ≤ spd i)) = {0, 1, 2} ∧
    (univ.filter (fun i : Fin 5 => (2 : ℝ) ≤ spd i)) = {0, 1, 2, 3} ∧
    (univ.filter (fun i : Fin 5 => (40 : ℝ) ≤ spd i)) = {0} ∧
    (univ.filter (fun i : Fin 5 => (1 : ℝ) ≤ spd i)) = univ := by
  refine ⟨?_, ?_, ?_, ?_⟩ <;> ext i <;> fin_cases i <;> simp [spd] <;> norm_num

/-- D6 note: DROP-E loses the code device (client 4) iff `E > 1.41`, and legal (client 3) iff `E > 2.81`. -/
theorem drop_loses_iff (E : ℝ) : (4 ∈ univ.filter (fun i : Fin 5 => E ≤ spd i) ↔ E ≤ 1.41) ∧
    (3 ∈ univ.filter (fun i : Fin 5 => E ≤ spd i) ↔ E ≤ 2.81) := by
  simp only [Finset.mem_filter, Finset.mem_univ, true_and]
  simp [spd]

/-- D6 table: WAIT-E rounds last `E / 1.41` deadlines: 28.3 (E=40, truncated), 7.1 (E=10), 1.42 (E=2). -/
theorem wait_table :
    (28.3 : ℝ) < 40 / spd 4 ∧ 40 / spd 4 < 28.4 ∧ (7.09 : ℝ) < 10 / spd 4 ∧ 10 / spd 4 < 7.10 ∧
    (1.418 : ℝ) < 2 / spd 4 ∧ 2 / spd 4 < 1.419 := by
  simp only [spd]; norm_num

/-- COVER's round time is `D`: a device with budget `s ≤ r i` finishes within `D`. -/
theorem cover_within_deadline (r : ι → ℝ) (hr : ∀ i, 0 < r i) (D : ℝ) (hD : 0 < D) (s : ι → ℝ)
    (hs : ∀ i, s i ≤ r i) (i : ι) : tRun r (s i) D i ≤ D :=
  (drop_reporter_iff r hr (s i) D hD i).mpr (hs i)

/-! ### FedProx contraction (D7) -/

/-- one local prox-SGD step with constant gradient `g` of `f` and prox weight `μ`:
`e ↦ (1 - ημ) e - η g` (deviation `e = θ - θ_g`). -/
def proxIter {E : Type*} [NormedAddCommGroup E] [NormedSpace ℝ E] (η μ : ℝ) (g : E) : ℕ → E
  | 0 => 0
  | K + 1 => (1 - η * μ) • proxIter η μ g K - η • g

/-- closed form: `e_K = -((1 - (1-ημ)^K)/μ) • g`. -/
theorem proxIter_closed {E : Type*} [NormedAddCommGroup E] [NormedSpace ℝ E] (η μ : ℝ) (hη : 0 < η)
    (hμ : 0 < μ) (g : E) (K : ℕ) :
    proxIter η μ g K = (-((1 - (1 - η * μ) ^ K) / μ)) • g := by
  induction K with
  | zero => simp [proxIter]
  | succ K ih =>
    have hμ0 : μ ≠ 0 := hμ.ne'
    have key : (1 - η * μ) * -((1 - (1 - η * μ) ^ K) / μ) - η = -((1 - (1 - η * μ) ^ (K + 1)) / μ) := by
      field_simp; ring
    rw [proxIter, ih, smul_smul, ← sub_smul, key]

/-- D7: the deviation saturates below `‖g‖/μ` (when `ημ ≤ 1`). -/
theorem prox_saturation {E : Type*} [NormedAddCommGroup E] [NormedSpace ℝ E] (η μ : ℝ) (hη : 0 < η)
    (hμ : 0 < μ) (hημ : η * μ ≤ 1) (g : E) (K : ℕ) : ‖proxIter η μ g K‖ ≤ ‖g‖ / μ := by
  rw [proxIter_closed η μ hη hμ g K, norm_smul, Real.norm_eq_abs, abs_neg]
  have h0 : 0 ≤ 1 - η * μ := by linarith
  have h1 : (1 - η * μ) ^ K ≤ 1 := pow_le_one₀ h0 (by nlinarith)
  have h2 : 0 ≤ (1 - η * μ) ^ K := pow_nonneg h0 K
  rw [abs_of_nonneg (div_nonneg (by linarith) hμ.le), mul_comm, ← mul_div_assoc,
    div_le_div_iff_of_pos_right hμ]
  exact mul_le_of_le_one_right (norm_nonneg g) (by linarith)

/-- D7: with `g = 0` the prox part contracts the deviation by `(1-ημ)^K`, and
`1 - ημK ≤ (1-ημ)^K ≤ exp(-ημK)` for `0 ≤ ημ ≤ 1`: no effect when `ημK ≪ 1`, a cap near
`1/(ημ)` effective steps when `ημK ≳ 1`. -/
theorem prox_contraction (x : ℝ) (hx0 : 0 ≤ x) (hx1 : x ≤ 1) (K : ℕ) :
    1 - K * x ≤ (1 - x) ^ K ∧ (1 - x) ^ K ≤ Real.exp (-(x * K)) := by
  constructor
  · have h := one_add_mul_le_pow (a := -x) (by linarith) K
    simp only [← sub_eq_add_neg, mul_neg] at h
    linarith
  · have h1 : 1 - x ≤ Real.exp (-x) := by
      have := Real.add_one_le_exp (-x); linarith
    calc (1 - x) ^ K ≤ (Real.exp (-x)) ^ K := pow_le_pow_left₀ (by linarith) h1 K
      _ = Real.exp (-(x * K)) := by rw [← Real.exp_nat_mul]; ring_nf

/-- D7: if `ημK ≥ c`, the strong clients' prox factor is at most `exp(-c)`. -/
theorem prox_cap (x : ℝ) (hx0 : 0 ≤ x) (hx1 : x ≤ 1) (K : ℕ) (c : ℝ) (hc : c ≤ x * K) :
    (1 - x) ^ K ≤ Real.exp (-c) :=
  (prox_contraction x hx0 hx1 K).2.trans (Real.exp_le_exp.mpr (by linarith))

/-! ### FedAdam regime (D7) -/

/-- First-step FedAdam magnitude with `m = Δ`, `v = Δ²`: `|Δ| / (|Δ| + τ)` (in units of `η_g`). -/
noncomputable def adamStep (Δ τ : ℝ) : ℝ := |Δ| / (|Δ| + τ)

/-- D7: always bounded by the SGD-like value `|Δ|/τ` and by the sign-like value `1`. -/
theorem adam_bounds (Δ τ : ℝ) (hτ : 0 < τ) : adamStep Δ τ ≤ |Δ| / τ ∧ adamStep Δ τ < 1 := by
  unfold adamStep
  have ha := abs_nonneg Δ
  constructor
  · exact div_le_div_of_nonneg_left ha hτ (by linarith)
  · rw [div_lt_one (by linarith)]; linarith

/-- D7: `|Δ| ≤ ε τ` gives the SGD-with-momentum regime up to relative error `ε`. -/
theorem adam_sgd_regime (Δ τ ε : ℝ) (hτ : 0 < τ) (hε : 0 ≤ ε) (h : |Δ| ≤ ε * τ) :
    (1 - ε) * (|Δ| / τ) ≤ adamStep Δ τ := by
  unfold adamStep
  have ha := abs_nonneg Δ
  rw [← mul_div_assoc, div_le_div_iff₀ hτ (by linarith)]
  nlinarith [mul_nonneg ha hε]

/-- D7: `|Δ| ≥ M τ` gives the sign-like regime `≥ 1 - 1/(1+M)`. -/
theorem adam_sign_regime (Δ τ M : ℝ) (hτ : 0 < τ) (hM : 0 ≤ M) (h : M * τ ≤ |Δ|) :
    1 - 1 / (1 + M) ≤ adamStep Δ τ := by
  unfold adamStep
  have ha := abs_nonneg Δ
  have hM1 : 0 < 1 + M := by linarith
  rw [show 1 - 1 / (1 + M) = M / (1 + M) by field_simp; ring, div_le_div_iff₀ hM1 (by linarith)]
  nlinarith

/-! ### MIFA with heterogeneous local steps (D7) -/

/-- D7: a stored update `G_i = (w_t - w_{i,K})/η` is a sum of `K_i` gradients; with a common mean gradient `g`
it is `K_i • g`, so strong clients' stored updates are `K_s/K_w` times larger, while the per-client
step normalisation `G_i / K_i` removes the factor. -/
theorem mifa_normalised {E : Type*} [NormedAddCommGroup E] [NormedSpace ℝ E] (g : E) (Ks Kw : ℝ)
    (hs : 0 < Ks) (hw : 0 < Kw) :
    ‖Ks • g‖ = (Ks / Kw) * ‖Kw • g‖ ∧ (1 / Ks) • (Ks • g) = (1 / Kw) • (Kw • g) := by
  constructor
  · rw [norm_smul, norm_smul, Real.norm_eq_abs, Real.norm_eq_abs, abs_of_pos hs, abs_of_pos hw]
    field_simp
  · rw [smul_smul, smul_smul, one_div_mul_cancel hs.ne', one_div_mul_cancel hw.ne']

/-! ### Reporting identities (D11, D13) -/

/-- D11: perplexity ratio `exp(ce₁)/exp(ce₀) = exp(ce₁ - ce₀)`. -/
theorem ppl_ratio (ce₀ ce₁ : ℝ) : Real.exp ce₁ / Real.exp ce₀ = Real.exp (ce₁ - ce₀) := by
  rw [Real.exp_sub]

/-- D11: mean perplexity `exp(mean CE)` is the geometric mean of the per-domain perplexities. -/
theorem mean_ppl_geometric {n : ℕ} (hn : 0 < n) (ce : Fin n → ℝ) :
    Real.exp ((∑ i, ce i) / n) = (∏ i, Real.exp (ce i)) ^ (1 / (n : ℝ)) := by
  rw [← Real.exp_sum, Real.rpow_def_of_pos (Real.exp_pos _), Real.log_exp]
  congr 1; ring

/-- D13: all rounded binomial facts as exact rational statements (sign test, Holm threshold, family error). -/
def tail (n k : ℕ) : ℚ := (∑ i ∈ Finset.Icc k n, (Nat.choose n i : ℚ)) / 2 ^ n

theorem sign_test_facts :
    tail 20 18 < 0.05 / 41 ∧ 0.05 / 41 < tail 20 17 ∧          -- Bonferroni over 41 rules: 18/20 passes, 17/20 fails
    tail 20 16 < 0.05 / 3 ∧ 0.05 / 3 < tail 20 15 ∧           -- Holm over 3, n = 20: needs 16 wins
    tail 10 9 < 0.05 / 3 ∧ 0.05 / 3 < tail 10 8 ∧             -- n = 10: needs 9 wins
    tail 6 6 < 0.05 ∧ 0.05 < tail 6 5 := by                   -- n = 6: only 6/6
  unfold tail
  refine ⟨?_, ?_, ?_, ?_, ?_, ?_, ?_, ?_⟩ <;> simp [Finset.sum_Icc_succ_top, Nat.choose] <;> norm_num

theorem sign_test_values :
    tail 20 18 = 211 / 1048576 ∧ tail 20 17 = 1351 / 1048576 ∧ tail 20 16 = 6196 / 1048576 ∧
    tail 20 15 = 21700 / 1048576 := by
  unfold tail
  refine ⟨?_, ?_, ?_, ?_⟩ <;> simp [Finset.sum_Icc_succ_top, Nat.choose] <;> norm_num

/-- D13: the order-statistic CI `[x(6), x(15)]` for the median at `n = 20` covers with probability
`1 - 2·21700/2^20 = 0.95861…`. -/
theorem order_stat_coverage :
    (0.9586 : ℚ) < 1 - 2 * (∑ i ∈ Finset.range 6, (Nat.choose 20 i : ℚ)) / 2 ^ 20 ∧
      1 - 2 * (∑ i ∈ Finset.range 6, (Nat.choose 20 i : ℚ)) / 2 ^ 20 < 0.9587 := by
  simp [Finset.sum_range_succ, Nat.choose]; norm_num

/-- D13: 41 independent tests at level 0.05 have family-wise error `1 - 0.95^41 ≈ 0.878`. -/
theorem fwer_41 : (0.877 : ℚ) < 1 - 0.95 ^ 41 ∧ 1 - (0.95 : ℚ) ^ 41 < 0.879 := by norm_num

/-- D13: one-sided 95 % Clopper-Pearson bound for 0/20: `1 - 0.05^(1/20)` lies in `(0.13905, 0.13915)`,
i.e. `(1-U)^20 = 0.05` has its root there (`(1-U)^20` decreasing in `U`). -/
theorem cp_zero_of_twenty :
    (1 - (0.13915 : ℚ)) ^ 20 < 0.05 ∧ (0.05 : ℚ) < (1 - 0.13905) ^ 20 := by norm_num

/-- D13: 19/20 wins, one-sided 95 % lower bound `0.7839`: `P(X ≥ 19)` at `p = 0.78385` is below 0.05 and at
`p = 0.78395` above (increasing in `p`). -/
theorem cp_19_of_20 :
    (0.78385 : ℚ) ^ 20 + 20 * 0.78385 ^ 19 * (1 - 0.78385) < 0.05 ∧
      (0.05 : ℚ) < 0.78395 ^ 20 + 20 * 0.78395 ^ 19 * (1 - 0.78395) := by norm_num

end Cost

/-! ## C. Failure-regime derivations (`lean_wishlist.md` L2-L6, gap audit 2026-12-03, LM12 C5) -/

section Regimes

/-- L2: data of domain `d` held by client `k` in `make_world`: `C_kd = n_k (ρ·1[k=d] + (1-ρ)/5)`. -/
def stratC (n : Fin 5 → ℚ) (ρ : ℚ) (k d : Fin 5) : ℚ := n k * ((if k = d then ρ else 0) + (1 - ρ) / 5)

/-- weak-only share of domain `d`: data held by the weak set `W` over all data of `d`. -/
def weakShare (n : Fin 5 → ℚ) (ρ : ℚ) (W : Finset (Fin 5)) (d : Fin 5) : ℚ :=
  (∑ k ∈ W, stratC n ρ k d) / ∑ k, stratC n ρ k d

/-- total data of domain `d`: `ρ n_d + (1-ρ)/5 Σ_k n_k`. -/
theorem strat_total (n : Fin 5 → ℚ) (ρ : ℚ) (d : Fin 5) :
    ∑ k, stratC n ρ k d = ρ * n d + (1 - ρ) / 5 * ∑ k, n k := by
  unfold stratC
  simp only [mul_add, Finset.sum_add_distrib, mul_ite, mul_zero, Finset.sum_ite_eq', Finset.mem_univ,
    if_true, ← Finset.sum_mul]
  ring

/-- the world sizes `n = (2000, 800, 600, 400, 200)`. -/
def nWorld : Fin 5 → ℚ := ![2000, 800, 600, 400, 200]

/-- L2 (weak devices = clients 3, 4 hold legal = domain 3, code = domain 4): weak-only share is 1 in X
(`ρ=1`), `13/30 ≈ 0.43` (legal) and `8/25 = 0.32` (code) in H (`ρ=1/2`), and `3/20 = 0.15` for IID (`ρ=0`);
for legal + code together in H it is `21/55 ≈ 0.38`. (The ±1-block remainder per client is ignored, as in the doc.) -/
theorem weak_share_table :
    weakShare nWorld 1 {3, 4} 3 = 1 ∧ weakShare nWorld 1 {3, 4} 4 = 1 ∧
    weakShare nWorld (1 / 2) {3, 4} 3 = 13 / 30 ∧ weakShare nWorld (1 / 2) {3, 4} 4 = 8 / 25 ∧
    weakShare nWorld 0 {3, 4} 3 = 3 / 20 ∧ weakShare nWorld 0 {3, 4} 4 = 3 / 20 ∧
    (∑ k ∈ ({3, 4} : Finset (Fin 5)), (stratC nWorld (1 / 2) k 3 + stratC nWorld (1 / 2) k 4)) /
      (∑ k, (stratC nWorld (1 / 2) k 3 + stratC nWorld (1 / 2) k 4)) = 21 / 55 := by
  refine ⟨?_, ?_, ?_, ?_, ?_, ?_, ?_⟩ <;>
    simp [weakShare, stratC, nWorld, Fin.sum_univ_five] <;> norm_num

/-- L3: a clipped report contributes at most `η τ_eff κ med / m` to the block step, whatever its direction;
without a clip, under n-weighting, exactly `(n_a/N) ‖raw_a‖`. -/
theorem clip_pull_bound {E : Type*} [NormedAddCommGroup E] [NormedSpace ℝ E]
    (y : E) (η τ κ med m : ℝ) (hη : 0 ≤ η) (hτ : 0 ≤ τ) (hm : 0 < m) (hy : ‖y‖ ≤ κ * med) :
    ‖(η * τ / m) • y‖ ≤ η * τ * (κ * med) / m := by
  rw [norm_smul, Real.norm_eq_abs, abs_of_nonneg (by positivity)]
  calc η * τ / m * ‖y‖ ≤ η * τ / m * (κ * med) := by gcongr
    _ = η * τ * (κ * med) / m := by ring

theorem nweight_pull {E : Type*} [NormedAddCommGroup E] [NormedSpace ℝ E]
    (raw : E) (na N : ℝ) (hna : 0 ≤ na) (hN : 0 < N) : ‖(na / N) • raw‖ = na / N * ‖raw‖ := by
  rw [norm_smul, Real.norm_eq_abs, abs_of_nonneg (by positivity)]

/-- L4 (3 Dec audit #3): amplification `A_k = w_k τ_eff / i_k`; the FedNova report `d_k / i_k`, scaled by the
server step `τ_eff` and weight `w_k`, equals the client's own displacement `d_k` times `A_k`. -/
theorem amplification_identity {E : Type*} [AddCommGroup E] [Module ℝ E] (d : E) (w τ i : ℝ) (hi : i ≠ 0) :
    w • (τ • ((1 / i) • d)) = (w * τ / i) • d := by
  rw [smul_smul, smul_smul]; congr 1; field_simp

/-- L4 consequence: at equal weight, `A_j / A_k = i_k / i_j`: the 2-step device is amplified 20x relative to the
40-step device. -/
theorem amplification_ratio (w τ ik ij : ℝ) (hw : w ≠ 0) (hτ : τ ≠ 0) (hik : ik ≠ 0) (hij : ij ≠ 0) :
    (w * τ / ij) / (w * τ / ik) = ik / ij := by
  field_simp

/-- L6 (3 Dec audit #5): clip envelope. In the equal-norm case (the other `n-1` reports have norm at least
`c`, the clipped one at most `κ c`, updates orthogonal, equal voices `w = 1/n`) the pull `n·s_a` is at most
`n κ² / (κ² + n - 1)`. -/
theorem envelope_pull {ι : Type*} [Fintype ι] [DecidableEq ι]
    {E : Type*} [NormedAddCommGroup E] [InnerProductSpace ℝ E]
    (u : ι → E) (a : ι) (c κ : ℝ) (hc : 0 < c) (hκ : 0 ≤ κ)
    (hn2 : 2 ≤ Fintype.card ι) (hΔ : Delta (fun _ : ι => (1 / (Fintype.card ι : ℝ))) u ≠ 0)
    (horth : ∀ i j, i ≠ j → @inner ℝ _ _ (u i) (u j) = 0)
    (ha : ‖u a‖ ≤ κ * c) (ho : ∀ j, j ≠ a → c ≤ ‖u j‖) :
    (Fintype.card ι : ℝ) * share (fun _ : ι => (1 / (Fintype.card ι : ℝ))) u a ≤
      (Fintype.card ι : ℝ) * κ ^ 2 / (κ ^ 2 + ((Fintype.card ι : ℝ) - 1)) := by
  set n : ℝ := (Fintype.card ι : ℝ) with hn
  have hcard1 : 1 ≤ Fintype.card ι := by omega
  have hn1 : (2 : ℝ) ≤ n := by rw [hn]; exact_mod_cast hn2
  have hnpos : 0 < n := by linarith
  have hsq := norm_Delta_sq_orth (fun _ : ι => (1 / n)) u horth
  have hpos : 0 < ∑ j, (1 / n) ^ 2 * ‖u j‖ ^ 2 := by
    rw [← hsq]; exact pow_pos (norm_pos_iff.mpr hΔ) 2
  rw [share_orthogonal _ u hΔ horth a]
  have hS : (n - 1) * c ^ 2 ≤ ∑ j ∈ univ.erase a, ‖u j‖ ^ 2 := by
    have hcard : ((univ.erase a).card : ℝ) = n - 1 := by
      rw [Finset.card_erase_of_mem (mem_univ a), Finset.card_univ, Nat.cast_sub hcard1]
      simp [hn]
    calc (n - 1) * c ^ 2 = ∑ _j ∈ univ.erase a, c ^ 2 := by
          rw [Finset.sum_const, nsmul_eq_mul, hcard]
      _ ≤ ∑ j ∈ univ.erase a, ‖u j‖ ^ 2 :=
          Finset.sum_le_sum fun j hj => by
            have := ho j (Finset.ne_of_mem_erase hj)
            nlinarith
  have hsplit : ∑ j, (1 / n) ^ 2 * ‖u j‖ ^ 2 = (1 / n) ^ 2 * (‖u a‖ ^ 2 + ∑ j ∈ univ.erase a, ‖u j‖ ^ 2) := by
    rw [← Finset.mul_sum, ← Finset.add_sum_erase _ _ (mem_univ a)]
  rw [hsplit] at hpos ⊢
  set S := ∑ j ∈ univ.erase a, ‖u j‖ ^ 2 with hSdef
  have hden : 0 < ‖u a‖ ^ 2 + S := by
    by_contra hcon
    push_neg at hcon
    have : (1 / n) ^ 2 * (‖u a‖ ^ 2 + S) ≤ 0 := mul_nonpos_of_nonneg_of_nonpos (by positivity) hcon
    linarith
  have hq : (1 / n) ^ 2 * ‖u a‖ ^ 2 / ((1 / n) ^ 2 * (‖u a‖ ^ 2 + S)) = ‖u a‖ ^ 2 / (‖u a‖ ^ 2 + S) := by
    field_simp
  rw [hq]
  have hkc : ‖u a‖ ^ 2 ≤ κ ^ 2 * c ^ 2 := by
    have := norm_nonneg (u a)
    nlinarith
  have hD : 0 < κ ^ 2 + (n - 1) := by nlinarith [sq_nonneg κ]
  rw [← mul_div_assoc, div_le_div_iff₀ hden hD]
  have key : ‖u a‖ ^ 2 * (n - 1) ≤ κ ^ 2 * S := by
    calc ‖u a‖ ^ 2 * (n - 1) ≤ κ ^ 2 * c ^ 2 * (n - 1) :=
          mul_le_mul_of_nonneg_right hkc (by linarith)
      _ = κ ^ 2 * ((n - 1) * c ^ 2) := by ring
      _ ≤ κ ^ 2 * S := mul_le_mul_of_nonneg_left hS (sq_nonneg κ)
  nlinarith [mul_nonneg hnpos.le (sub_nonneg.mpr key)]

/-- L6 attained: with `‖u_a‖ = κ c` and the others exactly `c`, the envelope is an equality
(`n κ² c² / (κ² c² + (n-1) c²) = n κ²/(κ² + n - 1)`). -/
theorem envelope_attained (n κ c : ℝ) (hc : 0 < c) (hD : 0 < κ ^ 2 + (n - 1)) :
    n * ((κ * c) ^ 2 / ((κ * c) ^ 2 + (n - 1) * c ^ 2)) = n * κ ^ 2 / (κ ^ 2 + (n - 1)) := by
  have : (κ * c) ^ 2 + (n - 1) * c ^ 2 = c ^ 2 * (κ ^ 2 + (n - 1)) := by ring
  rw [this]; field_simp

/-- L6 numbers: `n κ²/(κ²+n-1)` is `16/7 ≈ 2.29` for `n=4, κ=2`, `5/2` for `n=5, κ=2`; reaching pull `5/4`
needs `κ² = 4/3` (`n=5`, `κ ≈ 1.155`) or `κ² = 15/11` (`n=4`, `κ ≈ 1.168`). -/
theorem envelope_numbers :
    (4 : ℚ) * 2 ^ 2 / (2 ^ 2 + (4 - 1)) = 16 / 7 ∧ (5 : ℚ) * 2 ^ 2 / (2 ^ 2 + (5 - 1)) = 5 / 2 ∧
    (5 : ℚ) * (4 / 3) / (4 / 3 + (5 - 1)) = 5 / 4 ∧ (4 : ℚ) * (15 / 11) / (15 / 11 + (4 - 1)) = 5 / 4 := by
  norm_num

/-- L6 caveat (found while formalising): the envelope needs the *equal-norm* hypothesis (the other `n-1`
reports have norm at least `c`). A median clip alone gives only that half of the reports are `≥ c`: with
`n = 5`, norms `(κc, c, c, 0, 0)` (median `c`), `κ = 2`, orthogonal updates and equal voices, the pull is
`5·4/(4+2) = 10/3 > 5/2`. -/
theorem envelope_needs_equal_norm :
    (5 : ℚ) * (4 / (4 + 2)) = 10 / 3 ∧ (5 : ℚ) / 2 < 10 / 3 := by
  norm_num

/-- LM12 C5: a client's chance to be among the `K` sampled of `N` is `K/N`
(`C(N-1,K-1)/C(N,K)`); `N = 20, K = 5` gives `1/4`, so `8` weak clients give `2` sampled weak devices per
round in expectation. -/
theorem sample_inclusion (N K : ℕ) : (Nat.choose (N + 1) (K + 1) : ℚ) * (K + 1) = (N + 1) * Nat.choose N K := by
  exact_mod_cast (Nat.add_one_mul_choose_eq N K).symm

theorem sample_inclusion_c5 : (Nat.choose 19 4 : ℚ) / Nat.choose 20 5 = 1 / 4 ∧ (8 : ℚ) * (1 / 4) = 2 := by
  norm_num [Nat.choose]

/-- LM12 C5 world X20: every tier replicated 4 times gives world X's domain totals; `τ_eff = 15.2` is the mean
of `(40,20,10,4,2)`. -/
theorem x20_world :
    (4 : ℕ) * 500 = 2000 ∧ (4 : ℕ) * 200 = 800 ∧ (4 : ℕ) * 150 = 600 ∧ (4 : ℕ) * 100 = 400 ∧
    (4 : ℕ) * 50 = 200 ∧ ((40 + 20 + 10 + 4 + 2 : ℚ) / 5) = 15.2 := by
  norm_num

end Regimes

/-! ## D. Coverage floor, algebraic core (lean_wishlist L1; 02_math/07 Thm 7.1(a), Thm 7.1′) -/

section Floor

variable {Ω : Type*} [Fintype Ω]
variable {E : Type*} [NormedAddCommGroup E] [InnerProductSpace ℝ E]

/-- expectation under a finite law `p`. -/
noncomputable def Ex (p : Ω → ℝ) (f : Ω → ℝ) : ℝ := ∑ ω, p ω * f ω

/-- Thm 7.1(a), the orthogonality step: if the cross term `E⟨X, S⟩` vanishes then
`E‖X + S‖² = E‖X‖² + E‖S‖² ≥ E‖S‖²` (`X = ĝ - known`, `S = Σ_Out π_k β_k`). -/
theorem pythagoras_floor (p : Ω → ℝ) (hp : ∀ ω, 0 ≤ p ω) (X S : Ω → E)
    (hX : Ex p (fun ω => @inner ℝ _ _ (X ω) (S ω)) = 0) :
    Ex p (fun ω => ‖X ω + S ω‖ ^ 2) = Ex p (fun ω => ‖X ω‖ ^ 2) + Ex p (fun ω => ‖S ω‖ ^ 2) ∧
      Ex p (fun ω => ‖S ω‖ ^ 2) ≤ Ex p (fun ω => ‖X ω + S ω‖ ^ 2) := by
  have h1 : Ex p (fun ω => ‖X ω + S ω‖ ^ 2) =
      Ex p (fun ω => ‖X ω‖ ^ 2) + 2 * Ex p (fun ω => @inner ℝ _ _ (X ω) (S ω)) + Ex p (fun ω => ‖S ω‖ ^ 2) := by
    unfold Ex
    rw [Finset.mul_sum, ← Finset.sum_add_distrib, ← Finset.sum_add_distrib]
    refine Finset.sum_congr rfl fun ω _ => ?_
    show p ω * ‖X ω + S ω‖ ^ 2 = p ω * ‖X ω‖ ^ 2 + 2 * (p ω * @inner ℝ _ _ (X ω) (S ω)) + p ω * ‖S ω‖ ^ 2
    rw [norm_add_sq_real]; ring
  rw [hX, mul_zero, add_zero] at h1
  refine ⟨h1, ?_⟩
  rw [h1]
  have : 0 ≤ Ex p (fun ω => ‖X ω‖ ^ 2) := Finset.sum_nonneg fun ω _ => mul_nonneg (hp ω) (sq_nonneg _)
  linarith

/-- Thm 7.1(a): variance of a weighted sum of pairwise uncorrelated zero-mean offsets,
`E‖Σ_k π_k β_k‖² = Σ_k π_k² E‖β_k‖²`; here the pairwise condition is `E⟨β_j, β_k⟩ = 0` (`j ≠ k`). -/
theorem weighted_offset_variance {ι : Type*} [Fintype ι] [DecidableEq ι] (p : Ω → ℝ) (π : ι → ℝ) (β : ι → Ω → E)
    (horth : ∀ j k, j ≠ k → Ex p (fun ω => @inner ℝ _ _ (β j ω) (β k ω)) = 0) :
    Ex p (fun ω => ‖∑ k, π k • β k ω‖ ^ 2) = ∑ k, π k ^ 2 * Ex p (fun ω => ‖β k ω‖ ^ 2) := by
  have hexp : ∀ ω, ‖∑ k, π k • β k ω‖ ^ 2 =
      ∑ j, ∑ k, π j * π k * @inner ℝ _ _ (β j ω) (β k ω) := by
    intro ω
    rw [← real_inner_self_eq_norm_sq, sum_inner]
    refine Finset.sum_congr rfl fun j _ => ?_
    rw [inner_sum]
    refine Finset.sum_congr rfl fun k _ => ?_
    rw [real_inner_smul_left, real_inner_smul_right]; ring
  unfold Ex
  simp only [hexp, Finset.mul_sum]
  rw [Finset.sum_comm]
  refine Finset.sum_congr rfl fun j _ => ?_
  rw [Finset.sum_comm]
  rw [← Finset.add_sum_erase _ _ (mem_univ j)]
  have hz : ∑ k ∈ univ.erase j, ∑ ω, p ω * (π j * π k * @inner ℝ _ _ (β j ω) (β k ω)) = 0 := by
    refine Finset.sum_eq_zero fun k hk => ?_
    have := horth j k (Finset.ne_of_mem_erase hk).symm
    unfold Ex at this
    calc ∑ ω, p ω * (π j * π k * @inner ℝ _ _ (β j ω) (β k ω))
        = π j * π k * ∑ ω, p ω * @inner ℝ _ _ (β j ω) (β k ω) := by
          rw [Finset.mul_sum]; refine Finset.sum_congr rfl fun ω _ => ?_; ring
      _ = 0 := by rw [this, mul_zero]
  rw [hz, add_zero]
  refine Finset.sum_congr rfl fun ω _ => ?_
  rw [real_inner_self_eq_norm_sq]; ring

/-- Thm 7.1(a) combined: `E‖ĝ - g‖² ≥ Σ_{k∈Out} π_k² E‖β_k‖²` whenever the estimation error
`X = ĝ - known` is uncorrelated with the Out clients' offsets. -/
theorem offset_floor {ι : Type*} [Fintype ι] [DecidableEq ι] (p : Ω → ℝ) (hp : ∀ ω, 0 ≤ p ω)
    (π : ι → ℝ) (β : ι → Ω → E) (X : Ω → E)
    (horth : ∀ j k, j ≠ k → Ex p (fun ω => @inner ℝ _ _ (β j ω) (β k ω)) = 0)
    (hX : Ex p (fun ω => @inner ℝ _ _ (X ω) (∑ k, π k • β k ω)) = 0) :
    ∑ k, π k ^ 2 * Ex p (fun ω => ‖β k ω‖ ^ 2) ≤ Ex p (fun ω => ‖X ω + ∑ k, π k • β k ω‖ ^ 2) := by
  rw [← weighted_offset_variance p π β horth]
  exact (pythagoras_floor p hp X (fun ω => ∑ k, π k • β k ω) hX).2

open Matrix in
/-- Thm 7.1′, the Schur-complement core: for a symmetric covariance `[[A, B], [Bᵀ, D]]` with `D` invertible,
the error covariance of predicting block `b` by `C · (observed block)` is
`A - C Bᵀ - B Cᵀ + C D Cᵀ = (A - B D⁻¹ Bᵀ) + (C - B D⁻¹) D (C - B D⁻¹)ᵀ`. -/
theorem schur_error_identity {m o : Type*} [Fintype m] [Fintype o] [DecidableEq m] [DecidableEq o]
    (A : Matrix m m ℝ) (B : Matrix m o ℝ) (D : Matrix o o ℝ) (hD : D.IsSymm) (hDi : IsUnit D.det)
    (C : Matrix m o ℝ) :
    A - C * Bᵀ - B * Cᵀ + C * D * Cᵀ =
      (A - B * D⁻¹ * Bᵀ) + (C - B * D⁻¹) * D * (C - B * D⁻¹)ᵀ := by
  have hDinv : D⁻¹ᵀ = D⁻¹ := by
    rw [Matrix.transpose_nonsing_inv, hD.eq]
  have hmul : D * D⁻¹ = 1 := Matrix.mul_nonsing_inv D hDi
  have hmul' : D⁻¹ * D = 1 := Matrix.nonsing_inv_mul D hDi
  simp only [Matrix.transpose_sub, Matrix.transpose_mul, hDinv, Matrix.sub_mul, Matrix.mul_sub,
    Matrix.mul_assoc]
  rw [← Matrix.mul_assoc D D⁻¹ Bᵀ, hmul, Matrix.one_mul, ← Matrix.mul_assoc D⁻¹ D Cᵀ, hmul', Matrix.one_mul]
  noncomm_ring

open Matrix in
/-- Thm 7.1′ floor: no linear predictor from the observed block beats the Schur complement,
`tr(A - B D⁻¹ Bᵀ) ≤ tr(A - C Bᵀ - B Cᵀ + C D Cᵀ)` for every `C` (`D` positive semidefinite, invertible;
the doc writes the pseudo-inverse `Σ_{O_k O_k}^+`, so invertibility is an added hypothesis). -/
theorem schur_trace_floor {m o : Type*} [Fintype m] [Fintype o] [DecidableEq m] [DecidableEq o]
    (A : Matrix m m ℝ) (B : Matrix m o ℝ) (D : Matrix o o ℝ) (hD : D.PosSemidef) (hDi : IsUnit D.det)
    (C : Matrix m o ℝ) :
    Matrix.trace (A - B * D⁻¹ * Bᵀ) ≤ Matrix.trace (A - C * Bᵀ - B * Cᵀ + C * D * Cᵀ) := by
  rw [schur_error_identity A B D hD.isHermitian hDi C, Matrix.trace_add]
  have h := (hD.mul_mul_conjTranspose_same (C - B * D⁻¹)).trace_nonneg
  rw [Matrix.conjTranspose_eq_transpose_of_trivial] at h
  linarith

end Floor

end Audit.Dec09
