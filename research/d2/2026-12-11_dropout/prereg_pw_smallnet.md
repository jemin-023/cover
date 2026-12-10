# Preregistration: COVER+PW on the small net (D2 dropout and churn, 2026-12-11)

Written and frozen (md5 recorded in WORKLOG) **before** any confirmatory run. Method doc `COVER_PW.md` (Lean-checked,
`lean/Audit/D2PartialWork.lean`). Code `d2_smallnet.py`, rules `rules_pw.py` (md5s in WORKLOG, frozen with this file).

## Design
- Small net, worlds **S2** and **REV**, T = 200, lr0 0.15, server (1.0, 0.5), event round 75.
- Scenarios: X (no event), CH (churn: availability 0.5, crash 0.3 for all), DM (clients 0-2 leave for good at 75),
  S8 (clients 0-2 out 75-115), D0 (client 0 leaves at 75), RJ (client 0 out 75-125).
- Arms: SAFE2 (deployed COVER server step) vs PW (SAFE2 + plan-normalised partial work). No tuning: PW has no
  parameter. Thresholded and other variants were dev only (seeds 4000-4009).
- **Fresh seeds 4100-4139** (40 per cell; small-net block 4000-4999 claimed for D2; not in NEXT_STEPS).
- 2 worlds × 6 scenarios × 2 arms × 40 seeds = 960 runs, on d1 under tools/memguard.sh.
- Metrics (per run, as in `d2_smallnet.py`): F_plain, F_PP2 = mean test xent of the last 4 evals; blow-up = non-finite
  or any eval xent > start + 1.0 (plain and PP2 separately). Paired dF = PW − SAFE2 on the same seed.

## Hypotheses and thresholds (all must hold for PASS)
- **H1 (churn stability, primary):** in CH, plain blow-ups summed over S2 + REV: PW ≤ 0.5 × SAFE2 and strictly fewer.
  Testable only if SAFE2 has ≥ 4 there (else "not testable", not PASS).
- **H2 (no-event cost):** in X, mean paired PP2 dF ≤ +0.010 in each world.
- **H3 (no harm elsewhere):** in each of the 8 cells {DM, S8, D0, RJ} × {S2, REV}: mean paired PP2 dF ≤ +0.015 and PW
  plain blow-ups ≤ SAFE2 plain blow-ups + 1.
- **H4 (churn deployed model):** in CH, PP2 blow-ups summed over both worlds PW ≤ SAFE2, and mean paired PP2 dF
  ≤ +0.010 in each world (non-finite F counts as +inf).

Descriptive only: medians, sign counts, plain dF, spike sizes.

Prediction from dev (10 seeds): H1 passes (dev 4 vs 12); H2 is the risk in REV (dev +0.0097); H3, H4 pass.

## Consequences
- PASS: write the GPT-2 preregistration (DR1 scenarios CH and X at least, fresh seeds from 604-649), do not run it.
- H1 fails: PW is not a churn fix on the small net; try the runner-up (COVER+QT) once through Lean + small net.
- Only H2/H3/H4 fail: report PW as a churn stabiliser with a stated cost; no GPT-2 prereg.
