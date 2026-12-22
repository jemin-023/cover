# swarm/: method research simulators and reports

Simulators and reports on the server side of COVER: how much a Bayesian server can recover, which optimizer suits it,
and how asynchronous, strategic and private clients change the picture.

| Path | What it is |
|---|---|
| `ALGO_AS_CODED.md` | COVER exactly as implemented in `code/lm/fedlora.py` (constants, step rules, aggregation) |
| `conductor2/qsim.py` | Literal Monte Carlo simulator (M0: quadratic clients, GPT-2 constants) for COVER, top-only, SCAFFOLD, EB-DFC |
| `conductor2/check_tilt*.py` | Numerical checks of Theorem T1 (`02_math/08`) |
| `conductor2/t*.py`, `t*.out` | Experiments and outputs behind the tables in `02_math/08` |
| `bayes/REPORT.md` | Can a Bayesian server beat the coverage floor? (Theorem A0, the cases where the floor can drop, pooled τ̂², Prop W weights) |
| `bayes/bsim.py` | qsim generalised to D coordinates per block, plus the Bayesian rules; `checks_*.py` / `*.out` are its checks |
| `bayes/exp1.py`, `exp1_*.out`, `diag_*` | Tuned-arm experiments and diagnostics behind the Bayes report |
| `optim/` | Optimizer fitted to COVER: EB-DFC-W + polynomial iterate averaging (PP2), theorems O1–O9, fresh-seed confirmation (see `optim/README.md`) |
| `async/` | Asynchronous aggregation |
| `dq/` | Data-quantity weighting and data-size attacks |
| `privacy/` | Privacy and secure aggregation |
| `robust/` | Robust aggregation |
| `strategic/` | Strategic clients |

Run any simulator through the memory guard, for example:
`tools/memguard.sh -m 4G python3 swarm/conductor2/t9.py`

All results here are exploratory (M0, not pre-registered) unless a file says otherwise.
