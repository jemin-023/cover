# 06 — Unique data on a weak node that leaves early

> **Audit errata (2026-10-25; `AUDIT (2)/AUDIT/01_math_ledger.md`, IDs A06-*).** Scoped statements that replace the
> stronger wording below. Taken from the audit's ledger and checked against the derivations here.
> - **Prop 6.2.** The prediction error is the snapshot estimation error *plus* the integrated Hessian-approximation
>   error. The displacement-only bound applies only when the stored snapshot gradient is exact.
> - **Prop 6.3.** For fixed τ², P and κ > 0 with P ≤ τ², `‖θ − θ_snapshot‖ ≤ sqrt(D(τ² − P)/κ)` is sufficient, not
>   necessary, for ω_k ≥ π_k/2. Changing uncertainty estimates void an unconditional "lifetime" reading.
> - **§6.9.** Curvature and exit-summary memory worked on the favourable diagonal toy but did not retain the unique
>   departing domain in the small-net experiments. That does not show such methods can work *only* near diagonal
>   curvature.

**The case.** Client k holds data nobody else has, runs on weak hardware (few steps, top layers only,
noisy), and leaves **for good** after a few rounds. The PS demands that "training stays stable when
devices drop out"; this note asks the harder question: **is k's data still fitted afterwards?**

Prompted by a user question on 2026-10-21. The earlier guarantees did not cover it: Thm 1's floor
`ω_k ≥ π_kλ_k` decays to 0 here, and Thm 5 assumes bounded staleness.

---

## 6.1 What can be known at all
After departure, the server's entire knowledge of F_k is the set of measurements
`{(θ_t, y_{k,t}, σ²_{k,t}, …) : t ∈ 𝒯_k}` taken before `t_k^dep`.

**Remark 6.1 (identifiability limit).** If two objectives F_k and F'_k produce the same distribution
of measurements at every measured point θ_t, no algorithm can tell them apart. For θ far from the
measured points, ∇F_k(θ) is therefore only known through whatever **surrogate** the server builds from
those measurements. Every method below is a choice of surrogate. Its extrapolation error bounds how well
k's data can still be fitted. Nothing recovers information that was never sent; the right design goal is to
**extract more per round while k is present** and **extrapolate it honestly** afterwards.

## 6.2 What each method actually optimises after departure

Let θ̃ be the last point where k reported and g̃ its (filtered) gradient there.

| method | surrogate of F_k after departure | consequence |
|---|---|---|
| FedAvg, FedNova | none (k drops out of the renormalisation) | optimises `F_{−k}`: **no fit** |
| MIFA | linear, `g̃ᵀθ`, full weight forever | constant push, no restoring force: **bad fit**, error grows with distance moved and distorts everyone |
| CHORUS (1st-order memory) | linear, weight `π_kλ_k(θ)` that fades as θ moves away | smooth hand-over to the pool: **fit decays**, no harm to others |
| **CHORUS-curv** (2nd-order memory) | quadratic, `g̃ᵀ(θ−θ̃) + ½(θ−θ̃)ᵀdiag(h)(θ−θ̃)`, fading only with the *residual* curvature | restoring force toward k's optimum: **fit retained** as long as the quadratic model holds |

**MIFA's bias, explicitly (quadratic F_k with Hessian H_k).** At MIFA's fixed point,
`Σ_{j≠k}π_j∇F_j(θ) + π_k g̃ = 0`, whereas the target needs `π_k∇F_k(θ) = π_k(g̃ + H_k(θ − θ̃))`. The
gradient error is `π_k H_k(θ − θ̃)`: proportional to how far the model moved after k left, and never corrected.

## 6.3 Second-order memory

Each report adds, per block, a diagonal curvature `h` (Hutchinson: `E[z ⊙ Hz] = diag H` for Rademacher z,
with Hz by finite differences on the fixed minibatch 𝔅₀) and the **residual secant**

```
r = ‖(g(θ_end;𝔅₀) − g(θ_t;𝔅₀)) − h ⊙ (θ_end − θ_t)‖² / ‖θ_end − θ_t‖²,
```

the part of the curvature along the client's path that diag(h) does not explain. The server's memory becomes

```
ĝ_k(θ) = m_k + h_k ⊙ (θ − θ̃_k)          (prediction; also used as the Kalman prior)
d_k(θ) = r_k ‖θ − θ̃_k‖² / D             (staleness variance; was q_k‖θ − θ̃_k‖²/D)
```

**Proposition 6.2 (error of the two memories).** With `H̄ = ∫₀¹ ∇²F_k(θ̃ + s(θ−θ̃))ds`:
- first-order: `∇F_k(θ) − m_k = H̄(θ − θ̃)`, so `‖·‖ ≤ L‖θ − θ̃‖`;
- second-order: `∇F_k(θ) − ĝ_k(θ) = (H̄ − diag h)(θ − θ̃)`, so
  `‖·‖ ≤ (‖∇²F_k(θ̃) − diag h‖ + L₂‖θ − θ̃‖/2)·‖θ − θ̃‖` (L₂ = Hessian Lipschitz constant).

The diagonal model removes the error from the diagonal of the Hessian. It is exact for diagonal quadratics
and helps most when the Hessian is diagonally dominant in the core coordinates. Orthonormal SVD-aligned
bases plausibly push it that way, but that is **conjecture, untested**.

**Proposition 6.3 (protected radius).** For a departed client with post-update variance P,
`λ_k(θ) = τ²/(τ² + P + κ‖θ − θ̃‖²/D)`, with κ = q (first order) or r (second order). Its vote stays
≥ half of π_k while

```
‖θ − θ̃_k‖² ≤ D (τ² − P) / κ.
```

So second-order memory enlarges the radius in which a departed client is still represented by
**√(q/r)**. When r ≪ q (curvature mostly diagonal), the client is effectively never forgotten; when the diagonal
model is poor (r ≈ q), it degrades gracefully to the first-order behaviour. The client measures r
itself, so this switch is automatic and needs no tuning.

## 6.4 Getting more information out *before* it leaves (policy layer)
1. **Exit summary.** A device that knows it is leaving (battery, unplugging, user opt-out) uploads one last
   `(y, σ², h, r)` computed on more of its data. One-off cost; it improves the surrogate most where it
   matters.
2. **Hazard-aware requests.** Estimate each client's departure hazard from its availability history (FedAU-style
   interval statistics). Request curvature only from high-hazard *and* high-uniqueness clients, where
   uniqueness is the deviation `‖m_k − μ̂‖²/(Dτ²)` that the server already computes.
3. **Fit audit (makes it non-quiet).** `λ_k(θ_t)` is an explicit, per-round number for "how well is node k
   still represented". Log it next to ω_k. If it falls, the system *says* that node k's data is no longer
   fitted, instead of silently dropping it. This is the same transparency the PS asks for regarding dominance.

## 6.5 Costs
- Hutchinson with p probes: 2p extra gradient evaluations on one minibatch per round (or p
  Hessian-vector products via double backprop). For the weakest device (τ = 2 steps) and p = 2 that is ≈ 3×
  its compute, so use it as an exit summary or every M rounds, not every round.
- Uplink: +D_b floats per block (doubles the report).
- Untested cheaper alternative: in the core, a per-sample gradient is the rank-1 outer product
  `(Uᵀδ_i)(Vᵀa_i)ᵀ`, so an empirical-Fisher diagonal costs no extra backward pass. Empirical Fisher is a
  biased Hessian proxy, but r measures how biased it is.

## 6.6 Evidence (WORKLOG E10–E13)
- **Toy** (client 4 leaves at round 20 of 400; F₄ gap = its excess loss vs the all-client target):
  FedAvg-n 36.5, FedNova-π 26.5 (no fit); MIFA 1.99 but the whole model is distorted (distance to target 1.81);
  CHORUS 2.03 (distance 0.56); **CHORUS-curv 0.008 (distance 0.48)**. Best case: the toy's Hessian is exactly
  diagonal, so Hutchinson is exact and r = 0.
- **Small net** (client 4 leaves at round 15 of 200; it would reach 0.327 accuracy had it stayed):
  FedAvg-n 0.248, FedNova 0.272, MIFA 0.267 *with the whole model wrecked* (mean xent 5.28), CHORUS 0.282,
  CHORUS-curv 0.286, Laplace exit summary 0.286, per-client τ_k² 0.290, **function-space exit memory 0.387**.

## 6.7 What the diagnosis showed (why §6.3 failed on the nonlinear net)
1. The memory was **not** useless: its error was 0.126 vs 0.258 for the pool. The aggregator discarded it because
   (a) a single shared τ² (≈0.003) is ~86× smaller than the unique client's true deviation from the pool, so the pool
   *looked* like a good proxy for it, and (b) the isotropic drift `q‖Δθ‖²/D` over-predicted the memory error
   ≈3.5×.
2. A diagonal quadratic does not hold over the distance the model travels after an early departure:
   curvature made the memory worse (0.151), and the Laplace surrogate was no better than the pool (0.255).
3. **Heteroscedastic random effects** (per-client `τ_k²` from leave-one-out deviations) is the principled fix for
   (a). Same formulas with τ² → τ_k², and the ceiling `π_k + Λ₋ₖ/(1 + τ_k²W₋ₖ)` *falls* as τ_k² grows, so uniqueness
   protects a client's own share without buying influence. Empirically it is a trade-off: better for the unique
   client, worse for F_π (noisy τ_k² estimates add variance).

## 6.8 The fix that works: function-space memory
Parameter-space summaries are tied to a point θ̃ and go stale. A **function-space summary** does not.
Before leaving, the node publishes predictions of its locally fine-tuned model on a **public unlabeled
reference set** 𝒳_ref. The server then holds a surrogate objective

```
F̂_k(θ) = E_{x∈𝒳_ref} CE( p_k^teacher(x), p_θ(x) ),
```

whose gradient it can evaluate **exactly at any θ**: no staleness, all blocks, not only those the device
could train. In CHORUS the server acts as a **virtual client** for k, sending a fresh split-batch measurement
each round, so nothing else in the method changes. Its variance is honest about minibatch noise, but **not**
about teacher error or coverage mismatch. That is the main open modelling gap (add a teacher-quality variance,
e.g. from the teacher's held-out loss on its own data).

Trade-offs: privacy (soft labels leak information), a one-off exit compute on the weak device, needing a
public set that covers the node's inputs (favourable in our synthetic world), and other clients pay because
the constitution is now actually enforced for the departed client.

## 6.9 Answer to the original question
*Did CHORUS account for unique data on a weak node that leaves early?* **No, not in the version described in
`03_chorus.md`.** It keeps the departed node's data better than FedAvg/FedNova and avoids MIFA's collapse, but it
still loses most of the fit, and Thm 1's floor decays. The remedy that works on the small net is a
**function-space exit summary** plus the server acting as a virtual client, at the costs listed in §6.8.
Curvature-corrected memory only works when the Hessian is near-diagonal (toy).
