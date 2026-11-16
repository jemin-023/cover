# Claim C.1 — crossover: when does coverage pay? (prover-3)

Status: **DRAFT-PROOF** for the stationary statement in model M0-lin-RE (Thm C1, Cor C1a); **numerical (exact)
evaluation, no theorem** for the finite-T = 40 statement (C1-T40). Uses A2.M0 (Thm 2, Cor 3, Cor 4).

## Symbols (in addition to A2M0_statement.md)
| symbol | meaning |
|---|---|
| τ²_l, σ²_l | per-coordinate between-client gradient heterogeneity and per-step (minibatch) gradient-noise variance of block l (the repo's `tau2`/`noise`, `fedlora.tau2`) |
| T2_low, T2_top, S2_low, S2_top | Σ of τ²_l (σ²_l) over lower blocks (GPT-2: 0–9) and top blocks (10–11) |
| ν^g_arm, C^g_arm, V^g_arm | participation moments of group g under an arm (exact finite sums; `crossover.part_moments`) |
| δ_ν | ‖ν^B_top − π‖² − ‖ν_COVER − π‖² (lower-block coverage bias coefficient) |
| δ_C | tr C_COVER − tr C^B_top (extra participation noise per unit heterogeneity) |
| ΔV_B, ΔV_T | V_COVER − V^B_top, V_COVER − V^T_top (extra gradient noise per unit σ²) |
| Δ | stationary E F_π − F* of COVER minus that of top-only FedNova, same (η, η_s, β) |

## Assumptions
A1–A4, A7–A10 of A2.M0 (quadratic, additive noise, exact participation law, constant η, M0-lin reports, common H, an
always-reporting full-depth client, random effects on gradient offsets) and **C-A1**: H = hI (isotropic curvature;
general H gives the trace form of Cor 3, Remark C1b). Stability |β| < 1, 0 < αh < 2(1+β).

## Theorem C1 (exact crossover in M0-lin-RE)
With D_b coordinates per block,
  Δ = (D_b/(2h R_HB)) · [ Σ_{l low} τ²_l (δ_C − R_HB δ_ν) + Σ_l σ²_l ΔV_{g(l)} + Σ_{l top} τ²_l (R_HB Δ‖ν^T−π‖² + Δ tr C^T) ].
Hence, if R_HB δ_ν > δ_C, **coverage pays (Δ < 0) iff T2_low > H***, with
  **H* = [ S2_low ΔV_B + S2_top ΔV_T + T2_top (R_HB Δ‖ν^T − π‖² + Δ tr C^T) ] / (R_HB δ_ν − δ_C).**
Equivalently, coverage pays iff R_HB > R* := [T2_low δ_C + S2_low ΔV_B + S2_top ΔV_T + T2_top Δ tr C^T] /
[T2_low δ_ν − T2_top Δ‖ν^T−π‖²] (when the denominator is positive). Leading order for small αh:
R_HB ≈ 2/(α_eff h), α_eff = α/(1−β), so H* ≈ (α_eff h/2)(S2_low ΔV_B + S2_top ΔV_T)/δ_ν.

## Corollary C1a (GPT-2 participation law, exact numbers; `C1_check_output.txt`)
For K = 5, π uniform, p = (1,.9,.8,.6,.5), q = (0,.05,.1,.3,.3), s = (40,20,10,4,2), weak {3,4}, ρ = 0.703546:
δ_ν = 0.11136, δ_C = +0.01739, ΔV_B = +0.02685, ΔV_T = +0.00838, Δ‖ν^T−π‖² = +0.00426, Δ tr C^T = +0.00146,
COVER's own participation bias ‖ν − π‖² = 0.02855 (ν_COVER = (.298,.256,.217,.136,.093)).
With the measured start-point (τ²_l, σ²_l) (mean of 12 seeds, `code/results/lm/tau_start.jsonl`):
| world | T2_low/ΣS2 | R* (coverage pays iff R_HB > R*) |
|---|---|---|
| X | 0.959 | 0.41 |
| H | 0.218 | 1.25 |
| S1 | 0.012 | 19.4 |
So the stationary M0-lin-RE model **reproduces "win in X, loss in H and S1" iff R_HB ∈ (0.41, 1.25)**, i.e.
αh ∈ (0.63, 1.35) at β = 0.5. It does not predict R_HB; this is a one-parameter consistency window, not a prediction.
In IID S1 (τ² ≈ 0) the loss is the pure noise term S2_low ΔV_B + S2_top ΔV_T > 0: COVER's 1–3-step weak reports
carry the same weight as 10–40-step reports (ΔV > 0 because V counts Σ w²/n).

## C1-T40 (finite horizon, decaying η_t, separately tuned arms; exact in M0-lin-RE, `C1_T40_output.txt`)
Exact E F_π at t = 25, 30, 35, 40 averaged (the code's metric), η_t = 0.2/(1 + t/20), θ_0 = 0 with start-point mean
gradient energy mu2 measured, each arm on the 4-point (η_s, β) grid; h is a free curvature scale; nats = D_b × per-
coordinate excess, D_b = 30720 (effective dimension NOT identified, so magnitudes are illustrative only).
- Same settings, all 4 grid points: X Δ < 0 for h ∈ {0.3, 0.6, 1.0}; S1 Δ > 0 (+0.014 … +0.126) for all; H: sign
  depends on (h, η_s, β) (h = 0.3 all < 0; h = 1.0 three of four > 0).
- Each arm at its model-tuned setting (both pick (0.3, 0.5) everywhere, unlike LM2): X −0.18 … −0.67, H −0.02 … −0.15,
  S1 +0.014 … +0.023.
- At the LM2-tuned pairs (X: COVER (1,.5) vs top-only (.3,.5); H, S1: (1,.5)), observed −0.116 / +0.0235 / +0.025:
  h = 0.3: −0.43 / −0.08 / +0.08; **h = 0.6: −0.03 / +0.020 / +0.096 (all three signs right)**; h = 1.0: +0.22 / +0.08 / +0.13.
  So a single curvature scale reproduces the sign pattern but not the magnitudes (S1 over-predicted ×4; the clip,
  which K3 predicts binds only in S1 and removes ~30 % of COVER's noise penalty there, is not modelled).
- Exact transient verified against literal MC with drift (`transient_check_output.txt`: max |z| = 2.1 over 40 rounds).

## Remarks
C1b (general H): replace d_g/h by tr(P_gH^{-1}) and d_g/(2(1+β) − αh) by tr(P_g(2(1+β)I − αH)^{-1}) (Cor 3); cross-block
coupling enters through the Schur-complement block of H^{-1}: tr(P_BH^{-1}) = tr((H_BB − H_BTH_TT^{-1}H_TB)^{-1}),
so coupling *raises* the bias cost of non-coverage. For a deterministic (non-RE) instance Δ is the quadratic form
of Thm 2 in Γ and the threshold is along a ray Γ = Γ_T + τ_low U_B (a quadratic in τ_low; cross terms appear
only through H_TB and Cov(w^T, w^B)).

## What this does NOT claim
It does not claim the GPT-2 R_HB lies in the window, that GPT-2 is M0-lin, or that start-point τ² equals the τ² at the
optimum. The clip is not modelled (see CLIP_note.md: predicted inactive in X, active on 1-step reports in S1).

## Empirical status
τ²_l, σ²_l: measured (start point, tau_start.jsonl, X/H/S1, 12 seeds each). R_HB (curvature h): unmeasured.
H = hI, RE form, M0-lin: assumed, unmeasured. Participation law: code-exact (referee-verified numbers 0.5344/0.3805 vs
0.5550/0.4250 reproduced inside `part_moments`).
