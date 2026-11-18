# Claim E.R4 — bounded influence of one client (clipped FedNova-uniform, as coded) — statement (revision r1)

Owner: prover-2. Status (self-assessed): **DRAFT-PROOF** for R4.1–R4.4, the exact M0 form of R4.5, and Lemma R4.6
(γ ≤ 1 only). Withdrawn in r1: the r0 R4.2 upper bound (loose; replaced by the exact worst case), the sentence
"clipping cannot restore the availability weights" (unproven, false in general), and the comparative "noisier reports
are shrunk more" (needs γ monotone in the noise level; now a conjecture). Proof: `E.R4_proof.md`. Numerics:
`num/r4_check.{py,out}` (seed 1011), `num/r4_exact.{py,out}` (seed 1019). Referee response: `E.R4_response_r1.md`.

## Which sense of R4 holds (summary, `00_problem/problem_statement.md` R4: "(a) influence explicit and auditable
each round; (b) a ceiling independent of its data size")
- **Per round, per block, when n = |R_l| ≥ 3:** a ceiling holds. A single client's own term is ≤ w_k c M_hi (exact,
  attained) and its leverage on the round's update is exactly S* (R4.2); both depend only on the *other* reporters'
  norms. Coalitions of ≥ ⌈n/2⌉ break it (R4.3).
- **When n ≤ 2: no ceiling for any c > 0** (R4.1). On GPT-2 this is every block in 9.42 % of rounds under COVER and the
  lower blocks in 28.9 % of rounds under top-only (R4.4). In exactly those rounds a weak client's 1–2-step report
  (scaled to τ_eff = 15.2 steps: τ_eff/a = 15.2× its own work for a = 1, 7.6× for a = 2) enters unclipped with
  aggregation weight ½.
- **Long run (objective weight): (b) fails for COVER as coded.** Long-run weights are set by availability and step
  saturation, not by π, and *which* client is over-weighted depends on ηh, which is unmeasured on GPT-2 (R4.5 exact
  M0 table). At small ηh the always-on, data-rich client 0 gets 0.298 (1.49× its target 0.2) and the weakest client
  0.093; for ηh ≳ 0.05 the step channel reverses and the weak clients are over-weighted (client 3 at 0.283 = 1.41× at
  ηh = 0.2). Either way it is a *quiet* channel in R4's sense: nothing in the per-round weights w_k shows it. The
  clip does not create it and is not shown to remove it.

## Symbol table
| symbol | meaning |
|---|---|
| l, R_l, n = \|R_l\| | block, set of clients that reported block l this round, its size |
| y_k (= y_{k,l}) | client k's step-normalised report, y = −(θ_end − θ_t)/(η_t a_k) |
| n_k = ‖y_k‖ | Frobenius norm over the whole block (fedlora.clip_reports) |
| w_k = π_k / Σ_{j∈R_l} π_j | FedNova-uniform weight (uniform 1/n on GPT-2) |
| c | clip level (CLIP_KAPPA = 2); cap = c · med_{j∈R_l} n_j (numpy median: mean of the two middle values for even n) |
| ω_k = w_k min(1, cap/n_k) | effective weight; clipped aggregate A = Σ_{R_l} ω_k y_k; Δ_l = −η_t τ_eff A |
| o_(1) ≤ … ≤ o_(n−1) | the OTHER reporters' norms, sorted |
| M_hi, M_lo | sup and inf over n_k ∈ [0, ∞) of the median: n = 2q+1: M_hi = o_(q+1), M_lo = o_(q); n = 2q (q ≥ 2): M_hi = ½(o_(q) + o_(q+1)), M_lo = ½(o_(q−1) + o_(q)); n ≤ 2: M_hi = ∞ |
| Ψ(μ) = Σ_{j≠k} w_j min(n_j, cμ) | the others' clipped mass at median μ |
| ρ_{k,l} = π_k E[1{k∈R_l} / Σ_{j∈R_l}π_j] | participation share |
| p̄_k(h) = E[(1 − (1 − ηh)^a)/(aηh) \| k reports] | exact M0 local-drift factor along a curvature eigendirection h |
| ω_k(h) = ρ_k p̄_k(h) / Σ_j ρ_j p̄_j(h) | exact M0 mean-field objective weight along that direction |

## Assumptions
None beyond the code for R4.1–R4.4 (deterministic statements about one round of `clip_reports` + the block update in
`run`, every realisation of the reports). R4.5: E.R3's B0–B4 (M0, unclipped, constant η, independence of
participation/crash/steps from SGD noise — true in `run`), common H for the per-direction form, and for the
**top-only** per-direction weights additionally H block-diagonal (no cross-block curvature): under top-only the weights
differ between the top and lower groups, so an eigendirection mixing them does not decouple. COVER's rows need only
common H (all groups share ρ there). Lemma R4.6: noise law
spherically symmetric, cap fixed (independent of the noise).

## Statements
**R4.1 (own contribution, exact worst case).** n ≥ 3: sup_{y_k}‖ω_k y_k‖ = w_k c M_hi, attained for every
‖y_k‖ ≥ max(o_(q+1), cM_hi). n ≤ 2: sup = ∞ for every c > 0 (n = 1: cap = c n_k; n = 2: cap = c(n_k + o_(1))/2 grows with
n_k; with c ≥ 2 the clip never binds).

**R4.2 (exact worst-case leverage on the round's update).** For n ≥ 3 with c ≥ 1 (n odd) or c ≥ 2 (n even; the coded
c = 2 is covered for every n), the supremum of ‖A(y_k) − A(y'_k)‖ over the client's two possible reports and over the
other reporters' directions (their norms and weights fixed) is exactly
```
S* = max( 2 w_k c M_hi ,  w_k (c M_hi + λ_lo) + Ψ(M_hi) − Ψ(M_lo) ),     λ_lo = M_lo (n odd), o_(q−1) (n even),
```
and for any fixed directions of the others the supremum lies in [2w_kcM_hi, S*]. Ψ(M_hi) − Ψ(M_lo) counts only
reporters with n_j > cM_lo (those below never change). Referee example (n = 3, others (10⁻³, 1), w = 1/3, c = 2):
S* = 1.333 = 2w_kcM_hi (r0's bound 2.665 was loose). n ≤ 2: ∞.

**R4.3 (coalitions).** A set C of m reporters can make ‖A‖ unbounded iff m ≥ ⌈n/2⌉; if m ≤ ⌈n/2⌉ − 1,
‖Σ_{j∈C}ω_jy_j‖ ≤ (Σ_{j∈C}w_j)cM_hi^{(−C)}, M_hi^{(−C)} := median of the honest norms padded with m copies of +∞.
GPT-2 (K = 5): one client is bounded whenever n ≥ 3; two clients break every block with n ≤ 4; three break n = 5.

**R4.4 (how often the clip is void on GPT-2, exact from the participation law).** Report probabilities: COVER
(1, .8978, .792, .5344, .3805), top-only (1, .8978, .792, .5550, .4250). P(n ≤ 2 per block per round) = **0.0942** for
every block under COVER, 0.0848 for top-only's top blocks, **0.2890** for top-only's lower blocks.

**R4.5 (long-run weight, exact M0 form).** Under E.R3's assumptions the unclipped mean-field fixed point is
θ° = (Σ_kρ_kP̄_kH_k)^{-1}Σ_kρ_kP̄_kH_kθ_k (E.R3 R3.1, exact, no first-order approximation): client k's long-run influence is
the matrix ρ_kP̄_kH_k. With a common H, along each eigendirection h the objective weight is ω_k(h) (symbol table). GPT-2
step and participation laws (`num/r4_exact.out` B):
| ηh | COVER ω (clients 0–4; common H) | top-only lower blocks ω (block-diagonal H) |
|---|---|---|
| → 0 | .298 .256 .217 .136 .093 | .392 .330 .278 0 0 |
| 0.01 | .269 .255 .227 .147 .102 | .364 .338 .298 0 0 |
| 0.05 | .187 .239 .254 .188 .133 | .280 .351 .369 0 0 |
| 0.2 | .091 .161 .248 .283 .218 | .185 .324 .491 0 0 |
At small ηh the availability channel dominates (client 0 at 1.49×); as ηh grows, the 40-step client's path saturates
(p̄_0(h) ≈ 1/(40ηh)) and the step channel **reverses** (weak clients over-weighted at ηh = 0.2). The weights are
direction-dependent, so "the" objective weight of a client is not a scalar beyond first order. (η_t decays from 0.2 to
≈ 0.068 over the 40 GPT-2 rounds; the relevant h are unmeasured.)

**Lemma R4.6 (clip shrinkage, fixed cap).** If ξ has a spherically symmetric law and C > 0 is fixed, then
E[P_C(μ + ξ)] = γμ with γ ≤ 1 (P_C = projection onto the C-ball); γ < 1 when P(‖μ + ξ‖ > C, ⟨μ + ξ, μ⟩ > 0) > 0.
*Conjecture (not proved):* γ is nonincreasing in the noise scale; Monte Carlo supports it in 12 regimes
(`num/r4_check.out` Part 3; referee `scripts/gamma_monotone.py`). If true, noisier (few-step, weak) reports are shrunk
more in expectation — a further quiet down-weighting channel.

## What this does NOT claim
No bound on influence accumulated over rounds through the closed-loop dynamics (only the one-round impulse; the
momentum buffer carries it with total open-loop weight η_s/(1−β) in θ); no robustness against a client who
manipulates its step count or availability; nothing about the *clipped* mean-field weights (clipping can lower a
large-norm client's weight, so it may partly counteract the availability channel — not quantified); R4.6 is for a
fixed cap, while the code's cap depends on the client's own norm through the median.

## Empirical status
| item | status |
|---|---|
| R4.1–R4.4 | hold for the GPT-2 code by construction (properties of `clip_reports` + `run`; adversarial search and brute force in `num/r4_check.out`, `num/r4_exact.out`). **Small net: no evidence** — small-net COVER is unclipped (addendum item 8). |
| participation law (R4.4, R4.5) | from the code's constants; exact enumeration |
| R4.5 M0 assumptions (quadratic, constant η) | model; GPT-2 curvature spectrum (h) unmeasured, η_t decays |
| R4.6 spherical noise | unmeasured; minibatch noise is anisotropic |
