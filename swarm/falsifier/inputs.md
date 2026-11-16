# Track F inputs — estimators and current values from EXISTING artifacts only (2026-11-17)

Raw extraction (haiku helper, spot-checked by me: τ², noise, mu2 means and the lm2/lm1 step counts re-computed and
matching): `swarm/falsifier/raw_inputs_extract.md`. Symbols: `PROOF_PACKAGE/NOTATION.md`. Nothing here was run on a GPU.

## 1. GPT-2 small (worlds X ω=1, H ω=0.5, S1 ω=0; ω = own-domain fraction, the code's "rho")

| Input | Estimator (code) | X | H | S1 | Source | Caveats |
|---|---|---|---|---|---|---|
| τ²_low (per coord., blocks 0–9) | `fedlora.tau2`: cross product of two independent half-means (8+8 minibatches of 8) of each client's full-depth B-gradient, centred over clients; unbiased for between-client variance | 1.24e-5 (sd over 12 seeds 1.4e-6) | 3.10e-6 (4.8e-7) | 1.9e-7 (2.6e-7; ≈ 0, negative seeds) | `code/results/lm/tau_start.jsonl` (seeds 60–69,100,101) | **at θ = 0 (start) only**; `tau_dev.jsonl` is empty, so τ² along/at the end of training is unmeasured. Divisor: (1/K)Σ over clients (π uniform). |
| τ²_top (blocks 10–11) | same | 2.45e-6 | 5.7e-7 | 8e-9 | same | X ratio low/top ≈ 5.1, H ≈ 5.4 |
| σ² lower (per coord., per minibatch of 8) | `tau2` "noise": within-client per-minibatch variance, mean over coords and clients | 1.27e-5 | 1.39e-5 | 1.49e-5 | same | one batch size (8); per-client σ_k² not stored separately (averaged over k); variance only, no tail index |
| σ² top | same | 1.02e-6 | 1.23e-6 | 1.34e-6 | same | |
| ‖mean grad‖²/D (mu2) lower | `tau2` "mu2" | 6.2e-6 | 6.0e-6 | 6.3e-6 | same | at start |
| σ²/τ²_low (noise-to-heterogeneity) | ratio | ≈ 1.0 | ≈ 4.5 | ≳ 80 (τ²≈0) | derived | the dimensionless input Track C needs |
| ρ (step ratio) | analytic MAC ratio `C_RATIO_MACS` (what the code uses) | 0.70355 | same | same | `fedlora.py` | measured T4 FLOP ratio 0.700 (b8,s128), 0.674 (s512); wall-clock 0.64–0.69; ckpt 0.521. Realised weak steps COVER/FedNova: 53.1/77.0 = 0.69, 21.6/31.6 = 0.68 (lm2e) |
| r = 1 − R² (top 10–11 → lower 0–9 offsets) | D2 separability: ridge (CV λ) from top-half to lower-half offsets, relative error, noise-corrected (`err_sig`) | within-domain 0.168 / 0.151 (start, seeds 60, 61), 0.076 (end of FedNova, seed 60); unseen domain 0.911 / 1.234 / 0.933 | **unmeasured** | **unmeasured** | `code/results/lm/separability.{txt,jsonl}` | X only, 2 seeds, 4 shards/client; err_sig > 1 means no predictability (estimator noise); r is a relative squared error, I read it as 1 − R² |
| s, p, q, π, K, L, T, η schedule | constants | (40,20,10,4,2), (1,.9,.8,.6,.5), (0,.05,.1,.3,.3), 1/5, 5, 12, 40, 0.2/(1+t/20) | same | same | `fedlora.py` | τ_eff = 15.2 |
| amplification τ_eff/a_k | exact | weak client 4 under COVER: a ∈ {1,2} (P(a=1)=0.59 before crash) → ×15.2 or ×7.6 per step; crash → a=1 more often | | | derived from code | |
| (η_s, β) tuned | grid {(1,0),(.3,.5),(1,.5),(.1,.9)} | LM2 COVER-clip (1,.5), FedNova-clip (.3,.5); LM1 COVER (.3,.5) | all (1,.5) in LM2 | all (1,.5) | `lm2_analysis.txt`, `lm1_*_analysis.txt` | |
| Observed outcome (for the bridge) | paired F_π, COVER-clip − FedNova-clip | −0.116 (9/10), LM1 unclipped −0.037 (9/10, p 0.5) | +0.0235 (0/10); LM1 +0.044 | +0.025 (0/10); LM1 +0.043 | `lm2_analysis.txt` | blow-ups: 1/30 COVER-clip eval runs (X seed 75), 0/30 FedNova(-clip) |
| curvature (λ_max, PL μ, cross-block ‖H_low,top‖) | — | **unmeasured** | **unmeasured** | **unmeasured** | none in results | |

## 2. Small nets (code/harness.py, smallnet.py: 3-layer net, same s, p, q, π; weak clients reach top layer only; ρ = 1/2 via `s//2` in deepnet / ⌊s/2⌋)

| Input | Value | Source | Caveat |
|---|---|---|---|
| τ²_low, τ²_top | deep-net pilot (WP3) per world W{a}_{b}: start τ²_low 1.8e-3 … 6.3e-3, τ²_top 1.5e-3 … 9.0e-3; end τ²_low 2.7e-4 … 8.7e-4 | `code/results/wp3_tau.txt` | WP3 deep net only. **S2, REV, O, L, M, S1 (harness worlds): τ² NOT measured** |
| σ² | **unmeasured** for every small-net world | — | |
| ρ | 0.5 (MAC ratio 2.005 → s//2) | `code/deepnet.py` l.10 | small-net harness uses ⌊s/2⌋-type split |
| r | **unmeasured** (k6 ridge errors are a different toy) | `k6_crossblock.txt` | |
| lower-block slack vs realised gain | S2 +0.125/+0.142, REV +0.139/+0.062, O +0.177/+0.087, L +0.065/+0.038, S1 +0.009/+0.029; Spearman 0.70 | `floor_slack_small.txt` | descriptive |
| curvature | only "true curvature² of client 4 (top block) = 1.465" in a toy | `diag_drift_v3.txt` | not a small-net measurement |

## 3. What cannot be estimated from existing artifacts, and the run that would give it

1. **τ²_low and σ² along the trajectory / at the end point (X, H, S1).** θ checkpoints exist (`theta_lm1e_{X,H}_{COVER,FedNova,top-same}_6x.npz`; none for S1, none for lm2): `fedlora.py tau --worlds X H --seeds 60..69 --theta_tag lm1e --arms FedNova` (needs `.venv-lm` rebuilt; ~minutes/seed on the 4050). S1 needs `--keep_theta` reruns.
2. **Per-client σ_k² and the report-noise tail (kurtosis/tail index of ‖y_{k,l}‖).** Not logged anywhere. Needs an instrumented run logging per-round per-block report norms and step counts (one tuning seed, e.g. a fresh block ≥ 200 registered in `swarm/seeds.md`, or tuning seeds 100/101 which are already burned for tuning). Also gives the empirical clip-binding rate per |R_l| (Track D/A).
3. **r for H and S1, and r with more seeds for X.** Rerun the D2 separability script on H/S1 (CPU-feasible only with torch; needs `.venv-lm`).
4. **Curvature**: per-block top Hessian eigenvalue of F_π w.r.t. LoRA-B (power iteration with HVPs), cross-block coupling ‖H_{low,top}‖/√(‖H_low‖‖H_top‖), and a PL/strong-convexity proxy (smallest Ritz value or loss decrease vs ‖∇F‖²). New script; GPU.
5. **Small-net τ², σ², r for S2/REV/O/L/M/S1**: numpy-only, CPU-feasible now (port `fedlora.tau2` to `code/harness.py` worlds) — this is the one input I can produce without a GPU; ask the Conductor before running (it reads canonical code but writes only under `swarm/falsifier/`).
6. **Heterogeneity in loss units (not gradient units)** for Track C's loss-unit criterion: requires curvature (item 4) or PL — not available; do not convert gradient-unit τ² into nats without it (trap list).
