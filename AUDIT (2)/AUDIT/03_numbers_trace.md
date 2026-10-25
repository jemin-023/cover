# Numerical trace

This report is backed by 4,455 independent aggregate rows and 1,496 paired metric rows in recomputed_aggregates.json/csv and recomputed_pairs.json/csv. Each pair includes actual seed IDs and every difference. The audit imports no project reducer or training module. Means and SDs were calculated anew from retained JSON/JSONL; text-only records are explicitly weaker evidence.

## Corrections that change a number or its interpretation

| Location | Reported | Audit | Verdict |
|---|---|---|---|
| SUBMISSION 3 gaps | .22 and .22 | .197 and .202 from displayed values, approximately .20 each | WRONG |
| SUBMISSION 5.5 fixed weak client | Improves every world; worst+.5–1.8 pts | IID client 4=-.39875 pts; worst=+.0825 pts. They are different quantities. | WRONG |
| GPT-2 uplink | 49k→295k | 61,440→368,640 for the implemented3 modules/layer | WRONG |
| HB fixed effective step | No horizon increase | R19→19.6667→19.9474 at beta 0/.5/.9 and alpha_eff*h=.1 | WRONG |
| ScoreboardC2 weights | p*tau*rho | tau*rho when rho already includesp | WRONG under defined rho |
| SUBMISSION 5.3 Delta heading | Delta F_pi vs COVER | Numbers are COVER minus comparator | CORRECT-BUT-IMPRECISE |
| LM1 p=.5 | Mean improvement / WIN | two-sidedp=.51883; literal mean/win rule passes, significant mean not shown | CORRECT-BUT-IMPRECISE |
| C3 memory-bound recommendation | Measured checkpointed equal-FLOP gain | Stored metrics reproduce, but checkpointing/memory/actual costs were not measured | UNSUPPORTED |
| README/SUBMISSION no LM run | No big-model evidence | Ten-seed GPT-2 X records exist; other real-device claims remain untested | WRONG / stale |
| E2–E4 | Historical diagnostic numbers | No separately retained underlying result files | UNVERIFIABLE |
| E5–E16 | Means, SDs and win claims | Mostly rounded text without per-seed records; cannot independently recompute all statistics | UNVERIFIABLE as raw statistics |

The guarded OFS mixture cost in L is .0217 (about 2 points), so that sentence is supported; the 3-point loss belongs to OFS alone, a different arm. The source +.08 guarded-L F_pi value also matches +.0842. These candidate discrepancies were checked and discarded.

## C2 and controls

| Comparison | Mean | Sample SD | Wins/n | one-sided t p |
|---|---|---|---|---|
| C2_S2 | -0.105291162 | 0.077686333 | 19/20 | 3.94315973e-06 |
| C2_REV | -0.139489964 | 0.071586472 | 20/20 | 2.30031567e-08 |
| C2_O | -0.118131723 | 0.121244029 | 19/20 | 0.000169542352 |
| C2_L | -0.064441590 | 0.055890604 | 18/20 | 2.80674553e-05 |
| C2_S1 | -0.007334999 | 0.013358035 | 13/20 | 0.0119314582 |
| C2_combined_FedNova+deep_minus_FedNova | -0.106838610 | 0.058069294 | 20/20 | 5.50604891e-08 |
| C2_combined_FedNova+deep_minus_top-half | -0.114840012 | 0.046793690 | 20/20 | 5.75853238e-10 |
| C2_combined_FedNova+deep_minus_top-double | -0.092047025 | 0.046605972 | 20/20 | 1.86861865e-08 |
| C2_combined_top-double_minus_FedNova | -0.014791585 | 0.024243153 | 16/20 | 0.00666948406 |
| C2_combined_full-same_minus_FedNova+deep | -0.005184201 | 0.026232296 | 13/20 | 0.19392198 |

## WP2b table reconstructed from JSON

| Arm | FpiS2 | FpiREV | FpiO | FpiL | worstS2 | mixtS2 |
|---|---|---|---|---|---|---|
| A5 | 1.753809 | 1.866147 | 1.762377 | 1.810570 | 0.291775 | 0.502414 |
| CHORUS | 1.710203 | 1.873588 | 1.715845 | 1.808641 | 0.309600 | 0.473015 |
| FINAL | 1.556359 | 1.726586 | 1.561107 | 1.681482 | 0.319937 | 0.498563 |
| FINAL-cap | 1.637608 | 1.639550 | 1.648430 | 1.738856 | 0.304525 | 0.514193 |
| FedAdam | 2.068714 | 2.107947 | 2.068427 | 2.069213 | 0.283400 | 0.532449 |
| FedAvg-n naive | 2.175924 | 2.271314 | 2.176592 | 2.181049 | 0.282287 | 0.531849 |
| FedAvg-unif naive | 1.912800 | 2.441187 | 1.913937 | 1.957061 | 0.291537 | 0.525822 |
| FedNova | 1.720146 | 1.880798 | 1.717363 | 1.793969 | 0.305663 | 0.478016 |
| MIFA | 1.710665 | 1.865708 | 1.710420 | 1.801316 | 0.312338 | 0.460157 |
| NoWeak | 1.847313 | 1.981834 | 1.847313 | 1.847313 | 0.283350 | 0.502781 |

Additional WP2a/M/M2 metrics, means, SDs and win counts are all present in the aggregate/pair files, identified by dataset and world. RequirementR2 compares NoWeak with FINAL/FedNova, R3 comparesO versusS2 and departed-client metrics inL. The next table recalculates these directly.

| Arm | Weak accuracy | NoWeak-arm Fpi | O-S2 Fpi | L client 4acc | L client 4CE | S2 client 0-worst gap |
|---|---|---|---|---|---|---|
| NoWeak | 0.362850 | 0.000000 | 0.000000 | 0.283350 | 3.170747 | 0.242138 |
| FedNova | 0.371369 | 0.127168 | -0.002782 | 0.279662 | 2.962853 | 0.197537 |
| FINAL | 0.404625 | 0.290954 | 0.004748 | 0.286275 | 2.806884 | 0.201825 |
| FedAvg-n naive | 0.367294 | -0.328610 | 0.000669 | 0.287200 | 3.735254 | 0.336800 |

## WP3 and slack

| World | Gain | Wins | Worst diff | Client4 diff | tau_low_end |
|---|---|---|---|---|---|
| W0_0 | -0.005376504 | 4 | 0.000825000 | -0.003987500 | 0.000274017395 |
| W0_0.15 | -0.002510713 | 3 | 0.006575000 | 0.004812500 | 0.000445417732 |
| W0_0.4 | 0.002510368 | 6 | 0.010900000 | 0.015262500 | 0.000868313147 |
| W0.1_0.15 | 0.000757301 | 6 | 0.010312500 | 0.010312500 | 0.000449373201 |
| W0.2_0.15 | 0.009716410 | 9 | 0.018000000 | 0.018000000 | 0.000491402946 |
| W0.3_0.15 | 0.002088825 | 6 | 0.010575000 | 0.010575000 | 0.000571423065 |
| W0.45_0.15 | 0.027061330 | 8 | 0.016212500 | 0.016212500 | 0.000647876806 |
| W0.6_0.15 | 0.050532442 | 10 | 0.005312500 | 0.007675000 | 0.000717060069 |

Dose Spearman=0.942857143; all-world tau Spearman=0.809523810; excludingW0_0.4=0.964285714. Slope/intercept=[51.57592262687636, -0.01818763388847436]. Excluding the high-top-dose world is a sensitivity analysis, not an improved confirmatory result.

| Net | World | Top slack | Deep slack | Positive/5 | Cosine | Residual |
|---|---|---|---|---|---|---|
| small | L | 0.225801 | 0.187528 | 3 | 0.896245 | 0.455663 |
| small | O | 0.192918 | 0.105800 | 4 | 0.703595 | 0.718778 |
| small | REV | 0.168641 | 0.106655 | 4 | 0.657338 | 0.796223 |
| small | S1 | 0.069499 | 0.040490 | 5 | 0.875099 | 0.551520 |
| small | S2 | 0.237996 | 0.095695 | 5 | 0.666887 | 0.653905 |
| deep | W0.1_0.15 | 0.205666 | 0.114750 | 5 | 0.907138 | 0.407818 |
| deep | W0.2_0.15 | 0.200113 | 0.105562 | 5 | 0.923037 | 0.382305 |
| deep | W0.3_0.15 | 0.193532 | 0.084326 | 5 | 0.906487 | 0.421185 |
| deep | W0.45_0.15 | 0.193619 | 0.100982 | 4 | 0.890920 | 0.464544 |
| deep | W0.6_0.15 | 0.186496 | 0.088120 | 5 | 0.869992 | 0.512957 |
| deep | W0_0 | 0.189500 | 0.104329 | 5 | 0.917101 | 0.402504 |
| deep | W0_0.15 | 0.204841 | 0.109864 | 5 | 0.852759 | 0.505335 |
| deep | W0_0.4 | 0.216500 | 0.124510 | 5 | 0.849378 | 0.524527 |

## C3 and LM1

| Comparison | Mean | Sample SD | Wins/n | two-sided t p |
|---|---|---|---|---|
| C3_S2 | -0.063244804 | 0.065323710 | 8/10 | 0.0135356991 |
| C3_REV | -0.070937210 | 0.051867774 | 8/10 | 0.00191935273 |
| C3_O | -0.077103277 | 0.081385037 | 8/10 | 0.0150559766 |
| C3_L | -0.032897103 | 0.073849952 | 9/10 | 0.192531835 |
| C3_S1 | -0.014414519 | 0.007199010 | 10/10 | 0.00013576634 |
| LM1_COVER_minus_FedNova_xent | -0.037081338 | 0.174652402 | 9/10 | 0.518825551 |
| LM1_COVER_minus_FedNova_weak | -0.229395284 | 0.264144032 | 9/10 | 0.0226142828 |
| LM1_COVER_minus_FedNova_worst | 0.139352714 | 0.139830204 | 0/10 | 0.0117096443 |
| LM1_COVER_minus_FedNova_mixt | 0.029634575 | 0.140512889 | 7/10 | 0.521544205 |

LM1 reported ±.175 is sampleSD. Its9/10 mean-loss wins are real; its .5 rounded p is the two-sided paired t-test. Token accuracy, worst CE and mixture CE must not be confused with the smallnet accuracy fields. lm_checks.json independently verifies each retained per-client CE against the last four stored evaluations.

## E1–E19 historical source register

| Experiment | Retained source under code/results | Verdict | Evidence limit |
|---|---|---|---|
| E1 | check_identities.txt | CORRECT-BUT-IMPRECISE | Identity residual2.5e-15, influence.9506, ceiling.402847, MSE.2632/.2741/.3115, Kalman.095125 are printed. Independent new algebra/KKT checks verify formulas, not the exact old random residuals. |
| E2 | WORKLOG only | UNVERIFIABLE | 2.39/2.36, .138/.258,9.78/3.38,4.49/3.20 have no separately retained v1 output. |
| E3 | WORKLOG only; later toy_sim_v3 is a changed implementation | UNVERIFIABLE | v2 was not separately logged. v3 cannot independently reproduce the earlier v2 results. |
| E4 | WORKLOG only | UNVERIFIABLE | Scratch diagnostic explicitly not kept:118–455 versus 1.57, .28→.40, and related calibration numbers cannot be recomputed. |
| E5 | toy_sim_v3.txt; diag_drift_v3.txt | UNVERIFIABLE | Rounded5-seed table traces .269/.353,.059/.258,.82/3.38,2.72/4.10,2.46/2.53; no seed rows for a fresh mean/SD calculation. |
| E6a | smallnet_e6a.txt | UNVERIFIABLE | Error.0321/.0827/.1243 rounds3.2/8.3/12.4%; mean accuracies trace. Three-seed means only. |
| E6b | smallnet_e6b.txt | UNVERIFIABLE | Five-arm table and central oracle trace; no per-seed arrays. Baselines here lack later tuned momentum. |
| E7 | check_identities.txt checks7–10 | CORRECT-BUT-IMPRECISE | Bounds/KKT independently rederived; original max residuals and selected random ratios are not theorem proofs. |
| E8 | smallnet_e6b_ablation.txt | UNVERIFIABLE | .327/.298 worst and 2.004/2.038 CE trace; c-factor inactive is supported by code/logs, but seed statistics cannot be recalculated. |
| E9 | check_identities.txt checks11–12 | CORRECT-BUT-IMPRECISE | Excess risk and L1 bounds independently rederived; proof sketch is correctly not claimed checked in this entry. |
| E10 | toy_sim_v4_departure.txt; smallnet_e10_departure.txt | UNVERIFIABLE | Departure toy and smallnet summaries exist; retained aggregates cannot independently verify every SD/win. |
| E11 | smallnet_e11_exit_summary.txt | UNVERIFIABLE | .282 plain and.286 curvature/exit c4 accuracies trace. No per-seed values; diagonalness is not a necessary condition for exact curvature transport. |
| E12 | smallnet_e12_hetero.txt; toy_sim_v5_hetero.txt | UNVERIFIABLE | Heteroscedastic trade-offs trace to aggregate text; no independent seed-level reduction possible. |
| E13 | smallnet_e13_function_space.txt | UNVERIFIABLE | .387 c4 and other-client cost trace; no independent seed-level reduction possible. |
| E14 | plan_e14_S2.txt; plan_e14_S1.txt; plan_e14_REV.txt | UNVERIFIABLE | A1–A5/CHORUS3-seed summaries trace; .365→.300 REV worst change is a text-level comparison. |
| E15 | adam_e15_diag.txt; adam_e15_fed_lr01.txt; adam_e15_fed_lr003.txt | UNVERIFIABLE | Local-Adam diagnostic summaries are archived, but not seed-level evaluation records. |
| E16 | ffa_e16.txt | UNVERIFIABLE | .484 FFA-grad versus.480 FedIT at tau50 traces to rounded summary; no general accuracy guarantee follows. |
| E17 | server_adam_e17.json | CORRECT-BUT-IMPRECISE | Independent aggregates and pair differences in later_baseline_pairs.json; compare correct target/configuration and retain exploratory status. |
| E18 | server_mom_e18.json | CORRECT-BUT-IMPRECISE | Independent reductions confirm stronger momentum baselines; exact table reconstructed in aggregate/pair artifacts. |
| E19 | e19_OL.json | CORRECT-BUT-IMPRECISE | Independent per-world/per-arm aggregates and paired differences in recomputed_pairs.json; outage/departure scope only. |

UNVERIFIABLE here does not mean the displayed number is contradicted: it means a rounded aggregate cannot meet the requested independent per-seed recomputation standard. Historical txt files were read, their printed values traced, and their absence of seed-level outputs recorded. “Earlier runs reproduce bit for bit” is not established by this audit.

## Exhaustive numerical source-line and scoreboard inventory

numbers_line_inventory.json/csv retains every nonempty line containing a numeric token in the requested SUBMISSION sections 1,3,5.1–5.7,6 and the WORKLOG scoreboard, plus the detailedC23–C31 rows. Each row includes exact source line number/text, all numeric tokens, a verdict, evidence pointer and proposed replacement or uncertainty note. Section identifiers, arm names and seed ranges are retained rather than silently discarded. Rows are grouped claims, not independent hypotheses. Their counts must not be added to the main ledger counts, because they duplicate the same evidence.

| Source:line | Section | Claim ID | Verdict | Text |
|---|---|---|---|---|
| SUBMISSION.md:7 | 1 | A07-C7.1a | WRONG | ## 1. Problem and plain-language summary |
| SUBMISSION.md:10 | 1 | A07-C7.1a | WRONG | data-rich device cannot quietly dominate. Minimum viable: 3–5 simulated nodes with different data and compute; show |
| SUBMISSION.md:22 | 1 | A07-C7.1a | WRONG | at a small worst-client cost when budgets are tiny (§5.7). We also tested |
| SUBMISSION.md:26 | 1 | N-C2 | CORRECT | On a 3-layer numpy testbed, COVER lowers the target loss in every heterogeneous world, by 0.11–0.16 nats against the |
| SUBMISSION.md:27 | 1 | A07-C7.1a | WRONG | strongest tuned baseline (pre-registered; 10/10 and 18–20/20 seeds). Mixture accuracy also rises against that baseline; |
| SUBMISSION.md:28 | 1 | A07-C7.1a | WRONG | naive FedAvg keeps 2–3 more points of mixture accuracy only by serving the data-rich client. On a 6-layer net the gain |
| SUBMISSION.md:29 | 1 | A07-C7.1a | WRONG | grows with how much the clients differ in the lower layers (up to 0.05 nats), and it is about zero but harmless when they |
| SUBMISSION.md:57 | 3 | N-WP2 | CORRECT-BUT-IMPRECISE | ## 3. Requirements → measured numbers |
| SUBMISSION.md:58 | 3 | N-WP2 | CORRECT-BUT-IMPRECISE | Source: the WP2b table (FFA adapter, seeds 40–49, `results/wp2_table_analysis.txt`) and `results/r4_weights.txt`. S2 unless |
| SUBMISSION.md:63 | 3 | N-WP2 | CORRECT-BUT-IMPRECISE |  /  **R2** weak devices *meaningfully* contribute  /  weak devices' own accuracy (excluding them entirely: 0.363)  /  0.371 (+0.8 pts)  /  **0.405 (+4.2 pts)**  /  0.367  /  |
| SUBMISSION.md:64 | 3 | N-WP2 | CORRECT-BUT-IMPRECISE |  /   /  F_π gain from having the weak devices at all (NoWeak − arm)  /  0.127 nats  /  **0.291 nats (10/10)**  /  —  /  |
| SUBMISSION.md:65 | 3 | N-WP2 | CORRECT-BUT-IMPRECISE |  /   /  weak devices' share of the lower-layer objective (target 0.40)  /  **0**  /  0.22  /  0  /  |
| SUBMISSION.md:66 | 3 | N-WP2 | CORRECT-BUT-IMPRECISE |  /  **R3** stable under mid-run dropout  /  F_π change with client 4 offline for rounds 60–110 (O − S2, same seeds)  /  −0.003  /  +0.005  /  —  /  |
| SUBMISSION.md:67 | 3 | N-WP2 | CORRECT-BUT-IMPRECISE |  /   /  departed client's accuracy / cross-entropy (L)  /  0.280 / 2.96  /  0.286 / **2.81** (xent better 9/10)  /  0.287 / 3.74  /  |
| SUBMISSION.md:68 | 3 | N-WP2 | CORRECT-BUT-IMPRECISE |  /   /  partial work used (crashed device with ≥ 1 step still counts)  /  yes  /  yes  /  no  /  |
| SUBMISSION.md:69 | 3 | N-WP2 | CORRECT-BUT-IMPRECISE |  /  **R4** data-rich device can't quietly dominate  /  data-rich client's objective weight (target 0.20)  /  0.29 top / 0.39 lower  /  **0.30 in every block**  /  0.82  /  |
| SUBMISSION.md:70 | 3 | N-gap | WRONG |  /   /  its accuracy vs the worst client's (gap)  /  0.503 vs 0.306 (0.22)  /  0.522 vs 0.320 (0.22)  /  0.619 vs 0.282 (**0.34**)  /  |
| SUBMISSION.md:71 | 3 | N-WP2 | CORRECT-BUT-IMPRECISE |  /  overall  /  target loss F_π (uniform mean cross-entropy)  /  1.720  /  **1.556** (−0.164, 10/10)  /  2.176  /  |
| SUBMISSION.md:79 | 3 | N-WP2 | CORRECT-BUT-IMPRECISE |   depth channel, where top-only training hands the strong devices 100 % of the lower layers (Corollary 2d). The |
| SUBMISSION.md:120 | 5.1 | N-C2 | CORRECT | ### 5.1 Equal-compute coverage: pre-registered confirmatory run C2 (seeds 20–39) → **WIN** |
| SUBMISSION.md:121 | 5.1 | N-C2 | CORRECT | `results/confirm_c2_analysis.txt`. deep = weak devices run ⌊s/2⌋ full-depth steps instead of s top-only steps (equal |
| SUBMISSION.md:122 | 5.1 | N-C2 | CORRECT | FLOPs: 12.5k vs 6.2k MAC per sample-step). |
| SUBMISSION.md:124 | 5.1 | N-C2 | CORRECT |  /  world  /  ΔF_π (deep − FedNova), 20 seeds  /  Δ mixture acc  /  Δ worst-client acc  /  |
| SUBMISSION.md:126 | 5.1 | N-C2 | CORRECT |  /  S2  /  **−0.105 ± 0.078 (19/20)**  /  +0.010  /  **+0.013 (19/20)**  /  |
| SUBMISSION.md:127 | 5.1 | N-C2 | CORRECT |  /  REV  /  **−0.140 ± 0.072 (20/20)**  /  +0.009  /  −0.002 (10/20)  /  |
| SUBMISSION.md:128 | 5.1 | N-C2 | CORRECT |  /  O  /  **−0.118 ± 0.121 (19/20)**  /  +0.010  /  **+0.014 (17/20)**  /  |
| SUBMISSION.md:129 | 5.1 | N-C2 | CORRECT |  /  L  /  **−0.064 ± 0.056 (18/20)**  /  +0.007  /  +0.006 (13/20)  /  |
| SUBMISSION.md:130 | 5.1 | N-C2 | CORRECT |  /  S1 (IID)  /  −0.007 (13/20)  /  +0.002  /  +0.002 (harmless)  /  |
| SUBMISSION.md:131 | 5.1 | N-C2 | CORRECT |  /  all four heterogeneous worlds, per seed  /  **−0.107 ± 0.058, 20/20, t-test p = 5.5e-8**  /   /   /  |
| SUBMISSION.md:133 | 5.1 | N-C2 | CORRECT | **Controls (is it really coverage?), cross-world, 20 seeds:** |
| SUBMISSION.md:137 | 5.1 | N-C2 | CORRECT |  /  deep − top-only with ⌊s/2⌋ steps  /  same step count, no coverage  /  −0.115 (20/20)  /  |
| SUBMISSION.md:138 | 5.1 | N-C2 | CORRECT |  /  deep − top-only with 2s steps  /  twice deep's compute, no coverage  /  −0.092 (20/20)  /  |
| SUBMISSION.md:139 | 5.1 | N-C2 | CORRECT |  /  top-only 2s − top-only s  /  more top-only compute  /  −0.015 (Thm 7.1: steps don't remove the floor)  /  |
| SUBMISSION.md:140 | 5.1 | N-C2 | CORRECT |  /  full depth with s steps − deep  /  twice the compute, with coverage  /  −0.005 (13/20)  /  |
| SUBMISSION.md:142 | 5.1 | N-C2 | CORRECT | The previous confirmatory run C1 (seeds 10–19) had missed its per-world bar in L (7/10). D1 diagnosed this as a smaller |
| SUBMISSION.md:143 | 5.1 | P-prereg | UNVERIFIABLE | effect: once the unique client leaves, only one weak client is left to cover. At that effect size the bar had 62 % |
| SUBMISSION.md:144 | 5.1 | P-prereg | UNVERIFIABLE | power. On C2's fresh seeds L passes (8/10, and 18/20). Every client's cross-entropy improves in every heterogeneous |
| SUBMISSION.md:147 | 5.2 | N-WP2 | CORRECT-BUT-IMPRECISE | ### 5.2 Guarded cross-block borrowing (WP2a, seeds 40–49) → guard WORKS; borrowing is a TRADE-OFF that does not transfer |
| SUBMISSION.md:149 | 5.2 | N-WP2 | CORRECT-BUT-IMPRECISE | top-only client's lower-block offset with a ridge map), with and without the cross-fitted R² > 0 guard: |
| SUBMISSION.md:153 | 5.2 | N-WP2 | CORRECT-BUT-IMPRECISE |  /  OFS+CK, unguarded (C1's arm)  /  +1.3  /  +1.1  /  +2.9  /  **−1.1**  /  +0.09 / +0.12 / +0.09 / +0.11  /  |
| SUBMISSION.md:154 | 5.2 | N-WP2 | CORRECT-BUT-IMPRECISE |  /  **OFS+CK, guarded**  /  **+1.4 (8/10)**  /  **+1.0 (9/10)**  /  **+3.4 (8/10)**  /  **−0.0**  /  +0.08 / +0.04 / +0.09 / +0.08  /  |
| SUBMISSION.md:155 | 5.2 | N-WP2 | CORRECT-BUT-IMPRECISE |  /  borrowing on plain FedNova (guarded or not)  /  ≈ 0  /  ≈ 0  /  ≈ 0  /  ≈ 0  /  ≤ +0.008  /  |
| SUBMISSION.md:159 | 5.2 | N-WP2 | CORRECT-BUT-IMPRECISE | combination costs 0.04–0.09 nats of F_π and 2 pts of mixture accuracy in L. On the FFA adapter with a memory-bound |
| SUBMISSION.md:160 | 5.2 | N-WP2 | CORRECT-BUT-IMPRECISE | device it did not help at all (§5.4). Borrowing is therefore **not** part of the recommended scheme. |
| SUBMISSION.md:162 | 5.3 | N-WP2 | CORRECT-BUT-IMPRECISE | ### 5.3 The whole scheme against every baseline (WP2b, FFA-LoRA adapter, seeds 40–49) → pre-registered H7 **MET** |
| SUBMISSION.md:163 | 5.3 | N-WP2 | CORRECT-BUT-IMPRECISE | `results/wp2_table_analysis.txt`. Mean over 10 paired seeds. Every arm except the naive ones has its own tuned server |
| SUBMISSION.md:168 | 5.3 | N-WP2 | CORRECT-BUT-IMPRECISE |  /  **COVER (FINAL)**  /  **1.556**  /  1.727  /  **1.561**  /  **1.682**  /  **0.320**  /  0.499  /  —  /  |
| SUBMISSION.md:169 | 5.3 | N-WP2 | CORRECT-BUT-IMPRECISE |  /  FedNova-unif + momentum (top-only)  /  1.720  /  1.881  /  1.717  /  1.794  /  0.306  /  0.478  /  −0.11 to −0.16 (10/10 each)  /  |
| SUBMISSION.md:170 | 5.3 | N-WP2 | CORRECT-BUT-IMPRECISE |  /  CHORUS + momentum  /  1.710  /  1.874  /  1.716  /  1.809  /  0.310  /  0.473  /  −0.13 to −0.15 (10/10)  /  |
| SUBMISSION.md:171 | 5.3 | N-WP2 | CORRECT-BUT-IMPRECISE |  /  MIFA + momentum  /  1.711  /  1.866  /  1.710  /  1.801  /  0.312  /  0.460  /  −0.12 to −0.15 (10/10)  /  |
| SUBMISSION.md:172 | 5.3 | N-WP2 | CORRECT-BUT-IMPRECISE |  /  A5 cap + step-norm + momentum (PROJECT_PLAN)  /  1.754  /  1.866  /  1.762  /  1.811  /  0.292  /  0.502  /  −0.13 to −0.20 (10/10)  /  |
| SUBMISSION.md:173 | 5.3 | N-WP2 | CORRECT-BUT-IMPRECISE |  /  FedAdam  /  2.069  /  2.108  /  2.068  /  2.069  /  0.283  /  0.532  /  −0.38 to −0.51 (10/10)  /  |
| SUBMISSION.md:174 | 5.3 | N-WP2 | CORRECT-BUT-IMPRECISE |  /  FedAvg-uniform, naive  /  1.913  /  2.441  /  1.914  /  1.957  /  0.292  /  0.526  /  −0.28 to −0.71 (10/10)  /  |
| SUBMISSION.md:175 | 5.3 | N-WP2 | CORRECT-BUT-IMPRECISE |  /  FedAvg (data-weighted), naive  /  2.176  /  2.271  /  2.177  /  2.181  /  0.282  /  0.532  /  −0.50 to −0.62 (10/10)  /  |
| SUBMISSION.md:176 | 5.3 | N-WP2 | CORRECT-BUT-IMPRECISE |  /  COVER with capped π (FINAL-cap)  /  1.638  /  **1.640**  /  1.648  /  1.739  /  0.305  /  0.514  /  −0.06 to −0.09, but **+0.087 in REV (0/10)**  /  |
| SUBMISSION.md:180 | 5.3 | N-WP2 | CORRECT-BUT-IMPRECISE | - Worst-client accuracy: COVER is the best or within 1 pt of the best in every world. The exception is L, where MIFA's |
| SUBMISSION.md:181 | 5.3 | N-WP2 | CORRECT-BUT-IMPRECISE |   memory keeps the departed client 1.2 pts better at a cost of 5 pts of mixture accuracy. |
| SUBMISSION.md:182 | 5.3 | N-WP2 | CORRECT-BUT-IMPRECISE | - Naive FedAvg and FedAdam have 2–3 pts more mixture accuracy. They get it by serving the data-rich client (0.62 vs |
| SUBMISSION.md:183 | 5.3 | N-WP2 | CORRECT-BUT-IMPRECISE |   0.52), which is the dominance R4 rules out. |
| SUBMISSION.md:184 | 5.3 | N-WP2 | CORRECT-BUT-IMPRECISE | - COVER's REV jitter is higher (0.028 vs 0.007). |
| SUBMISSION.md:185 | 5.3 | N-WP2 | CORRECT-BUT-IMPRECISE | - S1 (IID): COVER 0.959 vs FedNova 0.969 F_π; worst-client +0.6 pts. Harmless. |
| SUBMISSION.md:187 | 5.4 | N-WP2 | CORRECT-BUT-IMPRECISE | ### 5.4 A memory-bound weak device (world M: client 4 can never go full depth) → borrowing on FedNova adds **nothing** |
| SUBMISSION.md:188 | 5.4 | N-WP2 | CORRECT-BUT-IMPRECISE | Pre-registered H8 NOT MET. COVER = deep for client 3 + guarded borrowing for client 4: F_π 1.664. Without borrowing: |
| SUBMISSION.md:189 | 5.4 | N-WP2 | CORRECT-BUT-IMPRECISE | 1.668 (Δ −0.004, 5/10; worst-client Δ −0.000). Against FedNova (1.720), covering only the one FLOP-bound weak device |
| SUBMISSION.md:190 | 5.4 | N-WP2 | CORRECT-BUT-IMPRECISE | still gains −0.057 (9/10), about a third of the full gain. Thm 7.1 predicts this, since one Out client remains. The |
| SUBMISSION.md:191 | 5.4 | N-WP2 | CORRECT-BUT-IMPRECISE | OFS-based worst-client mode of §5.2 was also tested here (pre-registered H8′). It does **not** transfer: worst-client |
| SUBMISSION.md:192 | 5.4 | N-WP2 | CORRECT-BUT-IMPRECISE | +0.1 pts (5/10), F_π +0.035 (3/10), mixture −1.8 pts. For memory-bound devices the recommended path is therefore |
| SUBMISSION.md:193 | 5.4 | N-WP2 | CORRECT-BUT-IMPRECISE | activation checkpointing, which does work (§5.7). |
| SUBMISSION.md:195 | 5.5 | N-WP3 | CORRECT-BUT-IMPRECISE | ### 5.5 Does it matter on a deeper net? Dose-response in lower-layer heterogeneity (WP3) → all pre-registered criteria MET |
| SUBMISSION.md:196 | 5.5 | N-WP3 | CORRECT-BUT-IMPRECISE | `results/wp3_analysis.txt`. A 6-layer MLP (10.4k weights, FFA adapters). Client teachers are shifted by `dose_low` in |
| SUBMISSION.md:197 | 5.5 | N-WP3 | CORRECT-BUT-IMPRECISE | layers 0–3 and `dose_top` in layers 4–5. Weak devices train the top two layers. G = gain of coverage in F_π (nats), |
| SUBMISSION.md:198 | 5.5 | N-WP3 | CORRECT-BUT-IMPRECISE | 10 paired seeds. |
| SUBMISSION.md:200 | 5.5 | N-WP3 | CORRECT-BUT-IMPRECISE |  /  world  /  IID  /  top only (0.15)  /  top only (0.4)  /  low 0.1  /  low 0.2  /  low 0.3  /  low 0.45  /  low 0.6  /  |
| SUBMISSION.md:202 | 5.5 | N-WP3 | CORRECT-BUT-IMPRECISE |  /  G  /  −0.005  /  −0.003  /  +0.003  /  +0.001  /  +0.010 (9/10)  /  +0.002  /  **+0.027 (8/10)**  /  **+0.051 (10/10)**  /  |
| SUBMISSION.md:203 | 5.5 | N-WP3 | CORRECT-BUT-IMPRECISE |  /  Δ worst-client (pts)  /  +0.1  /  +0.7 (9/10)  /  +1.1 (9/10)  /  +1.0 (9/10)  /  +1.8 (10/10)  /  +1.1 (9/10)  /  +1.6 (9/10)  /  +0.5  /  |
| SUBMISSION.md:204 | 5.5 | N-WP3 | CORRECT-BUT-IMPRECISE |  /  τ_low² at end of top-only training  /  2.7e-4  /  4.5e-4  /  8.7e-4  /  4.5e-4  /  4.9e-4  /  5.7e-4  /  6.5e-4  /  7.2e-4  /  |
| SUBMISSION.md:206 | 5.5 | N-WP3 | CORRECT-BUT-IMPRECISE | - The gain rises with lower-layer heterogeneity: Spearman 0.94 with the dose, and 0.81 with the measured τ_low² (0.96 |
| SUBMISSION.md:208 | 5.5 | N-WP3 | CORRECT-BUT-IMPRECISE |   G ≈ −0.018 + 52·τ_low², positive above τ_low² ≈ 3.5e-4. That is the small cost of halving the top steps at low |
| SUBMISSION.md:209 | 5.5 | N-WP3 | CORRECT-BUT-IMPRECISE |   heterogeneity, as predicted by Prop 7.3. |
| SUBMISSION.md:210 | 5.5 | N-WP3-client | WRONG | - The unique weak device's accuracy improves in every world (worst-client +0.5 to +1.8 pts), including top-only |
| SUBMISSION.md:212 | 5.5 | N-WP3 | CORRECT-BUT-IMPRECISE | - The gains are about 3× smaller than on the 3-layer net. A top-only shift creates lower-block gradient heterogeneity |
| SUBMISSION.md:213 | 5.5 | N-WP3 | CORRECT-BUT-IMPRECISE |   that coverage cannot remove (W0_0.4), so τ_low² alone over-predicts. |
| SUBMISSION.md:215 | 5.6 | N-slack | OVERSTATED | ### 5.6 The floor in loss units (Prop 7.6, WP3b) → identity holds approximately; the slack does NOT predict the gain |
| SUBMISSION.md:218 | 5.6 | N-slack | OVERSTATED |   (cosine 0.66–0.92), as Prop 7.6's identity says. |
| SUBMISSION.md:219 | 5.6 | N-slack | OVERSTATED | - Top-only also leaves more lower-block slack, i.e. loss removable by re-fitting only the lower layers: 0.17–0.24 vs |
| SUBMISSION.md:220 | 5.6 | N-slack | OVERSTATED |   0.08–0.19 nats (6-layer: 4–5/5 seeds in every world; 3-layer: L only 3/5). |
| SUBMISSION.md:221 | 5.6 | N-slack | OVERSTATED | - But the slack difference is about 0.09 nats in every 6-layer world, IID included. It does not track the realised |
| SUBMISSION.md:222 | 5.6 | N-slack | OVERSTATED |   gain (Spearman −0.02; pre-registered ≥ 0.7, NOT MET). Top-only lower blocks are simply less optimised (3 of 5 clients |
| SUBMISSION.md:224 | 5.6 | N-slack | OVERSTATED | - The measured τ_low² of §5.5 is the better predictor. A good loss-unit predictor of the gain is still open. |
| SUBMISSION.md:228 | 5.7 | N-C3 | CORRECT-BUT-IMPRECISE | ### 5.7 Memory-bound devices via activation checkpointing (C3, fresh seeds 50–59) → pre-registered H9 **MET** |
| SUBMISSION.md:229 | 5.7 | N-C3 | CORRECT-BUT-IMPRECISE | `results/confirm_c3_analysis.txt`. A checkpointed full-depth step costs ≈ 18.1k MAC/sample (one extra forward) vs 6.2k |
| SUBMISSION.md:230 | 5.7 | N-C3 | CORRECT-BUT-IMPRECISE | top-only. So a weak device runs ⌊0.343·s + u⌋ full-depth steps (u uniform), with equal *expected* FLOPs. |
| SUBMISSION.md:234 | 5.7 | N-C3 | CORRECT-BUT-IMPRECISE |  /  S2  /  **−0.063 (8/10)**  /  +1.8 pts  /  **−1.0 pts (3/10)**  /  −0.100 (9/10)  /  |
| SUBMISSION.md:235 | 5.7 | N-C3 | CORRECT-BUT-IMPRECISE |  /  REV  /  **−0.071 (8/10)**  /  +0.1  /  +0.2  /  −0.099 (10/10)  /  |
| SUBMISSION.md:236 | 5.7 | N-C3 | CORRECT-BUT-IMPRECISE |  /  O  /  **−0.077 (8/10)**  /  +2.6 pts  /  **−1.2 pts (3/10)**  /  −0.127 (8/10)  /  |
| SUBMISSION.md:237 | 5.7 | N-C3 | CORRECT-BUT-IMPRECISE |  /  L  /  **−0.033 (9/10)**  /  +0.8 pts  /  +0.1  /  −0.040 (8/10)  /  |
| SUBMISSION.md:241 | 5.7 | N-WP3-client | WRONG | - The price: with a 2-step budget the unique weak device skips about 31 % of its rounds, and worst-client accuracy |
| SUBMISSION.md:242 | 5.7 | N-C3 | CORRECT-BUT-IMPRECISE |   drops about 1 pt in S2 and O. For very small budgets this is a worst-client trade-off. |
| SUBMISSION.md:245 | 6 | N-WP2 | CORRECT-BUT-IMPRECISE | ## 6. Claims table |
| SUBMISSION.md:248 | 6 | A03-L1.1 | CORRECT |  /  1  /  FedAvg's effective objective weights ∝ p_k τ_k ρ_k (≈ quadratic in data share)  /  proved; verified  /  `02_math/02` Thm 2; E1, E3  /  |
| SUBMISSION.md:249 | 6 | A02-C2d | CORRECT-BUT-IMPRECISE |  /  2  /  Top-only training gives strong devices 100 % of the lower-block objective (5th quiet channel)  /  proved; measured  /  `02` Cor 2d; `results/r4_weights.txt`  /  |
| SUBMISSION.md:250 | 6 | A07-T7.1 | OVERSTATED |  /  3  /  Coverage floor for every coverage-restricted rule, incl. FedNova + any per-block server optimizer  /  proved; verified [1a–c]  /  `02_math/07` Thm 7.1; `check_07_coverage.txt`  /  |
| SUBMISSION.md:251 | 6 | A07-T7.1prime | OVERSTATED |  /  4  /  Floor for every rule given the allocation: Σ_Out π² tr Σ_{b\ / t}  /  proved; verified [6]  /  Thm 7.1′  /  |
| SUBMISSION.md:252 | 6 | A07-T7.2 | CORRECT-BUT-IMPRECISE |  /  5  /  Borrowing attains Thm 7.1′, cutting the floor by (1 − R²)  /  proved (known Σ); verified [2a,b]  /  Thm 7.2  /  |
| SUBMISSION.md:253 | 6 | A07-P7.4 | CORRECT-BUT-IMPRECISE |  /  6  /  Finite-n plug-in risk (1−R²)(n−1)/(n−r−1); borrow iff R² > r/(n−1)  /  proved (reduction to Belkin–Hsu–Xu); verified [5a,b]  /  Prop 7.4  /  |
| SUBMISSION.md:254 | 6 | A07-P7.5-interpretation | WRONG |  /  7  /  Equal-compute crossover R*; heavy-ball horizon R_HB; momentum does not lengthen it at fixed α_eff  /  proved; verified [3], [4a–c]  /  Props 7.3, 7.5  /  |
| SUBMISSION.md:255 | 6 | N-slack | OVERSTATED |  /  8  /  Slack identity at the top-only fixed point (loss-unit floor)  /  proved (smoothness/PL); identity holds approx. (cos 0.66–0.92); as a *predictor* of the gain ❌ (Q2 NOT MET)  /  Prop 7.6; WP3b; `results/floor_slack_*.txt`  /  |
| SUBMISSION.md:256 | 6 | N-C2 | CORRECT |  /  9  /  Equal-FLOP coverage lowers F_π in every heterogeneous world (3-layer testbed)  /  **measured, pre-registered WIN** (20 seeds, 20/20, p = 5.5e-8)  /  C2; `confirm_c2_analysis.txt`  /  |
| SUBMISSION.md:257 | 6 | D-cost | OVERSTATED |  /  10  /  The gain is coverage, not step count or extra compute  /  measured (controls, 20/20 each)  /  C2 K-a, K-b, K-c  /  |
| SUBMISSION.md:258 | 6 | N-WP2 | CORRECT-BUT-IMPRECISE |  /  11  /  The whole scheme beats every baseline on F_π (S2/REV/O/L), mixture up vs FedNova  /  **measured, pre-registered H7 MET** (10/10 each)  /  WP2b; `wp2_table_analysis.txt`  /  |
| SUBMISSION.md:259 | 6 | N-WP2 | CORRECT-BUT-IMPRECISE |  /  12  /  Guard removes borrowing's REV harm and keeps its worst-client gain  /  measured, H5 MET on the core testbed; still a TRADE-OFF on F_π; does **not** transfer to FFA + memory-bound device (H8′ NOT MET)  /  WP2a, WP2b M2  /  |
| SUBMISSION.md:260 | 6 | N-WP2 | CORRECT-BUT-IMPRECISE |  /  13  /  Borrowing on plain FedNova helps (H6, H8)  /  ❌ NO BENEFIT (inert)  /  WP2a, WP2b world M  /  |
| SUBMISSION.md:261 | 6 | N-WP3 | CORRECT-BUT-IMPRECISE |  /  14  /  Coverage's gain scales with lower-layer heterogeneity on a deeper net, vanishes without it, is harmless  /  measured, all 4 pre-registered criteria MET (Spearman 0.94 dose, 0.81 τ)  /  WP3; `wp3_analysis.txt`  /  |
| SUBMISSION.md:262 | 6 | N-R4 | CORRECT-BUT-IMPRECISE |  /  15  /  R3 (dropout robustness) is a contribution of ours  /  ❌ no: inherited from FedNova + momentum  /  WP2b R3 rows  /  |
| SUBMISSION.md:263 | 6 | N-E17E19 | CORRECT-BUT-IMPRECISE |  /  16  /  CHORUS beats a tuned FedNova + momentum  /  ❌ (ties F_π, loses worst-client)  /  E18, E19, C1, WP2b  /  |
| SUBMISSION.md:264 | 6 | N-K13 | CORRECT-BUT-IMPRECISE |  /  17  /  Optimizer-invariant pooling (I4) beats FedNova + momentum  /  ❌ killed (toy)  /  K13  /  |
| SUBMISSION.md:265 | 6 | N-stale | WRONG |  /  18  /  τ_low² is large enough on real LMs for the gain to matter  /  **unverified** (no big-model runs)  /  §8  /  |
| SUBMISSION.md:266 | 6 | D-ckpt | UNSUPPORTED |  /  19  /  Memory-bound devices can be covered via activation checkpointing at equal expected FLOPs  /  **measured, pre-registered H9 MET** (F_π −0.03 to −0.08, 8–9/10); worst-client −1 pt in S2/O  /  C3; `confirm_c3_analysis.txt`  /  |
| WORKLOG.md:17 | scoreboard C2 | A02-T2 | OVERSTATED |  /  C2  /  "Quiet dominance": FedAvg effective weights ∝ `p_k τ_k ρ_k` (≈ quadratic in data share)  /  ✅ verified analytically + in toy (0.82 weight from 0.50 data)  /  E1, E3  /  |
| WORKLOG.md:18 | scoreboard C3 | A02-C2b | CORRECT |  /  C3  /  Uniform weights alone do **not** fix dominance (step-count bias remains)  /  ✅ toy: FedAvg-unif still gives 0.62 to the strong client  /  E3  /  |
| WORKLOG.md:19 | scoreboard C4 | A03-C3.4 | OVERSTATED |  /  C4  /  EB weights = Donahue–Kleinberg fine-grained optimal weights  /  ✅ exact (1e-17)  /  E1  /  |
| WORKLOG.md:20 | scoreboard C5 | A03-C3.3 | CORRECT-BUT-IMPRECISE |  /  C5  /  Influence ceiling: a client's weight saturates as its data → ∞  /  ✅ closed form matches (0.4028)  /  E1  /  |
| WORKLOG.md:21 | scoreboard C6 | A03-T3.1 | OVERSTATED |  /  C6  /  EB is MMSE for the π-target under the hierarchical model  /  ✅ Monte Carlo: 0.263 vs 0.274 (fixed effects) vs 0.312 (naive)  /  E1  /  |
| WORKLOG.md:22 | scoreboard C7 | N-E1E16 | UNVERIFIABLE |  /  C7  /  Memory is essential (without it, participation bias returns)  /  ✅ toy: CHORUS-noMem ≈ FedNova-π (dist 1.25 vs 1.21); small net: worst 0.298 vs 0.327, xent 2.038 vs 2.004  /  E3, E5, E8  /  |
| WORKLOG.md:23 | scoreboard C8 | N-E1E16 | UNVERIFIABLE |  /  C8  /  CHORUS hits the target weights π and beats MIFA on accuracy + stability  /  ✅ toy v3: dist 0.269 vs 0.353, jitter 0.059 vs 0.258, fitted weights ≈ π  /  E5  /  |
| WORKLOG.md:24 | scoreboard C9 | N-E1E16 | UNVERIFIABLE |  /  C9  /  Staleness-aware memory reduces outage shock vs MIFA  /  ✅ toy v3: 0.82 vs 3.38 (late), 2.72 vs 4.10 (early)  /  E5  /  |
| WORKLOG.md:25 | scoreboard C10 | A03-L5.1 | CORRECT-BUT-IMPRECISE |  /  C10  /  Optimizer-aware noise factor `c = η_eff μ/2` improves on per-round EB  /  ⚠️ **not shown** — tied on the toy; on the small net c saturates at 1, so the test is vacuous  /  E5, E8  /  |
| WORKLOG.md:26 | scoreboard C11 | N-E1E16 | UNVERIFIABLE |  /  C11  /  Departed clients are forgotten gracefully  /  ❌ **not observed** — slow late-stage motion keeps stale memory accurate, so CHORUS behaves like MIFA (2.46 vs 2.53 to the remaining-client target)  /  E5  /  |
| WORKLOG.md:27 | scoreboard C12a | N-E1E16 | UNVERIFIABLE |  /  C12a  /  FedIT error grows with local steps on a nonlinear net  /  ✅ 3.2% → 8.3% → 12.4% (τ = 5/20/50)  /  E6a  /  |
| WORKLOG.md:28 | scoreboard C12b | N-E1E16 | UNVERIFIABLE |  /  C12b  /  Exact aggregation improves accuracy  /  ❌ not on the small net (FedEx ≈ FedIT); core trails LoRA r=4 on capacity. **Capacity gap closed** by FFA-grad (B trainable, A = gradient-SVD basis): exact *and* ≥ FedIT (0.484 vs 0.480 at τ=50)  /  E6a, E16  /  |
| WORKLOG.md:29 | scoreboard C12c | N-E1E16 | UNVERIFIABLE |  /  C12c  /  CHORUS beats baselines on the target objective on a nonlinear net  /  ⚠️ **superseded by C22**: ✅ vs baselines *without* a server optimizer (best xent, worst-client acc, jitter; E6b, 3 seeds). Against FedNova + tuned server momentum it only ties on xent and loses worst-client  /  E6b, E18  /  |
| WORKLOG.md:30 | scoreboard C13 | A04-T4 | CORRECT-BUT-IMPRECISE |  /  C13  /  Influence factorisation / ceiling / BLUP form / dropout perturbation bound  /  ✅ exact (1e-17) and bound ratio ≤ 0.83  /  E7  /  |
| WORKLOG.md:31 | scoreboard C14 | A04-T3ab | CORRECT |  /  C14  /  Excess-risk identity; misweighting ≤ 2 × delegated mass  /  ✅ 1e-15; ratio ≤ 0.84  /  E9  /  |
| WORKLOG.md:32 | scoreboard C15 | A04-T5 | OVERSTATED |  /  C15  /  Non-convex convergence with a vanishing floor (Thm 5)  /  ⚠️ proof sketch only, not checked line by line  /  —  /  |
| WORKLOG.md:33 | scoreboard C16 | N-E1E16 | UNVERIFIABLE |  /  C16  /  Weak node with **unique** data leaving **early for good** keeps its data fitted  /  ❌ plain CHORUS (0.282 vs 0.327 had it stayed); MIFA catastrophic. ❌ curvature memory, ❌ Laplace exit summary on the small net (✅ only on the diagonal toy). ⚠️ per-client τ_k² is a trade-off. ✅ **function-space exit memory** (0.387, best F_π), at a cost to others (−4 to −8 pts), privacy and exit compute  /  E10–E13  /  |
| WORKLOG.md:34 | scoreboard C17 | N-E17E19 | CORRECT-BUT-IMPRECISE |  /  C17  /  CHORUS's gain comes from the estimator, not just the constitution  /  ⚠️ holds only with plain SGD at both ends: same capped π, CHORUS beats A5 (10 paired seeds, S2: worst +0.006 8/10, xent −0.060 9/10, jitter −0.024 9/10; 3-seed E14 gap was larger). Against A5 + server momentum: worst +0.011 (9/10) but mixture −0.008 (0/10)  /  E14, E17, E18  /  |
| WORKLOG.md:35 | scoreboard C18 | N-E1E16 | UNVERIFIABLE |  /  C18  /  Fairness-oriented aggregation is harmless when clients are IID  /  ✅ all 9 arms within 0.6 pts (seed sd ≈ 1 pt); CHORUS has the lowest jitter. **3 seeds only**, no server-optimizer arms  /  E14 (S1)  /  |
| WORKLOG.md:36 | scoreboard C19 | N-E1E16 | UNVERIFIABLE |  /  C19  /  Step normalisation always helps the weak  /  ❌ **reversed compute** (data-rich client = weakest device): FedAvg's compute bias accidentally rebalances, and step-norm (A4/A5) *cuts* worst-client acc 0.365 → 0.300  /  E14 (REV)  /  |
| WORKLOG.md:37 | scoreboard C20 | N-E17E19 | CORRECT-BUT-IMPRECISE |  /  C20  /  CHORUS's advantage survives a local Adam solver  /  ❌ **mostly not**: Adam erases update magnitude (sign-like steps), FedNova's noise problem disappears, CHORUS ≈ FedNova-unif (10 seeds: all paired diffs within noise)  /  E15, E17  /  |
| WORKLOG.md:38 | scoreboard C21 | N-E17E19 | CORRECT-BUT-IMPRECISE |  /  C21  /  Local SGD + server Adam rescues CHORUS  /  ❌ server Adam **hurts** CHORUS (xent +0.06 to +0.09, 10/10 seeds) but **rescues the baselines** (FedNova jitter 0.256 → 0.026). Best-vs-best: CHORUS (SGD/SGD) still has the lowest F_π (−0.04 to −0.05, 9–10/10) but *loses* worst-client acc (−1.2 to −1.6 pts) and jitter to FedNova + server Adam  /  E17  /  |
| WORKLOG.md:39 | scoreboard C22 | N-E17E19 | CORRECT-BUT-IMPRECISE |  /  C22  /  CHORUS beats a properly tuned simple baseline on the small net  /  ❌ **not in steady state.** FedNova + server momentum (β 0.5, tuned on held-out seeds) ties CHORUS on F_π (S2 +0.010, REV −0.002) and beats it on worst-client acc by ~2 pts (S2 2/10, REV 0/10 seeds for CHORUS). Still untested: long outages and departure, where CHORUS's memory differs most from momentum  /  E18  /  |
| WORKLOG.md:40 | scoreboard C23–C31 | A07-C7.1a | WRONG |  /  C23–C31  /  coverage floor, borrowing, equal-compute coverage; CHORUS/IPW/DR/OFS negatives  /  see *Session 2026-10-22 (b) summary* below  /  `02_math/07`, K1–K10, E19, C1  /  |
| WORKLOG.md:41 | scoreboard C28′ | N-C2 | CORRECT |  /  C28′  /  Equal-FLOP full-depth steps lower F_π in every heterogeneous world (supersedes C28)  /  ✅ **pre-registered WIN** on fresh seeds 20–39: cross-world −0.107, 20/20, t p 5.5e-8; every world ≥ 18/20; mixture up; S1 harmless  /  C2  /  |
| WORKLOG.md:42 | scoreboard C32 | N-C2 | CORRECT |  /  C32  /  The gain is coverage, not step count or extra compute  /  ✅ deep beats top-half (same steps) 20/20 and top-double (2× compute) 20/20; full depth at 2× compute adds only −0.005  /  C2 K-a/b/c  /  |
| WORKLOG.md:43 | scoreboard C33 | P-prereg | UNVERIFIABLE |  /  C33  /  Why C1 missed in L  /  ✅ diagnosed: smaller real effect (one weak client left to cover), bar had 62 % power; C2 meets it  /  D1, C2  /  |
| WORKLOG.md:44 | scoreboard C34 | A07-T7.1prime | OVERSTATED |  /  C34  /  Thm 7.1′ all-rules floor; precise lower-bound class  /  **proved**; [6] verified  /  WP4  /  |
| WORKLOG.md:45 | scoreboard C35 | A07-P7.4 | CORRECT-BUT-IMPRECISE |  /  C35  /  Finite-n plug-in borrowing risk (1−R²)(n−1)/(n−r−1); guard "borrow iff R² > r/(n−1)"  /  **proved** (reduction to Belkin–Hsu–Xu); [5] verified  /  WP4  /  |
| WORKLOG.md:46 | scoreboard C36 | A07-P7.5-interpretation | WRONG |  /  C36  /  Heavy-ball horizon R_HB; crossover at R_HB = R*; momentum does not lengthen R at fixed α_eff  /  **proved**; [4] verified; **corrects** the 2026-10-22 "momentum makes R large" claim  /  WP4  /  |
| WORKLOG.md:47 | scoreboard C37 | N-R4 | CORRECT-BUT-IMPRECISE |  /  C37  /  Top-only training gives the compute-rich devices the whole lower-block objective (5th quiet channel)  /  ✅ measured (S2: client 0 0.39, weak 0 in lower blocks; deep: weak 0.22 everywhere)  /  R4  /  |
| WORKLOG.md:48 | scoreboard C38 | N-K13 | CORRECT-BUT-IMPRECISE |  /  C38  /  Optimizer-invariant pooling (I4) beats FedNova + momentum  /  ❌ KILLED (toy K13)  /  WP6  /  |
| WORKLOG.md:49 | scoreboard C39 | N-WP2 | CORRECT-BUT-IMPRECISE |  /  C39  /  The whole scheme (FFA + FedNova-unif + momentum + deep) beats the tuned FedNova baseline on F_π in every heterogeneous world, mixture up  /  ✅ **pre-registered H7 MET**: −0.11 to −0.16, 10/10 each; also beats CHORUS, MIFA, A5, FedAdam, naive FedAvg 10/10  /  WP2b  /  |
| WORKLOG.md:50 | scoreboard C40 | N-WP2 | CORRECT-BUT-IMPRECISE |  /  C40  /  Guard (cross-fitted R² > 0) removes borrowing's REV harm, keeps its worst-client gain  /  ✅ H5 MET on the core testbed; arm remains a TRADE-OFF (F_π +0.04–0.09)  /  WP2a  /  |
| WORKLOG.md:51 | scoreboard C41 | N-WP2 | CORRECT-BUT-IMPRECISE |  /  C41  /  Borrowing on plain FedNova helps (incl. memory-bound device)  /  ❌ NO BENEFIT (H6, H8): inert  /  WP2a, WP2b M  /  |
| WORKLOG.md:52 | scoreboard C42 | N-WP2 | CORRECT-BUT-IMPRECISE |  /  C42  /  Guarded OFS borrowing helps a memory-bound device on the FFA adapter  /  ❌ H8′ NOT MET (worst +0.1, F_π +0.035) → borrowing dropped from the scheme  /  WP2b M2  /  |
| WORKLOG.md:53 | scoreboard C43 | N-WP3 | CORRECT-BUT-IMPRECISE |  /  C43  /  Coverage gain grows with lower-layer heterogeneity on a 6-layer net, vanishes and is harmless without it  /  ✅ pre-registered P1–P4 MET (Spearman 0.94 dose, 0.81 τ_low²); magnitude ≈ ⅓ of the 3-layer net's  /  WP3  /  |
| WORKLOG.md:54 | scoreboard C44 | N-slack | OVERSTATED |  /  C44  /  The lower-block slack (Prop 7.6) predicts the gain  /  ❌ Q2 NOT MET (Spearman −0.02, 6-layer); identity itself holds approx.  /  WP3b  /  |
| WORKLOG.md:55 | scoreboard C46 | N-C3 | CORRECT-BUT-IMPRECISE |  /  C46  /  Memory-bound devices can get coverage via activation checkpointing at equal expected FLOPs  /  ✅ **pre-registered H9 MET** (seeds 50–59): F_π −0.03 to −0.08, 8–9/10; but worst-client −1 pt in S2/O (TRADE-OFF on that metric)  /  C3  /  |
| WORKLOG.md:56 | scoreboard C45 | N-R4 | CORRECT-BUT-IMPRECISE |  /  C45  /  R2 / R4 measured for the scheme  /  ✅ R2: weak devices +4.2 pts own accuracy vs +0.8 top-only; R4: data-rich weight 0.82 → 0.30 in every block. R3: inherited  /  WP2b, R4  /  |
| WORKLOG.md:57 | scoreboard C47 | N-LM1 | CORRECT-BUT-IMPRECISE |  /  C47  /  On GPT-2 small, lower-layer heterogeneity is real: cross-domain τ²_low ≈ 5× τ²_top, ≈ 0 when IID  /  ✅ Step 0 (X 1.24e-5 vs 2.4e-6; H ≈ X/4; S1 2e-7)  /  LM1 Step 0  /  |
| WORKLOG.md:58 | scoreboard C48 | N-LM1 | CORRECT-BUT-IMPRECISE |  /  C48  /  Equal-compute coverage lowers F_π on GPT-2 (cross-domain, 10 seeds)  /  ✅ **pre-registered G1–G3 MET** (9/10 each; weak domains −0.23), ⚠️ fragile mean (1 blow-up, t p 0.5) and strong domains +0.06–0.14 (worst-client worse 10/10)  /  LM1 X  /  |
| WORKLOG.md:59 | scoreboard C49 | N-LM1 | CORRECT-BUT-IMPRECISE |  /  C49  /  FedNova + coverage is stable at LM scale  /  ❌ short full-depth runs are amplified ≈ τ_eff/τ_k by FedNova; undamped server diverges, damped still blew up on 1/10 seeds  /  LM1 smoke, X  /  |
| WORKLOG.md:608 | scoreboard C23 | A07-C7.1a | WRONG |  /  C23  /  Coverage floor (Thm 7.1) for every coverage-restricted rule, incl. FedNova + momentum/Adam  /  **proved**; numerically verified ([1], [1b], [1c] PASS)  /  `02_math/07`, `results/check_07_coverage.txt`  /  |
| WORKLOG.md:609 | scoreboard C24 | A07-T7.2 | CORRECT-BUT-IMPRECISE |  /  C24  /  Borrowing cuts the floor by (1−R²), optimal among linear rules (Thm 7.2)  /  **proved** (known Σ); verified [2], [2b]  /  same  /  |
| WORKLOG.md:610 | scoreboard C25 | A07-P7.4 | CORRECT-BUT-IMPRECISE |  /  C25  /  Plug-in borrowing with few fitting clients when heterogeneity is low-rank  /  **numerically verified** (toy [2c]: n=5 → 6 % of no-borrow error at rank 3); finite-n bound **conjecture**  /  [2c]  /  |
| WORKLOG.md:611 | scoreboard C26 | A07-P7.3 | CORRECT-BUT-IMPRECISE |  /  C26  /  Equal-compute crossover R* (Prop 7.3)  /  **proved** (algebra); verified [3] (R* = 30, simulated switch between 19 and 39)  /  [3]  /  |
| WORKLOG.md:612 | scoreboard C27 | N-K6 | OVERSTATED |  /  C27  /  1 − R² ≈ 0.09–0.28 for the weak unique client on the small net  /  **measured**  /  K6  /  |
| WORKLOG.md:613 | scoreboard C28 | N-C1 | CORRECT-BUT-IMPRECISE |  /  C28  /  Equal-FLOP full-depth steps lower F_π in every world  /  ⚠️ direction confirmed in all 5 worlds; pre-registered ≥8/10 bar missed in L (7/10)  /  K1, C1  /  |
| WORKLOG.md:614 | scoreboard C29 | N-C1 | CORRECT-BUT-IMPRECISE |  /  C29  /  Borrowing raises worst-client acc in S2/O/L  /  ✅ confirmed (C1: +1.5/+2.3/+4.1, 9/10) but TRADE-OFF (F_π +0.09–0.14, REV −2.1)  /  K10, C1  /  |
| WORKLOG.md:615 | scoreboard C30 | N-E17E19 | CORRECT-BUT-IMPRECISE |  /  C30  /  CHORUS beats FedNova + tuned momentum under outages / departure  /  ❌ (E19)  /  E19  /  |
| WORKLOG.md:616 | scoreboard C31 | N-Knegative | CORRECT-BUT-IMPRECISE |  /  C31  /  IPW / DR / OFS (participation-bias fixes) beat it without trade-off  /  ❌ trade-off, REV harm; not novel  /  K2, K10  /  |
