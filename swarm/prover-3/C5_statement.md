# Claim C.5 — KOMA: Kalman-gain Offset-Memory Aggregation (prover-3)

Status: theorems **DRAFT-PROOF** (A, B, C, D(i)–(iii)); D(iv) SKETCH. **Method claim: FAILED its pre-registered Stage-1
screen** (`C5_decision_rule.md`, `C5_check_output.txt`): in exact M0 it is 1.32× COVER-with-precision-weights on S1 and 1.26×
smoothed-FedVARP on ADV03. KOMA is NOT proposed as a new method. The theorems stand as lemmas (tilt-freeness of
any metadata-gain memory in M0-lin; the gain law n/(n+λ*)). Open gaps at the end.

## Symbols
| symbol | meaning |
|---|---|
| K, k, π_k | clients, objective weights; π̃^g = π renormalised over the clients capable of reporting block g (= π when every client can report g) |
| g, P_g, d_g | blocks (GPT-2 M0 caricature: g = T top, g = B lower), coordinate projector, block size |
| R_g, n_{g,k} | reporters of block g this round, steps client k ran on block g (the code's reported step count; after rounding and crash) |
| y_{k,g} | client k's block-g report (the code's −Δ/(η·steps)); in M0-lin y_{k,g} = P_g∇F_k(θ_t) + n_{k,g}, Cov(n_{k,g} | n) = P_gΣ_kP_g / n_{g,k} |
| d_{k,g} | KOMA server memory (block-g size, one per capable client): estimate of client k's block-g gradient offset |
| λ ≥ 0 | KOMA's single hyper-parameter (= σ²/prior offset variance); gain K(n) = n/(n+λ) |
| w_{k,g} | fresh weights over R_g: w ∝ K(n_{g,k}) ('prec') |
| γ_k | P∇F_k(θ*) = H_k(θ* − θ_k), the client gradient offset at the optimum (Σ_k π_k γ_k = 0) |
| ε | probe rate of the 'ts' allocation (A2.M0 `step_sequences(arm="ts", lam=ε)`); ε = 1 is the COVER allocation |
| q | per-round variance of the offset increment in the local-level model (Theorem C) |
| N_g | Σ_{k∈R_g} n_{g,k} (total steps on block g in a round); U^g = E[1/N_g]; V^g = E Σ_k (w^g_k)²/n_{g,k} for the code's weights |
| h, R_HB, κ, 𝓡, ν^g, C^g | as in `A2M0_statement.md` (H = hI case; R_HB = (1−β)(2(1+β) − αh)/(αh(1+β)), α = η_sητ_eff) |

## The rule (KOMA), per round t and block g with R_g ≠ ∅
  K_k = n_{g,k}/(n_{g,k} + λ),  w_k = K_k / Σ_{j∈R_g} K_j  (k ∈ R_g),
  Ĉ_g = Σ_{k∈R_g} w_k (y_{k,g} − d_{k,g}),                       (fresh, de-offset common-gradient estimate)
  D_g = Ĉ_g + Σ_k π̃^g_k d_{k,g},                                  (server direction → the code's heavy ball, unchanged)
  d_{k,g} ← d_{k,g} + K_k (y_{k,g} − Ĉ_g − d_{k,g})  for k ∈ R_g,  then  d_{·,g} ← d_{·,g} − Σ_k π̃^g_k d_{k,g}  (gauge).
R_g = ∅: block untouched (code rule). Memories start at 0. Allocation: COVER (ε = 1) or probe allocation ε ∈ (0, 1).
**Special cases (exact identities):** λ = 0 with π-weights and no anchor (residual y − d instead of y − Ĉ − d, no
gauge) is FedVARP (checked: identical exact moments, `C5_check_output.txt` header); the anchored rule with λ = 0 is a
gauge-fixed FedVARP on residuals.
**Cost.** Client compute and communication: identical to COVER (same allocation, same report). Server: K·d extra
floats (one block-size memory per client and block — for the lower block this is "per-client memory of lower-block
size"; total equal to MIFA/FedVARP/SCAFFOLD's server table) and O(K d) extra flops per round. Not the same server
memory as COVER (COVER has none).

## Assumptions
- A1 F_k = ½(θ−θ_k)ᵀH_k(θ−θ_k), H_k symmetric PSD, H_π PD. **Heterogeneous H_k allowed except in Thm D.**
- A2 Additive step noise ξ, mean 0, covariance Σ_k, independent across steps/clients/rounds and of participation.
- A3 Participation, rounding and crash exactly as coded, independent of the state; allocation 'ts'(ε), ε ∈ (0, 1].
- A7 M0-lin: y_{k,g} = P_g H_k(θ_t − θ_k) + n_{k,g} (start-point gradient; A2.M0 A7).
- A5′ Mean-square stability of the KOMA round map: ϱ₂ = spectral radius of E[𝒜⊗𝒜] < 1 (𝒜 = round map on
  x = (θ, m, d)); computed exactly for every reported configuration (`rho2` column). A5′ forces every client to
  report every block with positive probability (otherwise a frozen memory has eigenvalue 1), hence ε > 0.
- A8 (Thm D only) H_k = hI for all k. A9 (Thm D only) some client reports every block every round (GPT-2: client 0).
- A10 (Thm D(iii) only) random effects on offsets as in A2.M0 Cor 3 (τ²_g, σ²_g per block).
- A11 (Thm C only) local-level offset model: scalar coordinate o_{t+1} = o_t + u_t, Var u_t = q, independent; a
  report at round t occurs w.p. r with n ~ P(n | report), observation o_t + v_t, Var v_t = σ²/n; all independent.

## Statements
**Theorem A (no participation tilt; mean fixed point is the optimum).** Under A1–A3, A7, A5′, for every λ ≥ 0, every
ε ∈ (0, 1], with or without the anchor, and for any fresh weights that depend only on the round's participation metadata
(R, n) and sum to 1 over R_g: lim_t E θ_t = θ*, lim E m_t = 0, lim E d_{k,g} = P_gγ_k (anchored, gauge-fixed rule),
resp. P_g∇F_k(θ*) = P_gγ_k (unanchored). Hence the stationary bias² is 0. The statement uses no estimated input.

**Theorem B (exact stationary error).** Under A1–A3, A5′ (exact M0 or M0-lin): x_{t+1} = 𝒜_t x_t + 𝒜^Θ_t Θ + 𝓛_t n_t
with (𝒜_t, 𝒜^Θ_t, 𝓛_t) iid finite-valued functions of the round's metadata; with B = (I − E𝒜)^{-1}E𝒜^Θ,
S_xΘ = B S_ΘΘ and S_xx the unique solution of
  S_xx = E[𝒜 S_xx 𝒜ᵀ] + E[𝒜 S_xΘ 𝒜^Θᵀ] + E[𝒜^Θ S_Θx 𝒜ᵀ] + E[𝒜^Θ S_ΘΘ 𝒜^Θᵀ] + E[𝓛 V 𝓛ᵀ],
  lim E F_π(θ_t) − F* = ½ tr(H_π C S Cᵀ),  C = [I_θ, 0, 0, −T*],  θ* = T*Θ,  S = [[S_xx, S_xΘ],[S_Θx, S_ΘΘ]];
by Theorem A (M0-lin) this equals the variance alone. (`pp_engine.stationary`; finite-T: `pp_engine.transient`.)

**Theorem C (optimal noise-dependent gain).** Under A11, among memory recursions ô ← ô + 1_report K(n)(z − ô) with a
deterministic gain function K: ℕ → ℝ and E[1_report K] > 0, the stationary prior MSE V⁻(K) =
(q + E[1 K(n)² σ²/n]) / E[1 K(n)(2 − K(n))] is minimised **uniquely** by
  K*(n) = n/(n + λ*),  λ* = the unique root in (0, ∞) of  Σ_n P(report, n) · n/(n + λ) = λ q/σ²,
with minimum V⁻* = σ²/λ*. For q = 0 there is no root: V⁻ → 0 as K → 0 (infinite memory is optimal). One-step and
two-step reports get the smallest gains: K*(1) < K*(2) < … . Given prior errors that are uncorrelated across clients,
the BLUE of the common gradient from the de-offset reports y_k − d_k has weights ∝ 1/(σ²/n_k + σ²/λ_k) ∝ λ_k K*(n_k)
(∝ K*(n_k) for a common λ): KOMA's 'prec' weights.

**Theorem D (stationary comparison in the common-curvature random-effects model).** Assume A1–A3, A7–A10, A5′,
H = hI, constant η.
(i) The known-offset rule D_g = Σ_{R_g} (n_{g,k}/N_g)(y_{k,g} − P_gγ_k) has stationary excess, exactly,
  E_∞(ε) = (1/(2hR_HB)) Σ_g d_g σ²_g U^g(ε),   U^g = E[1/N_g]   (no τ² term, no bias).
(ii) E_COVER − E_∞(1) = (1/(2hR_HB)) Σ_g d_g [ τ²_g (R_HB ‖ν^g − π‖² + tr C^g) + σ²_g (V^g − U^g) ] ≥ 0, and
V^g ≥ U^g with equality iff the code's weights are ∝ n_{g,k} a.s. (GPT-2 law: never).
(iii) E_top − E_∞(ε) = (1/(2hR_HB)) Σ_g d_g [ τ²_g (R_HB ‖ν^g_top − π‖² + tr C^g_top) + σ²_g (V^g_top − U^g(ε)) ];
as ε → 0, U^g(ε) → U^g_top ≤ V^g_top, so the margin is ≥ the τ²-term of top-only minus o(1).
(iv) [SKETCH, numerical] KOMA_λ(ε) → E_∞(ε) as λ → ∞ (for q = 0 the offsets are constant and the Kalman optimum is
infinite memory). NOT yet checked numerically (the λ = 128, 512 runs were stopped; in the screen the excess falls monotonically in λ up to 32 on every instance, consistent with but not evidence of the limit).

## What this does NOT claim
No dominance theorem against FedVARP (only exact numerics); nothing about exact M0 with local drift (Theorem A fails
there: the reports' drift bias E[K G_k] ≠ E[K]H_k gives bias of order η n ‖H‖² — measured in the drift runs); nothing
for ε = 0; the λ → ∞ floor is a stationary statement and is useless at T = 40 (memory too slow); Theorem C is optimal
for the per-round offset MSE in a local-level model, not for the excess (they coincide only in a quasi-static regime);
q (hence λ*) is not observed directly — λ is tuned on the grid in all numerics (an innovation-variance estimator is
proposed in the report, not implemented); nothing on GPT-2 / small nets.

## Empirical status of assumptions (GPT-2 X/H/S1)
A1 violated (non-quadratic) · A2 unmeasured · A3 measured (code-exact) · A7 unmeasured (drift size unknown) · A5′
computed per M0 instance, unmeasured on GPT-2 · A8 unmeasured, almost surely violated (Thm A does not need it) ·
A9 holds by construction · A10 assumed, inputs are start-point proxies M\* · A11 a model, unmeasured.

## Open gaps
1. Proof of D(iv) (singular perturbation as K → 0). 2. A FedVARP closed form (needed for a comparison theorem with
explicit margin against FedVARP). 3. Drift-aware variant (gain/weights correcting E[G_k | n]). 4. Server-side
estimator of λ and its guarantee. 5. MC cross-check of the rule implementation beyond its FedVARP special case.
