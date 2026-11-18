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

## Proof of R4.2 (revision r1: exact worst case; the r0 upper bound was loose — referee defect 1)
Write A(y_k) = w_kφ(‖y_k‖)u_k + V(μ), V(μ) := Σ_{j≠k}w_j min(n_j, cμ)u_j, μ = med(‖y_k‖) ∈ [M_lo, M_hi], u unit directions.
Let Ψ(μ) := Σ_{j≠k}w_j min(n_j, cμ) and φ̄(μ) := sup{φ(x) : med(x) = μ}.
*Step 1 (reduction to one dimension).* For two reports with medians μ ≥ μ' (swap the reports otherwise),
‖A − A'‖ ≤ w_kφ(x) + w_kφ(x') + ‖V(μ) − V(μ')‖ and ‖V(μ) − V(μ')‖ ≤ Σ_{j≠k}w_j(min(n_j, cμ) − min(n_j, cμ')) = Ψ(μ) − Ψ(μ')
(every summand is ≥ 0 because min(n_j, ·) is nondecreasing). Hence S ≤ S^up := sup_{M_lo ≤ μ' ≤ μ ≤ M_hi}
[w_k(φ̄(μ) + φ̄(μ')) + Ψ(μ) − Ψ(μ')]. If the others' directions coincide (u_j = e), then V(μ) − V(μ') = (Ψ(μ) − Ψ(μ'))e, and
the reports y = xe, y' = −x'e with x, x' attaining φ̄(μ), φ̄(μ') give ‖A − A'‖ = the bracket: S = S^up. So S^up is the exact
worst case over the client's reports and the others' directions, given the others' norms and weights; for given
directions it is an upper bound. Only reporters with n_j > cM_lo contribute to Ψ(M_hi) − Ψ(M_lo).
*Step 2 (φ̄).* Odd n = 2q+1, c ≥ 1: by R4.0(ii), med(x) = μ ∈ (M_lo, M_hi) iff x = μ, with φ(μ) = min(μ, cμ) = μ;
med(x) = M_lo iff x ≤ M_lo, so φ̄(M_lo) = M_lo; med(x) = M_hi iff x ≥ M_hi, and φ̄(M_hi) = cM_hi (x ≥ max(M_hi, cM_hi)).
Even n = 2q, q ≥ 2, c ≥ 2: by R4.0(iii), for μ ∈ (M_lo, M_hi) the unique x is 2μ − o_(q) and φ = min(2μ − o_(q), cμ) =
2μ − o_(q) (since c ≥ 2); for μ = M_lo, x ≤ o_(q−1) and φ̄ = min(o_(q−1), cM_lo) = o_(q−1) = 2M_lo − o_(q); φ̄(M_hi) = cM_hi.
In both cases φ̄ is nondecreasing on [M_lo, M_hi].
*Step 3 (optimisation).* φ̄ and Ψ are nondecreasing, so for fixed μ' the bracket is maximal at μ = M_hi:
S^up = w_kcM_hi + Ψ(M_hi) + sup_{μ'} g(μ'), g := w_kφ̄ − Ψ. At μ' = M_hi, g = w_kcM_hi − Ψ(M_hi). On [M_lo, M_hi), φ̄ is affine
(μ' resp. 2μ' − o_(q)) and Ψ is concave (a positive combination of minima of affine functions), so g is convex there and
its supremum is at μ' = M_lo or as μ' → M_hi⁻; the latter value (w_kM_hi − Ψ(M_hi), resp. w_ko_(q+1) − Ψ(M_hi)) is
≤ w_kcM_hi − Ψ(M_hi) because c ≥ 1 resp. o_(q+1) ≤ 2M_hi ≤ cM_hi. Therefore
```
S* = max( 2w_k c M_hi ,  w_k(c M_hi + λ_lo) + Ψ(M_hi) − Ψ(M_lo) ),   λ_lo = M_lo (odd n), o_(q−1) (even n).
```
Referee example (n = 3, others (10⁻³, 1), w = 1/3, c = 2): 2w_kcM_hi = 1.333; second term 0.667 + 0.3337 − 0.0010 = 0.9997;
S* = 1.333 (= the lower bound), against the r0 bound 2.665. Brute-force check: `num/r4_exact.out` (A), 400 random configurations, agreement to 1.4e-15.
For c < 1 (odd n) or 1 ≤ c < 2 (even n) S^up is still the maximum of a piecewise-linear function of μ' over finitely many
breakpoints (μ' = M_lo, n_j/c, o_(q)/(2 − c)), but no closed form is given. n ≤ 2: R4.1 with y'_k = 0. ∎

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

## Proof of R4.5 (revision r1: exact M0 form; the r0 first-order version and the sentence about clipping withdrawn)
The fixed-point formula is E.R3 R3.1 (proved in `E.R3_proof.md` from the exact report mean of Lemma R3.0,
E[y_k | θ, a] = P_k(a)∇F_k(θ), P_k(a) = (1/a)Σ_{s<a}(I − ηH_k)^s, and the factorisation E[w_kI_kP_k(a_k)] = ρ_kP̄_k of
Lemma R3.1). With a common H = Σ_v h_v vvᵀ, P_k(a)v = p(a, h_v)v with p(a, h) = (1/a)Σ_{s<a}(1 − ηh)^s =
(1 − (1 − ηh)^a)/(aηh), so P̄_kv = p̄_k(h_v)v and the fixed point decouples along v:
v·θ° = Σ_kρ_kp̄_k(h_v)(v·θ_k)/Σ_jρ_jp̄_j(h_v) = Σ_kω_k(h_v)(v·θ_k). The table evaluates ρ (exact enumeration of the report
law) and p̄_k(h) (exact reported-step laws: stochastic rounding, crash truncation ⌊f a⌋ with f ~ U(0,1), skip at 0) in
`num/r4_exact.py` Part B. Saturation: for ηh·a ≫ 1, p(a, h) ≈ 1/(aηh), so p̄_0(h) ≈ 1/(40ηh) for the 40-step client. For
top-only, weak clients train only top blocks and are absent from R_l for lower blocks (ρ_{3,ℓ} = ρ_{4,ℓ} = 0); their
top-block factor uses H_{tt}. Nothing is claimed about the clipped mean field. ∎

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
| independence of participation/crash/steps (true in `run`) | R4.4 (product law), R4.5 (via E.R3 Lemma R3.1) |
| E.R3 B0–B4 (M0, unclipped, constant η; common H for the per-direction table) | R4.5 only |
| spherical noise, fixed cap | R4.6 only |
