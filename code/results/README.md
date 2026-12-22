# code/results

Stored outputs of every experiment: raw rows (`.json`, `.jsonl`), logs and analyses (`.txt`).

| Path | What it holds |
|---|---|
| [`lm/`](lm) | GPT-2 and TinyLlama campaigns: rows, preregistrations, analyses |
| `confirm_c*`, `wp2_*`, `wp3_*`, `floor_slack_*` | Confirmatory runs on the small-network testbed |
| `smallnet_*`, `toy_sim_*`, `server_*`, `adam_*`, `e19_*`, `k*` | Exploratory small-network experiments |
| `check_*.txt` | Outputs of the numerical checks of the theory |
| `dfc/`, `dq/`, `async/`, `strategic/` | Drift correction, data-quantity, asynchronous and strategic-client studies |

Logs are kept as produced, so some contain absolute paths from the machine that ran them.
