# 02 — Why naive federated LoRA fails the PS (four "quiet" channels)

> **Audit errata (2026-10-25; `AUDIT (2)/AUDIT/01_math_ledger.md`, IDs A02-*).** Scoped statements that replace the
> stronger wording below. Taken from the audit's ledger and checked against the derivations here; the p-double-count
> was confirmed directly.
> - **Prop 1.** The error is bounded by the product of the factor dispersions and is at most second order in bounded
>   local updates. Agreement is sufficient, not necessary, for zero error (a shared A with unequal B gives zero), and the
>   error need not grow monotonically with local work.
> - **Thm 2.** With ρ_k = E[p_k I_k/Σ_j p_j I_j], the first-order drift is −η Σ_k τ_k ρ_k ∇F_k, so the normalised weights
>   are ∝ τ_k ρ_k. Writing them as p_k τ_k ρ_k counts p twice. Convergence to this surrogate at a fixed local step is
>   not established (two scalar quadratics at η = 0.1: actual fixed point 0.5128 vs surrogate 0.5).
> - **Cor 2a.** Quadratic data weighting holds when τ_k ∝ n_k. The experiments' step budgets are not proportional to
>   data size, so their dominance is computed from the actual schedule (`r4_weights.txt`).
> - **Cor 2c.** Norm weighting can amplify clients with large updates, but its coefficient is state-dependent; it is not
>   the earlier ρ times an independent factor.
> - **Cor 2d.** Top-only clients have zero *direct* coefficient in a lower-block FedNova average. That alone does not
>   prove impossibility for every server rule (see `07`, Thm 7.1s and Remark 7.1b) or convergence to one objective.
> - **Prop 3.** FedAvg weights coincide with inverse-variance weights if v_k ∝ 1/(n_k τ_k): a statistical analogy in the
>   full-participation first-order approximation, not something FedAvg enforces.
> - **Prop 4.** The one-step removal identity needs a nonempty remaining reporting set. Persistent heterogeneity creates
>   participation noise, but its absolute size need not persist under decaying steps.

All numerical claims are reproduced by `code/check_identities.py` (results in `code/results/`).

---

## Proposition 1 (FedAvg-LoRA error is a factor cross-covariance)
For any weights `p ∈ Δ_K` and factors `B_k ∈ ℝ^{m×r}`, `A_k ∈ ℝ^{r×n}`, with `B̄ = Σp_kB_k`, `Ā = Σp_kA_k`:

```
E_LoRA := Σ_k p_k B_k A_k − B̄ Ā = Σ_k p_k (B_k − B̄)(A_k − Ā).
```

*Proof.* Expand the right side: `Σp_kB_kA_k − B̄Σp_kA_k − (Σp_kB_k)Ā + B̄Ā = Σp_kB_kA_k − B̄Ā`. ∎
(Numerically 2.5e-15.)

**Bound.** With all clients starting a round from (B₀, A₀) and local changes δB_k, δA_k,
`‖E_LoRA‖_F ≤ (Σ_k p_k‖δB_k − δB̄‖²_F)^{1/2} (Σ_k p_k‖δA_k − δĀ‖²_F)^{1/2}` (weighted Cauchy–Schwarz).
Each factor is O(η τ G × client dispersion), so the error is **second order in local work** and zero
only when clients agree. Small net (E6a): relative error 3.2% / 8.3% / 12.4% at τ = 5 / 20 / 50.

**Hidden dominance.** The client whose factors move the most (the one doing the most local work)
contributes most to E_LoRA. Even the error is not shared equally.

---

## Theorem 2 (quiet dominance: the weights FedAvg actually optimises)
Setting: FedAvg with nominal weights `p_k`, renormalised over the reporting set `S_t`,
`θ_{t+1} = θ_t + Σ_{k∈S_t} p_k Δ_k / Σ_{j∈S_t} p_j` (no step if `S_t = ∅`). Client k reports
independently with probability `q_k` and runs `τ_k` SGD steps with step η from θ_t. Define the
**participation share**

```
ρ_k = E[ p_k I_k / Σ_j p_j I_j ]     (I_k ~ Bernoulli(q_k) independent; 0/0 := 0).
```

Then `E[θ_{t+1} − θ_t | θ_t] = −η Σ_k τ_k ρ_k ∇F_k(θ_t) + O(η² τ_max² L G)`, so for small η the limit
points of FedAvg are stationary points of the **surrogate**

```
F̃(θ) = Σ_k w̃_k F_k(θ),      w̃_k = τ_k ρ_k / Σ_j τ_j ρ_j.
```

*Proof.* `Δ_k = −η Σ_{s<τ_k} g_k(θ_{k,s})` with `E g_k = ∇F_k`; by A1, `∇F_k(θ_{k,s}) = ∇F_k(θ_t) + O(Lηs G)`,
so `E[Δ_k|θ_t] = −ητ_k∇F_k(θ_t) + O(η²τ_k²LG)`. Availability is independent of SGD noise, so
`E[Σ_{S}p_kΔ_k/Σ_S p] = Σ_k E[p_kI_k/Σ_jp_jI_j]·E[Δ_k]`. A stochastic-approximation (mean-ODE)
argument gives the limit points. ∎

Special cases: `q ≡ 1` gives FedNova's Lemma 1 (`w̃ ∝ p_kτ_k`). Constant τ without renormalisation gives
FedAu's Thm 1 (`∝ ω_n p_n`). The renormalised form with ρ_k is what Flower's FedAvg actually does.

### Corollary 2a (dominance is quadratic in data share)
If local work is set in epochs (`τ_k = E n_k/b`) and `p_k = n_k/n`, then for `q ≡ 1`:
`w̃_k = n_k² / Σ_j n_j²`. A client with 60% of the data among four with 10% each gets **0.90**
of the objective. If the others are available half the time, **0.9506** (ρ = 0.762). Amplification
over its nominal weight: 0.95/0.60 = 1.58×; over a uniform constitution: 4.75×.

### Corollary 2b (uniform weights do not fix it)
With `p_k = 1/K` the surrogate is still `∝ τ_kρ_k`: strong and always-on clients dominate through step
counts and availability. Toy (E3/E5): FedAvg-unif's fitted weight on the strong client is 0.62 (target 0.20).

### Corollary 2c (norm-proportional weights add a fourth channel)
HetLoRA-style weights `∝ ‖Δ_k‖ ≈ ητ_k‖∇F_k‖` add a factor `τ_k‖∇F_k‖`, so the surrogate weight scales
like `τ_k²‖∇F_k‖ρ_k`. Clients with large updates gain influence twice.

### Corollary 2d (depth allocation is a fifth channel: compute-rich devices own the lower layers) [proved; measured, `code/kill/r4_weights.py`]
Apply Theorem 2 block by block. If device k trains only the blocks `b ≥ ℓ_k`, its indicator in block b is
`I_{k,b} = I_k · 1[b ≥ ℓ_k]`. So the surrogate weight of a top-only device in every lower block is **exactly 0**, whatever
its p_k, τ_k or π_k. The strong devices share the lower-block objective `w̃_{k,b} = τ_kρ_{k,b}/Σ_{j∈N_b}τ_jρ_{j,b}`
(FedNova: ρ only). Measured on the small net (uniform target 0.20 each):
- S2 with FedNova: the three strong devices hold 100 % of the lower blocks, and the data-rich client 0 alone holds 39 %.
- REV: the data-rich client 0 *is* a weak device and holds 0 % of the lower blocks.
- With equal-compute coverage, every device holds its participation share in every block (S2: client 0 30 %, the two
  weak devices 22 % together).

No reweighting can repair this: the lower blocks have no report from the weak devices to reweight (`07`, Thm 7.1).
This is the R4 failure that aggregation research cannot see.

**The four quiet channels** (the fifth, depth allocation, is Corollary 2d), all multiplying the nominal weight:

| Channel | Factor in w̃_k | Configured by anyone? |
|---|---|---|
| data share | p_k | yes (visible) |
| local work | τ_k | **no** (side effect of compute / epochs) |
| availability | ρ_k / p_k | **no** (side effect of being plugged in) |
| update norm (norm-weighting) | ‖Δ_k‖ | **no** |
| LoRA cross-covariance | Σp(δB−δB̄)(δA−δĀ) | **no** (side effect of factorisation) |

---

## Proposition 3 (FedAvg *is* fixed-effects meta-analysis)
Fixed-effects (inverse-variance) pooling of measurements with variances `v_k` uses weights
`∝ 1/v_k`. FedAvg's surrogate weights `∝ p_kτ_k = n_kτ_k/n` are exactly these weights if
`v_k ∝ 1/(n_kτ_k)`. In meta-analytic terms, FedAvg **assumes no between-client heterogeneity
(τ² = 0) and precision ∝ data × work**, which is precisely the regime where a large study is entitled
to dominate. With heterogeneity the standard correction is random effects, which caps every weight
at `1/τ²`. That is the starting point of CHORUS (`03_chorus.md`). ∎ (algebraic)

---

## Proposition 4 (FedAvg reacts to dropout in proportion to heterogeneity)
For reporting set S and j ∈ S, with `P_S = Σ_{k∈S} p_k` and `Agg(S) = Σ_{S} p_kΔ_k/P_S`:

```
Agg(S) − Agg(S∖{j}) = (p_j / P_S) · (Δ_j − Agg(S∖{j})).
```

*Proof.* `Agg(S) = (P_{S∖j}Agg(S∖j) + p_jΔ_j)/P_S`. ∎

At a stationary point of a heterogeneous problem `Δ_j − Agg(S∖j) ≈ −ητ(∇F_j − ∇F_{S∖j}) ≠ 0`, so random
participation injects a perturbation of size `ητ(p_j/P_S)‖∇F_j − ∇F_{S∖j}‖` **every round, forever,
even with exact gradients** (FedEve's "period drift"). This is FedAvg's jitter, and it is also why an
absent client's domain is forgotten while it is away. MIFA removes the term by replaying the latest
update, but at full weight whatever its age. That costs stability on nonconvex models (E6b: MIFA jitter
0.26; xent 3.23 under an outage).

---

## What a fix must do (requirements derived from 1–4)
1. Work in a **linear** update space, so any weighting is exact (kills channel 5) — `03` §1.
2. Normalise each update by its own work (kills channel 2) — `03` §2.
3. Replace "renormalise over who showed up" with **memory**, so availability stops being a weight (kills
   channel 3). Discount memory by **how stale it really is**, not uniformly — `03` §4.
4. Choose weights by an **estimation criterion** that knows each measurement's precision, keeps the
   objective at π, and caps influence (kills channels 1 and 4) — `03` §3.
