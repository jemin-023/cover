# Starting the COVER demo

Windows PowerShell, from the repo root `D:\iitb`. The full runbook with timings is §7.5 of `DEVELOPMENT_PLAN.md`;
this page is the short version.

## What runs

- Five Flower clients and one server in Docker Compose (project `coverdemo`), each client capped to its own CPU
  share (2, 1.5, 1, 0.75, 0.5).
- The dashboard on **http://127.0.0.1:8501**. It shows the live COVER run beside the FedAvg-n recording in
  `code\fl\dashboard\stage\`.
- `demo_driver.py` starts the stack, follows the run and tells you when to kill and restart client 2.
- **The COVER desktop console** (`code\fl\desktop\`), runs the driver for you and shows the
  dashboard in one window, with Kill and Restart buttons. The terminal route below does the same without it.

## Once, before the day

1. Docker Desktop running, with at least 14 GB of memory (Settings → Resources). C: needs at least 2 GB free.
2. The image is already built: `docker image inspect cover-fl:cpu` must print JSON. **Never build on stage.**
3. `code\fl\dashboard\stage\` holds exactly one `X_FedAvg-n_s<seed>.jsonl` for the seed you will show.

## The 15-minute slot (from 16 Dec: 40 rounds, automatic kill)

Defaults now: **40 rounds, evaluation every round** (the reference rule evaluates even rounds plus the last 4, so the
loss chart has 22 points), text samples every 5 rounds, and the driver **kills and restarts client 2 by itself**
right after round 24 (`--manual-cues` gives the k / r buttons back). Rehearsal 16 Dec 03:13 (s416): **16 min 21 s**
from Start to DONE (S 69 s, about 22.8 s per round), killed after r24, failed r25, rejoined r27 (K 98 s);
round 40: xent 3.455, weak 3.069, worst 4.340. FedAvg-n recording beside it: 3.758, 3.702, 4.234.

- Press **Start demo run about 2 minutes before you start talking** (seed 416, Auto cues does not matter now).
- Present (about 8 min) while it trains. The kill fires about 10.3 min after Start, i.e. about 8 min into your talk,
  when you switch to the software. REJOINED shows about 1.5 min later. DONE about 14.5 min into the talk.
- Proof for the judges: the **Under the hood** tab (real containers, live CPU, raw event stream) and the model's
  text samples changing every 5 rounds next to plain GPT-2.
- Before the slot: **pause Windows Update** (Settings, Windows Update, Pause) and check C: has more than 3 GB free.
  On 16 Dec C: fell by about 4 GB during one run while Windows Update was staging.
- Backups: the 12-round show is `py code\fl\docker\demo_driver.py --seed 416 --T 12` with
  `dashboard\stage_T12\X_FedAvg-n_s416.jsonl` copied back into `dashboard\stage\`; the 40-round, eval-every-5
  baseline is kept in `dashboard\stage_T40_e5\` (use with `--eval-every 5`).

## Start it: desktop console (recommended)

Double-click `code\fl\desktop\dist\COVER-Console.exe` (build it once with the commands in
`code\fl\desktop\README.md`), or from `code\fl\desktop` run `npm start`.

1. The window opens on the live dashboard if the stack is up, otherwise on the recorded runs.
2. Seed **416**, leave **Auto cues** off, press **Start demo run**. The console runs the driver (preflight, then the
   stack) and switches to the live view by itself when the stack is up.
3. After round 24 the driver kills client 2 by itself (with `--T 12` or `--manual-cues`: the **Kill client 2** button flashes red, press it or K). The dialog tile turns red.
4. At the first failed round **Restart client 2** flashes: press it (or R). About two rounds later the dialog tile shows
   REJOINED.
5. The **Driver log** tab shows everything the driver prints. **Recorded** switches to the fallback (rung 2)
   in one click; **Stop stack** runs `docker compose down`.

## Start it: terminal

```powershell
py code\fl\docker\demo_driver.py --seed 416
```

The driver checks Docker, the image, the disk, the override file and the seed's schedule (it stops with exit 3 if
any fails), then brings the stack up. When it prints **stack up**, open a fresh browser tab on
`http://127.0.0.1:8501` and press Ctrl+F5. Wait until the badge reads **LIVE**.

During the run:

- After round 24 it prints **KILL NOW (auto)** and kills client 2 itself (with `--T 12` or `--manual-cues` it waits for `k`). Press `k`: the driver kills client 2 (dialog). Its tile turns red.
- At the first failed round it prints **RESTART NOW**. Press `r`: client 2 starts again.
- About two rounds later it prints **REJOINED**: the tile shows the REJOINED tag.
- At the end it prints **DONE** with the losses and saves everything under `code\fl\docker\out\<time>\`.

Useful options:

| Option | Use |
|---|---|
| `--auto-cue` | the driver kills and restarts by itself (rehearsal) |
| `--no-kill` | a plain run with no kill (warm-up) |
| `--slot-start 14:05 --S 74` | prints when to start so that the kill lands about 50 s into the slot |
| `--attach` | follow a stack that is already running (after closing the terminal) |
| `--seed 100` | fallback seed; then put `X_FedAvg-n_s100.jsonl` in `stage\` instead |

The stack stays up after DONE, so the dashboard keeps showing the run. Stop it with:

```powershell
docker compose -p coverdemo -f code\fl\docker\docker-compose.yml -f code\fl\docker\docker-compose.stage.yml down
```

## If something goes wrong

The driver prints **DEAD: <reason>** if the run stalls or the server crashes. Then switch, within 15 s, to the
recorded run (start it before the slot, in a second tab):

```powershell
py code\fl\dashboard\server.py --port 8502 --events code\fl\dashboard\recordings\events.jsonl --replays code\fl\dashboard\recordings
```

Open `http://127.0.0.1:8502` and press Play. Say "a recorded kill run from this laptop".

## The dashboard alone (no Docker)

To show only recordings, for development or a rehearsal:

```powershell
py code\fl\dashboard\server.py --port 8502 --replays code\fl\dashboard\recordings
```

Options in the address bar: `?big=1` (larger type for the projector; also View → Large text).

## Measured on this laptop (14 Dec, demo profile, kill after round 2)

| Seed | Launch to first round (S) | Kill to rejoin (K) | Whole run |
|---|---|---|---|
| 416 (3 runs) | 69–76 s | 91–98 s | 6.3–6.7 min |
| 100 | 62 s | 87 s | about 5 min |

Pass `--S 74` (seed 416) to `--slot-start`. Docker needs 14 GB of memory (`%UserProfile%\.wslconfig`, set 14 Dec). One-time init upload is 226.5 MB per client; the dashboard notes it.
