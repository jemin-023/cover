# COVER dashboard

Read-only live view of the `cover-fl/v1` event stream. Python standard library and plain JavaScript: no installs, no
build step, no internet.

```bash
python code/fl/dashboard/server.py --events path/to/events.jsonl   # then open http://127.0.0.1:8501
python -m unittest discover -s code/fl/dashboard/tests             # tests
```

On Windows use `py` instead of `python`. Without `--events` it reads `$COVER_FL_EVENTS` (default `/events/events.jsonl`);
replays work without any event file.

| File | What it does |
|---|---|
| `stream.py` | reads the live file and the archived runs beside it, validates each event with `cover_fl/events.py` |
| `server.py` | serves the page, `/api/replays` and the live `/api/stream` (GET only) |
| `static/` | the page: `store.js` (numbers), `charts.js` (SVG), `app.js` (panels) |
| `make_replay.py` | rebuilds `replays/` from recorded GPT-2 rows (needs numpy) |

Replays hold real per-device losses and the real device schedule of development seeds (checked against the recorded
step totals). Accuracy, norms and timings were not recorded; the schema needs those keys, so they are 0.0 in the
files, listed in `run_start.replay.not_recorded`, and never drawn. Replays are for rehearsal and as a fallback, not evidence:
the COVER variant was selected on these seeds (`prereg_lm9.md` dev runs).

Stage notes:
- Run `docker compose ... down -v` between demos. The `events` volume otherwise keeps the previous COVER run, and the
  page would show it as finished while the new FedAvg run is still going.
- Mount this folder into the container, do not bake it in: `.dockerignore` drops `*.jsonl`, so the replays would vanish.
