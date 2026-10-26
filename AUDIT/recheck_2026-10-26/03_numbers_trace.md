# Numerical trace and independent raw-data reductions

Recomputed 4585 aggregate metric rows and 1504 legacy paired rows from raw JSON/JSONL, plus 210 new/extended LM paired comparisons. No project reducer was imported. See recomputed_aggregates.csv, recomputed_pairs.csv, stats_output.json, new_results.json and numbers_line_inventory.csv. New LM per-client CE, Fπ, weak and worst metrics reconstruct exactly from stored last-four evaluation histories. This does not independently replay model evaluation or authenticate training.

## New results

| Comparison | Mean ΔFπ | Sample SD | Wins | t two-sided | Wilcoxon one-sided |
| --- | --- | --- | --- | --- | --- |
| lm2e/H/COVER-clip-FedNova-clip/xent | 0.02348992376853167 | 0.017167251029494693 | 0/10 | 0.0019136467800531928 | 1.0 |
| lm2e/H/COVER-clip-FedNova/xent | 0.02093440929022363 | 0.017411702654552757 | 0/10 | 0.004204017955871113 | 1.0 |
| lm2e/H/FedNova-FedNova-clip/xent | 0.002555514478308041 | 0.005056679880255542 | 4/10 | 0.14447780944021024 | 0.9677734375 |
| lm2e/H/FedNova-clip-FedNova/xent | -0.002555514478308041 | 0.005056679880255542 | 6/10 | 0.14447780944021024 | 0.0419921875 |
| lm2e/S1/COVER-clip-FedNova-clip/xent | 0.02499132284329635 | 0.010435959156621547 | 0/10 | 3.422109641006519e-05 | 1.0 |
| lm2e/S1/COVER-clip-FedNova/xent | 0.02170329178937771 | 0.01219241308416527 | 0/10 | 0.0003220842967584425 | 1.0 |
| lm2e/S1/FedNova-FedNova-clip/xent | 0.0032880310539186385 | 0.005658986879251378 | 3/10 | 0.09932552368323094 | 0.9677734375 |
| lm2e/S1/FedNova-clip-FedNova/xent | -0.0032880310539186385 | 0.005658986879251378 | 7/10 | 0.09932552368323094 | 0.0419921875 |
| lm2e/X/COVER-ckpt-clip-FedNova-clip/xent | 0.25709176940917977 | 1.0632124114434913 | 7/10 | 0.4640509300462629 | 0.1875 |
| lm2e/X/COVER-ckpt-clip-FedNova/xent | 0.27541267738642666 | 1.0613711736145586 | 7/10 | 0.43308575208014305 | 0.2783203125 |
| lm2e/X/COVER-clip-FedNova-clip/xent | -0.11586324844961098 | 0.11858689752925614 | 9/10 | 0.012936823413442492 | 0.0419921875 |
| lm2e/X/COVER-clip-FedNova/xent | -0.0975423404723641 | 0.11635125143416712 | 9/10 | 0.026429561606956285 | 0.0419921875 |
| lm2e/X/FedNova-FedNova-clip/xent | -0.01832090797724688 | 0.005286739493174563 | 10/10 | 1.6618069240335375e-06 | 0.0009765625 |
| lm2e/X/FedNova-clip-FedNova/xent | 0.01832090797724688 | 0.005286739493174563 | 0/10 | 1.6618069240335375e-06 | 1.0 |
| lm2s/X/COVER-clip-FedNova-clip/xent | -0.1418311791607713 | 0.03303707261836861 | 10/10 | 2.674270817079085e-07 | 0.0009765625 |

## Corrections and evidence limits

| Finding | Reported | Independent result | Impact |
| --- | --- | --- | --- |
| R-LM2-S1 | S1 vs unclipped +.024 | +.021703291789 | Still fails M4 |
| R-sketch-blowup | Reach sketch0 blow-ups | 1/10 by written threshold, seed75 | M7 final-metric WIN unchanged |
| R-rounding | REV−.140; COVER L1.682; H+.024 | −.139489964;1.681482;+.023489924 | Direct-rounding cleanup |
| R-D2 | Unseen seed61≥.94 | Cross-validated1.233798662 | Inequality true but conceals worse-than-mean prediction |
| N-E1E16 | Historical raw-statistical verification | Many text-only rounded outputs; E2–E4 no separate raw records | UNVERIFIABLE as raw statistics |
| D-cost | Exact executed equality | Allocator≈.52% above pre-crash step equality at8×128 | Approximate matched allocated compute |
| R-D2-raw | Independent D2 reconstruction | Only algebraic noise correction available | Missing gradients/sufficient statistics |

## Earlier headline results rerun

| Test | Mean | Sample SD | Wins | n | one-sided t p |
| --- | --- | --- | --- | --- | --- |
| C2_S2 | -0.10529116230045961 | 0.07768633259434146 | 19 | 20 | 3.943159727063674e-06 |
| WP2b_S2 | -0.16378677024073673 | 0.051310367943564326 | 10 | 10 | 1.6546560638667792e-06 |
| C3_S2 | -0.06324480431156945 | 0.0653237100000936 | 8 | 10 | 0.006767849571638529 |
| C2_REV | -0.13948996430166524 | 0.07158647245115564 | 20 | 20 | 2.300315674556568e-08 |
| WP2b_REV | -0.15421134863919422 | 0.05911530499822617 | 10 | 10 | 8.654035473680434e-06 |
| C3_REV | -0.07093720997717819 | 0.05186777383971115 | 8 | 10 | 0.0009596763662370636 |
| C2_O | -0.11813172347056858 | 0.12124402865080947 | 19 | 20 | 0.00016954235214932506 |
| WP2b_O | -0.15625601647911996 | 0.04477237691773216 | 10 | 10 | 7.828580175733992e-07 |
| C3_O | -0.07710327702792046 | 0.08138503667330567 | 8 | 10 | 0.0075279883071789665 |
| C2_L | -0.0644415902267288 | 0.05589060373902165 | 18 | 20 | 2.8067455301830815e-05 |
| WP2b_L | -0.11248696174809869 | 0.041139580152766794 | 10 | 10 | 5.917609833320552e-06 |
| C3_L | -0.03289710308276557 | 0.07384995214204003 | 9 | 10 | 0.09626591773205673 |
| C2_S1 | -0.007334998630441225 | 0.013358035029531168 | 13 | 20 | 0.011931458189313657 |
| WP2b_S1 | -0.009484035816171365 | 0.012094102731457739 | 8 | 10 | 0.017500990708446663 |
| C3_S1 | -0.014414519109333246 | 0.0071990104639176366 | 10 | 10 | 6.788317020527517e-05 |
| C2_combined_FedNova+deep_minus_FedNova | -0.10683861007485555 | 0.05806929396893361 | 20 | 20 | 5.506048906802408e-08 |
| C2_combined_FedNova+deep_minus_top-half | -0.11484001236052435 | 0.04679368998688225 | 20 | 20 | 5.758532378974965e-10 |
| C2_combined_FedNova+deep_minus_top-double | -0.09204702511790956 | 0.04660597157993919 | 20 | 20 | 1.8686186513888258e-08 |
| C2_combined_top-double_minus_FedNova | -0.014791584956945991 | 0.024243152661162396 | 16 | 20 | 0.006669484063977897 |
| C2_combined_full-same_minus_FedNova+deep | -0.005184201447379513 | 0.026232296214923595 | 13 | 20 | 0.19392198044712952 |

## WP2b entire table from raw records

| Arm | S2 Fπ | REV Fπ | O Fπ | L Fπ | S2 worst | S2 mixture |
| --- | --- | --- | --- | --- | --- | --- |
| A5 | 1.7538091652886998 | 1.8661469194165299 | 1.7623774776220373 | 1.810569726676481 | 0.291775 | 0.5024143750000001 |
| CHORUS | 1.7102027244826086 | 1.8735879064974224 | 1.7158447726358907 | 1.8086414792274634 | 0.3096 | 0.473015 |
| FINAL | 1.5563589363843324 | 1.726586415885557 | 1.5611072997859439 | 1.6814824106328854 | 0.3199375 | 0.4985625000000001 |
| FINAL-cap | 1.6376083195221978 | 1.6395502605272356 | 1.6484299875862558 | 1.7388561619340615 | 0.304525 | 0.5141925 |
| FedAdam | 2.0687139017593705 | 2.107946609583357 | 2.0684272400351356 | 2.0692132553055713 | 0.28340000000000004 | 0.532449375 |
| FedAvg-n naive | 2.1759236357362206 | 2.271314198711832 | 2.17659249090888 | 2.181049053011446 | 0.28228749999999997 | 0.531849375 |
| FedAvg-unif naive | 1.912800247390305 | 2.4411868890335144 | 1.9139368111607464 | 1.9570612066972757 | 0.29153749999999995 | 0.525821875 |
| FedNova | 1.720145706625069 | 1.8807977645247511 | 1.7173633162650639 | 1.793969372380984 | 0.30566250000000006 | 0.47801625000000003 |
| MIFA | 1.7106653254505282 | 1.865707865372356 | 1.710419713805186 | 1.801316496665865 | 0.31233750000000005 | 0.460156875 |
| NoWeak | 1.8473134113268785 | 1.981834141424358 | 1.8473134113268785 | 1.8473134113268785 | 0.28335 | 0.50278125 |

## WP3 and loss slack

The independently recomputed dose correlation is .942857 (six dose worlds), tau correlation .809524 (eight worlds), and .964286 after dropping W0_0.4. Fit slope51.575923 and intercept−.018187634. The prose sentence calling all these “over8 world means” is imprecise for the six-world dose statistic. Client4 IID accuracy loses .39875 points; the corrected text now distinguishes it from the worst-client metric. Deep slack/gain Spearman=−.0238095. Files wp3_recomputed.json and slack_recomputed.json retain every world.

## Historical E1–E19, C1, K6 and K13

Rounded text summaries are still rounded text, even when a new erratum cites the first audit. E1 algebra has independent derivations/tests; E2–E4 source execution records are absent. E5–E16 can be compared to retained logs, but missing per-seed outputs prevent full statistical reconstruction. E17–E19 and C1 JSON reductions are in the aggregate/pair files. K6 empirical ratios are not population oracle R²; K13 remains a conditional negative toy result. See N-E1E16, N-E17E19, N-C1, N-K6 and N-K13 in the ledger.

### Source-by-source historical register

The following retained-file inventory was checked against this checkout; the old result text has no substantive changes except new check outputs. The original per-seed evidence limits remain.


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
