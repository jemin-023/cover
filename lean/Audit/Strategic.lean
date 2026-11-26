import Audit.DataQuantity
import Mathlib.Algebra.Order.BigOperators.Ring.Finset
import Mathlib.Algebra.BigOperators.Field
import Mathlib.Tactic.LinearCombination
import Mathlib.Tactic.FieldSimp
import Mathlib.Tactic.Positivity
import Mathlib.Tactic.Linarith

/-!
# `02_math/12_strategic_clients.md` (clients that game the weights): Lean transcription of the algebraic core

Claims covered (doc numbering):
* S0  fixed point of the mean field under persistent per-client report biases (`fp_shift`);
* S0a/S7 displacement bound for one client with a clipped report and a clipped memory shift
  (`clip_displacement`, `clip_displacement_cover`);
* S1  DC effective weight lies between the tilt and the constitution (`dc_eff_between`, `dc_eff_exact`);
* S2  DQ capture by two self-reports: clamp of the plug-in τ̂² (`capture_threshold`) and the inverse-variance
  weight of a near-zero claimed variance (`dq_capture`);
* S3  report-monotone weights are never truthful (`report_gain_strict`);
* S4  DQ defences: τ̂²-floor ceiling (`dq_floor_ceiling`), cap (`cap_gain`), the spread decomposition behind the
  robust τ̂² (`spread_decomp`, `spread_lower`);
* S5  step/norm channel: `φ_a(x) ≤ 1` (`phi_le_one`), the step weight maximum (`step_weight_max`), unbounded
  capture by a report multiplier or report rate without a clip (`scale_capture`), HT rate-proofness
  (`ht_rate_proof`), Sybil share (`sybil_share`);
* S6  z-lie through the DC gauge (`zlie_self_cancel`), memory converges to the lie and its persistence
  (`memory_lie_fixed`, `ewma_residual`);
* S8  exaggeration (consistent fake optimum) effective weight (`exaggeration_weight`);
* S9  gate deterrence (`gate_deterrence`).

Not formalised: the stochastic-approximation step from the noisy recursion to its mean field (as in `08` T1,
`11` B1), the expectation of τ̂², the unidentifiability of `n_k` (a statement about laws), all detection powers
(numeric, `swarm/strategic`). Each theorem lists the hypotheses it adds beyond the doc.
-/

open Finset

namespace Audit.Strategic

/-! ## S0: fixed point under persistent report biases -/

/-- Doc S0: with mean weights `m k > 0` (`= ν_k φ̄_k`), curvature `h ≠ 0` and persistent biases `β k`, the zero of
`Σ_k m_k (h (x − θ_k) + β_k)` is `x = (h Σ m θ − Σ m β)/(h Σ m)`, i.e. `Σ mθ/Σ m − Σ mβ/(h Σ m)`.
Added: `s` nonempty. -/
theorem fp_shift {ι : Type*} (s : Finset ι) (hs : s.Nonempty) (m θ β : ι → ℝ) (hm : ∀ k ∈ s, 0 < m k)
    {h : ℝ} (hh : h ≠ 0) (x : ℝ) :
    (∑ k ∈ s, m k * (h * (x - θ k) + β k) = 0) ↔
      x = (h * ∑ k ∈ s, m k * θ k - ∑ k ∈ s, m k * β k) / (h * ∑ k ∈ s, m k) := by
  have hM : 0 < ∑ k ∈ s, m k := sum_pos hm hs
  have e : ∑ k ∈ s, m k * (h * (x - θ k) + β k)
      = h * x * ∑ k ∈ s, m k - h * ∑ k ∈ s, m k * θ k + ∑ k ∈ s, m k * β k := by
    rw [mul_sum, mul_sum, ← sum_sub_distrib, ← sum_add_distrib]
    exact sum_congr rfl fun k _ => by ring
  rw [e, eq_div_iff (mul_ne_zero hh hM.ne')]
  constructor <;> intro H <;> linear_combination H

/-- Doc S0a / S7: honest clients `j ∈ s` (mean weights `m j > 0`, total `M`) all carry the same memory-induced
shift `β` (`= λ π_a b_a`, the poisoned gauge term), and the attacker adds a report `y` with mean weight `ν ≥ 0`.
If `|β| ≤ B` and `|y| ≤ C`, the fixed point moves from the honest point `x₀ = Σ mθ / M` by at most
`B/h + ν C/(h M)`.  Added: `s` nonempty, `h > 0`. -/
theorem clip_displacement {ι : Type*} (s : Finset ι) (hs : s.Nonempty) (m θ : ι → ℝ)
    (hm : ∀ k ∈ s, 0 < m k) {h ν y β B C x : ℝ} (hh : 0 < h) (hν : 0 ≤ ν)
    (hy : |y| ≤ C) (hβ : |β| ≤ B)
    (H : ∑ k ∈ s, m k * (h * (x - θ k) + β) + ν * y = 0) :
    |x - (∑ k ∈ s, m k * θ k) / ∑ k ∈ s, m k| ≤ B / h + ν * C / (h * ∑ k ∈ s, m k) := by
  have hM : 0 < ∑ k ∈ s, m k := sum_pos hm hs
  have e : ∑ k ∈ s, m k * (h * (x - θ k) + β)
      = h * x * ∑ k ∈ s, m k - h * ∑ k ∈ s, m k * θ k + β * ∑ k ∈ s, m k := by
    rw [mul_sum, mul_sum, mul_sum, ← sum_sub_distrib, ← sum_add_distrib]
    exact sum_congr rfl fun k _ => by ring
  rw [e] at H
  have hS : ∑ k ∈ s, m k * θ k = (∑ k ∈ s, m k) * ((∑ k ∈ s, m k * θ k) / ∑ k ∈ s, m k) := by
    field_simp
  have key : h * (∑ k ∈ s, m k) * (x - (∑ k ∈ s, m k * θ k) / ∑ k ∈ s, m k)
      = -((∑ k ∈ s, m k) * β) - ν * y := by
    linear_combination H + h * hS
  have hhM : 0 < h * ∑ k ∈ s, m k := mul_pos hh hM
  rw [show B / h + ν * C / (h * ∑ k ∈ s, m k) = ((∑ k ∈ s, m k) * B + ν * C) / (h * ∑ k ∈ s, m k) by
    field_simp]
  rw [le_div_iff₀ hhM]
  calc |x - (∑ k ∈ s, m k * θ k) / ∑ k ∈ s, m k| * (h * ∑ k ∈ s, m k)
      = |h * (∑ k ∈ s, m k) * (x - (∑ k ∈ s, m k * θ k) / ∑ k ∈ s, m k)| := by
        rw [abs_mul (h * _), abs_of_pos hhM]; ring
    _ = |-((∑ k ∈ s, m k) * β + ν * y)| := by rw [key]; ring_nf
    _ ≤ |(∑ k ∈ s, m k) * β| + |ν * y| := by rw [abs_neg]; exact abs_add_le _ _
    _ ≤ (∑ k ∈ s, m k) * B + ν * C := by
        rw [abs_mul, abs_mul, abs_of_pos hM, abs_of_nonneg hν]
        exact add_le_add (mul_le_mul_of_nonneg_left hβ hM.le) (mul_le_mul_of_nonneg_left hy hν)

/-- Doc S0a, COVER case (no memory, `β = 0`): a client whose report is clipped to `|y| ≤ C` moves COVER's fixed
point by at most `ν C/(h M₋ₐ)`.  Added: as `clip_displacement`. -/
theorem clip_displacement_cover {ι : Type*} (s : Finset ι) (hs : s.Nonempty) (m θ : ι → ℝ)
    (hm : ∀ k ∈ s, 0 < m k) {h ν y C x : ℝ} (hh : 0 < h) (hν : 0 ≤ ν) (hy : |y| ≤ C)
    (H : ∑ k ∈ s, m k * (h * (x - θ k)) + ν * y = 0) :
    |x - (∑ k ∈ s, m k * θ k) / ∑ k ∈ s, m k| ≤ ν * C / (h * ∑ k ∈ s, m k) := by
  have H' : ∑ k ∈ s, m k * (h * (x - θ k) + 0) + ν * y = 0 := by simpa using H
  have := clip_displacement s hs m θ hm (B := 0) hh hν hy (by simp) H'
  simpa using this

/-! ## S1: under DC the effective weight is between the tilt and the constitution -/

/-- Doc S1 (with `10` DQ1e): the effective weight `(1 − λ) ν̃ + λ π` lies between `ν̃` and `π` for `λ ∈ [0, 1]`.
So a manipulation of any weight channel (participation, steps, norm, report rate, self-reported s²) can at most
restore COVER's tilt. -/
theorem dc_eff_between {ν π l : ℝ} (hl0 : 0 ≤ l) (hl1 : l ≤ 1) :
    min ν π ≤ (1 - l) * ν + l * π ∧ (1 - l) * ν + l * π ≤ max ν π := by
  constructor
  · nlinarith [mul_le_mul_of_nonneg_left (min_le_left ν π) (sub_nonneg.mpr hl1),
      mul_le_mul_of_nonneg_left (min_le_right ν π) hl0]
  · nlinarith [mul_le_mul_of_nonneg_left (le_max_left ν π) (sub_nonneg.mpr hl1),
      mul_le_mul_of_nonneg_left (le_max_right ν π) hl0]

/-- Doc S1: at exact correction (`λ = 1`) the effective weight is the constitution, whatever `ν̃`. -/
theorem dc_eff_exact (ν π : ℝ) : (1 - 1) * ν + 1 * π = π := by ring

/-! ## S2: DQ capture by two self-reports -/

/-- Doc S2, step 1: the plug-in `τ̂² = max(0, (Q − N)/D)` is clamped to 0 once the attacker's reported memory
noise satisfies `p_a(1 − p_a) V_a ≥ Q`.  `N = rest + p_a(1−p_a)V_a`.  Added: `0 < D`, `rest ≥ 0`. -/
theorem capture_threshold {Q rest pa Va D : ℝ} (hD : 0 < D) (hrest : 0 ≤ rest)
    (hV : Q ≤ pa * (1 - pa) * Va) : max 0 ((Q - (rest + pa * (1 - pa) * Va)) / D) = 0 := by
  apply max_eq_left
  apply div_nonpos_of_nonpos_of_nonneg _ hD.le
  linarith

/-- Doc S2, step 2: with `τ̂² = 0` the DQ weights are inverse-variance (`DataQuantity.wstar_zero`). A claimed
variance `ε > 0` against the others' total precision `W ≥ 0` gives the weight `1/(1 + εW) ≥ 1 − εW`. -/
theorem dq_capture {ε W : ℝ} (hε : 0 < ε) (hW : 0 ≤ W) :
    (1 / ε) / (1 / ε + W) = 1 / (1 + ε * W) ∧ 1 - ε * W ≤ 1 / (1 + ε * W) := by
  have h1 : 0 < 1 + ε * W := by positivity
  constructor
  · field_simp <;> ring
  · rw [le_div_iff₀ h1]
    nlinarith [mul_nonneg hε.le hW, sq_nonneg (ε * W)]

/-! ## S3: report-monotone weights are never truthful -/

/-- Doc S3: if the weight is strictly decreasing in the reported variance and the pull per unit weight `d` is
positive, any report below the truth gives strictly more pull. (`DataQuantity.dq_mono`: DQ is decreasing in v.) -/
theorem report_gain_strict {w : ℝ → ℝ} (hw : StrictAnti w) {d r r0 : ℝ} (hd : 0 < d) (hr : r < r0) :
    w r0 * d < w r * d :=
  mul_lt_mul_of_pos_right (hw hr) hd

/-! ## S4: DQ defences -/

/-- Doc S4(b): with a floor `τ̂² ≥ τ_f > 0` the DQ weight of client `a` exceeds its constitution by at most
`Σ_{j≠a} π_j v_j / τ_f`, whatever variance `v_a ≥ 0` it claims.  Uses `DataQuantity.dq_ceiling_simple` and
`DataQuantity.ceiling_mul_tau_le`.  Added: `Σπ = 1`, `π ≥ 0`, `v ≥ 0`. -/
theorem dq_floor_ceiling {ι : Type*} [Fintype ι] [DecidableEq ι] [Nonempty ι] {π v : ι → ℝ} {t tf : ℝ}
    (hπ0 : ∀ k, 0 ≤ π k) (hπ1 : ∑ k, π k = 1) (hv : ∀ k, 0 ≤ v k) (htf : 0 < tf) (ht : tf ≤ t) (a : ι) :
    DataQuantity.wstar π v t a - π a ≤ (∑ j ∈ univ.erase a, π j * v j) / tf := by
  have ht0 : 0 < t := lt_of_lt_of_le htf ht
  have h1 := DataQuantity.dq_ceiling_simple hπ0 hπ1 hv ht0 a
  have h2 := DataQuantity.ceiling_mul_tau_le (univ.erase a) hπ0 hv ht0
  have hA : 0 ≤ ∑ j ∈ univ.erase a, π j * v j := sum_nonneg fun j _ => mul_nonneg (hπ0 j) (hv j)
  have hc : (∑ j ∈ univ.erase a, π j * (1 - Chorus.lam v t j)) * t
      = t * ∑ j ∈ univ.erase a, π j * (1 - Chorus.lam v t j) := mul_comm _ _
  have h3 : ∑ j ∈ univ.erase a, π j * (1 - Chorus.lam v t j) ≤ (∑ j ∈ univ.erase a, π j * v j) / t := by
    rw [le_div_iff₀ ht0]; linarith
  have h4 : (∑ j ∈ univ.erase a, π j * v j) / t ≤ (∑ j ∈ univ.erase a, π j * v j) / tf :=
    div_le_div_of_nonneg_left hA htf ht
  linarith

/-- Doc S4(a): under the cap `w_a ≤ c π_a` the attacker's extra pull `(w_a − π_a)|d|` is at most `(c − 1) π_a |d|`. -/
theorem cap_gain {wa pa c d : ℝ} (hcap : wa ≤ c * pa) : (wa - pa) * |d| ≤ (c - 1) * pa * |d| := by
  nlinarith [mul_nonneg (sub_nonneg.mpr hcap) (abs_nonneg d)]

/-- Doc S4(c), spread decomposition: with weights `p` summing to 1, `P = 1 − p_a > 0` and the others' weighted mean
`m = Σ_{j≠a} p_j δ_j / P`, the weighted spread splits as the others' spread plus `p_a P (δ_a − m)²`. -/
theorem spread_decomp {ι : Type*} [Fintype ι] [DecidableEq ι] (p δ : ι → ℝ) (a : ι) (hp : ∑ k, p k = 1)
    (hP : 1 - p a ≠ 0) :
    ∑ k, p k * (δ k - ∑ j, p j * δ j) ^ 2
      = ∑ j ∈ univ.erase a, p j * (δ j - (∑ i ∈ univ.erase a, p i * δ i) / (1 - p a)) ^ 2
        + p a * (1 - p a) * (δ a - (∑ i ∈ univ.erase a, p i * δ i) / (1 - p a)) ^ 2 := by
  obtain ⟨A, hA⟩ : ∃ A, ∑ i ∈ univ.erase a, p i * δ i = A := ⟨_, rfl⟩
  have hS0 : ∑ i ∈ univ.erase a, p i = 1 - p a := by
    have := add_sum_erase univ p (mem_univ a); linarith
  have hmean : ∑ j, p j * δ j = p a * δ a + A := by
    rw [← hA]; exact (add_sum_erase univ (fun j => p j * δ j) (mem_univ a)).symm
  rw [hmean, hA, ← add_sum_erase univ _ (mem_univ a)]
  beta_reduce
  have key : ∀ j, p j * (δ j - (p a * δ a + A)) ^ 2
      = p j * (δ j - A / (1 - p a)) ^ 2 + p j * δ j * (2 * (A / (1 - p a) - (p a * δ a + A)))
        + p j * ((p a * δ a + A) ^ 2 - (A / (1 - p a)) ^ 2) := fun j => by ring
  rw [sum_congr rfl (fun j _ => key j), sum_add_distrib, sum_add_distrib, ← sum_mul, ← sum_mul, hA, hS0]
  obtain ⟨Q, hQ⟩ : ∃ Q, ∑ j ∈ univ.erase a, p j * (δ j - A / (1 - p a)) ^ 2 = Q := ⟨_, rfl⟩
  rw [hQ]
  field_simp
  ring

/-- Doc S4(c): the attacker cannot push the weighted spread below the honest clients' own spread (weighted by
`p_j`), whatever offset it makes the memory hold. -/
theorem spread_lower {ι : Type*} [Fintype ι] [DecidableEq ι] (p δ : ι → ℝ) (a : ι) (hp : ∑ k, p k = 1)
    (hpa0 : 0 ≤ p a) (hpa1 : p a < 1) :
    ∑ j ∈ univ.erase a, p j * (δ j - (∑ i ∈ univ.erase a, p i * δ i) / (1 - p a)) ^ 2
      ≤ ∑ k, p k * (δ k - ∑ j, p j * δ j) ^ 2 := by
  rw [spread_decomp p δ a hp (by linarith)]
  have : 0 ≤ p a * (1 - p a) * (δ a - (∑ i ∈ univ.erase a, p i * δ i) / (1 - p a)) ^ 2 :=
    mul_nonneg (mul_nonneg hpa0 (by linarith)) (sq_nonneg _)
  linarith

/-! ## S5: steps, norm, rate, Sybils -/

/-- Doc S5: the step filter `φ_n(x) = (1 − (1 − x)^n)/(n x)` is at most 1 for `0 < x ≤ 2`, `n ≥ 1`
(Bernoulli). So extra local steps never raise COVER's weight; one step maximises it. -/
theorem phi_le_one {x : ℝ} (hx0 : 0 < x) (hx2 : x ≤ 2) {n : ℕ} (hn : 1 ≤ n) :
    (1 - (1 - x) ^ n) / (n * x) ≤ 1 := by
  have hb := one_add_mul_le_pow (a := -x) (by linarith) n
  have hnx : 0 < (n : ℝ) * x := mul_pos (by exact_mod_cast hn) hx0
  rw [div_le_one hnx]
  have e1 : (1 + -x) ^ n = (1 - x) ^ n := by ring
  have e2 : (n : ℝ) * -x = -((n : ℝ) * x) := by ring
  rw [e1, e2] at hb
  linarith

/-- Doc S5: the attacker's COVER weight `νφ/(νφ + M)` is increasing in its step filter `φ ∈ (0, 1]`, so its
maximum over step choices is `ν/(ν + M)` (one local step). -/
theorem step_weight_max {ν M φ : ℝ} (hν : 0 < ν) (hM : 0 < M) (hφ0 : 0 < φ) (hφ1 : φ ≤ 1) :
    ν * φ / (ν * φ + M) ≤ ν / (ν + M) := by
  rw [div_le_div_iff₀ (by positivity) (by positivity)]
  nlinarith [mul_nonneg (mul_pos hν hM).le (sub_nonneg.mpr hφ1)]

/-- Doc S5: a report multiplier (norm inflation, under-claimed steps) or a report-rate multiplier `c` gives the
weight `cA/(cA + M) ≥ 1 − M/(cA)`, which tends to 1: unbounded capture without a clip. -/
theorem scale_capture {A M c : ℝ} (hA : 0 < A) (hM : 0 < M) (hc : 0 < c) :
    1 - M / (c * A) ≤ c * A / (c * A + M) := by
  have hcA : 0 < c * A := mul_pos hc hA
  have e : c * A / (c * A + M) = 1 - M / (c * A + M) := by field_simp <;> ring
  have hle : M / (c * A + M) ≤ M / (c * A) := div_le_div_of_nonneg_left hM.le hcA (by linarith)
  rw [e]; linarith

/-- Doc S5 (with `11` B2): Horvitz–Thompson weights `π_k / r̂_k` with the server-counted rate `r̂_k = r_k` make the
report rate cancel: the effective weight numerator is `π_k φ_k` for every `r_k > 0`. -/
theorem ht_rate_proof {π r φ : ℝ} (hr : r ≠ 0) : (π / r) * r * φ = π * φ := by
  rw [div_mul_cancel₀ π hr]

/-- Doc S5: `m` Sybil identities among `K − 1` honest clients under a uniform constitution hold the share
`m/(K − 1 + m) = 1 − (K − 1)/(K − 1 + m)`. -/
theorem sybil_share {K m : ℝ} (h : 0 < K - 1 + m) : m / (K - 1 + m) = 1 - (K - 1) / (K - 1 + m) := by
  field_simp; ring

/-! ## S6: memory poisoning through the first-step gradient -/

/-- Doc S6: a z-lie `b` stored in the attacker's offset shifts every honest corrected gradient by `λ π_a b` and the
attacker's own (if it applies it) by `−λ(1 − π_a) b`.  The net fixed-point bias `Σ ν̃_k β_k` is `λ b (π_a − ν̃_a)`:
zero when the attacker's tilt weight equals its constitution.  Added: `Σν̃ = 1`. -/
theorem zlie_self_cancel {ι : Type*} [Fintype ι] [DecidableEq ι] (ν : ι → ℝ) (hν : ∑ k, ν k = 1) (a : ι)
    (l pa b : ℝ) :
    ∑ k, ν k * (if k = a then -(l * (1 - pa) * b) else l * pa * b) = l * b * (pa - ν a) := by
  rw [← add_sum_erase univ _ (mem_univ a)]
  beta_reduce
  rw [if_pos rfl]
  have e : ∑ k ∈ univ.erase a, ν k * (if k = a then -(l * (1 - pa) * b) else l * pa * b)
      = ∑ k ∈ univ.erase a, ν k * (l * pa * b) :=
    sum_congr rfl fun k hk => by rw [if_neg (ne_of_mem_erase hk)]
  rw [e, ← sum_mul]
  have hs : ∑ k ∈ univ.erase a, ν k = 1 - ν a := by
    have := add_sum_erase univ ν (mem_univ a); linarith
  rw [hs]; ring

/-- Doc S6: the memory update `δ̂ ← δ̂ + γ(e − δ̂)` with a persistent lie `e = δ + b` has the unique fixed point
`δ + b` for any gain `γ ≠ 0`: the memory records the lie in full, whatever its speed. -/
theorem memory_lie_fixed {γ d δ b : ℝ} (hγ : γ ≠ 0) : d + γ * ((δ + b) - d) = d ↔ d = δ + b := by
  constructor
  · intro H
    have : γ * ((δ + b) - d) = 0 := by linarith
    rcases mul_eq_zero.mp this with h | h
    · exact absurd h hγ
    · linarith
  · intro H; rw [H]; ring

/-- Doc S6 (persistence): after the lie stops, the residual obeys `r_{n+1} = (1 − γ) r_n`, so `r_n = (1 − γ)^n r_0`. -/
theorem ewma_residual {γ : ℝ} (r : ℕ → ℝ) (hr : ∀ n, r (n + 1) = (1 - γ) * r n) (n : ℕ) :
    r n = (1 - γ) ^ n * r 0 := by
  induction n with
  | zero => simp
  | succ n ih => rw [hr, ih, pow_succ]; ring

/-! ## S8: exaggeration (a consistent fake optimum) -/

/-- Doc S8: under exact DC (π target), a client that trains toward `θ_a + κ(θ_a − x)` has the effective weight
`ω = π_a(1 + κ)/(1 + κπ_a)`: the fixed point `x = R + π_a(θ_a + κ(θ_a − x))` with `R = (1 − π_a) θ̄` is
`(1 − ω) θ̄ + ω θ_a`.  Added: `1 + κπ_a ≠ 0`. -/
theorem exaggeration_weight {pa κ θa θbar x : ℝ} (hd : 1 + κ * pa ≠ 0)
    (H : x = (1 - pa) * θbar + pa * (θa + κ * (θa - x))) :
    x = (1 - pa * (1 + κ) / (1 + κ * pa)) * θbar + pa * (1 + κ) / (1 + κ * pa) * θa := by
  have hx : x = ((1 - pa) * θbar + pa * (1 + κ) * θa) / (1 + κ * pa) := by
    rw [eq_div_iff hd]; linear_combination H
  have hd' : 1 + pa * κ ≠ 0 := by rwa [mul_comm]
  rw [hx]
  field_simp
  ring

/-- Doc S8 (static form): training toward the fixed fake optimum `θ_a + κ(θ_a − θ̄)` (θ̄ = the others' mean) gives,
under exact DC, the fixed point `(1 − π_a(1+κ)) θ̄ + π_a(1+κ) θ_a`, i.e. `ω_a = π_a(1 + κ)`. -/
theorem exaggeration_static (pa κ θa θbar : ℝ) :
    (1 - pa) * θbar + pa * (θa + κ * (θa - θbar)) = (1 - pa * (1 + κ)) * θbar + pa * (1 + κ) * θa := by ring

/-! ## S9: gate deterrence -/

/-- Doc S9: if a lie is detected (and the liar excluded, weight 0) with probability `q`, the liar's expected weight
`(1 − q) ω` is at most its honest weight `π` as soon as `q ≥ 1 − π/ω`.  Added: `ω > 0`. -/
theorem gate_deterrence {ω π q : ℝ} (hω : 0 < ω) (hq : 1 - π / ω ≤ q) : (1 - q) * ω ≤ π := by
  have : (1 - q) ≤ π / ω := by linarith
  calc (1 - q) * ω ≤ π / ω * ω := mul_le_mul_of_nonneg_right this hω.le
    _ = π := by field_simp

end Audit.Strategic
