# D2 — Dropout, Churn & Live Demo Audit

**Owner:** Owner A (supporting Owner C on the live demo; `PS_TEAM_PLAN.md` §1–2)  
**Base Commit (`main`):** `aa63a48e5893cef1709b5ea74db39fe72c09ee2f` (`aa63a48`)  
**Status:** Read-only audit of existing implementation, tests, and M4/demo dependencies.

---

## 1. Current Implementation Status & Evidence

### Verified Implemented Components
1. **Simulated crashes, availability, departures, and 0-reporter rounds (`core.py`, `fedlora.py`):**
   - `ServerLogic.__init__` (`code/fl/cover_fl/core.py:245-252`) draws `present` (`AVAIL = [1.0, 0.9, 0.8, 0.6, 0.5]` + world `L` departures via `FDC.apply_depart`), `drop` (`MIDDROP = [0.0, 0.05, 0.1, 0.3, 0.3]`), and `frac`.
   - `ServerLogic._plan_meta` (`core.py:336-350`) retains partial work for crashed non-naive clients (`int(frac * steps)`) and drops crashed clients under `FedAvg-n` (`if steps == 0 or self.arm.naive: continue`).
   - `ServerLogic.aggregate_round` (`core.py:379-547`) accepts `failed=()`, marks failed clients `"failed"` with `steps=0` and `null` M6 fields, and preserves `theta`/`buf` unchanged when 0 clients report.
2. **Flower deployment fast dropout & container rejoin (`flower_apps.py`, PR #15 `189572e`):**
   - `_Roster` (`code/fl/cover_fl/flower_apps.py:72-201`), active when `COVER_FL_ROUND_TIMEOUT` is set (`docker-compose.yml:9` sets `120`), maps `cid` → newest `node_id` via `grid.get_nodes()` and `registered_at` (`flower_apps.py:116-127`). A restarted SuperNode with a new `node_id` and same `partition-id` automatically rebinds and rejoins (`_unsilence(k)`).
   - Dead/silent clients are waited for at most once (1 round timeout), then marked `silent` (`timeout=0.0` in subsequent rounds) while probed asynchronously via `MessageType.QUERY` (`flower_apps.py:129-136`) and late-reply reaping (`_reap_late`, `flower_apps.py:145-158`).
   - Adaptive per-client step timeout `wait_for(k, steps)` (`flower_apps.py:159-164`) uses `sec_per_step[k]` so slow alive clients (e.g., `client4` on `0.5` CPU) are not falsely dropped.
3. **Existing Tests & Scripts:**
   - `code/fl/tests/test_m3_robust.py` (5 tests): `test_injected_failure_inprocess`, `test_round_with_every_client_failed_keeps_theta`, `test_departure_world_L`, `test_injected_failure_flower`, `test_compare_script`.
   - `code/fl/tests/test_m5_dropout.py` (4 tests using `FakeGrid`): `test_dead_client_is_waited_for_once_then_rejoins`, `test_node_that_goes_offline_fails_without_waiting_for_the_deadline`, `test_all_alive_matches_reference_and_nobody_is_failed`, `test_slow_but_alive_client_is_not_failed`.
   - `code/fl/docker/dropout_check.py` (334 lines): Live Compose / local-process kill-and-restart harness (`VICTIM = 3`), checking assertions `(a)`–`(f)` including timeline, no double-wait, rejoin, `client4` survival, and `<= 2e-4` parity with `core.simulate_inprocess`.

### Missing / Incomplete Items
1. **M4 (`COVER-rtr2-r0-clip` + `PP2`) not in `cover_fl` (Open Issue `#4`):**
   - `core.py` (`TUNED_HP`, `RunConfig`, `ServerLogic`) does not yet support `COVER-rtr2-r0-clip` or `RunConfig.pp2`, and `code/fl/tests/test_m4_final.py` does not exist.
   - `code/fl/docker/docker-compose.yml:11` and `compose_server.py:96` still default to `COMPOSE_ARMS="FedAvg-n,COVER-clip"` (the unstable baseline arm, not `SAFE2`).
2. **No `demo.sh` stage runner:** No one-command offline stage script exists under `code/fl/docker/` or root.
3. **Dashboard integration:** `code/fl/docker/dashboard.py` is still a stdout placeholder (`main` tails `/events/events.jsonl`), while Tarun's full dashboard sits on unmerged `origin/dashboard/v1` (`code/fl/dashboard/`).
4. **Live `dropout_check.py` verification on current `main` (`aa63a48`):** Has not been executed locally after PR #15/#17 merged (`HANDOFF.md` notes CI was blocked on GitHub Actions billing).

---

## 2. Missing Test Coverage (Without Duplicating M1–M6)

Do **not** duplicate `test_m3_robust.py` (in-process failures/world `L`) or `test_m5_dropout.py` (`FakeGrid` kill/rejoin/slow-client). Remaining coverage gaps:

| Gap | Why Not Duplicated | Independent vs. Blocked |
|---|---|---|
| Live Compose `dropout_check.py --reference` run on `aa63a48` (`cover-fl:cpu` rebuilt) | `test_m5_dropout.py` uses in-process `FakeGrid`, not real Docker SuperLink/SuperNodes (`docker kill` + `docker start`) | **Independent** (can run after `cover-fl:cpu` rebuild, though wait for approval before Docker rebuilds) |
| Kill + rejoin under **M4 (`COVER-rtr2-r0-clip` + `pp2=True`)** and multi-client simultaneous failure in Compose | M5 tests only `COVER-clip` with single victim `client3` | **Blocked on Issue `#4` (M4)** |
| `test_m4_final.py` (items 1–8 of Issue `#4`) | New milestone, owned by Jemin (`tests/` is protected) | **External dependency on Jemin** |

---

## 3. Independent Work vs. External Dependencies

| Task | Status | Can Be Done Independently (Owner A) | External Dependencies | Recommended Next Action |
|---|---|---|---|---|
| Verify `dropout_check.py` against `main` (`aa63a48`) | Script exists (`code/fl/docker/dropout_check.py`) | Yes (once Docker image rebuild is authorized) | None for `COVER-clip` check | Run `dropout_check.py --arm COVER-clip --reference` after rebuilding `cover-fl:cpu` |
| Draft `demo.sh` stage script skeleton | Not started | Yes (parameterize `COMPOSE_ARMS` so it works with `COVER-clip` now and `COVER-rtr2-r0-clip` after M4) | Final arm name & `pp2` flag from Issue `#4` (Jemin); Dashboard container wiring from Tarun (`dashboard/v1`) | Draft `code/fl/docker/demo.sh` design and confirm arm/dashboard hooks with Jemin & Tarun |
| Implement M4 (`#4`) in `core.py` | Open Issue `#4` | Can draft `core.py` changes per Issue `#4` spec (`TUNED_HP`, `RunConfig.pp2`, `DC.PP2`, `sg_diag`, `needs_z` check) | Jemin's protected `code/fl/tests/test_m4_final.py` + `SPEC.md` M4 section | Ask Jemin whether to start `core.py` M4 implementation now or wait for `test_m4_final.py` |
| Live Compose kill/rejoin under `COVER-rtr2-r0-clip` + `PP2` | Not started | No | Requires M4 (`#4`) | Execute immediately after M4 lands |
| Full-profile fallback recordings (`X`, `L`, `QX`) | Not started | Only on local/CPU `tiny`/`demo` | Requires M4 (`#4`) + GPU (`~2 T4-h`, Jemin/Tarun) | Defer until M4 is green |
