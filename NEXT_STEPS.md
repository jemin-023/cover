# NEXT_STEPS — work list for the next sessions (written 2026-11-22)

**Start of each session: read `HANDOFF.md` first** (current state, seed registry, next steps).

**Framing (binding):** everything is packaged under **COVER**, the method submitted in Round 1. The later work is
presented as *improvements to COVER*, not as new methods. Suggested naming:
- **COVER** (Round 1) = coverage allocation (weak devices run fewer full-depth steps instead of top-only steps) +
  FedNova-uniform aggregation + tuned server heavy ball.
- **COVER+DC** = COVER + drift-free control (internally "EB-DFC": first-step offsets, empirical-Bayes shrinkage).
- **COVER+DC+PA** = plus polynomial iterate averaging at deployment (internally "PP2").
- Prop-W weights = the "bias-aware weighting" option of COVER+DC (internally "BAWB10").
Rename in docs and the deck when writing up; code arm names can stay.

**Deadline:** venue / hackathon presentation **2026-12-15**. A rented GPU (200–300 GPU-hours) is being negotiated for
the GPT-2 tests. One GPT-2 run (T = 40) ≈ 0.1 T4-hour (340–370 s on a T4), so the budget is ~2000–3000 runs.

---

## Where things stand (numbers in `WORKLOG.md`, session 2026-11-22 part 2)

| Evidence | Result |
|---|---|
| M0 (quadratic model), preregistered, fresh block 7300, 24 worlds (`swarm/robust/`) | COVER+DC+PA (bias-aware weights) ≤ COVER in **23/24** worlds; X 0.14–0.37×, H 0.38–0.86×, beats top-only 16/16; curvature heterogeneity 0.14–0.63× (R3, R4 PASS). **Fails one world: IID small step (S1, lr0 = .02) 1.15×** → R1, R2 FAIL. |
| Small net, preregistered, seeds 80–99 (`code/results/dfc/`) | **FAILED** (P1 3/5, P2 2/5, P3). Wins S2 −.065 (20/20), S1 −.021 (20/20), O −.030 (18/20); loses L (client departs) +.171, REV +.130 (heavy-tailed, median −.088). |
| Small net, dev only | Memory ageing (drop offsets of clients absent > 10 rounds) fixes L for plain COVER+DC (+.175 → −.056, 4/5); COVER+DC+PA still has blow-up seeds in REV. |
| GPT-2 (Round 1 / LM1–LM2) | COVER-clip wins world X (−0.116 nats, 9/10, preregistered); H and S1 no win. COVER+DC not yet run on GPT-2. |
| Theory | 364 Lean theorems (2026-12-10: + `Dec10`, 8; 356 on 2026-12-09 with the review and `Dec09`; standard axioms only); audit fixed (`AUDIT_DISCREPANCIES.md` §G). |
| GPT-2 curvature (Kaggle, `code/lm/curvature.py`, exploratory, 1 seed) | Local runs heavily saturated: measured φ = .05 (40 steps), .11 (20), .19 (10), .15/.24 (4/2) at the start; lr·h·s = 2–55 → the step tilt is large on GPT-2, and the quadratic model is quantitatively off (lr·h ≫ 2). Next: repeat on 2–3 seeds and worlds H/S1, and at the COVER step counts. |

**Root cause of the small-net failure:** the offset memory goes stale. Lemma T2a ("drift-free") holds only with a
common Hessian; in a real network each client's offset g_k(θ) − g(θ) moves with θ. The shrinkage λ = τ̂²/(τ̂² + V)
counts only noise in V, so λ → 0.97 and the method trusts a stale memory. A departed client's frozen offset keeps
steering every correction (world L).

---

## Work list (priority order)

### A. Math + method (CPU, before the GPU arrives)
1. **Drift-aware memory (main new technical piece).** Model each offset as a random walk δ_k,t+1 = δ_k,t + w,
   Var w = q per round (q ∝ ‖θ_{t+1} − θ_t‖², or estimated from successive offset measurements). Derive the optimal
   (Kalman) gain, the posterior variance V_k (which now grows while a client is absent), and λ_k = τ̂²/(τ̂² + V_k).
   - Ageing of absent clients then falls out automatically (V grows each missed round).
   - Code start: `swarm/bayes/bsim.make_bdfc(memory="kalman", q_over_s2=...)` already exists in M0; port to
     `code/kill/dfc_smallnet.py` (add an arm suffix, e.g. `-k<q>`).
   - Estimate q online (e.g. from the variance of z_k − ĉ between consecutive reports, minus the noise part).
2. **Averaging + correction instability (REV).** Either a robust deployment average (restart/trim the PP2 average
   when the training loss jumps, or average only after the memory has settled) or show plain COVER+DC suffices.
3. **IID small-step failure (M0 S1, lr0 = .02).** Gate the correction: switch it off when the pooled τ̂² is not
   significantly above zero (a DerSimonian–Kacker Q-test). `bsim.make_bdfc(wgate=...)` has a weight gate to start from.
4. **Theory to write (no Lean needed first):** a bound on the fixed-point bias with heterogeneous curvature
   (the residual (H_k − H_π)(x − θ_t) of T2′) as a function of memory gain → explains why a faster memory helps.
   Later, a convergence-rate statement for smooth nonconvex losses with the shrinkage factor (reviewers will ask).
5. **Preregistered small-net retest** of the fixed COVER+DC (and +PA if 2 is solved) on fresh seeds **100+ are
   tuning seeds — use 120–139** (seeds 0–99 are used; 100–102 tuning). Rules as in `code/results/dfc/prereg_sn80.md`.
   Also rerun M0 block **7500** with the final memory rule (7400 is used by the COVER+DQ preregistration) (`swarm/robust/`, same 24 worlds).

### B. GPT-2 preparation (Kaggle free 2×T4 until the rental)
6. Implement **COVER+DC** in `code/lm/fedlora.py` (sketch in `02_math/08` §5: correction `corr[l][j]` added to the
   gradient, first-step gradient z saved, server memory dh/V/τ̂²/λ per client and block; ≈ 60–100 lines). Arm name
   `COVER-dc` (and `COVER-dc-pa`).
7. Smoke-test on Kaggle via the API (private kernel; dataset `jeminm/iitb-lm-code`, update with
   `kaggle datasets version`). Kaggle quirks: request the default GPU (the explicit `--accelerator NvidiaTeslaT4`
   sat queued ~2 h; the default gave 2×T4); fused SDPA kernels have no double backward (use the math backend for
   HVPs); pin `transformers==5.20.2 peft==0.21.2`, uninstall torchao.
8. Write the GPT-2 preregistration before the rental starts.

### C. GPT-2 runs (rented GPU, ≈ Dec 1–10), budget ≈ 200 T4-hours
| Block | Runs | ≈ T4-h |
|---|---|---|
| Main preregistered test: worlds X, H, S1 × arms FedNova, COVER, COVER-clip, COVER+DC, COVER+DC+PA; tuning + 20 fresh seeds (≥ 80; LM seeds used: 60–79, 100–102) | ~700 | ~70 |
| Longer training (T = 100–200), best two arms | ~200 | ~50 |
| Ablations: memory rule, gate, weights | ~300 | ~30 |
| Scale check: GPT-2 medium or TinyLlama, fewer seeds | ~100 | ~50 |

### D. Write-up (≈ Dec 10–15)
9. Paper: coverage lower bound + equal-compute reallocation (novel), exact tilt T1 (an extension of FedLin /
   FedShuffle — say so), COVER+DC with the drift-aware memory, O3 gauge identity, Lean verification; report the
   failures. Prior art: `01_research/priorart_2026-11-21.md`.
10. Hackathon deck: lead with COVER on GPT-2 (Round 1 claim, X world), then the improvements and their evidence.
    The current 2-page submission is `ROUND2/COVER_Submission_v5.tex` (update its numbers as results land).

### E. Housekeeping left from the audit
- B01: fill the `PROOF_PACKAGE` ledgers (ASSUMPTIONS / NOT_PROVED / NOVELTY) or delete the skeleton.
- B04: remove dangling references to deleted files (`AUDIT (2)/`, `swarm/claims.json`, `swarm/referee/*`, …).
- C04: `ARCHITECTURE.md` mixes LM1 and LM2 numbers (lines ~202–212).
- Submitted PDFs still carry the old R4 sentence (cannot be changed; the markdown is corrected).

## Pointers
- Results log: `WORKLOG.md` (newest first). Audit: `AUDIT_DISCREPANCIES.md`. Lean: `lean/STATUS.md`.
- M0 robustness: `swarm/robust/README.md`. Small net: `code/kill/dfc_smallnet.py`, `code/kill/analyze_sn80.py`.
- Optimizer track (averaging, Prop-W): `swarm/optim/REPORT.md`. Method doc: `02_math/08_consistency_and_DFC.md`.
- Run every job under `tools/memguard.sh` (5 GB cap, laptop has no swap).

## D4 seed block (2026-12-04)
Seeds **400-499 are reserved for D4** (weak-device compute allocation; the D1 agent draws from 216+). Used so far:
400 (CPU gradient diagnostic + toy, dev), 401 (CPU mock test), 400-409 (toy MC). Planned: 400-402 GPT-2 smoke (dev),
410-429 confirmatory (untouched until `research/d4/prereg_d4_draft.md` is frozen).

## D1 seed note (2026-12-04)
D1 used **no new GPT-2 seeds**. Its smoke runs reused LM7/LM8/LM9 seeds X 148, 168, 170, 175, 179 (dev, laptop bf16).
Toy-model seeds 0-199 (dev) and 1000-1999 (toy prereg) are numpy-only and not part of the GPT-2 registry. A D1
confirmatory GPT-2 run, if approved, takes 216-235 (still unused).
Update 2026-12-04 ~02:50: D4 confirmatory seeds 410-429 and D1 SAFE2+PP2 seeds 216-235 are now in use (d1 queue).
Update 2026-12-07: SCALE2 210-215 read (rules not met); LM11 uses 236-237 (C0 tuning) and 238-257 (C1/C2/C3/C4). Next fresh seed: 258.

## 2026-12-07 LM12 follow-ups (details in WORKLOG top entry)
1. Fetch/analyse lm12a (C0 repair), lm12b (WAIT-E + dense/text) when COMPLETE; d1 bf16 (LM12-E) needs d1 back online (5 runs left).
2. C5 (N = 20, K = 5): read the `iitb-lm12cdev` dev diagnostic first, fix the smoke gate or `lm12_c5.py`, then relaunch kernel c (seeds 261-270 unspent).
3. LM11 caveat for the deck: B1/B2 "tuned FedAvg-n" came from a 2-config grid at the lower-lr edge until lm12a says otherwise.
4. Not scheduled: FedProx/FedAdam/MIFA/trimmed mean (~88 runs), TinyLlama fp16 timing (C6). Next fresh seed 271.

**Update 2026-12-11 (supersedes 1-4 above):** lm12a/b, C5, LM13-A and LM13-P2 (FedProx/FedAdam/MIFA/trimmed mean) are all done and pass (FINALS_CHECKLIST C). LM12-E is queued on d1 (see the d1 queue seed note below). SCALE3 TinyLlama is done (seeds 271-280): all primary rules pass. Next fresh seed **301** (see the d1 queue seed note).

## Failure-regime seed note (2026-12-06)
Toy seeds **2000-2359** are used (dev, numpy-only `research/2026-12-06_failure_regimes/scripts/ftoy.py`: tuning 2000-2009 /
2300-2305, evaluation 2010-2059, 2100-2199, 2200-2299, 2310-2359). Toy block 2000-2999 is proposed for this work.
G1/G2 dev probes, the g1b follow-up and the bchkdev baseline checks (2026-12-07) used only LM9's X seeds 170-172 (dev,
no new seeds).
GPT-2 seeds **500-549** are PROPOSED (not used, not claimed) for G1-G4 confirmatory follow-ups, pending the user's decision.
The 216+ block is double-booked by D1 (216-235) and workstream B (216-254); the user decides.

## Dropout workstream seed note (2026-12-09)
GPT-2 seeds **600-649 are claimed for the dropout workstream** (`research/2026-12-09_dropout/`). DR1 test run (Kaggle,
exploratory, prereg `research/2026-12-09_dropout/prereg_dr1.md`) **used 600-603** (run and read 2026-12-10); 604-649
untouched, kept for a confirmatory follow-up. The acceptance gate and the laptop smoke test reuse used seed 100 (T = 5).
Toy seeds (numpy-only): **2400-2499** (scenario probe `p_scen.py`), **2500-2549** (fix-candidate dev `p_fix.py`);
**2600-2699** (held-out toy-fix check `p_fix_confirm.out`, used).

## SCALE3 seed note (2026-12-10)
TinyLlama SCALE3 (`code/results/lm/prereg_scale3.md`) uses fresh seeds **271-280** (claimed 2026-12-10; all 10 used, read 2026-12-11). Next fresh seed: see the latest seed note (301 as of 11 Dec).

## D1 stability part 2 seed note (2026-12-11)
Small-net seeds (numpy, `research/d1/2026-12-11_stability/sc_smallnet.py`): **3000-3009 dev** and **3100-3139 confirmatory**
are now used (COVER+SC prereg, NOT ALL PASS). Small-net block 3000-3999 is proposed for D1 follow-ups. No GPT-2 seeds used;
next fresh GPT-2/TinyLlama seed is still **281**.
Open choice for the user: (a) stop COVER+SC here (deployed config stays SAFE2+PP2), or (b) small-net test of the runner-up
(leave-one-out influence cap, `IDEAS.md` #2) after Lean, or (c) a GPT-2 plain-iterate-only test of COVER+SC (needs a
new prereg; the small net predicts PP2 cost about +0.01 to +0.035).

## D2 dropout and churn seed note (2026-12-11)
Small-net seeds (numpy, `research/d2/2026-12-11_dropout/d2_smallnet.py`): **4000-4009 dev** and **4100-4139 confirmatory**
are used (COVER+PW prereg, NOT ALL PASS: H1 23 vs 40 CH blow-ups, needed <= 20; H2-H4 pass). Small-net block 4000-4999 is
claimed for D2. No GPT-2 seeds used; next fresh GPT-2/TinyLlama seed is still **281** (dropout GPT-2 block 604-649 untouched).
Open choice for the user: (a) stop here (SAFE2 + PP2 stays deployed; churn disclosed), or (b) a GPT-2 exploratory test of
COVER+PW in DR1's CH and X (arm suffix `~pw` in `code/lm/fedlora_dropout.py`: scale a cut-short report by steps/planned;
4 seeds 604-607 x 2 scenarios x 2 arms = 16 runs, about 2 T4-h; needs its own prereg). The small net's lr h is far below
GPT-2's, where the Lean overshoot bound (PW3b) predicts a larger effect.

## D3 influence control seed note (2026-12-11)
Small-net seeds (numpy, `research/d3/2026-12-11_influence/d3_smallnet.py`): **5000-5009 dev** and **5100-5139 confirmatory**
are used (COVER+AG prereg, NOT ALL PASS: H1 REV IPM damage ratio 0.566 vs <= 0.5 needed; H2-H4 pass). Small-net block
5000-5999 is claimed for D3. No GPT-2 seeds used; next fresh GPT-2/TinyLlama seed is still **281**.
Open choices for the user: (a) keep COVER+AG as an opt-in guard (honest cost <= +0.009, IPM damage -43 % mean / -73 % median,
flip helped) without a GPT-2 claim; (b) a GPT-2 exploratory attack probe (G4-style, needs its own prereg); (c) put the
Lean-checked influence certificate (`COVER_CERT.md`) on the dashboard as "max pull per device" (open-loop bound);
(d) verify B's citation Sendros et al. arXiv 2611.16065 (not found by search) before it goes on a slide.

## d1 GPT-2 queue seed note (2026-12-11)
Claimed and queued on d1 (`code/lm/d1queue/`, launched 03:46 IST 11 Dec): **604-623** (COVER+PW GPT-2 block A, prereg
`research/d2/2026-12-11_dropout/prereg_pw_gpt2.md`), **624-649** (block B, same prereg, filler, run last), **281-284**
(COVER+AG attack probe, exploratory; block **281-300 claimed for D3 GPT-2**, 285-300 unused). LM12-E reuses 238-240 as
preregistered. Seed 100 used for smoke (T = 5). Seeds the queue had not reached when it was stopped remain unused (check
`jobs.py status`). Next fresh GPT-2/TinyLlama seed outside these blocks: **301**.

## D10 privacy seed note (2026-12-13)
Small-net seeds (numpy, `research/d10/2026-12-12_privacy/d10_smallnet.py`): **7000-7009 dev**, **7100-7139 confirmatory**
(COVER-SA prereg, ALL PASS); block 7000-7999 claimed for D10. GPT-2: **341-360** used by `iitb-d10-k1/k2` (prereg
`prereg_sa_gpt2.md`), seed 100 smoke (T = 5); **361-380** remain claimed for D10, unused.
