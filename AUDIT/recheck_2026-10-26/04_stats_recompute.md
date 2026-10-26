# Statistics and experimental protocol

All tests use paired seed differences; no seed or divergence was silently discarded. Last-four evaluations within one seed are repeated measurements, not independent observations. Worlds sharing seeds are not independent replicates.

| LM2 criterion | Independent verdict |
| --- | --- |
| M1 | MET |
| M2 | MET |
| M3 | MET |
| M4 | NOT MET |
| M5 | NOT MET |
| M6 | NOT MET |
| M7 | MET |

## LM2 robustness

| Comparison | Mean | Sign one-sided p | Wilcoxon one-sided p | t two-sided p | Bootstrap95% |
| --- | --- | --- | --- | --- | --- |
| lm2e/X/COVER-ckpt-clip-FedNova-clip/xent | 0.25709176940917977 | 0.171875 | 0.1875 | 0.4640509300462629 | [-0.12635521297484867, 0.947376474825041] |
| lm2e/X/COVER-clip-FedNova-clip/xent | -0.11586324844961098 | 0.0107421875 | 0.0419921875 | 0.012936823413442492 | [-0.16409403011292004, -0.03755083735909044] |
| lm2e/X/COVER-clip-FedNova-clip/weak | -0.3398244368785949 | 0.0107421875 | 0.001953125 | 0.0002842143306519546 | [-0.41664889718303527, -0.21589579106128132] |
| lm2e/X/COVER-clip-FedNova/xent | -0.0975423404723641 | 0.0107421875 | 0.0419921875 | 0.026429561606956285 | [-0.14380435000502204, -0.020808633719617005] |
| lm2s/X/COVER-clip-FedNova-clip/xent | -0.1418311791607713 | 0.0009765625 | 0.0009765625 | 2.674270817079085e-07 | [-0.15916033945519137, -0.12074279724000915] |

The primary X criterion is literally met. Its signed-rank p=.041992 is close to .05 and interprets a symmetric location-shift distribution; the ten differences include one large positive outlier. The mean t p=.012937 and the percentile bootstrap interval [−.16409,−.03755] agree on direction at the nominal level. This is conditional evidence, not a population-wide safety guarantee. The reach-sketch result is stronger (10/10, sign/Wilcoxon .0009765625), but its zero-blow-up prose is false under the registered definition.

C2 pools by averaging four worlds *within each seed*: n=20, not80. Mean−.106838610, sample SD.058069294, one-sided t5.50605e−8. LM1 X remains mean−.037081338, t two-sided .518826, sign .0107422 and Wilcoxon .0419922: count-rule success, not a significant mean. C3 S2 sign p=.0546875 versus one-sided t .00676785; C3 L one-sided t≈.0963. Labels follow their registered effect/count rules rather than a universal significance criterion.

## Multiplicity

The project has at least58 scoreboard identifiers plus E/K/WP exploratory tests, seven LM2 criteria and numerous metrics/arms/worlds; no single exhaustive prespecified project-wide family exists. The retained older audit hypothesis_inventory.json identifies the historical E1–E19/K1–K13/C/WP/LM1 families; new LM2 adds at least7 criteria and four M4 component comparisons, plus exploratory D2. There are 1504 older paired metric rows and 210 new/extended LM comparisons, but these are not independent hypotheses. A count of displayed p-values is not a defensible independence count.

If LM2 M1 is treated as the sole prospectively selected primary test, its nominal threshold is met. For a retrospective family of7 equally tested hypotheses, Bonferroni-adjusted primary Wilcoxon p=.293945, so it does not survive. At a100-test sensitivity correction its t p and Wilcoxon p also fail. C2’s primary t p survives even a500-test Bonferroni sensitivity correction (2.753e−5); the reach-sketch t p survives100 and500, whereas its sign p does not survive100. These are explicit sensitivity analyses, not an assertion that a particular post-hoc family was preregistered.

## Seeds, tuning and provenance

Legacy evaluation sets: C1 actual10–19; C2 20–39; WP2 40–49; WP3 20–29; slack20–24; C3 50–59; LM1 60–69. Small-net tuning100–102, LM tuning100–101. WP3/slack reuse earlier evaluation seeds for diagnosis; their associations are not independent replications. LM2 uses70–79, disjoint from prior evaluated IDs and from tuning100–101. Identical numbers across experiment families do not alone establish the same sampled data, but adaptive reuse limits confirmation claims.

LM2 clipped arms each receive the same four (eta_s,beta) choices and two tuning seeds per world. Recomputed tuning means select X FedNova-clip(.3,.5), COVER-clip(1,.5); H/S1 both(1,.5), matching evaluation records. The unclipped baseline reuses LM1 tuning; checkpoint and reach arms reuse clipped hyperparameters rather than receiving new equal tuning. That was stated in advance and is a limitation of “strongest” or fully optimized comparisons. Historical grids differ: FedNova12 optimizer settings, CHORUS7, FedAdam5, naive1 in relevant small-net comparisons.

Commit7848265 holds M1–M7 before retained evaluation results. Commit31a0c3e changes H/sketch hardware after partial X results; d3a9e61 splits sketch seeds before its retained runs. The historical C1–C3 registration cannot be independently authenticated. Git ancestry documents retained ordering, not immutable launch time. No GPU rerun was needed. The separately rerun protocol_rule_checks.json reproduces C1 failure, C2/WP2 H5/H7/C3 success, WP2 H6/H8/H8prime failures, and LM1 G1–G3 success.

| Tag | World | Arm | Seeds | Files | Hyperparameters | Sketch |
| --- | --- | --- | --- | --- | --- | --- |
| lm2e | H | COVER-clip | [70, 71, 72, 73, 74, 75, 76, 77, 78, 79] | ['lm2e_wL0.jsonl'] | ['[1.0, 0.5]'] | ['all'] |
| lm2e | H | FedNova | [70, 71, 72, 73, 74, 75, 76, 77, 78, 79] | ['lm2e_wL0.jsonl'] | ['[1.0, 0.5]'] | ['all'] |
| lm2e | H | FedNova-clip | [70, 71, 72, 73, 74, 75, 76, 77, 78, 79] | ['lm2e_wL0.jsonl'] | ['[1.0, 0.5]'] | ['all'] |
| lm2e | S1 | COVER-clip | [70, 71, 72, 73, 74, 75, 76, 77, 78, 79] | ['lm2e_wk0.jsonl', 'lm2e_wk1.jsonl'] | ['[1.0, 0.5]'] | ['all'] |
| lm2e | S1 | FedNova | [70, 71, 72, 73, 74, 75, 76, 77, 78, 79] | ['lm2e_wk0.jsonl', 'lm2e_wk1.jsonl'] | ['[1.0, 0.5]'] | ['all'] |
| lm2e | S1 | FedNova-clip | [70, 71, 72, 73, 74, 75, 76, 77, 78, 79] | ['lm2e_wk0.jsonl', 'lm2e_wk1.jsonl'] | ['[1.0, 0.5]'] | ['all'] |
| lm2e | X | COVER-ckpt-clip | [70, 71, 72, 73, 74, 75, 76, 77, 78, 79] | ['lm2e_wk0.jsonl', 'lm2e_wk1.jsonl'] | ['[1.0, 0.5]'] | ['all'] |
| lm2e | X | COVER-clip | [70, 71, 72, 73, 74, 75, 76, 77, 78, 79] | ['lm2e_wk0.jsonl', 'lm2e_wk1.jsonl'] | ['[1.0, 0.5]'] | ['all'] |
| lm2e | X | FedNova | [70, 71, 72, 73, 74, 75, 76, 77, 78, 79] | ['lm2e_wk0.jsonl', 'lm2e_wk1.jsonl'] | ['[0.3, 0.5]'] | ['all'] |
| lm2e | X | FedNova-clip | [70, 71, 72, 73, 74, 75, 76, 77, 78, 79] | ['lm2e_wk0.jsonl', 'lm2e_wk1.jsonl'] | ['[0.3, 0.5]'] | ['all'] |
| lm2s | X | COVER-clip | [70, 71, 72, 73, 74, 75, 76, 77, 78, 79] | ['lm2s_wL0.jsonl', 'lm2s_wk0.jsonl', 'lm2s_wk1.jsonl'] | ['[1.0, 0.5]'] | ['reach'] |
| lm2s | X | FedNova-clip | [70, 71, 72, 73, 74, 75, 76, 77, 78, 79] | ['lm2s_wL0.jsonl', 'lm2s_wk0.jsonl', 'lm2s_wk1.jsonl'] | ['[0.3, 0.5]'] | ['reach'] |
| lm1e | H | COVER | [60, 61, 62, 63, 64, 65, 66, 67, 68, 69] | ['lm1e_w0.jsonl'] | ['[0.3, 0.5]'] | ['all'] |
| lm1e | H | FedNova | [60, 61, 62, 63, 64, 65, 66, 67, 68, 69] | ['lm1e_w0.jsonl'] | ['[1.0, 0.5]'] | ['all'] |
| lm1e | S1 | COVER | [60, 61, 62, 63, 64, 65, 66, 67, 68, 69] | ['lm1e_wk10.jsonl'] | ['[0.3, 0.5]'] | ['all'] |
| lm1e | S1 | FedNova | [60, 61, 62, 63, 64, 65, 66, 67, 68, 69] | ['lm1e_wk00.jsonl'] | ['[1.0, 0.5]'] | ['all'] |
| lm1e | X | COVER | [60, 61, 62, 63, 64, 65, 66, 67, 68, 69] | ['lm1e_w0.jsonl'] | ['[0.3, 0.5]'] | ['all'] |
| lm1e | X | FedAvg-n | [60, 61, 62, 63, 64, 65, 66, 67, 68, 69] | ['lm1e_w0.jsonl', 'lm1e_wk00.jsonl', 'lm1e_wk10.jsonl'] | ['[1.0, 0.0]'] | ['all'] |
| lm1e | X | FedNova | [60, 61, 62, 63, 64, 65, 66, 67, 68, 69] | ['lm1e_w0.jsonl'] | ['[0.3, 0.5]'] | ['all'] |
| lm1e | X | top-same | [60, 61, 62, 63, 64, 65, 66, 67, 68, 69] | ['lm1e_w0.jsonl'] | ['[0.3, 0.5]'] | ['all'] |
| xhw | X | COVER | [60] | ['xhw_wk10.jsonl'] | ['[0.3, 0.5]'] | ['all'] |
| xhw | X | FedNova | [60] | ['xhw_wk10.jsonl'] | ['[0.3, 0.5]'] | ['all'] |

## Compute and external validity

E[floor(c s+U)]=c s is exact before crashes. With independent crash chance d and integer planned S>0, E[completed|S]=(1−d/2)S−d/2. If S can be zero, the subtraction becomes(d/2)P(S>0). Dividing by c changes the crash cost, so expected allocated equality does not imply exact executed equality. One independent s=2,d=.3 example has deep/top completed cost≈.95922 before the measured-vs-analytic ratio correction. Zero-step rounds provide no report and change participation weights.

NumPy MLPs test mechanisms under artificial teachers; GPT-2 provides stored five-domain, five-client evidence with simulated availability/crashes. No distributed Flower transport, mobile deployment, arbitrary model/dataset transfer, calibrated tau gating, permanent-departure repair, or guaranteed stable checkpoint training is established.
