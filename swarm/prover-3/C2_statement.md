# Claim C.2 — optimal equal-compute split ρ* (prover-3)

Status: **DRAFT-PROOF** for Thm C2 (relaxed model); **exact numerics** (no theorem) for the code-exact rounding/crash
curves. Main message: within this model the mixed split has **no interior optimum on GPT-2 constants** — the
predicted curve is a hump ("∩ then ↓"), not a U; the optimum is an endpoint (COVER or top-only) decided by C.1.

## Symbols (beyond A2M0 / C1)
| symbol | meaning |
|---|---|
| c | cost ratio top-only step / full-depth step (code 0.703546; T4 measured 0.6999) |
| mix(ρ) | weak client runs n_F = ⌊ρs+u⌋ full-depth steps then n_T = ⌊(1−ρ/c)s+u'⌋ top-only steps (equal expected compute c·s full-step units); lower blocks normalised by n_F, top blocks by n_F + n_T. ρ = c is COVER, ρ = 0 is top-only FedNova. [A2.M0 R1.6] Per-group normalisation is a design choice: the code's `Fed.local` divides every block by the TOTAL step count; mix is not in `fedlora.py`, and an implementation must fix one convention |
| ts(λ) | time sharing: each round a COVER round w.p. λ, else a top-only round |
| κ_c | (1 − c)/c |

## Assumptions
A1–A4, A7–A10 of A2.M0, C-A1 (H = hI). For Thm C2 additionally the relaxation **C2-R**: n_F = ρs_w and
n_T = (1−ρ/c)s_w are used as real numbers (no rounding), weak clients do not crash (q_w = 0), and ρ ≥ ρ_lo :=
max_w 1/s_w (every present weak client covers the lower blocks).

## Theorem C2 (relaxed model)
Under C2-R, the stationary excess of mix(ρ) is 𝓔(ρ) = const + (D_b/(2hR_HB))·Ω·[S2_low/ρ + S2_top/(1 − κ_cρ)],
Ω = Σ_w E[w_w²]/s_w (ρ-independent), const independent of ρ. 𝓔 is strictly convex on (0, 1/κ_c), with unique
unconstrained minimiser
  **ρ_u = 1/(κ_c + √(κ_c S2_top/S2_low))**,
and the minimiser over [ρ_lo, c] is ρ* = min(max(ρ_u, ρ_lo), c). In particular **pure COVER (ρ* = c) is optimal on
[ρ_lo, c] iff S2_top/S2_low ≤ c/(1 − c)** (= 2.37 at c = 0.7035). Heterogeneity τ² does not enter (coverage is
complete for every ρ ≥ ρ_lo, so the bias terms are ρ-independent).
GPT-2 measured S2_top/S2_low = 0.016 (X), 0.018 (H), 0.018 (S1): ρ_u ≈ 1.97 > c, so ρ* = c on [1/2, c].

## Exact code-law curves (`C2_check_output.txt`, `crossover.part_moments` with arm "mix"/"ts")
With rounding and crashes, on the GPT-2 participation law, normalised objective / top-only, ρ ∈ {0, 0.05, …, c}:
- S1 (all R_HB tested 0.5–3) and H (R_HB ≤ 1.2): rises from ρ = 0 to a **maximum near ρ ≈ 0.25** (weak lower reports are
  1-step with prob. ρs), then falls toward c; global minimum at **ρ = 0** (top-only).
- X: R_HB ≥ 0.8 monotone decreasing, minimum at **ρ = c** (COVER); R_HB = 0.5 hump (max at ρ ≈ 0.2) then min at c.
- ts(λ): close to linear interpolation between the endpoints (max deviation ~2 % in H at R_HB = 1.2).
**Prediction (falsifiable in a GPT-2 sweep of the mix split):** no interior minimum; the worst split is ρ ≈ 0.2–0.3;
the endpoint ordering follows C.1 (COVER end better in X, top-only end better in H and S1).

## What this does NOT claim
Not a statement about splits that change the normalisation rule or the weights (that is C.3), nor about GPT-2's
actual curve; rounding/crash results are exact numerics in M0-lin-RE, not a theorem; uniqueness of the global
minimiser over [0, c] with rounding is not proved.

## Empirical status
S2_top/S2_low: measured (tau_start.jsonl). c: code constant. C2-R: violated by the code (rounding, crashes) —
handled numerically. Other assumptions as in C1.
