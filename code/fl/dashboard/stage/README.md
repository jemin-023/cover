# Baseline recording for the live demo

The demo stack (`docker-compose.stage.yml`) loads every `*.jsonl` here next to the live run, so the dashboard shows
COVER training beside a FedAvg-n run of the same seed.

Keep exactly one file here, `X_FedAvg-n_s<seed>.jsonl`, recorded on the same machine with the same configuration and
round timeout as the live run. Do not put COVER recordings here: they share the live session key, and the newest run per
method is shown, so a recording could replace the live run on screen.
