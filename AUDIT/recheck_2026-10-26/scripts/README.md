# Re-running the audit

Use Python with numpy, scipy and sympy. The audit also searches ../_deps for scipy/sympy from the first audit. No project training module is imported by independent tests.

From any working directory run these script paths with Python:

1. math_and_design_checks.py — independent old and retained algebra/cost counterexamples.
2. new_theory_checks.py — revised theorem/edge-case calculations.
3. recompute_results.py — raw legacy JSON/JSONL reductions against source/.
4. recheck_new_results.py — LM1 extension, LM2, benchmark and D2-summary reductions.
5. legacy_protocol_checks.py — rerun the prior independent rule and E17/E18 paired calculations on the new data.
6. check_project_checks.py — verbatim project checks in isolated copies, outputs only under this audit.
7. build_recheck_reports.py — curated judgments and report assembly.
8. validate_audit.py — source integrity and deliverable consistency.

prepare.py creates the revision manifest/diff and adapts original independent scripts. It is a setup step, not needed for normal reruns; do not rerun it after customizing those scripts. Supplied_* files are project checks, explicitly not independent evidence. coverage_floor_counterexample.py prints the original exact skew-offset counterexample.

The source checkout is pinned in provenance.json. No command here runs GPU training or changes source/. New outputs are under this audit only. Report judgments are curated, not inferred mechanically from PASS tags.
