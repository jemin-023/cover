# 04 — Guarantees

> **Audit errata (2026-10-25; `AUDIT (2)/AUDIT/01_math_ledger.md`, IDs A04-*).** Scoped statements that replace the
> stronger wording below (CHORUS is a negative result; this note is a record). Taken from the audit's ledger and checked
> against the derivations here.
> - **Thm 1.** The ceiling is conditional on a fixed positive τ² and the other inputs. Recovering π requires every
>   v_k/τ² → 0 and every target client represented; learning-rate decay alone does not guarantee it.
> - **Thm 2.** The Gaussian posterior mean is MMSE. With moments only, ω is optimal among fixed linear unbiased rules,
>   with excess risk (a − ω)ᵀ(τ²I + diag v)(a − ω).
> - **Thm 3(c).** The mismatch bound vanishes if every target client is represented and max_k v_k/τ² → 0; v_k → 0 alone
>   does not suffice without controlling τ² and implementation floors.
> - **Thm 4.** The perturbation bound applies when one variance and its measurement change with the other inputs fixed
>   and τ² > 0. Stationarity alone does not make report noise vanish.
> - **Thm 5.** A conditional convergence sketch for predictable coefficients with explicitly bounded bias, variance
>   and drift. These conditions are not proved for the implemented plug-in memory estimator, so no convergence theorem
>   for that implementation is claimed.
> - **Prop 6.** The normalised innovation has expectation 1 under independent unbiased errors and calibrated variances.
>   Departures from 1 diagnose model mismatch, not a specific cause such as dishonesty.
> - **Prop 7.** The memoryless estimator can be computed from secure sums (reporter counts and precision moments
>   included). That is not a secure-aggregation implementation of the full per-client-memory algorithm.

Notation from `01_setup.md`; aggregation rule from `03_chorus.md` (Thm 3.1). Statements marked
**[verified]** have a numerical check in `code/check_identities.py`. **[sketch]** marks a proof that
follows standard arguments but has not been written out line by line.

---

## Theorem 1 (influence ceiling and contribution floor) — answers R4 and R2
For every block and every client k ∈ J:

```
π_k λ_k   ≤   ω_k   ≤   ω_k^max := π_k + Λ₋ₖ / (1 + τ² W₋ₖ),
```

and ω_k is non-increasing in client k's reported variance v_k.

*Proof.* From Cor. 3.3, `ω_k = (π_k(1 + τ²W₋ₖ) + Λ₋ₖ) · w_k/(w_k + W₋ₖ)`, where only the last factor depends
on v_k. That factor increases as v_k ↓ 0 and tends to `(1/τ²)/(1/τ² + W₋ₖ) = 1/(1 + τ²W₋ₖ)`. The lower bound
is the first term of `ω_k = π_kλ_k + Λw_k/W` (the second is ≥ 0). ∎ **[verified: [4], [7]]**

**Consequences.**
1. **Data size cannot buy influence beyond the ceiling.** More data or more steps lowers v_k, so ω_k rises
   at most to ω_k^max < 1. Under FedAvg, `w̃_k → 1` as n_k → ∞ (Thm 2 in `02`).
   Example: K = 5, π uniform, the other four fresh with `v_j = τ²` ⇒ `ω_k^max = 0.2 + 0.4/3 = 0.333`.
2. **Lying is useless beyond the ceiling.** Reporting σ² = 0 is the same as v_k → 0, so it is still capped.
3. **The ceiling is auditable:** the server can log `ω_k` and `ω_k^max` per block per round.
4. **Contribution floor (R2).** A weak client keeps at least `π_kλ_k` of the vote. With memory its v_k
   shrinks as it accumulates evidence, so `λ_k → 1` and its weight → π_k. Being weak delays a client's
   influence; it does not remove it.
5. **Limitation: early permanent departure.** For a client that never reports again, `v_k` grows with
   `κ‖θ − θ̃_k‖²` and the floor decays to 0. How fast is set by the memory order (κ = q for first order,
   κ = r for curvature-corrected memory); see `06_early_departure.md`, Prop. 6.3 (protected radius).

## Theorem 2 (optimality) — the weights are not ad hoc
(a) Under A4 with Gaussian errors, `ĝ_π = E[g_π|y]` minimises `E‖ĝ − g_π‖²` over **all** estimators.
(b) Without Gaussianity, ω minimises the second-moment risk `R(a) = τ²‖a − π‖² + Σ a_k² v_k` over linear rules
    with Σa = 1 (BLUP). **[verified: [8]]**
(c) **Exact excess risk of any other rule:** for every a with Σa = 1,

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
(c) If every client covering a block keeps reporting (bounded staleness), the noise-transmission factor
    `c_t → 0` and drift `d_k(t) → 0` (both hold as the step size → 0), then `v^eff_k → 0`, so `Λ → 0` on fully covered
    blocks and **ω_t → π**. The algorithm targets F_π itself, not a surrogate.

*Proof.* (a) `ω_k − π_k = −π_k(1−λ_k) + Λw_k/W`; summing absolute values over k gives
`≤ Σπ_k(1−λ_k) + Λ ≤ 2Λ`, since `1 − λ_k = v_k/(τ²+v_k)`. (b) `Σ_k(ω_k−π_k) = 0` lets us centre at ∇F_π;
then Hölder. The χ² bound uses `Σ x_k²/π_k ≤ (Σ|x_k|)²/π_min`. (c) `Λ` is continuous in v and vanishes at
v = 0 (absent mass excluded on fully covered blocks). ∎ **[(a) verified: [12], worst ratio 0.84 ≤ 1]**

If τ² → 0 instead (homogeneous clients), λ → 0 but then `∇F_k ≡ ∇F_π`, so misweighting costs nothing
(the bound in (b) is a product of the two small quantities).

## Theorem 4 (stability under dropout) — answers R3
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

**Reading.** Both terms are driven by **staleness** (the innovation `y_j − m_j` and the drift `d_j`), not by
heterogeneity. As the model slows down they vanish. FedAvg's change is
`(p_j/P_S)‖Δ_j − Agg(S∖j)‖ ≈ ητ(p_j/P_S)‖∇F_j − ∇F_{S∖j}‖` (`02` Prop. 4). That is driven by heterogeneity
and **does not vanish at a stationary point**. Empirically: jitter 0.059 vs MIFA 0.258 (toy), 0.012 vs 0.26–0.37 (small net).

## Theorem 5 (convergence, non-convex) **[sketch]** — answers R5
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

**What the floor says about each method** (same theorem, different ω):

| method | χ̄²(ω‖π) in the floor | vanishes? |
|---|---|---|
| FedAvg-n (example of `02` Cor. 2a) | 3.52 (fixed) | **no** |
| FedNova-π | from participation bias (renormalisation over present) | **no** |
| MIFA-π | ≈ 0, but s̄ (equal-weight stale replay) and V̄ (noisy weak updates at full weight) are large | partially |
| **CHORUS** | `≤ 4Λ̄²/π_min`, Λ → 0 under Thm 3(c); V̄ minimised jointly with bias (Thm 2) | **yes** |

## Proposition 6 (misreport detection)
Under the model, the normalised innovation squared
`NIS_k = ‖y_k − m_k‖² / (D(σ_k² + P^raw_k + d_k))` has mean ≈ 1. A running mean far above 1 flags a client
that under-reports its variance (or an unmodelled drift). Together with Thm 1 (2), this gives a cheap
consistency check with no extra communication.

## Proposition 7 (secure aggregation)
The **memoryless** variant needs only sums: with lagged `(τ², c)`, each client computes its own
`λ_k, w_k` and the server needs `Σπ_kλ_ky_k`, `Σπ_kλ_k`, `Σw_ky_k`, `Σw_k` and, for DerSimonian–Laird,
`Σu_k‖y_k‖²`, `Σu_ky_k`, `Σu_k`, `Σu_k²`. All are secure-aggregation compatible. The **memory** variant keeps
per-client state at the server and is *not* SecAgg-compatible as stated (open problem).

---

## Requirement → guarantee map

| PS requirement | Guarantee | Evidence |
|---|---|---|
| R2 weak devices contribute meaningfully | Thm 1 floor `ω_k ≥ π_kλ_k`, λ_k → 1 with memory | toy fitted weights ≈ 0.20 for weak clients; small-net worst client best among federated methods |
| R3 stable under dropout | Thm 4 (staleness-driven, not heterogeneity-driven) | outage shock 0.82 vs 3.38 (toy); jitter 0.012 vs 0.26–0.37 (small net) |
| R4 no quiet dominance | Thm 1 ceiling; `02` Thm 2 shows FedAvg has none | FedAvg fitted 0.82 vs CHORUS 0.19–0.21 (target 0.20) |
| R5 converges | Thm 5 with a vanishing floor (Thm 3) | toy: distance to target 0.27 vs FedAvg 5.09 |
