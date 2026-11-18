# §5.3 numerical check — C.3 (PW-COVER, prover-3), falsifier — CLOSED

C.3 has already been rejected as a method by the referee (`swarm/referee/review_C.3.md` §7: math SIGN-AFTER-FIXES,
method REJECT). This report only records my independent numerics. Own code: `pw_cover.py` (my re-implementation of
the PW weights), `exact_lin.py` (exact per-instance stationary evaluator, M0-lin), `c3_common.py`, `check_C3_{a,b,c,d}.py`.
Seeds ≥ 1000.

| sub-check | what | result | file |
|---|---|---|---|
| (a1) | closed-form w* = h_k(λ + b_k) vs brute-force KKT of the QP, 240 random instances (incl. R < 1) | max diff 5.6e-13: **PASS** | `check_C3_a.out` |
| (a2) | sympy exact rational KKT on a tiny instance | identical to the closed form (diff 6e-17): **PASS** | same |
| (a3) | random feasible perturbations never lower J | 0 / 20 in every case: **PASS** | same |
| (b0) | my exact evaluator vs literal MC (m0_sim) | M0-lin: ratio 0.997–1.002: **PASS**; full M0 (true local SGD) differs by 4–14 % (expected, the claim is M0-lin) | `check_C3_b0.out` |
| (b1) | random-effects average of exact per-instance excess vs prover's J formula (X/H/S1, 8 rules) | ratio 1.000–1.012, all within ~1.5 SE: **PASS** | `check_C3_b1.out` |
| (b2) | regimes X/H/S1 at R_HB = 1 and corners | PW-COVER/min(COVER, top) = 0.94 (X), 0.78 (H), 0.71 (S1); ≤ 1 in every corner (1.000 at τ² ≫ σ²): inside-model claim holds | `check_C3_b2.out` |
| (c1) | adversarial search **inside** the theorem (RE-averaged J): targets (i) J(PW-COVER) ≤ J(COVER), (ii) min PW ≤ min base | never violated (max rel. −2.3e-2 random, −2.4e-6 Nelder–Mead): **PASS**. But PW-COVER *alone* (without the allocation choice) reaches 3.5e3× top-only on an extreme instance: the "never worse than top-only" claim needs the PW-top arm / allocation gate | `check_C3_c1.out` |
| (c2) | **outside**: per-instance fixed offsets, maximise PW-COVER / min(COVER, top) | X: RE draws mean 0.91, max 1.03, P(>1) = 3.3 %; adversarial worst **1.57**. H (rerun 2026-11-18, fresh rng): RE draws mean 0.80, max 0.90; adversarial worst **1.88**. S1 (rerun, cut by the 10-min cap after 2 of 4 starts): RE draws mean 0.70, max 0.77; adversarial worst so far **2.76** (scale ×3) | `check_C3_c2_X_partial.out`, `check_C3_c2_H.out`, `check_C3_c2_S1.out` |
| (d2) | fixed "domain" structures (non-RE) | **counterexample**: X "lower-only heterogeneity on weak clients": PW-COVER 0.804 vs top-only 0.152 = **5.3×**; H same structure 1.32×; X "two weak share a domain" 1.107× COVER | `check_C3_d2.out` |
| (d3) | mis-specified inputs (τ², σ², R_HB × 0.1…10) | worst PW-COVER/min(base) 1.6–5.2 (X), 2.1–4.2 (H), 2.6–3.9 (S1); gate (iv) on Ĵ selects PW in up to 109/125 bad cells; single-input misspecification worst 1.96× | `check_C3_d3.out` |
| (d1, d4, d5) | heterogeneous anisotropic H with drift; T = 40 decaying lr; heavy tails + clip | **NOT RUN** (superseded by the referee's REJECT; the referee's own heterogeneous-curvature counterexample covers d1) | — |

Note on the H rerun: the earlier partial run (H drawn after X from one rng stream) had RE-draw max 1.062, P(>1) = 2 %;
the rerun with a fresh stream gives max 0.896. Both are the same law; the per-instance tail above 1 is a few-% event.

## Verdict
- C3(i) KKT formula and the J formula: **PASS** (exact to round-off; MC agrees within 0.3 %).
- Inside the random-effects model, PW ≤ COVER and min(PW-COVER, PW-top) ≤ min(COVER, top): **PASS** (no violation
  found by random + Nelder–Mead search).
- As a method: **FAIL** per instance. Fixed (non-random-effects) offsets give PW-COVER 5.3× top-only (d2), adversarial
  offsets 1.6–2.8× (c2), and mis-specified inputs up to 5.2× (d3). This confirms the referee's REJECT; nothing here
  argues for reopening it.
