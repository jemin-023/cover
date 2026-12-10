# Preregistration: COVER+SC (bounce-back step control) on the small net (D1, 2026-12-11)

Frozen before any confirmatory seed is run. md5 of this file is logged in WORKLOG at launch.

## What was seen before freezing (dev, disclosed)
Dev seeds 3000-3009 only (never reused below), worlds S2 and REV, lrx 1/2/3: `dev_grid_summary.txt`,
`dev_grid2_summary.txt` (8 configs of (gamma, c0), with and without recovery). Mechanism-off check: c0 = 1.01 (never
fires) is bitwise equal to SAFE2 (`dev_off.jsonl` vs `dev_smoke.jsonl`). Config picked on dev: **gamma 0.7, c0 0.5,
m_min 0.1, decrease-only** (0 plain blow-ups in all 6 dev cells; recovery variant dropped: more blow-ups at lrx 3).
Dev pattern: plain iterate much better (-0.04 to -0.22), PP2 deployment cost +0.027 (S2, lrx 1) to -0.02 (REV, lrx 3).

## Design
- Script `sc_smallnet.py` (md5 logged at launch), small net of `code/smallnet.py`, worlds S2 and REV of
  `code/harness.py`, T = 200 rounds, local lr0 = 0.15 x lrx with lrx in {1, 2, 3}, server (eta_s, beta) = (1.0, 0.5).
- Arms: SAFE2 (COVER-rtr2-r0-clip) and SAFE2SC (SAFE2 + bounce-back control, gamma 0.7, c0 0.5, m_min 0.1).
- **Fresh seeds 3100-3139** (40 per cell; 6 cells; 480 runs). Never used before (registry: NEXT_STEPS.md).
- Run on d1 under `tools/memguard.sh`. Analysis: `analyze_sc.py` + the rule script `rules_sc.py` (written before the run).
- F = mean pi-uniform test xent over the last 4 evals; blow-up = non-finite or any eval xent > start xent + 1.0;
  osc = std of the plain xent over the last 10 evals. Paired by seed.

## Hypotheses and rules (all must hold for PASS)
- **H1 (no blow-ups under stress):** SAFE2SC plain blow-ups summed over the 4 cells with lrx in {2, 3} <= 1, and
  strictly fewer than SAFE2's in the same cells. (If SAFE2 has 0 there, H1 is reported as "not testable", not PASS.)
- **H2 (last-iterate quality):** in every one of the 6 cells, paired plain dF = F(SC) - F(SAFE2) has median < 0 and
  wins >= 28/40 (one-sided sign test p < 0.01).
- **H3 (deployed model not hurt):** in every one of the 6 cells, mean paired PP2 dF <= +0.03.
- **H4 (oscillation):** in every cell, median osc(SC) <= 0.5 x median osc(SAFE2).
Prediction from dev: H2 and H4 pass; H1 likely testable only at S2 lrx 3; H3 is the risk (S2 lrx 1 was +0.027 on dev).

## Consequence
- PASS: write the GPT-2 preregistration (not run without the user's approval).
- H3 FAIL only: COVER+SC is a last-iterate stabiliser, not a deployment improvement; the GPT-2 prereg is written as a
  plain-iterate / divergence test with PP2 non-inferiority stated as the risk.
- H2 or H4 FAIL: COVER+SC does not translate; record and stop (runner-up LOO cap left for later).
