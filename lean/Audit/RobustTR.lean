import Mathlib.Data.Real.Basic
import Mathlib.Analysis.Real.Sqrt
import Mathlib.Algebra.Order.BigOperators.Ring.Finset
import Mathlib.Data.Finset.Lattice.Fold
import Mathlib.Tactic.Linarith
import Mathlib.Tactic.Positivity
import Mathlib.Tactic.FieldSimp

/-!
# LM9 robust server trust region (`code/lm/dc_arms.py` `-rtr<c>[-r0]`, `03_design/algorithm_spec.md` §3b): algebraic core

For a proposal of norm `u ≥ 0` and a reference `ρ > 0`, with `c ≥ 1`:
* accepted norm `acc u ρ c = u` if `u ≤ cρ`, else `max ((cρ)²/u) ρ` (`dc_arms.rtr_accept`);
* stored history entry `stored u ρ c = u` if `u ≤ cρ`, else `ρ` (a capped round repeats the reference).

Claims covered:
* `acc_le_cap`: the accepted norm never exceeds `cρ`; `acc_le_u`: never exceeds the proposal;
  `acc_inside`: unchanged inside the region; `acc_ge_min`: at least `min u ρ` (a capped round still moves by the
  reference length, so the safeguard cannot stall the run); `acc_antitone`: outside the region the accepted norm is
  non-increasing in the proposal (redescending);
* `stored_le_bound` (no ratchet): if the reference of every round is bounded by any `B` that bounds all earlier stored
  entries (true for the median of a window of them: it is an element or the midpoint of two, `mid_le`), and every
  uncapped proposal is `≤ B`, then every stored entry, hence every later reference, is `≤ B`. Capped rounds cannot raise
  the reference, however large the proposals are. (LM8's rule stored `cρ` on capped rounds, which lets the reference grow
  by `c` per capped round: the H 159 ratchet.)
* `r0_le_reporter`: the round-0 reference `sqrt (Σ_l (min_{k ∈ S_l} a_{k,l})²)` (per-layer minimum report norm) is at most
  the norm `sqrt (Σ_l a_{h,l}²)` of any single reporter `h` that reports every layer, whatever the other reports are
  (inflated reports cannot raise it).
-/

namespace Audit.RobustTR

/-- accepted norm of the robust trust region -/
noncomputable def acc (u ρ c : ℝ) : ℝ := if u ≤ c * ρ then u else max ((c * ρ) ^ 2 / u) ρ

/-- history entry stored by the robust trust region -/
noncomputable def stored (u ρ c : ℝ) : ℝ := if u ≤ c * ρ then u else ρ

theorem acc_inside (u ρ c : ℝ) (h : u ≤ c * ρ) : acc u ρ c = u := by
  simp [acc, h]

theorem acc_le_cap (u ρ c : ℝ) (hρ : 0 < ρ) (hc : 1 ≤ c) : acc u ρ c ≤ c * ρ := by
  unfold acc
  split_ifs with h
  · exact h
  · rw [not_le] at h
    have hcr : 0 < c * ρ := by positivity
    have hu : 0 < u := lt_trans hcr h
    refine max_le ?_ (by nlinarith)
    rw [div_le_iff₀ hu]
    nlinarith

theorem acc_le_u (u ρ c : ℝ) (hρ : 0 < ρ) (hc : 1 ≤ c) : acc u ρ c ≤ u := by
  unfold acc
  split_ifs with h
  · exact le_refl u
  · rw [not_le] at h
    have hcr : 0 < c * ρ := by positivity
    have hu : 0 < u := lt_trans hcr h
    refine max_le ?_ (by nlinarith)
    rw [div_le_iff₀ hu]
    nlinarith

theorem acc_ge_min (u ρ c : ℝ) : min u ρ ≤ acc u ρ c := by
  unfold acc
  split_ifs with h
  · exact min_le_left u ρ
  · exact le_trans (min_le_right u ρ) (le_max_right _ _)

/-- outside the region the accepted norm is non-increasing in the proposal (redescending) -/
theorem acc_antitone (u u' ρ c : ℝ) (hρ : 0 < ρ) (hc : 1 ≤ c) (h : c * ρ < u) (huu : u ≤ u') :
    acc u' ρ c ≤ acc u ρ c := by
  have h' : ¬ u' ≤ c * ρ := not_le.mpr (by linarith)
  have h0 : ¬ u ≤ c * ρ := not_le.mpr h
  have hcr : 0 < c * ρ := by positivity
  have hu : 0 < u := lt_trans hcr h
  simp only [acc, h', h0, ite_false]
  apply max_le_max _ (le_refl ρ)
  apply div_le_div_of_nonneg_left (by positivity) hu huu

/-- the midpoint of two values bounded by `B` is bounded by `B` (numpy median of an even window) -/
theorem mid_le (a b B : ℝ) (ha : a ≤ B) (hb : b ≤ B) : (a + b) / 2 ≤ B := by linarith

/-- No ratchet: capped rounds store the reference, so the stored entries (and the references built from them) stay
below any bound `B` of the uncapped proposals, by strong induction on the round. -/
theorem stored_le_bound (u ρ : ℕ → ℝ) (c B : ℝ)
    (hwin : ∀ t, (∀ s < t, stored (u s) (ρ s) c ≤ B) → ρ t ≤ B)
    (hunc : ∀ t, u t ≤ c * ρ t → u t ≤ B) :
    ∀ t, stored (u t) (ρ t) c ≤ B := by
  intro t
  induction t using Nat.strong_induction_on with
  | _ t ih =>
    have hr : ρ t ≤ B := hwin t ih
    unfold stored
    split_ifs with h
    · exact hunc t h
    · exact hr

/-- ... hence every reference is bounded too. -/
theorem ref_le_bound (u ρ : ℕ → ℝ) (c B : ℝ)
    (hwin : ∀ t, (∀ s < t, stored (u s) (ρ s) c ≤ B) → ρ t ≤ B)
    (hunc : ∀ t, u t ≤ c * ρ t → u t ≤ B) (t : ℕ) : ρ t ≤ B :=
  hwin t (fun s _ => stored_le_bound u ρ c B hwin hunc s)

/-- Round-0 reference: the per-layer minimum report norm, combined over layers, is at most the norm of any single
reporter that reports every layer (other reports, however large, cannot raise it). -/
theorem r0_le_reporter {ι κ : Type*} (layers : Finset ι) (S : ι → Finset κ) (hne : ∀ l, (S l).Nonempty)
    (a : κ → ι → ℝ) (ha : ∀ k l, 0 ≤ a k l) (h : κ) (hh : ∀ l ∈ layers, h ∈ S l) :
    Real.sqrt (∑ l ∈ layers, ((S l).inf' (hne l) (fun k => a k l)) ^ 2) ≤
      Real.sqrt (∑ l ∈ layers, (a h l) ^ 2) := by
  apply Real.sqrt_le_sqrt
  apply Finset.sum_le_sum
  intro l hl
  have h1 : (S l).inf' (hne l) (fun k => a k l) ≤ a h l := Finset.inf'_le _ (hh l hl)
  have h0 : 0 ≤ (S l).inf' (hne l) (fun k => a k l) := Finset.le_inf' _ _ (fun k _ => ha k l)
  nlinarith

end Audit.RobustTR
