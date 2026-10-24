# C. Heterogeneous local work, partial participation, dropout

✔ = read in the paper during this research; ○ = prior knowledge / abstract only.

---

## FedNova — Wang, Liu, Liang, Joshi, Poor, NeurIPS 2020 (arXiv 2007.07481) ✔ (full text)
**Objective inconsistency.** If client i runs τ_i local steps, FedAvg (small LR, full participation)
converges to the minimiser of the surrogate

```
F̃(x) = Σ_i (p_i τ_i / Σ_j p_j τ_j) F_i(x)          (Lemma 1)
```

**Generalised update** `x^{t+1} − x^t = −τ_eff Σ_i w_i η d_i`, `d_i = G_i a_i / ‖a_i‖₁`, where G_i stacks
the local stochastic gradients and a_i encodes the local solver:
- vanilla SGD: `a_i = [1,…,1]`, `‖a_i‖₁ = τ_i` ⇒ `d_i` = average gradient;
- FedProx(μ): `a_i = [(1−α)^{τ_i−1}, …, 1]`, α = ημ;
- FedAvg corresponds to `w_i = p_i τ_i / Σ p_j τ_j`, `τ_eff = Σ p_i τ_i`.

**Thm 1:** any rule of this form converges to a stationary point of `F̃ = Σ w_i F_i`, rate
`O(√(τ̄/τ_eff)/√(mτ̄T)) + O(Aσ²/√(mτ̄T)) + O(mBσ²/τ̄T) + O(mCκ²/τ̄T)`.
**Thm 2:** in terms of the true F, there is a **non-vanishing error `2χ²_{p‖w} κ²`**, where
`χ²_{p‖w} = Σ (p_i − w_i)²/w_i` (chi-square between intended and effective weights).

**FedNova** sets `w_i = p_i` (normalise each update by its own work). CIFAR-10 non-IID, VGG-16:
E=2 vanilla 60.68 → 66.31; momentum 65.26 → 73.32; E~U(2,5) momentum 70.44 → 77.07.

**For us:** (i) work normalisation is the right *measurement* normalisation; (ii) the χ² bound is the
tool we reuse to bound CHORUS's objective inconsistency (`02_math/04` Thm 5).

## FedProx — Li et al., MLSys 2020 (arXiv 1812.06127) ○
- Proximal term μ/2‖x − x_t‖²; explicitly **accepts partial work** from stragglers (γ-inexact local
  solutions) instead of dropping them. Precedent for "use what a crashed device managed to do".

## MIFA — Gu, Huang, Zhang, Huang, NeurIPS 2021 (arXiv 2106.04159) ✔(abstract)
- Server keeps **the latest update of every device**; each round it averages the memory over *all*
  devices (stale updates for absent ones). "Impatient": never waits.
- Minimax-optimal rates for strongly convex and non-convex smooth objectives under arbitrary, even
  adversarial, non-stationary unavailability.
- **Limitation:** stale updates are used at full weight however old they are. Our toy runs show this costs
  stability (highest jitter) and is the baseline CHORUS improves on.

## FedVARP — Jhunjhunwala, Sharma, Nagarkatti, Joshi, UAI 2022 (PMLR 180) ✔(abstract)
- SAGA-style server variance reduction: `Δ = (1/|S|)Σ_{i∈S}(Δ_i − y_i) + (1/N)Σ_j y_j`, with y_j the
  stored latest update; ClusterFedVARP saves memory by clustering clients.

## FedAU — Wang & Ji, ICLR 2024 (arXiv 2306.03401) ✔ (full text)
- With constant weights ω_n and Bernoulli participation p_n, FedAvg minimises
  `h(x) = (1/P) Σ ω_n p_n F_n(x)` (Thm 1); the ideal choice is ω_n = 1/p_n.
- Online estimate: ω_n = running mean of observed inter-participation intervals, with cutoff K;
  error bound `O(K log T/T + (1/N)Σ(1−p_n)^{2K})`. Three scalars per client.
- **For us:** availability is a second "quiet" weight. FedAU fixes it by inverse-probability
  weighting; CHORUS fixes it with memory (better when K is small, as in 3–5 nodes).

## FedBuff — Nguyen et al., AISTATS 2022 (arXiv 2106.06639) ○
- Buffered asynchronous aggregation; stale updates are down-weighted by a staleness function (e.g. 1/√(1+s)).
- **For us:** staleness down-weighting is a heuristic version of what CHORUS derives as
  `variance += q_k ‖θ_now − θ_snapshot‖²/D`.

## FedEve — Shen et al., arXiv 2508.14539 (Aug 2025) ✔ (full text)
- **Predict–observe Kalman fusion at the server:** prediction = server momentum, observation = client
  average; scalar variances
  `σ_Q² = ‖M_t − Δ̃_t‖²/(|S|d)`, `σ_R² = Σ_k ‖Δ̃^k − Δ̃‖²/(|S|²d)`,
  gain `G = σ̂²/(σ̂² + σ_R²)`, `M_{t+1} = M_t + G(Δ̃ − M_t)`.
- Targets client drift plus "period drift" (participation sampling). One gain for all parameters, no
  per-client weights, fixed E=1 for every client, no staleness, no LoRA.
- **Closest prior for "Kalman at the server".** CHORUS differs by keeping a per-client state, using
  per-client heteroscedastic variances derived from compute, block-wise gains, staleness-aware
  variance, random-effects pooling and a target weighting π.

## Gap
No method in this list jointly handles (a) heterogeneous local work, (b) unknown/bursty availability,
(c) partial work from mid-round crashes, and (d) an explicit target weighting, while also giving a
stability guarantee. FedNova covers (a), FedAU/MIFA cover (b), FedProx covers (c), none covers (d).
