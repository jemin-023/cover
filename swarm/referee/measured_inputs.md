# Referee: empirical-status register of every input a theorem will need

Rule I will enforce: a statement file may write "measured" only with (file, value, seeds) from this table, and only
for the testbed, world, point in training and algorithm variant the measurement actually covers. Everything else is
"unmeasured" (or "measured-and-violated"). Trusted evidence: C1, C2, WP2, WP3, LM1, LM2 (+ D2 summaries, bench_cost).
**E1–E16 are UNVERIFIABLE** (N-E1E16): no number from them may be used as a measured input. All paths below are
relative to `code/results/`. "Per-seed artifact" = per-seed values are in a retained file.

Legend: **M** measured (per-seed artifact), **M\*** measured but only as a summary / narrow scope, **D** derived exactly
from the code (not an empirical measurement), **U** unmeasured, **V** measured and violated.

## A. GPT-2 small (`code/lm/fedlora.py`), worlds X / H / S1

| Quantity (symbol) | Status | Where, value, seeds | Scope limits a proof must respect |
|---|---|---|---|
| Step ratio ρ (allocation) | **D** | `C_RATIO = C_RATIO_MACS = 0.703546` (fedlora.py:541) | This, not 0.70/0.6999, is what COVER runs. |
| Cost ratio top/full (executed) | **M\*** | `lm/bench_cost.jsonl`: FLOPs 366.27/523.30 G = **0.699915**; wall 0.654 (T4 fp16), 0.751 (laptop, LM1). ckpt: 0.5206 | One config (batch 8×128, T4 fp16, torch 2.11); single benchmark, no seeds. Equal compute holds to ~0.5 % *planned*; crash truncation changes realised work. |
| τ_eff | **D** | π·TAU = 15.2 | Fixed, from full budgets. |
| Step laws a_k, P(report), E[τ_eff/a_k] | **D** | `swarm/referee/scripts/eff_weights.py`: client 4 COVER P(a=1\|rep)=0.626, E[τ_eff/a]=12.35; client 3 6.91 | Exact for the coded schedule; realised totals per run in `lm/lm2e_w*.jsonl` field `steps` (e.g. seed 75: [1600,603,315,52,24]). |
| Effective weights w̄ | **D** | COVER (.298,.256,.217,.136,.093) every block; top-only lower (.392,.330,.278,0,0), top (.292,.251,.213,.140,.104) | Model coefficients (agree with N-R4 / `r4_weights.txt`). Not a measured network objective. |
| τ²_low (lower-block between-client heterogeneity) | **M\*** | `lm/tau_start.jsonl` (36 rows): blocks 0–9, per coordinate. X 1.00–1.42e-5 (mean ≈1.24e-5), H 2.6–3.9e-6 (≈3.15e-6), S1 −1.8e-7…6.3e-7 (≈2e-7, i.e. ≈ noise level) | **Start point only (B=0)**, sketch="all" A basis, seeds **60–69 + 100,101** (LM1 seeds), **none at LM2 seeds 70–79**, none with sketch="reach", none along the trajectory. Estimator (`fedlora.tau2`, nb=16 minibatches/client split in two halves) is the cross-half product of client means centred at the 5-client sample mean, averaged over K: unbiased for the *finite-population* dispersion mean_k‖μ_k − μ̄‖²/D of these 5 clients (its docstring definition), but its expectation is **(K−1)/K = 0.8 × the random-effects τ²** of 07's model (Thm 7.1 uses the latter). It is the heterogeneity of mean B-gradients μ_k at θ=0, not of any parameter-space offset. |
| τ²_top | **M\*** | same file: X ≈2.3–2.6e-6, H ≈4.2–7.3e-7, S1 ≈0 | same limits. |
| σ² (per-step gradient noise) | **M\*** | `tau_start.jsonl` field `noise`: per-coordinate variance of a batch-8 minibatch gradient, averaged over clients. X low ≈0.75–2.1e-5, top ≈0.86–1.4e-6; H low ≈1.0–1.7e-5; S1 low ≈1.0–2.4e-5 | Start point only; pooled over clients (no per-client σ_k²); bf16/fp16 not distinguished; along-trajectory noise **U**. |
| ‖mean gradient‖² (μ²) | **M\*** | `tau_start.jsonl` field `mu2`, lower ≈5–8e-6 per coord | start point only. |
| Predictability residual r (D2) | **M\*** | `lm/separability.{txt,jsonl}` (3 rows): X seed 60 start: within 0.168 (noise-corr.), new-domain 0.911; seed 61 start: within 0.151, new 1.234; seed 60 at end of LM1 FedNova: within 0.076, new 0.933 | **World X only, 2 seeds (60,61), start + one end point**; 20 pseudo-clients (4 shards × 5 clients); top = layers 10–11; kernel ridge with LOO λ. Underlying gradients not retained (R-D2-raw **UNVERIFIABLE** for reconstruction). H and S1: **U**. **Which r applies:** in X each domain is held by exactly one client, so for a top-only weak client the relevant residual is the **new-domain r ≈ 0.91–1.23**, not the within-domain 0.08–0.17 (siblings shards of the same client were in the fit). A theorem that plugs r ≈ 0.1 into a weak-client floor in X is using the wrong measurement. |
| Block separability (Thm 7.1s A-assumption) | **V** (X) | D2 within-domain: 83–92 % of lower offset predictable from top | X only; H/S1 **U**. |
| Gaussian / iid / common-covariance offsets | **U** | never tested; K=5 clients makes it essentially untestable | Must be listed as assumptions, never "measured". |
| Smoothness L, PL μ, Hessian spectrum, λ_max per block | **U** | no GPT-2 curvature measurement exists | Stability region (Track D) inputs are unmeasured on GPT-2. |
| Cross-block curvature (H_{low,top}) | **U** | none | The quantity that broke Cor 7.1a; unmeasured anywhere for GPT-2. |
| Report-norm distribution / tails, clip activation rate | **U** | `fedlora.run` logs neither per-report norms nor clip factors | Any "the clip binds w.p. x" or "norm tail index α" claim is unmeasured. |
| Local drift (M_k(a) vs H_k) | **U** | none on GPT-2 | |
| Train/test generalisation gap | **U** | metric is held-out CE; training loss not logged | |
| Outcome Δ F_π, COVER(-clip) − FedNova(-clip) | **M** | `lm/lm2_analysis.txt` (seeds 70–79): X **−0.1159** (9/10, t p .013), vs unclipped −0.0975; H **+0.0235** (0/10); S1 **+0.0250** (0/10); weak CE X −0.340; reach sketch X −0.1418 (10/10). LM1 (`lm/lm1_*_analysis.txt`, seeds 60–69, unclipped): X −0.037, H +0.044, S1 +0.043 | X and S1 on Kaggle T4 **fp16**, H on laptop **bf16** (platform differs by world). Arms tuned separately (X: COVER-clip (1,.5), FedNova(-clip) (.3,.5); H, S1 all (1,.5)). |
| Blow-ups | **M** | LM2: COVER-clip 1/30 (X seed 75: F_π 5.83 at round 10 vs base 3.30, final 3.19, kept in M1 mean); FedNova-clip 0/30; FedNova 0/30; COVER-ckpt-clip 3/10 (73, 75 [7.57], 79); reach-sketch COVER-clip 1/10 (seed 75, excess 0.215). LM1: X 1/10; tuning seed 101 undamped steps blew up in X/H/S1; cross-hardware X seed 60: laptop stable 2.832, T4 fp16 blew up (4.54 at round 10) | Definition = any eval F_π > pretrained (transient), evals only at rounds 10,20,25,…,40. Platform-confounded (all LM2 X runs on T4 fp16). Seed 75 blows up under all three COVER variants. Exploratory, post hoc: seed 75 has the largest early weak-report load in `scripts/schedule_lm2.py` (5.40 vs 2.64–4.49) and round 1 has R={0,4} with client 4 one step (clip void). n=10; hypothesis only. |
| Tuned server steps | **M** | `lm/lm2_analysis.txt`, `lm/lm1_*_analysis.txt` | 4-point grid, tuning seeds 100–101 only. |
| World heterogeneity dose ρ_world | **D** | X 1.0, H 0.5, S1 0.0 (data-mixing fraction) | Design parameter, not τ². |

## B. Small nets

| Quantity | Status | Where, value, seeds | Limits |
|---|---|---|---|
| ρ | **D** | weak a = max(1, s//2): ρ = 1/2 exactly (a = 2, 1) | analytic cost 6.2k vs 12.5k MAC/sample (≈0.496); "numpy code itself is not a cost measurement" (07 §7.4). |
| Clip c | n/a | C1/C2/WP2/WP3 COVER is **unclipped** | No small-net evidence about c. |
| Outcome ΔF_π (FedNova+deep − FedNova) | **M** | `confirm_c2.json`, `confirm_c2_analysis.txt`, seeds 20–39: S2 −0.105 (19/20), REV −0.140 (20/20), O −0.118 (19/20), L −0.064 (18/20), S1 −0.007 (13/20). C1: `confirm_c1.json` (seeds per its prereg) | 3-layer MLP, core adapter, T=200. |
| τ²_low / τ²_top | **M** (WP3 only) | `wp3_tau.json`/`wp3_tau.txt`: per-seed (10 values) per world, start and end, deeper net (`deepnet.py`), 8 worlds; e.g. W0.6_0.15 start 6.30e-3 / end 7.17e-4; W0_0 1.84e-3 / 2.74e-4 | **WP3 deepnet worlds only; WP3 reuses seed identifiers (P-prereg)**. For the C1/C2 worlds (S2/REV/S1/O/L) no retained τ² artifact was found (E-series numbers are UNVERIFIABLE). WP3: τ²_low predicts gain only roughly (Spearman 0.81; W0_0.4 has large τ²_low and zero gain). |
| WP3 gain vs τ²_low fit | **M\*** | `wp3_analysis.txt`: G = −0.01819 + 51.58 τ²_low (descriptive) | not a validated threshold (N-WP3). |
| Cross-block predictability (small net) | **M\*** | `k6_crossblock.txt` (seeds 0–4, full-batch GD checkpoints; held-out error ratios .20–.28 fresh guard) | not a population Schur floor (N-K6). |
| Fixed-point / slack alignment | **M\*** | `floor_slack_{small,deep}.json`: cos .66–.92, relative residual .38–.80; slack does not predict gain | WP3b. |
| Curvature (secant / Hutchinson) | **U** for trusted runs | logged only in CHORUS-era E-series (UNVERIFIABLE) | |
| Effective weights | **D** | `r4_weights.txt`: FedNova+deep .303/.260/.217/.131/.088; FedNova lower .394/.332/.274/0/0 | model coefficients. |
| Blow-ups | **M\*** | harness counts diverged runs ("(n diverged)" in reports); none reported in C2 summary | |

## C. Rules I will apply when reviewing
1. "Measured" must name the row above *and* match its scope (world, seed block, training point, sketch, variant).
2. τ² and σ² are only known at θ=0 on GPT-2; a theorem whose constants need them along the trajectory must say
   "start-point proxy, unmeasured along training".
3. The X weak-client r is the **new-domain** one (≈0.91–1.23). H, S1 r: unmeasured.
4. Every Track-D constant (λ_max, L, norm tails, clip rate) is unmeasured on GPT-2 — the stability *region* can be
   stated, its location on GPT-2 cannot be claimed.
5. No number from E1–E16 anywhere; no prediction "confirmed" by an experiment not in this register.
6. A prediction for X/H/S1 must be scored against LM2 values with the platform caveat (X, S1: T4 fp16; H: laptop bf16).
