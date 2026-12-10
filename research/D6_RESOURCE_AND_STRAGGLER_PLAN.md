# D6 — Wall-Clock, Resource & Straggler Experiment Plan

**Owner:** Owner A (primary; Owner B contributes to analysis — `PS_TEAM_PLAN.md` §1–2)  
**Base Commit (`main`):** `aa63a48e5893cef1709b5ea74db39fe72c09ee2f` (`aa63a48`)  
**Status:** Read-only trace of metrics, gap analysis, and experiment protocol.

---

## 1. Existing Metrics Trace (Verified on `aa63a48`)

### Per-Client & Round Fields Currently Emitted (`core.py`, `flower_apps.py`, `events.py`)
1. **`train_s` (client local SGD wall time in seconds):**
   - Measured in `core.client_fit` (`code/fl/cover_fl/core.py:213-215`) around `fed.local(...)`.
   - **Verified on `main` (`aa63a48`):** PR #15 (`189572e`) updated protected `flower_apps.py` so `ClientApp.train()` forwards `"train_s": float(out["train_s"])` (`flower_apps.py:236`) and `make_server_app` extracts `train_s=float(m["train_s"]) if "train_s" in m else None` (`flower_apps.py:324`).
   - `ServerLogic.aggregate_round` (`core.py:526-527`) emits `"train_s"` for reporting clients (`None` for `absent`/`skipped`/`failed`).
   - **Caveat:** `train_s` measures **only** `fed.local(...)` (no tensor unpacking/packing, no network RTT, no queue/wait time).
2. **Communication bytes (`up_bytes`, `down_bytes`):**
   - `up_bytes` (`core.py:503-506`): `4 * sum(v.numel() for l in range(_low_k, FL.L) for v in self.theta[l])` (LoRA-B float32 payload size for `lowest..11`). Note: `core.py` counts **one** set of `L - lowest` blocks (the `rep` payload), whereas `flower_apps.py:234` actually transmits **both** `rep` and `raw` (`2x` over the wire for transport parity with `FedAvg-n`).
   - `down_bytes` (`core.py:501`): `4 * sum(v.numel() for th in self.theta for v in th)` (whole LoRA-B state, float32). Does not include `A` matrices (`A_arrays()`).
3. **Round wall-clock (`wall_s`):**
   - `core.py:384,543`: `wall_s` in `round` event measures **server-side** `aggregate_round` + `evaluate` time only — **not** total round wall-clock time including client training + straggler wait!
4. **Server-internal straggler timing (`flower_apps.py`):**
   - `_Roster` (`flower_apps.py:153,159-164,191`) tracks `sec_per_step[k]` (end-to-end RTT/step latency `lat[i] / steps[k]`) and uses it for `wait_for(k, steps)`, but **never writes `sec_per_step` or straggler wait/timeout duration to `events.py`**.
5. **Peak RAM / CPU utilization:**
   - **Not measured or logged anywhere in `cover_fl` or `events.py`.** Only static T4 GPU peak MiB exists (`code/results/lm/bench_cost.jsonl`, `research/d4/theory_budget.md`).
6. **Existing Compose Heterogeneity Config (`docker-compose.yml`, `profiles.py`):**
   - `docker-compose.yml:28-92` sets container limits: `client0` (`2.0` CPU, `3g`), `client1` (`1.5` CPU, `2560m`), `client2` (`1.0` CPU, `2560m`), `client3` (`0.75` CPU, `2g`), `client4` (`0.5` CPU, `2g`), `COVER_FL_THREADS=2`.
   - `profiles.py:34` defines `"demo"` (`TAU=[8, 4, 2, 1, 1]`, `LOWEST=[0, 0, 0, 10, 10]`, `SEQ_CUT=32`, `BATCH=2`).

---

## 2. D4 vs. D6 Distinction (No Duplication)

- **D4 (already done on CPU/T4):** Single-device compute/memory/upload cost ratios (`bench_cost.jsonl`, `research/d4/cost_model.out`).
- **D6 (Owner A + Owner B):** System-level **multi-node Compose wall-clock dynamics** under real CPU caps (`2.0..0.5` CPUs):
  1. Actual per-node `train_s` vs. CPU allocation under `COVER` (`TAU=[8,4,2,1,1]`) vs. `FedAvg-n` (`TAU=[8,4,2,1,1]`, `LOWEST=[0,0,0,10,10]`) vs. equal-step `full-same` (`TAU=[8,8,8,8,8]`)? *(Note: `full-same` is already supported by `FL.alloc` in `fedlora.py:277` and `DC.Arm` in `dc_arms.py:109`!)*
  2. Total round wall-clock time (from `compose_server.py` / host poller timestamps, since `ev["wall_s"]` is server-only) and straggler idle time (`max_k train_s - min_k train_s` / wait overhead).
  3. Wait-for-all (`COVER_FL_ROUND_TIMEOUT` large/unset) vs. aggressive straggler-drop (`COVER_FL_ROUND_TIMEOUT` tuned below slow client's round time) — measuring quality (`xent`, `weak`) vs. wall-clock time-to-quality.
  4. Container peak RAM (`docker stats --no-stream`) across `server` and `client0..client4`.

---

## 3. Experiment Protocol & Results Template (Independent CPU/Compose Work)

### Controlled Compose Protocol (Local Host, `demo` profile, `world=X`, `T=12`, `eval_every=3`)
- **Fixed host conditions:** Close background GPU/CPU workloads; record host CPU model, Docker Desktop CPU/RAM allocation, and `COVER_FL_THREADS=2`.
- **Arms / Regimes to compare (seed `100`, repeatable on `101, 102`):**
  1. **R1 — `COVER-clip` (or `COVER-rtr2-r0-clip` once M4 lands), wait-for-all (`COVER_FL_ROUND_TIMEOUT=300`):** Heterogeneous `TAU=[8,4,2,1,1]`, full depth `lowest=0` for all.
  2. **R2 — `FedAvg-n`, wait-for-all (`COVER_FL_ROUND_TIMEOUT=300`):** `TAU=[8,4,2,1,1]`, top-only `LOWEST=[0,0,0,10,10]` for weak clients `3,4`.
  3. **R3 — `full-same-clip` (if `resolve_hp` or explicit `--eta-s 1.0 --beta 0.5`), wait-for-all:** Equal steps `TAU=[8,8,8,8,8]` on heterogeneous CPUs (`2.0..0.5`) — demonstrates straggler bottleneck when weak devices are forced to match strong devices' steps.
  4. **R4 — `COVER-clip` (or M4), tight straggler deadline (`COVER_FL_ROUND_TIMEOUT=D`):** Set `D` below `client4`'s measured R1 round time (e.g., `0.5 * max_train_s`), triggering `_Roster` straggler drops/silence, comparing convergence-per-wall-second against R1.
- **Measurements collected (no `events.py` edits required):**
  - `events.jsonl` per run: `train_s`, `up_bytes`, `down_bytes`, `eval.xent`, `eval.weak`, `eval.worst`, `status`.
  - Host-side Compose wrapper / poller: wall-clock timestamp of each flushed event line (gives true end-to-end round wall time = `t_round_i - t_round_{i-1}`) + periodic `docker stats --no-stream --format ...` sampling for container peak RSS/CPU%.

### Results Table Template (for Owner B Analysis)

| Run ID | Arm | Timeout (s) | Seed | Total Wall (s) | Mean Round Wall (s) | `train_s` per client `c0..c4` (mean s) | Straggler Gap `max-min train_s` (s) | Dropped/Silent Rounds | Peak Mem `c0..c4` (MiB) | Final `xent` | Final `weak` |
|---|---|---|---|---|---|---|---|---|---|---|---|
| `D6-R1-s100` | `COVER-clip` | `300` | `100` | | | | | | | | |
| `D6-R2-s100` | `FedAvg-n` | `300` | `100` | | | | | | | | |
| `D6-R3-s100` | `full-same-clip` | `300` | `100` | | | | | | | | |
| `D6-R4-s100` | `COVER-clip` | `<D>` | `100` | | | | | | | | |

---

## 4. Dashboard Integration Dependencies

- **Current `main` (`aa63a48`):** `code/fl/docker/dashboard.py` only prints `[dashboard] round=...` to stdout and does **not** render `train_s`, `up_bytes`, `down_bytes`, or `influence`.
- **Tarun's `origin/dashboard/v1` (unmerged):** Contains `code/fl/dashboard/server.py`, `stream.py`, `static/{app.js,charts.js,store.js}`, and `replays/*.jsonl` (no `events.py` modifications).
- **Dependency:** Owner A must check with Tarun (Owner B) whether `origin/dashboard/v1` already reads `train_s`, `up_bytes`, `down_bytes`, and `influence` from `cover-fl/v1`, and whether `docker-compose.yml`'s `dashboard` service should launch `code/fl/dashboard/server.py` once `dashboard/v1` merges.

---

## 5. Independent Work vs. External Dependencies

| Task | Status | Can Be Done Independently | External Dependencies | Recommended Next Action |
|---|---|---|---|---|
| Build read-only D6 measurement wrapper (host event-line timer + `docker stats` collector) | Not started | **Yes** (new script under `research/d6/` or `code/fl/docker/` without modifying protected files) | None | Design & write non-invasive Compose benchmark runner once approved |
| Run R1–R4 Compose heterogeneity experiments (`COVER-clip`, `FedAvg-n`, `full-same-clip`, tight timeout) | Not started | **Yes** (using `COVER-clip` on `demo` profile; note `cover-fl:cpu` needs `core.py` M6, already in `main`) | Re-run with `COVER-rtr2-r0-clip` after M4 (`#4`) lands | Run baseline R1–R4 on `demo` profile, export CSV/JSONL for Owner B |
| Expose true round wall-clock or peak RAM in `events.py` | Not in `events.py` | **No** (`events.py` is protected) | Jemin + Tarun (`events.py` schema bump or keep as optional host-measured sidecar) | Ask Tarun/Jemin whether host-side timing/RAM sidecar is enough vs. adding optional fields to `events.py` |
| Dashboard live cost/straggler panel | `dashboard/v1` unmerged | **No** (Owner B owns dashboard) | Tarun merging `dashboard/v1` | Coordinate schema/JSONL expectations with Tarun |
