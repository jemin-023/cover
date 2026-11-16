# Raw inputs extract (read-only; no interpretation beyond simple averages)

Paths are relative to /home/Jemin/Projects/iitb/. Averages computed with python3 -I over the JSONL rows.

## 1. tau^2, noise, mu2 per block (code/results/lm/tau_start.jsonl)

- Source: `code/results/lm/tau_start.jsonl`, 36 rows = 3 worlds x 12 seeds (60-69, 100, 101). Keys: `world`, `seed`, `tau2`, `noise`, `mu2` (12-element lists, blocks 0-11), `at`. All rows have `at = "start"`.
- `code/results/lm/tau_dev.jsonl` is **empty (0 bytes)**: dev-point tau^2 = NOT FOUND.
- Lower = mean of blocks 0-9, top = mean of blocks 10-11.

Per-seed tau2 (seeds 60,61,62,63,64,65,66,67,68,69,100,101):

| World | Group | per-seed values | mean over seeds |
|---|---|---|---|
| X | lower tau2 | 1.128e-5, 1.336e-5, 1.372e-5, 1.193e-5, 1.282e-5, 1.418e-5, 1.004e-5, 1.410e-5, 1.077e-5, 1.189e-5, 1.319e-5, 1.164e-5 | 1.241e-5 |
| X | top tau2 | 2.34e-6, 2.39e-6, 2.51e-6, 2.61e-6, 2.45e-6, 2.32e-6, 2.31e-6, 2.64e-6, 2.33e-6, 2.30e-6, 2.58e-6, 2.61e-6 | 2.450e-6 |
| H | lower tau2 | 2.58e-6, 3.10e-6, 3.02e-6, 3.05e-6, 2.64e-6, 2.59e-6, 3.07e-6, 3.86e-6, 3.93e-6, 3.69e-6, 2.89e-6, 2.76e-6 | 3.099e-6 |
| H | top tau2 | 5.9e-7, 6.4e-7, 5.1e-7, 5.5e-7, 5.8e-7, 5.7e-7, 6.5e-7, 4.8e-7, 5.7e-7, 7.3e-7, 5.7e-7, 4.2e-7 | 5.716e-7 |
| S1 | lower tau2 | -1e-8, -1.8e-7, 9e-8, 4.7e-7, 3.2e-7, -1.8e-7, 6.3e-7, 5.1e-7, 2.6e-7, 1.3e-7, 1.6e-7, 5e-8 | 1.880e-7 |
| S1 | top tau2 | 1e-8, -3e-8, 0, 3e-8, -2e-8, 1e-8, 3e-8, 1e-8, 3e-8, 1e-8, 1e-8, 1e-8 | 8.0e-9 |

S1 tau2 values include negative entries (estimator noise around ~0); the S1 top-block value is at the resolution of the estimator.

Means over seeds for noise and mu2 (per-seed lists are in the JSONL):

| World | noise lower (0-9) | noise top (10-11) | mu2 lower | mu2 top |
|---|---|---|---|---|
| X | 1.273e-5 | 1.019e-6 | 6.205e-6 | 1.842e-6 |
| H | 1.394e-5 | 1.234e-6 | 6.044e-6 | 1.765e-6 |
| S1 | 1.490e-5 | 1.344e-6 | 6.349e-6 | 1.824e-6 |

Per-seed noise ranges: X lower 7.51e-6 to 2.10e-5; H lower 9.63e-6 to 1.684e-5; S1 lower 1.029e-5 to 2.417e-5. Top-block noise ranges: X 8.6e-7 to 1.4e-6; H 1.11e-6 to 1.32e-6; S1 1.15e-6 to 1.67e-6.

Small-net heterogeneity (tau^2 per block) for worlds S2, REV, O, L, M: NOT FOUND in the JSONL form. The closest files are in section 6 (wp3_tau.txt gives tau_low^2 and tau_top^2 for W-worlds on the deep-net pilot).

## 2. Predictability residual (code/results/lm/separability.*)

Files report `err` (relative error) and `err_sig` (noise-corrected error). The task's r = 1 - R^2 is **not reported directly**; the printed value is the error ratio. Labels in the file: `within` (within-domain) and `new` (unseen-domain). The literal phrase "unseen-domain" does not appear; `new` is the label used.

Verbatim summary lines from `code/results/lm/separability.txt`:

```
D2 separability, world X, seed 60, start point; 5 clients x 4 shards; x = top layers 10-11 (half A), z = layers 0-9 (half B)
within: err (CV lambda) 0.305, noise-corrected 0.168; noise share of baseline 0.164; lambda chosen [0.1]
new   : err (CV lambda) 0.922, noise-corrected 0.911; noise share of baseline 0.125; lambda chosen [0.001, 0.1]

D2 separability, world X, seed 61, at start; 5 clients x 4 shards; x = top layers 10-11 (half A), z = layers 0-9 (half B)
within: err (CV lambda) 0.339, noise-corrected 0.151; noise share of baseline 0.222; lambda chosen [0.1]
new   : err (CV lambda) 1.194, noise-corrected 1.234; noise share of baseline 0.169; lambda chosen [0.01, 0.1, 1.0]

D2 separability, world X, seed 60, at theta_lm1e_X_FedNova_60.npz; 5 clients x 4 shards; x = top layers 10-11 (half A), z = layers 0-9 (half B)
within: err (CV lambda) 0.206, noise-corrected 0.076; noise share of baseline 0.141; lambda chosen [0.1]
new   : err (CV lambda) 0.940, noise-corrected 0.933; noise share of baseline 0.104; lambda chosen [0.1]
```

Source of the same numbers in JSON: `code/results/lm/separability.jsonl` (3 rows; keys `within`, `new`, each with `err` and `err_sig`). Log files `separability.log`, `separability_60end.log`, `separability_61.log` carry the same `within:` lines (log lines 23 for each). `separability.log` also has per-client per-shard lines `|x|`, `|z|`, `noise trace`.

Quick averages (simple): within err_sig over the 3 rows = (0.168 + 0.151 + 0.076)/3 = 0.132; new err_sig = (0.911 + 1.234 + 0.933)/3 = 1.026.

## 3. LM analysis summaries

### lm1 (seeds 60-69, code/results/lm/lm1_X_analysis.txt, lm1_H_analysis.txt, lm1_S1_analysis.txt)

Tuned (eta_s, beta) picks, from table headers: X: FedNova (0.3, 0.5), COVER (0.3, 0.5), top-same (0.3, 0.5). H: FedNova (1.0, 0.5), COVER (0.3, 0.5). S1: FedNova (1.0, 0.5), COVER (0.3, 0.5).

Mean F_pi (lm1_*_analysis.txt, arm table):

| World | FedNova | COVER | top-same | base |
|---|---|---|---|---|
| X | 2.9760 | 2.9390 | 2.9771 | 3.3138 |
| H | 2.7630 | 2.8073 | (not run) | 3.3167 |
| S1 | 2.7382 | 2.7812 | (not run) | 3.3106 |

Paired differences (`paired vs FedNova` block; "seeds better/n" = win count):

- X: COVER - FedNova F_pi -0.0371 ± 0.1747 (9/10 wins, p 0.5). COVER - FedNova worst CE +0.1394 ± 0.1398 (0/10, p 0.01). weak CE -0.2294 (9/10, p 0.02). top-same - FedNova F_pi +0.0011 ± 0.0021 (3/10, p 0.1).
- H: COVER - FedNova F_pi +0.0443 ± 0.0126 (0/10, p 1e-06). worst CE +0.0665 ± 0.0125 (0/10, p 4e-08).
- S1: COVER - FedNova F_pi +0.0430 ± 0.0061 (0/10, p 3e-09). worst CE +0.0428 ± 0.0050 (0/10, p 6e-10).

Verbatim summary line, X: `COVER      F_pi -0.0371±0.1747 (9/10) [p 0.5]; worst CE +0.1394±0.1398 (0/10) [p 0.01]; weak CE -0.2294±0.2641 (9/10) [p 0.02]`
Verbatim summary line, H: `COVER      F_pi +0.0443±0.0126 (0/10) [p 1e-06]; worst CE +0.0665±0.0125 (0/10) [p 4e-08]; weak CE +0.0486±0.0145 (0/10) [p 2e-06]`
Verbatim summary line, S1: `COVER      F_pi +0.0430±0.0061 (0/10) [p 3e-09]; worst CE +0.0428±0.0050 (0/10) [p 6e-10]; weak CE +0.0436±0.0063 (0/10) [p 4e-09]`

Blow-up counts: NOT FOUND in lm1 analysis files (no blow-up field).

### lm2 (seeds 70-79, code/results/lm/lm2_analysis.txt)

Tuned picks (verbatim): `tuned (eta_s, beta) X: {'COVER-clip': [1.0, 0.5], 'FedNova-clip': [0.3, 0.5], 'FedNova': [0.3, 0.5]}`; `tuned (eta_s, beta) H: {'COVER-clip': [1.0, 0.5], 'FedNova-clip': [1.0, 0.5], 'FedNova': [1.0, 0.5]}`; `tuned (eta_s, beta) S1: {'COVER-clip': [1.0, 0.5], 'FedNova-clip': [1.0, 0.5], 'FedNova': [1.0, 0.5]}`.

Mean F_pi (lm2 arm tables):

| World | FedNova-clip | COVER-clip | FedNova | COVER-ckpt-clip | base |
|---|---|---|---|---|---|
| X | 2.9821 | 2.8662 | 2.9638 | 3.2392 | 3.3034 |
| H | 2.7512 | 2.7747 | 2.7538 | - | 3.3044 |
| S1 | 2.7356 | 2.7606 | 2.7389 | - | 3.3149 |

Paired differences (COVER-clip minus FedNova-clip, unless noted):

- X F_pi mean -0.1159, median -0.1547, wins 9/10, t p 0.0129, boot95 [-0.1641, -0.0382]. Verbatim: `M1 X F_pi COVER-clip - FedNova-clip: n=10 mean -0.1159 median -0.1547 wins 9/10  t p 0.0129  boot95 [-0.1641, -0.0382]  Wilcoxon1 p 0.042  -> MET`
- X vs FedNova (unclipped): mean -0.0975, wins 9/10. Verbatim: `M2 X F_pi COVER-clip - FedNova: n=10 mean -0.0975 median -0.1389 wins 9/10  t p 0.0264  boot95 [-0.1439, -0.0214]  -> MET`
- H F_pi mean +0.0235, wins 0/10. Verbatim: `M4 H F_pi COVER-clip - FedNova-clip: n=10 mean +0.0235 median +0.0197 wins 0/10  t p 0.00191  boot95 [+0.0143, +0.0343]  -> FAIL (bar <= +0.005)`
- S1 F_pi mean +0.0250, wins 0/10. Verbatim: `M4 S1 F_pi COVER-clip - FedNova-clip: n=10 mean +0.0250 median +0.0229 wins 0/10  t p 3.42e-05  boot95 [+0.0192, +0.0315]  -> FAIL (bar <= +0.005)`
- X weak CE mean -0.3398, wins 9/10. Verbatim: `M3 X weak CE COVER-clip - FedNova-clip: n=10 mean -0.3398 median -0.3997 wins 9/10  t p 0.000284  boot95 [-0.4168, -0.2172]  -> MET`
- Reach-sketch ablation (lm2s, X): COVER-clip - FedNova-clip F_pi -0.1418 ± 0.0330, wins 10/10. Verbatim: `M7 X F_pi COVER-clip - FedNova-clip, reach sketch: n=10 mean -0.1418 median -0.1596 wins 10/10  t p 2.67e-07  boot95 [-0.1592, -0.1209]  -> MET`
- Secondary M6 (COVER-ckpt-clip - FedNova-clip, X): mean +0.2571, median -0.1158, wins 7/10, p 0.464 -> NOT MET.

Blow-ups (M5): `M5 blow-ups in 30 COVER-clip eval runs: [('X', 75)]  -> NOT MET`. Descriptive: FedNova-clip 30 runs none; FedNova 30 runs none.

Verdict line (verbatim): `VERDICT: WIN in X only (M4 or M5 not met)`

Worst-client CE (descriptive, verbatim): `H worst CE COVER-clip - FedNova-clip: n=10 mean +0.0331 median +0.0290 wins 0/10 ...`; `S1 worst CE COVER-clip - FedNova-clip: n=10 mean +0.0245 median +0.0233 wins 0/10 ...`; `X worst CE COVER-clip - FedNova-clip: n=10 mean +0.0251 median +0.0005 wins 5/10 ...`.

## 4. Compute ratio (code/results/lm/bench_cost.jsonl and bench_cost.log)

Top/full ratios (computed from `bench_cost.jsonl`, keys `top`, `full` with `flops` and `ms`):

| GPU | precision | batch | seq | top/full FLOPs | top/full ms |
|---|---|---|---|---|---|
| T4 | fp16 | 8 | 128 | 0.700 | 0.654 |
| T4 | fp16 | 4 | 512 | 0.674 | 0.639 |
| T4 | fp16 | 8 | 512 | 0.674 | 0.639 |
| T4 | fp32 | 8 | 128 | 0.700 | 0.637 |
| T4 | fp32 | 4 | 512 | 0.674 | 0.625 |
| T4 | fp32 | 8 | 512 | 0.674 | 0.685 |

Analytic MAC top/full: 0.704 (jsonl `analytic_top_full`). Verbatim from log: `top/full_flops 0.674  top/full_ms 0.639  top/ckpt_flops 0.503  top/ckpt_ms 0.488  full/ckpt_flops 0.747  full/ckpt_ms 0.763` (fp16, batch 4, seq 512). The log's per-run ms values differ from the jsonl first-row ms (log fp16 b8 s512 top 228.8 ms, full 358.3 ms; jsonl fp16 b8 s128 top 58.7 ms, full 89.8 ms); both are reported as found.

## 5. lm1e / lm2e runs: steps and ok flags

- The `steps` field is a **5-element list per row (one per client)**, not a scalar. Client 0 is always 1600. Sum is not a single number. Lists per row, e.g. `[1600, 684, 292, 67, 32]` in lm2e_wL0.jsonl.
- The `ok` field does **not exist** in any lm1e/lm2e file: ok=false count = NOT FOUND (0 rows with a false flag; no flag keys found).

Row counts per (world, arm):

| File | (world, arm): rows |
|---|---|
| lm1e_w0.jsonl (51 rows) | X FedNova 10, X COVER 10, X top-same 10, X FedAvg-n 1, H FedNova 10, H COVER 10 |
| lm1e_wk00.jsonl (15) | S1 FedNova 10, X FedAvg-n 5 |
| lm1e_wk10.jsonl (14) | S1 COVER 10, X FedAvg-n 4 |
| lm2e_wL0.jsonl (30) | H FedNova-clip 10, H COVER-clip 10, H FedNova 10 |
| lm2e_wk0.jsonl (35) | X FedNova-clip 5, X COVER-clip 5, X FedNova 5, S1 FedNova-clip 5, S1 COVER-clip 5, S1 FedNova 5, X COVER-ckpt-clip 5 |
| lm2e_wk1.jsonl (35) | same arm/world layout as wk0, 5 each |

Other lm runs (lm1t, lm2t, lm2s) use the same 5-element `steps` list and no `ok` field.

## 6. Small-net heterogeneity, noise, step ratio, crossover

- `code/results/smallnet_e12_hetero.txt` (E6b, T=200, seeds=3): no tau^2 or sigma^2 numbers. Key rows: `CHORUS 0.448 0.282 0.282 [xent c4 3.226] 2.0017 0.0129` ; `CHORUS-het 0.446 0.290 0.290 [xent c4 3.169] 2.0181 0.0101`; `central-pi 0.436 0.359 0.359 (oracle reference)`.
- `code/results/toy_sim_v5_hetero.txt`: Scenario E (T=400, seeds=5). Key rows verbatim: `CHORUS 0.561 0.729 2.025 - 0.035 2.068`; `CHORUS-het 0.724 0.843 0.828 - 0.035 2.190`; `CHORUS-curv 0.484 0.708 0.008 - 0.008 2.219`.
- `code/results/wp3_tau.txt` (deep-net pilot, start/end tau^2 per block group). Verbatim: `W0_0 start: tau_low^2 1.841e-03 tau_top^2 1.450e-03  end: tau_low^2 2.740e-04 tau_top^2 2.150e-04`; `W0_0.4 start: tau_low^2 4.999e-03 tau_top^2 7.036e-03  end: tau_low^2 8.683e-04 tau_top^2 2.395e-03`; `W0.6_0.15 start: tau_low^2 6.304e-03 tau_top^2 8.954e-03  end: tau_low^2 7.171e-04 tau_top^2 2.103e-03`.
- `code/results/floor_slack_small.txt` and `floor_slack_deep.txt`: slack and realised gain (no tau^2). Verbatim: `S2 +0.1247 +0.1423 5/5`; `REV +0.1390 +0.0620 4/5`; `O +0.1771 +0.0871 4/5`; `L +0.0652 +0.0383 3/5`; `S1 +0.0091 +0.0290 5/5`; `Spearman(slack difference, realised gain) = 0.70; Pearson = 0.63`. Deep file: `W0_0 +0.0020 +0.0852 5/5`, `W0_0.15 -0.0026 +0.0950 5/5`, `W0_0.4 +0.0040 +0.0920 5/5`.
- `code/results/confirm_c3_analysis.txt`, `confirm_c2_analysis.txt`, `wp2_table_M2_analysis.txt`: deep-ckpt vs FedNova F_pi, e.g. `S2 deep-ckpt - FedNova: F_pi -0.0632 ± 0.0653 (8/10)`; `REV deep-ckpt - FedNova: F_pi -0.0709 ± 0.0519 (8/10)`; `O deep-ckpt - FedNova: F_pi -0.0771 ± 0.0814 (8/10)`. No crossover number in these.
- `code/results/check_07_coverage.txt` lines 36 and 52 (crossover, closed form): `[3] closed-form crossover R*  form=          30 ... (full better iff R > R*)`; `[4c] crossover R* (same formula, R = R_HB) form=          30 ... PASS`. Also `[3] beta=0.50 R=3 form=top 13.87 full 42.67` (cost).
- `code/results/k6_crossblock.txt`: ridge cross-block prediction errors, e.g. `0 ridge-best 0.0000 0.0002`, `200 ridge-LOO 0.1924 0.0718`. No tau^2 or sigma^2.
- Step ratio: `code/deepnet.py` line 10 (not a results file): `24.0k vs 12.0k MAC/sample for a top-two step (ratio 2.005), so deep = s//2 full-depth steps.` Sweep of the step ratio in results files: NOT FOUND.
- smallnet_e10_departure.txt, smallnet_e11_exit_summary.txt, smallnet_e13_function_space.txt: E6b departure/availability tables (accuracy only); no tau^2, noise or crossover.
- Small-net per-block tau^2 for S2, REV, O, L, M: NOT FOUND.

## 7. Curvature (Hessian eigenvalues, L, PL constant)

- `code/results/diag_drift_v3.txt` line 1 (verbatim): `true curvature^2 of client 4 (top block) = 1.465`. Table columns `lam_4` (~0.20) and `omega_4` are present, not defined in that file. This is the only curvature number in results.
- `code/results/toy_sim_v5_hetero.txt`: method name `CHORUS-curv`. No number defined as a curvature constant.
- Grep for `hessian`, `lambda_max`, `eig`, `curv`, `smooth`, `PL`: hits only in code files `chorus.py`, `smallnet.py`, `diag_drift.py`, `check_07_coverage.py` (code, not results); no Hessian eigenvalue, L or PL constant artifact in code/results.
- Smoothness L: NOT FOUND. PL constant: NOT FOUND. Hessian eigenvalues: NOT FOUND.
