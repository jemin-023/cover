# Claim E.R4 — bounded influence of one client (clipped FedNova-uniform, as coded) — statement

Owner: prover-2. Status (self-assessed): **DRAFT-PROOF** for R4.1–R4.4 and Lemma R4.6 (deterministic / elementary);
**DRAFT-PROOF at first order (η → 0)** for Prop R4.5. Proof: `E.R4_proof.md`. Numerics: `num/r4_check.{py,out}`.

## Symbol table
| symbol | meaning |
|---|---|
| l, R_l, n = \|R_l\| | block, set of clients that reported block l this round, its size |
| y_k (= y_{k,l}) | client k's step-normalised report, y = −(θ_end − θ_t)/(η_t a_k) |
| n_k = ‖y_k‖ | Frobenius norm over the whole block (fedlora.clip_reports) |
| w_k = π_k / Σ_{j∈R_l} π_j | FedNova-uniform weight (uniform 1/n on GPT-2) |
| c | clip level (CLIP_KAPPA = 2); cap = c · med_{j∈R_l} n_j (numpy median: mean of the two middle values for even n) |
| ω_k = w_k min(1, cap/n_k) | effective weight; clipped aggregate A = Σ_{R_l} ω_k y_k; Δ_l = −η_t τ_eff A; θ_l ← θ_l + η_s m_l, m_l = β m_l + Δ_l |
| o_(1) ≤ … ≤ o_(n−1) | the OTHER reporters' norms (all of R_l except k), sorted |
| M_hi, M_lo | sup and inf over n_k ∈ [0, ∞) of the median: n = 2q+1: M_hi = o_(q+1), M_lo = o_(q); n = 2q (q ≥ 2): M_hi = (o_(q) + o_(q+1))/2, M_lo = (o_(q−1) + o_(q))/2; n ≤ 2: M_hi = ∞ |
| ρ_{k,l} = π_k E[1{k∈R_l} / Σ_{j∈R_l}π_j] | participation share (objective weight at first order) |

## Assumptions
None beyond the code for R4.1–R4.4 (they are deterministic statements about one round of `clip_reports` + the block
update in `run`, for every realisation of the reports and every c > 0). Prop R4.5 additionally: A1 participation,
crash and step counts independent across clients and of SGD noise (true by construction in `run`); A2 first order in
η (E[y_k | θ, a_k] = ∇_lF_k(θ) + O(η a_k)). Lemma R4.6: A3 noise law spherically symmetric, cap fixed (independent of
the noise).

## Statements
**R4.1 (own contribution, exact worst case).** Fix block l, R_l with n reporters, the other reports, and c > 0.
- n ≥ 3: sup_{y_k} ‖ω_k y_k‖ = w_k · c · M_hi, attained for every ‖y_k‖ ≥ max(o_(q+1), c·M_hi) (o_(q+1) the upper index
  in M_hi). M_hi is a function of the others' norms only, so no client can raise its own term above w_k c M_hi.
- n ≤ 2: sup_{y_k} ‖ω_k y_k‖ = ∞ for **every** c > 0 (n = 1: cap = c n_k; n = 2: cap = c(n_k + o_(1))/2, which grows with
  n_k; with c = 2 the clip never binds: cap ≥ max norm). Clipping gives no protection when ≤ 2 clients report a block.

**R4.2 (sensitivity of the round's update to one client).** For n ≥ 3,
```
2 w_k c M_hi  ≤  sup_{y_k, y'_k} ‖A(y_k) − A(y'_k)‖  ≤  2 w_k c M_hi + (1 − w_k) c (M_hi − M_lo),
```
the left side attained by y_k = L u, y'_k = −L u, L large; the extra right-hand term is the client's leverage on the
cap of the others. For n ≤ 2 the sup is ∞. In parameter units multiply by η_t τ_eff (one round, before momentum).

**R4.3 (coalitions / breakdown of the median).** A set C ⊂ R_l of m reporters can make ‖A‖ unbounded iff
m ≥ ⌈n/2⌉. If m ≤ ⌈n/2⌉ − 1, then ‖Σ_{j∈C} ω_j y_j‖ ≤ (Σ_{j∈C} w_j) c M_hi^{(−C)}, with M_hi^{(−C)} := the median of the
honest norms padded with m copies of +∞ (finite). GPT-2 (K = 5): one client is bounded whenever n ≥ 3; two clients
break every block with n ≤ 4; three break n = 5. Top-only lower blocks have n ≤ 3, so two strong clients suffice.

**R4.4 (how often the clip is void on GPT-2, exact from the participation law).** Report probabilities (addendum
items 1, 4): COVER (1, .8978, .792, .5344, .3805), top-only (1, .8978, .792, .5550, .4250). Client 0 always reports.
P(n ≤ 2 in a block, per round) = **0.0942** for every block under COVER, 0.0848 for top-only's top blocks, **0.2890**
for top-only's lower blocks. In those rounds the aggregate is an unclipped average and R4.1's bound is ∞.

**Prop R4.5 (long-run weight: the availability channel survives FedNova-uniform and the clip).** Under A1–A2 the
unclipped mean-field direction of block l is −η_t τ_eff Σ_k ρ_{k,l} ∇_lF_k(θ) + O(η²): the first-order objective is
Σ_k ρ_{k,l}F_k, not F_π. GPT-2, COVER (all blocks): ρ = (**0.298**, 0.256, 0.217, 0.136, **0.093**) vs π = 0.2 each — the
always-on client has 1.49× its target weight, the weakest 0.47×. Top-only: top blocks (0.292, 0.251, 0.213, 0.140,
0.104), lower blocks (0.392, 0.330, 0.278, 0, 0). FedNova-uniform removes the step-count channel (first order), not
the availability channel; clipping does not remove it either (it only rescales by factors ≤ 1, Lemma R4.6).

**Lemma R4.6 (the clip shrinks noisy reports: a quiet down-weighting channel).** If ξ has a spherically symmetric law
and C > 0 is fixed, then E[P_C(μ + ξ)] = γ μ with γ ≤ 1, where P_C(y) = y·min(1, C/‖y‖) is the projection onto the
C-ball; γ < 1 when P(‖μ + ξ‖ > C, ⟨μ + ξ, μ⟩ > 0) > 0. Hence a client whose report is noisier (fewer steps, a_k = 1–3 for
GPT-2's weak clients vs 10–40) is shrunk more in expectation, and its first-order objective weight becomes
∝ ρ_{k,l}γ_k with γ_k smaller for weak clients. MC (`num/r4_check.out` Part 3): γ from 0.51 to 1.00 across regimes.

## What this does NOT claim
No bound on influence accumulated over rounds through the closed-loop dynamics (only the one-round impulse; the
momentum buffer carries it with total open-loop weight η_s/(1−β) in θ); no robustness against a client who
manipulates its step count or availability; Lemma R4.6 is for a fixed cap, while the code's cap depends on the
client's own norm through the median (exact only for the leave-one-out cap); no statement that clipping improves
F_π.

## Empirical status
| item | status |
|---|---|
| R4.1–R4.4 | hold for the GPT-2 code by construction (they are properties of `clip_reports` + `run`, checked by adversarial search, `num/r4_check.out` Part 2). Small net: **no evidence** — small-net COVER is unclipped (addendum item 8). |
| participation law (R4.4, R4.5) | from the code's constants (AVAIL, MIDDROP, TAU, C_RATIO); exact enumeration. |
| A2 first-order | unmeasured on GPT-2 (local drift with a_k up to 40 steps at η = 0.2 is not obviously small). |
| A3 spherical noise | unmeasured; minibatch noise on GPT-2 is anisotropic. |
