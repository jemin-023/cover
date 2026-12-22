# COVER dashboard

Read-only live view of the `cover-fl/v1` event stream. Python standard library and plain JavaScript: no installs, no
build step, no internet.

```bash
python code/fl/dashboard/server.py --events path/to/events.jsonl   # then open http://127.0.0.1:8501
python -m unittest discover -s code/fl/dashboard/tests             # tests
node code/fl/dashboard/tests/test_store.mjs                        # influence and cost numbers (needs Node 22.7+)
```

On Windows use `py` instead of `python`. Without `--events` it reads `$COVER_FL_EVENTS` (default `/events/events.jsonl`);
replays work without any event file.

| File | What it does |
|---|---|
| `stream.py` | reads the live file and the archived runs beside it, validates each event with `cover_fl/events.py` |
| `server.py` | serves the page, `/api/replays` and the live `/api/stream` (GET only) |
| `static/` | the page: `store.js` (numbers), `charts.js` (SVG), `app.js` (panels) |
| `live/` | `telemetry.json` written by `docker/telemetry.py` (git-ignored); served at `/api/telemetry` |
| `static/hood.js` | the "Under the hood" tab and the hardware part of the device tiles |
| `make_replay.py` | rebuilds `replays/` from recorded GPT-2 rows (needs numpy) |

Replays hold real per-device losses and the real device schedule of development seeds (checked against the recorded
step totals). Accuracy, norms and timings were not recorded; the schema needs those keys, so they are 0.0 in the
files, listed in `run_start.replay.not_recorded`, and never drawn. Replays are for rehearsal and as a fallback, not evidence:
the COVER variant was selected on these seeds (`prereg_lm9.md` dev runs).

Influence and cost panels (M6, SPEC 6.1):
- They use `influence`, `up_bytes`, `train_s`, `down_bytes` when the stream has them. Replays and a core without M6 do not;
  the panels then say so. A missing value is shown as a dash, never as 0.
- Pull of a device = mean share / mean equal share (1 / number of reporters that round), over the rounds where it has a
  share. This is the ratio of `prereg_lm10.md`; the marked 1.25 is its I2 bound, preregistered for client 0 over 20 seeds. On
  the page it is a live indicator, and a device is only flagged after 3 rounds.
- Downloads are counted for the rounds the device answered (`ok`, `crashed`); a killed device counts as nothing. The sketch is not counted.
- Under Flower, reporters have no `train_s` until `flower_apps.py` forwards it, so training time stays empty.

`recordings/` holds one real Compose run per method (world X, seed 100, demo profile, M6 core 8dab065) as a stage fallback.
It opens as FINISHED and can be played back:

```bash
python code/fl/dashboard/server.py --events code/fl/dashboard/recordings/events.jsonl
```

In Docker Compose the `dashboard` service runs this server and publishes http://127.0.0.1:8501 (`DASHBOARD_PORT`):

```bash
docker compose -f code/fl/docker/docker-compose.yml up -d
```

Stage notes:
- Use `up -d`. With `--abort-on-container-exit` the dashboard stops when the run ends and the result disappears.
- Run `docker compose ... down -v` between demos. The `events` volume otherwise keeps the previous COVER run, and the
  page would show it as finished while the new FedAvg run is still going.
- Compose mounts this folder into the container; do not bake it in: `.dockerignore` drops `*.jsonl`, so the replays would vanish.

Under the hood (live hardware and proof, all optional):
- `py code/fl/docker/telemetry.py --project coverdemo --out code/fl/dashboard/live/telemetry.json` samples Docker and `nvidia-smi`
  every second. The dashboard shows "telemetry offline" when the file is missing or has not changed for 5 s (measured on the
  server's clock), and greys the hardware parts for replays and recorded runs.
- `/api/events_tail?n=60`, `/api/proof`, `/events/events.jsonl` and `/events/proof.ndjson` (download). `proof.ndjson` is written
  beside `events.jsonl` by `cover_fl/proof.py` (fingerprint of the global LoRA weights and greedy text samples per domain).
- Rehearse without Docker: `py code/fl/dashboard/tests/fake_live.py --dir <tmp>` and start the server with
  `--events <tmp>/events.jsonl --live-dir <tmp>/live`. Everything it shows except the replayed events is made up.
