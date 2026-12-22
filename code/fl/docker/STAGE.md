# Running the live demo

A live federated run with a mid-training kill and rejoin, shown in the dashboard. The commands are Windows PowerShell,
from the repository root; the same stack runs on Linux with `python3` and forward slashes.

## What runs

- Five Flower clients and one server in Docker Compose (project `coverdemo`), each client capped to its own CPU
  share (2, 1.5, 1, 0.75, 0.5).
- The dashboard on **http://127.0.0.1:8501**. It shows the live COVER run beside the FedAvg-n recording in
  `code\fl\dashboard\stage\`.
- `demo_driver.py` starts the stack, follows the run and tells you when to kill and restart client 2.
- The **COVER desktop console** (`code\fl\desktop\`) runs the driver for you and shows the
  dashboard in one window, with Kill and Restart buttons. The terminal route below does the same without it.

## Before the first run

1. Docker Desktop running, with at least 14 GB of memory (Settings → Resources) and a few GB of free disk.
2. Build the image: `docker build -f code/fl/docker/Dockerfile.cpu -t cover-fl:cpu .`
3. `code\fl\dashboard\stage\` holds exactly one `X_FedAvg-n_s<seed>.jsonl` for the seed you will show.

## What the default run does

40 rounds with evaluation every round and model text samples every 5 rounds. The driver kills client 2 after round 24
and restarts it (`--manual-cues` gives you the `k` / `r` buttons instead). A full run on a laptop took about 16 minutes
(seed 416): client 2 failed in round 25 and rejoined in round 27. Final loss was 3.455 for COVER and 3.758 for the
FedAvg-n recording (demo profile, not the GPU campaign settings). For a shorter run, use `--T 12` with
`dashboard\stage_T12\X_FedAvg-n_s416.jsonl` copied into `dashboard\stage\`.

## Start it: desktop console (recommended)

Double-click `code\fl\desktop\dist\COVER-Console.exe` (build it once with the commands in
`code\fl\desktop\README.md`), or from `code\fl\desktop` run `npm start`.

1. The window opens on the live dashboard if the stack is up, otherwise on the recorded runs.
2. Seed **416**, press **Start demo run**. The console runs the driver (preflight, then the
   stack) and switches to the live view by itself when the stack is up.
3. After round 24 the driver kills client 2 by itself (with `--T 12` or `--manual-cues`: the **Kill client 2** button flashes red, press it or K). The dialog tile turns red.
4. At the first failed round **Restart client 2** flashes: press it (or R). About two rounds later the dialog tile shows
   REJOINED.
5. The **Driver log** tab shows everything the driver prints. **Recorded** switches to the fallback
   in one click; **Stop stack** runs `docker compose down`.

## Start it: terminal

```powershell
py code\fl\docker\demo_driver.py --seed 416
```

The driver checks Docker, the image, the disk, the override file and the seed's schedule (it stops with exit 3 if
any fails), then brings the stack up. When it prints **stack up**, open a fresh browser tab on
`http://127.0.0.1:8501` and press Ctrl+F5. Wait until the badge reads **LIVE**.

During the run:

- After round 24 it prints **KILL NOW (auto)** and kills client 2 itself (with `--T 12` or `--manual-cues` it waits for `k`). Its tile turns red.
- At the first failed round it prints **RESTART NOW**. Press `r`: client 2 starts again.
- About two rounds later it prints **REJOINED**: the tile shows the REJOINED tag.
- At the end it prints **DONE** with the losses and saves everything under `code\fl\docker\out\<time>\`.

Useful options:

| Option | Use |
|---|---|
| `--auto-cue` | the driver kills and restarts by itself (rehearsal) |
| `--no-kill` | a plain run with no kill (warm-up) |
| `--attach` | follow a stack that is already running (after closing the terminal) |
| `--seed 100` | fallback seed; then put `X_FedAvg-n_s100.jsonl` in `stage\` instead |

The stack stays up after DONE, so the dashboard keeps showing the run. Stop it with:

```powershell
docker compose -p coverdemo -f code\fl\docker\docker-compose.yml -f code\fl\docker\docker-compose.stage.yml down
```

## If something goes wrong

The driver prints **DEAD: <reason>** if the run stalls or the server crashes. Then switch, within 15 s, to the
recorded run:

```powershell
py code\fl\dashboard\server.py --port 8502 --events code\fl\dashboard\recordings\events.jsonl --replays code\fl\dashboard\recordings
```

Open `http://127.0.0.1:8502` and press Play.

## The dashboard alone (no Docker)

To show only recordings, for development or a rehearsal:

```powershell
py code\fl\dashboard\server.py --port 8502 --replays code\fl\dashboard\recordings
```

Options in the address bar: `?big=1` (larger type for the projector; also View → Large text).

## Timings on a laptop (demo profile, kill after round 2)

| Seed | Launch to first round | Kill to rejoin | Whole run |
|---|---|---|---|
| 416 (3 runs) | 69–76 s | 91–98 s | 6.3–6.7 min |
| 100 | 62 s | 87 s | about 5 min |

The one-time setup upload is 226.5 MB per client.
