# Audit reproduction

Requires Python3, numpy, scipy, sympy. Scripts also search AUDIT/_deps for the locally installed scipy/sympy packages. No training or project check module is imported. Every script writes only under AUDIT.

Run from any directory, in this order (paths shown relative to repository root):

```text
python AUDIT/scripts/inspect_data.py
python AUDIT/scripts/coverage_floor_counterexample.py
python AUDIT/scripts/math_and_design_checks.py
python AUDIT/scripts/recompute_results.py
python AUDIT/scripts/finish_audit.py
```

build_audit_reports.py is the report/ledger construction module used by finish_audit.py; it can also print its core claim counts when run directly. Running finish_audit.py last regenerates the complete deliverables.

Windows runtime used in this audit:
C:\Users\TARUN\.cache\codex-runtimes\codex-primary-runtime\dependencies\python\python.exe

Primary outputs: coverage_floor_counterexample_output.json; math_design_output.json; additional_checks.json; recomputed_aggregates/pairs.json and.csv; later_baseline_pairs.json; stats_output.json; wp3_recomputed.json; slack_recomputed.json; lm_checks.json; seed_inventory.json; numbers_line_inventory.json/csv; bibliography_inventory.json/csv; ledger.json; audit_counts.json; final_integrity.json.

The source manifest is a read-only-integrity baseline, not an authentication of historical training execution. Do not regenerate it after source changes if you want to preserve that baseline.
