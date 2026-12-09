# 03 — CHORUS: derivation


**CHORUS** = **C**onstitution-weighted **H**ierarchical **O**nline **R**andom-effects aggregation with
**U**ncertainty and **S**taleness.

CHORUS is a historical negative result: E18, E19 and C1 do not establish superiority over tuned FedNova with momentum. The statements below are conditional estimator identities.

**One-line idea.** Each round, the server *estimates* the descent direction of the chosen objective
`F_π = Σπ_kF_k` from measurements that are noisy (weak devices), partial (crashes, top-layers-only) and
stale (absent devices). It does so with the posterior mean under a random-effects model of client
gradients. Every form of heterogeneity becomes "missing or imprecise measurement".

Reference implementation: `code/chorus.py` (≈150 lines, numpy).

---

## §1 Parameterisation: an exactly-linear LoRA core

For each adapted module (block) b: `ΔW_b = U_b S_b V_bᵀ`, with `U_b ∈ ℝ^{m×r}` and `V_b ∈ ℝ^{n×r}`
orthonormal, fixed and shared, and `S_b ∈ ℝ^{r×r}` trainable (LoRA-XS / LoRA-SB / Fed-SB).

**Lemma 1.1 (exactness).** For any weights a, `Σ_k a_k U S_k Vᵀ = U(Σ_k a_k S_k)Vᵀ`. Every linear
aggregation of cores is exact, at rank ≤ r, with uplink r² floats per block. (Contrast Prop. 1 in `02`.)

**Federated, π-weighted basis initialisation.** We want `U, V` = top-r singular subspaces of the
target gradient `G = Σ_k π_k ∇_W F_k(W₀)`. Each client sends linear sketches `G_kΩ` and `ΨᵀG_k`
(Ω, Ψ Gaussian from a shared seed). Sketches are linear, so `Σ_k π_k G_kΩ = GΩ` **exactly**, and the
server runs a two-sided randomised SVD (Halko–Martinsson–Tropp; Tropp et al. 2017). This costs one LoRA-sized
upload, once. Weighting by π means that even the *choice of subspace* cannot be dominated. Weak
clients sketch only the blocks they can reach. (Implemented without sketching in `code/smallnet.py::core_bases`.)

A shared gradient-SVD basis gives exact matrix aggregation and a good initial rank-r projection for the sketched gradient. No general no-accuracy-loss guarantee is established; E16 is a small empirical capacity comparison.

**Heterogeneity knobs.**
- *Depth:* client k trains blocks `𝒞_k` = adapters in its top `L_k` layers. Backward pass is truncated
  at the lowest trained layer, the real compute saving (`01_research/B` cost model).
- *Rank (optional):* order the basis by singular value; client k trains the leading `r_k×r_k` sub-block.
  Treat the measured and unmeasured sub-blocks as separate blocks below.
- *Steps / batch / forward-only:* change only the precision of the measurement (§2).

## §2 What a client measures (and how precisely)

**Work-normalised update** (FedNova's normalisation, `02` channel 2):
`y_{k,b} = (θ_{t,b} − θ^{end}_{k,b})/(η_t τ_{k,t})`. For SGD this equals `(1/τ)Σ_s g_{k,b}(θ_{k,s})`. A
crashed client with `τ_{k,t} < τ_k` steps still sends a valid, just noisier, measurement (partial-work salvage).

**Split-batch variance.** At every local step split the minibatch in halves, giving gradients
`g^a_s, g^b_s` (same cost as one full batch, via 2 micro-batches). `g_s = (g^a_s + g^b_s)/2` and
`E‖g^a_s − g^b_s‖² = 4 tr Cov(g_s)`, so

```
σ²_{k,b} = (1/τ²) Σ_s ‖g^a_{s,b} − g^b_{s,b}‖² / (4 D_b)
```

is unbiased for the *direct* noise variance of y. It is **conservative** when local dynamics contract
noise: on a quadratic with contraction `a = 1−ηh`, the true variance is
`(σ²/τ²)·(1−a^{2τ})/(1−a²)`, i.e. 0.44× the estimate for τ = 40, ηh = 0.025 (WORKLOG E4).

**Secant curvature (common random numbers).** Keep the first minibatch 𝔅; after the last step
recompute its gradient: `q_{k,b} = ‖g_b(θ_end;𝔅) − g_b(θ_t;𝔅)‖² / ‖θ_end,b − θ_t,b‖²`. Since
`g(θ_end;𝔅) − g(θ_t;𝔅) = H_𝔅 Δ + O(‖Δ‖²)`, sampling noise cancels to first order. It costs one extra
gradient per round. It estimates `‖HΔ‖²/‖Δ‖²`, the squared curvature along the client's own path.

**Optional forward-only (ZO) tier.** A device that cannot backprop reports an SPSA estimate in core
space, `y = (1/N)Σ_i [(f(θ+εz_i) − f(θ−εz_i))/2ε] z_i`, with σ² = sample variance across the N directions
/ N. Its variance grows like `(D_b+2)‖g‖²/N`, which is small enough to be useful only because D_b = r² is tiny.
Nothing else changes: CHORUS weights it by its σ².

## §3 The aggregation rule (one block; drop the subscript b)

Let J be the clients with information about the block. Each has a summary `(y_k, v_k)`: a fresh
measurement, or the memory of §4 with its staleness-inflated variance.

**Model (A4).** `y_k | g_k ~ (g_k, v_k I)`; `g_k | μ ~ (μ, τ² I)` independently; flat prior on μ. Target `g_π = Σ_k π_k g_k`.

### Theorem 3.1 (posterior mean of the target)
For known independent Gaussian random effects and measurement noise, the displayed estimator is the proper conditional posterior mean under a flat location prior. Under second-moment assumptions alone it is the best linear unbiased predictor with fixed weights. Assume a nonempty reporting set and positive total variances so the conditional posterior is proper.
With `w_k = 1/(v_k+τ²)`, `W = Σ_{J} w_k`, `λ_k = τ²/(τ²+v_k)`, `Λ = Σ_{k∈J}π_k(1−λ_k) + Σ_{k∉J}π_k`:

```
ĝ_π := E[g_π | y] = Σ_{k∈J} ω_k y_k,        ω_k = π_k λ_k + Λ · w_k / W,        Σ_k ω_k = 1,

Var(g_π | y) = Σ_{k∈J} π_k² λ_k v_k + Σ_{k∉J} π_k² τ² + Λ²/W     (per coordinate).
```

*Proof.* Marginally `y_k | μ ~ (μ, (v_k+τ²)I)`, so `μ | y ~ (μ̂, I/W)` with `μ̂ = Σw_ky_k/W`. Given μ, y:
`g_k ~ (λ_ky_k + (1−λ_k)μ, λ_kv_k I)` for k ∈ J and `g_k ~ (μ, τ²I)` otherwise, independently. Sum with weights
π_k, then integrate μ (law of total expectation and total variance). ∎

### Corollary 3.2 (BLUP / ridge form; no Gaussianity needed)
Among linear rules `Σ_J a_k y_k` with `Σ a_k = 1` (needed for finite risk under a flat prior on μ),
the risk is

```
R(a) = E‖Σ a_k y_k − g_π‖²/D = τ² Σ_k (a_k − π_k)²  +  Σ_k a_k² v_k        (a_k := 0 for k ∉ J)
       └ heterogeneity: leaving π costs τ² ┘   └ noise ┘
```

and `ω = argmin R`. KKT: `a_k = π_kλ_k + (ν/2)w_k` with `ν/2 = Λ/W`. `R(ω) = Var(g_π|y)`.
(Verified numerically, `check_identities.py` [8].) **Reading:** stay close to the constitution π
(deviating from π costs τ² per unit of misweighting) but move weight away from noisy measurements.
**Verification scope.** Lean `Extra.risk_eq_posterior_var` proves only that `R(ω)` equals the closed form `Σ_J π_k²λ_kv_k + τ²Σ_{k∉J}π_k² + Λ²/W` (hypotheses `v_k ≥ 0`, `τ² > 0`, `J ≠ ∅`). The identification of that closed form with `Var(g_π|y)` (Gaussian conditioning / total variance, Thm 3.1) is hand-checked and numerically checked, [derived, Lean pending]. The KKT form and the exact excess risk are `Chorus.kkt`, `Chorus.excess_risk` (see `lean/STATUS.md`). **Reading:** stay close to the constitution π

### Corollary 3.3 (influence factorisation and ceiling)
For k ∈ J, using `τ²w_k + v_kw_k = 1`:

```
ω_k = ( π_k (1 + τ² W₋ₖ) + Λ₋ₖ ) · w_k / (w_k + W₋ₖ).
```

Holding the other inputs and tau^2>0 fixed, the displayed influence ceiling holds. It need not be strictly below one and does not guarantee robustness when a client can change the estimated hyperparameters.

The prefactor does not depend on client k's own variance. Hence ω_k increases as v_k ↓ 0 and is bounded by

```
ω_k ≤ ω_k^max = π_k + Λ₋ₖ / (1 + τ² W₋ₖ).
```

(Numerically exact, [7]; ceiling [4].) Proof and consequences in `04_guarantees.md` Thm 1.

### Corollary 3.4 (the game-theoretic reading)
Client j's MSE-optimal *personalised* estimate of its own gradient is
`E[g_j|y] = Σ_k v_{jk} y_k`, where `v_{jk}` are exactly Donahue & Kleinberg's optimal fine-grained
federation weights (identity verified to 1e-17, [3]). Therefore

```
ĝ_π = Σ_j π_j E[g_j | y]:
```

**the shared update is the π-weighted vote of every client's best estimate of its own gradient.**
Under the matching random-effects model the personalized optimal linear estimates have the same shrinkage form, and their pi-weighted average is the target EB estimate. Coalition stability of personalized model-sharing does not establish coalition stability of one shared aggregate.

### Limits (where the data put each round)

| Regime | ω | Equivalent to |
|---|---|---|
| `v_k → 0 ∀k`, all present | π | FedNova with weights π |
| `τ² → ∞` | π on J; absent mass split by w | FedNova-π + imputation |
| `τ² → 0` | `∝ 1/v_k` | fixed effects; with `v_k ∝ 1/(n_kτ_k)` this is **FedAvg** (`02` Prop. 3) |
| client k absent, no memory | 0, its π_k delegated to the pool μ̂ | imputation by the population mean |
| memory with no drift, `v → 0` | π over all | MIFA with weights π |

## §4 Staleness-aware memory (per client, per block)

The Joseph update is exact for the stated independent unbiased linear-noise model. In training, q times displacement is a drift-uncertainty heuristic; its calibration and cross-block error correlations require validation.

**Drift model.** `g_k(θ_t) − g_k(θ̃) = ∫₀¹ H_k(θ̃ + s(θ_t−θ̃))(θ_t − θ̃) ds`, so `‖·‖² ≤ L²‖θ_t − θ̃‖²`. The
isotropic proxy is `E‖·‖²/D ≈ q_k‖θ_t − θ̃‖²/D`, with q_k the client's secant curvature. Using the **net**
displacement since the snapshot θ̃ (not the sum of per-round moves) is correct for directed motion and
equal in expectation for random-walk motion.

**State** `(m_k, P^raw_k, P^eff_k, θ̃_k, q_k)`; drift `d_k(t) = q_k‖θ_t − θ̃_k‖²/D`.

On a report `(y, σ², q)` measured at θ_t:

```
P⁻_eff = P_eff + d_k(t),   P⁻_raw = P_raw + d_k(t)
K      = P⁻_eff / (P⁻_eff + c σ²)                         (c: §5; c = 1 gives the plain Kalman gain)
m      ← m + K (y − m)
P_eff  ← (1 − K) P⁻_eff
P_raw  ← (1 − K)² P⁻_raw + K² σ²                          (Joseph form: true variance under a non-optimal gain)
θ̃_k ← θ_t,  q_k ← EMA(q_k, q)
```

First report: `m = y`, `P_raw = σ²`, `P_eff = cσ²`. At aggregation time every remembered client enters §3
with `y_k = m_k`, `v_k = P^eff_k + d_k(t)` for the weights and `P^raw_k + d_k(t)` for estimating τ² (§6).

Effects: (i) a present noisy client is temporally smoothed (it integrates its weak signal over rounds);
(ii) an absent client keeps its memory, and its influence decays **only as fast as the model actually
moves away from where it was measured**; (iii) a long-gone client's π_k flows smoothly to the pool.
Calibration on the toy: predicted variance within 1.3× of the realised error (WORKLOG E5).

**Why not innovation-based Q estimation (Mehra)?** Tried it; it failed (WORKLOG E4). The per-round drift is
tiny relative to noise, so the estimator divides a difference of large noisy terms by a small number, and
per-round clipping biases it upward ≈100×. The secant cancels noise by construction.

## §5 Optimizer-aware variance (noise transmission)

### Lemma 5.1 (noise transmission of linearised SGD)
Let `θ_{s+1} = θ_s − η(μ(θ_s − θ°) + β + ε_s)` with `E ε_s = 0`, `Cov ε_s = Σ_ε` i.i.d., `0 < ημ < 2`. The
stationary law has mean `θ° − β/μ` and covariance `η Σ_ε / (μ(2 − ημ))`, so

```
μ² · E‖θ − θ°‖² = ‖β‖² + c · tr Σ_ε,        c = ημ/(2 − ημ)  (≈ ημ/2 for small ημ).
```

*Proof.* Mean: fixed point of the mean recursion. Covariance: `C = (1−ημ)²C + η²Σ_ε` ⇒
`C = η²Σ_ε/(1−(1−ημ)²) = ηΣ_ε/(μ(2−ημ))`. ∎

*Verification scope.* Lean `Algebra1.noise_transmission` takes the scalar covariance recursion `C = (1−ημ)²C + η²Σ_ε` as a hypothesis and proves only the fixed-point algebra `C = ηΣ_ε/(μ(2−ημ))` (for `0 < ημ < 2`); `Algebra1.noise_transmission_mse` proves the scalar identity `μ²(‖β/μ‖² + C) = ‖β‖² + cΣ_ε`. The stationary mean, the derivation of the recursion from the SGD update, the extension from scalar/isotropic to `tr Σ_ε`, and stationarity itself are hand-checked, [derived, Lean pending].

**Heuristic extension beyond the quadratic model.** For the proxy final-model quality, zero-mean measurement noise counts c times, while bias
counts fully. Bias includes both misweighting (`τ²‖a−π‖²`) and staleness drift (`d_k`). The per-round
risk R(a) of Cor. 3.2 should therefore be replaced by the **stationary risk**

```
R_c(a) = τ² Σ_k (a_k − π_k)² + Σ_k a_k² (c · v_k^noise + d_k),
```

whose minimiser is Thm 3.1's formula with `v_k → c·v_k^noise + d_k`. This is what `P_eff` tracks. Here
`η = η_s τ_eff` is the step actually applied to ĝ, and μ is estimated by `Σπ_k √q_k`. (The code uses
`c = ημ/2`, clipped to [1e-4, 1].)

Consistency requires every target client to be represented and max_k v_k/τ² → 0. Learning-rate decay alone does not establish this for the plug-in estimator or its variance floors.

**Empirical status: unproven.** Once the memory is calibrated, c = 1 (plain per-round EB) performs the
same on the toy (WORKLOG C10). Keep it as the theoretically consistent default; the decisive
experiment is still open.

## §6 Estimating the between-client variance τ² (per block)
DerSimonian–Laird on the raw variances, averaged over the D_b coordinates:

```
u_k = 1/v_k^raw,  m̄ = Σu_km_k/Σu_k,  Q = Σ_k u_k ‖m_k − m̄‖²/D_b,
τ̂² = max{0, (Q − (|J|−1)) / (Σu − Σu²/Σu)},     τ²_t = (1−α)τ²_{t−1} + α τ̂²   (α = 0.3).
```

The untruncated method-of-moments estimator uses the displayed DL denominator. Its precision depends on measurement noise and coordinate dependence; for equal variances and independent Gaussian coordinates its relative SD is sqrt(2/[D(K-1)])(1+v/tau^2). Positive-part clipping is biased.

## §7 Server step
`θ_{t+1,b} = θ_{t,b} − η_t τ_eff ĝ_b` with `τ_eff = Σ_k π_k τ_k^max` (FedNova's effective steps under π).
Server momentum or Adam can be applied to ĝ. The heavy-ball noise factor depends on both raw step and momentum; see `07_coverage_floor.md`, Prop. 7.5. A scalar adjustment for nonlinear training is a tuning heuristic.

## §8 Algorithm (one round)

```
Server state: θ (cores), constitution π, per (client, block) memory (m, P_raw, P_eff, θ̃, q), τ² per block
1. Broadcast θ_t to available clients with their budget (blocks 𝒞_k, max steps τ_k^max).
2. Client k: run up to τ_k^max local SGD steps on blocks 𝒞_k (truncated backprop), splitting each batch
   in two halves; keep minibatch 𝔅₀. On finish OR on a crash/deadline, upload
   {b: (y_b, σ²_b, q_b)} for the steps completed so far (nothing if zero steps).
3. Server: for each report, update that client's memory (§4).
4. For each block b: J = clients with memory; v^eff, v^raw (with drift); τ² by DL + EMA (§6);
   ω by Thm 3.1 with v^eff; ĝ_b = Σ_J ω_k m_k.
5. θ_{t+1,b} = θ_{t,b} − η_t τ_eff ĝ_b. Log ω (influence audit), λ, τ², c.
```

Communication per client per round: `Σ_{b∈𝒞_k} r²` floats + 2|𝒞_k| scalars (GPT-2, r = 16, 48 modules:
12,288 floats ≈ 49 KB fp32). Server memory: `K·D·2` floats. Compute at the server: O(K·D) per round.

## §9 What is new here (versus the closest prior work)
- vs **FedNova**: same measurement normalisation. FedNova still weights by p (or π) blindly, so noisy
  weak updates at full weight blow up on nonconvex nets (E6b jitter 0.37 vs 0.012).
- vs **MIFA/FedVARP**: memory with **model-based staleness variance (calibration unvalidated in general)** instead of equal-weight replay.
- vs **FedEve**: per-client state, heteroscedastic variances from compute, block-wise gains,
  random-effects pooling and a constitution, not one scalar gain on the average.
- vs **FedPA/FIVA** (fixed-effects precision weighting): random effects ⇒ **capped** influence.
- vs **fair FL** (q-FFL/AFL/TERM): the objective is kept fixed at π; fairness is about not letting it be
  hijacked, not about re-tilting it.
