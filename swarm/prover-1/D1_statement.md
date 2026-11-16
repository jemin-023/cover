# D.1 — Stability of COVER as coded: amplification factor, mean-square region, finite-time excursions, clipping

Status (self-assessed): (a) **DRAFT-PROOF** (exact algebra from the code); (b) **DRAFT-PROOF** (exact in the scalar /
commuting model, sufficient in general via A1.M0 Lemma 6–7); (c) **DRAFT-PROOF** for the exact formula, the numbers are
model computations; (d) **HEURISTIC** account of the GPT-2 frequency (the curvature h of GPT-2 lower blocks is unmeasured).
Proof: `D1_proof.md`. Checks: `checks/check_ms_sympy.py`, `checks/check_d1.py` (+ `.out`), `checks/law.py`.

## Symbols (as A1.M0, plus)
| symbol | meaning |
|---|---|
| x = ηh | local-lr-scaled curvature of a direction shared by all clients (common eigenvector v, H_k v = h v) |
| φ_a(x) | (1 − (1 − x)^a)/a: per-step-average progress of an a-step local run along v, per unit error, times η |
| α_t | effective server step η_s η_t τ_eff (η_t = 0.2/(1+t/20) in the code) |
| A_t(x) | per-round server curvature along v divided by η: Σ_{k∈R_t} w_k φ_{a_k}(x)/η, so α_tA_t = η_s τ_eff Σ_{R_t} w_k φ_{a_k}(x_t) |
| A^c_t(x) | clipped analogue: φ_{a_k} replaced by min(φ_{a_k}(x), c·median_{j∈R_t} φ_{a_j}(x)) |
| m_1(x), v_1(x) | mean and variance of τ_eff Σ_{R} w_k φ_{a_k}(x) over the round law (η_s = 1) |

## Model (scalar direction of M0)
M0 with A1–A5 of A1.M0, and additionally **A8 (shared direction)**: a unit vector v with H_k v = h v for all k, and
e_t := ⟨v, θ_t − θ̄⟩ (so the dynamics of e_t decouple: commuting case along v). **A9 (signal regime, only for clip
statements):** the reports' v-components are dominated by the error term, i.e. the heterogeneity offset ⟨v, θ̄ − θ_k⟩ and the
noise are negligible relative to e_t; exactly true for the noiseless homogeneous direction (θ_k − θ̄ ⊥ v, σ = 0), which is
the model used for all clip and excursion numbers. The block is a single block (per-block clip acts on v alone).

## Statement
**(a) Amplification factor (exact, from the code).** Client k's contribution to the server update is
η_s τ_eff w_k ỹ_{k,l} η = η_s w_k (τ_eff / a_k) · raw_{k,l}, raw = −(local displacement). Relative to applying its own local
displacement with weight w_k, a report from a_k steps is multiplied by **τ_eff / a_k = 15.2 / a_k** on GPT-2: 15.2, 7.6, 5.07
for a = 1, 2, 3 (weak or crashed), 0.38, 0.76, 1.52 for a = 40, 20, 10. Along v: the server's per-round curvature is
α_tA_t = η_s τ_eff Σ_{R_t} w_k φ_{a_k}(x_t); at x = 1 (one local step reaches the client optimum) φ_a(1) = 1/a, so
α_tA_t = η_s Σ_{R_t} w_k (τ_eff/a_k), **exactly the w-weighted mean amplification factor**. The weak/strong ratio of
contributions is φ_1(x)/φ_40(x) = 40x/(1 − (1−x)^40) (≈ 40x for x ≳ 0.1): strong clients' reports saturate through local
progress, 1–2-step reports do not.
**(b) Mean-square stability region (frozen η).** Along v, with A_t i.i.d. (A4): the heavy-ball error is mean-square stable
iff |β| < 1, 0 < αĀ < 2(1+β) and α² Var(A)(1+β) < αĀ(1−β)(2(1+β) − αĀ). Equivalently, in the server step,
  **η_s < η_s*(x, β) := 2(1 − β²) m_1(x) / ( (1+β) v_1(x) + (1−β) m_1(x)² )**   (the first two conditions are then implied).
In effective-step units α_eff Ā = η_s m_1/(1−β): stable iff α_eff Ā < 2(1+β)/((1+β)κ_A + 1 − β), κ_A := v_1/m_1² (relative
variance of the random curvature). For β = 0 this is η_s < 2E[A]/E[A²]: **the MS threshold is set by the size of the most
amplified configurations, not by their frequency** (if A = X with prob p and ≈ 0 otherwise, 2E A/E A² = 2/X for all p).
For general (non-commuting) M0 the sufficient condition is A1.M0 (d): ρ̄ < 1 and N_1 = α²‖E[E_tΓ_1E_t]‖ < 1, with
Γ_1 = γ_1(Ā), γ_1(λ) = (1+β)/((1−β)αλ(2(1+β) − αλ)); it reduces to the scalar condition per direction in the commuting case.
Clipped (A9): the same with m_1, v_1 computed from A^c (exact under A9). Values for the GPT-2 law (checks/check_d1.out):

| x = ηh | COVER β=0 / .5 / .9 | COVER-clip | FedNova lower block (clients 0–2) | FedNova-clip lower |
|---|---|---|---|---|
| 0.25 | 1.29 / 1.65 / 0.95 | 1.46 / 1.82 / 0.98 | 2.25 / 3.02 / 2.09 | 2.34 / 3.24 / 2.52 |
| 0.5 | 0.82 / 0.93 / 0.39 | 1.14 / 1.21 / 0.45 | 1.92 / 2.27 / 1.06 | 2.18 / 2.86 / 1.79 |
| 1.0 | 0.51 / 0.49 / 0.16 | 0.89 / 0.79 / 0.23 | 1.51 / 1.43 / 0.46 | 2.01 / 2.36 / 1.09 |
| 1.5 | 0.37 / 0.31 / 0.09 | 0.76 / 0.61 / 0.16 | 1.19 / 0.96 / 0.26 | 1.83 / 1.92 / 0.72 |
(entries: η_s*(x, β); the tuned LM grid uses η_s ∈ {1, 0.3, 1, 0.1} with β ∈ {0, .5, .5, .9}.)
**(c) Finite-time excursion (exact in the scalar model, any schedule).** Along v, noiseless, from rest (e_{t−1} = e_t), one
round multiplies the error by (1 − α_tA_t); for β = 0, e_T = Π_{t<T}(1 − α_tA_t) e_0 exactly, and for β > 0
(e_{T}, e_{T−1}) = Π_t T_t (e_0, e_0) with T_t = [[1+β−α_tA_t, −β],[1, 0]]. Rounds are independent (A4), so
  P(some round t < T has a one-round overshoot factor ≥ G) = 1 − Π_{t<T}(1 − p_t(G)),  p_t(G) := P(α_tA_t(x_t) ≥ 1 + G),
computable exactly from the round law. Example (x = 1, η_s = 1): R = {0, 4} with a_4 = 1 has α_tA_t = 15.2·(½·1/40 + ½·1)
= 7.79 (factor 6.8 on the error, 46 on the loss along v) and probability 0.00236 per round; the clip cannot act there
(|R| = 2, c = 2). Monte-Carlo over the coded T = 40 schedule η_t = η_0/(1+t/20), x_t = η_t h, P(max_t |e_t|/|e_0| > 10):

| x_0 = η_0 h | arm | (1,0) | (.3,.5) | (1,.5) | (.1,.9) | median |e_T/e_0| at (1,.5) |
|---|---|---|---|---|---|---|
| 1.0 | COVER | 0.549 | 0.000 | 0.565 | 0.000 | 2.4e−2 |
| 1.0 | COVER-clip | 0.005 | 0.000 | 0.009 | 0.000 | 2.0e−5 |
| 1.0 | FedNova lower | 0.000 | 0.000 | 0.000 | 0.000 | 1.5e−6 |
| 1.5 | COVER | 0.723 | 0.000 | 0.872 | 0.000 | 2.4e+1 |
| 1.5 | COVER-clip | 0.013 | 0.000 | 0.022 | 0.000 | 3.9e−5 |
| 1.5 | FedNova lower | 0.001 | 0.000 | 0.002 | 0.000 | 1.9e−6 |
**(d) Account of the GPT-2 observations (HEURISTIC).** If the lower blocks have a direction with η_0h ≈ 1–1.5 that all
clients share (unmeasured): unclipped COVER at an undamped step diverges systematically (median growth at (1,.5), x_0 = 1.5)
— LM1 smoke test (F_π 11.5 at round 5); unclipped COVER at (0.3, 0.5) is stable — LM1's tuned step; COVER-clip at (1, 0.5)
has a rare *transient* excursion (≈ 1–2 % per run here, with recovery: median |e_T/e_0| ≈ 1e−5) — LM2's single transient
excursion in 30 runs; FedNova at (1, 0.5) is stable. Excursions are early because x_t = η_t h decays with η_t.
**Why the clip helps, and where it cannot.** Clipping at c×median replaces φ_{a_k} by min(φ_{a_k}, c·median φ). It binds
exactly when the amplified reports are a minority of R_l (Lemma 9(iii) of A1.M0): then the cap is set by saturated
long-run reports and α_tA_t drops (x = 1: P(α_tA_t > 3) per round 0.386 → 0.090). It never binds when |R_l| ≤ 2 (c = 2),
nor when amplified reports are at least half of R_l (e.g. R = {0, 3, 4}, or several crashed short runs): these configurations
carry the residual excursion risk (at x = 1 the clipped αA still reaches 12.2 in rare |R| = 5 configurations with crashed
strong clients).

## What this does NOT claim
No statement about which curvatures GPT-2 has (x unmeasured), about non-shared or multi-block directions with per-block clip
(only the scalar single-block model is exact), or about the noise-dominated regime of the clip (A9 excludes it). The
numbers in (c)–(d) are model computations, not GPT-2 measurements. The 1-in-30 match is qualitative.

## Empirical status
| assumption | status |
|---|---|
| A1–A5 | as in A1.M0 |
| A8 shared direction | unmeasured (on GPT-2 the client Hessians are not simultaneously diagonalisable in general) |
| A9 signal regime | unmeasured; WORKLOG LM1 smoke test measured report norms at layer 0: strong ≈ 0.06 vs weak 0.41–2.2 (ratio consistent with A9 during a blow-up, not a test of it) |
| x = η_t h ∈ [0.5, 2) for some lower direction | unmeasured; local-lr probe (lr 0.3 marginal, ≥ 1 diverges) makes η_0Λ of order 0.2–2 plausible |
