import Mathlib

/-!
# D8: COVER+NR, the no-regret step-0 gate (research/d8/2026-12-12_alike/COVER_NR.md)

Algebraic core of the gate. The probabilistic parts (unbiasedness of the cross-fitted statistic in expectation, the
decision error rates) are checked numerically (`nr_numeric_check.py`) and on GPT-2 probe rows; see COVER_NR.md.

* NR1 `gated_closed` / `gated_open`: the decision is taken once before round 0, so the whole NR run is the baseline run
  when the statistic is at or below the threshold, and the COVER run when it is above it.
* NR2 `paired_cost`, `paired_cost_w`: the paired cost of NR against the baseline is the sum of COVER's paired cost over the
  seeds (or the probability mass) on which the gate opens; `cost_zero_of_closed`: no open seed means cost exactly 0.
* NR3 `cost_le_card`: the cost is at most (number of open seeds) x (largest per-seed COVER cost).
* NR4 `decision_open_margin` / `decision_closed_margin`: the plug-in decision tau2hat / mu2hat > kappa equals the true one
  whenever the estimation error is smaller than the true margin |tau2 - kappa mu2|.
* NR5 `tauHat_const` / `tauHat_add`: the cross-fitted heterogeneity statistic is 0 when every client has the same half-means
  (IID, noise-free), and it is bilinear: signal term + cross terms (whose expectation is 0 under independent halves).
* NR6 `pretest_lower`: impossibility. If two worlds give the probe the same distribution (open with probability p in both),
  COVER costs g1 > 0 in one and gains g2 > 0 in the other, then max regret >= g1 g2 / (g1 + g2) for ANY such gate.
-/

namespace Audit.D8Gate

open Finset

/-- NR1: the gated object (a run, a trajectory, a final model) chosen once from the probe statistic `R`. -/
noncomputable def gated {X : Type*} (κ R : ℝ) (runC runB : X) : X := if κ < R then runC else runB

theorem gated_closed {X : Type*} {κ R : ℝ} (runC runB : X) (h : R ≤ κ) :
    gated κ R runC runB = runB := by
  unfold gated
  simp [not_lt.mpr h]

theorem gated_open {X : Type*} {κ R : ℝ} (runC runB : X) (h : κ < R) :
    gated κ R runC runB = runC := by
  unfold gated
  simp [h]

/-- NR1 for trajectories: when the gate is closed every round's iterate equals the baseline's. -/
theorem gated_traj_closed {Θ : Type*} {κ R : ℝ} (trC trB : ℕ → Θ) (h : R ≤ κ) (t : ℕ) :
    gated κ R trC trB t = trB t := by
  rw [gated_closed trC trB h]

/-- NR2 (weighted): the w-weighted paired cost of NR vs the baseline B is COVER's weighted cost on the open set. -/
theorem paired_cost_w {ι : Type*} (s : Finset ι) (op : ι → Prop) [DecidablePred op] (w C B : ι → ℝ) :
    ∑ i ∈ s, w i * ((if op i then C i else B i) - B i) = ∑ i ∈ s.filter op, w i * (C i - B i) := by
  rw [Finset.sum_filter]
  apply Finset.sum_congr rfl
  intro i _
  split_ifs <;> ring

/-- NR2 (per seed). -/
theorem paired_cost {ι : Type*} (s : Finset ι) (op : ι → Prop) [DecidablePred op] (C B : ι → ℝ) :
    ∑ i ∈ s, ((if op i then C i else B i) - B i) = ∑ i ∈ s.filter op, (C i - B i) := by
  have := paired_cost_w s op (fun _ => 1) C B
  simpa using this

/-- NR2: a gate that stays closed on every seed has paired cost exactly 0. -/
theorem cost_zero_of_closed {ι : Type*} (s : Finset ι) (op : ι → Prop) [DecidablePred op] (C B : ι → ℝ)
    (h : ∀ i ∈ s, ¬ op i) :
    ∑ i ∈ s, ((if op i then C i else B i) - B i) = 0 := by
  rw [paired_cost]
  have : s.filter op = ∅ := by
    rw [Finset.filter_eq_empty_iff]
    exact h
  rw [this, Finset.sum_empty]

/-- NR3: cost <= (#open seeds) x g when COVER's per-seed cost is at most g on the open seeds. -/
theorem cost_le_card {ι : Type*} (s : Finset ι) (op : ι → Prop) [DecidablePred op] (C B : ι → ℝ) (g : ℝ)
    (hg : ∀ i ∈ s, op i → C i - B i ≤ g) :
    ∑ i ∈ s, ((if op i then C i else B i) - B i) ≤ ((s.filter op).card : ℝ) * g := by
  rw [paired_cost]
  have h := Finset.sum_le_card_nsmul (s.filter op) (fun i => C i - B i) g (by
    intro i hi
    rw [Finset.mem_filter] at hi
    exact hg i hi.1 hi.2)
  simpa [nsmul_eq_mul] using h

/-- NR4 (open side): the plug-in ratio exceeds kappa whenever the true margin beats the estimation error. -/
theorem decision_open_margin {T M Th Mh κ : ℝ} (hκ : 0 ≤ κ) (hM : 0 < Mh)
    (h : |Th - T| + κ * |Mh - M| < T - κ * M) : κ < Th / Mh := by
  rw [lt_div_iff₀ hM]
  have h1 : T - Th ≤ |Th - T| := by
    rw [abs_sub_comm]
    exact le_abs_self _
  have h2 : κ * (Mh - M) ≤ κ * |Mh - M| := mul_le_mul_of_nonneg_left (le_abs_self _) hκ
  nlinarith

/-- NR4 (closed side). -/
theorem decision_closed_margin {T M Th Mh κ : ℝ} (hκ : 0 ≤ κ) (hM : 0 < Mh)
    (h : |Th - T| + κ * |Mh - M| < κ * M - T) : Th / Mh < κ := by
  rw [div_lt_iff₀ hM]
  have h1 : Th - T ≤ |Th - T| := le_abs_self _
  have h2 : κ * (M - Mh) ≤ κ * |Mh - M| := by
    apply mul_le_mul_of_nonneg_left _ hκ
    rw [abs_sub_comm]
    exact le_abs_self _
  nlinarith

/-- client mean of half-means, coordinate j -/
noncomputable def cmean {K D : ℕ} (h : Fin K → Fin D → ℝ) (j : Fin D) : ℝ := (∑ k, h k j) / K

/-- NR5: the cross-fitted heterogeneity statistic (sum over clients and coordinates, before the 1/(K D) normalisation). -/
noncomputable def tauHat {K D : ℕ} (h1 h2 : Fin K → Fin D → ℝ) : ℝ :=
  ∑ k, ∑ j, (h1 k j - cmean h1 j) * (h2 k j - cmean h2 j)

/-- NR5: identical half-means on every client (IID, noise-free) give statistic 0, so the gate is closed for kappa >= 0. -/
theorem tauHat_const {K D : ℕ} (hK : 0 < K) (m1 m2 : Fin D → ℝ) :
    tauHat (K := K) (fun _ => m1) (fun _ => m2) = 0 := by
  have hK' : (K : ℝ) ≠ 0 := by exact_mod_cast hK.ne'
  have hc : ∀ m : Fin D → ℝ, ∀ j, cmean (K := K) (fun _ => m) j = m j := by
    intro m j
    unfold cmean
    rw [Finset.sum_const, Finset.card_univ, Fintype.card_fin, nsmul_eq_mul]
    field_simp
  unfold tauHat
  simp only [hc, sub_self, zero_mul, Finset.sum_const_zero]

theorem cmean_add {K D : ℕ} (a b : Fin K → Fin D → ℝ) (j : Fin D) :
    cmean (fun k j => a k j + b k j) j = cmean a j + cmean b j := by
  unfold cmean
  rw [Finset.sum_add_distrib, add_div]

/-- NR5: bilinear decomposition of the statistic for half-means signal + noise. -/
theorem tauHat_add {K D : ℕ} (μ e1 e2 : Fin K → Fin D → ℝ) :
    tauHat (fun k j => μ k j + e1 k j) (fun k j => μ k j + e2 k j)
      = tauHat μ μ + tauHat μ e2 + tauHat e1 μ + tauHat e1 e2 := by
  unfold tauHat
  simp only [cmean_add]
  rw [← Finset.sum_add_distrib, ← Finset.sum_add_distrib, ← Finset.sum_add_distrib]
  apply Finset.sum_congr rfl
  intro k _
  rw [← Finset.sum_add_distrib, ← Finset.sum_add_distrib, ← Finset.sum_add_distrib]
  apply Finset.sum_congr rfl
  intro j _
  ring

/-- NR6: impossibility. Same probe distribution (open with probability p) in two worlds, COVER costs g1 in the first and
gains g2 in the second: the worst of the two regrets p g1 and (1 - p) g2 is at least g1 g2 / (g1 + g2) (any real p; p in [0, 1] is not needed). -/
theorem pretest_lower {p g1 g2 : ℝ} (h1 : 0 < g1) (h2 : 0 < g2) :
    g1 * g2 / (g1 + g2) ≤ max (p * g1) ((1 - p) * g2) := by
  rw [div_le_iff₀ (by linarith)]
  rcases le_total (p * g1) ((1 - p) * g2) with h | h
  · rw [max_eq_right h]
    nlinarith [mul_le_mul_of_nonneg_right h h2.le]
  · rw [max_eq_left h]
    nlinarith [mul_le_mul_of_nonneg_right h h1.le]

end Audit.D8Gate
