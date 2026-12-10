# Preregistration: COVER+PW on GPT-2 (D2 dropout and churn, d1 queue, 2026-12-11)

Written and frozen (md5s below, in `frozen_md5_gpt2.txt` and WORKLOG) **before** any run of this test. Method doc
`COVER_PW.md` (maths Lean-checked, `lean/Audit/D2PartialWork.lean`, 11 theorems). Part of COVER: COVER+PW changes only how
a client cut short by a mid-round crash normalises its report (by its planned steps instead of its finished steps).

## Why this test, given the small net's NOT ALL PASS
The small-net prereg (`prereg_pw_smallnet.md`, seeds 4100-4139) failed only H1 (CH plain blow-ups 23 vs 40, needed <= 20);
H2-H4 passed. The Lean overshoot bound PW3b says a 1-step report scaled to tau steps overshoots by at least tau x lr x h.
The small net's lr x h is far below GPT-2's (measured lr x h x s = 2-55, NEXT_STEPS curvature row), so the effect PW
removes should be larger on GPT-2. DR1 (`research/2026-12-09_dropout/REPORT.md`, seeds 600-603) found SAFE2's plain iterate
above the untrained loss on 2/4 CH seeds at the eval marks and 4/4 by per-round traces. The brief that ordered this test
asked for it explicitly (user decision (b) in the NEXT_STEPS D2 seed note, enlarged from 4 to 20 seeds).

## Design
- Code: `code/lm/fedlora_dropout.py` with the new arm suffix `~pw` (md5 below; the DR1 paths are unchanged and re-checked
  by `fedlora_dropout.py check --run`: masks, trace on/off bitwise, `~pm` and `~pw` bitwise SAFE2 at full participation).
  Frozen reference path: `fedlora.py` e5e4be07, `fedlora_dc.py` 58f75c32, `dc_arms.py` 047ac69c.
- Hardware: d1, RTX A400 4 GB, `FEDLORA_AMP=bf16`, torch 2.14.1+cu130, default compile. Paired comparisons only within d1.
- World X, T = 40, lr0 0.2, decay 20 (CFG). One sketch A per seed, shared by the 4 runs of the seed (one process per seed).
- Scenarios: **X~CH** (every client availability 0.5, mid-round crash 0.3, whole run) and **X** (no event, DR1 defaults).
- Arms (no tuning; PW has no parameter): SAFE2 = `COVER-rtr2-r0-clip` (1.0, 0.5) vs PW = `COVER-rtr2-r0-clip~pw` (1.0, 0.5).
  Every run gives the plain iterate and PP2 (deployed model) from the same trajectory.
- **Block A, fresh seeds 604-623** (20 seeds, 80 runs) decides the verdict. **Block B, seeds 624-649** (26 seeds, 104
  runs) is filler run last by the queue if time remains; it is reported separately and pooled with A, descriptive only
  (no second verdict). Seeds 600-603 were DR1; block 600-649 is claimed for the dropout workstream in NEXT_STEPS.
- Order: seed-major (all 4 runs of seed 604, then 605, ...), CH first within a seed, so a cancelled queue leaves complete
  paired seeds.
- Cost on d1 (measured in the smoke test, see "Timing" below): about 450-680 s per run, so block A takes about
  12.5 h and block B about 16.5 h. If the queue is cancelled before block A is complete, the verdict line
  prints INCOMPLETE and the numbers are **exploratory only**.

## Metrics (per run; analysis `code/lm/analyze_pw_gpt2.py`, frozen with this file)
- F = `xent` (mean per-client test CE over the last 4 marks), plain and PP2. Paired dF = PW - SAFE2, same seed and scenario.
- D1 (DR1 definition): an eval mark of the run whose mean test CE exceeds the untrained mean CE; non-finite counts.
- Trace rise: the largest rise of the per-round trace mean CE (48 test blocks per client, after every round) above its
  running minimum, rounds 1-39. **Blow-up** = D1 or trace rise > 0.25 nats or non-finite (plain unless stated).
  (0.25 is above the no-event oscillations DR1 saw, +0.006 to +0.025, and below DR1's CH excursions, +0.45 to +1.50.)

## Hypotheses and thresholds (block A; all four must hold for ALL PASS)
- **H1 (churn stability, primary):** X~CH plain blow-ups: PW <= 0.5 x SAFE2 and strictly fewer. Testable only if SAFE2
  has >= 4 blow-ups in the 20 seeds (else NOT TESTABLE, not PASS).
- **H2 (no-event cost):** X: mean paired PP2 dF <= +0.010.
- **H3 (churn deployed model no worse):** X~CH: mean paired PP2 dF <= +0.010 (non-finite = +inf) and PP2 D1 count
  PW <= SAFE2.
- **H4 (no-event stability):** X plain blow-ups PW <= SAFE2 + 1.

Descriptive only: paired trace-rise differences and their sign count, medians, the number of rescaled reports per run
(`n_pw`), plain dF, block B and pooled A+B numbers.

## Consequences
- ALL PASS: COVER+PW becomes a preregistered GPT-2 result ("COVER+PW halves churn blow-ups at no deployed cost"); propose
  it as the deployed COVER client rule after the user's decision; the deck may cite it as preregistered-and-passed.
- H1 fails, H2-H4 pass: PW stays an opt-in churn stabiliser with a stated (near-zero) cost; churn disclosed as open.
- H2 or H3 fails: PW is not adopted; SAFE2 + PP2 stays deployed.
- Block A incomplete when the queue is stopped: exploratory only; finishing block A needs the same seeds on the same
  hardware (the runner resumes from the rows).

## Timing (filled from the d1 smoke test before freezing)
d1 smoke (T = 5, seed 100, 2026-12-11 03:30-03:45 IST): about 9 s per round, 12.7 s per full eval, X run 96 s, CH run 60 s (incl. setup). Extrapolated to T = 40: X about 680 s, X~CH about 450 s per run (fewer reporters), so about 38 min per PW seed (4 runs). Queue order and cumulative wall time: LM12-E 6 runs about 1 h; PW block A (604-623) about 12.5 h (done about 13.5 h after launch); AG probe about 1 h per seed, 4 h (about 17.5 h); PW block B (624-649) about 16.5 h (about 34 h). Block A kept at 20 seeds (per-run time is about 20-30 % above LM9's 520 s, not 'much worse'). If the user stops the queue after about 8 h, block A will be incomplete (about 7 seeds) and exploratory only.

## Frozen md5s (computed after this file's last edit; the md5 of this file is recorded in `frozen_md5_gpt2.txt`)
See `frozen_md5_gpt2.txt` (this prereg, `code/lm/fedlora_dropout.py`, `code/lm/analyze_pw_gpt2.py`,
`code/lm/d1queue/jobs.py`, `code/lm/d1queue/queue.sh`).
