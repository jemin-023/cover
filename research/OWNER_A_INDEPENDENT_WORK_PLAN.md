# Owner A — Consolidated Independent Work Plan (D2, D6, D10)

**Base Commit (`main`):** `aa63a48e5893cef1709b5ea74db39fe72c09ee2f` (`aa63a48`)  
**Reports Referenced:**
- `research/D2_DROPOUT_AND_DEMO_AUDIT.md`
- `research/D6_RESOURCE_AND_STRAGGLER_PLAN.md`
- `research/D10_PRIVACY_AND_ISOLATION_DESIGN.md`

---

## 1. Summary of Verified Baseline (`aa63a48`)

- **D2 (Dropout/Churn):** `core.py` handles simulated crashes, world `L` departures, and 0-reporter rounds; `flower_apps.py` (PR #15) implements `_Roster` fast dropout/rejoin + adaptive `wait_for(k, steps)`; `dropout_check.py` and `test_m5_dropout.py` exist. **Missing:** M4 (`#4`: `COVER-rtr2-r0-clip` + `PP2`), `demo.sh`, `dashboard/v1` merge, and live `dropout_check.py` verification on `aa63a48`.
- **D6 (Resource/Performance):** `flower_apps.py` (PR #15) **already forwards `train_s`** to `core.py` (M6, PR #17), so `events.jsonl` in Compose now records `train_s`, `up_bytes`, `down_bytes`, and `influence`. **Missing:** end-to-end round wall-clock (`ev["wall_s"]` is server-only), per-container peak RAM (`docker stats`), and Compose experiments comparing `COVER` vs `FedAvg-n` vs `full-same` under wait-for-all vs tight `COVER_FL_ROUND_TIMEOUT`.
- **D10 (Privacy):** Wire protocol sends only `client_sketch` base-weight gradients and `client_fit` LoRA-B deltas; `02_math/13_privacy_secagg.md` + `Privacy.lean` (26 theorems) cover SecAgg/DP theory. **Missing:** per-container own-shard isolation (`Dockerfile.*` still bakes all 10 `.npy` files and `core.prepare` loads all 5 shards in every container) and empirical GPT-2 privacy/leakage measurements (`client_sketch` vs `client_fit` + MIA).

---

## 2. Work That Can Begin Immediately (Independent, Non-Invasive)

All items below can be executed in `research/d6/` and `research/d10/` without modifying protected files or waiting on M4/dashboard merges:

| ID | Direction | Task | Deliverable | Why Independent |
|---|---|---|---|---|
| **A1** | **D10** | Byte-level "What leaves the device" inventory (`client_sketch` vs `client_fit` exact tensor shapes & byte counts) | `research/d10/wire_inventory.md` | Pure code/tensor inspection of `fedlora.py` & `flower_apps.py` |
| **A2** | **D10** | Empirical MIA (train vs test CE gap per client `0..4`) + gradient-inversion risk probe (`client_sketch` `W`-grad vs `client_fit` LoRA-B delta) on CPU `tiny` | `research/d10/` diagnostic script & `.out`/`.md` | Uses existing `core.py`/`fedlora.py` read-only on CPU |
| **A3** | **D6** | Host-side Compose benchmark & resource-monitor script (event-line timestamps + `docker stats --no-stream` peak RSS/CPU% + CSV aggregator for Owner B) | `research/d6/bench_compose.py` (or `code/fl/docker/`) | Reads `/events/events.jsonl` & `docker stats` externally; no `events.py` edits |
| **A4** | **D6** | Baseline Compose heterogeneity runs (`demo` profile, `world=X`, `seed=100`): `COVER-clip`, `FedAvg-n`, `full-same-clip`, and tight-timeout straggler drop (`COVER_FL_ROUND_TIMEOUT`) | Raw `events.jsonl` + summary table in `research/d6/` | Runs against `aa63a48` (`COVER-clip` baseline); re-run with M4 once `#4` lands |
| **A5** | **D2** | Live `dropout_check.py --arm COVER-clip --reference` verification on `aa63a48` (requires authorized `cover-fl:cpu` rebuild first) | Pass log & round-timeline output | Script already exists in `code/fl/docker/dropout_check.py` |

---

## 3. Work Awaiting Team Clarification / External Dependencies

| ID | Direction | Task | Blocked By / Clarify With |
|---|---|---|---|
| **B1** | **D2 / Floor** | Implement M4 (`#4`: `COVER-rtr2-r0-clip` + `PP2`) in `core.py` & verify `test_m4_final.py` | **Jemin:** confirm whether `test_m4_final.py` / `SPEC.md` M4 is ready or if Owner A should draft `core.py` changes from Issue `#4` checklist first |
| **B2** | **D10** | Implement per-container own-shard mounts in `Dockerfile.cpu` + `docker-compose.yml` + `core.py` shard hook | **Jemin:** approve minimal `core.py` env-var hook (`COVER_FL_CLIENT_SHARD` / server test-only split) and confirm whether runtime SecAgg is out of scope for 15 Dec |
| **B3** | **D2 / D6** | Wire `demo.sh` + `docker-compose.yml` to final dashboard and M4 `COVER-rtr2-r0-clip` | **Tarun (Owner B):** confirm `origin/dashboard/v1` readiness, `train_s`/`up_bytes`/`influence` rendering, and preferred D6 CSV/JSON summary format |
| **B4** | **D6** | Optional `events.py` fields (total round wall-clock or per-client peak RAM) | **Jemin & Tarun:** decide whether host-side sidecar metrics suffice vs. adding optional fields to protected `events.py` |
| **B5** | **D2** | Full-profile fallback recordings (`X`, `L`, `QX`) | **M4 (`#4`) + GPU access (~2 T4-h, Jemin/Tarun)** |

---

## 4. Recommended Execution Order

1. **Confirm team questions** (§3 `B1`–`B4`) while immediately starting **A1** (D10 wire inventory) and **A2** (D10 empirical MIA + sketch-vs-B leakage diagnostic on CPU).
2. **In parallel, build A3** (D6 Compose wall-clock + `docker stats` collector) and run **A5** (`dropout_check.py` on rebuilt `cover-fl:cpu`) + **A4** (D6 baseline R1–R4 Compose runs).
3. **Once Jemin confirms M4 (`B1`) and D10 shard hook (`B2`):** implement M4, wire own-shard Compose mounts, re-run D2 `dropout_check.py` + D6 R1/R4 with `COVER-rtr2-r0-clip`, and integrate with Tarun's `dashboard/v1` into `demo.sh`.
