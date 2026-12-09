# Workstream B research (2026-12-05): D3, D5, D6, D7, D9, D11, D13

Owner directions from `PS_TEAM_PLAN.md`: D3 measurement, D5, D6 analysis, D7 runs, D9 runs, D11, D13. This round produced
literature notes and a CPU re-analysis only. No GPU run, Kaggle fetch or fresh seed was used.

| Start here | What it is |
|---|---|
| `reports/COVER workstream B research.md` | The full synthesis: one section per direction (literature, our data, gap, next actions), P0 CPU list, P1 GPU proposals (36.1 T4-h full, 19.6 lean, 13.6 must-do), open team decisions, references |
| `repo_evidence.md` | What the existing rows already show, with every number tied to a script |
| `research_notes/COVER workstream B research/` | The five literature notes, each claim tagged [abs], [abs+text] or [search] |
| `scripts/b0`–`b7` + `*.out` | Inventory, influence (two pull definitions), cost, wall-clock model, evaluation and figure, results index, oracle-stopped baselines, rigour checks |
| `figures/b4_convergence.svg` | Loss vs round, 6 worlds × 3 arms, median and IQR over seeds |
| `results_index.csv` | 75 result files → tag, device and precision (inferred), prereg, analysis, adding commit |

Rerun any script from the repo root with `py -3 -I research/2026-12-05_b_workstream/scripts/<name>.py .` (numpy and
scipy only). `b3_wallclock.py` takes no argument.

Status of claims: no theorem is claimed by this workstream itself. Every formula from the notes was **[derived, Lean pending]**
because no Lean toolchain was available here; on 2026-12-09 their algebraic cores were checked in `lean/Audit/Dec09.lean`
(tags in the report say which: **[Lean-checked: theorem]** or still pending). 12 key arXiv IDs were spot-checked against their abstract pages and all matched.
