import Mathlib.Analysis.Normed.Module.Basic
import Mathlib.Analysis.Normed.Group.Basic
import Mathlib.Algebra.Ring.GeomSum
import Mathlib.Algebra.BigOperators.Group.Finset.Basic
import Mathlib.Tactic.Linarith
import Mathlib.Tactic.Positivity
import Mathlib.Tactic.FieldSimp
import Mathlib.Tactic.GCongr

/-!
# D3 runner-up: public influence certificate (`research/d3/2026-12-11_influence/COVER_CERT.md`), open-loop core

Server heavy ball `b_{t+1} = β b_t + c g_t` (c = -lr·τ_eff·η folded into a nonnegative factor on the aggregate),
model step `η b_{t+1}`. Two runs whose aggregates differ only at round `s` (by `δ`, e.g. one client's weighted
contribution `w_k y_k`, `‖δ‖ ≤ w_k κ med` by the clip and `D3Guard.guard_norm_le`) and start from the same buffer:
the buffers differ by `β^j c δ` at round `s+1+j`, and the total extra path length over any horizon is at most
`c‖δ‖/(1-β)`. Open loop: the other aggregates are held fixed (they do not react to the changed model), and the trust
region is not modelled.
-/

open Finset

namespace Audit.D3Cert

variable {E : Type*} [NormedAddCommGroup E] [NormedSpace ℝ E]

/-- Heavy-ball buffer driven by aggregates `g`. -/
def hb (β c : ℝ) (b0 : E) (g : ℕ → E) : ℕ → E
  | 0 => b0
  | t + 1 => β • hb β c b0 g t + c • g t

/-- Runs agree up to round `s` when the aggregates agree before `s`. -/
theorem hb_eq_before (β c : ℝ) (b0 : E) (g g' : ℕ → E) (s : ℕ) (h : ∀ i < s, g i = g' i) :
    ∀ t ≤ s, hb β c b0 g t = hb β c b0 g' t := by
  intro t ht
  induction t with
  | zero => rfl
  | succ t ih =>
    simp only [hb]
    rw [ih (by omega), h t (by omega)]

/-- A single-round change `δ` at round `s` propagates as `β^j c δ`. -/
theorem hb_single (β c : ℝ) (b0 : E) (g g' : ℕ → E) (s : ℕ)
    (hlt : ∀ i < s, g i = g' i) (hgt : ∀ i > s, g i = g' i) :
    ∀ j, hb β c b0 g (s + 1 + j) - hb β c b0 g' (s + 1 + j) = (β ^ j * c) • (g s - g' s) := by
  intro j
  induction j with
  | zero =>
    simp only [add_zero, hb, pow_zero, one_mul]
    rw [hb_eq_before β c b0 g g' s hlt s le_rfl, smul_sub]; abel
  | succ j ih =>
    have e : s + 1 + (j + 1) = (s + 1 + j) + 1 := by omega
    rw [e]
    simp only [hb]
    rw [hgt (s + 1 + j) (by omega)]
    have : β • hb β c b0 g (s + 1 + j) + c • g' (s + 1 + j) -
        (β • hb β c b0 g' (s + 1 + j) + c • g' (s + 1 + j)) =
        β • (hb β c b0 g (s + 1 + j) - hb β c b0 g' (s + 1 + j)) := by
      rw [smul_sub]; abel
    rw [this, ih, smul_smul, pow_succ]
    congr 1; ring

/-- Certificate: total extra buffer path over any horizon `N` is at most `c‖δ‖/(1-β)`. -/
theorem cert_path (β c : ℝ) (b0 : E) (g g' : ℕ → E) (s N : ℕ) (hβ0 : 0 ≤ β) (hβ1 : β < 1) (hc : 0 ≤ c)
    (hlt : ∀ i < s, g i = g' i) (hgt : ∀ i > s, g i = g' i) :
    ∑ j ∈ range N, ‖hb β c b0 g (s + 1 + j) - hb β c b0 g' (s + 1 + j)‖ ≤ c * ‖g s - g' s‖ / (1 - β) := by
  have h1 : ∀ j ∈ range N, ‖hb β c b0 g (s + 1 + j) - hb β c b0 g' (s + 1 + j)‖ =
      c * ‖g s - g' s‖ * β ^ j := by
    intro j _
    rw [hb_single β c b0 g g' s hlt hgt j, norm_smul, Real.norm_of_nonneg (by positivity)]; ring
  rw [sum_congr rfl h1, ← mul_sum]
  have hpos : 0 < 1 - β := by linarith
  have hgeom : ∑ j ∈ range N, β ^ j ≤ 1 / (1 - β) := by
    rw [le_div_iff₀ hpos]
    have := geom_sum_mul_neg β N
    have hb : 0 ≤ β ^ N := pow_nonneg hβ0 N
    nlinarith [this]
  calc c * ‖g s - g' s‖ * ∑ j ∈ range N, β ^ j ≤ c * ‖g s - g' s‖ * (1 / (1 - β)) := by
        gcongr
    _ = c * ‖g s - g' s‖ / (1 - β) := by ring

end Audit.D3Cert
