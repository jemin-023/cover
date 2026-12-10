# Compiled research of workstreams A and B (state of 2026-12-09)

For: the research lead, and the later Opus session that does workstream C (D1 D2 D3 D4 D7/D9 design D8 D10 theory D12).
Compiled read-only from the repo on 2026-12-09. Nothing was run; no GPU, Kaggle, Lean or git write.

**Conventions.**
- Numbers are copied from the file named next to them. "[compile note]" marks my own inference, arithmetic or a cross-check; everything else is what a source says.
- Source tags: **[main]** = local `main` at 7fe063c (`origin/main` is stale at 2026-12-04 and lacks the B report); **[fr]** = `origin/research/failure-regimes-2026-12-06`;
  **[ga]** = `origin/research/gap-audit-2026-12-03`; **[oa]** = `origin/research/owner-a-deliverables` (PR #18 draft, commit 58dbcc8, 2026-12-09); **[dash]** = `origin/dashboard/v1` (last commit 2026-12-01);
  **[wt]** = working tree (LM11/LM12 files are untracked; another agent was merging while I read).
- Path shorthands: `B/` = `research/2026-12-05_b_workstream/` [main]; `FR/` = `research/2026-12-06_failure_regimes/` [fr]; `GA/` = `research/2026-12-03_gap_audit/` [ga]; `LM/` = `code/results/lm/` [wt].
- Scope tags used by the sources: [existing GPT-2 rows], [GPT-2 dev rows] (3 used seeds, laptop bf16), [toy only], [untested on GPT-2].
- Rule from `agent.md`: every formula in A/B docs is [derived, Lean pending] unless `lean/STATUS.md` has a row. Section 6 lists them.

---

## 1. Executive summary and direction table

**Summary.** A and B produced evidence and plans, not new methods. B (literature + CPU re-analysis, 5 Dec; failure-regime pass, 6-7 Dec) says the COVER win over naive FedAvg was measured against an untuned baseline,
that the dashboard's "pull" flag points at COVER's weak devices, that COVER is FLOP-neutral for weak devices but costs x1.9 activation memory and x6 upload per report, and that the win exists only when weak devices hold most of a domain's data
(X -0.165 at weak-only share 1.0; -0.035 at 0.75; about 0 at 0.5 or below; +0.01 to +0.028 in mixed or IID worlds). Most B GPU proposals have since been run by C (LM11, LM12, SCALE2): COVER beat FedAvg-n "tuned" by -0.3161 (X) / -0.3389 (QX), then by
-0.2673 / -0.2876 after a repaired grid (20/20 each), but the tuned config sits at the lower lr0 edge twice, so "tuned" is not yet established (LM13-A drafted, not launched). Waiting for weak devices (WAIT-E) is slightly better than COVER in quality
(non-inferiority rule B4 FAIL, upper CI +0.0208 vs +0.02). TinyLlama SCALE2 failed its rules (COVER diverged on 1 of 6 seeds). A (D2/D6/D10, PR #18 draft) audited code and wrote a protocol and probes: the Flower dropout/rejoin and M6 cost fields are merged;
M4 (COVER-rtr2-r0-clip + PP2 in Flower), own-shard mounts, `demo.sh`, live Docker checks and Compose resource runs are still not done at HEAD. A's D10 probe found that `client_sketch` (56.6M gradient elements, once per client) is the largest
leak surface (update-alignment AUC 1.000; 3/16 tokens recovered in a controlled probe) and that B's upload accounting leaves it out. Several A/B statements are now stale or in tension (section 4).

| D | owner (plan) | status (A/B part) | headline finding, with number | evidence |
|---|---|---|---|---|
| D1 stability | C | partial; A/B input only | Toy: 3-round loss of clients 0-2, SAFE2 explosive 1/100 vs FedNova-clip 0/100; 8-round q90 +71 % vs +21 %. GPT-2: SAFE2+PP2 0 blow-ups in 60 runs (216-235). TinyLlama SAFE2 1/6 diverged | `FR/regimes/R3_strong_dropout.md`; `LM/scale2_analysis.txt`; WORKLOG 2026-12-07 |
| D2 dropout/churn | A (live) + C | partial | Code for crash, rejoin and 0-reporter rounds exists and is merged; live `dropout_check.py` never run on current main; demo arm COVER-clip has no trust region (M4 open) | `oa:research/D2_DROPOUT_AND_DEMO_AUDIT.md`; `FR/register.csv` DEMO-KILL |
| D3 influence | B (measure) + C | partial | Dashboard pull flags COVER's weak clients 3, 4 in 100 % of Q/QX runs (pull 2.03-2.25); share is not benefit (Spearman +0.90 / -0.55 / -0.90). LM11 QX rho_0: COVER 0.298, FedNova-clip 0.509, FedAvg-n 2.898 | `B/reports/COVER workstream B research.md` D3; `LM/lm11_analysis.txt` |
| D4 weak-device compute | C | A/B input only | Weak devices: 733 vs 736 GFLOP per round (COVER vs top-only), x1.9 activation memory, x6 upload per report | B report D5 |
| D5 cost | B | partial | +26 % upload per run (212 vs 168 MB) counted from `rep` only; A1 shows wire carries 2x that, plus a 226,492,416 B sketch per client at init | B report D5; `oa:research/d10/A1_*.md` |
| D6 wall-clock/stragglers | A (Compose) + B | partial | Model: COVER/TOP round-time ratio p90 1.90 at D = 3.59 s (P(>1.10) = 0.34), p90 1.08 at 60 s. GPT-2: drop-weak (NoWeak) loses to COVER -0.3329 20/20; WAIT-E beats COVER by 0.0169 (B4 FAIL). No Compose measurement yet | B report D6; `LM/lm11_analysis.txt`; `LM/lm12_analysis.txt`; `oa:research/D6_*.md` |
| D7 baselines | B (runs) + C | partial | COVER vs FedAvg-n tuned lr0 0.02: X -0.2673, QX -0.2876, 20/20, Holm 1.91e-06; tuned config at grid edge again. FedProx/FedAdam/MIFA/trimmed mean not run | `LM/lm12_analysis.txt`; `LM/prereg_lm13.md` |
| D8 alike-world cost | C | A/B input only | H +0.012 (1/20), S1 +0.016 vs FedNova-clip; S1 +0.028 vs FedAvg-n (0/20); PP2 roughly halves it (post hoc) | `FR/PHASE1.md` s2 |
| D9 scale | B (runs) + C | partial | SCALE2 (TinyLlama, seeds 210-215): S-A 5/6 Holm p 0.3125 FAIL, S-B FAIL, S-C FAIL (seed 210 F 3.692 vs base 2.337). N = 20 run blocked (smoke gate) | `LM/scale2_analysis.txt`; WORKLOG 2026-12-07 ~19:20 |
| D10 privacy | A (mounts) + C | partial | A1/A2 done on CPU `tiny`: global-model MIA ~0.48-0.54 AUC on c1..c4; c0 FedAvg-n 0.604 vs COVER-clip 0.514; update alignment AUC 1.000 on both paths. Own-shard mounts not done | `oa:research/d10/D10_FINAL_RESEARCH_REPORT.md` |
| D11 evaluation | B | partial | X: -37.9 % ppl vs untuned FedAvg, -15.5 % vs FedNova; worst client (wiki) not lifted (L +2.5 %, 0/20). Dense curves exist for 3 seeds only (LM12-D) | B report D11; `LM/lm12_analysis.txt` |
| D12 theory/Lean | C | A/B input only | Lean wishlist L1-L6 and B's formulas; `lean/Audit/Dec09.lean` untracked, 5 theorems when read | `FR/lean_wishlist.md`; section 6 |
| D13 rigour | B | partial | 75 result files indexed; no device/commit key in rows; "0/20 -> < 13.9 %" is one-sided (16.8 % two-sided); 41 tests FWER 0.878 | B report D13; `B/results_index.csv` |

---

## 2. Workstream B findings

### 2.0 What B delivered and what it did not do
- `B/` (5 Dec): literature notes (tags [abs], [abs+text], [search]), CPU scripts b0-b7 with kept outputs, `results_index.csv`, `figures/b4_convergence.svg`, synthesis report. No GPU, no fetch, no fresh seed. No theorem claimed.
- `FR/` (6-7 Dec, branch not merged): failure-regime map, 21-row register, 15 judge Q&A, Lean wishlist L1-L6, prereg drafts G1-G4, `OPUS_GAP_RESEARCH_PROMPT.md`. Toy seeds 2000-2399; 42 GPT-2 dev runs on the laptop RTX 4050 (bf16), used seeds 170-172.
- `GA/REPORT.md` (3 Dec, branch not merged): 23 ranked gaps; I read only the top-level report. Items the later docs cite: A_k = w_k tau_eff / i_k, clip envelope 2.3-2.5, novelty overlap with FedRA, [proved] tags on hand proofs.
- Dashboard v1 [dash]: not in main (see 2.9).

### 2.1 D3: influence panel measures displacement, not effect on loss (B report D3; `B/scripts/b1_influence.out`)
- Two "pull" definitions disagree. Analysis (`analyze_lm10.rho`, absent rounds = 0) vs dashboard (`store.js` over reported rounds only).
  - Q, COVER, dashboard pull: .35 .77 1.10 **2.03 2.05**; clients 3, 4 flagged in **100 %** of runs; analysis definition flags client 3 in 5 %.
  - QX, COVER: dashboard .29 .79 .95 2.22 2.25, clients 3, 4 in 100 %; analysis flags client 3 in 15 %.
  - FedAvg-n: client 0 flagged in 100 % under both definitions (pull 2.93 Q, 2.91 QX).
  - Under the dashboard definition every arm flags someone in 20/20 runs. Cause for COVER: clip envelope n*kappa^2/(kappa^2+n-1) = 2.29-2.5 ([derived, Lean pending]).
- Share is not benefit. Spearman(cumulative share, per-client gain): +0.90 COVER; -0.55 / +0.60 FedNova-clip (Q / QX); -0.90 / +0.55 FedAvg-n. Share ~ squared-norm share (r = 0.965, gap audit).
- QX per-client gains (nats): FedAvg-n +.06 +.19 +.25 **-.35 -.37**; COVER +.004 +.41 +.46 +.85 +.68. QX leave-one-out of client 0 (n = 10): removing it improves FedAvg-n by 0.198, costs COVER 0.049, FedNova-clip 0.035.
  Client-0 cumulative share: .945 / .122 / .045 (FedAvg-n / FedNova-clip / COVER). Gain share G_k is unstable when total gain is near 0 (QX FedAvg-n G = -0.65, -2.13 ... 3.64).
- Literature (B report): self-inclusion bias (Sendros et al., arXiv 2611.16065; cos(delta_i, mean) ~ ||delta_i||/(K||mean||)); Fed-Influence vs retrained LOO 0.9857 convex, 0.6200 non-convex non-IID; no Flower/FATE/FedML/NVFlare/IBM FL shows a per-client influence UI.
- B's actions: primary view = per-client gain vs untrained (red when worse); share panel secondary, absent = 0, label "share of the update, not of the benefit", mark 1.25 as "preregistered threshold (LM10 I2), not derived"; add leave-self-out cosine; log phi_{k,t} = -<g_val, w_k u_k> (5x5) and per-round LOO.
- Since then: LM11 C3 retrained LOO (QX, seeds 238-242, exploratory): dF_k COVER +0.0591 +0.0965 +0.0760 +0.0997 +0.0661 (every client helps); FedNova-clip k0 +0.0996; FedAvg-n k0 **-0.1807** (removing client 0 helps), others +0.0385 to +0.0744 (`LM/lm11_analysis.txt`).

### 2.2 D5: same FLOPs, more memory and upload (B report D5; `b2_cost.out`; T4, fp16, batch 8x128, world Q, T = 40, 20 seeds)
- Per round on weak devices: 2 top-only steps = 733 GFLOP, 1.41 full steps = 736 GFLOP. T4 time about 4 % higher (4.7 vs 4.5 GPU-s per run, client 3). Wall ratio top/full 0.654 vs FLOP ratio 0.700.
- Per step: top 366.3 / full 523.3 / checkpointed 703.6 GFLOP; 58.7 / 89.8 / 119.5 ms. Peak activation above resident 479 MiB: **1518** (full) vs **797** (top-only) = x1.9.
- Upload per report 1.475 MB (full) vs 0.246 MB (top-only) = x6. Upload per run: FedAvg-n 160, FedNova-clip 168, COVER **212** MB (+26 % vs 168). Measured run wall time 400 / 404 / 403 s.
- Analytic check (note, [derived, Lean pending]): forward + activation backward ~ 520.5 GFLOP vs 523.3 measured; top-2 ~ 367.5 vs 366.3. COVER-B chunked schedule 804 MiB at full depth on d1 (`research/d4`).
- Gaps: nothing measured on real Flower/Compose nodes; no download bytes, energy or time-to-accuracy. Energy only as an nvidia-smi power x time estimate.

### 2.3 D6: deadline-and-drop is modelled, now partly run (B report D6; `b3_wallclock.out`)
- Model (not a measurement), harness budgets 40/20/10/2.81/1.41 full-depth steps per deadline D, **28x spread** (stress case; literature ~10x), D = 3.59 s:
  WAIT-40 28.3 x D; WAIT-10 7.1 x D; WAIT-2 1.42 x D; DROP-10 1 x D, reporters 3 (legal and code lost); DROP-2 reporters 4 (code lost); TOP and COVER 1 x D.
- Bandwidth Monte Carlo (LogUniform[1,100] Mbit/s): COVER/TOP median 1.00, p90 **1.90**, P(>1.10) **0.34** at D = 3.59 s; p90 1.08, P 0.07 at 60 s. Worst case (weak devices on 1 Mbit/s): **2.77x** at 3.59 s, 1.16x at 60 s. Upload share of a COVER round 0.60 (3.59 s) / 0.10 (60 s).
- Literature: PAPAYA over-selection drops slow clients that "often have more training examples": ppl 68.38 -> 72.97 overall, 47.82 -> 73.24 for 99th-percentile-data clients; Bonawitz: 130 % over-selection, 22 % of sessions rejected for lateness; Flower 1.x has timeouts but no virtual clock.
- GPT-2 results since (C ran B's C2): NoWeak (DROP-3) X: COVER -0.3329, 20/20, Holm 2.86e-06 (B3 PASS); NoWeak vs FedNova-clip +0.1654 (0/20); weak-client CE COVER vs NoWeak -0.8734, 20/20 (`LM/lm11_analysis.txt`).
  WAIT-E (`full-same-rtr2-r0-clip`, X, seeds 238-257): d = F(COVER) - F(WAIT-E) mean +0.0169, median +0.0183, COVER wins 0/20, 95 % CI [+0.0130, +0.0208]; B4 non-inferiority (upper end < +0.02) **FAIL**;
  median F COVER 2.8192 vs WAIT-E 2.8039; WAIT-E D1 0; steps executed COVER 2675, WAIT-E 2710 (`LM/lm12_analysis.txt`). The prereg states round time is not measured by the runner and comes from B's model (`LM/prereg_lm12.md` line 26).

### 2.4 D7: baseline strength (B report D7; `b6_oracle_baselines.out`)
- B's original finding: FedAvg-n ran at (eta_s, beta) = (1.0, 0.0), lr0 0.2 in every campaign; test CE rises after round 10 in X, L, QX (X median 3.164 at round 10, 3.311 at round 40, 3.308 untrained).
- Best stored mark (6 marks, chosen with the test set; **not an upper bound**: minimum is the first mark in 18/20 X, 17/19 L, 18/20 QX seeds): COVER - FedAvg-n X -0.345 (20/20), L -0.316 (19/19), QX -0.374 (20/20); vs FedNova-clip X -0.161, L -0.150, QX -0.156 (20/20 each); H/Q/S1 +0.012 / +0.011 / +0.033.
- Literature position: FedProx ties FedAvg with LoRA (MT-Bench 3.201 vs 3.346); FedAdam 4.71 vs FedAvg 4.90 on Fed-Aya; trimmed mean/median degenerate at n <= 5 (median 80.36 % vs 98.75 % with no attackers); MIFA validated only with equal local work. B defers FedProx/FedAdam/MIFA/trimmed mean to P2 (~2.2 T4-h each).
- B's tuning protocol: lr0 {0.0632, 0.2, 0.6325} x eta_s {1, 3.1623}, select on held-out validation CE (never test), tuning seeds 216-217, report best and second best.
- Outcome since (C): see section 4 item C1-C3. LM11 B1/B2 -0.3161 / -0.3389 (grid actually 2 cells/world, resume-key defect); LM12-A repaired grid winner lr0 0.02, eta_s 1.0 (X F 3.0821, QX 3.1053), lowest lr0 tried; B1p/B2p PASS; LM13-A prereg extends to lr0 {0.00632, 0.002}.

### 2.5 D9: scale (B report D9)
- TinyLlama exploratory (seeds 100/101): COVER 2.099 / 2.112; FedNova-clip 2.156 / 2.170; FedAvg-n 2.175 / 2.234; untrained 2.354 / 2.352; COVER-clip without trust region 3.964 on seed 101. Cost ~1.0 T4-h per TinyLlama run (3650 s, 5 clients, T = 30, fp32).
- Literature: benchmarks use partial participation (OpenFedLLM 2/20; FedLLM-Bench 4/38 to 10/747); FlowerTune is the only sub-1B benchmark (SmolLM2-135M upward); FS-LLM (3/8/9 clients) and FedBiOT are precedent for small full-participation designs. T4 has no bf16; Qwen2.5-0.5B ships bf16 (needs an fp16 overflow smoke test).
- Plan: N = 20 partition (each domain split 4 ways; Dirichlet 0.1, 1 as sensitivity), sequential simulation, common random numbers; C5 GPT-2 N = 20, K = 5; C6 TinyLlama fp16 timing.
- Outcome: SCALE2 fetched and read (7 Dec), rules not met; C5 not run (section 5).

### 2.6 D11: evaluation (B report D11; `b4_eval.out`)
| world | vs naive FedAvg (untuned) | vs FedNova (tuned) | worst client (wiki) vs FedNova |
|---|---|---|---|
| X | -37.9 % ppl (-0.476 nats, 20/20) | -15.5 % (20/20) | -1.3 % (15/20) |
| L | -37.0 % (19/19) | -16.4 % (20/20) | **+2.5 % (0/20)** |
| QX | -41.1 % (20/20) | -15.1 % (20/20) | -1.1 % (13/20) |
| H / Q | +0.5 % / +0.4 % | +1.2 % / +0.8 % | +2.1 % / +1.7 % |
| S1 | +2.5 % | +1.7 % | +1.6 % |
- With PP2: X -32.3 % vs FedAvg, -16.3 % vs FedNova, worst client improves 20/20 (-3.3 %). Gain concentrated in weak domains: X legal -0.51 / -1.19, code -0.34 / -1.02 nats (vs FedNova / vs FedAvg). Rows hold 7 curve points (base + rounds 10, 20, 25, 30, 35, 40); no checkpoints.
- Literature: FlowerTune plots loss vs round; q-FFL reports worst/best 10 %; FedLLM-Bench admits non-uniform gains; knowledge benchmarks sit near chance for 124M-1.1B models (FlowerTune 135M medical multiple-choice 25.04 %).
- Since: LM12-D dense curves (X, seeds 258-260, median of mean CE at rounds 1/5/10/20/30/40): COVER 3.367 / 2.994 / 2.937 / 2.826 / 2.818 / 2.797; FedAvg-n lr0 0.0632 3.142 / 3.090 / 3.092 / 3.104 / 3.145 / 3.132; FedAvg-n lr0 0.2 3.121 / 3.138 / 3.152 / 3.180 / 3.285 / 3.388;
  FedNova-clip 3.225 / 3.039 / 2.995 / 2.978 / 2.977 / 2.966 (`LM/lm12_analysis.txt`). Text files `text_lm12dd0/1.jsonl` exist in `LM/lm12/`; I did not read them. [compile note] COVER starts above tuned FedAvg-n (round 1) and crosses before round 5.

### 2.7 D13: rigour (B report D13; `b7_rigour_checks.out`; `B/results_index.csv`)
- Rows carry no device, precision, commit or tag; 16 of 75 files have no inferable device; 22 of 75 have a prereg. Two different `lm9_wd0.jsonl` (160 rows S1 md5 7220ec2a vs 574 rows md5 17348124); `lm7x_wL0.jsonl` has no analysis file (since analysed in `FR/regimes/R6_lm7x.md`).
  Kaggle fp16 vs laptop bf16 differ for the same seed (X 175 SAFE2 2.907 vs 2.872). LM1 X seeds 61-69 pair FedAvg-n (Kaggle) with arms on another device.
- Bounds: 0/20 -> upper 0.1391 one-sided CP, 0.1684 two-sided, 0.1611 Wilson. 19/20 wins CP lower 0.7839 one-sided, [0.7513, 0.9987] two-sided; 18/20 0.7174 / [0.6830, 0.9877]. Sign test vs Bonferroni over 41 rules (0.00122): 18/20 passes (p 0.00020), 17/20 fails (0.00129). FWER of 41 tests at 0.05 = 0.878.
- Proposals: runner wrapper writing device, precision, git commit, tag, prereg md5; estimand hierarchy (E1 blow-up rate, E2 sign test, E3 median paired delta with [x(6), x(15)]; Holm in a <= 3-claim primary family); power simulation; never pair across devices.
- Still true on rows I inspected (`LM/lm11/lm11t_*.jsonl`, `LM/lm12/lm12t_*.jsonl`): keys include `engine`, `timing`, `deploy` but no device, commit or precision key. [compile note] The provenance wrapper was not applied.

### 2.8 B's GPU proposal table (B report, "P1") and its fate
| item | design | T4-h (full / lean) | fate (section 5) |
|---|---|---|---|
| C0 | FedAvg-n tuning, 6 configs x X, QX x seeds 216-217 | 2.4 / 2.4 | run as LM11-C0 (defect), repaired in LM12-A; extension LM13-A drafted |
| C1 | 4 arms x X, QX x 20 seeds (218-237), instrumented | 16.0 / 8.0 | run on seeds 238-257 (LM11); instrumentation only partly |
| C2 | NoWeak + WAIT-E, X, 20 seeds | 4.0 / 2.0 | NoWeak LM11 PASS; WAIT-E LM12 B4 FAIL |
| C3 | retrained LOO QX, 3 arms x 5 clients x 5 seeds | 7.5 / 3.0 | run, seeds 238-242 |
| C4 | noise floor, same T4 class and bf16 device | 1.2 / 1.2 | T4 half done (bit-identical); bf16 half pending |
| C5 | GPT-2 N = 20, K = 5, 4 arms x 10 seeds | 4.0 / 2.0 | blocked (smoke gate) |
| C6 | TinyLlama fp16 timing, 1 run | 1.0 / 1.0 | not scheduled |
Total P1 36.1 / 19.6; must-do subset C0 + C1 lean + C2 lean + C4 = 13.6 T4-h. Rates fixed at 0.1 T4-h per GPT-2 run, 1.0 per TinyLlama run. Open decisions B listed: Kaggle owner for runs, 20 vs 10 seeds, "meaningful" rule, headline plain vs PP2, pull flag, COVER tuning budget disclosure, 28x vs 10x slide, canonical LM9 file.

### 2.9 Dashboard v1 [dash] (`code/fl/dashboard/README.md`; code not read)
- Read-only live view of the `cover-fl/v1` event stream; stdlib Python + JS; `server.py`, `stream.py`, `static/{store,charts,app}.js`, 12 replay files, 2 recordings (world X, seed 100, demo profile). Tests `test_dashboard.py`, `test_store.mjs`.
- Influence/cost panels use `influence`, `up_bytes`, `train_s`, `down_bytes` when present; missing = dash, never 0. Replays hold real per-device losses of development seeds; accuracy, norms and timings are 0.0 "not recorded" and never drawn; replays are rehearsal/fallback, not evidence (COVER variant was selected on those seeds).
- **Pull definition in the README = mean share / mean equal share over the rounds where the device has a share** (the dashboard definition B shows flags COVER's weak devices); 1.25 marked as LM10 I2 bound; a device is flagged only after 3 rounds. [compile note] The README (2026-12-01) was not changed after B's D3 finding; the branch has no commit after 12-01 and is not merged into main.
- Compose `dashboard` service runs this server on 127.0.0.1:8501 (stage notes: use `up -d`; `down -v` between demos).

### 2.10 Failure regimes (FR/REPORT.md, `register.csv`, `regimes/R0-R7`)
**Regime map (COVER = SAFE2 = COVER-rtr2-r0-clip vs best baseline).**
| regime | result | scope tag |
|---|---|---|
| weak devices hold unique domains (X, QX, L) | wins -0.16 to -0.18, 20/20 | GPT-2, preregistered |
| weak-domain data mostly on strong devices (H, Q) | loses +0.009 to +0.012 | GPT-2 |
| IID (S1) | loses +0.016 vs FedNova, +0.028 vs FedAvg-n; PP2 halves it | GPT-2 (PP2 post hoc) |
| weak-only share 0.75 / 0.5 / 0.25 (pure data) | -0.035 (3/3) / -0.011 (2/3) / +0.002 (1/3) | GPT-2 dev (G1) |
| weak devices hold news and wiki | -0.052 (3/3); -0.124 vs FedAvg-n | GPT-2 dev (G2) |
| data-rich client = weakest device (REV) | lead over FedAvg-n predicted to shrink | small-net precedent, low confidence |
| strong-client dropout burst | ties FedNova-clip on short outages; heavier tail on long weak-only stretches | toy only |
| one malicious weak client | more exposed than FedNova-clip | toy only |
| local AdamW | gain ~30 % smaller | toy only (grid-edge caveat) |
| bandwidth-bound short rounds / memory-bound weak devices | slower rounds (x6 upload) / full depth may not fit (COVER-B schedule) | B model; D4 measured on d1 |
| N >= 20, partial participation, Dirichlet splits | predicted to behave like H (cost) unless a domain stays weak-held | reasoning only |
| S1 at T = 120 | unknown | never run |

**Findings in order of REPORT.md.**
1. W1: the win needs weak devices to hold most of a domain's data. Weak-only share 1.0 X -0.165 (20/20); QX -0.162 (20/20, baseline at X's step, see W21); H 0.38 / Q 0.47 / S1 0.15 share, +0.012 / +0.009 / +0.016 (`FR/PHASE1.md` s3 F1; `p1_weak_share.out`).
2. W5: strong client slightly worse. X per-client SAFE2 - FedNova-clip, median of 20: news +0.020 (wins 1/20), wiki -0.014 (15/20), dialog +0.003 (5/20), legal -0.514 (20/20), code -0.342 (20/20). QX data-rich client gain ~0.001 (G_0).
3. R3 (toy, seeds 2100-2199): COVER-clip (no trust region) explodes on 90/100 with full budgets on a 3-round strong-client loss, but 2/100 with demo budgets 8/4/2/1/1 (+7.4 % median). SAFE2 1/100 vs FedNova-clip 0/100 (3 rounds); 8 rounds clients 0-2 absent: SAFE2 explosive 4, dF median +3 %, q90 +71 % vs FedNova-clip 0, +5 %, +21 %; only client 4 for 8 rounds: SAFE2 6 explosive, q90 +217 % vs +11 %.
4. R4 (toy, seeds 2200-2299): sign-flip weak client: SAFE2 20/100 explosive vs FedNova-clip 0/100; targeted push raw pull 1.92 vs 0.30 (6.3x); scaling x5 is caught by the clip (SAFE2 0 explosive); FedAvg-n immune (weak client weight 5 %). Threat model must be "honest-but-weak".
5. R5 (toy): SGD SAFE2 vs top-only X -65.5 % -> Adam -46.4 % (50/50 both); best Adam lr at the grid edge 0.1.
6. R6 (W19, `lm7x`, COVER-clip arm): README's "PP2 -0.0098, 10/10" in Q becomes seeds 140-149 +0.0073 (5/10), pooled HL -0.006, 15/20 (exploratory); L COVER-clip vs FedNova-clip pooled HL -0.151 (15/20) with D1 5/20 (FedNova-clip 1/20). SAFE2 in LM9 L: D1 0, -0.175 vs FedNova-clip, 20/20.
7. W8/W14/W13/W15/W17: LM9 L missing FedAvg-n seed (since repaired), provenance/multiplicity, N = 5 only, COVER server step an edge pick (2 seeds) and tuning budget undisclosed, shards baked into images and the median clip needing per-client norms (unclear under SecAgg).
8. F2 hypothesis (headroom): X untrained CE news 3.579, wiki 4.171, dialog 2.787, legal 2.667, code 3.338; gains COVER +0.009 / +0.411 / +0.470 / +0.844 / +0.696 (`FR/PHASE1.md`, `p1_domain_base.out`).
9. R0: the toy overstates coverage (H gain ratio 1.06 where GPT-2 0.98; X 1.34 vs 1.55 target) and never makes FedAvg collapse (toy 0.7-1.0 vs GPT-2 0.03). Fit for server-rule questions (clip, trust region, attack), not for data-split questions.

**G1/G2 dev probes (`FR/regimes/R7_G1_G2_gpt2_dev.md`; laptop bf16; seeds 170-172; d* = F(SAFE2) - best of FedNova-clip's two steps, F = F_pi).**
| world | d* per seed | mean d* | note |
|---|---|---|---|
| X (anchor, share 1.0) | -0.170 / -0.191 / -0.198 | -0.165 (20/20 LM9); -0.186 on 170-172 | tuned step (0.3, 0.5) is the best step on 170-172 by 0.017 / 0.010 / 0.006; cross-device pairing, read +-0.01 |
| Xf25 (share 0.75) | -0.028 / -0.032 / -0.045 | **-0.035** (PP2 -0.038, 3/3) | below the -0.05 bar set; sign holds 3/3 |
| Xf50 (share 0.5) | +0.001 / -0.008 / -0.024 | -0.011 (PP2 -0.013) | 2/3 negative; mixed |
| Xf75 (share 0.25) | +0.014 / +0.005 / -0.013 | +0.002 (PP2 -0.001, 2/3 < 0) | only (1.0, 0.5) baseline run |
| Xp (G2, weak hold news/wiki) | -0.037 / -0.063 / -0.056 | **-0.052**; PP2 -0.058; FedAvg-n -0.124; X-step only -0.076 (superseded) | win is wiki (-0.18 to -0.26) and news kept from ending worse than untrained; dialog pays +0.02 to +0.03 |
Where the gain is at share 0.75: legal -0.09, code -0.11, wiki +0.03. Prediction rules: G1 original (d < -0.05 on 3/3) fails at 0.75; follow-up (d < 0 on 3/3) passes; G2 band [-0.06, 0] holds, refutation (d* < -0.10 on 3/3) not approached. All of this is dev, not confirmed.

**Baseline-step caveat W21 (high severity in the register).** In the Xf worlds and Xp, FedNova-clip's best step moves from (0.3, 0.5) to (1.0, 0.5) (0.018-0.052 better). The first G1 gains (-0.076 / -0.047) were mostly the baseline's step. LM10 ran FedNova-clip in QX at (0.3, 0.5) ("X's step, untuned in QX",
`LM/prereg_lm10.md` line 46); I checked the rows: `lm10` QX FedNova-clip hp (0.3, 0.5), `lm11` QX hp (1.0, 0.5). New rule from FR: in every new world compare against the best of the baseline's candidate steps.

**Revised or withdrawn claims (all stated in the sources).**
- B report: "best-mark stopping" is not an upper bound (commit 8a2e9d6); D11 note's "round 0 missing" corrected (base is the round-0 anchor; curve = 7 points).
- FR: first G1 analysis at X's step (-0.076, -0.047) withdrawn; first G2 -0.076 superseded by -0.052; R3 "SAFE2 is the most stable clipped arm" withdrawn (FedNova-clip had been given the harsher step); the rho fit g = c - a*rho^p (rho* ~ 0.65) withdrawn as a mechanism; README PP2-in-Q claim does not replicate; two of five predictions partly wrong (Adam shrinks ~30 %, not half; strong dropout not worse on median).
- GA (3 Dec): X headline overstated (unconditional mean -0.015 with 11/60 blow-ups over three COVER-clip campaigns); "D2 separability fails on GPT-2" unsupported (no power); T1 premises violated on GPT-2 (lr*h up to 13.8).

**Register (`FR/register.csv`, 21 data rows; REPORT.md says 20). Type A = evidence weakness, B = method weakness; severity H/M/L.**
| id | item | type, sev | headline number / status |
|---|---|---|---|
| W1 | win needs weak devices to hold most of a domain | B, H | see G1; deck scope sentence before finals |
| DEMO-KILL | demo arm COVER-clip most fragile under strong-node kill | A+B, M | toy 90/100 vs 2/100 (demo budgets); dry-run or M4 |
| W3 | FedAvg-n never tuned | A, H | best stored mark X -0.345 at grid edge; superseded by LM11/LM12 |
| R4-ATT | malicious weak client ~6x raw pull | B, M | 1.92 vs 0.30; state threat model |
| W5 | strong / data-rich client slightly worse | B, H | news +0.020, 1/20; reword R4 |
| W9 | dashboard pull flag | A, H | open on [dash] |
| R6-PP2Q | README PP2-in-Q claim | A, M | +0.0073, 5/10; pooled HL -0.006, 15/20 |
| W4 | alike-world cost | B, M | H +0.012, S1 +0.016 / +0.028; PP2 halves (post hoc) |
| W6 | worst client (wiki) not lifted | B, M | L +0.025, 0/20 |
| W2 | win size depends on weak devices' domains | A+B, H | G2 -0.052 (dev) |
| R3-LONG | heavier tail on long weak-only stretches | B, M | q90 +71 % vs +21 % (toy); after finals |
| W10 | theory-experiment link weak; share ordering matches floor sign | A, H | Lean L1 pending |
| W11 | novelty overlaps FedRA; no random-layer baseline | A, H | citations + novelty statement |
| W12 | upload x6, memory x1.9 | B, M | D4 r4 / COVER-B after finals |
| W8 | LM9 incomplete; duplicate `lm9_wd0` | A, M | L 189 pair since repaired (WORKLOG 12-07) |
| W14 | provenance, multiplicity, one-sided bounds | A, M | open |
| W13 | N = 5 only; SCALE2 unfetched | A, M | SCALE2 since fetched (FAIL) |
| W15 | server step edge pick; tuning budget undisclosed | A, M | open |
| W17 | shards baked into images; no leakage test; clip vs SecAgg | A+B, M | A's D10 work; mounts still open |
| R5-ADAM | local AdamW ~30 % smaller gain | B, L | toy |
| W21 | baseline run at borrowed server step | A, H | X anchor holds on 170-172; QX unrechecked on same seeds |
PHASE1 also lists W7 (residual instability: P1-X seed 175, clip vacuous with <= 2 reporters), W16 (no attack test against SAFE2), W18 (demo gaps), W19, W20 (local optimiser) that have no separate register row.

**Open decisions in FR/REPORT.md.** (1) QX tuned-baseline recheck; (2) seeds: "settle the 216+ double-booking (D1 vs B); proposed blocks GPT-2 500-549 and toy 2000-2999"; (3) live demo: kill a weak node only, or wait for M4; (4) headline deployment plain SAFE2 vs SAFE2+PP2.
**Prereg drafts (not frozen):** G1 12 runs 1.2 T4-h, G2 9 runs 0.9, G3 12 runs 1.2, G4 18 runs 1.8; all 5.1 T4-h; G1+G2 must-do (done as dev). Confirmatory follow-up only on fresh seeds 500-549.
**Judge Q&A** (`FR/judge_QA.md`, 15 questions): answers use the scope sentence, "about two thirds of the gap closed by FedNova alone", SAFE2 "0 blow-ups in 80 LM9 runs (one-sided 95 % bound below 13.9 % per world)", PP2-in-Q correction, and two placeholders "[planned / done: fill in]" (Q1) and "[fixed with own-shard mounts / still to fix]" (Q15).

---

## 3. Workstream A findings

Base for all A documents: commit aa63a48 (2026-12-04); they predate LM11/LM12, SCALE2 reading and the B and FR docs. Branch [oa] commit 58dbcc8 (2026-12-09) adds only docs and `research/d6`, `research/d10`; no `code/fl` change.

### 3.1 What A's merged Flower PRs deliver (state at [main] HEAD; commit titles from `git log -- code/fl`)
- M1 `core.py` framework-free core (#5); M3 failure handling + `compare.py` FedAvg-n vs COVER-clip (#6); M5c Windows quickstart and CI (#10, #12); M5a CPU/CUDA Docker images (#11); M5b Compose federation, 1 server + 5 clients with CPU/memory limits (#14);
  demo profile (#16, `TAU = [8, 4, 2, 1, 1]`, `LOWEST = [0, 0, 0, 10, 10]`, `SEQ_CUT = 32`, `BATCH = 2`); fast dropout handling + client rejoin (#15, `_Roster`, `COVER_FL_ROUND_TIMEOUT`); M6 influence ledger and per-client cost fields (#17: `influence`, `up_bytes`, `down_bytes`, `train_s`).
- Tests present: `test_m1_core`, `test_m2_flower`, `test_m3_robust` (5 tests), `test_m5_dropout` (4 tests, `FakeGrid`), `test_m6_audit`; `docker/dropout_check.py` (live kill/restart harness, 334 lines per A).
- **Not present at HEAD** (checked by `ls`/`grep`): M4 (`core.py` has no `rtr` or `pp2` strings; `test_m4_final.py` absent; issue #4 open); `demo.sh` absent; `Dockerfile.cpu:30` still `COPY ... code/lm/data/*.npy`; `docker-compose.yml:11` default `COMPOSE_ARMS=FedAvg-n,COVER-clip`;
  `docker/dashboard.py` still a stdout placeholder; dashboard v1 unmerged. [compile note] `PS_TEAM_PLAN.md` sets "if M4 or `demo.sh` is not green by Tue 9 evening, C pauses research and joins A"; today is Tue 9 Dec.

### 3.2 D2 dropout and demo audit (`oa:research/D2_DROPOUT_AND_DEMO_AUDIT.md`, read-only)
- Verified in code: `ServerLogic` draws presence (`AVAIL = [1.0, 0.9, 0.8, 0.6, 0.5]`, world L departures), crash (`MIDDROP = [0.0, 0.05, 0.1, 0.3, 0.3]`) and partial work (`int(frac * steps)`) for non-naive arms; `FedAvg-n` drops crashed clients; 0-reporter rounds keep theta/buf. `_Roster` maps cid to newest node_id, waits for a dead client once then marks it `silent`, probes via `MessageType.QUERY`, adaptive `wait_for(k, steps)` via `sec_per_step`.
- Missing: M4; `demo.sh`; dashboard integration; a live `dropout_check.py --arm COVER-clip --reference` run on aa63a48 (needs an authorized `cover-fl:cpu` rebuild; HANDOFF says CI was blocked on GitHub Actions billing).
- Test gaps not duplicated by M3/M5: live Compose kill+rejoin (independent once image rebuilt); kill+rejoin under M4 and multi-client simultaneous failure (blocked on #4); `test_m4_final.py` (Jemin, `tests/` protected).

### 3.3 D6 resource and straggler plan (`oa:research/D6_RESOURCE_AND_STRAGGLER_PLAN.md`, `research/d6/A3_COMPOSE_MONITORING_HARNESS.md`)
- Metric trace: `train_s` measures only `fed.local(...)` and is forwarded to the server by #15; `up_bytes` counts one `rep` list (`4 * numel` over lowest..11), `down_bytes` counts theta only (no A); **`wall_s` in `round` events is server-side aggregate + evaluate only**; `sec_per_step` is never written to events; peak RAM/CPU not logged anywhere. Compose limits: client0 2.0 CPU / 3g, client1 1.5 / 2560m, client2 1.0 / 2560m, client3 0.75 / 2g, client4 0.5 / 2g, `COVER_FL_THREADS = 2`.
- Protocol (demo profile, world X, T = 12, eval_every 3, seed 100, repeat 101, 102): R1 COVER-clip wait-for-all (timeout 300); R2 FedAvg-n; R3 `full-same-clip` with TAU [8,8,8,8,8]; R4 COVER-clip with a tight `COVER_FL_ROUND_TIMEOUT` below client4's round time. Output template: total and mean round wall, `train_s` per client, straggler gap, dropped/silent rounds, peak memory c0..c4, final `xent` and `weak`. All cells empty: **no D6 Compose run exists.**
- A3 harness `research/d6/monitor_compose.py`: polls `docker compose ps`/`docker stats --no-stream`, timestamps each event line host-side for true round wall time, and writes app-reported vs estimated wire bytes (`wire_up_bytes_est = 2 x app_up_bytes_sum`; `wire_down_bytes_est_total = n_planned x (down_bytes + 1,769,472)`; `wire_sketch_up_bytes_est = 5 x 226,492,416 = 1,132,462,080` B).
  Validation: offline smoke on a real M6 event stream **passed** (2 rounds, server_wall_s 1.70 / 1.75 s, `train_s` c0 1.63 s mean vs c4 0.40 s, `straggler_gap_s` 0.83 / 1.22 s, `app_up_bytes_sum` 5,898,240 / 4,423,680); **live Compose smoke test blocked** (Docker Desktop stopped; local `cover-fl:cpu` image 408b2a3efa8b predates #15/#17). Precision limited by `--poll-s` 2.0 s.
- Open asks to others: whether host-side sidecar metrics suffice or `events.py` (protected) needs optional wall/RAM fields (Jemin + Tarun).

### 3.4 D10 privacy and isolation (`oa:research/D10_PRIVACY_AND_ISOLATION_DESIGN.md`; `research/d10/*`)
- **Isolation gap (A, verified by code trace).** `Dockerfile.cpu:29-30` and `Dockerfile.cuda:52-53` bake all 10 `.npy` files (train 614,528 B and test 76,928 B per domain, ~3.5 MB total) into every image; every client and the server call `core.prepare` -> `FL.make_world`, building all 5 shards in memory. The server uses `self.train` only for `len(self.train[k])` and `self.test` for evaluation.
  Raw tokens never cross the Flower wire (verified). Proposed fix: host-side per-client shard files, `clientk` mounts only `client_k_train.npy`, server mounts only `test.npy` + `n_train` metadata, optional env hook `COVER_FL_CLIENT_SHARD` in `core.py` (needs Jemin's approval; `test_m1_core.py` must stay bit-for-bit). Not implemented.
- **A1 byte inventory** (`research/d10/A1_BYTE_LEVEL_COMMUNICATION_INVENTORY.md`; GPT-2 small r = 8, L = 12, Flower 1.45.0):
  - `client_sketch` (once per run, client -> server): **56,623,104** float32 gradient elements of frozen W (c_attn, attn.c_proj, mlp.c_proj, 12 layers) = **226,492,416 B (216.00 MiB)**; ArrayRecord 226,497,024 B; `N_SKETCH` = 8 (2 in tiny/demo); `lowest = 0` hardcoded in `sketch_instructions()` although `--sketch reach` exists in `fedlora.py:163`.
  - `client_fit` uplink: `rep` and `raw` both sent (`rep = -raw/(lr x steps)`), full depth 2 x 1,474,560 = **2,949,120 B**, top-2 2 x 245,760 = **491,520 B**; `up_bytes` logs only one list. Downlink per round: theta 1,474,560 B + A 1,769,472 B = 3,244,032 B; `down_bytes` logs theta only. gRPC framing not measured.
- **A2 empirical probe** (`A2_EMPIRICAL_PRIVACY_PROBE.md`, `a2_privacy_probe_results.json`; CPU, `tiny` profile SEQ_CUT 32, T = 6, seeds 100-102, arm COVER-clip not SAFE2; Experiment A ~55 min, B1+B2 264.2 s):
  - Exp A, global-model MIA (200 members vs 200 held-out per client): base-normalised AUC 0.481-0.535 on c1..c4 for both arms; c0 (news) FedAvg-n **0.604 +- 0.014** (raw 0.604 +- 0.016) vs COVER-clip 0.514 +- 0.064; generalisation gap c0 +0.2478 vs +0.1448; c4 gap +0.12 but AUC 0.483-0.487.
  - Exp B1, update alignment (client 4 code, seed 100): `client_sketch` (N = 2) member cosine 0.7167 vs non-member 0.1393 +- 0.0683, **AUC 1.000**; `client_fit` (steps 2, batch 2, 4 unique sequences) 0.3117 vs 0.1249 +- 0.0633, **AUC 1.000**. Requires an attacker with candidate sequences and unmasked updates (no SecAgg in `flower_apps.py`).
  - Exp B2, controlled inversion (1 sequence, 16 tokens, layer-0 c_attn, 120 Adam steps, known labels): `client_sketch` W[0][0] **3/16 = 18.75 %** exact tokens (cosine 0.673); `client_fit` B[0][0] 0/16 = 0 % despite cosine 0.860 (rank-8 nullspace).
  - A's conclusion: sketch is the primary wire exposure; recommends `--sketch reach` or sketch clipping/noise, own-shard mounts, optional GPU `full`-profile (T = 40) MIA check. Limitations stated by A: tiny profile, N = 1 inversion with known labels, no formal guarantee.
- Link to theory: `02_math/13` + `Audit.Privacy` (26 theorems): plain COVER is SecAgg-compatible; client-level DP infeasible at K = 5 (NSR ~ 1060 at eps = 8); per-round attribution conflicts with SecAgg (`secagg_no_attribution`). A notes `02_math/13` did not analyse the 56.6M-element sketch.

### 3.5 Done vs remaining according to A (`OWNER_A_INDEPENDENT_WORK_PLAN.md`)
| id | task | status in the sources |
|---|---|---|
| A1 | byte inventory | done (`research/d10/A1_*.md`; plan named it `wire_inventory.md`) |
| A2 | MIA + inversion probe | done on CPU tiny; full profile not run |
| A3 | Compose monitoring harness | script + offline smoke done; live smoke blocked (Docker stopped, stale image) |
| A4 | Compose R1-R4 heterogeneity runs | not run |
| A5 | live `dropout_check.py` on main | not run (needs authorized rebuild) |
| B1 | M4 (`COVER-rtr2-r0-clip` + PP2) | waits on Jemin: is `test_m4_final.py`/SPEC M4 ready? |
| B2 | own-shard mounts + `core.py` hook | waits on Jemin approval; is runtime SecAgg out of scope for 15 Dec? |
| B3 | `demo.sh` + dashboard + M4 wiring | waits on Tarun (dashboard/v1 readiness) |
| B4 | optional `events.py` wall/RAM fields | Jemin + Tarun decision |
| B5 | full-profile fallback recordings X, L, QX | needs M4 + ~2 T4-h |

---

## 4. Contradictions, tensions and stale claims

Ordered by consequence. "Source" = where the claim sits; "Now" = what newer files in this compile say.

| # | claim (source) | now (source) | consequence |
|---|---|---|---|
| C1 | "FedAvg-n never tuned" (B report D7; FR register W3; `FR/judge_QA.md` Q1; PS_TEAM_PLAN D7; GA #4) | LM11 B1/B2 vs "tuned" -0.3161 / -0.3389, 20/20, but the grid ran 2 of 6 configs per world (resume key lacks lr0; chosen lr0 0.0632 = lower edge). LM12-A repaired it: winner lr0 0.02, eta_s 1.0 (X 3.0821, QX 3.1053), lowest lr0 again; B1p/B2p -0.2673 / -0.2876, 20/20, Holm 1.91e-06 (`LM/lm11_analysis.txt`, `LM/lm12_analysis.txt`; WORKLOG 2026-12-07 ~18:20) | Safe wording: "beats FedAvg-n tuned over an 8-cell grid whose best cell is at the lower-lr edge"; LM13-A (lr0 0.00632, 0.002; 16 runs ~1.6 T4-h; prereg written 2026-12-09, `LM/prereg_lm13.md`, `code/lm/kaggle_lm13a/`) decides. I found no LM13 rows or launch log |
| C2 | B's selection rule: "held-out validation CE, never the test set"; tuning seeds 216-217 (B report D7) | `LM/prereg_lm11.md` selects "lowest mean plain F_pi over tuning seeds 236-237" (F_pi = the per-client held-out CE reported at the end) | [compile note] Seeds are disjoint from confirmatory seeds, but metric = reporting metric; I did not check whether the harness has a separate validation split. State this in the paper or add a validation split |
| C3 | "Naive FedAvg ends no better than an untrained model in X, L, QX" and "leaves the weak domains worse than untrained" (B report D11; PS_TEAM_PLAN D3/D11; `FR/judge_QA.md` Q5; midway report) | Holds for untuned FedAvg-n only. [compile note, computed by me from `LM/lm11/*.jsonl`, `LM/lm12/lm12t_*.jsonl`, mean of (base_pc - pc), plain deploy, n = 20] X per-client gain, clients 0-4: untuned FedAvg-n +0.058 +0.333 +0.322 **-0.289 -0.307** (clients 3, 4 worse than base in 20/20 runs); tuned lr0 0.0632 +0.077 +0.327 +0.269 +0.071 +0.133; tuned lr0 0.02 +0.090 +0.242 +0.195 +0.262 +0.331; COVER +0.016 +0.419 +0.462 +0.873 +0.687. No client is worse than base in any tuned run | The outcome-based "dominance" argument must be scoped to untuned FedAvg-n. What survives is share-based: tuned FedAvg-n rho_0 2.868 (QX, lr0 0.0632) vs COVER 0.298 (`LM/lm11_analysis.txt`), and COVER's larger weak-domain gain (clients 3, 4: +0.873 / +0.687 vs +0.262 / +0.331). The tuned-run comparison was not done by B or FR |
| C4 | ppl framing "-37.9 % vs FedAvg", "about 70 % of the gap survives best-mark stopping" (B report) | vs tuned (lr0 0.02): X -0.2673, QX -0.2876 nats; [compile note] 1 - exp(-0.2673) = 23.5 % and 1 - exp(-0.2876) = 25.0 % ppl; 0.2673 / 0.468 = 57 % of the untuned gap | Update judge numbers; B's "70 %" and "-37.9 %" refer to untuned/oracle-stopped baselines |
| C5 | D6 time argument and PS "cheap" framing assume COVER is the better trade (B report D6; midway report) | WAIT-E (every device full-depth, wait for slowest) has lower F than COVER by 0.0169 (0/20 COVER wins; CI [+0.0130, +0.0208]; B4 FAIL at +0.02) with the same steps executed (2710 vs 2675) (`LM/lm12_analysis.txt`) | COVER's edge over waiting is round time (B's model, 28x stress / 10x sourced), not quality; the model is uncalibrated and no Compose wall-clock exists (A's R3 would measure it). Do not claim "no accuracy cost vs waiting" |
| C6 | Cost accounting: B report D5 "+26 % upload per run (212 vs 168 MB), x6 per report" uses `up_bytes` = one `rep` list | A1: wire carries `rep` + `raw` (2x), plus **226,492,416 B per client for the sketch at init (5 clients = 1,132,462,080 B)** and downlink adds A (1,769,472 B per round) (`oa:research/d10/A1_*.md`, `A3_*.md`) | [compile note] If the sketch counts, one-time upload (about 1.13 GB) exceeds a whole run's per-report upload (212 MB by B's count) by about 5x; the x6 ratio is unchanged but "cheap/lightweight" slides need the true wire figure. Whether the GPT-2 harness's sketch cost belongs in the T4 table is not stated anywhere |
| C7 | Seed plans: B report proposes 216-217 tuning, 218-237 C1, 218-222 C3, 218-220 C4, 238-247 C5, 248 C6; FR proposes GPT-2 500-549; PS_TEAM_PLAN D13 "seeds used 0-215" | Used since: 216-235 SAFE2+PP2 (D1), 236-237 C0, 238-257 C1/C2/C3/C4, 258-260 dense, 261-270 C5 reserved (unspent), 400-429 D4, 2000-2399 toy; next fresh seed 271; 500-549 unclaimed (`NEXT_STEPS.md`, WORKLOG 2026-12-07) | Do not reuse B's seed table; FR's open decision 2 is moot except 500-549 for G1/G2 confirmatory |
| C8 | `FR/register.csv` W8 "LM9 incomplete (1 FedAvg-n L seed)"; W13 / `judge_QA` Q13 "SCALE2 still to read"; PS_TEAM_PLAN D1/D9 "LM9 unfetched, SCALE2 unfetched"; B report D9 "SCALE2 not fetched" | LM9 P4-L complete: SAFE2 - FedAvg-n -0.4577, 20/20 PASS, but P1-X FAIL stays (seed 175). SCALE2 read 7 Dec: NOT ALL PRIMARY RULES PASS (WORKLOG 2026-12-07 d1 queue; SCALE2 entries) | Update judge Q&A; Q13 answer must say SCALE2 failed (5/6 wins, Holm 0.3125, seed 210 diverged) |
| C9 | Stability claims: `FR/judge_QA.md` Q8 "SAFE2 0 blow-ups in 80 LM9 runs"; midway "0 blow-ups, 0 degraded in 60 runs" | Same numbers hold on GPT-2 (SAFE2+PP2 60 runs 0 blow-ups; LM9 P1-X FAIL stays). TinyLlama: COVER seed 210 F 3.692 vs base 2.337 (1 of 6), FedAvg-n diverged on seed 214 (6.93); FedNova-clip above base on 2 seeds (`LM/scale2_analysis.txt`) | Stability claims must name the model; the TinyLlama divergence is a heavier rate than GPT-2's 0 in 80 (WORKLOG) |
| C10 | QX caveat (`FR/regimes/R7`, W21): LM10's QX -0.162 used FedNova-clip at X's step (0.3, 0.5) | `LM/prereg_lm11.md` line 17 says "QX (1.0, 0.5) (LM9/LM10 picks)", but `LM/prereg_lm10.md` line 46 and the rows give (0.3, 0.5) for LM10 QX (verified: `lm10` QX FedNova-clip hp (0.3, 0.5); `lm11` QX hp (1.0, 0.5)). LM11 QX COVER vs FedNova-clip -0.1947 (20/20) at (1.0, 0.5) | [compile note] The prereg line is mislabelled. FR's "best of both steps in QX" recheck was not done on the same seeds: LM11 used one step, LM10 the other, on different seeds |
| C11 | Dashboard pull flag (B D3, FR W9) | Unchanged on [dash]; README still defines pull over reported rounds; branch unmerged | The judge-visible panel still flags COVER's weak devices unless B's fix lands before the demo |
| C12 | Demo arm: FR DEMO-KILL / GA #6 "demo runs COVER-clip, M4 open" | Still true at HEAD (`COMPOSE_ARMS` default; no `rtr` in `core.py`); midway report (7 Dec) lists M4 as "in progress" | A's A5/B1/B5 and any strong-node-kill demo depend on M4 |
| C13 | A's D10 conclusions cite COVER-clip, T = 6, tiny | The deployed arm is COVER-rtr2-r0-clip (SAFE2); LM10/LM11 influence numbers (rho_0 0.298 vs 2.898) are on the full profile | MIA 0.514 vs 0.604 is suggestive only (3 seeds, +-0.064); do not present as measured privacy of SAFE2 |
| C14 | `FR/regimes/R3` claims "FedNova-clip never blew up on GPT-2 in any campaign" | LM11: FedNova-clip D1 0 in X and QX; SCALE2: FedNova-clip above base on 2 of 6 TinyLlama seeds (not blow-ups) | Consistent for GPT-2; do not extend to TinyLlama |
| C15 | `FR/REPORT.md` "register.csv has 20 rows"; PHASE1 W7/W16/W18/W19/W20 | file has 21 data rows (W21 added); five PHASE1 weaknesses have no row | Bookkeeping only |
| C16 | A's D2/D6/D10 audits were written at aa63a48 | Their "missing" lists were checked against HEAD in 3.1 and still hold; they do not use SAFE2 evidence from B/FR (e.g. strong-node kill risk, DEMO-KILL) | A's R1-R4 use COVER-clip; rerun with M4 per A's own note |
| C17 | `PS_TEAM_PLAN.md` D3 "LM10 PASS (rho_0 0.29-0.35 vs ~2.9)" | Replicated on fresh seeds in LM11 (QX): COVER 0.298, FedNova-clip 0.509, tuned FedAvg-n 2.868 | Consistent; cite LM11 as a second confirmation |
| C18 | GA #12 (floor slogan overstated), GA #8-#10 (theory-experiment gap) vs FR W10 "F1 is a correct sign prediction of the floor" | Same facts, different emphasis: F1 is an empirical observation with the theory's sign; Thm 7.1 remains [derived, Lean pending] | Say "consistent with", not "confirms" |

---

## 5. Open GPT-2 runs requested by A/B docs

Rates are the docs' (0.1 T4-h per GPT-2 run, 1.0 per TinyLlama run). "Prereg?" = needs a frozen preregistration before a confirmatory run (`agent.md`); dev probes on used seeds do not.

### 5.1 Already run since the request was written
| item | source | what it tested | runs / T4-h | outcome |
|---|---|---|---|---|
| C1 baseline strength, X and QX | B report D7 | COVER vs FedNova-clip vs FedAvg-n untuned/tuned | LM11 ~285 runs total ~29 T4-h (WORKLOG) | B1 -0.3161, B2 -0.3389, 20/20 PASS (2-cell grid) |
| C0 repair | B D7; WORKLOG defect | full FedAvg-n grid | LM12-A 24 runs + tuned rerun 40 runs | winner lr0 0.02, B1p -0.2673 / B2p -0.2876 PASS |
| C2 NoWeak (DROP-3) | B D6 | drop weak devices | LM11 20 runs | B3 -0.3329 20/20 PASS |
| C2 WAIT-E | B D6 | equal full-depth steps, wait for slowest | LM12-B 20 runs | B4 FAIL, d +0.0169, CI upper +0.0208 |
| C3 retrained LOO | B D3 | per-client dF_k, QX, 3 arms | LM11 75 runs, seeds 238-242 | exploratory, n = 5; FedAvg-n k0 -0.1807 |
| C4 noise floor, same T4 class | B D13 | re-execution | LM11, 6 runs | max abs dF 0.00000 (bit-identical) |
| dense curves + text | B D11 | per-round curves, greedy text | LM12-D 12 runs (X, seeds 258-260, 4 arms) | curves in 2.6; text files unread; `theta` files 0 per analysis |
| D9 TinyLlama | B D9 | SCALE2 seeds 210-215 | 18 runs (36 rows with PP2) | rules not met |
| G1 + G2 + baseline-step checks | FR prereg drafts | weak-only share, permuted domains | 42 runs, laptop RTX 4050 bf16, seeds 170-172 | section 2.10 |
| SAFE2+PP2, D4 confirmatory, LM9 L 189 | PS_TEAM_PLAN C tasks | stability, rank 4 vs 8 | d1 queue | SAFE2+PP2 PASS; D4 weak r4 - r8 +0.0296 in X |

### 5.2 Still pending (GPU or a run), not yet done
| item | source | what it tests | runs / T4-h | prereg? | status |
|---|---|---|---|---|---|
| LM13-A lower-edge FedAvg-n grid | `LM/prereg_lm13.md` | is the tuned optimum interior | 16 runs ~1.6 T4-h (+ up to 40 reruns <= 4 T4-h) | written, "before any LM13 row" | kernel dir exists; no launch/rows seen |
| C4 bf16 half | B D13; LM12-E | device noise floor | 6 runs on d1 (5 left per WORKLOG) | LM12 prereg | d1 offline since ~19:00 on 7 Dec |
| QX best-step baseline recheck | FR open decision 1 | FedNova-clip (0.3, 0.5) vs (1.0, 0.5) on the same QX seeds | "a few dev runs", laptop GPU | dev, no | not run (C10) |
| G3 strong-client burst | `FR/prereg_drafts/G3_strong_burst.md` | SAFE2 vs FedNova-clip under a 3-round burst, rounds 15-17 | 12 runs 1.2 T4-h | dev on 170-172; confirmatory on 500-509 if decisive | not frozen; after finals per FR |
| G4 malicious weak client | `G4_attack.md` | flip / target attack | 18 runs 1.8 T4-h | same | not frozen; after finals |
| G1/G2 confirmatory | FR README | pins the dev effects | not sized in the docs; fresh seeds 500-549 | yes, frozen first | not requested as must-do |
| S1 at T = 120 | FR register W4; GA #17 | does H's cost fade for IID | ~6 d1-h (GA) | yes | after finals |
| GPT-2 AdamW probe | FR R5 | local Adam | ~1 T4-h | dev | after finals |
| FedProx, FedAdam, MIFA, trimmed mean | B D7 (P2); WORKLOG "~88 runs" | stronger baselines | ~2.2 T4-h each | yes | not scheduled |
| TinyLlama extension, lr sweep, Qwen2.5-0.5B | B D9 (P2) | scale | 12-18, 6, unmeasured T4-h | yes | SCALE2 result does not authorise it (WORKLOG) |
| C6 TinyLlama fp16 timing | B D5/D9 | speed, stability | 1 run 1.0 T4-h | no (timing) | not scheduled |
| exact retrained Shapley | B D3 (P2) | coalition values | ~3.2 T4-h per seed | yes | P2 |
| D4 nested-rank upload fix on GPT-2 | FR W12; B D6 | halves weak upload | D4 conf already ran (410-429) | n/a | D4 rank 4 costs weak devices ~0.03 in X |
| text samples from saved weights, per-round phi/LOO logging | B D11, D3 | judge exhibits | inference only | no | `theta` files 0, phi logging not evidenced in the files I read |
| A's full-profile T = 40 MIA on GPU | `oa:research/d10/D10_FINAL_RESEARCH_REPORT.md` s12 | does longer training raise MIA beyond 0.604 | not sized | no | not run |
| A's fallback recordings X, L, QX x 2 arms x 3 seeds | PS_TEAM_PLAN A; `oa` B5 | demo fallback | ~2 T4-h | no | needs M4 |
| FedRA-style random-layer arm, COVER-lowmask, smaller server step on blow-up seeds | GA P1 (cited by FR W11) | novelty/mechanism | ~2-4, ~3, ~3 T4-h | yes | gap-audit proposals, not scheduled |

### 5.3 Blocked on something other than GPU
| item | blocked on |
|---|---|
| C5 N = 20, K = 5 (kernel `lm12c`, seeds 261-270, 5 arms x 10 = 50 runs) | its own smoke gate stopped it: plain F 3.3755 > base 3.2896 at T = 5 (PP2 3.4486). Dev diagnostic `iiitpune/iitb-lm12cdev` (seeds 100/101, T = 40) must be fetched and read; then relax the gate or debug `lm12_c5.py` (WORKLOG 2026-12-07 ~19:20). Seeds 261-270 unspent |
| LM12-E bf16 | d1 offline since 7 Dec ~19:00 (cause unknown); resumable script `research/run_lm12e.sh` |
| A4 Compose runs, A5 live dropout check, A3 live smoke | Docker Desktop stopped on A's machine; `cover-fl:cpu` image predates #15/#17; authorised rebuild needed |
| M4 (A's B1), strong-node-kill demo, fallback recordings | `test_m4_final.py` and SPEC M4 from Jemin; M4 not implemented |
| Own-shard mounts (A's B2) | Jemin approval of a `core.py` shard hook; decision whether runtime SecAgg is out of scope for 15 Dec |
| `demo.sh`, dashboard wiring (A's B3) | Tarun's `dashboard/v1` merge and readiness; M4 arm name |
| `events.py` wall-clock/RAM fields (A's B4) | Jemin + Tarun decision (protected file) |
| Provenance wrapper, canonical LM9 file, results index refresh | B-side CPU work; the canonical file is now `research/d1/lm9_res/lm9_wd0_full576.jsonl` per WORKLOG 2026-12-07 (decision not recorded in B's docs) |

---

## 6. Derivations and closed forms in A/B docs (for the Lean owner)

All are [derived, Lean pending] or presented as derived; none has been checked by me. Compare with `lean/Audit/*.lean` and `lean/STATUS.md`. At HEAD `lean/STATUS.md` has no row for items 1-9 except as noted;
`lean/Audit/Dec09.lean` (untracked, written 2026-12-09 by another agent; header cites B report D3, FR `lean_wishlist.md` L1-L6, GA items and LM11/LM12 preregs) contained 5 theorems when I read it: `share_sum_one`, `share_decomp`, `share_orthogonal`, `qgame_marginal`, `qgame_loo`. Do not duplicate it; check it against this list.

| # | statement | file | Lean status seen |
|---|---|---|---|
| 1 | Sum_k s_k = 1, s_k = (w_k^2 ||u_k||^2 + Sum_{j != k} w_k w_j <u_k,u_j>) / ||Delta||^2 | B report D3; `FR/lean_wishlist.md` L5 | Dec09 `share_sum_one`, `share_decomp` (untracked) |
| 2 | Orthogonal updates give s_k ~ q_k (squared-norm share); noted as an approximation, numeric check not Lean | B report D3 | Dec09 `share_orthogonal` (untracked) |
| 3 | Clip envelope: pull <= n kappa^2 / (kappa^2 + n - 1) (2.29-2.5) | B report D3 (cites GA ed403ae); `FR/lean_wishlist.md` L6; "no matching row in STATUS" per B | not seen |
| 4 | Quadratic game: Shapley_k = a_k + b_kk/2 + (1/2) Sum_{j != k} b_kj; LOO_k = a_k + b_kk/2 + Sum_{j != k} b_kj; equal at first order | B report D3 | Dec09 `qgame_marginal`, `qgame_loo` (untracked); Shapley form not confirmed |
| 5 | Renormalised LOO: LOO_k = a_k - (w_k/(1 - w_k)) Sum_{j != k} a_j (can flip sign for the data-rich client) | B report D3 | not seen |
| 6 | First-order attribution phi_{k,t} = -<g_val, w_k u_k>; additivity; second-order residual Sum_k phi - dL_val | B report D3 | not seen |
| 7 | FLOP decomposition forward + activation backward ~ 520.5 vs 523.3 GFLOP measured; top-2 ~ 367.5 vs 366.3 (numeric check, not proof) | B report D5 | `Audit.D4.cost_top_full_ratio` covers the ratio (0.703, 0.704) only |
| 8 | Wall-clock model T_i = s_i t_step m_i + U_i / BW_i + D_down / BW_i^down + L (a model definition) | B report D6 | n/a (definition) |
| 9 | FedProx contraction exp(-eta mu K): prox term caps strong clients at about 1/(eta mu) effective steps; FedAdam tau regime vs median abs(dB); MIFA memory ~0.9 MB fp32 per client (c_attn-only r = 8) | B report D7 | not seen |
| 10 | ppl ratio exp(dCE); 1 - exp(dCE) as percent; mean ppl = exp(mean CE) | B report D11 | not seen (elementary) |
| 11 | Binomial facts: CP bounds, sign test thresholds, FWER 1 - 0.95^41 = 0.878 | B report D13; `b7_rigour_checks.out` | numeric; Lean not needed |
| 12 | A_k = w_k tau_eff / i_k (FedNova report times server scale equals the client's displacement times A_k) | `FR/lean_wishlist.md` L4; GA #3 | not seen |
| 13 | Coverage-floor core (Thm 7.1): irreducible error = Pi_out^2 x offset variance of uncovered clients (Schur complement / Gaussian conditioning) | `FR/lean_wishlist.md` L1 | STATUS has 07 Prop 7.3 (`Algebra1.crossover_*`); STATUS line 238 lists 7.1s, 7.1', 7.2 as not formalised |
| 14 | Weak-only share counting identity: share_d = Sum_{k in W} C_kd / Sum_k C_kd, C_kd = n_k(rho 1[k = d] + (1 - rho)/5); X gives 1, H 0.43 / 0.32 for legal / code (remainder +-1 block ignored) | `FR/lean_wishlist.md` L2; `p1_weak_share.out` | not seen |
| 15 | Clip direction bound: a report capped at kappa x median contributes at most eta tau_eff kappa med / m to the block step whatever its direction (m reporters); without clip (n_a/N) ||raw_a|| | `FR/lean_wishlist.md` L3 | `Audit.Strategic.clip_displacement*` and `Audit.D1Trc.clipped_le_cap` cover related cases; exact statement not seen |
| 16 | A1 byte arithmetic: 56,623,104 sketch elements = 12 x (1,769,472 + 589,824 + 2,359,296); B full depth 368,640 = 12 x 30,720; top-2 61,440; A 442,368; rep + raw doubling; wire estimates in A3 | `oa:research/d10/A1_*.md`; `A3_*.md` | arithmetic on tensor shapes; `Audit.D4.up_ratios` covers the x6 only |
| 17 | A2/R3/R4/R5/G1/G2 numbers (MIA AUCs, toy explosive counts, d*) | `oa` A2; `FR/regimes` | numeric/empirical; not Lean-expressible (rule in `agent.md`: keep the script output) |

Items the sources explicitly say are empirical, not derived: F1 (weak-only share ordering), toy results (R3-R5), G1/G2.

---

## 7. What to tell the judges

PS phrases are those used in `PS_TEAM_PLAN.md` (section 1 table). Rubric weights quoted in the sources: soundness 25 %, evaluation rigour 15 %, understanding 20 %, innovation 20 %, clarity 10 % (`FR/register.csv` rubric column).

| PS phrase | claim A/B support (with scope) | claim they weaken or limit |
|---|---|---|
| "weak, scattered devices" / "low-power devices meaningfully contribute" | Weak-domain gain is large when weak devices hold the domain: X legal -0.51, code -0.34 vs FedNova-clip (median); weak-client CE COVER vs NoWeak -0.8734 (20/20); dropping weak devices loses more than FedNova gives up (+0.1654, 0/20) | Win is conditional: -0.165 at weak-only share 1.0, -0.035 at 0.75 (dev), ~0 at 0.5 (dev), -0.052 when weak devices hold news/wiki (dev), +0.01 to +0.028 in H/Q/S1. Worst client (wiki) not lifted (L +2.5 %, 0/20). Use the FR scope sentence |
| "can't quietly dominate" | Data-rich client pull 0.298 (COVER) vs 0.509 (FedNova-clip) vs 2.898 (FedAvg-n) in QX, 20/20 (LM11); under untuned FedAvg-n two clients end worse than untrained (QX -0.35, -0.37) | Outcome argument holds for untuned FedAvg-n only (C3); share panel is displacement, not benefit; dashboard pull flag mislabels COVER's weak devices; strong news client +0.020 worse (1/20 wins); data-rich client gain ~0.001; equal voice cuts both ways (malicious weak client 6.3x raw pull, toy) |
| "smarter vs naive averaging" (stretch 2) | -0.468 (X) / -0.533 (QX) vs untuned FedAvg-n; -0.2673 / -0.2876 vs FedAvg-n at lr0 0.02, 20/20; -0.1675 / -0.1947 vs FedNova-clip, 20/20 (LM11, LM12) | Tuned optimum at the lower edge (C1); selection on the reporting metric (C2); FedProx/FedAdam/MIFA/trimmed mean not run; in S1 untuned FedAvg-n is the best arm; novelty overlaps FedRA (cite) |
| "training stays stable" | SAFE2+PP2 0 blow-ups in 60 preregistered runs; SAFE2 0 in 80 LM9 runs (bound < 13.9 % per world, one-sided); untuned FedAvg-n D1 13/20 X, 20/20 QX | LM9 P1-X FAIL (seed 175); TinyLlama 1/6 diverged; toy: heavier tail on long weak-only stretches; clip vacuous with <= 2 reporters (Lean `clip_two_vacuous`) |
| "drop out mid-run" (stretch 1) | Partial work used, fast dropout detection and rejoin merged in Flower (#15); world L SAFE2 -0.175 vs FedNova-clip, 20/20, D1 0 (LM9 per FR) | Live kill/rejoin not re-run on current main; demo arm COVER-clip lacks the trust region (toy 90/100 explosive on a 3-round strong burst at full budgets, 2/100 at demo budgets); strong-client dropout never tested on GPT-2 |
| "cheap" / "lightweight" / "compute budgets" | Same FLOPs for weak devices (733 vs 736 GFLOP per round); T4 run wall time 403 s vs 400 s | x1.9 activation memory, x6 upload per report (+26 % per run by B's count, more once the sketch and `raw` are counted, C6); round time not neutral for short rounds (p90 1.90 at 3.59 s, model only); WAIT-E is slightly better in quality (C5); no Compose measurements |
| "converges despite heterogeneity" (and no harm without it) | Dense curve X: COVER 2.797 at round 40 vs FedNova-clip 2.966, tuned FedAvg-n 3.132 (3 seeds, descriptive) | Alike-world cost +0.012 to +0.028 at T = 40 (PP2 halves it, post hoc); S1 at T = 120 never run |
| "GPT-2 or TinyLlama scale" | GPT-2 evidence is broad (2,000+ runs, preregistered); TinyLlama COVER best on 5/6 seeds, typical F ~2.10 vs 2.16 | SCALE2 rules not met; N = 5 only, no partial participation, N = 20 run blocked |
| "without moving the raw data anywhere" | Raw tokens never cross the Flower wire (A1, code trace); SecAgg compatible in theory (`Audit.Privacy`) | Every image bakes every shard; sketch sends 56.6M gradient elements per client at init (alignment AUC 1.000; 3/16 tokens recovered in a controlled probe); update alignment AUC 1.000 for `client_fit` without SecAgg; client-level DP infeasible at K = 5; no SecAgg in `flower_apps.py` |
| "show the shared model converges" (MV) | Convergence figure `B/figures/b4_convergence.svg` (7 points); dense curves for 3 seeds (LM12-D) | No worst-client curve; text samples not read/verified |
| Rigour (15 %) | Preregistered, fresh seeds, paired, Holm; same-device re-execution bit-identical | One-sided bounds unlabelled in older docs; no device/commit in rows; 41 tests FWER 0.878; baseline-step borrowing found twice (QX, G1) |

[compile note] Judge-facing wording that follows from the above: state scope with the FR sentence; scope "naive FedAvg ends worse than untrained" to untuned runs; quote the tuned-baseline gap with its edge caveat until LM13-A reads; do not claim wall-clock or cost advantages beyond the modelled/FLOP numbers.

---

## 8. Source index (everything I read)

Read in full unless noted. "git show" = read from a branch without checkout.

**Plan and state**
- `PS_TEAM_PLAN.md` (97 lines).
- `WORKLOG.md` lines 1-120 (entries 2026-12-04 to 2026-12-07 19:20) plus `git diff HEAD --stat` and the list of added headings; `NEXT_STEPS.md` top 60 lines and the diff against HEAD (LM12 follow-ups, seed notes).
- `LM/lm11_analysis.txt`, `LM/lm12_analysis.txt`, `LM/scale2_analysis.txt`, `LM/prereg_lm13.md`; excerpts of `LM/prereg_lm10.md` (lines 40-50), `LM/prereg_lm11.md` (lines 10-22), `LM/prereg_lm12.md` (lines 1-27).
- `updates/2026-12-07_midway_report.md`.
- Row-level checks I ran (read-only python over jsonl, nothing written): FedNova-clip server step per world in `LM/lm10_*.jsonl` and `LM/lm11/*.jsonl`; per-client gain (base_pc - pc) in `LM/lm11/lm11t_*.jsonl`, `LM/lm11/lm11_w*.jsonl`, `LM/lm12/lm12t_*.jsonl`.
- `lean/STATUS.md` by grep only; `lean/Audit/Dec09.lean` header and theorem names only.
- `code/fl/SPEC.md` lines 1-60; `grep` of `code/fl/cover_fl/core.py`, `code/fl/docker/docker-compose.yml`, `Dockerfile.cpu`; `ls` of `code/fl`; `git log -- code/fl` titles.

**Workstream B [main]**: `B/README.md`; `B/reports/COVER workstream B research.md` (all 675 lines); `B/repo_evidence.md` first 60 lines only; the five research notes by section headings only (`d3_influence.md`, `d5_d6_cost_wallclock.md`, `d7_baselines.md`, `d9_d11_scale_eval.md`, `d13_rigour.md`); `B/scripts/*.out`, `B/results_index.csv`, `B/figures/b4_convergence.svg` **not read** (numbers taken from the report and `repo_evidence.md`).

**Failure regimes [fr]** (git show): `FR/REPORT.md`, `PHASE1.md`, `judge_QA.md`, `lean_wishlist.md`, `register.csv`, `regimes/R0`-`R7` (R0-R6 read with lines truncated at 400 characters; R7 in full), `prereg_drafts/README.md` and `G1`-`G4`; `research/OPUS_GAP_RESEARCH_PROMPT.md` first 120 of 257 lines. `FR/scripts/*` and `.out` **not read**.

**Gap audit [ga]**: `GA/REPORT.md` (153 lines) only; `eval.md`, `method.md`, `theory.md`, `priorart.md` and scripts **not read**.

**Dashboard [dash]**: `code/fl/dashboard/README.md` and file listing only; code, tests and replays **not read**.

**Workstream A [oa]** (git show): `research/D2_DROPOUT_AND_DEMO_AUDIT.md`, `D6_RESOURCE_AND_STRAGGLER_PLAN.md`, `D10_PRIVACY_AND_ISOLATION_DESIGN.md` (sections 1-5 in full; read with lines cut at 600 characters), `OWNER_A_INDEPENDENT_WORK_PLAN.md`, `research/d10/A1_BYTE_LEVEL_COMMUNICATION_INVENTORY.md`, `A2_EMPIRICAL_PRIVACY_PROBE.md`, `D10_FINAL_RESEARCH_REPORT.md` (all; long lines cut at 800 characters), `a2_privacy_probe_results.json` (keys and first values of B1/B2 only), `research/d6/A3_COMPOSE_MONITORING_HARNESS.md`, `research/d6/out/a3_sample_smoke_summary.json` (first 50 lines, not shown in detail). PNG files, `privacy_probe.py`, `monitor_compose.py`, `sample_inprocess.jsonl`, `a3_sample_smoke_rounds.csv` **not read**.

**Could not read / not available**: GitHub PR and issue state (`gh` not used; PR #15/#17 merge state inferred from `git log` titles on [main]; PR #18 state taken from the branch); WORKLOG entries after 2026-12-07 19:20 do not exist in the file (LM12-A/B results and LM13-A are in `LM/lm12_analysis.txt` and `LM/prereg_lm13.md` but not yet logged in WORKLOG); `LM/lm12/text_lm12dd*.jsonl` not read.
