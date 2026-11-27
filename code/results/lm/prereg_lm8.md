# Preregistration LM8: a server trust region for COVER on GPT-2 small (written 2026-11-27, committed before any LM8 run)

Framing: the trust region is a **COVER** server-side safeguard (arm `COVER-tr2-clip`). It changes nothing on the client.

## Why (dev diagnosis on used LM7 seeds, exploratory; WORKLOG 2026-11-27 "LM8 diagnosis")
COVER-clip at the LM2 server step (η_s, β) = (1.0, 0.5) blew up early on 6/20 LM7 X seeds and on H seed 148 (Kaggle T4 fp16),
and on X 148/144 on the laptop in bf16 too. Instrumented runs (`code/lm/diag_lm8.py`, X 148 vs X 130) show the mechanism:
1. Under COVER the weak clients (3, 4) run 1–3 full-depth local steps. Their FedNova report y = Δ/(lr·s) is a 1–3-step
   gradient at θ_t, 10–40× larger in norm than client 0's 40-step average (lower layers: 0.7–1.8 vs 0.04).
   The 2×median report clip is what normally holds them down (clip factors 0.1–0.3 in rounds with 4–5 reporters).
2. The median has a 50 % breakdown point. In a round where the weak clients are at least half of the reporters
   (availability .6/.5 plus crashes), the cap is ≥ the weak reports and the clip does nothing. With 2 reporters,
   max ≤ 2·median always holds (Lean: `Audit.TrustRegion.clip_two_vacuous`).
3. X 148, round 2: only clients 0 and 3 report. Client 3's own 2-step run overshoots (local loss 2.61 → 3.63) and
   |y_3| = 1.63 vs |y_0| = 0.04. The server update norm jumps from 0.64 to 8.2 (12× its running median). Round 3
   (clients 0 and 4) repeats it, and momentum β = 0.5 carries both. Mean test loss: 3.14 → 10.5 at round 4, still 4.77 at
   round 10 and 3.16 at round 40.
   The same event at smaller scale causes the round-8 and round-36 bumps of the "normal" X 130 run
   (update ratio 2.4 and 2.7 to its running median).
4. A smaller server step alone does not remove it: the round-2 jump is in the FedNova delta itself (×12), not in the
   momentum. In LM2 tuning, (1.0, 0.0) only halves the step.

## Safeguard (`dc_arms.py`, token `-tr<c>`, implemented in `sg_step`)
Let Δ_t be COVER-clip's server delta (π-weighted FedNova mean of the clipped reports, × −lr·τ_eff), stacked over all
blocks that were updated. Then:
- n_t = β b_{t−1} + Δ_t;  u_t = η_s n_t;
- ρ_t = median of the last 5 accepted norms ‖u_s‖·f_s (s < t);
- f_t = min(1, c·ρ_t / ‖u_t‖), with f_0 = 1 (no reference yet);
- b_t = f_t n_t;  θ_{t+1} = θ_t + η_s b_t.
Accepted norm ≤ c·ρ_t and ≤ ‖u_t‖ (Lean: `Audit.TrustRegion.tr_accepted_le_cap`, `tr_accepted_le_u`).
c = 2 (fixed a priori from the X 130 trace: normal rounds have ratio ≤ 2.0 apart from the bumps above; the blow-up is
12×). The rescaled buffer means momentum does not carry the excess. Cost: one global norm and a 5-entry history per
round. The state lives on the Arm object, so the Flower strategy can call `dc_arms.server_round` unchanged.
Existing arms are bitwise unchanged: `code/lm/check_lm8.py` checks COVER-clip, FedNova-clip and
EBDFC-k0.4-dq-tz-cap2-shat-clip against the pre-edit dc_arms (theta_rel 0). COVER-tr1000-clip (a cap that never binds)
is bitwise equal to COVER-clip. Output: `code/results/lm/lm8dev/check_lm8.jsonl`.

## Dev numbers (used seeds, exploratory, NOT evidence for the claims below)
Plain F. The laptop rows are bf16, the d1 rows bf16 unless marked fp16; Kaggle is T4 fp16. Comparisons are within one machine.
| seed (world X) | COVER-clip | COVER-tr2-clip | rounds where the cap bound (factor) |
|---|---|---|---|
| 148 (bad), laptop | 3.156 (round 10: 4.77) | **2.844** | 2–6 (0.16, 0.14, 0.32, 0.59, 0.27) |
| 144 (bad), laptop | 3.045 | **2.846** | 1 (0.30) |
| 149 (bad), d1 | 3.236 | **2.851** | |
| 148 (bad), d1 fp16 | Kaggle fp16: 5.94 | **2.878** | |
| 130 (normal), d1 | 2.863 | **2.840** | |
More dev pairs (X 140/143/131/139, H 148, fp16 COVER-clip 148, FedNova-clip references) were still running on d1 at
commit time. They are logged in WORKLOG and do not change this design. tr1.5, the warm-up `-wu5` and the smaller step
(1.0, 0.0) were planned dev arms. They were dropped when the laptop had to stop (overheating); c = 2 is used as fixed a priori.

## Code (frozen at this commit)
`code/lm/fedlora_dc.py` (md5 58f75c3274d1f036b9f8a2ad42fd00bc) reference path on the frozen `code/lm/fedlora.py`
(md5 e5e4be071253ae2d732dcbc2b375e8f0), `code/lm/dc_arms.py` (md5 f4c54ddb154c86032bdf8fa5c32829fd).
Kaggle dataset `jeminm/iitb-lm-code` holds these versions, and the kernel asserts the md5s.
T = 40, lr0 0.2, decay 20, sketch "all". Each run writes a plain row and a +PP2 row from one trajectory.

## Design
- **Arms:** COVER-tr2-clip (the safeguard, "SAFE"), COVER-clip, FedNova-clip.
- **Server steps (LM2 picks, no retuning):** COVER-clip and COVER-tr2-clip (1.0, 0.5) in every world
  (`--hp_arm COVER-clip`). FedNova-clip (0.3, 0.5) in X and (1.0, 0.5) in H and S1 (`--tune_tag lm2t`).
- **Seeds:** 150–169 (n = 20), never used for GPT-2. Used so far: 60–102, 110–121, 130–149; the HANDOFF registry reserves
  150–169 for LM8. No row with seed 150–169 exists in `code/results/lm/`.
- **Machines (each world on one machine type; triples never split):**
  - X and H: Kaggle 2×T4, fp16 autocast, no compile. Kernel `jeminm/iitb-lm8` (`code/lm/kaggle_lm8/`). GPU0 runs seeds
    150–159 and GPU1 seeds 160–169, X first, then H.
  - S1 (secondary): d1 RTX A400, bf16, `code/lm/run_lm8_s1_d1.sh` (tmux `lm8s1`). It starts after d1's dev queue, at
    ~9 min per run, so ~9 h for 60 runs.
- **Files:** tag `lm8`, `code/results/lm/lm8_w*.jsonl`. Analysis: `code/lm/analyze_lm8.py`, written before any LM8 run,
  applies exactly these rules and writes `lm8_analysis.txt`.

## Metric and flags
F = `xent` (π-weighted mean test cross-entropy, mean of the last 4 eval marks), plain rows.
- **D1, blow-up:** the run is non-finite, or at some evaluated round (10, 20, 25, 30, 35, 40) the mean test loss exceeds
  the run's untrained round-0 loss. On LM7 this flags exactly X 139/143/144/147/148/149, H 148 and S1 148 for COVER-clip,
  and no FedNova-clip run.
- **D2, degraded:** F > (median F of the same arm and world over the 20 seeds) + 0.08.
- A non-finite run counts as F = 10.0.

## Primary rules (all must pass for "adopted")
- **P1-X, P1-H (stability):** COVER-tr2-clip has 0 D1 and 0 D2 runs among the 20 seeds in each of X and H.
- **P2-X (keeps COVER's gain):** d = F(COVER-tr2-clip) − F(FedNova-clip), same seed. Needs mean d ≤ −0.10 and a
  one-sided exact Wilcoxon p < .05.
- **P3-X, P3-H (no cost where COVER-clip was fine):** on the seeds where COVER-clip has neither D1 nor D2,
  mean[F(COVER-tr2-clip) − F(COVER-clip)] ≤ +0.01.
- All three arms must be complete on 20 seeds in X and H, or the affected rules FAIL.

## Secondary (reported, no claim on failure)
- D1/D2 counts of COVER-clip and FedNova-clip.
- COVER-tr2-clip − COVER-clip over all 20 seeds.
- COVER-tr2-clip − FedNova-clip in H.
- PP2 rows (COVER-tr2-clip+PP2 − COVER-clip+PP2).
- How often the trust region binds (rounds per run).
- S1 (d1, bf16), if run: the same flags and differences.

## Verdict wording
All primary rules pass → "The trust region removes COVER's early blow-ups on GPT-2 without losing its gain over FedNova
(preregistered, 20 fresh seeds, X and H, T4 fp16)". COVER-tr2-clip then becomes the COVER server default (spec
`03_design/algorithm_spec.md` §3a). Any failed rule is reported as a failure, with no re-analysis using other margins.
