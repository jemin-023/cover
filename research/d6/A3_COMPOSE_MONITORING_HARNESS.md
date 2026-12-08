# Task A3 (D6) — External Docker Compose Monitoring Harness

**Base Commit (`main`):** `aa63a48e5893cef1709b5ea74db39fe72c09ee2f` (`aa63a48`)  
**Harness Script:** `research/d6/monitor_compose.py`  
**Sample Validation Outputs:** `research/d6/out/sample_inprocess.jsonl`, `research/d6/out/a3_sample_smoke_summary.json`, `research/d6/out/a3_sample_smoke_rounds.csv`

---

## 1. Architecture & Design (Non-Invasive)

`research/d6/monitor_compose.py` monitors `code/fl/docker/docker-compose.yml` externally without modifying `core.py`, `events.py`, `flower_apps.py`, `docker-compose.yml`, or any Dockerfile:

- **Compose Service Discovery (`_compose_container_map`):** Polls `docker compose ps -a --format json` and `docker inspect --format {{.RestartCount}}` across all 7 services (`server`, `client0`–`client4`, `dashboard`).
- **Container Resource Sampling (`_sample_docker_stats`):** Polls `docker stats --no-stream --format {{json .}}` every `--poll-s` seconds (default `2.0`), parsing `CPUPerc` and `MemUsage` into MiB (`_parse_mem_mib`) and tracking `containers_peak_ram_mib[service] = max(mem_mib)`.
- **Host-Side Round Wall-Clock Timing:** Reads `/events/events.jsonl` from `server` (`docker compose exec -T server cat /events/events.jsonl`) and timestamps the first host observation of each `round` event (`seen_times[idx]`), computing `host_round_wall_s = t_seen[r] - t_seen[r-1]` alongside `core.py`'s server-only `wall_s`.
- **Application vs. Wire Communication Accounting (`analyze_events`):**
  - **Application-reported:** `app_up_bytes_sum` (sum of `up_bytes` over reporting clients) and `app_down_bytes_per_client` (`down_bytes`).
  - **Independently calculated wire payload estimates (from A1):**
    - `wire_up_bytes_est = 2 * app_up_bytes_sum` (because `flower_apps.py:234` sends both `rep` and `raw`).
    - `wire_down_bytes_est_total = n_planned * (down_bytes + 1,769,472)` (because `flower_apps.py:305` sends both `theta` and `A[0..11]`).
    - `wire_sketch_up_bytes_est = 5 * 226,492,416 = 1,132,462,080` B (once at init for `W[0..11]`).

---

## 2. Smoke-Test & Validation Results

1. **Offline Event-Stream Smoke Validation (`--from-events`) — PASSED:**
   - Generated a real M6 event stream via `python -m cover_fl.run --engine inprocess --world X --arm COVER-clip --seed 100 --T 2 --eval-every 1 --profile tiny --device cpu --out research/d6/out/sample_inprocess.jsonl`.
   - Ran `python research/d6/monitor_compose.py --from-events research/d6/out/sample_inprocess.jsonl --exp-id a3_sample_smoke --out-dir research/d6/out` (exit code `0`).
   - Verified `a3_sample_smoke_summary.json` and `a3_sample_smoke_rounds.csv` captured `2` rounds (`server_wall_s` `1.70 s` / `1.75 s`), per-client `train_s` (`c0` `1.63 s` mean, `c4` `0.40 s`), `straggler_gap_s` (`0.83 s`, `1.22 s`), `app_up_bytes_sum` (`5,898,240` / `4,423,680`), `wire_up_bytes_est` (`11,796,480` / `8,847,360`), and `wire_sketch_up_bytes_est` (`1,132,462,080`).
2. **Live Docker Compose Smoke Test — BLOCKED (Not Executed):**
   - `docker info` failed to connect to `//./pipe/dockerDesktopLinuxEngine` (Docker Desktop daemon is currently stopped).
   - Additionally, the existing local `cover-fl:cpu` image (`408b2a3efa8b`, built prior to PR #15 and PR #17) predates `_Roster`, `train_s` forwarding in `flower_apps.py`, and M6 fields in `core.py`; an authorized rebuild of `cover-fl:cpu` from `main` (`aa63a48`) is required before running live Compose A4 experiments.

---

## 3. Known Limitations & Missing Metrics

- **`host_round_wall_s` precision:** Bounded by `--poll-s` (default `2.0 s`) and `docker compose exec` latency.
- **No gRPC/protobuf framing overhead:** `wire_*_est` reflects raw `float32` tensor sizes (matching A1), excluding `.npy` `128`-byte headers and gRPC framing.
- **Single-arm assumption per `/events/events.jsonl`:** `compose_server.py` overwrites `/events/events.jsonl` between arms in multi-arm `COMPOSE_ARMS` runs and archives each arm to `/events/<world>_<arm>_s<seed>.jsonl`. For A4, run one arm per `monitor_compose.py` invocation (`--arms COVER-clip`, etc.) so every round is captured cleanly.
- **Offline mode:** `containers_peak_ram_mib` and `host_round_wall_s` are empty/`null` when `--from-events` is used without a live Docker daemon.

---

## 4. Reproduction Instructions

Once Docker Desktop is running and `cover-fl:cpu` has been rebuilt from `main` (`aa63a48`):

```powershell
cd d:\iitb_perceptron
.\.venv-lm\Scripts\python.exe research\d6\monitor_compose.py `
  --project cover-d6-smoke `
  --exp-id smoke_demo_s100 `
  --arms COVER-clip `
  --world X --seed 100 --T 4 --eval-every 2 --profile demo --round-timeout 120 `
  --out-dir research\d6\out
```
