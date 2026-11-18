# Claim C.4 — Probe-and-Predict (P&P): decisive exact experiment in M0 (prover-3)

Status: **REJECTED by the referee (`swarm/referee/review_C.4.md`, round 1), and the method claim is withdrawn.**
The numbers below are correct exact M0-lin values (engine validated by the referee's independent MC, |z| ≤ 1.3), but
**the headline conclusions do not survive**:
(D1) the T = 40 server grid was too coarse; every arm sat at its edge point (0.3, 0.5), and on a wider grid COVER
improves 1.6–3.6× (X 0.0304, H 0.0089, S1 0.0030), so the X win becomes a tie;
(D2) M0-lin is not M0 at these step sizes (η h s ≈ 3–5). In exact M0 the ADV verdict reverses: COVER 0.00100,
P&P 0.00147, FedVARP-COVER 0.01279, and the memory baselines are the WORST arms under drift;
(D3) the X/H gain contains no probing (ε* = 1); it comes only from the γ-smoothing knob that the baselines were not given;
(D4) the S1 "loss" is a grid-boundary artefact (P&P at ε = 0 is exactly top-only).
Under a fair grid and exact M0 nothing survives: H 1.33× COVER, X 0.96×. The one hypothesis carried forward is
"targeted smoothing of the noisy weak-client lower reports", to be tested under review §8 (see C.5).
Report: `C4_report.md`. The original headline is kept below, marked as superseded.

## Symbols
| symbol | meaning |
|---|---|
| ε | probe rate: a present weak client runs a full-depth round (⌊ρ s_k + u⌋ steps) w.p. ε, else s_k top-only steps (`m0_exact.step_sequences(arm="ts", lam=ε)`); ε = 1 is the COVER allocation |
| γ | EMA gain of P&P's lower-block offset memory d̂_w ← (1−γ)d̂_w + γ(y_{w,B} − ȳ_{S,B}) on probe rounds |
| ȳ_S | π-mean of the present STRONG clients' lower-block reports (renormalised over present strong clients) |
| bias², var | the two terms of the exact stationary excess (A2.M0 Thm 1): ½(θ̄−θ*)ᵀH_π(θ̄−θ*), ½tr(H_πΣ_θ) |
| (η_s, β) | server step and momentum; T40 grid = {(1,0), (0.3,0.5), (1,0.5), (0.1,0.9)} |
| other symbols | as in `A2M0_statement.md` (π, p, q, s, ρ = 0.703546, H_k, θ_k, σ², τ²) |

## Rule (as implemented, `pp_engine.rule_pp`)
Top block: the code's rule (π renormalised over reporters). Lower block: D_B = ȳ_S + Σ_{w weak} π_w d̂_w, every round
in which at least one strong client reports B; d̂_w refreshed only on rounds where w reported B.

## Model and assumptions
- A1–A3 of A2.M0 (quadratic clients, additive step noise independent of everything, participation exactly as coded,
  GPT-2 law: π = 0.2·1, p = (1,.9,.8,.6,.5), q = (0,.05,.1,.3,.3), s = (40,20,10,4,2), clients 3, 4 weak).
- B1 (instances). RE X/H/S1-like: d = 2 (one top, one lower coordinate), H_k = hI (h = 1 stationary, h = 0.6 at
  T = 40), gradient offsets random effects with per-block τ²_g, σ²_g = the `code/results/lm/tau_start.jsonl`
  start-point dispersion and noise (summed over blocks, scaled by the lower-block noise) — **start-point proxies,
  not measured stationary values**; the RE average is exact (S_TT = E ΘΘᵀ in one solve). ADV(λ0, σ) = the
  referee's adversarial curvature instance: H_k = λ_k I, λ = (λ0,1,1,1,1), θ_k = (1/λ_k)·1, Σ_k = σ²I,
  η = 0.19/(15.2·mean λ).
- B2 (models). M0-lin (start-point-gradient reports, A2.M0 A7) and exact M0 (local drift) for stationary; M0-lin only
  at T = 40 (η_t = lr0/(1+t/20), θ_0 = 0, memories 0; metric = mean of E F_π − F* at t = 25, 30, 35, 40).
- B3 (tuning). Stationary: one fixed server setting per instance for every arm ((1, 0.9) ADV, (1, 0.5) RE),
  P&P tuned over ε ∈ {.05,.1,.2,.35,.5,.75,1} × γ ∈ {.05,.1,.2,.5,1} (35 configurations), baselines untuned (0
  method hyper-parameters). T = 40: every arm tuned over the same 4-point server grid; P&P additionally over
  ε ∈ {.1,.25,.5,1} × γ ∈ {.25,.5,1} (12 configurations); FedVARP/MIFA + probe allocation over ε ∈ {.1,.25,.5,.75}.
  **The tuning favours P&P** (35 or 12 configurations vs 1 for most baselines).

## Statement (all numbers exact: Lyapunov / finite-T moment recursions, `pp_engine.py`, validated vs `m0_exact` to 1e-14)
**C.4-R1 (stationary, M0-lin).** Best-P&P / best-baseline excess (oracle PW arms excluded from "baseline"):
RE X-like 0.566 (η=.02), 0.704 (η=.05) [vs FedVARP-COVER]; H-like 0.479, 0.623 [vs COVER, FedVARP-top];
S1-like 0.940, 0.977 [vs top-only]; ADV(3, .3) **2.169** [vs FedVARP-COVER: 0.01835 vs 0.00846];
ADV(.3, .3) 0.969; ADV(3, 1) 0.747.
**C.4-R2 (stationary, exact M0).** X 0.470, 0.540; H 0.483, 0.576; S1 0.997, **1.049**; ADV(3,.3) **1.193** [vs
FedVARP-top]; ADV(.3,.3) 0.861; ADV(3,1) 0.934.
**C.4-R3 (T = 40, M0-lin, tuned server grid).** X 0.640 [vs FedVARP-COVER 0.03445]; H 0.653 [vs COVER 0.01905];
S1 **1.306** [vs top-only 0.00645]; ADV3 **8.17** [vs FedVARP-COVER 0.00090]; ADV03 **4.01** [vs FedVARP-COVER 0.00157].
Best P&P at T = 40: ε = 1 (X, H, ADV3, ADV03) or ε = 0.1 (S1); γ ∈ {0.25, 0.5}.
**C.4-R4 (diagnosis, exact algebra of the rule).** (i) P&P's top block uses the code's renormalised weights, so its
top-block mean equation is COVER's (A2.M0 Prop 1) and the top participation tilt ν^T − π is kept; (ii) ȳ_S is
renormalised over the present strong clients, so the strong-client participation tilt is kept in the lower block.
Hence bias² > 0 for P&P whenever offsets differ among strong clients or in the top block (observed 0.0017 X,
0.0004 H, 0.006 ADV3), while MIFA/FedVARP-COVER (memory for all clients and blocks, mean over all capable clients)
have bias² = 0 in M0-lin (observed ≤ 1e-5) but large variance (single noisy short-step reports stored at full weight).

## What this does NOT claim
No theorem about P&P; no GPT-2 or small-net statement; no claim that P&P is optimal for any ε, γ. The win on X/H is
against baselines with fewer tuned configurations; it is not a dominance result. Mandatory baselines missing:
SCAFFOLD (in M0-lin with option-II control variates and unit global rate it equals FedVARP — see C5 report §6 —
but not in exact M0), CK, CHORUS-with-memory; CHORUS-memoryless is present only as PW(oracle).

## Empirical status of assumptions on GPT-2 (X/H/S1)
A1 violated (non-quadratic), A2 unmeasured, A3 measured (code-exact), B1 τ², σ² = start-point proxies M\* (not
stationary; d = 2 is a two-coordinate caricature of a 30720-dim adapter), B2 drift size unmeasured, H_k
heterogeneity unmeasured (ADV is a constructed stress case, not a GPT-2 measurement).
