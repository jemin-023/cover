# 04 — Guarantees


Notation from `01_setup.md`; aggregation rule from `03_chorus.md` (Thm 3.1). Statements marked
**[verified]** have a numerical check in `code/check_identities.py`. **[sketch]** marks a proof that
follows standard arguments but has not been written out line by line.

---

## Theorem 1 (influence ceiling and contribution floor) — answers R4 and R2
The ceiling is conditional on fixed positive tau^2 and the other inputs. Recovery of pi requires every v_k/tau^2 to vanish and every target client to be represented; it is not guaranteed by learning-rate decay alone.

For every block and every client k ∈ J:

```
π_k λ_k   ≤   ω_k   ≤   ω_k^max := π_k + Λ₋ₖ / (1 + τ² W₋ₖ),
```

and ω_k is non-increasing in client k's reported variance v_k.

*Proof.* From Cor. 3.3, `ω_k = (π_k(1 + τ²W₋ₖ) + Λ₋ₖ) · w_k/(w_k + W₋ₖ)`, where only the last factor depends
on v_k. That factor increases as v_k ↓ 0 and tends to `(1/τ²)/(1/τ² + W₋ₖ) = 1/(1 + τ²W₋ₖ)`. The lower bound
is the first term of `ω_k = π_kλ_k + Λw_k/W` (the second is ≥ 0). ∎ **[verified: [4], [7]]**

**Consequences and limits.** The ceiling is conditional on fixed other inputs and τ²>0. It can equal one (for example K=1). With K=5, uniform π and four other fresh reports with v_j=τ², it is 0.333. Misreporting one variance cannot exceed this fixed-input ceiling, but manipulating fitted hyperparameters is not covered. Every client retains the term π_kλ_k; recovering π requires representation and v_k/τ²→0. Permanent departure has no unconditional protection guarantee; see `06_early_departure.md`.

## Theorem 2 (optimality) — the weights are not ad hoc
(a) Under the independent Gaussian model with known variances and a proper conditional posterior under the flat location prior, `ĝ_π = E[g_π|y]` minimizes conditional posterior squared error over all estimators.
(b) Without Gaussianity, ω minimises the second-moment risk `R(a) = τ²‖a − π‖² + Σ a_k² v_k` over linear rules
    with Σa = 1 (BLUP). **[verified: [8]]**
(c) **Exact excess risk of any other fixed linear unbiased rule:** for every a with Σa = 1,

```
R(a) − R(ω) = (a − ω)ᵀ (τ² I + diag(v)) (a − ω).
```

*Proof of (c).* R is quadratic with Hessian `2M`, `M = τ²I + diag(v)`. KKT gives `∇R(ω) = ν𝟏`, and `a − ω ⊥ 𝟏`, so
the linear term vanishes: `R(a) = R(ω) + (a−ω)ᵀM(a−ω)`. ∎ **[verified: [11], 1e-15]**

So FedAvg (a = w̃), FedNova (a = π renormalised over the present clients) and fixed effects (a ∝ 1/v)
each pay an explicit, computable penalty. Monte Carlo ([5]): EB 0.263 < FE 0.274 < naive-π 0.312.

## Theorem 3 (objective consistency) — answers R5 qualitatively
(a) **Misweighting is at most twice the delegated mass:** `‖ω − π‖₁ ≤ 2Λ`, with
`Λ = Σ_{k∈J} π_k v_k/(τ² + v_k) + Σ_{k∉J} π_k`.
(b) Hence `‖Σ_k(ω_k − π_k)∇F_k‖ ≤ 2Λ · max_k ‖∇F_k − ∇F_π‖`, and
    `χ²(ω‖π) ≤ ‖ω − π‖₁² / min_k π_k ≤ 4Λ²/π_min`.
(c) The mismatch bound vanishes if all target clients are represented and max_k v_k/tau^2 tends to zero. No exact vanishing claim follows from v_k->0 without controlling tau^2 and implementation floors.

*Proof.* (a) For k ∈ J, `ω_k − π_k = −π_k(1−λ_k) + Λw_k/W`; summing absolute values over J gives
`≤ Σ_{k∈J}π_k(1−λ_k) + Λ·Σ_{k∈J}w_k/W = Σ_{k∈J}π_k(1−λ_k) + Λ`. For k ∉ J, ω_k = 0, so `|ω_k − π_k| = π_k`.
Adding both parts, `‖ω − π‖₁ ≤ [Σ_{k∈J}π_k(1−λ_k) + Σ_{k∉J}π_k] + Λ = 2Λ`, since `1 − λ_k = v_k/(τ²+v_k)`. (b) `Σ_k(ω_k−π_k) = 0` lets us centre at ∇F_π;
then Hölder. The χ² bound uses `Σ x_k²/π_k ≤ (Σ|x_k|)²/π_min`. (c) With no absent target mass, each v_k/(τ²+v_k) tends to zero under the ratio condition. ∎ **[(a) verified: [12], worst ratio 0.84 ≤ 1]**

If offsets vanish, misweighting costs nothing in that model because the client gradients coincide. The limit of λ still depends on v_k/τ²; τ²→0 alone does not fix it.

## Theorem 4 (stability under dropout) — answers R3
The perturbation bound applies when one variance and its measurement change while the other model inputs remain fixed and tau^2>0. Stationarity alone does not make stochastic report noise vanish.

Let client j be in J. Compare the aggregate when j reports (`ĝ^p`; memory moves from m_j to
`m'_j = m_j + K_j(y_j − m_j)`, variance `v_j^p`) with the one when it doesn't (`ĝ^a`; memory unchanged,
variance `v_j^a = P^eff_j + d_j`). All else is equal. Then

```
‖ĝ^p − ĝ^a‖ ≤ ω_j^p K_j ‖y_j − m_j‖  +  (ω_j^a |v_j^a − v_j^p| / τ²) · ( Σ_{k∈J} ‖m_k − ĝ^a‖² )^{1/2}.
```

*Proof.* `ĝ^p − ĝ^a = ω^p_j(m'_j − m_j) + Σ_k(ω^p_k − ω^a_k)(m_k − ĝ^a)` (weights sum to 1 in both cases).
Apply Cauchy–Schwarz in k to the second term. For the weights: ω^p, ω^a minimise strongly convex quadratics
`R^p, R^a` on the same affine set, with modulus 2τ², differing only by `(v_j^p − v_j^a)a_j²`. The standard
perturbation bound for strongly convex minimisers gives `‖ω^p − ω^a‖₂ ≤ ‖∇R^p(ω^a) − ∇R^a(ω^a)‖/(2τ²)
= 2ω^a_j|v^p_j − v^a_j|/(2τ²)`. ∎ **[verified: [9], worst ratio 0.83 ≤ 1 over 2000 random cases]**

The innovation includes report noise as well as drift. Stationarity alone does not make either random innovation or participation jitter vanish. The recorded jitter comparisons are empirical configuration-specific results.

## Theorem 5 (convergence, non-convex) **[sketch]** — answers R5
Theorem 5 is a conditional convergence sketch for predictable coefficients and explicitly bounded bias, variance and local-drift errors. These conditions have not been proved for the implemented plug-in memory estimator, so no convergence theorem for that implementation is claimed.

Assume A1–A3. Further assume: weights ω_t are 𝓕_{t−1}-measurable (computed from variance reports and
lagged τ², a plug-in simplification); measurement noise is independent across clients given the past;
each client covering a block reports at least once every S_max rounds. The server step is
`θ_{t+1} = θ_t − γĝ_t` (γ = η τ_eff ≤ 1/(4L)). Write the total bias
`e_t = Σ_k(ω_k − π_k)∇F_k + Σ_k ω_k(δ_k + s_k)` (local-drift bias δ, memory staleness bias s), and the noise
`V_t = Σ_k ω_k² D v_k`. If `χ²(ω_t‖π)(β² − 1) ≤ 1/18` for all t, then

```
(1/T) Σ_t E‖∇F_π(θ_t)‖²  ≤  8(F_π(θ₀) − F*)/(γT) + 4LγV̄  +  18 [ χ̄² κ²  +  δ̄²  +  s̄² ],
```

with bars denoting averages over rounds. Choosing `γ ∝ 1/√T` gives `O(√(L ΔF V̄ / T)) + 18[χ̄²κ² + δ̄² + s̄²]`.

*Sketch.* Descent lemma on F_π: `E F_π(θ_{t+1}) ≤ F_π(θ_t) − γ⟨∇F_π, ∇F_π + e_t⟩ + (Lγ²/2)(‖∇F_π + e_t‖² + V_t)`.
Young's inequality and `γ ≤ 1/(4L)` give `≤ F_π(θ_t) − (γ/4)‖∇F_π‖² + (3γ/4)‖e_t‖² + (Lγ²/2)V_t`. Split
`‖e_t‖² ≤ 3‖Σ(ω−π)∇F_k‖² + 3δ̄² + 3s̄²`. Bound the first term by
`χ²(ω‖π)(κ² + (β²−1)‖∇F_π‖²)` (Cauchy–Schwarz with weights π, then A3) and absorb the ‖∇F_π‖² part using
the χ² condition. Telescope. Staleness: `‖θ_t − θ̃_k‖ ≤ S_max γ G`, so `s̄² = O(L²S_max²γ²G²)` and `δ̄ = O(ηLτG)`,
both vanishing with the step size. ∎

*Verification status of the sketch (Thm 5 part only).* **Lean-verified, as pure real arithmetic on the abstract
quantities a_t = ‖∇F_π(θ_t)‖², e_t² = ‖e_t‖², ip_t = ⟨∇F_π, e_t⟩, V_t:** (i) the Young/Cauchy–Schwarz step
[Lean: `Audit.Misc.descent_step`]; (ii) the telescoping to the averaged bound with constants 8, 4, 18, given the per-round
inequality [Lean: `Audit.Misc.averaged_bound`]; (iii) the chain is closed: the descent-lemma inequality plus
the ‖e_t‖² bound give the averaged bound [Lean: `Audit.ReviewOptim.hF_of_descent` (one round), `thm5_chain` (whole chain)].
**Assumed, not proved in Lean** [sketch]: the descent lemma itself (L-smoothness, expectation), the split
‖e_t‖² ≤ 3‖Σ(ω−π)∇F_k‖² + 3δ̄² + 3s̄², the χ²/Cauchy–Schwarz bound with A3, and the staleness/drift estimates; they enter
`thm5_chain` as hypotheses (`hraw`, `he2`).

**Terms in the conditional upper bound.** This is an upper error bound, not a lower-bound impossibility theorem. Its assumptions must be checked separately for each implementation:

| method | χ̄²(ω‖π) in the floor | vanishes? |
|---|---|---|
| FedAvg-n (example of `02` Cor. 2a, uniform π) | 3.06 with all clients present (w̃₀ = 0.90); 3.52 when the four small clients are available half the time (w̃₀ = 0.9506) | **no** |
| FedNova-π | from participation bias (renormalisation over present) | **no** |
| MIFA-π | ≈ 0, but s̄ (equal-weight stale replay) and V̄ (noisy weak updates at full weight) are large | partially |
| **CHORUS** | `≤ 4Λ̄²/π_min` if the sketch assumptions hold; Thm 2 concerns fixed model inputs | only under Thm 3(c); unproved for the implementation |

## Proposition 6 (innovation diagnostic)
The normalized innovation has expectation one under independent unbiased errors and calibrated variances. Departures from one diagnose model mismatch, not a specific cause such as client dishonesty.

`NIS_k = ‖y_k − m_k‖² / [D(σ_k² + P^raw_k + d_k)]`. Under the model the numerator has expectation equal to the denominator. Biased or correlated errors invalidate that calculation.

## Proposition 7 (secure aggregation)
The memoryless estimator can be computed from secure sums, including reporter counts and the required precision moments. This is not a secure-aggregation implementation of the full per-client memory algorithm.
The **memoryless** variant needs only sums: with lagged `(τ², c)`, each client computes its own
`λ_k, w_k` and the server needs `Σπ_kλ_ky_k`, `Σπ_kλ_k`, `Σw_ky_k`, `Σw_k` and, for DerSimonian–Laird,
`Σu_k‖y_k‖²`, `Σu_ky_k`, `Σu_k`, `Σu_k²`, and the reporter count |J|. All are secure-aggregation compatible. The **memory** variant keeps
per-client state at the server and is *not* SecAgg-compatible as stated (open problem).

---

## Requirement → guarantee map

| PS requirement | Guarantee | Evidence |
|---|---|---|
| R2 weak devices contribute meaningfully | Thm 1 floor `ω_k ≥ π_kλ_k`, λ_k → 1 only under the variance-ratio condition | toy fitted weights ≈ 0.20 for weak clients; small-net worst client best among federated methods |
| R3 stable under dropout | Thm 4 (conditional perturbation bound) | outage shock 0.82 vs 3.38 (toy); jitter 0.012 vs 0.26–0.37 (small net) |
| R4 no quiet dominance | Thm 1 ceiling; `02` Thm 2 shows FedAvg has none | FedAvg fitted 0.82 vs CHORUS 0.19–0.21 (target 0.20) |
| R5 converges | Thm 5 conditional sketch; vanishing terms require Thm 3(c) | toy: distance to target 0.27 vs FedAvg 5.09 |
