# Workstream B: what the existing rows already say (CPU re-analysis, 2026-12-05)

Scope: directions D3 (measurement), D5, D6 (analysis), D7, D9, D11 and D13 of `PS_TEAM_PLAN.md`. Base is `origin/main` at
aa63a48. Every number below comes from a script in `scripts/` whose output is kept next to it (`*.out`).

Ground rules:
- No GPU run, no Kaggle fetch and no fresh seed were used.
- Sources are LM9 (`research/d1/lm9_res/`, seeds 170–189, worlds X/H/L/S1), LM10 (`code/results/lm/lm10_w*.jsonl`, seeds
  190–209, Q/QX), the TinyLlama exploratory rows (`scaleX_w*.jsonl`) and `bench_cost.jsonl`.
- No new theorem is claimed. The cost and wall-clock tables are accounting from measured inputs. Their assumptions are stated
  in each script's docstring, and any closed form was **[derived, Lean pending]** because no Lean toolchain was available on
  this machine; the cost-model arithmetic and the clip envelope were Lean-checked on 2026-12-09
  (`Audit.Dec09.gpt2_flops`, `envelope_pull` in the equal-norm case, `lean/STATUS.md`).

COVER below means `COVER-rtr2-r0-clip` (SAFE2), the arm the evidence supports. "Plain" is the last iterate; "+PP2" is the
averaged deployment.

---

## D3: influence measurement (`scripts/b1_influence.py`)

**Finding D3-1. The dashboard and the analysis use two different "pull" definitions, and they disagree on who to flag.**

The two definitions:
- **Analysis** (`analyze_lm10.rho`, called `pull_abs0` here): mean_t s_k,t / mean_t 1/n_t over all valid rounds. A round in
  which client k is absent counts as s = 0.
- **Dashboard** (`store.js influence()` on `dashboard/v1`, called `pull_rep` here): Σ s_k,t / Σ 1/n_t over only the rounds
  in which k reported.

Mean pull per client, k = 0..4, and how often the 1.25 threshold flags a client (percentage of 20 runs):

| world | arm | pull_abs0 (analysis) | pull_rep (dashboard) | flagged by dashboard def | flagged by analysis def |
|---|---|---|---|---|---|
| Q | COVER | .35 .65 .82 .90 .63 | .35 .77 1.10 **2.03 2.05** | clients 3, 4 in **100 %** | client 3 in 5 % |
| Q | FedNova-clip | .59 1.15 1.47 .12 .10 | .59 1.35 1.96 .25 .28 | clients 1, 2 in 95–100 % | client 2 in 85 % |
| Q | FedAvg-n | **2.93** .10 .05 .00 .00 | 2.93 .13 .07 .00 .00 | client 0 in 100 % | client 0 in 100 % |
| QX | COVER | .29 .68 .71 .99 .69 | .29 .79 .95 **2.22 2.25** | clients 3, 4 in **100 %** | client 3 in 15 % |
| QX | FedNova-clip | .41 1.24 1.36 .22 .19 | .41 1.46 1.83 .46 .55 | clients 1, 2 in 100 % | client 1 in 45 %, client 2 in 80 % |
| QX | FedAvg-n | **2.91** .11 .05 .01 .01 | 2.91 .13 .07 .03 .02 | client 0 in 100 % | client 0 in 100 % |

What this means:
- Under the dashboard definition, **every arm flags someone in 20/20 runs**, so the flag does not discriminate between arms.
- Under COVER it flags the **weak devices**, which hold the least data. That is the median-clip envelope at work (pull up to
  nκ²/(κ²+n−1) = 2.29–2.5; gap audit ed403ae, `scripts/method/s1_share_vs_norm.out`). It is not dominance.
- A judge watching the live panel would see COVER's weakest devices marked as "over-influential".

**Finding D3-2. The update share measures where the update goes, not who benefits or who dominates.**

The evidence:
- Within a run, the Spearman correlation between the cumulative dnorm²-weighted share and the per-client gain is:
  - +0.90 for COVER (Q and QX);
  - −0.55 / +0.60 for FedNova-clip (Q / QX);
  - −0.90 / +0.55 for FedAvg-n (Q / QX).
  The sign flips with the arm and the world, so share is not a proxy for benefit.
- The gap audit (ed403ae) found share ≈ squared-norm share (r = 0.965).
- Outcome-based numbers tell the dominance story directly:
  - **QX per-client gains** g_k = base CE − final CE: FedAvg-n +.06 +.19 +.25 **−.35 −.37**; COVER +.004 +.41 +.46 +.85 +.68.
    Under FedAvg-n two clients end worse than untrained.
  - **QX leave-one-out of client 0** (n = 10): removing it **improves** FedAvg-n by 0.198 nats. Under COVER it costs 0.049
    nats, and under FedNova-clip 0.035.
  - The data-rich client's cumulative share is .945 under FedAvg-n, .122 under FedNova-clip and .045 under COVER.
  - So with three arms, LOO and share rank client 0 the same way. This is three points, not a validation.
- **G_k (gain share) is unstable when the total gain is near 0.** QX FedAvg-n gives G = −0.65, −2.13 … 3.64. Show per-client
  gains in nats, not gain shares.

**Consequence for the dashboard (decision for B):**
- **Primary audit view:** per-client test CE versus its own untrained baseline (gain g_k, with "worse than untrained" in red),
  and the count of clients below baseline. This is what "can't quietly dominate" means to a judge.
- **Secondary:** update share with the **analysis definition** (absent rounds count as 0), labelled "share of the update,
  not of the benefit". Mark the 1.25 line "preregistered threshold (LM10 I2), not derived". If the reported-only pull is
  kept, show it as a separate label, not as a flag.
- **Offline, with reruns:** LOO for the data-rich client (already in LM10 QX). Exact Shapley for 5 clients needs 2⁵ = 32
  subset runs per seed (about 3.2 T4-h per seed on GPT-2), which is not feasible live. See `d3_influence.md` in the notes for
  the literature.

## D5: measured cost (`scripts/b2_cost.py`)

Per-step numbers are from `bench_cost.jsonl` (Tesla T4, fp16 autocast, the LM9/LM10 setting, batch 8 × 128). Report sizes
are from `research/d4/cost_model.out`. Totals are whole-run means over 20 seeds (T = 40), for clients k = 0..4:

| world Q | FedAvg-n | FedNova-clip | COVER |
|---|---|---|---|
| local steps | 1600 680 292 67 28 | 1600 696 308 77 30 | 1600 696 308 **52 21** |
| depth of weak clients (3, 4) | top-2 | top-2 | **full (12)** |
| compute (TFLOP) | 837 356 153 25 10 (Σ 1381) | 837 364 161 28 11 (Σ 1401) | 837 364 161 27 11 (Σ 1401) |
| GPU-seconds of local training | 144 61 26 3.9 1.6 | 144 63 28 4.5 1.8 | 144 63 28 4.7 1.9 |
| peak activation MiB above resident (479) | 1518 ×3, **797** ×2 | same | **1518** ×5 |
| upload per report (MB) | 1.475 ×3, 0.246 ×2 | same | **1.475** ×5 |
| upload per run (MB) | 59 50 43 4.1 3.4 (Σ 160) | 59 53 47 5.4 4.0 (Σ 168) | 59 53 47 **31 22** (Σ **212**) |
| measured run wall time, T4 | 400 s | 404 s | 403 s |

Reading:
- **COVER is FLOP-neutral for the weak devices by construction.** Measured T4 time is about 4 % higher (4.7 vs 4.5 GPU-s
  for client 3). Per round, 2 top-only steps cost 733
  GFLOP and 1.41 full steps cost 736 GFLOP.
- COVER costs the weak devices in two other currencies:
  - **activation memory ×1.9** (797 → 1518 MiB above resident). COVER-B's chunked schedule reduces this; see
    `research/d4` (804 MiB at full depth on d1).
  - **uplink ×6 per report**, which is **+26 % total upload per run**.
- Wall-clock ms ratio top/full is 0.654, against a FLOP ratio of 0.700. On a T4, a top-only step is cheaper in time than
  FLOPs predict, so COVER's weak devices get slightly fewer steps per second than per FLOP. Report both.
- TinyLlama-1.1B (exploratory rows, fp32, T = 30): about 3650 s per run, so **≈ 1.0 T4-h per run**.
- **Gap:** no wall time, RAM or bytes measured on the real Flower/Compose nodes yet. That waits on A's PR #17 fields.

## D6: wall-clock under straggler policies (`scripts/b3_wallclock.py`; a model, not a measurement)

Inputs:
- Device speeds are implied by the harness budgets. In one deadline D a device runs 40, 20 or 10 full-depth steps, or 4 or 2
  top-only steps. That is 40 / 20 / 10 / 2.81 / 1.41 full-depth steps per D, a **28× spread**.
- D = 3.59 s, calibrated as client 0 = 40 full steps on a T4 at fp16.

| policy | round time | reporters | domains trained at full depth |
|---|---|---|---|
| WAIT-40 (all run 40 full steps; wait for the slowest) | 28.3 × D | 5 | 5 |
| WAIT-10 | 7.1 × D | 5 | 5 |
| WAIT-2 | 1.42 × D | 5 | 5 (strong clients idle 95 % of the deadline) |
| DROP-10 (deadline D; clients that cannot finish E steps are dropped) | 1 × D | 3 | news, wiki, dialog (**legal and code lost**) |
| DROP-2 | 1 × D | 4 | code lost |
| TOP (FedNova-clip / FedAvg-n here) | 1 × D | 5 | 3 (legal, code top-only) |
| COVER | 1 × D | 5 | **5** |

- At an 8 Mbit/s uplink, COVER's full-depth report adds 1.5 s. The strong clients upload the same 1.475 MB, though, so the
  round time does not change unless weak devices also have the slowest links.
- **Bandwidth Monte Carlo** (part 2 of the script). Per-client uplinks are drawn from LogUniform[1, 100] Mbit/s, independent
  of compute (the FedScale/MobiPerf range in `d5_d6_cost_wallclock.md`); 100k draws. Ratio of round time COVER/TOP:

  | deadline D | median ratio | 90th percentile | P(ratio > 1.10) | upload share of a COVER round |
  |---|---|---|---|---|
  | 3.59 s (strong client = T4, our setting) | 1.00 | **1.90** | **0.34** | 0.60 |
  | 60 s (phone-class rounds) | 1.00 | 1.08 | 0.07 | 0.10 |

  Correlated worst case (weak devices on 1 Mbit/s, strong on 100): ratio **2.77×** at D = 3.59 s and 1.16× at D = 60 s.
  So **COVER is compute-neutral but not always time-neutral.** With short rounds, its 6× weak-device upload can dominate.
  The D4 nested-rank variant (r_w = 4, half the upload) is the direct fix. On phone-scale rounds the cost is ≤ 16 %.
- **Scope note:** the harness spread is 28× in compute, wider than the "about one order of magnitude" compute spread the
  device literature reports (FedScale/AI Benchmark, PAPAYA). Say "a stress case" on the slide.
- **The deployed-practice baseline the PS hints at (deadline + drop stragglers) has never been run on GPT-2.**
  - `fedlora.alloc` already has a `NoWeak` arm (weak clients do 0 steps), which is DROP-3.
  - A `WAIT-E` arm is the `full-same` allocation, paid for in wall-clock.
  - Both exist in code and neither has rows. This is the cheapest D6/D7 GPU item.

## D7: how strong are the baselines? (`scripts/b6_oracle_baselines.py`)

**FedAvg-n was never tuned.** It ran at (η_s, β) = (1.0, 0.0) with COVER's local lr0 0.2 in every campaign. FedNova-clip
was tuned (0.3 or 1.0, 0.5).

FedAvg-n's test CE **rises after round 10** in X, L and QX (X median 3.164 at round 10, then 3.311 at round 40; untrained
3.308), so it ends no better than untrained.

**Best-stored-mark stopping.** Give each baseline its best eval mark, picked with the test set. Even so, COVER's *final* CE
still wins:

| world | COVER − FedAvg-n, final (HL) | COVER − FedAvg-n, **oracle-stopped** (HL, wins) | COVER − FedNova-clip, oracle (HL, wins) |
|---|---|---|---|
| X | −0.471 | **−0.345, 20/20** | −0.161, 20/20 |
| L | −0.461 | **−0.316, 19/19** | −0.150, 20/20 |
| QX | −0.522 | **−0.374, 20/20** | −0.156, 20/20 |
| H / Q / S1 | +0.006 / +0.005 / +0.027 | +0.012 / +0.011 / +0.033 | +0.021 / +0.016 / +0.025 |

- About **70 % of the naive-FedAvg gap survives stopping FedAvg at its best stored mark**. That mark is the first one
  (round 10) in 18/20 (X), 17/19 (L) and 18/20 (QX) seeds, so the true early-stopped FedAvg-n may be lower. **This is not
  an upper bound.** A tuned FedAvg-n with `dense_eval` over rounds 1–15 settles it.
- Oracle stopping does **not** stand in for tuning the local lr, the server step or the local steps. A tuned-FedAvg-n run is
  still needed for a fair claim; the gap audit's P1 item 1 is about 2 T4-h.
- In the alike worlds (H, Q, S1), COVER's small cost grows when baselines are stopped at their best. Keep the existing
  "no win when devices are alike" wording.

## D9: scale (status only)

- **TinyLlama exploratory** (seeds 100/101; dev, not confirmatory): COVER 2.099 / 2.112 vs FedNova-clip 2.156 / 2.170 vs
  FedAvg-n 2.175 / 2.234 (untrained 2.354 / 2.352). COVER-clip without the trust region diverges on seed 101 (3.964).
- **SCALE2** (`code/results/lm/prereg_scale2.md`, seeds 210–215, kernel `alibabawan/iitb-lm-scale2`) is **not fetched into
  the repo**. This pass did not fetch it, because that needs another person's Kaggle credentials. With n = 6, S-A and S-B
  pass only at 6/6 wins.
- Cost: about 1.0 T4-h per TinyLlama run at T = 30 and 5 clients. A 20-seed × 3-arm campaign is about 60 T4-h, which exceeds
  free Kaggle quota for one account and week. That is why scale beyond SCALE2 needs the rental.
- There are still only 5 clients and 5 domains. Literature for more clients is in `d9_d11_scale_eval.md`.

## D11: what judges should see (`scripts/b4_eval.py`, figure `figures/b4_convergence.svg`)

**Data limit.** Rows hold 6 eval marks (rounds 10, 20, 25, 30, 35, 40) plus the untrained base, or 14 marks for LM6 at
T = 120. A loss-vs-round figure is therefore 7 points per curve. Denser curves need `dense_eval=True` on new runs. No model
checkpoints are saved, so **task-level text samples need new runs** with `keep_theta`.

Final test CE, median over seeds, as perplexity change (exp(d) − 1). COVER is compared with naive FedAvg and with tuned
FedNova, last iterate:

| world | vs naive FedAvg | vs FedNova (tuned) | worst client (wiki) vs FedNova |
|---|---|---|---|
| X | **−37.9 %** ppl (−0.476 nats, 20/20) | **−15.5 %** (20/20) | −1.3 % (15/20) |
| L (client departs) | −37.0 % (19/19) | −16.4 % (20/20) | **+2.5 % (0/20)** |
| QX (data-rich, off-domain) | −41.1 % (20/20) | −15.1 % (20/20) | −1.1 % (13/20) |
| H / Q (mixed) | +0.5 % / +0.4 % | +1.2 % / +0.8 % | +2.1 % / +1.7 % |
| S1 (IID) | +2.5 % | +1.7 % | +1.6 % |

With PP2 deployment, X goes from −32.3 % (vs FedAvg) to −16.3 % (vs FedNova), and the worst client improves on 20/20
(−3.3 %).

What judges should take from this:
- The gain is concentrated in the weak domains: legal −0.51 / −1.19 nats and code −0.34 / −1.02 nats in X, vs FedNova / vs
  FedAvg.
- **The worst client (wiki) barely moves.** COVER does not raise the floor of the hardest domain. Say so: the PS phrase is
  about weak *devices*, and wiki is a mid-compute device.
- **Naive FedAvg ends no better than an untrained model on average** in X, L and QX: 3.30 vs 3.31 untrained in X, 3.36 vs
  3.32 in QX. Its legal and code CE rise above untrained. This is the clearest picture of "quiet dominance" for the deck.
  The convergence figure shows it: FedAvg dips at round 10, then climbs.
- "Time-to-quality": COVER passes FedNova's *final* CE by round 10 in X, L and QX. The marks are coarse, so this means "by
  the first eval mark".

## D13: reproducibility (`scripts/b5_results_index.py` → `results_index.csv`)

The index covers 75 result files: tag, node, device and precision (**inferred** from the node prefix: `k`/`s` Kaggle T4 fp16,
`d` d1 A400 bf16, `L` laptop RTX 4050 bf16), the prereg and analysis file, the commit that added the file, rows, worlds and
seeds.

Findings:
1. **Rows carry no device, precision, commit or tag field.** Provenance depends on filename conventions. 16 of 75 files have
   no inferable device; 22 of 75 have a prereg.
2. **Two different files are both named `lm9_wd0.jsonl`.**
   - `code/results/lm/` holds 160 rows (S1 only); md5 7220ec2a.
   - `research/d1/lm9_res/` holds 574 rows (X, H, L, S1); md5 17348124. `research/d1/lm9_fetch/` holds a second copy of it.
   - `analyze_lm9.py` reads `code/results/lm/` by default, so a rerun from main would read the incomplete file.
   - Fix: copy the complete set into `code/results/lm/` under a new name, or record which one is canonical.
3. `lm7x_wL0.jsonl` (80 rows, LM7's Q/L extension) still has no analysis file. This was gap-audit item #2, still open.
4. Kaggle fp16 and laptop bf16 give different numbers for the same seed: X 175 SAFE2 2.907 (fp16) vs 2.872 (bf16), from the
   2026-12-04 WORKLOG. Device must be a blocking factor. Never pair across devices. The index makes that checkable.

5. **Cross-device pairing check** (`scripts/b7_rigour_checks.py`). Only one campaign mixes devices inside a seed pair: LM1
   world X (seeds 61–69). There, FedAvg-n ran on Kaggle (`lm1e_wk*`) and the other arms on `lm1e_w0`. The LM1 headline
   (COVER vs FedNova) is within one device. Any LM1 "COVER vs FedAvg-n" paired number is cross-device. LM9 X splits seeds
   between Kaggle (8) and d1 (12), but every arm of a given seed ran on the same device. That makes it a stratum, which is
   fine, as long as it is reported as one.
6. **Binomial numbers re-checked with scipy** (`b7_rigour_checks.out`):
   - 0/20 blow-ups → upper bound 13.9 % one-sided 95 % Clopper–Pearson (16.8 % two-sided; Wilson 16.1 %). Label it
     "one-sided".
   - The order-statistic CI [x(6), x(15)] for the median paired difference has 95.86 % coverage at n = 20.
   - 19/20 wins → P(win) one-sided 95 % lower bound 0.784; 18/20 → 0.717.
   - Sign test 18/20 survives Bonferroni over 41 rules (p 0.0002); 17/20 does not (p 0.00129 > 0.00122).
   - 41 uncorrected tests have a familywise error rate of 0.88.

Recommended next step (CPU): every runner writes `device`, `precision`, `git_commit`, `tag` and `prereg_md5` into each row.
That is a new-file wrapper, so frozen files stay untouched.
