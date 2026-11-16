# Claim E.IMP — a departed unique-domain client cannot be recovered by coverage of the others — statement

Owner: prover-2. Status: **DRAFT-PROOF** (M0, any prior); Gaussian evaluation exact. Proof: `E.IMP_proof.md`.
Relation to existing text: `02_math/07` §7.6 ("Departure of a unique client… Thm 7.1s does not apply to it as stated:
its reports from before it left are in the history") and `06` §6.1 Remark 6.1 (identifiability). This claim conditions
on those pre-departure reports explicitly.

## Symbol table
| symbol | meaning |
|---|---|
| k, t_dep | the departing client and its departure round (exogenous); it sends nothing at rounds ≥ t_dep |
| F_j(θ) = ½θᵀH_jθ − b_jᵀθ | M0 objectives; b_j gradient offsets (B.1 notation), H_j known (granted) |
| O_k | rows (blocks) client k's oracle evaluates: all blocks if covered/strong, top blocks if top-only |
| ỹ_{k,s} | client k's s-th pre-departure report minus its known θ-dependent part: in M0 a report from start point θ with a steps is y = U_aθ + V_ab_{k,O} + (noise), U_a, V_a deterministic (H_k, η, a), and ỹ := y − U_aθ |
| 𝒵_k | σ(ỹ_{k,s}, step counts a_{k,s}, participation times, s < t_dep): what k's reports say about b_k; its law does not depend on any other client |
| 𝒢_dep | σ(b_{−k}, Ξ_{−k}, 𝒵_k): every other client's parameters and randomness, granted, plus k's own pre-departure reports |
| Σ_post,k | Cov(b_k \| 𝒵_k) |

## Assumptions
- C1 (M0, known curvature) as B.1 A1; H_π ≻ 0.
- C2 (unique domain) b_k is independent of (b_{−k}, Ξ_{−k}) — no other client carries information about it.
- C3 (exogenous departure and participation) t_dep, k's participation times, step counts and k's oracle noise
  ξ^{(k)} are independent of b_k and of each other's unknowns; the noise enters additively,
  oracle output = (H_kθ − b_k)_{O_k} + ξ, E[ξ | past, b] = 0.
- C4 (any server rule) iterates/outputs are measurable functions of the history (B.1 A6), at any round, including
  t → ∞ after departure; other clients may use any allocation (any coverage, any steps).

## Statements
**IMP.1 (floor, any prior).** For every server rule, every allocation of the other clients, every round t (in
particular every t ≥ t_dep) and every ℋ_t-measurable θ̂:
```
E‖∇F_π(θ̂)‖²   ≥  π_k² · E tr Σ_post,k ,
E[F_π(θ̂) − F_π*] ≥  ½ π_k² · E tr(H_π^{-1} Σ_post,k) ,
```
and the right-hand sides depend on nothing that happens at or after t_dep and on nothing the other clients do:
not their coverage, their step budgets, their participation, nor the number of later rounds.

**IMP.2 (equality).** The rule θ̂ = H_π^{-1}(Σ_{j≠k}π_jb_j + π_kE[b_k | 𝒵_k]) attains both (it is 𝒢_dep-measurable, and is
approached as the other clients' information accumulates). In M0 this is "memory of the departed client's posterior
mean, used forever": with H known, memory never goes stale. The loss in nonlinear models (06 §6.7) is an additional,
model-dependent staleness term, not part of this floor.

**IMP.3 (Gaussian evaluation; what coverage *before* departure buys).** If b_k ~ N(m_k, Σ) and, at first order in η,
each pre-departure report is an unbiased observation of b_{k,O_k} with covariance σ²I/a (a = its step count), then
with n_k := total steps client k ran before t_dep (on its trained blocks),
```
Σ_post,k = Σ − Σ_{·O}(Σ_{OO} + (σ²/n_k) I)^{-1} Σ_{O·}        (O = O_k).
```
- k top-only before departure (O = top): the lower block keeps Σ_post,ℓℓ ⪰ Σ_{ℓ|t} = Σ_{ℓℓ} − Σ_{ℓt}Σ_{tt}^+Σ_{tℓ} for every
  n_k; as n_k → ∞, Σ_post → [[Σ_{ℓ|t}, 0], [0, 0]]. The floor is ≥ π_k² tr Σ_{ℓ|t} = π_k² r_k D_ℓ τ²_{low,k} (B.1 notation)
  forever, whatever the others do.
- k covered before departure (O = all blocks): Σ_post ⪯ (σ²/n_k)I, so the floor is ≤ π_k²Dσ²/n_k and → 0 only as the
  pre-departure work n_k → ∞.
**Coverage of the departing client itself, while it is present, is the only allocation lever; coverage of the
others is worth exactly nothing for it** (this is the precise sense of "coverage cannot recover a unique departed
client").

**IMP.4 (what the coded algorithms do after departure: the value of memory).** FedNova and COVER as coded drop k
from the renormalisation; in M0 (unclipped, E.R3 assumptions) their post-departure mean-field fixed point θ°' =
G'^{-1}Σ_{j≠k}ρ'_jP̄_jH_jθ_j is a function of the other clients' parameters only. Hence
```
E‖∇F_π(θ°')‖² ≥ π_k² tr Cov(b_k) = π_k² E tr Σ_post,k + π_k² E‖E[b_k|𝒵_k] − E b_k‖² ,
```
i.e. the coded algorithms' stationary mean pays the prior variance of the departed client's offset; the floor IMP.1
pays only its posterior variance; the difference is exactly the information the client sent before leaving
(law of total variance). This is for the stationary *mean* θ°'; the same bound for the stochastic iterate θ_t as
t → ∞ additionally needs mean-square stability of the recursion (not proved here).

Sketch side channel (addendum item 5): with `sketch="all"` client k's step-0 full-depth gradient enters the frozen
A; count it as one more pre-departure report in 𝒵_k (the theorem is unchanged; Σ_post,k shrinks accordingly).

## What this does NOT claim
Nothing for non-quadratic models (where pre-departure reports go stale as θ moves — 06 Prop 6.2 — so the true floor is
higher), nothing when the domain is shared (C2 fails: a covered same-domain client then *does* reduce the floor),
no claim that memory-based recovery works in practice (06: it failed on the small net), and no statement about how
COVER compares with FedNova on the departed client (empirical, D1 / world L).

## Empirical status
| assumption | status |
|---|---|
| C1 | model (GPT-2 non-quadratic) |
| C2 unique domain | world X: each client is its own domain (by construction of `make_world` X); world L (small net): the departing client's domain is unique by construction (07 §7.6, WORKLOG D1) — *by design*, not measured |
| C3 | true by construction in the simulators (participation/crash independent of data); departure in world L is scheduled, exogenous |
| first-order report model (IMP.3) | unmeasured on GPT-2 |
