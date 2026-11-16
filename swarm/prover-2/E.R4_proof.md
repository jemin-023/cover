# Claim E.R4 — proof

Statement and symbols: `E.R4_statement.md`. Code read: `code/lm/fedlora.py` l.256–264 (`clip_reports`), l.310–328 (block
loop of `run`): per block, ks = reporters, w = PI[ks]/PI[ks].sum(), ys clipped by `clip_reports` (norm over the
3 matrices of the block, cap = CLIP_KAPPA·np.median(norms), factor min(1, cap/max(n, 1e-30))), delta =
−lr·tau_eff·Σ w_k ỹ_k, then the heavy-ball update. A zero report has factor 1 and contributes 0, so the 1e-30 guard
plays no role below.

## Lemma R4.0 (the median as a function of one argument)
Let o_(1) ≤ … ≤ o_(n−1) be fixed and med(x) the numpy median of {x, o_(1), …, o_(n−1)}, x ≥ 0.
(i) med is continuous and nondecreasing in x, and nondecreasing in every o_(i).
(ii) n = 2q+1, q ≥ 1: med(x) = clamp(x, o_(q), o_(q+1)) (= min(max(x, o_(q)), o_(q+1))).
(iii) n = 2q, q ≥ 2: med(x) = ½(v_(q) + v_(q+1)) (v the sorted list of all n values) equals ½(o_(q−1) + o_(q)) for
x ≤ o_(q−1), ½(x + o_(q)) for o_(q−1) ≤ x ≤ o_(q+1), and ½(o_(q) + o_(q+1)) for x ≥ o_(q+1).
(iv) n = 1: med(x) = x; n = 2: med(x) = ½(x + o_(1)).
*Proof.* Each order statistic v_(i) of a list is a continuous nondecreasing function of each entry (inserting a
larger value can only move each rank's value up; continuity because v_(i) = min over i-subsets of the max, a
composition of continuous maps). For (ii): if x ≤ o_(q) the q+1 smallest values are x, o_(1..q), with largest o_(q)
(when x ≤ o_(q)); if o_(q) ≤ x ≤ o_(q+1) the (q+1)-th smallest is x; if x ≥ o_(q+1) it is o_(q+1). (iii): for
x ≥ o_(q+1) the q+1 smallest entries are o_(1..q+1), so v_(q) = o_(q), v_(q+1) = o_(q+1); for x ≤ o_(q−1) the q+1
smallest are x, o_(1..q), so v_(q) = o_(q−1), v_(q+1) = o_(q). By (i), M_lo = med(0) and M_hi = lim_{x→∞} med(x) are the
inf and sup. ∎

## Proof of R4.1
The clip keeps the direction, so ‖ω_k y_k‖ = w_k φ(x) with x = n_k, φ(x) = min(x, c·med(x)).
*n ≥ 3.* φ(x) ≤ c·med(x) ≤ c·M_hi (Lemma R4.0(i)); M_hi < ∞ by (ii)/(iii) and depends on the others only. For
x ≥ x₀ := max(o_(q+1), c·M_hi) we have med(x) = M_hi (R4.0 (ii)/(iii)) and x ≥ c·M_hi, so φ(x) = c·M_hi: attained.
*n = 1.* cap = c x, φ(x) = min(1, c)·x → ∞. *n = 2.* cap = c(x + o_(1))/2, φ(x) ≥ min(1, c/2)·x → ∞. If c ≥ 2,
cap ≥ x + o_(1) ≥ max(x, o_(1)), so no report is clipped. ∎

## Proof of R4.2
Write A(y_k) = w_kφ(‖y_k‖)u_k + Σ_{j≠k} w_j min(n_j, c·μ) u_j with μ = med(‖y_k‖) ∈ [M_lo, M_hi], u = unit directions.
For two reports with medians μ, μ': ‖A − A'‖ ≤ w_k(φ + φ') + Σ_{j≠k} w_j |min(n_j, cμ) − min(n_j, cμ')|. The first term is
≤ 2w_kcM_hi (R4.1). For the second, |min(a, s) − min(a, s')| ≤ |s − s'| (min(a, ·) is 1-Lipschitz), so it is
≤ Σ_{j≠k}w_j c|μ − μ'| ≤ (1 − w_k)c(M_hi − M_lo) (Σ_j w_j = 1). Lower bound: y_k = Lu, y'_k = −Lu with L ≥ x₀; both have
median M_hi, the others' terms are identical, and A − A' = 2w_k c M_hi u. n ≤ 2: R4.1 with y'_k = 0. ∎

## Proof of R4.3
Let the m coalition norms be free, the n − m honest norms fixed. By R4.0(i) the median is nondecreasing in each
coalition norm, so its sup over the coalition is its limit when all coalition norms → ∞, which is the median of the
honest norms padded with m entries +∞. For n = 2q+1 the median is the (q+1)-th smallest; it is finite iff
q+1 ≤ n − m, i.e. m ≤ q = ⌈n/2⌉ − 1. For n = 2q it is ½(v_(q) + v_(q+1)), finite iff q + 1 ≤ n − m, i.e.
m ≤ q − 1 = ⌈n/2⌉ − 1. *Bounded case:* every coalition member's clipped norm is ≤ c·med ≤ c·M_hi^{(−C)}, so
‖Σ_C ω_jy_j‖ ≤ (Σ_C w_j)cM_hi^{(−C)}; honest terms are bounded by their own norms; A is bounded. *Unbounded case*
(m ≥ ⌈n/2⌉): give all coalition members the report L·u. Then at least ⌈n/2⌉ entries equal L; for L above every honest
norm, v_(q+1) = L, and med ≥ ½(L + 0) for even n (med = L for odd n). Each coalition member's clipped norm is
≥ min(L, cL/2) = min(1, c/2)L, all in direction u, so ‖A‖ ≥ (Σ_Cw_j)min(1, c/2)L − Σ_{honest}w_jn_j → ∞. ∎

## Proof of R4.4
Within a round, presence (AVAIL), crash (MIDDROP), crash fraction f ~ U(0,1) and the stochastic-rounding draw U are
drawn independently per client in `run` (`present`, `drop`, `frac`, `U` arrays). Client k reports iff present and not
(crashed and ⌊f·a_k⌋ = 0); P(⌊f a⌋ = 0) = P(f < 1/a) = min(1, 1/a). Step laws: strong s_k; COVER weak
a = ⌊ρ s + u⌋ with ρ = 0.703546 (client 3: P(a=3) = 0.8142, else 2; client 4: P(a=2) = 0.4071, else 1); top-only weak
a = s. This gives the report probabilities in the statement (agreeing with the addendum). Reports are independent
across clients, so P(n ≤ 2) is a finite sum over the 2^5 (or 2^3 for lower blocks under top-only) patterns,
evaluated exactly in `num/r4_check.py` Part 1. ∎

## Proof of Prop R4.5
Unclipped, the block-l update is Δ_l = −η_tτ_eff Σ_{k∈R_l} w_k y_{k,l}. Conditional on θ_t, the indicator 1{k∈R_l},
the weight w_k (a function of the pattern), and the step count are independent of client k's minibatch noise (A1),
and E[y_{k,l} | θ_t, a_k, pattern] = ∇_lF_k(θ_t) + O(η_t a_k) (A2: the report is the mean gradient along a local path of
length a_k from θ_t; in M0 it is exactly ((1/a_k)Σ_{s<a_k}(I − η_tH_k^{(tr)})^s ∇F_k(θ_t))_l, H_k^{(tr)} the trained-block
Hessian). Hence E[Δ_l | θ_t] = −η_tτ_eff Σ_k E[w_k1{k∈R_l}]∇_lF_k(θ_t) + O(η_t²) = −η_tτ_effΣ_kρ_{k,l}∇_lF_k(θ_t) + O(η_t²).
Since client 0 always reports, Σ_kρ_{k,l} = P(R_l ≠ ∅) = 1 and ρ_{·,l} is the first-order objective weight vector.
Numbers: exact enumeration, `num/r4_check.out` Part 1. Clipping multiplies each y by a factor in (0, 1]; it cannot
restore the weights lost to availability (it can only shrink terms; with Lemma R4.6 it shrinks noisy ones more). ∎

## Proof of Lemma R4.6
*Direction.* Let O be orthogonal with Oμ = μ. Then μ + Oξ = O(μ + ξ), P_C(Oy) = OP_C(y), and Oξ has the law of ξ, so
v := E P_C(μ + ξ) = E P_C(μ + Oξ) = O v. The vectors fixed by every orthogonal map fixing μ are the multiples of μ
(for D ≥ 2 take O = the reflection in the hyperplane orthogonal to any w ⊥ μ: it fixes μ and sends w ↦ −w; for D = 1
trivially). So v = γμ (μ ≠ 0).
*γ ≤ 1.* By symmetry ξ has the law of −ξ, so 2⟨v, μ⟩ = E[⟨P(u) + P(u'), μ⟩] with u = μ + ξ, u' = μ − ξ, u + u' = 2μ.
Since y − P(y) = α(y)y with α(y) = (1 − C/‖y‖)_+ ≥ 0 nondecreasing in ‖y‖, it suffices to show
α(u)⟨u, μ⟩ + α(u')⟨u', μ⟩ ≥ 0 pointwise; then ⟨P(u) + P(u'), μ⟩ ≤ ⟨u + u', μ⟩ = 2‖μ‖². If both inner products are ≥ 0,
done. Otherwise say ⟨u', μ⟩ < 0 (they cannot both be negative: they sum to 2‖μ‖² > 0). Then ⟨ξ, μ⟩ > ‖μ‖² > 0, so
‖u‖² − ‖u'‖² = 4⟨ξ, μ⟩ > 0 and α(u) ≥ α(u'); also ⟨u, μ⟩ = 2‖μ‖² − ⟨u', μ⟩ > |⟨u', μ⟩|. Hence
α(u)⟨u, μ⟩ ≥ α(u')|⟨u', μ⟩|. Strictness: on the event {‖u‖ > C, ⟨u, μ⟩ > 0} we have α(u)⟨u,μ⟩ > 0 and the pointwise sum is
> 0 in both cases (in the second case α(u)⟨u,μ⟩ > α(u)|⟨u',μ⟩| ≥ α(u')|⟨u',μ⟩|); if this event has positive probability,
γ < 1. ∎ (MC: `num/r4_check.out` Part 3; orthogonal components ≈ 0 as predicted.)

## Assumption → where used
| assumption | used in |
|---|---|
| code reading (clip_reports, run) | R4.0–R4.4 |
| A1 independence of participation/crash/steps | R4.4 (product law), R4.5 (factorisation of E[w_k1{k∈R}y]) |
| A2 first order in η | R4.5 only |
| A3 spherical noise, fixed cap | R4.6 only |
