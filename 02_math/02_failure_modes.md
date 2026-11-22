# 02 — Why naive federated LoRA fails the PS (four "quiet" channels)


Selected algebraic identities are checked by `code/check_identities.py` (results in `code/results/`).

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
The error is bounded by the product of factor dispersions and is at most second order in bounded local updates. Agreement is sufficient, but not necessary, for zero error. Its magnitude need not increase monotonically with local work.

E6a reported relative errors 3.2%, 8.3%, 12.4% at τ=5,20,50; these are observations, not a monotonicity theorem.

---

## Theorem 2 (quiet dominance: the weights FedAvg actually optimises)
Setting: FedAvg with nominal weights `p_k`, renormalised over the reporting set `S_t`,
`θ_{t+1} = θ_t + Σ_{k∈S_t} p_k Δ_k / Σ_{j∈S_t} p_j` (no step if `S_t = ∅`). Client k reports
independently with probability `q_k` and runs `τ_k` SGD steps with step η from θ_t. Define the
**participation share**

```
ρ_k = E[ p_k I_k / Σ_j p_j I_j ]     (I_k ~ Bernoulli(q_k) independent; 0/0 := 0).
```

Then `E[θ_{t+1} − θ_t | θ_t] = −η Σ_k τ_k ρ_k ∇F_k(θ_t) + O(η² τ_max² L G)`, which identifies the first-order **surrogate**

```
F̃(θ) = Σ_k w̃_k F_k(θ),      w̃_k = τ_k ρ_k / Σ_j τ_j ρ_j.
```

*Proof.* `Δ_k = −η Σ_{s<τ_k} g_k(θ_{k,s})` with `E g_k = ∇F_k`; by A1, `∇F_k(θ_{k,s}) = ∇F_k(θ_t) + O(Lηs G)`,
so `E[Δ_k|θ_t] = −ητ_k∇F_k(θ_t) + O(η²τ_k²LG)`. Availability is independent of SGD noise, so
`E[Σ_{S}p_kΔ_k/Σ_S p] = Σ_k E[p_kI_k/Σ_jp_jI_j]·E[Δ_k]`. This establishes the first-order drift only. A limit-point claim requires additional stochastic-approximation conditions; it does not follow at fixed local step size. ∎

Special cases: `q ≡ 1` gives FedNova's Lemma 1 (`w̃ ∝ p_kτ_k`). Constant τ without renormalisation gives
FedAu's Thm 1 (`∝ ω_n p_n`). The renormalised form with ρ_k is what Flower's FedAvg actually does.

### Corollary 2a (quadratic dominance in the epoch-based special case)
Quadratic data weighting holds in the epoch-based special case tau_k proportional to n_k. The experimental step budgets are not proportional to data size, so their dominance must be calculated from the actual schedule.
If local work is set in epochs (`τ_k = E n_k/b`) and `p_k = n_k/n`, then for `q ≡ 1`:
`w̃_k = n_k² / Σ_j n_j²`. With five clients, one holding 60% of the data and four holding 10% each, the large client gets **0.90**
of the objective. If the others are available half the time, **0.9506** (ρ = 0.762). Amplification
over its nominal weight: 0.95/0.60 = 1.58×; over a uniform constitution: 4.75×.

### Corollary 2b (uniform weights do not fix it)
With `p_k = 1/K` the surrogate is still `∝ τ_kρ_k`: strong and always-on clients dominate through step
counts and availability. Toy (E3/E5): FedAvg-unif's fitted weight on the strong client is 0.62 (target 0.20).

### Corollary 2c (norm-proportional weights add a fourth channel)
Norm weighting can amplify clients with large local updates. Its first-order coefficient is tau_k E[I_k p_k tau_k ||grad F_k||/sum_j I_j p_j tau_j ||grad F_j||]; it is generally state-dependent and is not the earlier rho multiplied by an independent factor.

### Corollary 2d (depth allocation is a fifth channel: compute-rich devices own the lower layers) [proved; measured, `code/kill/r4_weights.py`]
Apply Theorem 2 block by block. If device k trains only the blocks `b ≥ ℓ_k`, its indicator in block b is
`I_{k,b} = I_k · 1[b ≥ ℓ_k]`. So the direct first-order coefficient of a top-only device in every lower block is **exactly 0**, whatever
its p_k, τ_k or π_k. The strong devices share the lower-block objective `w̃_{k,b} = τ_kρ_{k,b}/Σ_{j∈N_b}τ_jρ_{j,b}`
(FedNova: ρ only). Measured on the small net (uniform target 0.20 each):
- S2 with FedNova: the three strong devices hold 100 % of the lower blocks, and the data-rich client 0 alone holds 39 %.
- REV: the data-rich client 0 *is* a weak device and holds 0 % of the lower blocks.
- With equal-compute coverage, every device holds its participation share in every block (S2: client 0 30 %, the two
  weak devices 22 % together).

Top-only clients have zero direct coefficient in a lower-block FedNova average. R4 measures this allocation effect. It does not by itself prove impossibility for every server rule or convergence to a single alternative objective.

**Channels of unequal influence.** The first three combine as τ_kρ_k. Norm weighting changes the normalization jointly; LoRA cross-covariance is a matrix error rather than a scalar weight factor.

| Channel | Factor in w̃_k | Configured by anyone? |
|---|---|---|
| data share | p_k | yes (visible) |
| local work | τ_k | **no** (side effect of compute / epochs) |
| availability | ρ_k / p_k | **no** (side effect of being plugged in) |
| update norm (norm-weighting) | ‖Δ_k‖ | **no** |
| LoRA cross-covariance | Σp(δB−δB̄)(δA−δĀ) | **no** (side effect of factorisation) |

---

## Proposition 3 (inverse-variance analogy)
In the full-participation first-order approximation, FedAvg weights coincide with inverse-variance weights if v_k is proportional to 1/(n_k tau_k). This is a statistical analogy, not an assumption enforced by FedAvg.

Proof: 1/v_k is proportional to n_k τ_k exactly under that variance relation. This does not mean FedAvg estimates or enforces the relation.

---

## Proposition 4 (FedAvg reacts to dropout in proportion to heterogeneity)
For reporting set S and j ∈ S with `P_{S∖{j}} > 0` (S∖{j} nonempty is not enough when p has zero entries), with `P_S = Σ_{k∈S} p_k` and `Agg(S) = Σ_{S} p_kΔ_k/P_S`:

```
Agg(S) − Agg(S∖{j}) = (p_j / P_S) · (Δ_j − Agg(S∖{j})).
```

*Proof.* `Agg(S) = (P_{S∖j}Agg(S∖j) + p_jΔ_j)/P_S`. ∎

The exact one-step removal identity holds whenever the remaining reporting set has positive mass P_{S∖{j}} > 0. Persistent heterogeneity can create participation noise; its absolute magnitude need not persist under decaying step sizes or at coincident gradients.

The one-step change is proportional to update disagreement. Fixed nonzero steps and heterogeneous gradients can sustain jitter; decreasing steps or coincident gradients can make it vanish. The stored MIFA comparisons are configuration-specific.

---

## Design implications
Shared frozen factors give exact matrix aggregation; work normalization removes the explicit local-step factor in the first-order approximation. Memory and empirical-Bayes weighting are candidate corrections for missing/noisy reports, conditional on their models, not guaranteed solutions. CHORUS did not consistently beat the tuned FedNova baseline. See `07_coverage_floor.md` for the scoped coverage results.
