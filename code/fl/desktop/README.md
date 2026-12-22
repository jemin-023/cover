# COVER desktop console

One window for the stage: it runs `code/fl/docker/demo_driver.py`, shows the dashboard, and turns the driver's
KILL NOW / RESTART NOW cues into buttons. Electron; Windows first.

## Run it

```powershell
cd code\fl\desktop
npm install          # once, needs the internet; fetches Electron into node_modules\
npm start
```

## Build the stage executable

```powershell
cd code\fl\desktop
npm run icon         # renders ..\dashboard\static\icon.svg to build\icon.png
npm run dist         # writes dist\COVER-Console.exe (portable, no installer)
```

The exe finds the repository by looking upwards from where it sits for `code\fl\docker\demo_driver.py`. Keep it
inside the checkout (`dist\` is fine) or set `COVER_REPO` to the checkout folder. Python must be on `PATH` as `py`
(override with `COVER_PY`), and Docker Desktop must be running for a live run.

## What it does

| Control | Effect |
|---|---|
| Start demo run | `py -u code\fl\docker\demo_driver.py --seed <416 or 100> --S 74 --cues-stdin [--auto-cue]` |
| Kill client 2 / Restart client 2 (or K / R) | enabled only while the driver shows the cue; sends `k` / `r` to the driver |
| Stop stack | stops the driver, then `docker compose -p coverdemo ... down` (never `-v`) |
| Live / Recorded | `http://127.0.0.1:8501` (Compose dashboard) / `http://127.0.0.1:8502` (`server.py` on `dashboard\recordings`, started on demand) |

The page itself is the dashboard (`code/fl/dashboard/static`); the console adds its toolbar row and the driver
log through `preload.js`, which exposes only those calls. Navigation is limited to the two local dashboards.

## Design

The window is the dashboard itself, in its own design (flat surfaces, hairline rules, Segoe UI), with a normal
Windows frame. The page is split into tabs (Overview, Participation, Layers, Loss, Influence, Gain and cost, Devices). The app adds one toolbar row and a Driver log tab, both hidden in a browser. Colours stay the
dashboard's: COVER green for the method and for everything good (trained, better, live, rejoined), orange for the
FedAvg baseline, red only for failures and the Kill cue. Status cells use no symbols or badges: each status has its own fill (solid, hatched, outlined, grey, red), so nothing
depends on colour alone.

## Test mode

`COVER_TEST=<seed>` with `COVER_TEST_DIR=<folder>` makes the app press its own Start, Kill and Restart buttons
during a real run, save window shots (`before`, `cue-k`, `cue-r`, `rejoined`, `end`) and quit. Never set it on stage.
