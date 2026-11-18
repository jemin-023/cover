# Direction 3, item 2 — decision rule (prover-3). Written BEFORE any Direction-3 number was computed.

## Model, schedule, metric
- Exact M0 with local drift (A2.M0 A1–A3; reports from `m0_exact.report_matrices(lin=False)`), exact moments (no MC).
- T = 40, η_t = lr0/(1+t/20), θ_0 = 0, m_0 = 0, memories 0. Metric = mean of E F_π(θ_t) − F* at t = 25, 30, 35, 40
  (the C.4 metric).
- **Primary regime**: RE X/H/S1-like (C.4 `re_instance_h`, h = 0.6) with lr0 = 0.2 (η h s_0 = 4.8 for client 0 at t = 0,
  1.6 at t = 40); ADV3/ADV03 with the C.4 lr0 (η λ s_0 = 3.2 / 0.52·…).
  **Secondary column**: same instances with lr0/6 (η h s_0 = 0.8). Also secondary: M0-lin at the primary lr0.

## Server grid (every arm, identical)
Effective step e = η_s/(1−β) ∈ {0.1, 0.15, 0.2, 0.3, 0.45, 0.6, 1} × β ∈ {0, 0.5, 0.7, 0.9} (28 points; review_C.4 §8.2).
Pre-declared extension: if any arm's optimum has e on the grid edge (0.1 or 1), the grid is extended for ALL arms by
e ∈ {0.03, 0.05, 0.07} (lower edge) or {1.5, 2.2, 3.3} (upper edge), and the extension is reported.

## Arms (each tuned on the full server grid)
Baselines: COVER; top-only FedNova; COVER-cal / top-cal (participation-calibrated weights); COVER-prec(λ) (memoryless
w ∝ n/(n+λ)); MIFA-COVER; FedVARP-style-COVER (= SCAFFOLD-equivalent in M0-lin; in exact M0 the server aggregate of
SCAFFOLD differs only through local correction, not modelled — stated, not run); sFedVARP(ν) (memory gain n/(n+ν)).
CK is not implemented in my engine (not available in this round; stated).
**Family** F (per block b ∈ {T, B}): allocation ∈ {COVER, top}; fresh weights w_b(n) = n/(n+λ_b), λ_b ∈ {0, 1, 4, 16, ∞}
(0 = uniform, ∞ = ∝ n); participation handling ∈ {renormalised, calibrated, memory}; memory gain g_b(n) = n/(n+ν_b),
ν_b ∈ {none (memoryless), 0 (= FedVARP-style), 2, 8, 32}; then a coordinate refinement of free multipliers on the
weights of n = 1 and n = 2 reports, κ_1, κ_2 ∈ {0, 0.25, 0.5, 1, 2}. The family optimum gets MANY more evaluations than
any baseline; this makes the headroom estimate an upper bound (conservative for the kill criterion), never a fair
"method vs baseline" comparison. Every family member's evaluation count is reported.

## Quantities reported (per instance and regime)
Absolute values; bias²/variance split at the tuned point; tuned server point (interior check); headroom
h_F = (family optimum) / min(tuned COVER, tuned top-only); structure of the optimum (allocation, λ_b, ν_b, κ).

## Decision
- **Kill**: h_F > 0.90 on each of X, H, S1 at the primary regime ⇒ "no new method beyond step-aware weighting;
  headroom = (1 − h_F) per instance".
- **Candidate**: h_F ≤ 0.90 on at least 2 of X, H, S1 AND the optimum's structure is stable: one fixed member
  (no per-instance re-tuning of family knobs; server re-tuned) is within 5 % of the per-instance optimum on all of X, H,
  S1 at the primary regime and within 10 % at the secondary regime. Only then is a rule stated, together with the
  theorem that would derive it.
- Otherwise: report the per-instance headroom and the (unstable) structure; no method claim.
