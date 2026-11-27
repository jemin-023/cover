# Preregistration LM9 (DRAFT, 2026-11-28): a robust server trust region for COVER on GPT-2 small

**STATUS: DRAFT. Not frozen. Do not launch from this file.** It becomes the preregistration only when the dev runs
(Kaggle `jeminm/iitb-lm9dev`, used seeds) support the chosen arm, the TODO items marked [fill] are filled, and the file is
committed before any LM9 run. Seeds 170–189 must not be touched until then.

Framing: the robust trust region is a **COVER** server-side safeguard (COVER+TR). It changes nothing on the client.

## Why (LM8, preregistered, failed P1; WORKLOG 2026-11-27 night)
LM8's `COVER-tr2-clip` (cap |u_t| at 2× the median of the last 5 accepted norms) passed P2/P3 but failed P1 in X (seed
168) and H (seed 159). Both failures are in the warm-up:
1. H 159: round 0 has no reference, and an oversized round-0 step (|u| 2.25; H round-0 norms are 0.6–1.4 on the other
   19 seeds) is accepted and seeds the history. Capped rounds then store the cap 2ρ, so the reference ratchets
   2.2 → 4.5 → 6.7 → 9.0 while the proposals are 13.3 and 14.8 (rounds 1–2, two weak reporters of three / of four).
2. X 168: the reference was clean (ρ = 0.68), but a 6.5× proposal (round 4, two weak reporters of four) was accepted at
   2ρ = 1.36. The mean test loss at round 10 was 3.301 against an untrained 3.277 (D1 by 0.024).

## Safeguard (`code/lm/dc_arms.py`, tokens `-rtr<c>` and `-r0`; spec `03_design/algorithm_spec.md` §3b)
With u = η_s‖β b_{t−1} + Δ_t‖ (as LM8):
- ρ_t = median of the last 5 **stored** entries; at t = 0 (`-r0`) ρ_0 = η_s·lr·τ_eff·sqrt(Σ_l min_k ‖ŷ_{k,l}‖²)
  (per-layer minimum clipped report norm);
- inside (u ≤ cρ_t): accept u and store u; outside: accept a = max((cρ_t)²/u, ρ_t) and store ρ_t; c = 2;
- b_t = (a/u)·n_t, θ_{t+1} = θ_t + η_s b_t.
Lean (`lean/Audit/RobustTR.lean`, standard axioms only, full `lake build Audit` OK): `acc_le_cap`, `acc_le_u`,
`acc_inside`, `acc_ge_min` (no stall), `acc_antitone` (redescending), `stored_le_bound` / `ref_le_bound` (no ratchet; the
median enters as the hypothesis "ρ_t ≤ B whenever all earlier stored entries are ≤ B"), `r0_le_reporter` (round-0 reference
≤ any full reporter's norm). These are algebraic facts about the rule; whether it removes GPT-2 blow-ups is what LM9 tests.
Existing arms are bitwise unchanged (`code/lm/check_lm8.py`, extended: COVER-clip, FedNova-clip,
EBDFC-k0.4-dq-tz-cap2-shat-clip, COVER-tr2-clip, COVER-wu5-clip vs the LM8 dc_arms f4c54ddb; COVER-rtr1000[-r0]-clip ≡
COVER-clip).

## Dev numbers (used seeds, exploratory, NOT evidence for the claims below) [fill from lm9dev]
Kaggle `jeminm/iitb-lm9dev`, T4 fp16, T = 40, tag `lm9dev`: seeds H 159, X 168, X 148 (bad), X 130, X 140 (normal); arms
COVER-rtr2-r0-clip, COVER-rtr2-clip, COVER-tr2-clip, COVER-clip, FedNova-clip, FedAvg-n.
| seed | rtr2-r0 | rtr2 | tr2 | COVER-clip | FedNova-clip | FedAvg-n | ρ_0 / u_0 |
|---|---|---|---|---|---|---|---|
| H 159 | | | 2.961 (LM8) | 6.509 (LM8) | 2.744 (LM8) | | |
| X 168 | | | 2.810 (LM8) | | | | |
| X 148 | | | | | | | |
| X 130 | | | | | | | |
| X 140 | | | | | | | |
Decision rule for the arm (fixed before reading lm9dev): take `COVER-rtr2-r0-clip` if it has no D1 on the five seeds and
is within +0.01 of COVER-tr2-clip on X 130 and X 140; else `COVER-rtr2-clip` under the same test; if neither, LM9 is not
launched and the dev result is logged as negative.

## Code (to be frozen at the prereg commit) [fill md5s]
`code/lm/fedlora_dc.py` (md5 58f75c3274d1f036b9f8a2ad42fd00bc) on the frozen `code/lm/fedlora.py`
(md5 e5e4be071253ae2d732dcbc2b375e8f0); `code/lm/dc_arms.py` (dev version md5 047ac69c5048b6fe4c697c5f7d18bc07).
Kaggle dataset `jeminm/iitb-lm-code` holds these versions; the kernels assert the md5s.
T = 40, lr0 0.2, decay 20, sketch "all". Each run writes a plain row and a +PP2 row from one trajectory.

## Design
- **Arms:** NEW = the robust trust-region arm picked above ("SAFE2"); COVER-tr2-clip (LM8 arm); FedNova-clip (smarter
  baseline); **FedAvg-n** (naive n-weighted FedAvg of raw deltas, weak devices top-only, crashed reports dropped; the PS
  stretch-goal comparator, "compare a smarter aggregation strategy against naive averaging").
  COVER-clip is not run (LM7/LM8 have 40 seeds of it); its role is taken by COVER-tr2-clip.
- **Server steps (no retuning):** COVER arms (1.0, 0.5) in every world (`--hp_arm COVER-clip`). FedNova-clip at its LM2
  pick: (0.3, 0.5) in X, (1.0, 0.5) in H and S1 (`--tune_tag lm2t`); (1.0, 0.5) in Q and L (pilot, as LM7).
  FedAvg-n (1.0, 0.0): plain averaging, no server momentum (as the DC pilot and LM1e; `--stage tune --hps 1.0,0.0`).
- **Worlds and seeds (fresh; 170+ never used for GPT-2; HANDOFF registry):**
  - primary: X, H, Q, seeds 170–189 (n = 20 each);
  - secondary: S1 seeds 170–189 (n = 20), L seeds 170–179 (n = 10).
- **Machines (each world on one machine type; an arm set is never split across machine types):**
  - Kaggle account jeminm, 2×T4 fp16: X then H (160 runs).
  - Kaggle account pandeyysurabhi (`kaggle-surabhi`), 2×T4 fp16: Q then L (120 runs).
  - d1 RTX A400, bf16: S1 (80 runs).
- **Compute estimate:** LM8 measured ~7 min per run per T4 (120 runs in ~7 h on 2×T4) and ~9 min per run on d1.
  X+H: 160 runs ≈ 9.5 h (one kernel, under the 12 h limit); Q+L: 120 runs ≈ 7 h; S1: 80 runs ≈ 12 h on d1.
  Total ≈ 17 Kaggle GPU-hours over two accounts plus 12 d1-hours; finishes within ~1 day of launch, well before 4 Dec,
  with room for one rerun of a failed kernel.
- **Files:** tag `lm9`, `code/results/lm/lm9_w*.jsonl`. Analysis `code/lm/analyze_lm9.py` [to write before any run; same
  flag code as analyze_lm8.py], output `lm9_analysis.txt`.

## Metric and flags (as LM8)
F = `xent` (π-weighted mean test cross-entropy, mean of the last 4 eval marks), plain rows.
- **D1, blow-up:** the run is non-finite, or at some evaluated round (10, 20, 25, 30, 35, 40) the mean test loss exceeds
  the run's untrained round-0 loss.
- **D2, degraded:** F > (median F of the same arm and world over the seeds) + 0.08.
- A non-finite run counts as F = 10.0.

## Primary rules (all must pass for "adopted")
- **P1-X, P1-H (stability):** SAFE2 has 0 D1 and 0 D2 runs among the 20 seeds in each of X and H.
- **P2-X (keeps COVER's gain over FedNova):** d = F(SAFE2) − F(FedNova-clip), same seed: mean d ≤ −0.10 and one-sided
  exact Wilcoxon p < .05.
- **P3-X, P3-H (no cost vs the LM8 arm where it was fine):** on the seeds where COVER-tr2-clip has neither D1 nor D2,
  mean[F(SAFE2) − F(COVER-tr2-clip)] ≤ +0.01.
- **P4-X, P4-Q (beats naive averaging):** d = F(SAFE2) − F(FedAvg-n), same seed: mean d < 0 and one-sided exact Wilcoxon
  p < .05, in each of X and Q.
- Every arm complete on all seeds of X, H and Q, or the affected rules FAIL.

**Risk noted at drafting time (from used-seed data, to be weighed before freezing):** in the DC pilot (Q, seeds 100–102)
FedAvg-n and COVER-clip tied (2.765 vs 2.765); in X (LM1e, 10 seeds, older harness) FedAvg-n was 3.291 vs COVER ~2.82,
and in L (pilot) 3.334 vs 2.847. P4-Q may fail even if SAFE2 works. Options before freezing: keep P4-Q as primary and
report a failure honestly, or move Q to secondary and use L (departure) as the second P4 world. [decide; the lm9dev
FedAvg-n rows inform X only]

## Secondary (reported, no claim on failure)
- H, S1, L: SAFE2 − FedAvg-n; SAFE2 − FedNova-clip; D1/D2 of every arm.
- Q: P1/P3-style flags.
- SAFE2 − COVER-tr2-clip over all seeds; PP2 rows; how often the trust region binds and ρ_0/u_0 at round 0.

## Verdict wording
All primary rules pass → "The robust trust region removes COVER's early blow-ups on GPT-2, keeps its gain over FedNova,
and beats naive FedAvg (preregistered, 20 fresh seeds per world, X/H/Q, T4 fp16)". SAFE2 then becomes the COVER server
default (spec §3b). Any failed rule is reported as a failure, with no re-analysis using other margins.
