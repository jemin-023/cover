# Independent re-audit of the fixes

Audited GitHub main at `5bbb1ae2357adb14e6724356566a4c43f96995ca` (retrieved2026-10-26). The local original was a downloaded copy, so a fresh checkout was placed in `AUDIT/recheck_2026-10-26/source/`. Existing source files and earlier audit outputs were preserved. No GPU training, source fixes, commits or publication were performed.

**Conclusion: substantial fixes are verified, but not everything stated is correct.** The corrected static minimax theorem and Gaussian all-observed-block theorem survive in their specified observation models. The sequential separability proof survives with an explicit independent-oracle/no-side-information condition; its “arbitrary noise” and persistent-positive-floor readings are too broad. No theorem here establishes a universal all-rule floor for actual GPT-2 training. Equal-cost coverage removes a missing-observation term under the model, not all bias/noise or loss.

**Experiments:** C2, WP2b, C3, LM1 and LM2 stored main means/counts reproduce. LM2 X:−0.115863 nats,9/10, paired t p=.012937; literal M1–M3 and M7 pass, M4–M6 fail. S1/H remain worse; real checkpointed training has3/10 blow-ups. The reach-sketch comparison wins10/10 but its claimed zero blow-ups conflicts with the written definition.

| Verdict | Count |
| --- | --- |
| CORRECT | 19 |
| CORRECT-BUT-IMPRECISE | 60 |
| WRONG | 7 |
| UNVERIFIABLE | 3 |
| OVERSTATED | 5 |
| UNSUPPORTED | 1 |

| Severity | Count |
| --- | --- |
| none | 19 |
| S3 | 49 |
| S1 | 18 |
| S2 | 9 |

These counts cover 95 ledger entries (79 original IDs plus 16 additions), not every repeated sentence. Separate71-entry bibliography counts: {'CORRECT': 15, 'UNVERIFIABLE': 54, 'WRONG': 1, 'CORRECT-BUT-IMPRECISE': 1}. The numeric inventory contains 341 source lines; labels are linked to scoped ledger claims and raw aggregate tables.

## Ten most consequential remaining findings

| ID | Location | Finding |
| --- | --- | --- |
| R-sequential | 02_math/07_coverage_floor.md / Theorem 7.1s | The offset bound holds throughout any permitted federated history, with arbitrary noise and local choices. |
| R-D2 | SUBMISSION.md / §5.11; README; math07 §7.6 | D2 proves the Gaussian all-rules theorem applies to GPT-2 and its oracle residual floor is 8–17%. |
| A07-P7.6 | 02_math/07_coverage_floor.md / Proposition 7.6 | Fixed-point gradient identity and loss-slack bounds. The descent/PL inequalities are sound, but the text still infers zero slack from stationarity without PL and equates a gradient second moment with offset variance. Empirical alignment caveat is improved. |
| R-persistent | 02_math/07_coverage_floor.md / reading after Theorem 7.1s | Only changing allocation can remove the floor. |
| R-gating | SUBMISSION.md / §1 and §5.10; README recommendation | Step-0 lower-gradient heterogeneity is a validated deployment switch for COVER. |
| A07-knownmu | 02_math/07_coverage_floor.md / Theorem 7.1′ and Theorem 7.2, known top mean | Estimating μ_t from all K clients gives the same Σ_b / t/n lower-mean covariance as knowing μ_t. Known μ_t is distinguished from plain lower-mean estimation, but the new parenthetical wrongly gives the same covariance if μ_t is estimated from all K clients. |
| A07-P7.4 | 02_math/07_coverage_floor.md / Proposition 7.4 | Finite-n borrowing risk and threshold. The positive-noise Wishart formulas are correct, but the displayed unconditional +infinity branch is false at zero residual noise. The empirical ridge guard is still called a finite-sample version of an exact population threshold. |
| R-LM2-S1 | SUBMISSION.md / §5.10 S1 row; WORKLOG LM2 M4 row | S1 COVER-clip minus unclipped FedNova is +.024 nats. |
| R-sketch-blowup | SUBMISSION.md / §5.10 secondary table; WORKLOG M7 discussion | Reach-only sketch has zero blow-ups. |
| R-device | SUBMISSION.md / §5.9; math07 §7.5 | Any device that fits top-only training can therefore run checkpointed coverage. |

## Verified fixes

The fixed-θ theorem now separates the distribution-free offset bound from the Gaussian minimax mean term. The all-rules floor conditions on all observed blocks, and the earlier unconditional history claim is explicitly withdrawn. The heavy-ball sign error is fixed. Payload is corrected to61,440/368,640 floats; measured GPT-2 cost and peak-memory evidence replaces old guesses. Accuracy gaps, client4 versus worst-client metrics, GPT-2 status and failure exit codes are corrected. Explicit CHORUS-era errata resolve the original substantive claims, while stale body wording remains. See fix_status.md for all79 original IDs.

## Numbers to correct

S1 LM2 versus unclipped FedNova is+.021703, not+.024. Reach-sketch seed75 counts as1/10 blow-ups under the registered rule despite recovery. Minor direct-rounding issues include C2 REV−.139490, COVER L1.681482 and LM2 H+.023490. The estimated-top-mean covariance example is.218, not.09. The zero-noise interpolation risk is finite, not infinite. The updated IJCAI survey citation still omits Chengqi Zhang. These findings do not overturn the replicated X-only WIN label.

## What remains unverified or untested

Gaussian/iid/common-covariance gradient effects, linear-tilt dynamics, the required independent oracle/initialization model, restricted PL, a persistent positive variance floor, and a deployment tau threshold are not established for GPT-2. D2 raw gradients/fold sufficient statistics are not retained, so only its summarized noise correction is independently reconstructible. Historical E2–E16 statistics and preregistration timestamps remain partly unverifiable. GPU measurements were reduced from stored data, not rerun. Flower integration and general device feasibility are untested. Many lower-priority bibliography entries and novelty exclusions remain explicitly UNVERIFIABLE; author verification tags are not substituted for independent evidence.

## Read next

1. `fix_status.md` — each prior finding’s disposition.
2. `01_math_ledger.md` — derivations, assumptions, counterexamples and precise verdicts.
3. `03_numbers_trace.md` and `04_stats_recompute.md` — raw-data reductions and protocol tests.
4. `corrections.md` — exact proposed changes, not applied.
5. `06_literature_claims.md` — primary-source findings and remaining source-access limits.

Run instructions are in scripts/README.md. Integrity and validation results are in final_integrity.json and project_checks.json.
