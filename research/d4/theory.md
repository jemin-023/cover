# D4 theory: where a weak device's budget goes, and a per-direction inclusion rule

Part of COVER (the coverage allocation). Status labels follow agent.md.

## 1. Cost model (GPT-2 small, FFA-LoRA r = 8, sequence 128): `cost_model.py`, output `cost_model.out`

Per-token training MACs with backprop depth d (top d layers trained) and LoRA rank r:
`macs(d, r) = 12·fwd_layer(r) + 2·D·V + d·bwd_layer(r)` (formula of `code/lm/fedlora.macs_per_token`).

| quantity | value |
|---|---|
| steps per unit of top-only compute, depth 2 / 6 / 12 | 1.000 / 0.856 / 0.7035 |
| share of a full-depth step: layer forwards / LM head fwd+bwd / layer backwards | 0.343 / 0.304 / 0.353 |
| compute change from rank 8 → 2 at full depth | −0.71 % |
| upload per report, depth 12 r 8 / depth 12 r 2 / depth 2 r 8 | 1.475 / 0.369 / 0.246 MB |
| activation memory (measured, T4, 8 × 128): top / full / full + checkpointing | +797 / +1518 / +742 MiB |

Consequences [Lean-checked arithmetic of the cost model: `Audit.D4.cost_*`, `up_ratios`]:
- The forward pass and the LM head are fixed costs, so full depth costs a weak device only ~30 % of its steps. Depth
  rotation or partial depth (FedRolex-style) cannot buy more than 1/0.7035 − 1 = 42 % more steps, and a lower window
  still needs the activations of every layer above it, so it saves no memory either.
- Rank is not a compute knob here (< 1 %): HetLoRA-style rank cuts help **upload** (linear in d·r) only.
- So under COVER the weak device's binding costs are upload (6× top-only) and memory, not FLOPs.

## 2. Per-direction inclusion rule (bias vs noise) [R2, R4: Lean-checked algebraic core; R3 expectation: numeric only]

Model (one LoRA direction, e.g. one column of B in one layer; assumptions, stated as such):
- (B1) F_k(θ) = (h/2)(θ − θ_k)², h > 0, target F_π = Σ π_k F_k, minimiser θ* = Σ π_k θ_k.
- (B2) Random effects: θ_k = c + o_k, o_k iid, mean 0, variance τ².
- (B3) Each round every included client k ∈ I reports y_k = h(θ − θ_k) + ξ_k, ξ_k independent, mean 0, variance σ_k²
  (gradient regime φ ≈ 1; accurate for the 1–3-step weak clients, ignores the strong clients' saturation tilt T1).
- (B4) Server: θ⁺ = θ − γ Σ_{k∈I} w_k y_k, w_k = π_k / π(I), 0 < γh < 2. Let c_γ = γ / (h(2 − γh)).

Results:
- (R1) Mean fixed point θ°_I = Σ_I w_k θ_k.
- (R2) Stationary variance V_I = c_γ Σ_I w_k² σ_k² (from V = (1−γh)²V + γ²Σw²σ²).
- (R3) Stationary excess E[F_π − F_π*] = (h/2)(τ² Σ_k (w_k − π_k)² + V_I), w_k = 0 off I.
- (R4) Uniform π, K clients, m weak (W) and S = K − m strong: Σ(w_S − π)² = m/(KS), and including the weak clients in
  this direction lowers the excess **iff** σ_W² < (K/S)·τ²/c_γ + (1 + K/S)·σ_S² (σ_W², σ_S²: per-client report noise of
  weak and strong clients, homogeneous within each group).

Reading of (R4): with per-step noise σ₁², weak reports from a ≈ 1.4 steps carry σ_W² ≈ σ₁²/1.4 and strong ones
σ_S² ≈ σ₁²/40 (ratio ≈ 28 > 1 + K/S = 8/3). So in a direction with no heterogeneity (τ = 0) the weak reports only add
noise and should be left out; in strongly heterogeneous directions (τ²/c_γ large) they must be kept (coverage). This
is the S1/H cost of COVER (LM1: ⅓ short-run variance) and its X gain in one formula.

Since the cost model makes rank free in compute, a weak client can apply (R4) per direction at no compute cost: train
and upload only the directions where it pays. With the FFA sketch, A's rows are ordered by the pooled gradient's
singular values, so the natural implementable version is **nested rank**: weak clients train the first r_w of the R
columns of each B (COVER-r_w). Upload falls by R/r_w. Whether heterogeneity sits in the leading columns is an empirical
question (§3).

## 3. Checks

- Numeric (toy): `toy_rank.py` → `toy_rank.out`.
  Monte Carlo (4000 worlds) matches (R3) within 3 %; the (R4) decision agrees with simulation at all 6 τ² values;
  nested rank wins when heterogeneity is in the leading directions (r_w = 2: excess 0.0216 vs COVER 0.0425 in the
  toy) and loses when it is in the trailing ones. Toy parameters are arbitrary: mechanism only.
- GPT-2 diagnostic (CPU, no training, B = 0, seed 400, 16 minibatches × 5 clients): `gpt2_column_diag.py` →
  `gpt2_column_diag.out`, `.json`. Share of the weak clients' lower-layer (0-9) heterogeneity | noise energy in the
  first r_w of 8 columns:

  | world | r_w = 2 | r_w = 4 | het/noise, columns 1-4 vs 5-8 |
  |---|---|---|---|
  | X | 0.78 \| 0.75 | 0.93 \| 0.89 | 0.65-1.0 vs 0.42-0.65 |
  | H | 0.78 \| 0.74 | 0.93 \| 0.92 | 0.16-0.29 vs 0.21-0.28 |
  | S1 | het ≈ 0 (sanity: estimator gives −0.004…0.007 of noise) | | |

  Reading: energy is front-loaded (column 1 alone ≈ 60 %), heterogeneity slightly more than noise in X. So nested
  rank r_w = 4 keeps ~93 % of the weak coverage signal at half the upload, but removes only ~11 % of the weak noise:
  (R4) predicts a cost saving, not an accuracy gain. Caveat: energy share ≠ loss share (curvature per column unknown).
- Code check: `test_fedlora_d4.py` → `test_fedlora_d4.out` (r_w = 8 reproduces fedlora.run COVER-clip bit-exactly).

## 4. Lean status

`lean/Audit/D4.lean`: cost-model arithmetic, (R2) stationary-variance identity, the (R4) weight identity and the (R4)
equivalence. (R1) is the trivial fixed point of the mean recursion; the random-effects expectation in (R3) and the
simulation agreement are numerically checked only.
