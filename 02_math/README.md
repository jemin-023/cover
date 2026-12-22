# 02_math: theory

Written as working documents: each result carries a status tag, and only results checked in [`lean/`](../lean) are
called proved.

| File | Topic |
|---|---|
| [`01_setup.md`](01_setup.md) | Federated LoRA problem and notation |
| [`02_failure_modes.md`](02_failure_modes.md) | How plain averaging goes wrong |
| [`03_chorus.md`](03_chorus.md), [`04_guarantees.md`](04_guarantees.md) | CHORUS, the first aggregator tried, and its guarantees |
| [`05_open_problems.md`](05_open_problems.md) | Open problems |
| [`06_early_departure.md`](06_early_departure.md) | A device that leaves for good |
| [`07_coverage_floor.md`](07_coverage_floor.md) | **The core result:** what an uncovered block costs, and when full depth wins |
| [`08_consistency_and_DFC.md`](08_consistency_and_DFC.md) | Effective client weights at a fixed point, and drift correction |
| [`09_drift_aware_memory.md`](09_drift_aware_memory.md) | Memory that accounts for drift |
| [`10_data_quantity.md`](10_data_quantity.md) | Weighting clients with different amounts of data |
| [`11_async_wallclock.md`](11_async_wallclock.md) | Asynchronous aggregation and wall-clock time |
| [`12_strategic_clients.md`](12_strategic_clients.md) | Clients that misreport |
| [`13_privacy_secagg.md`](13_privacy_secagg.md) | Privacy and secure aggregation |
| [`NOTATION.md`](NOTATION.md) | Symbol table across documents and code |

The verification record is in [`docs/AUDIT_DISCREPANCIES.md`](../docs/AUDIT_DISCREPANCIES.md). Numerical checks are in
`code/check_*.py`.
