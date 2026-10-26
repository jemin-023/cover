# Current status — verified corrections, 2026-10-26

This bundle accompanies the corrected source at the repository root, based on commit `5bbb1ae2357adb14e6724356566a4c43f96995ca`.

Read first:

1. [Applied correction record](../../AUDIT_FIXES.md): all 76 findings requiring action have a correction or explicit evidence-limit disposition.
2. [Post-fix verification](remediation/verification.md) and [machine-readable results](remediation/verification.json).
3. [Corrected submission](../../SUBMISSION.md).
4. [Correction manifest](remediation/correction_status.json) and [file hashes](remediation/changes.json).

The original `00_summary.md`, ledger, proposed corrections and `final_integrity.json` are the **pre-fix audit of the pinned commit**. Their 95 verdicts, line numbers and original workspace references are historical. In particular, `source/` in those records means the audited checkout, now represented by the repository root; no nested source or Git database is bundled. Do not interpret the historical integrity result as a check of the corrected revision.

The original audit reports and supporting scripts are retained for provenance. Run the supported portable verification entry point from the repository root:

```sh
python -m pip install numpy scipy sympy
python AUDIT/recheck_2026-10-26/remediation/verify_fixes.py
```

The runner creates isolated script copies in an ignored directory and writes fresh results under `remediation/`. It does not rerun GPU experiments. The archived `scripts/prepare.py`, `build_recheck_reports.py`, `validate_audit.py` and `remediation/apply_corrections.py` describe the original audit layout and must not be replayed against this already corrected checkout. Their outputs are retained; they are not the portable rerun entry point.

Missing evidence remains disclosed: D2 gradients/folds, historical timing and early raw results, 54 independent bibliography confirmations, and untested model/deployment assumptions. No Flower integration test was run. LM2 is still an X-only win; failed harmlessness and stability criteria remain failed.
