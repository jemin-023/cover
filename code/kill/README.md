# code/kill: confirm-or-kill experiments on small networks

Each candidate idea gets a preregistered test with a pass rule. It is kept only if it passes.

| Script | Experiment |
|---|---|
| `confirm_c1.py`, `analyze.py` | Coverage and cross-block borrowing, first confirmatory run |
| `confirm_c2.py`, `analyze_c2.py` | Coverage replication with step and compute controls |
| `confirm_c3_ckpt.py`, `analyze_c3.py` | Coverage through activation checkpointing at equal FLOPs |
| `wp2_scheme.py`, `analyze_wp2.py` | Guarded borrowing and the full scheme against every baseline |
| `analyze_wp3.py` | Deeper network: gain against lower-layer heterogeneity (runs come from `../deepnet.py`) |
| `floor_slack.py` | The coverage floor in loss units |
| `k*.py`, `diag_L.py`, `r4_weights.py` | Screening of individual ideas and diagnoses |
| `dfc_*`, `dq_*`, `*_smallnet.py`, `rules_dq140.py` | Drift correction, data quantity, asynchronous and strategic clients |

Run from the `code/` directory, for example `python kill/confirm_c2.py`.
