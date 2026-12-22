# Focused studies

Each study takes one question raised by the main method, with its literature notes, simulator, preregistration and
outcome.

| Folder | Question | Outcome |
|---|---|---|
| [`d1/`](d1) | Can the server's step stay stable without tuning? | Robust trust region adopted into COVER; bounce-back step control (COVER+SC) optional |
| [`d2/`](d2) | What should happen to work from devices that drop out? | Plan-normalised partial work (COVER+PW) reduces blow-ups under churn in simulation; optional |
| [`d3/`](d3) | Can one client's influence be measured and capped? | Anti-consensus guard (COVER+AG); not all preregistered rules passed; optional |
| [`d4/`](d4) | Where should a weak device's budget go (layers, directions, memory)? | Cost model, activation-checkpointing plan and a per-direction inclusion rule |
| [`d6/`](d6) | Can a live deployment be monitored from outside? | Monitoring harness for the Docker Compose stack |
| [`d8/`](d8) | What if devices hold similar data? | COVER+NR step-0 gate: all preregistered GPT-2 rules passed |
| [`d10/`](d10) | What leaks, and does secure aggregation help? | COVER-SA costs almost nothing; leakage across rounds remains |
| [`2026-12-03_gap_audit/`](2026-12-03_gap_audit) | Self-audit of the evaluation, method, theory and prior art | Gap list that drove the later studies |
| [`2026-12-05_b_workstream/`](2026-12-05_b_workstream) | Influence, cost, evaluation and scale | Literature notes and a re-analysis of stored results |
| [`2026-12-06_failure_regimes/`](2026-12-06_failure_regimes) | Where does COVER fail? | It wins when weak devices hold most of a domain's data; risk when only weak devices report |
| [`2026-12-09_dropout/`](2026-12-09_dropout) | Stability under mid-run dropout | Stress tests in simulation and on GPT-2 |

Claims in these notes are labelled: only **[proved, Lean]** or **[Lean-checked]** items are proved;
**[derived, Lean pending]**, **[toy only]** and **[exploratory]** mean what they say. The headline numbers are in
[`docs/RESULTS.md`](../docs/RESULTS.md).
