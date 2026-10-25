# Statistics and experimental protocol

All tests below use paired per-seed differences. Negative differences favor the candidate for losses. Sample SD uses ddof=1; population SD is also retained in the machine-readable outputs. Bootstrap intervals resample independent seeds (30,000 resamples, fixed audit RNG); no worlds are treated as independent replicates within a seed.

| Comparison | n | Mean | Sample SD | Wins | t one-sided | t two-sided | Sign one-sided | Wilcoxon one-sided | Bootstrap95% |
|---|---|---|---|---|---|---|---|---|---|
| C2_combined_FedNova+deep_minus_FedNova | 20 | -0.106839 | 0.058069 | 20 | 5.50605e-08 | 1.10121e-07 | 9.53674e-07 | 9.53674e-07 | [-0.133914, -0.08431] |
| WP2b_S2 | 10 | -0.163787 | 0.051310 | 10 | 1.65466e-06 | 3.30931e-06 | 0.000976562 | 0.000976562 | [-0.194297, -0.134477] |
| C3_S2 | 10 | -0.063245 | 0.065324 | 8 | 0.00676785 | 0.0135357 | 0.0546875 | 0.0136719 | [-0.100305, -0.023507] |
| C3_L | 10 | -0.032897 | 0.073850 | 9 | 0.0962659 | 0.192532 | 0.0107422 | 0.0419922 | [-0.071047, 0.015571] |
| LM1_COVER_minus_FedNova_xent | 10 | -0.037081 | 0.174652 | 9 | 0.259413 | 0.518826 | 0.0107422 | 0.0419922 | [-0.108297, 0.079111] |
| LM1_COVER_minus_FedNova_weak | 10 | -0.229395 | 0.264144 | 9 | 0.0113071 | 0.0226143 | 0.0107422 | 0.0419922 | [-0.341063, -0.052973] |

C2 averages the four heterogeneous worlds within each seed before testing, so n=20, not80. Its source p=5.5e-8 is correctly a one-sided t-test. The worlds share data-generation seeds and schedules, so world p-values cannot be multiplied as independent evidence. The source correctly labels its pooled quantity per seed.

LM1 is sensitive to seed 66. Its sign test supports a higher win probability (one-sided p=.0107422; two-sided .0214844), while its mean t-test and bootstrap do not establish a negative population mean. Wilcoxon one-sided p=.0419922 tests a different symmetry/location hypothesis. Removing seed 66 gives an exploratory mean -.090984 but is not a valid confirmatory replacement. The raw run is retained. C3 S2 has 8/10 wins, sign p=.0546875, despite its t-test passing .05; C3 L has 9/10 but t p=.0963. Win criteria and significance criteria must not be interchanged.

## Seed hygiene

| Dataset | Actual seed IDs |
|---|---|
| confirm_c1 | 10,11,12,13,14,15,16,17,18,19 |
| confirm_c2 | 20,21,22,23,24,25,26,27,28,29,30,31,32,33,34,35,36,37,38,39 |
| confirm_c3_ckpt | 50,51,52,53,54,55,56,57,58,59 |
| e19_OL | 0,1,2,3,4,5,6,7,8,9 |
| k10_S2_REV_O_L | 0,1,2,3,4,5,6,7,8,9 |
| k12_S2_REV_O | 0,1,2,3,4,5,6,7,8,9 |
| lm1e_w0 | 60,61,62,63,64,65,66,67,68,69 |
| lm1t_w0 | 100,101 |
| lm1t_wk00 | 100,101 |
| lm1t_wk10 | 100,101 |
| pilot_p1 | 100 |
| server_adam_e17 | 0,1,2,3,4,5,6,7,8,9 |
| server_mom_e18 | 0,1,2,3,4,5,6,7,8,9 |
| wp2_guard | 40,41,42,43,44,45,46,47,48,49 |
| wp2_table | 40,41,42,43,44,45,46,47,48,49 |
| wp2_table_M | 40,41,42,43,44,45,46,47,48,49 |
| wp2_table_M2 | 40,41,42,43,44,45,46,47,48,49 |
| wp3_deepnet | 20,21,22,23,24,25,26,27,28,29 |

seed_inventory.json lists every dataset/world/arm and both stored and actual seeds. Harness JSON stores local indices; audit offsets are C1+10, C2+20, WP2+40, WP3+20, C3+50. LM IDs are already actual. floor_slack uses 20–24 and is separately reduced in slack_recomputed.json. tau files list their own start/end samples. Earlier E6/E8/E10–E16 rounded text usually says3 seeds; toy_v3 says5, but exact seed-level outcomes are absent.

Tuning100–102 (LM100–101) is disjoint from evaluation seeds in the retained confirmatory runs. Exploratory0–9 selected ideas; C1 used10–19; C2 used20–39; WP2 used40–49; C3 used50–59; LM X used60–69. WP3 reused20–29 with a new generator; slack reused20–24. These are not entirely fresh random-seed replications. All arms within each comparison intentionally share seeds for pairing. The partial H/S1 LM tuning files do not constitute completed H/S1 evaluation. X has all four settings at both tuning seeds for each of three tuned arms; the extra four rows in lm1t_w0 are H/FedNova seed 100, not duplicate X selection.

## Recorded rules versus labels

| Experiment | Verdict on rule | Timing/interpretation |
|---|---|---|
| C1 | CORRECT: WIN not achieved; L7/10 misses8/10 | D1 post-hoc estimated power approximately.62 does not reverse failure. |
| C2 | CORRECT: H1r,H1-comb,K-a,K-b and guardrails pass | New20–39 seeds. 20-seed extension and diagnostics explicitly separated from original10-seed criterion. |
| WP2a H5/H6 | CORRECT: H5 met, H6 no benefit | H5 asks worst accuracy, so loss/mixture costs still make a trade-off. |
| WP2b H7/H8/H8′ | CORRECT: H7 met; H8/H8′ not met | M/M2 negative borrowing outcomes retained; H7 does not require winning every comparison arm. |
| WP3 P1–P4 | CORRECT: recorded thresholds met | Dose/tau correlations are across8 world summaries; not80 independent clients or seeds. |
| WP3b Q1/Q2 | CORRECT: Q1 deep passes, small L fails; Q2 deep fails | No validated loss-slack predictor. Directional identity evidence is overstated. |
| C3 H9 | CORRECT on metrics; UNSUPPORTED as checkpointing validation | H9 omits worst-client improvement; the loss-only WIN label is internally consistent. |
| LM1 G1–G3 | CORRECT on rule; uncertain mean effect | WIN requires negative means and>=8/10, not p<.05. G4/G5 separately incomplete. |
| Historical pre-run chronology | UNVERIFIABLE | The snapshot is ordered newest first and contains protocols, but provides no immutable timestamp attestation. |

## Multiplicity

The document contains 27 distinct recognizable hypothesis/criterion tokens (G1, G2, G3, G4, G5, H1, H1-20, H1-comb, H1r, H2, H3, H5, H6, H7, H8, H9, K-a, K-b, K-c, P1, P2, P3, P4, Q1, Q2, X1, X2), plus49 numbered scoreboard claim families, subclaims and many exploratory sweeps. The raw reduction produces1,496 paired metric rows. These counts are not interchangeable with a predeclared hypothesis family. An exact project-wide multiplicity count is not recoverable from a mutable exploratory log. The audit reports a38-comparison diagnostic Holm family and Bonferroni sensitivities for 100 and 500 tests; the family includes correlated outcomes and an explicitly exploratory seed-removal analysis, so it is not a retrospective cure for selection.

| Comparison | Raw one-sided t p | Holm38 | Bonferroni100 | Bonferroni500 |
|---|---|---|---|---|
| C2_combined_FedNova+deep_minus_FedNova | 5.506048906802408e-08 | 1.927117117380843e-06 | 5.506048906802408e-06 | 2.753024453401204e-05 |
| WP2b_S2 | 1.6546560638667792e-06 | 5.4603650107603715e-05 | 0.0001654656063866779 | 0.0008273280319333896 |
| C3_S2 | 0.006767849571638529 | 0.14005916534353582 | 0.6767849571638529 | 1 |
| C3_L | 0.09626591773205673 | 1.0 | 1 | 1 |
| LM1_COVER_minus_FedNova_xent | 0.2594127756101466 | 1.0 | 1 | 1 |
| LM1_COVER_minus_FedNova_weak | 0.011307141412259122 | 0.18152383103234568 | 1 | 1 |

C2 pooled and WP2b S2 remain strong under these corrections. LM1’s mean does not pass even unadjusted; its weak-domain t p loses significance under Holm38. C3’s smaller effects are not uniformly robust. All unadjusted and adjusted results are retained in stats_output.json.

## Tuning and compute fairness

The main harness uses 7 momentum settings (plain plus lr .1/.3/1 with beta .5/.9) and 5 Adam settings. FedNova, A5, MIFA and proposed variants generally search12; CHORUS searches7 momentum settings after its earlier Adam negative result; FedAdam searches5; naive references1. The headline FedNova/proposed grid is matched, but “every arm gets the same grid” is false. Local lr, rounds and architecture are fixed rather than jointly tuned for every arm. LM X uses the same four momentum settings and 100/101 for its three tuned arms. “Strongest tuned baseline” means best in these recorded grids, not strongest possible method.

The equal-FLOP claim uses an ideal cost model, not an execution counter. Dense MLP gradients and secant passes are material; C3 implements no checkpointing. Stochastic rounding has the stated expectation over a uniform draw, but its stream is deterministic by round/client and shared across seeds; zero-step rounds are excluded from reporting. Mid-round truncation changes expected completed work. The LM allocator uses .704 although measured rounded timing gives about.750. See05_design_numbers.md.

## External validity

The numpy3-layer and 6-layer MLPs establish controlled outcomes for shifted teachers, short local SGD and five client identities. They do not establish Gaussian iid client gradients, global smoothness/PL, low-rank offset distributions or real-device costs. GPT-2 X extends evidence to real text domains but only 40 rounds, one model, ten seeds, an initialization that obtains full gradients from weak clients, and a fragile mean. It does not validate checkpointing, outages/departure, arbitrary domains, privacy guarantees or Flower deployment.

Independent literal-rule calculations are retained in protocol_rule_checks.json, including all world means, win counts, mixture/S1 guardrails and the LM1 G1–G3 outcomes.
