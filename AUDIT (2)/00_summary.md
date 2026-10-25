# Independent audit — completed inventory, with explicit unresolved items

**The headline does not survive as written.** A static Gaussian conditional-prediction floor and a stationary bias–variance crossover survive after narrowing their assumptions. The claim that no aggregation rule or adaptive server optimizer can remove the training floor is false as stated. Stored C2/WP2 gains reproduce, but actual equal-compute and checkpointed-device feasibility are not established.

The main claim ledger has **79 entries**. Counts below refer only to 01_math_ledger.md/ledger.json, including mathematical, empirical, design/protocol and named literature claims. Source-line and bibliography inventories repeat or expand evidence and have separate counts; they are not additional independent findings.

| Verdict | Count |
|---|---|
| CORRECT | 10 |
| CORRECT-BUT-IMPRECISE | 38 |
| OVERSTATED | 16 |
| WRONG | 10 |
| UNSUPPORTED | 2 |
| UNVERIFIABLE | 3 |

| Severity | Count |
|---|---|
| S1 | 30 |
| S2 | 24 |
| S3 | 15 |
| none | 10 |

Additional inventories: 170 numerical/scoreboard source lines, 71 bibliography entries, 25 original check components and 35 assumption rows. Bibliography metadata verdict counts: {'CORRECT-BUT-IMPRECISE': 1, 'CORRECT': 5, 'UNVERIFIABLE': 65}. Most bibliography entries were inventoried but not independently checked in this lower-priority pass. Every row has an explicit verdict/status or an identified evidence limit. “Completed” means the audit inventory is adjudicated; it does not mean every original claim is verified.

## Ten most serious findings

| Claim ID | Finding | Location and evidence |
|---|---|---|
| A07-C7.1a | Adaptive history defeats the claimed universal training floor | 07 Cor7.1a; SUBMISSION 1/4: a smooth Gaussian quadratic example recovers the missing lower target exactly from lower-report history. |
| A07-T7.1 | Covariance assumptions do not imply the any-estimator coverage bound | 07 Thm7.1: an unbiased equivariant skewed-location estimator has risk.0425 below the claimed.05; flat prior needs a conditional-risk interpretation. |
| A07-T7.1prime | The all-rules theorem omits observed intermediate blocks | 07 Thm7.1′: conditioning on all actual observations yields smaller risk.005 than the claimed.2525 in an SPD Gaussian example. |
| A07-P7.5-interpretation | Heavy-ball qualitative correction is false | 07 Prop 7.5: at fixed effective step R increases with beta, although by less than one for nonnegative beta. |
| D-cost | Equal implemented FLOPs are not demonstrated | algorithm_spec5/AppendixA: ideal cost proxies omit material dense-gradient/diagnostic work; LM ratios.583/.704/.750 apply to different scopes. |
| D-ckpt | C3 does not execute checkpointing | SUBMISSION 5.7: it evaluates a reduced-step allocation, with no activation-memory or checkpoint-runtime measurement. |
| A04-T5 | Convergence sketch does not cover current-report plug-in memory weights | 04 Thm5: martingale/predictability and drift assumptions are not established for the implementation. |
| N-LM1 | LM1 WIN is internally consistent but its mean gain is uncertain | WORKLOG C48: -.03708±.17465,9/10; two-sidedt p=.51883 and bootstrap interval crosses zero. Strong/worst domains worsen. |
| D-payload | Payload and a few reported numerical statements are wrong | GPT-2 requires61,440→368,640 B floats; SUBMISSION 3 gaps are about.20 not.22; WP3 fixed-client improvement is not universal. |
| N-E1E16 | Historical experiments lack enough raw data for complete independent reproduction | E2–E4 diagnostics lack separate artifacts; most E5–E16 retain rounded aggregates only. Historical preregistration timing is unauthenticated. |

## What survives

The factor cross-covariance identity; fixed-basis matrix aggregation; the first-order participation/work weighting calculation; fixed-linear EB/KKT/excess-risk identities; the delegated-mass bound; Gaussian conditional prediction with correct information sets; the correctly scoped minimum-norm regression risk; the stable scalar heavy-ball variance formula; and the plan’s worked cap arithmetic. The exact scope and independent derivation/test are in each ledger entry.

The principal stored results reproduce: C2 pooled mean-.10683861, sampleSD.05806929,20/20, one-sidedt p=5.506e-8; WP2b S2-.16378677,10/10; WP3 correlations.942857/.809524 and slope51.5759/intercept-.0181876; C3 loss reductions and its specified H9 label; R4 schedule weights about.82→.30; LM1 X-.03708134±.17465240,9/10, two-sidedp=.518826. These support measured performance on those configurations, not the universal theorem or measured equal FLOPs.

## What must be reworded or dropped

Drop the universal sequential floor, the incomplete all-observation floor, the claim that fixed-effective-step momentum does not increase the horizon, and claims that C3 measured memory feasibility. Replace MMSE claims under moments alone with fixed-linear unbiased scope, and use a proper conditional Gaussian posterior interpretation for the flat prior. Treat loss slack as finite refit evidence and directional alignment, not a verified fixed-point identity. The no-large-model statements are stale.

Correct GPT-2 payloads, the.22 gaps, the WP3 unique-client sentence and the reversed Delta heading. Keep LM1’s recorded WIN label only with its exact rule and uncertainty. Keep C1 as a miss; its post-hoc power diagnosis is not confirmation. Proposed exact wording is in corrections.md; no source edits were made.

## Untested assumptions and unresolved evidence

Real gradients have not been shown iid Gaussian with common covariance, independent measurement noise, stationary offsets, known covariance, low-rank Gaussian predictors, or the required smoothness/PL and predictable-weight conditions. The synthetic teachers intentionally differ by identity. Real-device compute, checkpointed memory, hard-crash partial recovery, deployment through Flower, and general no-accuracy-loss for the shared SVD basis remain untested.

Raw seed-level E2–E16 replication is incomplete because the required data are missing or only rounded summaries remain. No experiments were retrained. Historical preregistration timing cannot be authenticated from the snapshot. H/S1 LM confirmatory training is not completed in the retained evaluation files. Several bibliography metadata entries and lower-priority novelty leads remain explicitly UNVERIFIABLE; DepthFL’s accepted-forum page encountered a browser challenge. No exhaustive literature-priority conclusion is warranted.

## Read and reproduce

Start with01_math_ledger.md for proofs/counterexamples,03_numbers_trace.md for values and source lines,04_stats_recompute.md for uncertainty and protocol, and corrections.md for replacements.05_design_numbers.md and 06_literature_claims.md cover system and citation claims;07_checks_audit.md explains why the original PASS tags are insufficient.

Run the scripts listed in scripts/README.md. They write only under AUDIT and import no repository training/check module. source_manifest.json records SHA256 for 172 original files; final_integrity.json records the final comparison. No existing source or result file was modified. A separate AUDIT.zip appeared outside AUDIT after the initial snapshot; no audit script creates or updates that archive, and it was left untouched. It is not the canonical current report.
