import Mathlib.Data.Real.Basic
import Mathlib.Data.Fintype.Card
import Mathlib.Algebra.Order.BigOperators.Ring.Finset
import Mathlib.Analysis.Normed.Module.Basic
import Mathlib.Data.Matrix.Mul
import Mathlib.LinearAlgebra.Matrix.Defs
import Mathlib.Tactic.Linarith
import Mathlib.Tactic.FieldSimp
import Mathlib.Tactic.Positivity

/-!
# D10 (2026-12-13): COVER-SA, the deployed COVER clip under secure aggregation (`research/d10/2026-12-12_privacy/COVER_SA.md`)

COVER-rtr2-r0-clip needs two order statistics of the reporters' per-layer report norms: the median (clip cap = κ·median)
and the minimum (round-0 trust-region reference). COVER-SA obtains both by bisection on a threshold `x`, where each
bisection pass reveals only the anonymous count `cnt s x = #{k : s k ≤ x}` (one integer secure sum of indicator bits).

Claims (doc numbering of COVER_SA.md):
* SA1 the count is monotone and permutation-invariant (`cnt_mono`, `cnt_perm`): the server's transcript cannot
  attribute a count to a client;
* SA2 order statistic ↔ count: for `1 ≤ j ≤ K` there is a reporter `i` with `j ≤ cnt s x ↔ s i ≤ x` for every `x`
  (`orderstat_count`), i.e. `s i` is the j-th smallest norm;
* SA3 bisection bracket: started from `cnt s lo < j ≤ cnt s hi`, after `n` passes the bracket still contains the j-th
  order statistic and has width `(hi − lo)/2ⁿ` (`bis_bracket`, `bis_orderstat`); the passes depend on `s` only through
  counts, so they are invariant under relabelling the clients (`bis_perm`);
* SA4 effect on the clip: the clip `y ↦ (min ‖y‖ c / ‖y‖)·y` is 1-Lipschitz in the cap (`clip_lipschitz`); an error `w`
  in the median moves every clipped report by at most `κ·w` (`secure_clip_error`); an even-K median (mean of two order
  statistics) inherits the error bound (`median_avg_err`);
* SA5 the randomized range finder for the init sketch is a sum of per-client terms in every pass
  (`rf_range`, `rf_power`, `rf_project`), so a secure sum gives the pooled sketch exactly;
* SA6 sizes on GPT-2 small (`sketch_full_size`, `rf_size`, `rf_ratio`);
* SA7 a secure sum over a single reporter is that reporter's vector (`single_reporter`): why the minimum-reporter rule.
Only standard axioms.
-/

namespace Audit.D10SecureClip

open Finset Matrix

/-! ## SA1–SA2: counts and order statistics -/

/-- number of reporters whose norm is at most `x` (one secure sum of indicator bits) -/
noncomputable def cnt {K : ℕ} (s : Fin K → ℝ) (x : ℝ) : ℕ := (univ.filter (fun i => s i ≤ x)).card

theorem cnt_mono {K : ℕ} (s : Fin K → ℝ) {x y : ℝ} (h : x ≤ y) : cnt s x ≤ cnt s y := by
  unfold cnt
  apply card_le_card
  intro i hi
  simp only [mem_filter, mem_univ, true_and] at hi ⊢
  linarith

theorem cnt_le {K : ℕ} (s : Fin K → ℝ) (x : ℝ) : cnt s x ≤ K := by
  unfold cnt
  calc (univ.filter (fun i => s i ≤ x)).card ≤ (univ : Finset (Fin K)).card := card_filter_le _ _
    _ = K := by simp

/-- SA1: relabelling the clients does not change any count. -/
theorem cnt_perm {K : ℕ} (s : Fin K → ℝ) (σ : Equiv.Perm (Fin K)) (x : ℝ) : cnt (s ∘ σ) x = cnt s x := by
  unfold cnt
  apply card_bij (fun i _ => σ i)
  · intro i hi
    simp only [mem_filter, mem_univ, true_and, Function.comp] at hi ⊢
    exact hi
  · intro a _ b _ h
    exact σ.injective h
  · intro b hb
    refine ⟨σ.symm b, ?_, by simp⟩
    simp only [mem_filter, mem_univ, true_and, Function.comp, Equiv.apply_symm_apply] at hb ⊢
    exact hb

/-- the count at the largest norm is K -/
theorem cnt_at_max {K : ℕ} (s : Fin K → ℝ) (i0 : Fin K) (hmax : ∀ i, s i ≤ s i0) : cnt s (s i0) = K := by
  unfold cnt
  have : univ.filter (fun i => s i ≤ s i0) = univ := by
    ext i; simp [hmax i]
  rw [this]; simp

/-- SA2: for `1 ≤ j ≤ K` some reporter's norm `s i` is the j-th order statistic, characterised by counts only. -/
theorem orderstat_count {K : ℕ} (s : Fin K → ℝ) (j : ℕ) (hj1 : 1 ≤ j) (hjK : j ≤ K) :
    ∃ i : Fin K, ∀ x : ℝ, j ≤ cnt s x ↔ s i ≤ x := by
  have hK : 0 < K := lt_of_lt_of_le hj1 hjK
  have hne : (univ : Finset (Fin K)).Nonempty := ⟨⟨0, hK⟩, mem_univ _⟩
  obtain ⟨i0, -, hi0⟩ := exists_max_image univ s hne
  set T := univ.filter (fun i => j ≤ cnt s (s i)) with hT
  have hTne : T.Nonempty := by
    refine ⟨i0, ?_⟩
    simp only [hT, mem_filter, mem_univ, true_and]
    rw [cnt_at_max s i0 (fun i => hi0 i (mem_univ i))]
    exact hjK
  obtain ⟨is, his, hmin⟩ := exists_min_image T s hTne
  have his' : j ≤ cnt s (s is) := by
    simp only [hT, mem_filter, mem_univ, true_and] at his; exact his
  refine ⟨is, fun x => ⟨fun hx => ?_, fun hx => le_trans his' (cnt_mono s hx)⟩⟩
  by_contra hlt
  push_neg at hlt
  -- the largest norm not above x reaches the same count, so it belongs to T and is below s is
  set F := univ.filter (fun i => s i ≤ x) with hF
  have hFne : F.Nonempty := by
    rw [← card_pos]
    have : cnt s x = F.card := rfl
    omega
  obtain ⟨i1, hi1, hmax1⟩ := exists_max_image F s hFne
  have hi1x : s i1 ≤ x := by simp only [hF, mem_filter, mem_univ, true_and] at hi1; exact hi1
  have hcnt : cnt s (s i1) = cnt s x := by
    unfold cnt
    congr 1
    ext i
    simp only [mem_filter, mem_univ, true_and]
    constructor
    · intro h; linarith
    · intro h
      exact hmax1 i (by simp only [hF, mem_filter, mem_univ, true_and]; exact h)
  have hi1T : i1 ∈ T := by
    simp only [hT, mem_filter, mem_univ, true_and]
    rw [hcnt]; exact hx
  have := hmin i1 hi1T
  linarith

/-! ## SA3: bisection on counts -/

/-- `n` bisection passes on the bracket `b = (lo, hi)`, driven by a yes/no oracle `f` (here: `j ≤ cnt s x`). -/
noncomputable def bis (f : ℝ → Bool) : ℕ → ℝ × ℝ → ℝ × ℝ
  | 0, b => b
  | n + 1, b => if f ((b.1 + b.2) / 2) then bis f n (b.1, (b.1 + b.2) / 2) else bis f n ((b.1 + b.2) / 2, b.2)

/-- SA3 (bracket invariant): the oracle is false at the lower end and true at the upper end, and the width halves. -/
theorem bis_bracket (f : ℝ → Bool) (n : ℕ) (b : ℝ × ℝ) (hlo : f b.1 = false) (hhi : f b.2 = true) :
    f (bis f n b).1 = false ∧ f (bis f n b).2 = true ∧ (bis f n b).2 - (bis f n b).1 = (b.2 - b.1) / 2 ^ n := by
  induction n generalizing b with
  | zero => simp [bis, hlo, hhi]
  | succ n ih =>
    simp only [bis]
    split_ifs with hm
    · obtain ⟨h1, h2, h3⟩ := ih (b.1, (b.1 + b.2) / 2) hlo hm
      refine ⟨h1, h2, ?_⟩
      rw [h3, pow_succ]; field_simp; ring
    · have hm' : f ((b.1 + b.2) / 2) = false := by simpa using hm
      obtain ⟨h1, h2, h3⟩ := ih ((b.1 + b.2) / 2, b.2) hm' hhi
      refine ⟨h1, h2, ?_⟩
      rw [h3, pow_succ]; field_simp; ring

/-- the count oracle for the j-th order statistic -/
noncomputable def oracle {K : ℕ} (s : Fin K → ℝ) (j : ℕ) (x : ℝ) : Bool := decide (j ≤ cnt s x)

/-- SA3 (what the server computes): starting from `cnt s lo < j ≤ cnt s hi`, the upper end after `n` passes is within
`(hi − lo)/2ⁿ` above the j-th order statistic `s i` (and never below it). -/
theorem bis_orderstat {K : ℕ} (s : Fin K → ℝ) (j : ℕ) (hj1 : 1 ≤ j) (hjK : j ≤ K) (lo hi : ℝ)
    (hlo : cnt s lo < j) (hhi : j ≤ cnt s hi) (n : ℕ) :
    ∃ i : Fin K, s i ≤ (bis (oracle s j) n (lo, hi)).2 ∧
      (bis (oracle s j) n (lo, hi)).2 - s i ≤ (hi - lo) / 2 ^ n := by
  obtain ⟨i, hspec⟩ := orderstat_count s j hj1 hjK
  have hlo' : oracle s j (lo, hi).1 = false := by simp [oracle]; omega
  have hhi' : oracle s j (lo, hi).2 = true := by simp [oracle]; exact hhi
  obtain ⟨h1, h2, h3⟩ := bis_bracket (oracle s j) n (lo, hi) hlo' hhi'
  refine ⟨i, ?_, ?_⟩
  · have : j ≤ cnt s (bis (oracle s j) n (lo, hi)).2 := by simpa [oracle] using h2
    exact (hspec _).1 this
  · have : ¬ j ≤ cnt s (bis (oracle s j) n (lo, hi)).1 := by simpa [oracle] using h1
    have hlt : (bis (oracle s j) n (lo, hi)).1 < s i := by
      by_contra hc; push_neg at hc; exact this ((hspec _).2 hc)
    simp only at h3
    linarith

/-- SA3 (no attribution): the whole bisection transcript is unchanged when the clients are relabelled. -/
theorem bis_perm {K : ℕ} (s : Fin K → ℝ) (σ : Equiv.Perm (Fin K)) (j n : ℕ) (b : ℝ × ℝ) :
    bis (oracle (s ∘ σ) j) n b = bis (oracle s j) n b := by
  have : oracle (s ∘ σ) j = oracle s j := by
    funext x; simp [oracle, cnt_perm]
  rw [this]

/-! ## SA4: effect on the clip -/

/-- COVER's clip of a report `y` to cap `c` (fedlora.clip_reports: `y · min(1, c/‖y‖)`, written as `(min ‖y‖ c/‖y‖)·y`) -/
noncomputable def clip {E : Type*} [NormedAddCommGroup E] [NormedSpace ℝ E] (c : ℝ) (y : E) : E :=
  (min ‖y‖ c / ‖y‖) • y

theorem clip_lipschitz {E : Type*} [NormedAddCommGroup E] [NormedSpace ℝ E] (c c' : ℝ) (y : E) :
    ‖clip c y - clip c' y‖ ≤ |c - c'| := by
  unfold clip
  by_cases hy : y = 0
  · simp [hy]
  have hn : 0 < ‖y‖ := norm_pos_iff.mpr hy
  rw [← sub_smul, norm_smul, Real.norm_eq_abs, ← sub_div, abs_div, abs_of_pos hn, div_mul_cancel₀ _ hn.ne']
  calc |min ‖y‖ c - min ‖y‖ c'| ≤ max |‖y‖ - ‖y‖| |c - c'| := abs_min_sub_min_le_max _ _ _ _
    _ = |c - c'| := by simp

/-- SA4: a median error of at most `w` moves every clipped report (cap κ·median) by at most `κ w`. -/
theorem secure_clip_error {E : Type*} [NormedAddCommGroup E] [NormedSpace ℝ E] (κ m mhat w : ℝ) (hκ : 0 ≤ κ)
    (hw : |mhat - m| ≤ w) (y : E) : ‖clip (κ * mhat) y - clip (κ * m) y‖ ≤ κ * w := by
  calc ‖clip (κ * mhat) y - clip (κ * m) y‖ ≤ |κ * mhat - κ * m| := clip_lipschitz _ _ y
    _ = κ * |mhat - m| := by rw [← mul_sub, abs_mul, abs_of_nonneg hκ]
    _ ≤ κ * w := mul_le_mul_of_nonneg_left hw hκ

/-- SA4 (even K): the median is the mean of two order statistics; errors ≤ w on both give an error ≤ w. -/
theorem median_avg_err (a a' b b' w : ℝ) (ha : |a' - a| ≤ w) (hb : |b' - b| ≤ w) :
    |(a' + b') / 2 - (a + b) / 2| ≤ w := by
  have : (a' + b') / 2 - (a + b) / 2 = ((a' - a) + (b' - b)) / 2 := by ring
  rw [this, abs_div, abs_two]
  have := abs_add_le (a' - a) (b' - b)
  linarith

/-! ## SA5: randomized range finder from secure sums -/

variable {ι m n s : Type*}

/-- pass 1: the sum of the per-client sketches `π_k G_k Ω` is the sketch of the pooled gradient -/
theorem rf_range [Fintype n] (S : Finset ι) (π : ι → ℝ) (G : ι → Matrix m n ℝ) (Ω : Matrix n s ℝ) :
    ∑ k ∈ S, π k • (G k * Ω) = (∑ k ∈ S, π k • G k) * Ω := by
  rw [Matrix.sum_mul]
  simp [Matrix.smul_mul]

/-- power pass: `Σ π_k G_kᵀ Q = (Σ π_k G_k)ᵀ Q` -/
theorem rf_power [Fintype m] (S : Finset ι) (π : ι → ℝ) (G : ι → Matrix m n ℝ) (Q : Matrix m s ℝ) :
    ∑ k ∈ S, π k • ((G k)ᵀ * Q) = (∑ k ∈ S, π k • G k)ᵀ * Q := by
  classical
  refine Finset.induction_on S ?_ ?_
  · simp
  · intro a S ha ih
    rw [Finset.sum_insert ha, Finset.sum_insert ha, ih, Matrix.transpose_add, Matrix.add_mul,
      Matrix.transpose_smul, Matrix.smul_mul]

/-- projection pass: `Σ π_k Qᵀ G_k = Qᵀ (Σ π_k G_k)` -/
theorem rf_project [Fintype m] (S : Finset ι) (π : ι → ℝ) (G : ι → Matrix m n ℝ) (Q : Matrix m s ℝ) :
    ∑ k ∈ S, π k • (Qᵀ * G k) = Qᵀ * (∑ k ∈ S, π k • G k) := by
  rw [Matrix.mul_sum]
  simp [Matrix.mul_smul]

/-! ## SA6: sizes on GPT-2 small (12 layers; c_attn 768×2304, attn.c_proj 768×768, mlp.c_proj 3072×768) -/

theorem sketch_full_size : 12 * (768 * 2304 + 768 * 768 + 3072 * 768) = 56623104 := by norm_num

/-- range finder with s = 16 columns and one power pass: per layer the client sends `Y` (in×s), the power pair
(out×s and in×s) and `QᵀG` (s×out); in-dimensions 768+768+3072 = 4608, out-dimensions 2304+768+768 = 3840 -/
theorem rf_size : 12 * ((2 * (768 + 768 + 3072) + 2 * (2304 + 768 + 768)) * 16) = 3244032 := by norm_num

theorem rf_ratio : 17 * 3244032 < 56623104 ∧ 56623104 < 18 * 3244032 := by norm_num

/-! ## SA7: a secure sum over one reporter -/

theorem single_reporter {E : Type*} [AddCommMonoid E] (k : ι) (u : ι → E) : ∑ i ∈ ({k} : Finset ι), u i = u k := by
  simp

end Audit.D10SecureClip
