# Stage recordings

The stage dashboard (`docker-compose.stage.yml`) loads every `*.jsonl` here next to the live run.
Put exactly one file here: `X_FedAvg-n_s<seed>.jsonl` for the demo seed, recorded on the demo laptop with the
same config and round timeout as the live run (plan OP4). Do not put COVER recordings here: they share the live
session key, and the newest run per method is shown, so a recording could replace the live run on screen.

Data files in this folder are exempt from the dashboard code freeze.
