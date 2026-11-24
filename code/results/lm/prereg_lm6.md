# Preregistration — LM6 (long horizon, old method) and the engine statistical check (written 2026-11-24, BEFORE any run)

Both parts run unattended on d1 (RTX A400 4 GB), queued by `code/lm/run_queue_d1_24h.sh` (tmux `d1q`, resumable).
Nothing here tests COVER+DC / drift memory / COVER+DQ / PP2: those arms do not exist in `fedlora.py` yet. This is
progress on the frozen COVER-clip method while they are being built.

## Part A — engine statistical check (`code/lm/fedlora_fast.py`, via `code/lm/run_fast.py`)

**Why.** The fp32 per-round test `test_fast_equiv.py` FAILED its preregistered CE bar on 2 of 4 runs (max |dCE| 1.3e-4 and
1.5e-4 vs 1e-4; gradients 3e-6..6e-6 and theta bar PASS; the reference differs from itself by up to 3.2e-4 in theta on the
same runs, see WORKLOG 2026-11-24). Declared post-hoc amendment: the engine must also pass this statistical check before it
is used for any confirmatory run.

**Setup.** World X, arms COVER-clip and FedNova-clip, seeds 80–99, T = 40, bf16, `--tune_tag lm2t` (same hp as LM3:
COVER-clip (1.0, 0.5), FedNova-clip (0.3, 0.5)), sketch "all", R = 2 seeds per batch, `FEDLORA_COMPILE=0`. Reference =
the recorded LM3 runs (`code/results/lm/lm3_wd0.jsonl`, same seeds, same machine, `fedlora.py`).
The sketch A is a random draw (the SVD is not reproducible), so per-seed differences are noise; only means are tested.

**Rule** (d = F_pi(engine) − F_pi(LM3 reference), per seed and arm; n = 20; t-interval 95 %):
- **E1:** |mean d| ≤ 0.010 nats for each arm.
- **E2:** the half-width of the 95 % t-interval of mean d is ≤ 0.020 for each arm (otherwise INCONCLUSIVE, not a pass).
- **E3:** the engine's paired X effect (COVER-clip − FedNova-clip, mean over the 20 seeds) ≤ −0.100 (LM3 recorded −0.145).
- PASS = E1 and E2 and E3. FAIL = any of E1/E3 violated with E2 met. Per-run seconds and peak VRAM are reported.

## Part B — LM6: does the COVER-clip effect persist at 3x the training length? (frozen `fedlora.py`)

**Frozen setup.** Code `code/lm/fedlora.py` (md5 e5e4be071253ae2d732dcbc2b375e8f0), unchanged. Same machine, versions and
precision as LM3 (bf16; compile on, retried once with FEDLORA_COMPILE=0 on failure). Server (eta_s, beta) from the LM2
tuning (`--tune_tag lm2t`), NOT retuned for T = 120: X COVER-clip (1.0, 0.5), FedNova-clip (0.3, 0.5); H as picked by
`pick(lm2t)`. **T = 120, lr0 = 0.2, decay 20.0 (unchanged, so the step size reaches lr0/7 at the end)**, sketch "all".
The hyperparameters were tuned at T = 40; that is a declared limitation, applied equally to both arms.
Seeds: **world X 110–121 (12 pairs), world H 110–117 (8 pairs)**, pairs in seed order, X first. Wall-clock cap 20 h; the
analysis uses every seed with both arms finished and requires n >= 8 in X and n >= 6 in H, else the part is "incomplete".
Estimated 1470 s per run, about 16 h for 40 runs.

**Decision rules** (Delta = COVER-clip − FedNova-clip per seed, F_pi = mean of the last 4 evals; blow-up = non-finite):
- **M1 (X primary):** mean Delta < 0, >= 75 % of paired seeds better, one-sided paired Wilcoxon p < .05.
- **M2 (X weak clients 3, 4):** mean Delta < 0 with one-sided Wilcoxon p < .05.
- **M3 (X persistence):** mean Delta <= −0.0725 (at least half of LM3's −0.145 at T = 40).
- **M4 (H regret does not grow):** mean Delta_H <= +0.0255 (the T = 40 regret of LM4-H). Also reported: whether
  mean Delta_H <= +0.005 (N1 of LM4; expected to FAIL again).
- **M5:** at most 1 blow-up among the COVER-clip runs in each world; a blow-up counts as a loss.
- Reported with no rule: worst-client CE, per-client CE, learning curves (`hist`), run times.

Results: `code/results/lm/lm6_w*.jsonl` on d1, copied here afterwards. The analysis script applies exactly these rules.

## Part C — D2 floor check extension (EXPLORATORY, no rule)

`separability.py` at the start point and at the stored LM1 trained models (X and H, seeds 60–69, FedNova and COVER) after
Parts A and B. Seeds 60–69 are not fresh, no claim will rest on it beyond "the within/new predictability pattern of
`separability.txt` holds / does not hold on more seeds".
