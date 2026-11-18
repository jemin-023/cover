# C.5 decision rule — fixed BEFORE the exact-M0 (drift) numbers for KOMA were produced (prover-3, 2026-11-18)

Context: referee `swarm/referee/review_C.4.md` §8 (binding). At the time of writing, the only KOMA numbers in existence
are M0-lin stationary rows (cases 0–3 of `check_C5.py`) and one M0-lin T = 40 configuration per instance (coarse grid,
discarded). No exact-M0 KOMA number has been computed.

## What this round can run (budget and machine load: load ≈ 27 on 12 cores, one exact build ≈ 30 s)
The referee's full protocol (exact M0 at T = 40 on a 28-point server grid, all §8.5 baselines, het-H RE worlds, h sweep,
literal MC) does NOT fit this round. This round runs only **Stage 1 = a falsification screen**:
- Model: **exact M0 (local drift) stationary** — primary; M0-lin stationary — secondary column.
- Instances: RE X, H, S1 (η = .02, (η_s, β) = (1, .5)); ADV3 = ADV(3, .3) and ADV03 = ADV(.3, .3) ((1, .9)); the
  server setting is the C.4 stationary one, fixed and identical for every arm (untuned, referee D8).
- KOMA configurations (counted): ε = 1 × λ ∈ {0.5, 2, 8, 32} and ε = 0.35 × λ = 8 → 5.
- Baselines with the same knob (counted, same λ values): smoothed FedVARP-style (Kalman gain, no anchor) ε = 1 ×
  λ ∈ {2, 8}; COVER with KOMA's precision weights w ∝ n/(n+λ), λ ∈ {2, 8, 32} ("COVER-prec"); plus the C.4 arms
  (COVER, top-only, PW oracle, COVER-cal, top-cal, MIFA/FedVARP-style COVER/top, P&P best of 35) from
  `C4_check_output.txt` (same engine, same instance, same setting).
- Endpoints: λ = 0.5 ≈ gain-1 end; ε = 1 (COVER allocation); top-only (ε = 0) is in the baseline set.

## Comparator and thresholds (fixed now)
- Comparator: best **non-oracle** baseline in the set above (P&P counts as a baseline).
- Stage-1 PASS (KOMA proceeds to the full T = 40 exact-M0 protocol of review §8): in exact M0, best KOMA ≤ 0.9× the
  comparator in ≥ 3 of the 5 instances AND no instance > 1.1×. Same statistic reported for M0-lin (secondary).
- Stage-1 FAIL: any instance > 1.1× in exact M0, or fewer than 3 instances at ≤ 0.9×. A FAIL is reported as the
  result ("the memory family does not beat COVER/top-only under drift"), with no re-tuning of the grid after the fact.
- Reporting: absolute excess with bias²/variance split, ϱ₂, server memory per arm (KOMA, MIFA, FedVARP: K·d floats;
  COVER, top-only, COVER-prec: 0), uplink identical to COVER for every COVER-allocation arm.
- A Stage-1 PASS is NOT a win claim: the win claim requires review §8 items 1–9 at T = 40.
