# Track 1 — Evaluation design and statistics of the GPT-2 evidence (2026-12-03)

Read-only re-analysis of the rows in `code/results/lm/` on CPU, with no new runs. Scripts and outputs are in
`scripts/eval/` (`common.py`, `a0`–`a10`). Any new math is **[derived, Lean pending]**. **LM9, LM10 and the TinyLlama
scale check are pending fetch** (their rows are still on Kaggle), so no finding below uses their outcomes.

Notation: Δ = arm A − arm B per seed, in nats/token (lower is better). **D1** is the LM8/LM9 blow-up flag: an eval mark's
mean loss is above the untrained loss, or the run is non-finite. Rows that exclude COVER D1 seeds condition on one
arm's outcome. They are descriptive only and biased towards COVER.

| Script | What it computes |
|---|---|
| `a0_inventory` | every results file, with its arms, server steps and seeds |
| `a1_tuning` | the LM1/LM2 server-step tuning grids |
| `a2_metrics` | COVER-clip − FedNova-clip under each metric |
| `a3_fedavg` | FedAvg-n against COVER and FedNova |
| `a4_blowups` | blow-up counts by precision, and tail statistics |
| `a5_traj` | learning curves and convergence |
| `a6_pooled` | X pooled across campaigns; the LM7 Q/L extension |
| `a7_pp2ext` | PP2 on the extension seeds |
| `a8_step` | server step (1.0,0.5) vs (1.0,0.0) on dev seeds |
| `a9_G0` | stability of LM10's G_0 metric |
| `a10_robustci` | HL with Wilcoxon CIs, sign test, and Clopper-Pearson blow-up CIs |

## HIGH

### E1. The LM7 Q/L extension (seeds 140–149) was run and committed but never analysed. The README and midway report quote only the favourable half.
- **Evidence.**
  - `code/results/lm/lm7x_wL0.jsonl` has 80 rows (laptop bf16), with the same arms and server step (1.0,0.5) as LM7.
  - It was committed in ce75ce1 under the message "LM7 divergence diagnostic".
  - `HANDOFF.md:307` lists the seeds as used. No analysis file, WORKLOG entry or document uses them.

| Comparison | Reported, 130–139 (`lm7_analysis.txt`) | Unreported, 140–149 | Pooled, 130–149 |
|---|---|---|---|
| Q: PP2 − plain | −0.0098, 10/10, p 9.8e-4 | **+0.0073, 5/10, p 0.62** | mean −0.0013, median −0.0074, 15/20, boot CI [−0.009, +0.010] |
| L: COVER − FedNova | −0.124, 8/10 | −0.090, 7/10, p 0.080 | **−0.107, median −0.157, 15/20, p 0.0018** |
| COVER D1 (bf16) | L 2/10, Q 0/10 | L 3/10, Q 1/10 (Q seed 148: F 6.79) | **L 5/20**, Q 1/20 |

- **Changes a headline.** Yes:
  - `README.md:50` (Q PP2 "10/10") does not replicate.
  - The L figure in `README.md:51`, midway `:21` and `00_problem/PS_COVERAGE_AUDIT.md:24` should be the pooled n = 20.
  - The direction of the L result survives.
- **Fix (CPU).** Add an exploratory addendum to `lm7_analysis` for the extension, replace the quoted lines, drop or caveat the Q PP2 claim, and log the omission in WORKLOG.

### E2. The X headline (−0.145, 19/20) is the best of three campaigns. Unconditionally, the mean gain is about zero with an 18 % blow-up rate, and the quoted LM7 CI uses the wrong method.

| Campaign | n | Mean | Median | HL [Wilcoxon 95 % CI] | Wins | COVER D1 [CP 95 %] |
|---|---|---|---|---|---|---|
| LM3 (d1, bf16) | 20 | −0.145 | −0.172 | −0.160 [−0.176, −0.130] | 19/20 | 2/20 [.01, .32] |
| LM7 (T4, fp16) | 20 | +0.053 | −0.144 | −0.117 [−0.154, −0.025] | 15/20 | 6/20 [.12, .54] |
| LM8 (T4, fp16) | 20 | +0.046 | −0.161 | −0.157 [−0.170, −0.060] | 17/20 | 3/20 [.03, .38] |
| All 60 | 60 | **−0.015** (boot [−0.137, +0.162]) | −0.159 | −0.149 | 51/60 | **11/60** |
| All 60, n-weighted metric | 60 | **+0.081** | −0.056 | −0.048 | 50/60 | |

- **Evidence.**
  - The LM7 deltas have skew 4.0 and kurtosis 14. Single seeds contribute +2.97 (LM7) and +3.53 (LM8).
  - `README.md:44` quotes "CI [−0.27, +0.38]", a t-interval (`analyze_lm7.py:30`). The LM3 CIs are bootstrap (`analyze_lm345.py:67`), so the README mixes methods without saying so.
- **Fix (CPU).** Report HL with a Wilcoxon-inverted CI, or a sign-test CI on the median, plus the D1 rate with a Clopper-Pearson CI, for every campaign.

### E3. "Beats naive FedAvg" is measured against an untuned FedAvg-n, and most of the gap is aggregation, not coverage.
- **Evidence: the baseline was never tuned.** FedAvg-n always ran at (1.0, 0.0): `fedlora.py:410-411` says "never tuned", and so do `prereg_lm9.md:73`, `prereg_lm10.md:48` and `code/fl/cover_fl/core.py:30`.
- **Evidence: it differs from COVER in six ways at once.** n-weights, raw deltas, top-only weak devices, crashed reports dropped, no momentum, and no tuning.
- **Evidence: the ladder.**

| Data | FedNova-clip − FedAvg-n | COVER − FedAvg-n |
|---|---|---|
| lm9dev X (4 used seeds) | −0.289 (4/4) | −0.438 |
| LM1e X | −0.315 (10/10) | −0.352 |
| DC-pilot L | −0.320 | −0.487 |

- **Evidence: an under-tuned baseline.** FedNova beats FedAvg-n even on FedAvg's own n-weighted CE (−0.118 and −0.124).
- **Fix.**
  - CPU: show the ladder FedAvg-n → FedNova-clip → COVER on the deck.
  - GPU (about 2 T4-h): tune FedAvg-n on the same 4-point grid on seeds 100–101 in X and L (16 runs). Report the tuned FedAvg-n as a secondary comparator.

## MEDIUM

### E4. COVER's server step is an aggressive edge pick, and a smaller step was never tested on the seeds that blew up.
- **Evidence: the pick.**
  - lm2t X: (1.0,0.5) scores 2.8497 and (1.0,0.0) scores 2.8533, a 0.0036 margin on 2 seeds. The between-seed sd is 0.02–0.03.
  - (1.0,0.5) is the largest effective step in the grid. LM1 COVER at (1.0,0.5) already blew up on tuning seed 101 (4.147).
- **Evidence: what LM8 left out.** `prereg_lm8.md:47-49` dropped the smaller-step dev arms.
- **Parity with FedNova is fair.** Both used the same grid and seeds, and FedNova's grid is flat (2.996–3.009).
- **Fix (GPU, about 3 T4-h).** Run (1.0,0.0) and (0.3,0.5) on the 9 blown-up X seeds plus 5 normal seeds.

### E5. T = 40 is not converged, which inflates the H/S1 cost. The midway claim "(H, IID) ~0 at 120" is unsupported for IID.
- **Evidence: still falling at round 40.** Over the last 4 marks COVER is still dropping −0.032 per 10 rounds in X (FedNova −0.004), −0.021 in H and −0.017 in S1.
- **Evidence: H.** LM6 H goes from +0.019 at round 40 to +0.0005 at T = 120.
- **Evidence: S1.** LM6 never ran S1 at T = 120.
- **Fix.** Reword the midway report to "H ~0 at 120". GPU (about 6 d1-h): S1 at T = 120, 8 pairs.

### E6. Against FedNova, the X win is not built into the metric, but its size is.
- **Evidence: neither arm is favoured.** Both aggregate with uniform π, so F_π favours neither.
- **Evidence: the weighting.** F_π puts 40 % of the weight on the two weak domains, which hold 15 % of the data.
- **Evidence: n-weighted metric.** LM3 −0.044 (19/20); LM6 −0.085 (12/12). Pooled over all 60 X seeds it is mean +0.081 but median −0.056, because of the blow-ups.
- **Evidence: other metrics.** Client 0 is worse (+0.030) and client 2 is worse (+0.016). Accuracy improves by +1.6 points.
- **Fix (CPU).** Put a per-client and n-weighted table on the deck.

### E7. Blow-up accounting is inconsistent.
- **Evidence: LM3.** Its own file shows 2/20 D1 under the strict rule (`lm345_analysis.txt:6`), but `WORKLOG.md:316` says "LM3's 0/20 bad seeds".
- **Evidence: LM6.** X seed 114 is D1 and was not reported.
- **Evidence: precision.** In X, fp16 gives 10/50 D1 and bf16 3/52 (post hoc, confounded). In bf16, L still has 5/20.
- **Fix (CPU).** One D1 table for every campaign, with Clopper-Pearson CIs, plus a WORKLOG correction.

### E8. A zero-failure rule cannot show that blow-ups are gone.
- **Evidence.** P(0 of 20) is 0.67 at a true rate of 2 %, 0.36 at 5 % and 0.12 at 10 %. A 0/20 result bounds the rate only below 13.9 % (one-sided 95 %).
- **Changes a headline.** LM9 wording such as "removes blow-ups" would overreach. The LM9 outcome is pending fetch.
- **Fix.** Report the Clopper-Pearson upper bound. Pool SAFE2's D1 count over all five LM9 worlds (100 runs).

### E9. World design favours COVER.
- **Evidence: world Q.** Q (`fedlora_dc.py:44-46`) moves client 0 from 50 % to 60 % of the data, so it is nearly H.
- **Evidence: rank alignment.** In every world, data size, local steps, availability and crash rate are rank-aligned (`fedlora.py:42-49`), and the weak devices hold unique domains. That is COVER's best case.
- **Fix.** State this as a scope condition. GPU: an "X-perm" world with the budgets swapped, and a Q with client 0 at 80–90 % (about 4–5 T4-h each).

### E10. Forking paths in world choice.
- **Evidence.** QX was added after Q showed no separation; the LM9 swap of Q for L was disclosed.
- **Evidence.** L is essentially X plus one departure, so P4-X and P4-L are dependent and "two worlds" overstates the evidence.
- **Fix.** Report Q alongside X and L.

### E11. LM10's G_0 is ill-conditioned.
- **Evidence.** For FedAvg-n in X (LM1e), Σg ranges from −0.10 to +0.33 and G_0 from −55.2 to +0.84. On 3/10 seeds Σg < 0.
- **Evidence.** COVER's G_0 is about 0.006 because g_0 is small. A method that hurts client 0 therefore scores a "better" G_0.
- **Fix (CPU, before reading LM10).** Report the ratio of means, the median and the per-client g. Add min_k g_k as a secondary.

## LOW
- **E12. Multiplicity.**
  - About 41 decision rules and about 17 Wilcoxon tests; Holm is applied only within LM7 and within LM10.
  - Under a campaign-wide Bonferroni correction, LM7 P1-H fails. It is a practical null (−0.0017).
  - The X headlines survive.
- **E13. Seeds replicate optimisation noise, not data.**
  - X client 0 uses 2000 of its 2400 training sequences on every seed.
  - Test sets overlap by about 67 % across seeds.
- **E14. Process.**
  - LM3's analysis script was written after the run.
  - Tuning was done in fp16 on Kaggle, while LM3 ran in bf16 on d1.
  - FedAvg-n's "D1" in LM1e means its weak clients ended worse than untrained, not that it diverged.

## Discrepancies

| Claim | Status |
|---|---|
| −0.145, 19/20, CI [−0.167, −0.116]; −0.216 at T = 120; weak −0.387; worst client +0.004; H/S1 +0.025; LM8 −0.165 | match |
| LM7 +0.053, CI [−0.27, +0.38] | the number matches; the t-CI is the wrong method |
| Q PP2 10/10; L −0.124 | match, but leave out seeds 140–149 (E1) |
| midway "(H, IID) ~0 at 120" | **unsupported** for IID |
| `WORKLOG:316` "LM3's 0/20 bad seeds" | **contradicted** (2/20 strict) |

## What is solid
- **COVER beats tuned FedNova-clip in X, in location.**
  - LM3 19/20 and LM5 20/20.
  - LM7 and LM8 have medians −0.144 and −0.161, with HL CIs below 0. Pooled, it wins on 51/60 seeds.
  - It holds under the n-weighted metric for LM3 and LM6, under accuracy, and under Bonferroni.
  - It grows with training length.
- **Tuning parity with FedNova is fair.**
- **The weak-domain gain is real** (−0.39 at T = 40, −0.54 at T = 120).
- **COVER beats FedAvg-n even on FedAvg's own n-weighted objective** (dev seeds only).
- **Process:** md5-frozen code, fresh registered seeds, and failures reported as failures.
