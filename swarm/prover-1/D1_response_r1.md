# D.1 — response to referee review r1 (`swarm/referee/review_D.1.md`, verdict SIGN-AFTER-FIXES, minor)

All five defects closed in `D1_statement.md`; no mathematical change.

| # | defect | fix |
|---|---|---|
| 1 | "set by size, not frequency" overstated | (b) now reads "set by the second moment E[A²], to which rare highly amplified configurations contribute p·X²", with the GPT-2 number 0.00236·7.79² = 0.14 at x = 1; the degenerate toy is removed |
| 2 | MS-instability ≠ pathwise divergence | (b): new paragraph — LM2 point (COVER-clip, (1,.5), x = 1) is MS-unstable (η_s* = 0.79) but median |e_T/e_0| = 2e−5; (b) is a second-moment statement, (c) is the pathwise one. Added the x → 0 coincidence of MS and mean edges and cited the falsifier's `explore_stab.out` as the x → 0 check |
| 3 | noise/heterogeneity excluded from (c)–(d) | "does NOT claim": noise adds an independent forced term; peak ratio unchanged in distribution only when e_0 dominates; monotonicity in noise OPEN |
| 4 | (d) evidence | added the referee's per-seed retrodiction (seed 75; ckpt-clip 2/3 hits) labelled post hoc, plus world-independence, the platform hair-trigger, and the cross-track curvature-scale inconsistency (x_0 ≈ 1–1.5 here vs h = 0.6 in C.1/C.4) to "does NOT claim" |
| 5 | version drift (proof edited 2026-11-18 20:39) | that edit was the r1 symbol rename for review_A1.M0 defect 3 (q_j → P^rep_j in the (c) example, l. 43); no content change. Statement and proof are consistent: the statement's (c) example uses the same product 0.238·0.1023·0.208·0.4656 |

The curvature-scale question also affects C.5-CONV: its stability tables are therefore reported as sweeps over x = ηh
(0.05 … 1.5), never at a single assumed h.
