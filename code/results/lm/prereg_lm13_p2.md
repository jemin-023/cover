# Prereg LM13-P2 (DRAFT, not frozen): FedProx, FedAdam, MIFA and trimmed mean against COVER on GPT-2 (Workstream B item D7, "P2"). Written 2026-12-09 before any LM13-P2 row exists

**Status.** Draft for the lead's review. It becomes binding only when the lead freezes it (add the freeze date, the md5 of `lm13_run.py` and of the kernel generator, and the final value of `lr0` below). Nothing here has run on a GPU.

**Question.** The workstream-B report (`research/2026-12-05_b_workstream/reports/COVER workstream B research.md`, D7) lists four baselines that GPT-2 has never been run against.
Does COVER (COVER-rtr2-r0-clip, "SAFE2") still beat each of them once each is tuned on a small grid, in world X (confirmatory) and QX (descriptive)?
LM11/LM12/LM13-A answered the same question for a tuned FedAvg-n (COVER beats it by about 0.27 nats in X and QX); P2 asks it for four methods that change one thing in FedAvg-n each: the local objective, the server optimiser, the memory of absent clients, the robust aggregator.

**Derivations.** None are claimed. The four methods are algorithm definitions taken from the literature (FedProx: Li et al. 1812.06127; FedAdam: Reddi et al. 2003.00295, Alg. 2; MIFA: Gu et al. 2106.04159; trimmed mean: Yin et al. 1803.01498). The workstream report's regime arguments (prox cap exp(-eta mu K), tau vs |Delta B|, MIFA memory) remain [derived, Lean pending] and are not used as claims here. The selftest below is a numerical/bitwise code check, not a Lean statement.

## Code
LM10 frozen set unchanged (fedlora e5e4be07, fedlora_dc 58f75c32, dc_arms 047ac69c, fedlora_inf 7399a133, check_inf f3119952) plus one new launcher `code/lm/lm13_run.py` (md5 asserted by the kernels).
It edits no frozen file: inside `apply_patch()` it (1) lets the four new arm names parse (as the "FedAvg-n" twin of `dc_arms.Arm`, then name/kind/params restored), (2) replaces `dc_arms.server_round` by a dispatcher that calls the frozen function unchanged for every arm without an LM13 kind (and for FedProx), (3) replaces `fedlora.Fed.local` by a wrapper that calls the frozen method unchanged unless a FedProx run has switched the proximal solver on.
Rows are `fedlora_dc.run_ref` rows (plain and `+PP2`, `hist` at the standard 6 marks), the same format as LM11/LM12. `fedlora_inf` is not used (no influence ledger; the ledger assumes the COVER/FedAvg-n aggregation).
`lm13_run.py selftest` (CPU, cached gpt2, about 11 minutes on the laptop under `memguard -m 3G`, peak about 1.9 GB; `LM13_SKIP_MODEL=1` runs only the model-free checks in 3 s) proves:
- every other arm name parses identically with and without the patch (22 names) and the frozen server step is bitwise unchanged for COVER-clip, FedNova-clip, NoWeak, COVER-rtr2-r0-clip, FedAvg-n;
- (a) FedProx at mu = 0 through the re-implemented local loop equals the frozen `Fed.local` bitwise, and at mu > 0 obeys the two-step identity raw_prox - raw_0 = -lr mu raw_1step; through `run_ref` on a tiny CPU world the FedProx-mu0 row equals the FedAvg-n row bitwise (xent, per-client CE, history, steps, PP2 row), with FedAvg-n run twice as the determinism control;
- (b) FedAdam in its identity limit (beta1 = 0, beta2 = 1, tau = 0.5, eta = 1: m = Delta, v = tau^2 = 0.25, so eta m / (sqrt(v) + tau) = Delta / 1.0 = Delta exactly) equals FedAvg-n bitwise, synthetic over 5 rounds with partial participation and through `run_ref`; the general formula matches an independent numpy reference to 1e-5 relative;
- (c) MIFA with every eligible client reporting each round equals FedAvg-n bitwise (plain and heavy-ball step), synthetic and through `run_ref`; with absences it matches a numpy reference of the stale-memory rule (zero before the first report, weights renormalised over the clients that can train the layer), and a round with no reporter still steps;
- (d) trimmed mean with 1 or 2 reporters equals the plain mean (1: the delta itself, 2: (a+b)/2 bitwise); with 3, 4, 5 reporters it equals the numpy sort-and-trim reference (3 reporters = coordinate-wise median, bitwise); layers without a reporter do not move.
GPU bitwise equality is not claimed (GPU kernels are not deterministic); the kernel runs the CPU selftest first and a GPU smoke gate (below).

## Fixed setup (as LM11/LM12)
GPT-2 small, FFA-LoRA r = 8, five clients with tier steps tau = [40, 20, 10, 4, 2], weak clients 3 and 4 train only the top 2 layers (as every FedAvg-n run so far), availability [1, .9, .8, .6, .5], mid-round drop [0, .05, .1, .3, .3], T = 40, local lr schedule lr0 / (1 + t/20), Kaggle T4, fp16, no compile.
Worlds X and QX. F = plain-deploy mean per-client test cross-entropy at the last 4 eval marks (`xent`), PP2 rows stored as everywhere.
COVER reference rows: the LM11 C1 rows (tag `lm11`, arm COVER-rtr2-r0-clip, server (1.0, 0.5), lr0 0.2, seeds 238-257, X and QX). They are NOT re-run.
**Baseline local lr0 = 0.02 for all four methods and both worlds** (the LM12-A FedAvg-n pick, X and QX agree). It is a launcher argument, not tuned here. If LM13-A (`prereg_lm13.md`) moves the FedAvg-n optimum before this draft is frozen, the lead sets lr0 to the new FedAvg-n winner at freeze, in this line and nowhere else; the grids below do not change.

## Methods (exact formulas; theta = LoRA-B blocks, layer l, d_k = theta_k_local - theta_global, R_l = reporters of layer l, N_FRAC = client data shares)
Common to all four: FedAvg-n local training and reporting. Client k runs its tier's tau_k steps (weak clients on layers >= 10, as FedAvg-n); a client with a mid-round crash is DISCARDED, as FedAvg-n does (so "partial work kept" refers to the weak tiers' short budgets, not to crashed clients); layers are aggregated separately and a layer with no reporter is not updated.
- **FedProx-mu<mu>.** Local step w <- w - lr (g + mu (w - theta_global)), g the minibatch gradient, simultaneous update (the prox term uses the pre-step w). Server: the frozen FedAvg-n step theta += sum_{k in R_l} w_k d_k, w_k = N_FRAC_k / sum_{j in R_l} N_FRAC_j, server (1.0, 0.0). mu = 0 is FedAvg-n.
- **FedAdam-tau<tau>.** Delta = sum_{k in R_l} w_k d_k (n-weights as FedAvg-n). m <- b1 m + (1 - b1) Delta; v <- b2 v + (1 - b2) Delta^2; theta += eta m / (sqrt(v) + tau). Reddi et al. Alg. 2: no bias correction, m_{-1} = 0, v_{-1} = tau^2, b1 = 0.9 (carried in the row's hp), b2 = 0.99 (fixed), hp = (eta, b1). A layer's m, v change only in rounds in which it has a reporter.
- **MIFA.** The server stores, per client and layer, the latest raw delta it received (zero before the client's first report). Every round (also a round with no reporter) theta += sum_{k in E_l} p_k s_{k,l}, E_l = clients that can train layer l (LOWEST_k <= l), p_k = N_FRAC_k / sum_{j in E_l} N_FRAC_j, s_{k,l} the stored delta (stale for a client that did not report this round), followed by the frozen heavy-ball step (eta_s, beta). Differences from Gu et al.: n-weights instead of uniform 1/N (the repo's FedAvg-n convention; with all eligible clients reporting it is FedAvg-n exactly), no step normalisation, no staleness cap.
- **TrimMean.** Per layer and coordinate over R_l: sort the |R_l| values, drop the smallest and the largest, UNWEIGHTED mean of the rest when |R_l| >= 3 (3 reporters = coordinate-wise median; strong layers have up to 5 reporters, layers 0-9 only 3 eligible clients); plain unweighted coordinate-wise mean when |R_l| <= 2. Server step (eta_s, 0). It discards the information of the largest and the smallest client by construction; it is a degenerate robust rule at n <= 5 and is included because it is the standard "robust" comparator.

## Stage 1: tuning (seeds 236-237, world X only, 24 runs)
Seeds 236-237 are the used tuning seeds of LM11/LM12 C0. Local lr0 0.02, T = 40, plain-deploy F. 12 configs per world-X tuning:

| method | grid | configs |
|---|---|---|
| FedProx | mu in {0.01, 0.1}; server (1.0, 0.0) | 2 |
| FedAdam | tau in {0.001, 0.01} x eta in {0.01, 0.03, 0.1}; b1 0.9, b2 0.99 | 6 |
| MIFA | server step eta_s in {0.3, 1.0}, beta 0 | 2 |
| TrimMean | server step eta_s in {1.0, 3.1623}, beta 0 | 2 |

**Selection rule, fixed now (applied by `lm13_run.py select` in the kernel and re-checked by `analyze_lm13p2.py`):** per method, the config with the lowest mean plain F over seeds 236-237; a non-finite run counts as F = 10; a config with fewer than 2 rows scores 99 (no selection is written unless every method has a complete grid); ties go to the smaller mu, then the smaller eta (then smaller tau), then the smaller eta_s. The selection is made in world X only; QX uses the X-selected config.
The scale of FedAdam's grid: the measured final |B| of a FedAvg-n run is about 1e-3 (median, `theta_lm12d_X_FedAvg-n_258.npz`), so per-round |Delta| is far below tau in this grid and Adam acts as a normalised SGD whose effective server step is about eta / (2 tau) x (the m-average of Delta): 0.5 to 50 times FedAvg-n's. This is a heuristic read of the grid, not a claim.
**What the grids are.** 2-config grids for FedProx, MIFA and TrimMean and a 6-config grid for FedAdam, 2 seeds, world X, local lr0 fixed. They show which of the listed points is better on two seeds; they do not locate an optimum, and they do not co-tune the local lr0 and the server step (the Field Guide, arXiv 2107.06917, recommends co-tuning). The report prints "optimum not established" for every method.

## Stage 2: confirmatory (X) and descriptive (QX)
Each method at its X-selected config, lr0 0.02, T = 40:
- **World X, seeds 238-257 (20 seeds, paired with the LM11 COVER rows): 4 x 20 = 80 runs. This is the only confirmatory stage.**
- **World QX, seeds 238-242 (first 5 of the same seeds, paired with LM11 QX COVER rows): 4 x 5 = 20 runs. DESCRIPTIVE: no pass/fail rule.** With n = 5 the smallest attainable one-sided exact Wilcoxon p is 1/32 = 0.031, so no Holm-adjusted claim over arms x worlds is possible; QX is reported as paired differences, wins and per-seed values and the deck may say "in QX the sign agrees / disagrees in k of 5 seeds", nothing stronger.
No new seeds are spent: 236-237 are used tuning seeds, 238-257 are reused paired seeds (the baselines see them for the first time; selection used only 236-237).

**Run count: 24 tuning + 80 X + 20 QX = 124 runs, about 12.4 T4-h (0.1 T4-h per run), within the budget of 130.**
*Departure from the brief, stated:* the brief asked for 20 seeds x {X, QX} per method (160 final runs) and at most 130 runs in total; these cannot both hold (24 + 160 = 184). I kept the budget and cut QX to 5 seeds. Raising QX to 20 seeds (confirmatory, Holm over 8) costs 60 more runs (184 runs, 18.4 T4-h); `lm13_run.py final --worlds QX --seeds 238..257` does it without any code change, but the prereg would then need the rule below extended to QX before launch.

## Primary rules (analysis `code/lm/analyze_lm13p2.py`, written before any row)
F = plain-deploy `xent` at T = 40, paired by seed, d = F(COVER) - F(baseline), one-sided exact Wilcoxon signed-rank for d < 0 (`A.wil`), Holm over the four methods (`A.holm`), alpha .05, n = 20; a non-finite run counts as F = 10 (`A.F`); a method with fewer than 20 complete pairs FAILs.
- **P1 [X] COVER vs FedProx.  P2 [X] COVER vs FedAdam.  P3 [X] COVER vs MIFA.  P4 [X] COVER vs TrimMean.**
A PASS needs the Holm-adjusted p < .05 and a negative mean d; with n = 20 that needs about 16/20 wins or a large paired shift. **Whatever the outcome it is reported as written.** If a method FAILs, the deck says that COVER does not beat that method (tuned on this grid) in X; if d > 0 with its reverse-direction p printed, it says the baseline is better.
Prior expectation (not a rule): the four methods modify FedAvg-n in one respect each, FedAvg-n tuned is 0.27 nats behind COVER, FedProx with mu <= 0.1 at lr0 0.02 is a weak pull (lr mu tau_k is about 0.08 for the strongest client), so we expect PASS on all four; MIFA and FedAdam are the ones that could surprise.

## Secondary (reported with n, mean, median, wins, CI; no claim on failure)
- QX descriptive table (above); +PP2 rows (COVER+PP2 vs method+PP2, X, n = 20, descriptive);
- each method vs tuned FedAvg-n (LM12 rows `lm12t`, lr0 0.02, X n = 20, QX n = 5): does the method improve on a tuned FedAvg-n at all (e = F(method) - F(FedAvg-n) < 0);
- worst-client CE, D1 (blow-up) and D2 (F > method median + 0.08) counts, steps executed per run; the tuning grid table and the selected configs;
- the tuning table is printed with the "2-point grid" / "edge of the 3-point eta grid" notes.

## Limits of the claim (what the deck may and may not say)
1. **"COVER vs baselines tuned on a small grid."** 12 configs, 2 seeds, world X; the grids are small. A PASS says COVER beats each method at the config picked from this grid, not that COVER beats the best FedProx, FedAdam, MIFA or trimmed mean.
2. **Unequal tuning budgets.** The baselines get 12 configs here (plus the 12-config FedAvg-n grid that fixed lr0 = 0.02); COVER's own tuning budget is not disclosed in these rows (D7 gap) and COVER's lr0 0.2 and server (1.0, 0.5) were picked in earlier campaigns.
3. **Local lr0 is inherited from FedAvg-n (0.02), not co-tuned per method;** FedAdam in particular may want another lr0. Not tested.
4. **Reporting conventions.** The four baselines use FedAvg-n reporting (a crashed client is discarded, weak clients train the top 2 layers for their tier steps); COVER uses its own allocation (equal-compute full-depth steps for weak clients). That is the intended comparison (what a naive FL stack does vs what COVER does), but a variant that keeps crashed clients' partial work (FedProx's original "inexact work" setting) is NOT run.
5. **MIFA is the n-weighted, uncapped, un-normalised variant** (see Methods); the uniform-weight original and a staleness cap are not run. TrimMean is unweighted by definition and degenerate at n <= 5. FedAdam uses no bias correction and fixed b2.
6. **QX is descriptive** (n = 5) and uses the X-selected config; nothing about QX is claimed.
7. Nothing about N > 5 clients, other models, or other availability patterns.

## Kernel gates and logging
Each kernel (to be generated by the lead from `make_lm12.py`'s structure): md5 assertions for the frozen set and `lm13_run.py`; `check_inf.py` (scope full) on GPU 0 as a stack sanity gate; `LM13_SKIP_MODEL=1 lm13_run.py selftest` on CPU (set `CUDA_VISIBLE_DEVICES=""`; the model-level half was run on the laptop before freeze, so the kernel does not spend about 11 CPU minutes on it); a GPU smoke (`run --tag lm13p2s --arms FedProx-mu0.1 FedAdam-tau0.01 MIFA TrimMean --hps` per arm, world X, seed 100, T = 5, used dev seed): every row finite, 5 per-client CE, steps > 0, xent below the base model + 0.5 (gross-failure check only; the same gate LM12-C5 ended up with). The stage-1 kernel applies `select` itself and writes `lm13p2_selection.json`, which stage 2 reads (`final --sel`); the selection is also recomputed by the analysis and the two are compared.
Everything is logged in WORKLOG as written, whatever the outcome. If a Lean-style hypothesis is ever claimed about these baselines (for example the prox cap), it needs a `lean/Audit/` entry first (agent.md).

## FROZEN 2026-12-09 (before any LM13-P2 row exists)
- Frozen by the lead after review. `lm13_run.py` md5 b37c9250, `analyze_lm13p2.py` md5 1b32c01a, kernel generator `make_lm13p2.py`, kernel `kaggle_lm13p2/kernel.py` md5 526cb22f (account alibabawan, dataset alibabawan/iitb-lm13-code). Frozen LM10 set unchanged.
- **lr0 = 0.02 is fixed now**, the LM12-A FedAvg-n pick. LM13-A (`prereg_lm13.md`, lower-lr0 extension) was still running at freeze; if it moves the FedAvg-n optimum, the baselines are NOT re-run and the deck states "baseline local lr0 inherited from the LM12-A pick (0.02)" (limit 3 above).
- Design unchanged from this draft: 124 runs (24 tuning + 80 X confirmatory + 20 QX descriptive), seeds 236-237 (tuning) and 238-257 (paired, reused); no new seeds. Primary rules P1-P4 as written, Holm over 4.
- Decision recorded: QX stays descriptive (5 seeds). If quota allows after the first kernel, QX seeds 243-257 may be added by a separate kernel; they would be added to the descriptive table only, since the confirmatory family is fixed at freeze.
