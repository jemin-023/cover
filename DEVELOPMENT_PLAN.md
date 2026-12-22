# COVER federated-LoRA software: development plan for the Techfest finals (v3)

**Written:** Sun 13 Dec 2026, ~19:30 IST, against HEAD `d67b8cb`. Version 3 applies the round-3 decisions (Changelog, in the Appendix). v2 was 19:10 and v1 18:45 the same day.
**Finals window:** Tue 15 to Fri 18 Dec 2026 (`problem_statement.md:46`). **Our slot day D is not recorded yet.** Task T0 (tonight): record D and the reporting time. Gates are given by date or relative to D, never by weekday label alone. Mon 14 Dec is a full working day.
**Freezes** (procedure and tag names in §10.6):
- **Sun 13 Dec, 23:30:** `core.py` and all protected files. Tag `finals-freeze-2026-12-13`; cut branch `finals/2026-12`.
- **Mon 14 Dec, 12:00:** dashboard code (moved from Sun 23:30 by B on Sun 23:10: FE0–FE5 need ~5 h) and demo scripts (`demo_driver.py` and its wrappers, `compose_server.py`, `dropout_check.py`, Compose override files, `arm_hp.py`). Tag `finals-demo-2026-12-14`. Later G-gate fixes are tagged `-r1`, `-r2`, ...
- Data files in `code/fl/dashboard/stage/` and `code/fl/dashboard/recordings/` are exempt from both freezes.
**Image rule:** never run Compose (demo, OP1, OP4, dry runs) without the stage override `docker-compose.stage.yml` (E5), which mounts the current `cover_fl` and `docker` code into the server and client0–4. The image likely predates #15/#17 (R25).
**Go/no-go:** D-1 at 18:00 (Mon 14 Dec if D = Tue 15 Dec).
**Source:** `DEV_REPORT_2026-12-13.md` (its §8 conflict resolutions are binding unless a review decision overrides them), the raw agent reports, and the round-1 to round-3 reviews.
**Note:** `FINALS_CHECKLIST.md` has weekday labels that do not match the dates. Fix it with FE6.

**Owners**

| Code | Person | Area |
|---|---|---|
| **A** | Surabhi | Flower, Docker, demo |
| **B** | Tarun | Dashboard, results, cost. Owns the demo laptop (the repo lives there) |
| **C** | Jemin | Protected files, tests, research, deck. Only C merges (squash) |

**Protected files (SPEC §1.1, exactly). Only C may change them.**
- `code/lm/`: `fedlora.py`, `dc_arms.py`, `fedlora_dc.py`.
- `code/fl/cover_fl/`: `flower_apps.py`, `deploy.py`, `run.py`, `events.py`, `profiles.py`.
- `code/fl/flwr_app/**` (the whole folder, including `pyproject.toml` and `flwr-config.toml`).
- `code/fl/tests/**` (all tests, including any new test file such as `test_m4_final.py`).
- `code/fl/SPEC.md`, `code/fl/requirements.txt`, `.github/**`.

Any task that touches one of these is marked **(protected, C only)**.

**Not protected:** `core.py`, `compare.py`, everything in `code/fl/docker/` (`compose_server.py`, `dropout_check.py`, the Compose file, override files, the new `arm_hp.py`, `m4a_parity.py` and `demo_driver.py` with its `.sh`/`.ps1` wrappers), and the dashboard and its tests.

**Status tags used in this plan** (`agent.md` defines no tag list; these are the tags the results already carry): preregistered PASS; preregistered FAIL; exploratory; descriptive; dev seeds, "not evidence"; single seed, demo profile; estimate; (from DEV_REPORT, unverified) = a number nobody has re-checked against a primary source.

Lean labels apply only to derivations. This plan adds no new derivations.

---

## START HERE (Sun 13 Dec, ~19:30 IST)

**Goal.** One offline command on Tarun's laptop runs COVER live on 5 Flower containers. Client 2 (the dialog device) is killed live and rejoins, inside a 3-minute slot.

**Hard times (IST)**
- **Sun 13 Dec 23:30:** freeze, tag and branch (§10.6).
- **Mon 14 Dec 08:30:** first driver dry run = seed gate (or the 09:15 COVER-clip run if 08:30 is non-finite).
- **Mon 11:30:** M4a gate. **Mon 12:00:** demo-script freeze.
- **D-1 18:00:** go/no-go G0–G4 (§7.3).

**Stage kill rule (round 3).** Kill client 2 **after round 2**, then restart it at its first ✕ (r3).
- r3 is ✕ after one deadline.
- r4 is ✕ at once, at no cost: the roster refresh at round start runs before the restarted node is up (§2.5).
- r5 is ok: the rejoin.
- Timing: kill at max(0:50, 2:30 − K) into the live view (K = measured kill → first-ok, est. 75–115 s, so ~0:50–1:15), ✕ ~1:30–2:10, rejoin ~2:00–2:40.

**Laptop rules**
- One heavy job at a time (§6, Laptop column). C: had 0.876 GB free at ~19:00, so E0 comes first.
- While any Compose stack is up, nobody else binds 8501. A dev dashboard uses `--port 8502`; OP1 sets `$env:DASHBOARD_PORT='8599'`.
- **Image rule:** never run Compose without the stage override (E5). Without it, the stack runs the image's pre-#15 `cover_fl` (no `_Roster`, no rejoin), if the image is that old. Docker was off at ~19:25, so the image date is unverified.
- All laptop commands are PowerShell, run from `D:\iitb`.

**A (Surabhi), tonight**
1. E0 free C: (with the user). Then E0b: Docker up, image `.Created`, `_Roster` and `rtr` probes. Then E2 (consent), then E4 tar to D:.
2. E5 stage override for server + client0–4 (acceptance probe prints `True`), then the E6 Wi-Fi-off run.
3. OP1 code: `--victim`, `--compose-file` (repeatable), `--compare-in-container`, raw dump. Create `code\fl\docker\out` and add `code/fl/docker/out/` to `.gitignore`.
4. OP1 live run (kill after r2, restart after r3), only after C has logged the seed rule.
5. BE1 `arm_hp.py` (API in §5.1). Then OP1 step (e) switches to `arm_hp.hp`. Then the provisional OP2 timeout.
6. Start OP3. At 23:00, the manual dry run (§7.5 minimum path): note S, round time and K.

**A, Mon:** E7 and OP4 at 07:30; the 08:30 driver dry run; G2 runs; OP5. Arm, seed and timeout go in the driver by 12:00.

**B (Tarun), tonight:** decide D1, D5 and D12 now. Then FE0 → FE1 → FE5 → FE3 → FE4 (FE2 only if D1 = (a)), and FE8. L1 tests in the 22:45 slot; dashboard PR ready for C before 23:15.

**B, Mon:** FE7 review; OP4 copy into `stage\`; FE6; FE9; OP7 USBs; rung-2 drill (G4).

**C (Jemin), tonight**
1. T0: record slot day D and the reporting time at the top of this plan.
2. Log the D11 seed rule in WORKLOG **before any s416 run** (template in §3).
3. OP9 tables. The s416 preview, M4a parity (`code/fl/docker/m4a_parity.py`) and L2, all on C's own machine.
4. Review BE1. At 23:15, squash-merge the FE, BE1, OP1 and E5 PRs. At 23:30, tag and branch (§10.6).

**C, Mon:** decide the seed (08:30) and M4a (11:30); OP8; OP10 deck and Q&A; confirm ρ₀ from `lm10_analysis.txt`.

**Repo.** It lives on Tarun's laptop. C works in a clone and pushes `finals/2026-12` and the tags. Then, on the laptop: `git fetch --tags; git switch finals/2026-12`.

---

## 1. Goal and scope

### 1.1 Goal
On stage, show a working federated LoRA fine-tune of GPT-2 across 5 heterogeneous devices with **COVER**, live, offline, from one command. Then show that COVER behaves better than naive aggregation: it covers every layer, survives a dropped device, and keeps a data-rich device from quietly dominating the update.

### 1.2 What the problem statement asks for, and what shows it

| PS requirement | What shows it at the finals | Status |
|---|---|---|
| 3–5 nodes | 5 Flower SuperNodes (client0..4) + a SuperLink, each in its own container | built |
| Different data splits | World X: client k = domain k (news, wiki, dialog, legal, code; `fedlora.py:13`), shown in the nodes panel | built |
| Different compute budgets | Compose CPU caps 2.0 / 1.5 / 1.0 / 0.75 / 0.5; demo-profile steps 8/4/2/1/1 | built |
| Lightweight (PS-R1) | LoRA-B only on the wire, A frozen; wire-true cost table (§5.4) on the dashboard and a slide | built (FE3, OP6) |
| Weak devices contribute (PS-R2) | **Coverage panel** and the "reached every layer" KPI: under COVER the weak devices' domains reach all 12 layers; under FedAvg-n they reach only the top 2 | built; strong on screen at seed 416 (§3) |
| No quiet dominance (PS-R4) | **Influence panel** (live pull of client 0) plus LM10 (preregistered PASS) on the slide | built; FE1 fixes the pull |
| The shared model converges (PS-R5) | **FE9 static figure** (LM12-D, 3 seeds, T=40) carries the claim. The live loss is one seed, 8 test sequences, and noisy; it is shown, not used as proof | built (live); FE9 Mon |
| Stretch: dropout | Live kill of **client 2 (dialog)** after r2, rejoin at r5 | built, **no COVER kill ever seen live; rejoin never seen live** (OP1 tonight) |
| Stretch: smarter vs naive aggregation | COVER live, FedAvg-n recording beside it (same seed and config), plus preregistered GPU tables on slides | built (live arm: see 1.3) |

The finals rules require a working live build. Recordings are a fallback only.

### 1.3 In scope for the finals (MVP)
- **Live arm: COVER-clip** by default. It becomes **M4a = COVER-rtr2-r0-clip** ("SAFE2" without PP2) only if M4a is GO at the **Mon 14 Dec 11:30** gate (§5.1). PP2 is **not** live. Never claim PP2 live.
- **Demo seed 416** if it passes the operational gate at the Mon 08:30 dry run (or the 09:15 COVER-clip run if 08:30 is non-finite). Otherwise **seed 100**, whose existing recordings have no kill (§3, D11).
- One-command `demo_driver.py` with thin `demo.sh` / `demo.ps1` wrappers, pinned `--victim 2`, manual-cue kill (after r2) and restart, a watchdog and an `--attach` mode (§5.3).
- A live kill and rejoin of client 2, checked once tonight with the extended `dropout_check.py` (OP1) against the stage override, and again in the Compose dry runs on Mon 14 Dec.
- Per-arm explicit hyperparameters from one stdlib table, `code/fl/docker/arm_hp.py` (BE1).
- Dashboard fixes FE0, FE1, FE3, FE4, FE5 tonight; FE2 only if D1 = (a).
- A wire-true cost table, kill-and-rejoin fallback recordings, an honest-limits slide, a deck with Q&A owners (OP10), and a stage runbook (§7.5).

### 1.4 Stretch for the finals (only if the MVP is green)
- M4a live (gated Mon 14 Dec 11:30).
- Docs and figures on Mon 14 Dec: FE6 (README), FE10 (results index). FE9 is MVP (it carries PS-R5).
- FE11 (projector and accessibility polish) is dashboard code, frozen at Mon 12:00 with the demo scripts.

### 1.5 Out of scope for the finals (do not build)
- PP2 / M4b (BE2, BE3), `test_m4_final.py`, any protected change for M4.
- Own-shard mounts (BE6 cut; disclose on stage). `compare.py` PP2 rows (BE5).
- TinyLlama in `cover_fl` (needs `profiles.py`, protected, C only); runtime SecAgg or DP.
- Research arms (PW, AG, SC, NR) as demo arms; new event-schema fields (`events.py`, protected, C only; would break recordings).
- Tuned FedAvg-n live; new GPU runs or new claims.

The rubric scorecard (old §1.6) is in the Appendix.

---

## 2. Architecture at a glance

### 2.1 Layers
Each layer calls only the one below it.

| Layer | Files | Protected? |
|---|---|---|
| Frozen math (reference) | `code/lm/fedlora.py`, `dc_arms.py`, `fedlora_dc.py` | yes (protected, C only) |
| Framework-free core | `code/fl/cover_fl/core.py` (611 lines: `RunConfig`, `prepare`, `client_sketch`, `client_fit`, `ServerLogic`, `simulate_inprocess`) | **no** |
| Transport / runtime | `flower_apps.py` (`_Roster`: dropout and rejoin), `deploy.py` (`EventSink`), `run.py`, `events.py` (`cover-fl/v1`), `profiles.py`, and `code/fl/flwr_app/**` | yes (protected, C only) |
| Comparison | `compare.py` | no |
| Deployment | `code/fl/docker/`: `Dockerfile.cpu/.cuda`, `docker-compose.yml` (7 services incl. the dashboard), `compose_server.py`, `dropout_check.py`, new `arm_hp.py`, `demo_driver.py`, stage override file | no |
| Frontend | `code/fl/dashboard/`: stdlib `server.py` (SSE `/api/stream`, `/api/replays`), `stream.py`, plain JS `static/store.js` / `charts.js` / `app.js`, `replays/`, `recordings/`, new `stage/` | no |

`code/fl/docker/dashboard.py` is the **legacy terminal fallback** (`code/fl/README.md:249`). Compose runs `dashboard/server.py`. Do not delete `docker/dashboard.py`.

### 2.2 Method in one paragraph
- **Coverage allocator.** Weak devices run ⌊c·s+u⌋ full-depth steps, with c ≈ 0.70.
- **FFA-LoRA.** A is frozen and B is trained, so averaging B is exact.
- **Aggregation.** FedNova-uniform, per block.
- **Server.** Heavy-ball momentum, plus report clipping.
- **Deployed variant.** SAFE2+PP2 = COVER-rtr2-r0-clip (robust trust region) plus polynomial iterate averaging. At the finals only the trust-region part can be live (M4a); PP2 is reported from the preregistered GPT-2 results.

### 2.3 Engine modes
All three modes run the same `ServerLogic`.

| Mode | What it is | Contract |
|---|---|---|
| inprocess | `core.simulate_inprocess` | equals `fedlora_dc.run_ref` to 1e-6 (SPEC §4.3) |
| flower | Ray simulation in a fresh child process for each run | equals inprocess |
| deployment | SuperLink + 5 SuperNodes in Compose | writes live JSONL to the `events` volume. Arms run one after another. `events.jsonl` is deleted at each arm's start (`compose_server.py:124-125`); each arm is validated and archived to `/events/{world}_{arm}_s{seed}.jsonl` |

### 2.4 Target finals topology

```mermaid
flowchart LR
  subgraph HOST["Demo laptop (Tarun's, offline)"]
    DS["demo_driver.py --victim 2<br/>preflight, stage override, compose up -d, watchdog,<br/>KILL NOW / RESTART NOW on keypress k / r,<br/>summary; --attach after a crash"]
  end
  subgraph NET["Compose project coverdemo (insecure gRPC, :8000 internal)"]
    subgraph SRV["server container"]
      SL["flower-superlink"]
      SA["ServerApp (deploy.server_app)<br/>ServerLogic: plan, server_round, eval<br/>live arm: COVER-clip, or M4a COVER-rtr2-r0-clip<br/>if GO at Mon 14 Dec 11:30, hp 1.0 / 0.5"]
    end
    C0["client0 news, 2.0 CPU<br/>strongest, never the victim"]
    C1["client1 wiki, 1.5 CPU"]
    C2["client2 dialog, 1.0 CPU<br/>VICTIM: kill after r2,<br/>restart at its first failed round r3"]
    C3["client3 legal, 0.75 CPU<br/>weak: 7 of 12 rounds at s416"]
    C4["client4 code, 0.5 CPU<br/>weak: 5 of 12 rounds at s416"]
  end
  EV[("events volume<br/>events.jsonl + per-arm archives")]
  DB["dashboard 127.0.0.1:8501<br/>live tail + FedAvg-n recording of the same seed"]
  RB["rung 2: dashboard 127.0.0.1:8502<br/>kill/rejoin recordings, pre-launched"]

  DS --> SRV
  SL --- SA
  SA -->|"theta, A, job"| C0
  SA -->|"theta, A, job"| C1
  SA -->|"theta, A, job"| C2
  SA -->|"theta, A, job"| C3
  SA -->|"theta, A, job"| C4
  C0 -->|"rep, raw LoRA-B, meta"| SA
  C1 -->|"rep, raw LoRA-B, meta"| SA
  C2 -->|"rep, raw LoRA-B, meta"| SA
  C3 -->|"rep, raw LoRA-B, meta"| SA
  C4 -->|"rep, raw LoRA-B, meta"| SA
  SA -->|"cover-fl/v1 JSONL"| EV
  EV --> DB
```

Notes on the diagram:
- The server still holds every client's test set and every n_k. This is a declared simulation shortcut (SPEC §4.3).
- The image bakes in all 10 data pools, and `prepare` builds every shard in every process. **Data isolation is not met at the finals.** Own-shard mounts (BE6) are cut; disclose this on stage (OP8).
- The victim comes from the round schedule (§3), not intuition. It is pinned to client 2 for both candidate seeds.

### 2.5 Per round (SPEC §4.1)
1. `plan_round(t)` builds a TRAIN message: `{cfg, job{k,t,steps,lowest,lr}, theta, A}`. A client with 0 planned steps is **skipped**, not asked (`core._plan_meta`).
2. Each client runs `Fed.local` with rng `[seed,t,k,7]` and replies with `rep`, `raw` and `meta`.
3. The server sorts the replies by k, then calls `aggregate_round` and `DC.server_round`.
4. The server evaluates centrally on the eval marks.
5. The server emits a round event (an `EventSink` flush), and the dashboard tails it.

**Failure handling:**
- An error or a missing reply counts as **failed**, which is the same as absent.
- `_Roster` sets each client's deadline to max(timeout, 4·steps·s/step) (`flower_apps.py:163`). So the first missed round of a killed client costs 40–80 s, not one timeout (an upper estimate: a 2 s liveness poll can end the wait early).
- **Roster refresh at round start** (`flower_apps.py:106-128`, called at `:308-309`, before `roster.run`): it sends `hello` to unknown nodes with a min(timeout, 10) = 10 s window and maps the client to its newest node. So a node restarted during round t+1 is missed by round t+2's refresh (✕ at once) and first answers in round t+3, or t+4 if it misses the 10 s window. This is why the stage kills after r2 (✕ r3, ✕ r4, ok r5).
- The sketch deadline is max(300, 15·timeout).
- `validate_stream` needs exactly T+2 events (`events.py:210`). If an arm blows up, its stream ends early and later arms never run.
- **Failures before `run_start` never emit `run_end`:** the 300 s nodes assert (`:250`), the `hello` assert (`:258`), the sketch timeout (`:278`), or a KeyError from hp in `ServerLogic.__init__`. `compose_server.py:138` then waits `COMPOSE_RUN_TIMEOUT` (1800 s) with the server up. The driver's watchdog (§5.3) must catch this.

### 2.6 Environment variables
Contract details (core API, wire, events, run config) are in the Appendix (§2.6 details).

| Variable | Meaning | In the server whitelist today? |
|---|---|---|
| `COVER_FL_EVENTS` | Path of the live JSONL (`/events/events.jsonl`) | yes |
| `COVER_FL_ROUND_TIMEOUT` | Round deadline. Compose default **20 s** (`docker-compose.yml:9`) | yes |
| `COVER_FL_THREADS` | Torch threads per container (fixed "2") | yes |
| `COMPOSE_ARMS`, `COMPOSE_WORLD`, `COMPOSE_SEED`, `COMPOSE_T`, `COMPOSE_EVAL_EVERY`, `COMPOSE_PROFILE` | What `compose_server.py` runs. Arms default `FedAvg-n,COVER-clip` | yes |
| `COMPOSE_RUN_TIMEOUT` | Per-arm run timeout, default 1800 s | **no: the override adds it** |
| `COMPOSE_STARTUP_DELAY` | Delay before the first arm, default 5 s | **no: the override adds it** |
| `DASHBOARD_PORT` | Host port of the Compose dashboard, `${DASHBOARD_PORT:-8501}` | dashboard service |
| `HF_HUB_OFFLINE`, `TRANSFORMERS_OFFLINE` | Set to 1 by the E5 override; E6 tests offline | **no: the override adds them to every service** |
| `COVER_FL_SHARD_DIR` | Post-finals only (BE6 cut) | — |

Per-arm hp is not an environment variable: `compose_server.py` reads it from `arm_hp.py` (BE1).

**Whitelist rule.** The server service passes only the variables in its `environment:` block (`docker-compose.yml:6-16`). The stage override file (E5) adds every missing one.

---

## 3. Current state (HEAD `d67b8cb`, Sun 13 Dec ~19:30)

**Built and merged**
- M1 core, M2 Flower runtime, M3 failures and the compare CLI. M5a/b/c: Docker images, Compose and Windows support.
- #16 demo profile, #15 dropout and rejoin (`_Roster`), #17 M6 influence ledger and cost fields (#15 and #17 merged 2026-12-04, without CI; R23).
- dashboard/v1 (`808b0a8`). Its 18 unittest cases pass, and so does `test_store.mjs`.

**M4**
- `ServerLogic` **already runs COVER-rtr2-r0-clip correctly with explicit hp**: `Arm` parses it with `needs_z=False` and `alloc_arm=COVER-clip` (`dc_arms.py:113`); `server_round(arm, None)` reaches `sg_step` with the trust-region state on the `Arm` (`dc_arms.py:399-415`); one `Arm` per `ServerLogic` (`core.py:244`).
- So **M4a** needs only per-arm hp (BE1) and a parity check. No `core.py` or protected change.
- **M4b** (PP2 reporting, `FINAL_ARM`/`TUNED_HP` rows, `test_m4_final.py`) is after the finals (§9, S2).

**Missing**
- `demo_driver.py`, its wrappers, the stage override file, `arm_hp.py`, `m4a_parity.py`.
- **Per-arm hp.** `compose_server.py:127` builds each arm's `run_cfg` inside the arm loop (`:123-128`) without `eta_s`/`beta` (`:144` is only the archive print). Q, QX and L raise a KeyError for COVER-clip and FedNova-clip. Every world raises one for COVER-rtr2-r0-clip.
- **Kill-and-rejoin recordings** (current recordings have no failed rounds and no `train_s`), a FedAvg-n recording at seed 416, the results index.
- hp has no single source: `core.TUNED_HP`/`resolve_hp`, `compare.py:96`, `dropout_check.py:168`, `deploy.py:52`. `arm_hp.py` is a 5th place until §9 H2.

**Not verified on current main**
- **No COVER kill has ever been seen live.** The 12-01 kill of client 3 hit the **FedAvg-n** arm.
- **Rejoin has never been seen live. Client 2 has never been killed live.**
- **The image date.** The code is baked in (`COPY code/fl/`), and the Docker disk was last written 1 Dec, so the image likely predates #15/#17. E0b checks `.Created` and the `_Roster` probe.
- CI. GitHub Actions refuses jobs (billing). Known CI gaps in §10.7.

**Stale docs (fix in FE6):** `FINALS_CHECKLIST.md` (dashboard/v1 shown unmerged, weekday labels off); `dashboard/README.md` says `train_s` is not forwarded (it is, `flower_apps.py:236`, `:324`); the README's pull definition is old; README test counts are stale (§10.7).

**Environment on the demo laptop (Tarun's)**
- **C: is filling up.** Free space measured 1.5 → 1.3 → 1.08 → 0.876 GB this evening (0.876 GB at ~19:00, senior check), and still falling. Docker, WSL and the browser fail at 0. **E0 is the first task.**
- E1 is done: Docker's WSL disk is on D: (`D:\DockerData\DockerDesktopWSL`, `docker_data.vhdx` 47 GB, last written 1 Dec). So `cover-fl:cpu` probably exists.
- The Docker daemon was not running at ~19:25. No `.wslconfig`. No image tar anywhere.
- RAM 23.7 GB, 16 threads (from DEV_REPORT, unverified). WSL2 gets about half (≈ 11.8 GB) without `.wslconfig`. Memory caps: c0 3g, c1/c2 2560m, c3/c4 2g, dashboard 256m, server uncapped (~12.3 GB of caps).
- Host Python 3.14 **has torch 2.14.1+cu126 but no `flwr`**. Python test suites therefore run on C's machine (§10.2).
- Power plan Balanced; sleep and display "never" on AC. PowerShell ExecutionPolicy CurrentUser = RemoteSigned.
- `tools/memguard.sh` does not run on Windows (scope in §10.5).
- **The laptop is the serial resource.** Never overlap a Compose run with any other heavy job.

**Measured**
- One COVER arm, demo profile, T=12: about **5.3 min** in Compose, about **25 s per round**. Two arms: **10.5 min**.
- With a 40 s timeout, rounds 3–6 took 158 s (WORKLOG 12-01). Rounds with a missing client take longer than 25 s.
- Cold disk: the server healthcheck can take ~63 s (`docker-compose.yml:20-25`); if it goes unhealthy, clients never start.

**Victim schedules (X, demo profile, T=12; same for COVER-clip and COVER-rtr2-r0-clip)**

`o` trains, `.` absent (not planned), `-` 0 steps (skipped), `x` crashed with 0 steps, `p` crashed after partial steps. Rounds are 1-based. s100 verified from `recordings/X_COVER-clip_s100.jsonl` and `core._plan_meta`; both seeds reproduced offline by the senior researcher (scratchpad `sched.py`, `.venv-lm`, no GPT-2). Q and QX schedules equal X; in L client 4 departs from r5 (c4 trains 0/12 at s100 and 1/12 at s416 under COVER, so L is weak for the coverage story). Client 2 is a valid victim in all six world/seed cases. OP9 confirms and hands the tables to the driver.

| Client | Seed 100 | Seed 416 | Victim? |
|---|---|---|---|
| c0 | `oooooooooooo` | `oooooooooooo` | never (strong node) |
| c1 | `ooo..ooooooo` | `oooooooooooo` | no (s100: absent in r4–5) |
| **c2** | `o.oooooox.oo` | `oooooooopooo` | **yes, both seeds:** kill after r2 (trains r3–r5); s100's absent r2 is harmless |
| c3 | `x.-.--.x.ooo` (3 of 12) | `-oxo-o.oo.oo` (7 of 12) | no |
| c4 | `.-.-.-oo...-` (2 of 12) | `o--.ooo-...o` (5 of 12) | no |

**Demo seed rule (D11, resolved).** A seed passes if, under COVER, c3 and c4 each train ≥ 1 round in r1–3, ≥ 2 in r1–6 and ≥ 5 of 12, and c2 trains (o or p) in every round r3–r6. Scanning seeds 100–999 gives 9 passes: 255, 326, 331, 416, 631, 702, 730, 769, 940. Seed 416 is best. The rule still covers the r3–r5 that the kill after r2 needs.
- **Primary seed 416**, if it passes the operational gate at the Mon 08:30 dry run (or the 09:15 COVER-clip run if 08:30 is non-finite): finite losses, arm < 8 min, no false failures. **Fallback seed 100**: its existing recordings have no kill; s100 kill recordings exist only if a Mon s100 run is made.
- **Before any s416 run, C logs the rule in WORKLOG** with this line: `- Demo seed rule (D11): <rule>; scan 100–999; passes 255,326,331,416,631,702,730,769,940; chosen 416; no losses viewed; demo runs non-evidential.`
- Seed registry: 416 is already used (research seed block 410–429, `NEXT_STEPS.md:98`, `:104`), so the demo consumes no fresh seed. **Demo runs are non-evidential.**
- Unknown: s416 losses are unpredictable, and weak clients do full-depth steps on 0.5/0.75 CPU about twice as often, so 25 s/round and a 40 s timeout may be optimistic. OP1 measures this.

---

## 4. Phase 0: environment (tonight, first)

Gate G0 depends on this phase. Owner: A on the demo laptop, with the user's consent where marked.

| ID | Task | Owner | Effort | Depends on | Acceptance |
|---|---|---|---|---|---|
| E0 | **Free C: now.** Find what is writing to C: and stop it. Clear `%TEMP%` (but **not** `%TEMP%\claude`, which holds the review files) and browser caches. Do not delete project data. Commands below. | A / user | 15 min | — | ≥ 3 GB free on C:, and the number stays flat for 10 min |
| E0b | Start Docker Desktop. Check the daemon, the image and its creation date, the `_Roster` probe and `rtr` in the image's `dc_arms.py` (commands below). | A | 10 min | E0 | Daemon up; image present or known missing; `.Created`, `_Roster` and `rtr` results in WORKLOG |
| E1 | ~~Move Docker's WSL disk to D:~~ **Done** (§3). | — | 0 | — | — |
| E2 | `%UserProfile%\.wslconfig` with `memory=14GB` (or more) and `swap=0` (or `swapFile=D:\\wsl\\swap.vhdx`; the default swap file lands in `%TEMP%` on C:). Then `wsl --shutdown` and restart Docker. With consent, also pause Windows Update and turn off Docker Desktop auto-update. **System settings: need the user's explicit consent.** | A / user | 15 min | E0b | `docker info` shows ≥ 14 GB; no swap file on C: |
| E3 | **Only if E0b shows the image missing, or `rtr` missing in its `dc_arms.py`** (`code/lm` is not mounted by E5): build once with internet, `docker build -f code\fl\docker\Dockerfile.cpu -t cover-fl:cpu .` GPT-2 is prefetched into `HF_HOME=/opt/hf_cache`. Without a rebuild, a missing `rtr` means M4a is NO-GO. | A | 30–60 min | E0b | `docker image inspect cover-fl:cpu` succeeds |
| E4 | `docker save cover-fl:cpu -o D:\cover\cover-fl-cpu.tar` tonight; `Get-FileHash` it. Copy to two USB sticks on Mon. **Never C:, never `/tmp`.** | A | 20 min | E0b or E3 | Tar on D:; sha256 recorded |
| E5 | **Stage override file** `code\fl\docker\docker-compose.stage.yml`, **mandatory for every Compose run**. Paths are relative to `code/fl/docker`. It: mounts `../cover_fl:/workspace/code/fl/cover_fl:ro` and `.:/workspace/code/fl/docker:ro` into **server and client0–4** (the dashboard needs no `cover_fl`) and into the (e) compare container, with `PYTHONPATH=/workspace/code/fl`; sets `pull_policy: never`; adds `HF_HUB_OFFLINE=1` and `TRANSFORMERS_OFFLINE=1` to every service, and `COMPOSE_RUN_TIMEOUT` and `COMPOSE_STARTUP_DELAY` to the server whitelist; gives the dashboard a `command:` that loads only the stage replays folder, host `code\fl\dashboard\stage\` (holds `X_FedAvg-n_s<seed>.jsonl`; data, exempt from the dashboard freeze). `dropout_check` gains `--compose-file` (OP1). Never rebuild for code changes. | A | 40 min | E0b | A run with the override reaches `run_end`; `docker exec coverdemo-client2-1 python -c "import cover_fl.flower_apps as f; print(hasattr(f,'_Roster'))"` prints `True` |
| E6 | Offline check: Wi-Fi **off** (a captive portal is worse than offline: the HF HEAD request gets HTML). | A | 10 min | E5 | A run with the override and Wi-Fi off reaches `run_end` |
| E7 | **Cold-boot test, Mon 14 Dec 07:30:** reboot, Wi-Fi off, start Docker, run the §7.5 T-60 checks **except the driver warm-up** (the OP4 recording is the warm run). | A | 20 min | E2, E5 | Stack reaches LIVE within the measured S |

**E0 commands (PowerShell)**
```powershell
Get-PSDrive C | Select-Object Used, Free
# what changed on C: in the last hour, largest first
Get-ChildItem C:\Users\TARUN, C:\ProgramData, C:\Windows\SoftwareDistribution -Recurse -File -ErrorAction SilentlyContinue |
  Where-Object LastWriteTime -gt (Get-Date).AddHours(-1) |
  Sort-Object Length -Descending | Select-Object -First 20 FullName, Length
Get-Process | Sort-Object WS -Descending | Select-Object -First 10 Name, Id, WS
```

**E0b commands (PowerShell)**
```powershell
docker info
docker image inspect cover-fl:cpu --format '{{.Created}}'
# False = image predates #15 (the E5 override is then the only way to get _Roster)
docker run --rm -w /workspace/code/fl cover-fl:cpu python -c "import cover_fl.flower_apps as f; print(hasattr(f,'_Roster'))"
# 0 = no rtr arm in the baked code/lm (path assumed: /workspace/code/lm)
docker run --rm cover-fl:cpu grep -c rtr /workspace/code/lm/dc_arms.py
```

**E2 file (PowerShell, after consent)**
```powershell
@"
[wsl2]
memory=14GB
swap=0
"@ | Set-Content -Encoding ascii "$env:USERPROFILE\.wslconfig"
wsl --shutdown
```

Notes:
- If E0b finds no image, E3 adds about 1 h and A's rows in §6 shift by that much. The image is about 3.45 GB (from DEV_REPORT, unverified); it must land on the D: WSL disk.
- The dashboard image also contains the data. Accepted for the finals.
- G0 check: the tar's sha256 matches, `tar -tf` lists the layers, and `docker load` works **on a second machine** if available. Loading into a daemon that already holds the image proves nothing.

---

## 5. Phase 1: finals build (Sun 13 Dec 19:30 to Mon 14 Dec 12:00)

IDs: **BE** = backend, **FE** = frontend (FE1–FE11 keep the frontend report's numbering), **OP** = demo and ops.

### 5.1 Backend (A builds, C owns the tests and the protected files)

| ID | Task | Owner | Effort | Depends on | Acceptance |
|---|---|---|---|---|---|
| BE1 | **Per-arm explicit hp in one stdlib module, `code/fl/docker/arm_hp.py`** (no torch import). API: `HP = {(world, arm): (eta_s, beta)}`; `hp(world, arm)` returns `None` for FedAvg-n and raises KeyError for an unknown pair. `compose_server.py` (inside the arm loop, where `run_cfg` is built at `:127`) appends `f' eta_s={e} beta={b}'` when `hp` is not `None`; **never for FedAvg-n**. `dropout_check.py` (step (e), `l.168`) and `demo_driver.py` import it; the import needs no path hacks (`sys.path[0]` = `code/fl/docker`). Values below; `beta` must be > 0. No protected change. The same bug in `compare.py:96` waits for §9 H2, where `arm_hp.py` moves into `core`. | A (C reviews) | 45 min | E5 | `COMPOSE_ARMS=FedAvg-n,COVER-rtr2-r0-clip` in X reaches `run_end` ok for both; FedAvg-n `run_start.config` shows no `eta_s`/`beta`; `COMPOSE_WORLD=QX` and `=L` reach `run_end` for COVER-clip |
| M4a | **Parity script for the live trust-region arm**, `code/fl/docker/m4a_parity.py` (not a test file, not protected): in-process `ServerLogic` vs `fedlora_dc.run_ref` for COVER-rtr2-r0-clip, tiny profile, X, hp (1.0, 0.5), **T long enough that some `sg_diag` entry has f < 1**. Compare `rows[0]` only, atol 1e-6. Prints max \|Δ\| and the number of capped rounds; exit 0 = pass. C runs it tonight on C's machine (needs torch, transformers and the GPT-2 cache) and pastes the output into WORKLOG. The Compose check is the Mon 08:30 driver dry run. | C (script), A (dry run) | 1 h + 30 min | BE1 for the dry run | Parity green with ≥ 1 capped round; dry run reaches `run_end` ok with the kill and rejoin |
| BE4 | **M6 ledger under `-rtr`.** No code change. Shares sum to 1 by construction. **Never assert LM10 check (c)** on capped rounds. | C | 15 min | — | One line in WORKLOG |
| BE2/3/5/6 | After the finals: BE2/BE3 = M4b PP2 (§9 S2); BE5 = `compare.py` PP2 rows (S2); BE6 = own-shard mounts (S4). | — | — | — | — |

**BE1 hp values** (all labelled "LM9/LM10 preregistered server step, untuned in Q/QX/L")

| Arm | X, H, S1 | Q | QX | L | Source |
|---|---|---|---|---|---|
| COVER-clip, COVER-rtr2-r0-clip (all COVER*) | (1.0, 0.5) | (1.0, 0.5) | (1.0, 0.5) | (1.0, 0.5) | `prereg_lm9.md:71`, `prereg_lm10.md:45`; `test_m1_core.py:143` |
| FedNova-clip | `TUNED_HP` | (1.0, 0.5) | (0.3, 0.5) | (1.0, 0.5) | `prereg_lm9.md:72`, `prereg_lm10.md:46-47` |
| FedAvg-n | never passed | never passed | never passed | never passed | — |

**M4a go/no-go gate: Mon 14 Dec, 11:30 (C decides, with A), before the 12:00 demo-script freeze.**
- **GO** if (1) parity is green with a capped round, (2) BE1 is merged and FedAvg-n gets no hp, (3) the image's `dc_arms.py` has `rtr` (E0b), and (4) the Mon 08:30 driver dry run of COVER-rtr2-r0-clip with the client-2 kill reaches `run_end` ok with a failed round and a rejoin.
- **NO-GO** (the default if anything is not green): the live arm stays **COVER-clip**.
- Stage lines: §7.1. Show rtr2-r0 replays only with the tag "dev seeds 140/148/159, not evidence".

### 5.2 Frontend (B)
All files are in `code/fl/dashboard/`; none is protected. **Tonight, in order: FE0, FE1, FE5, FE3, FE4.** FE2 only if D1 = (a). Dashboard code freezes Mon 12:00 (moved from Sun 23:30). While any Compose stack is up, B's dev dashboard runs with `--port 8502`.

| ID | Task | Owner | Effort | Depends on | Acceptance |
|---|---|---|---|---|---|
| FE0 | **Two one-line fixes.** `static/app.js:118`: the kill hint reads `docker kill coverdemo-client2-1` (or hide it). `static/app.js:134`: stall notice threshold `age > 15` s → 90 s (rounds take ~25 s, so it flashes every round today). | B | 10 min | — | Hint shows client 2 with the project name; no stall notice in a normal run |
| FE1 | **Pull definition.** In the loop at `store.js:77-90`, count absent rounds as s = 0, matching `analyze_lm10.py:58-68`. In each valid round (≥ 1 numeric share) add f = 1/n_rep **for every client**; pull = Σs/Σf. Flag **client 0 only**. Label the 1.25 line "preregistered threshold (LM10 I2)". Retitle "Share of the combined update (not benefit)". Update `test_store.mjs:12` (d[2].pull = 0.2/0.7 ≈ 0.286) and `:19` (d[4].pull null → 0, "0 (never reported)"). | B | 1.5 h | — | `node code/fl/dashboard/tests/test_store.mjs` (repo root) passes; COVER's weak devices are not flagged on Q/QX |
| FE5 | **Labels.** Arm code, `config.lr0`, profile, engine and **seed** from `run_start.config`. Recordings get "Real Compose run, one seed, demo profile, not evidence". FedAvg-n reads "untuned lr0 0.2". Loss axis "nats/token (lower is better)". | B | 0.5 h | — | No unlabelled "COVER" on screen |
| FE3 | **Cost columns.** "App-counted upload" (`up_bytes`), "Wire upload, est." (2 × `up_bytes`), "Wire download, est." (`down_bytes` + 1,769,472 B per planned client per round, as §5.4), "One-time init sketch, est.: 226.5 MB per client, sent for every arm". Fix `index.html:76`. `train_s` "not in this recording" where missing. | B | 1 h | — | Numbers match §5.4 |
| FE4 | **Status without colour.** ok ●, crashed ◐, absent ○, skipped –, failed ✕. Always-visible legend; "rejoined" badge on the first ok after a failed. | B | 1 h | — | A kill/rejoin recording reads correctly in greyscale |
| FE2 | **Gain vs untrained** (only if D1 = (a)). Under the KPIs, full width, red bars for negative gain. Compute from **one source**, the same as the final-loss KPI, and **name it** (`run_end.summary.pc`; the round-12 eval differs). | B | 1.5 h | D1 | KPI and gain panel agree on the stage recording |
| FE7 | B reviews A's driver and the E5 dashboard `command:`. **No dashboard code.** | B | 1 h | OP3, E5 | Live run plus the FedAvg-n recording of the same seed |
| FE8 | `.claude/launch.json` "dashboard" config (launcher only): add `"--port","8502","--replays","code/fl/dashboard/recordings"` to `runtimeArgs` and set `"port": 8502` (the `port` field only tells the launcher where to look). The stage rung-2 command (with `--events`) is in §7.5. Not protected. | B | 5 min | — | Launcher opens on 8502 while Compose holds 8501 |

Mon 14 Dec (docs and figures; no dashboard code after the freeze):

| ID | Task | Owner | Effort |
|---|---|---|---|
| FE9 | **Static convergence figure (MVP: carries PS-R5).** LM12-D, X, seeds 258-260, T=40: COVER-rtr2-r0-clip vs FedNova-clip from `code/results/lm/lm12/lm12d_wd00.jsonl` (not the `lm12_fetch`/`new_b` copies), plus dense FedAvg-n at lr0 0.0632 (`code/results/lm/lm12/lm12d_wd10.jsonl`, WORKLOG:286), labelled with its lr0. Also a thumbnail for the loss-panel moment in §7.1. | B | 2 h |
| FE6 | README: `train_s` forwarded; new pull definition; recordings command; `docker/dashboard.py` legacy fallback; test counts (§10.7). Fix `FINALS_CHECKLIST.md` (merged status, weekday labels). | B | 0.5 h |
| FE10 | Results table and index (LM3–LM12, SCALE2, LM13) with provenance and status tags (stretch) | B | 3 h |
| FE11 | Focus styles, `aria-live` on the stall notice, `?big=1` projector scale. Only as a G3-unblocking commit on `finals/2026-12`. | B | 1 h |

### 5.3 Demo and ops (A, B, C)

| ID | Task | Owner | Effort | Depends on | Acceptance |
|---|---|---|---|---|---|
| OP1 | **Extend `dropout_check.py`, then run it live against the stage override.** `--seed`, `--kill-after-round`, `--restart-after-round`, `--timeout` and `--out` **already exist** (l.187-198). Add, in this order: (1) `--victim` (replaces the `VICTIM = 3` global, l.33); (2) `--compose-file`, repeatable; when given, it replaces the default `-f` list in `Compose.base` (l.45), so the run uses base + stage override with no file loaded twice; (3) `--compare-in-container`, **default on** (the host has torch, so step (e) would otherwise run on Windows, possibly online); it runs (e) in the image with the E5 bind mounts and `-e HF_HUB_OFFLINE=1`; (4) a raw-event dump to `<out>.jsonl` (`down -v` at l.75 deletes the events). Before the run: create `code\fl\docker\out` (the file is only opened after the ~15 min run, so a missing folder crashes at the end) and add `code/fl/docker/out/` to `.gitignore` (A's task). (5) After BE1: (e) takes hp from `arm_hp.hp` instead of `core.resolve_hp` (l.168); X works either way, so tonight's run does not wait for BE1. **No hp CLI flags.** **Defaults stay exactly as today** (victim 3, kill after 4, restart after 5): the protected CI Docker job calls it with defaults. Fix the "client3" help text. Live run, **after C has logged the seed rule**: command below. Log restart → "[roster] client 2 served by node" → first ok times. This is the first live COVER kill and rejoin. Gate G1. Checks to watch: (b) rejoin grace = restart + 60 s, which fails falsely if the rejoin slips a round (§2.5); (c) is two checks: total excess time of failed rounds ≤ timeout + 15 (l.283), and each failed round ≤ typical + timeout + 25 (l.287). The deadline is max(timeout, 4·steps·s/step), so a (b) or (c) failure may be a too-strict check, not a bug: log it and ask C. (d) needs ok in any round after the restart. | A | 1 h code + ~15 min run | E0b, E5, E6; seed rule in WORKLOG | (a)–(f) pass once (or a logged false (b)/(c) that C accepts); log, timeline and raw events saved; `docker stats` peak and the kill → first-ok time noted |
| OP2 | **Round timeout.** Default 20 s. Start at ~40 s. Sun: provisional value from OP1, after scaling its round times (`dropout_check` forces `COMPOSE_EVAL_EVERY=1`, l.208, so OP1 rounds are longer than stage rounds). Final value in the driver by Mon 12:00, from the Mon dry runs. | A | 15 min | OP1 | No false failed rounds for weak clients in a dry run |
| OP3 | **`demo_driver.py`** (stdlib, `code/fl/docker/`) with `demo.sh` / `demo.ps1` one-line wrappers; `*.ps1` in `.gitattributes`. Spec below. Work continues Mon morning until the 12:00 freeze. | A | 3 h | E5, BE1, OP1 | A cold offline run, driven by the non-presenter, finishes in < 8 min with a kill and a rejoin of client 2 |
| OP4 | **Baseline beside the live run.** Record **`X_FedAvg-n_s416.jsonl`** on Mon at 07:30, before the seed gate (FedAvg-n arm only, same config and OP2 timeout, ~6 min exclusive laptop time; commands below). The stage dashboard loads **only** `X_FedAvg-n_s<seed>.jsonl` from `code\fl\dashboard\stage\` (E5 `command:`). COVER recordings are for rung 2 only: in the main dashboard they share the live session key (`live\|X\|<seed>\|demo\|12`, `store.js:12`; the newest per arm wins, `store.js:15`) and could be shown instead of the live run. Label "recorded on this laptop, same seed and config, untuned lr0 0.2". | A records, B copies | 1 h | E5, OP2 | Baseline visible next to the live run (G3) |
| OP5 | **Kill-and-rejoin recordings.** Mon, after the 11:30 gate, copy `/events/*.jsonl` from good dry runs of the chosen arm and seed into `dashboard/recordings/` (rung 2). s100 kill recordings only if a Mon s100 run is made; otherwise the s100 fallback has its no-kill recordings only (say so). World X minimum; L and QX if time. CPU only. | A runs, B checks | 1 h | OP3, M4a gate | Recordings open FINISHED with failed and rejoined cells |
| OP6 | **Wire-true cost table** for the dashboard and slides (§5.4). | B | 30 min | — | Slide and FE3 use the same numbers |
| OP7 | Two USBs (Mon): image tar + sha256, `git bundle` and `git archive` of the demo tag (§10.6), recordings, replays, static figure, deck PDF, screen video. **Redo the bundle and archive after any `-rN` tag.** | B | 30 min | E4, OP5 | §7.4 ticked |
| OP8 | Honest-limits slide. Disclose first: every image carries all shards (BE6 cut); the server sees per-client reports and the sketch; sketch AUC 1.000 (exploratory); COVER-SA SA-G7 FAIL (MIA AUC 0.795); live FedAvg-n untuned; PP2 not live; demo seed chosen by a schedule-only rule. | C | 30 min | — | Each item carries its status tag |
| OP9 | **Schedule tables.** C computes X, L and QX at seeds 100 and 416, demo profile, T=12, offline (`.venv-lm`, the `sched.py` method), confirms the late-kill limits with one criterion (kill after rN → ✕ rN+1, instant ✕ rN+2, ok rN+3 must exist), and gives A the table the driver hard-codes. | C | 30 min | — | §3 table and limits confirmed; L/QX rows handed to A |
| OP10 | **Deck and Q&A.** One slide per PS phrase (§1.2); a Lean-scope slide (what is proved, what is "derived, Lean pending", `lean/STATUS.md`); a "what's new vs the starter" slide; a team and milestones slide (§9); presenter and Q&A owners per topic (§7.6). Update `research/2026-12-06_failure_regimes/judge_QA.md`: Q1 → LM12/LM13-A, Q13 → C5; add seed-choice, weak-skip and strawman answers. Continues after 12:00; C makes the deck PDF. | C (B reviews) | 3 h | — | Deck PDF; judge_QA.md updated; owners named |

**OP1 live command (PowerShell, repo root).** Kill after r2, restart after r3 (at the first ✕), as on stage:
```powershell
New-Item -ItemType Directory -Force code\fl\docker\out | Out-Null
$env:DASHBOARD_PORT = '8599'   # the dropout-check project starts its own dashboard
py code\fl\docker\dropout_check.py --profile demo --T 12 --timeout 40 --seed 416 --reference `
  --compose-file code\fl\docker\docker-compose.yml --compose-file code\fl\docker\docker-compose.stage.yml `
  --victim 2 --kill-after-round 2 --restart-after-round 3 --out code\fl\docker\out\op1_s416.json; Remove-Item Env:DASHBOARD_PORT
```

**OP4 commands (PowerShell, repo root; `$P` as in §7.5)**
```powershell
$env:COMPOSE_ARMS = 'FedAvg-n'; $env:COMPOSE_WORLD = 'X'; $env:COMPOSE_SEED = '416'
$env:COMPOSE_T = '12'; $env:COMPOSE_EVAL_EVERY = '3'; $env:COVER_FL_ROUND_TIMEOUT = '40'   # OP2 value
docker compose @P down -v
docker compose @P up -d
# after run_end:
docker cp coverdemo-server-1:/events/X_FedAvg-n_s416.jsonl code\fl\dashboard\stage\
```

**`demo_driver.py` specification (OP3)**
- **Shape.** All logic in `demo_driver.py`. `demo.sh` and `demo.ps1` are one-line wrappers. On stage, call `py code\fl\docker\demo_driver.py` directly. Key reading uses `msvcrt` (Windows); `demo.sh` either uses `termios` or prints "Windows only".
- **Preflight.** `docker info`; `docker image inspect cover-fl:cpu` (**never build on stage**); C: free ≥ 2 GB; the stage override file (E5) with `-p coverdemo`, always. It sets every `COMPOSE_*`/`COVER_FL_*` variable and `DASHBOARD_PORT=8501` for its own `up` (shell `$env:` values from OP1/OP4 persist).
- **Run.** Copy existing archives out, `docker compose -p coverdemo ... down -v`, then `up -d` with `COMPOSE_ARMS=<live arm>` (D5), X, `COMPOSE_SEED=<seed>` (416 or 100), T=12, `COMPOSE_EVAL_EVERY=3`, `--timeout` (from OP2). hp from `arm_hp.py`; never for FedAvg-n. Print "stack up — open a fresh tab on 127.0.0.1:8501, Ctrl+F5". **No auto-open.**
- **Events.** Read them as `dropout_check` does (`docker exec coverdemo-server-1 cat /events/events.jsonl`). Fallback: `docker cp coverdemo-server-1:/events/... `, which also works on a stopped container.
- **Victim.** `--victim 2` (pinned; `auto` may pick client 1). The driver hard-codes the schedule table for (X, L, QX) × (100, 416) × T=12 from OP9 and refuses a victim that does not train in every round r3–r5 (what the kill after r2 needs; the seed rule's r3–r6 is stricter). Computing a schedule needs torch, data and GPT-2 (`core.py:22-25`, `ServerLogic.__init__` runs `prepare`), so any other case goes through `docker run`, never on stage.
- **Kill and rejoin (manual cue).** Count rounds only after the live arm's `run_start`. After **round 2's event**: print **KILL NOW**, wait for `k`, then `docker kill coverdemo-client2-1`. At the **first round event where client 2 is failed** (✕, normally r3): print **RESTART NOW**, wait for `r`, then `docker start coverdemo-client2-1`. Expect r4 ✕ at once and ok in r5 (r6 if the 10 s hello is missed; §2.5). Before each cue, drain buffered keys; accept only `k` or `r`. Log the rounds where the kill and restart happened, and K (kill → first-ok time).
- **`--auto-cue`.** Backup: the driver kills and restarts by itself at the same events. **`--no-kill`:** no cues (T-60 warm-up).
- **`--attach`.** After a driver crash or Ctrl+C: no `down`/`up`; only tail the events and give the cues.
- **Watchdog: DEAD states, only before `run_end`** (print `DEAD: <reason>`, say "go to rung 2"):
  - no `run_start` within 1.5 × S (S = measured launch → `run_start`);
  - no new event for 2 × timeout + 60 s;
  - a `Traceback` in the server logs;
  - `run_end` with `ok=false`, or the server container exits before `run_end`. A server exit after `run_end` is normal: **DONE**.
- **Exit codes.** 0 DONE; 2 DEAD; 3 preflight failed; 130 Ctrl+C.
- **Unplanned exit.** Each round, check every non-victim client: if it exited, print **UNPLANNED EXIT** with `docker inspect -f '{{.State.OOMKilled}}'`. Recovery: `docker start coverdemo-clientN-1`.
- **Never call `down` at the end.** It would tear down the dashboard.
- **Summary.** Per-arm xent, the victim's failed rounds, its rejoin round. Copy archives and the raw event dump to `code/fl/docker/out/<ts>/`.
- **Flags.** `--T`, `--seed`, `--replay` (dashboard only), `--victim k`, `--arms`, `--attach`, `--auto-cue`, `--no-kill`, `--timeout`, `--S` (default 120 s until measured), `--slot-start HH:MM` (prints the start offset). **No `--quick`:** T=6 changes the session key and the victim schedule (`core.py:250-251`).
- **KILL NOW stays armed from r2.** Late-kill limits (kill after rN needs c2 planned in rN+1 and rN+3): **s100 last kill after r5** (ok r8; r9 is `x`); **s416 last kill after r8** (ok r11, r12 if the hello is missed: s416 keeps one hello-miss round of margin; strictly, after r9 would still give ok r12; s100 has no margin). C settles both from the OP9 tables.
- **Start offset.** Anchor on the rejoin, not the kill. With K = measured kill → first-ok time: kill time = max(0:50, 2:30 − K); suggested start = slot start + kill time − (S + 2 × round time). `--slot-start` prints it. Calibrate S, round time and K on the Mon dry runs (OP1 uses eval-every 1, so its rounds are overstated).

### 5.4 Cost table (wire-true, estimates from tensor shapes)
Do not change the protected `up_bytes` definition: `test_cost_fields_match_the_model_size` (protected, C only) locks it. Report the wire-true numbers next to it.

| What | Bytes |
|---|---|
| Upload per report (`rep` + `raw` = 2 × `up_bytes`), full depth | 2,949,120 B |
| Upload per report, top-2 weak client | 491,520 B |
| Downlink per planned client per round (`down_bytes` 1,474,560 + A 1,769,472) | 3,244,032 B |
| One-time init sketch, per client | 226,492,416 B |
| One-time init sketch, 5 clients | 1,132,462,080 B (≈ 1.13 GB) |

The sketch is sent for every arm (`fedlora_dc.py:143`). After the finals, dropping `raw` and sending A once halves the upload and cuts the downlink by about 55 % (§9 S3).

---

## 6. Critical path and dated timeline

**Ordering facts** (everything else follows the table)
1. C logs the seed rule in WORKLOG before any s416 run, OP1 included. E5 exists before any Compose run (image rule).
2. BE1 (`arm_hp.py`) comes before OP1's switch to `arm_hp.hp`, before OP3 uses hp, and before any non-X or M4a run.
3. OP5 recordings come only after the 11:30 M4a gate, so they show the chosen arm.

**Laptop rule.** The demo laptop runs one heavy job at a time. The **Laptop** column is its only schedule. D12 names who drives it. C runs parity, M1, M6 and L2/L3 on C's own machine.

**Timeline (all times IST)**

| When | A (Surabhi) | B (Tarun) | C (Jemin) | Laptop |
|---|---|---|---|---|
| **Sun 13 Dec 19:30–19:50** | **E0** free C: (with the user) | Decide D1, D5, D12; get E2 consent | **T0**; **log the D11 seed rule in WORKLOG**; OP9 tables | E0 |
| Sun 19:50–20:45 | E0b, E2, E4 tar to D: (E3 if needed: +1 h, shift all A rows); E5 override, E6 | FE0 (10 min), then FE1 | s416 in-process preview (below); M4a parity script | E0b, E2 (`wsl --shutdown`), E4 save, **E5/E6 test run** |
| Sun 20:45–21:15 | OP1 code: `--victim`, `--compose-file`, `--compare-in-container`, raw dump; `out` folder, `.gitignore` | FE1 + `test_store.mjs` | Parity result → WORKLOG | B's node test (short); else idle |
| Sun 21:15–22:00 | **OP1 live run** (seed 416, victim 2, kill after 2, restart after 3), `docker stats` | FE5, FE3 (no laptop tests) | OP8; M1/M6 baseline (own machine) | **OP1 Compose, exclusive** |
| Sun 22:00–22:45 | **BE1** `arm_hp.py`, then OP1 (e) → `arm_hp.hp`, then provisional OP2 | FE3, FE4, FE8; FE2 only if D1 = (a) | Review BE1 diff; BE4 note; OP10 start | A's BE1 check run (QX, short T) |
| Sun 22:45–23:00 | Start OP3 | **Dashboard tests (L1) before freeze** | L2 on own machine (§10.2) | **B's tests, exclusive** |
| Sun 23:00–23:30 | **Manual minimum-path dry run** (§7.5): note S, round time, K | Dashboard PR to C | **23:15:** squash-merge FE, BE1, OP1, E5 PRs; untracked files; L0 | **Dry run, exclusive** |
| **Sun 13 Dec 23:30** | **Freeze + tag `finals-freeze-2026-12-13`**; branch `finals/2026-12` (§10.6) | | | |
| Mon 14 Dec 07:30–08:30 | E7 cold boot (no driver warm-up); **OP4: record `X_FedAvg-n_s416`**; OP3 driver: watchdog, `--attach`, cues | OP4 copy to `stage\`; FE6 | Q&A prep (§7.6); ρ₀ from `lm10_analysis.txt` | **E7, then FedAvg-n recording, exclusive** |
| **Mon 08:30–09:15** | **First driver dry run**: COVER-rtr2-r0-clip, seed 416, kill client 2 after r2. Seed gate and M4a Compose run; G2 run 1 only if M4a ends GO and s416 passes | Watch the dashboard; note console errors | Decide the seed (operational gate, §3). A non-finite loss here is an M4a NO-GO, not a seed fail: then the 09:15 COVER-clip run decides the seed | **Dry run, exclusive** |
| Mon 09:15–11:15 | G2 dry run (COVER-clip, chosen seed; G2 run 1 if 08:30 does not count); calibrate S, round time and K; driver fixes; final OP2 | OP7 USB prep; FE9 | **OP10 deck + Q&A** (3 h) | **Dry runs, exclusive** |
| **Mon 14 Dec 11:30** | **M4a gate** (C decides with A) | | Decides | idle |
| Mon 11:30–12:00 | Set arm, seed and timeout in the driver; final fixes | FE10 start (stretch) | Stage line for the chosen arm; OP10 | idle |
| **Mon 14 Dec 12:00** | **Demo-script freeze, tag `finals-demo-2026-12-14`** | | | |
| Mon 12:00–14:00 | G2 dry runs 2–3; **OP5** recordings; G0 tar check | OP7 USB ×2 (bundle + archive) | OP10 continues; deck PDF; honest-limits slide final | **Dry runs, exclusive** |
| Mon 14:00–17:00 | Dress rehearsal ×2 with the §7.5 runbook | Non-presenter drills rung 2 on 8502 (G4); screen video | Presenter rehearsal, Q&A drill | **Rehearsals, exclusive** |
| **D-1, 18:00** | **Go/no-go G0–G4** (§7.3) | | | |
| D-1 evening (if D > Tue 15) | Extra rehearsals; no code changes | | | rehearsals |
| **D** | §7.5 runbook from T-60 | Operator (cues, fallback) | Presenter, Q&A | live demo |

**C's s416 preview** (own machine, narration only, never a claim). From `code\fl` (`run.py` uses relative imports and needs `--out` and `--arm`):
```powershell
cd code\fl
py -m cover_fl.run --engine inprocess --profile demo --world X --seed 416 --T 12 --eval-every 3 --arm COVER-clip --eta-s 1.0 --beta 0.5 --out ..\results\fl\preview_s416_cover.jsonl
py -m cover_fl.run --engine inprocess --profile demo --world X --seed 416 --T 12 --eval-every 3 --arm FedAvg-n --out ..\results\fl\preview_s416_fedavg.jsonl
```

After a freeze, only fixes that unblock a G-gate go in, each as a squash commit on `finals/2026-12`, tagged `-rN` (§10.6).

---

## 7. Demo script, fallbacks, gates, runbook and Q&A

### 7.1 Three-minute demo
World X, seed 416 (fallback 100), demo profile, T=12, `COMPOSE_EVAL_EVERY=3`, timeout from OP2 (~40 s). **Live arm only** (D5). FedAvg-n of the same seed is the recording beside it. The operator starts the driver at the offset it prints (§5.3), so round 2 ends at the kill time (~0:50–1:00); ✕ comes at ~1:30–2:10 and the rejoin at ~2:00–2:40. These times assume K ≈ 90–100 s. With a larger K the kill stays at 0:50, and the presenter narrates loss, FE9 and influence during round 3's wait. Judges see evals at r3 and r6 only; **the run ends about 2 min after the talk, and the final KPI is shown during Q&A.**

| Time | Panel | What to say |
|---|---|---|
| before 0:00 | — | Operator starts the driver (§7.5); presenter on slides until the operator says "LIVE" |
| 0:00–0:25 | Nodes | 5 containers, CPU caps 2.0 → 0.5. Only the weak devices hold legal and code. Raw text never leaves a device; caveat: the images carry all shards today. |
| 0:25–0:50 | Coverage + "reached every layer" KPI | **PS-R2: low-power devices meaningfully contribute.** Naive FedAvg lets weak devices afford only the top 2 layers, so legal and code never train 10 of 12 layers. COVER gives the same compute as a full-depth step (one step in ~70 % of rounds); legal and code reach all 12 layers by r2 (s416). |
| ~0:50–1:15 (kill time, §5.3 formula) | Timeline | "Now we pull the plug on the dialog device, client 2." Operator presses `k` at KILL NOW (after r2). |
| 1:00–1:35 | Loss + FE9 thumbnail | **PS-R5: converges despite heterogeneity.** The live curve is one seed and noisy; the evidence is LM12-D, 3 seeds, T=40 (FE9). **Never narrate the live weak-loss KPI before r9.** Round 3 is waiting one deadline (40–80 s) meanwhile. |
| 1:35–2:10 | Influence, then Timeline | Read the live pull of client 0; cite LM10 (preregistered PASS, ρ₀ 0.29–0.35 vs ~2.9); share of the update, not of the benefit. Whenever ✕ appears for client 2 (~1:30–2:10), the operator presses `r` at once (RESTART NOW). Presenter: "the round waited one deadline; no stall. Next round it is ✕ again at no cost, and it rejoins on the round after." |
| ~2:00–2:40 | Timeline | Client 2 **rejoins in r5** ("rejoined" badge). If the badge is not up by 3:00: "it rejoins next round; we will show it in questions." |
| to 3:00 | Slide | Tuned FedAvg-n (LM12/LM13-A), P2 baselines, C5 scale, SCALE3 TinyLlama (preregistered PASS, medians). One honest-limit line. "The run ends in about 2 minutes; we will show the final numbers during questions." |

**Honesty lines to have ready**
- **Live arm.** M4a live: "Live: COVER with the robust trust region at stage size; the preregistered GPT-2 results add PP2 averaging at deployment." COVER-clip live: "Live: core COVER aggregator at stage size. Our preregistered results use the final variant SAFE2+PP2 at full GPT-2 size." **Never claim PP2 live.**
- **Seed.** Chosen by a schedule-only rule logged before any run (§3); no loss was looked at. Demo runs are not evidence.
- **Baseline.** Live-recorded FedAvg-n is untuned (lr0 0.2). The tuned comparisons are LM12 and LM13-A, both preregistered PASS.
- **Seed-100 numbers (only if s100 is used; label "s100").** By `run_end.summary.pc`, COVER-clip leaves news (+0.071) and code (+0.032) worse than untrained; FedAvg-n leaves none worse. Mean xent 3.911 vs 3.983. Pull of client 0: FedAvg-n 3.01, COVER 0.55. Single seed, demo profile, not evidence. Seed-416 numbers are unknown until the Mon run.
- **−0.267 (resolved).** LM12 B1p, X, COVER vs tuned FedAvg-n: −0.2673, 20/20, Holm 1.9e-6 (WORKLOG:284). Not the LM13-P2 −0.267, which is COVER vs FedProx (WORKLOG:242).
- **Slot drift:** see the recovery table in §7.5.

### 7.2 Fallback ladder (switch within 15 s)
1. **Live** driver on 127.0.0.1:8501.
2. **Kill/rejoin recording on 127.0.0.1:8502**, pre-launched at T-15 in a second tab (command in §7.5). Port 8502, because the Compose dashboard holds 8501 and `server.py:100` sets `allow_reuse_address=False` on Windows. If `events.jsonl` is missing, the server loads the sibling archives as FINISHED; press Play. Say "a recorded kill run from this laptop".
3. **GPT-2 replays** (default `replays/`), tagged dev seeds, "not evidence".
4. **Static figure plus a screen video** from the USB.

`dropout_check.py --backend local` is **not** a fallback (POSIX only; `.venv-lm` has no `flwr`). The minimum live path, if the driver is not ready, is in §7.5.

### 7.3 Go/no-go gates (D-1, 18:00)

| Gate | Condition | Owner |
|---|---|---|
| G0 | The image tar's sha256 matches, `tar -tf` lists it, and it loads on a second machine (if available) | A |
| G1 | OP1 (seed 416, victim 2, kill after 2, restart after 3, stage override) passes (a)–(f) | A |
| G2 | 3 offline dry runs of the driver with the chosen arm and seed, kill + rejoin of client 2, each **< 8 min**, no manual fixes, no DEAD or UNPLANNED EXIT | A |
| G3 | 0 dashboard console errors; the baseline of the same seed is visible; the browser shows LIVE after Ctrl+F5 | B |
| G4 | The non-presenter has rehearsed the switch to rung 2 on 8502 | B |

- If G0 fails, use rung 2 or lower and say so.
- If G1 or G2 fails, keep the live run without the kill and show the kill/rejoin recording.
- If assertion (b) fails in OP1, first check whether the rejoin slipped a round (grace is restart + 60 s, §5.3), then whether the victim was planned in the kill window (§3 table). Neither is a runtime bug.

### 7.4 Offline checklist
- [ ] `cover-fl:cpu` on the demo laptop; `docker save` tar (sha256 recorded) on D: and 2 USBs.
- [ ] GPT-2 inside the image (`/opt/hf_cache`); host copy in `~/.cache/huggingface/hub/models--gpt2`.
- [ ] `git bundle` and `git archive` of the demo tag on the USB, with sha256, redone after any `-rN` (§10.6).
- [ ] Kill-and-rejoin recordings of client 2 for the chosen seed (s100 only if a Mon s100 run was made; else s100 has no-kill recordings only); `X_FedAvg-n_s<seed>.jsonl` in `code\fl\dashboard\stage\`; replays; static PNG; deck PDF; screen video.
- [ ] Stage override: `cover_fl` and `docker` mounts in server + client0–4, `pull_policy: never`, offline variables on every service, `COMPOSE_RUN_TIMEOUT`/`COMPOSE_STARTUP_DELAY` whitelisted, `COMPOSE_SEED` set; `_Roster` probe prints `True`.
- [ ] Wi-Fi off. The dashboard has no CDN or fonts (CSP `default-src 'self'`).
- [ ] Mains power; Docker memory ≥ 14 GB; no WSL swap on C:; C: ≥ 2 GB free; Windows Update and Docker auto-update paused (with consent).
- [ ] Projector in **Extend** mode at native resolution: browser on the projector, terminal on the laptop. Light theme, zoom 125–150 %.
- [ ] Use `up -d`, never `--abort-on-container-exit`. `down -v` only before a run, never after.
- [ ] `.claude/launch.json` "dashboard" on **8502** (FE8, launcher only); rung 2 (§7.5 command) tested and opens FINISHED.
- [ ] Slot day D and reporting time written at the top of this plan.

### 7.5 Stage runbook (PowerShell, repo root `D:\iitb`)

```powershell
$Seed = '416'   # or '100' if the Mon 08:30 gate (or the 09:15 COVER-clip run) failed it
$P = @('-p','coverdemo','-f','code\fl\docker\docker-compose.yml','-f','code\fl\docker\docker-compose.stage.yml')
```

**T-60**
- Mains on; Focus Assist on; Wi-Fi off; projector in Extend mode at native resolution.
- `git -C D:\iitb describe --tags` shows the demo tag; `git -C D:\iitb status` is clean (bind mounts serve the working tree).
- Start Docker Desktop; `docker info`; `docker image inspect cover-fl:cpu`; `Get-PSDrive C` shows ≥ 2 GB free.
- One full warm-up run without the kill: `py code\fl\docker\demo_driver.py --victim 2 --seed $Seed --no-kill`. Note S (launch → `run_start`). It warms the page cache.

**T-15**
- Pre-launch rung 2: `py code\fl\dashboard\server.py --port 8502 --events code\fl\dashboard\recordings\events.jsonl --replays code\fl\dashboard\recordings`. Open tab 2 on `127.0.0.1:8502` and test Play.
- Open the static PNG and the screen video. Close other 8501 tabs.

**T-2** (exactly: the start time `--slot-start` prints, §5.3)
- `py code\fl\docker\demo_driver.py --victim 2 --seed $Seed --S <measured> --slot-start <HH:MM>` (not `demo.ps1`).
- After "stack up": a fresh tab on `127.0.0.1:8501`, Ctrl+F5 (the browser keeps old runs with the same session key). Go live only when the badge reads LIVE.

**Operator script**
- Say "LIVE" when the badge reads LIVE at round 1.
- Presenter: "Now we pull the plug on the dialog device, client 2." Press `k` at KILL NOW (after r2).
- When ✕ appears for client 2 (r3), press `r` at once. r4 shows ✕ again at no cost.
- Say "rejoined" at the first ok (r5). The operator never speaks numbers.

**Recovery moves**

| Symptom | Move |
|---|---|
| Driver crashed or hung | `docker kill coverdemo-client2-1` / `docker start coverdemo-client2-1` by hand, or `py code\fl\docker\demo_driver.py --attach` |
| Clients never started (server unhealthy on a cold disk) | `docker compose @P up -d` again |
| UNPLANNED EXIT | `docker inspect -f '{{.State.OOMKilled}}' coverdemo-clientN-1`; `docker start coverdemo-clientN-1`; say "a real dropout; it rejoins" |
| DEAD (no `run_start` by 1.5 × S, or no event for 2 × timeout + 60 s, or a Traceback) | Switch to tab 8502 (rung 2): "a recorded kill run from this laptop" |
| Slot starts late | Kill at the next round (KILL NOW stays armed from r2). Past the last kill round (after r8 at s416, after r5 at s100; C confirms from OP9): narrate the live loss; show the kill from rung 2 |
| No rejoin badge by 3:00 | "It rejoins next round; we will show it in questions." |

**Minimum path** (driver not ready; also the Sun 23:00 dry run):
```powershell
Remove-Item Env:DASHBOARD_PORT -ErrorAction SilentlyContinue; $env:COMPOSE_ARMS = 'COVER-clip'; $env:COVER_FL_ROUND_TIMEOUT = '40'
$env:COMPOSE_WORLD = 'X'; $env:COMPOSE_SEED = $Seed; $env:COMPOSE_T = '12'; $env:COMPOSE_EVAL_EVERY = '3'
docker compose @P down -v
docker compose @P up -d
# after round 2 is shown:
docker kill coverdemo-client2-1
# at the first failed round of client 2 (r3):
docker start coverdemo-client2-1
```
The default arms would run FedAvg-n first and the default timeout is 20 s, so always set both.

**After the slot:** leave the stack up. No `down`. Show the final KPI during Q&A.

### 7.6 Q&A (one line each; owners named in OP10)

| Question | Short answer and source |
|---|---|
| Why seed 416? | A schedule-only rule (weak devices train early and often, client 2 trains in every round r3–r6), logged in WORKLOG before any run; 9 of 900 seeds pass; demo runs are not evidence (§3) |
| Why do weak devices skip rounds? | ⌊c·s+u⌋ with c = 0.7035 (`fedlora.py:267-276`, WORKLOG:768, :856); availability 0.6/0.5 and a 0.3 mid-run drop (`fedlora.py:48-49`) |
| COVER is behind on the weak domains at r6 | One seed, 8 test sequences. At s100 the weak gap goes from +0.43 (r6) to −0.30 (r12) |
| Is FedAvg-n a strawman? | Live one is untuned (lr0 0.2). Tuned: LM12 B1p X −0.267 vs tuned FedAvg-n, 20/20, Holm 1.9e-6 (WORKLOG:284); LM13-A −0.261 X / −0.263 QX, 20/20 (preregistered PASS); `eta_s` grid-edge caveat |
| Stronger baselines? | P2: X 20/20 against each, Holm p 3.8e-6 (preregistered PASS) |
| Does a data-rich device dominate? | LM10 ρ₀ 0.29–0.35 vs ~2.9 (preregistered PASS; C confirms from `lm10_analysis.txt`); QX leave-one-out; `PS_COVERAGE_REVIEW` §0.1 |
| Who loses? | `judge_QA.md` Q4; Q world +0.005 |
| When does COVER not help? | IID / H: +0.01–0.03; when the weak-held share ≤ 0.5, gain ≈ 0 (`judge_QA.md` Q2) |
| What if the strongest node dies? | Not shown live. DR1, n = 4 (`research/2026-12-09_dropout/REPORT.md`; `judge_QA.md` Q7) |
| Is it stable? | LM7/LM8 blow-ups led to SAFE2; LM9 P1-X FAIL is disclosed (`judge_QA.md` Q8) |
| Does it scale? | C5 at N = 20; SCALE3 TinyLlama, all primary rules pass (medians) |
| Privacy? | Sketch AUC 1.000 (exploratory); COVER-SA SA-G7 FAIL, MIA AUC 0.795; no runtime SecAgg/DP |
| What is proved? | 386 main Lean theorems (`lean/STATUS.md`, 2026-12-11 tally); the coverage floor is "derived, Lean pending" |
| Cost and novelty? | §5.4 wire-true table; 6× upload (`judge_QA.md` Q11); novelty vs FedRA (Q10) |

---

## 10. Testing strategy
§10.1 (post-finals M4b tests), §10.5 (bookkeeping, memguard) and §10.7 (known CI gaps) are in the Appendix.

### 10.2 Layered test matrix and local CI (while Actions is down)

| Layer | What | Command / where | Time | Owner |
|---|---|---|---|---|
| L0 guard | `git diff` against the SPEC §1.1 list (incl. `deploy.py`, `flwr_app/**`); `md5sum -c` for `fedlora.py` | any machine | < 5 s | author, C |
| L1 dashboard | `py -m unittest discover -s code/fl/dashboard/tests` (18 tests); `node code/fl/dashboard/tests/test_store.mjs` (repo root, FE1 expectations). Both pass before the Mon 12:00 freeze | laptop, 22:45 slot | < 1 min | B |
| L1 ops | `code/fl/docker/tests/` (from v0.2 H3) | any | < 30 s | A |
| L2 core parity | M1 + M6: `pytest tests/test_m1_core.py tests/test_m6_audit.py -q --durations=10`. Tonight on C's machine only (the laptop host has no `flwr` and no free slot) | C's machine | M1 5–10 min | C |
| L2b | M4a parity, `code/fl/docker/m4a_parity.py` (§5.1) | C's machine, tonight | ~1 h | C |
| L3 Flower | M2, M3, M5, never on the laptop during a Compose slot | C's machine | M2 5–8, M3 8–10 min | C |
| L4 Compose e2e / chaos | OP1 | laptop | ~15 min | A |
| L5 performance | G2 dry runs + `docker stats` | laptop | < 8 min each | A |
| L6 manual | G3 console check | laptop | 5 min | B |

- **Tonight:** L0 → L1 → L2 → L3; stop at the first red. One WORKLOG line per run: commit, layers, counts, durations.
- **Merge rule while Actions is down** (replaces SPEC §1.2 rule 3, "CI is the gate"): a local-CI WORKLOG line for the head commit, plus C's sign-off. Only C merges, squash, never a push to main.
- No `core.py` change is planned. If one is made, M1 must stay bit-identical.

### 10.3 Finals live checks
- **OP1:** (a)–(f) pass at seed 416, victim 2, kill after 2, restart after 3, with the stage override; log, timeline and raw events kept.
- **BE1:** FedAvg-n `run_start.config` has no `eta_s`/`beta`; QX and L reach `run_end`.
- **Sun 23:00:** manual minimum path reaches `run_end`; S, round time and K noted.
- **Mon 08:30:** first driver dry run (seed gate, M4a; G2 run 1 only if M4a ends GO and s416 passes, else the 09:15 run is G2 run 1). Then G2–G4 (§7.3), E6 and E7.

### 10.6 Freeze, tag and branch procedure
1. **Sun 23:15:** C squash-merges the FE, BE1, OP1 and E5 PRs into main (only C merges). Every untracked file on the laptop (`DEVELOPMENT_PLAN.md`, `DEV_REPORT_2026-12-13.md`, the d8 `.npy` files if they are evidence) goes in by PR or into `.gitignore`, with `code/fl/docker/out/`. `git status` clean. L0 + L1 on the laptop (22:45 slot), L2 on C's machine; logged.
2. **Sun 23:30:** in C's clone, after pulling main: `git tag -a finals-freeze-2026-12-13 -m "core/protected freeze"`; cut branch `finals/2026-12` from it; push both. On the laptop: `git fetch --tags; git switch finals/2026-12`.
3. Demo-script work goes through short PR branches into `finals/2026-12`; C squash-merges after L0/L1/L1-ops. **No generated Co-Authored-By lines** (SPEC §1.2 rule 6).
4. **Mon 12:00:** tag `finals-demo-2026-12-14`. After that only G-gate fixes, tagged `finals-demo-2026-12-14-r1`, `-r2`, ... The laptop fetches and switches after each tag.
5. **USB:** `git bundle create cover-finals.bundle --all` and `git archive` of the demo tag; sha256 of both in the checklist. **Redo after any `-rN` tag.**
6. **After the finals:** merge `finals/2026-12` into main by PR; release v0.2.0 when H1 is green.

---

## 11. Risks and mitigations
Low and accepted risks (R8, R13, R14, R17) are in the Appendix.

| # | Risk | Likelihood / impact | Mitigation | Owner |
|---|---|---|---|---|
| R1 | **C: runs out** (0.876 GB at ~19:00 and falling); daemon down; image unconfirmed; no tar | high / blocks everything | E0 first (≥ 3 GB); E2 swap off C:; tar on D:; G0 by sha256 + second machine | A |
| R2 | **M4a not green by Mon 11:30** | medium / stage runs COVER-clip | COVER-clip is the default; gate before the 12:00 freeze | C, A |
| R3 | **No COVER kill or rejoin ever seen live** | medium / kill demo fails | OP1 tonight (G1); Mon dry runs; rung 2 on 8502 | A |
| R4 | **Timing.** One arm takes 5.3 min; the first missed round costs 40–80 s; the restarted node misses the next round's refresh; the previous team may overrun | certain | Live arm only (D5); kill after r2, restart at the first ✕, ok at r5; computed start offset; slot-drift rule (§7.5) | A |
| R5 | **Overclaiming isolation and privacy** | medium / credibility | Disclose first (OP8); "training data never leaves the device", not "zero exposure" | C |
| R6 | **Strawman challenge** (live FedAvg-n untuned) | high / Q&A | FE5 label; LM12/LM13-A; §7.6 | C |
| R7 | **Cost slide understates by 2×** | medium | §5.4, FE3 | B |
| R9 | **False failures for weak clients**; s416 has more full-depth weak steps | medium | OP2 from OP1 at s416 (scaled), final from Mon dry runs; G2 checks | A |
| R10 | **RAM / OOM.** Caps ~12.3 GB + uncapped server; an OOM exit (137) looks like a kill | medium | E2 ≥ 14 GB; driver OOMKilled check and UNPLANNED EXIT; `docker start` | A |
| R11 | **Gain view hurts COVER on s100** (2 devices worse by `summary.pc`) | certain if gain is primary at s100 | D1; FE2 names its source | B, C |
| R12 | **Hp applied to FedAvg-n, or Q/QX/L KeyError** | medium without BE1 | `arm_hp.py`, never FedAvg-n; `beta` > 0 | A |
| R15 | **SAFE2 framing** (REV blow-up; LM9 P1-X FAIL) | medium / Q&A | Honest-limits slide; exact tags | C |
| R16 | **Rung 2 fails** (port 8501 busy; `events.jsonl` missing) | medium | Port 8502, pre-launched at T-15; sibling archives | B |
| R18 | **Laptop contention**, incl. port 8501 | medium | Laptop column; D12; C tests on own machine; dev dashboard on 8502, OP1 on 8599 | A, B |
| R19 | **Silent hang before `run_start`** (no `run_end`; server waits 1800 s) | medium | Watchdog DEAD states; rung 2 | A |
| R20 | **Wrong number on a slide** (ρ₀; −0.267 now resolved) | medium | C confirms ρ₀ before the deck PDF | C |
| R21 | **Seed 416 behaves badly live** (unknown losses, slower rounds) | medium | Operational gate Mon 08:30 (or 09:15); fallback s100; never narrate live weak KPI before r9 | C, A |
| R22 | **Slot day D unknown** | medium | T0 tonight; gates relative to D-1 | C |
| R23 | **Ungated merges** (#15, #17 without CI; Actions down) | medium / hidden regressions | Local CI matrix and merge rule (§10.2); H1 after the finals | C |
| R24 | **Stage operation errors**: buffered keys fire both cues; terminal not focused; stale browser session; Windows or Docker update prompt offline | medium | Key drain, `k`/`r` only; Extend mode; Ctrl+F5 and LIVE badge; updates paused (E2); `--auto-cue` backup | A, B |
| R25 | **Stale image**: code is baked in and the image likely predates #15/#17, so Compose without the override runs old `cover_fl` (no `_Roster`, no rejoin); `code/lm` is not mounted | high if the override is skipped | Image rule (header, START HERE); E0b `.Created`, `_Roster` and `rtr` probes; E5 acceptance probe; driver and OP1 always pass the override; E3 rebuild if `rtr` is missing | A |

---

## 12. Open decisions for the team
Closed decisions (D2, D3, D7, D8, D11) are in the Appendix.

| # | Decision | Options / resolution | Who | By |
|---|---|---|---|---|
| D1 | **Gain as the primary view** | (a) Gain primary, with the prepared explanation; (b) mean/weak/worst headline, gain second. FE2 only for (a). | B + C | Sun 13 Dec 20:00 (19:30 passed) |
| D4 | **Round timeout** | ~40 s to start; provisional from OP1 (scaled), final in the driver by Mon 12:00 from the dry runs | A | Mon 12:00 |
| D5 | **Arms run live** | **Recommended:** live arm only, FedAvg-n recording of the same seed beside it. Confirm. | A + B | Sun 13 Dec 20:00 |
| D6 | **Name of the deployed variant on slides** | M4 has no DC, so "COVER+DC+PA" is wrong; "deployed COVER (+PA)" suggested. One label everywhere. | C | Mon 14 Dec deck |
| D9 | **`TUNED_HP` rows** | Finals use `arm_hp.py`; one source in §9 H2. | C | After the finals |
| D10 | **M4b event slot** | After the finals (§9 S1, S2). | C | After the finals |
| D12 | **Who drives the demo laptop** | Default: A for Compose runs, B for dashboard tests. Name one person per slot. | A + B | Sun 13 Dec 20:00 |
| T0 | **Slot day D and reporting time** | Record at the top of this plan. | C | Sun 13 Dec tonight |

---

## Appendix

### 1.6 How the plan scores against the judging rubric
Scores are the judges-reviewer's estimate for v1 (1–5).

| Rubric line | v1 | What v2/v3 change to raise it |
|---|---|---|
| Understanding of the problem | 3 | §1.2 rows for PS-R1, PS-R2, PS-R4; the "quiet channels" crux on a slide, not only in the influence panel (OP10) |
| Technical soundness | 3 | Seed 416 makes PS-R2 visible live; FE9 carries convergence; never narrate the live weak KPI before r9 |
| Innovation | 3 | "What's new vs the starter" slide and a Lean-scope slide (OP10) |
| Clarity | 3 | One label for the deployed variant (D6); one honest-limit line in the talk, the rest on the slide and in Q&A (§7.6) |
| Rigour | 4 | Seed rule logged before any s416 run; demo runs marked non-evidential; slide numbers provenance-checked (R20) |
| Team fit and execution | 2 | Team/milestones slide, presenter and Q&A owners (OP10); stage runbook (§7.5); post-finals milestones (§9) |

### 2.6 details: contracts
**Core API (SPEC §5).** The `core.py` signatures, plus `client_app`, `make_server_app(cfg, sink)` and `run_flower(...)`. No public names change. `core.py` imports nothing from Flower.

**Wire (SPEC §7).** `hello` is a QUERY; sketch and fit are TRAIN messages. Tensors are float32 numpy in `pack_blocks` order. Scalars go in `ConfigRecord`.

**Events: `cover-fl/v1` (`events.py`, protected, C only).**
- Each run emits `run_start`, then T `round` events, then `run_end`.
- `_CFG_KEYS` has no `pp2` key. `run_end.summary` is a single row. M6 fields are optional (SPEC §6.1).
- The validator checks only required keys and types, so extra keys pass. `stream.py:31` sanitises inf. It rejects any schema other than v1 (`events.py:12`), so new fields wait for the v2 plan (§9, S1).

**Run config: `code/fl/flwr_app/pyproject.toml` (protected, C only).**
- It already declares `eta_s = -1` and `beta = -1` (-1 means "resolve from `TUNED_HP`"). So per-arm hp (BE1) needs **no protected change**.
- `deploy.cfg_from_run_config` (`deploy.py:51-53`) keeps only `RunConfig` fields and **deletes values ≤ 0**. So `beta = 0` cannot be passed. Every passed `beta` must be > 0.
- A `pp2` key would be dropped silently today. Moot if M4b enables PP2 from the arm (`arm.rtr is not None`), the preferred design.

### 8. Feature roadmap
P2 and later: see §9. What not to build before the finals: §1.5.

**8.1 P0 (finals)**

| # | Feature | Status | Finals work |
|---|---|---|---|
| F2 | Worlds X/H/S1/Q/QX/L via CLI/Compose | PARTIAL (KeyError Q/QX/L; rtr2 everywhere) | BE1 `arm_hp.py` |
| F5 | Deployed COVER | M4a runs today with explicit hp; M4b (PP2) MISSING | M4a, gated Mon 11:30; M4b → §9 S2 |
| F8 | Live kill/rejoin | BUILT, no COVER kill ever seen live | OP1, OP3 |
| F9 | Influence ledger / no quiet dominance | core built, dashboard pull wrong | FE1 |
| F11 | Convergence: ppl, gain view | PARTIAL | FE5, FE9; FE2 if D1 = (a) |
| F12 | Own-shard isolation | MISSING | **Cut**; disclose (OP8) |
| F16 | Recordings fallback (kill/rejoin) | PARTIAL | OP4, OP5 |
| F17 | One-command demo | MISSING | OP3 |
| F21 | Honest-limits slide | docs only | OP8, OP10 |

**8.2 P1 (Mon 14 Dec: docs, slides and figures only)**

| # | Feature | Notes |
|---|---|---|
| F6 | Stronger baselines (FedProx, FedAdam, MIFA, trimmed mean, tuned FedAvg-n) | LM12/LM13-A and P2 preregistered PASS in X; QX descriptive; research D7 ext exploratory. Slides only |
| F10 | Cost: bytes, time, FLOPs, RAM | §5.4; FLOPs and RAM outside the stream (`bench_cost.py`, `monitor_compose.py`) |
| F13 | Privacy evidence | COVER-SA SA-G1–SA-G6 PASS, **SA-G7 FAIL** (MIA 0.795); sketch AUC 1.000 exploratory. Slide only |
| F18 | Results index with provenance | FE10 |
| F19 | TinyLlama | SCALE3, all primary rules PASS (medians). Slide only |

### 9. After the finals: milestones

Order: **v0.2 before any protected change; S1 before S2 and S3; V1 before V2 and V5.** "S1" here is the schema milestone, not world S1.

**v0.2 hygiene (Tue 22 – Thu 24 Dec, ~2 days)**

| ID | Item | Owner | Effort | Done when |
|---|---|---|---|---|
| H1 | Restore CI billing; fix the guard regex to SPEC §1.1; add a dashboard job and a `docker/tests` step (`.github/**`, protected, C only) | C | 0.5 d | A PR touching `deploy.py` is rejected; all green |
| H2 | One hp source: `core.DEPLOY_HP` + `resolve_hp(world, arm, explicit=...)`, used by `compose_server`, `compare.py:96`, `dropout_check`, `demo_driver`; `arm_hp.py` moves into core | A (C reviews) | 0.5 d | grep finds hp literals in one file; M1 bit-identical |
| H3 | `code/fl/docker/tests/` stdlib unittest (not protected): victim table, hp table, override parsing, driver terminal states | A | 0.5 d | < 30 s, no torch, no Docker |
| H4 | `LICENSE` + `THIRD_PARTY.md` from `importlib.metadata` in the image; rule-4 originality note (`problem_statement.md:56`) | C | 2 h | Files present |
| H5 | README test counts and runtimes from `--durations`; release-notes template; `CHANGELOG.md` | B | 2 h | Counts match a run |
| H6 | Structured logging: JSON lines to `out/<ts>/` | A | 0.5 d | Driver and server logs parse |

**v0.3 protocol (~1 week)**

| ID | Item | Owner | Effort | Done when |
|---|---|---|---|---|
| S1 | `cover-fl/v2` schema plan; validator accepts v1 and v2 (`events.py`, protected, C only); dashboard reads both; v1 recordings still replay | C + B | 1 d | Old recordings replay |
| S2 | M4b: PP2 in `core.py` enabled from the arm, `test_m4_final.py` (§10.1), PP2 event field, SPEC M4 section (protected, C only); strong-node kill under SAFE2+PP2 | C + A | 1.5 d | §10.1 cases green |
| S3 | Protocol slimming: drop `raw`, send A once (`flower_apps.py`, protected, C only) | C | 0.5 d | Same xent; upload halved; cost test updated under v2 |
| S4 | Own shards, then a test-shard-only server (BE6 design: read k from the manifest/env, return a length-K list with placeholders, short-circuit before `profiles.load_pools`; shards keyed by profile, world, seed) | A, C | 1.5 d | Shard equivalence test passes |
| S5 | Effective-config assert in `run_start` (`deploy.py`, protected, C only); `train_s` end to end; RAM per container per profile | C, A | 0.5 d | Dropped keys fail loudly |
| S6 | Multi-stage image, size budget (~3.45 GB, unverified), pinned base digest, image sha256 per release | A | 0.5 d | Budget met |

**v1.0 deployment (January)**

| ID | Item | Owner | Effort | Done when |
|---|---|---|---|---|
| V1 | TLS instead of `--insecure`; SuperNode auth (`flower_apps.py`/`flwr_app/**`, protected, C only) | A | 1 d | Stack runs with TLS |
| V2 | Multi-host on 2+ real machines; FedAvg-n live in parallel | A | 1–2 d | Kill/rejoin passes `dropout_check` (a)–(f) |
| V3 | Client-side evaluation (`flower_apps.py`, protected, C only) | A + C | 1 d | Server holds no client test sets |
| V4 | Observability: timing and RAM in stream v2; health panel | B | 1 d | Panel live |
| V5 | SecAgg/DP design doc, resolving clipping vs per-client norms | C | multi-day | Doc; no runtime claim |

**Research track:** results index (P2-9, if FE10 is unfinished); multi-seed dashboard view (P2-10); full-profile recordings X/L/QX × 2 arms × 3 seeds on Kaggle (P2-11, ~2 T4-hours, no laptop GPU); TinyLlama in `cover_fl` (P2-14, `profiles.py`, protected, C only); COVER+PW if its d1 test passes (P2-15); F22 COVER+NR gate as a `cover_fl` arm; **P2-19: a demo-profile floor so weak clients plan ≥ 1 step** (protected, C only).

**v1 → v2 ID mapping:** P2-1, P2-2 → S2; P2-3, P2-4 → S4; P2-5 → S3; P2-6 → V1, V3; P2-7 → V5; P2-8 → H1; P2-12, P2-13, P2-16 → S5; P2-17 → V2; P2-18 → H2.

### 10.1 S2 (M4b): `tests/test_m4_final.py` (after the finals; protected, C only)
1. `resolve_hp` returns (1.0, 0.5) for SAFE2 in X, H and S1 if rows are added; old assertions (KeyError for `("Q","COVER-clip")`) unchanged.
2. PP2 enabled from the arm. If a `pp2` key is used instead, it survives the flat round-trip, default False, strings parsed correctly (`bool("false")` is True).
3. In-process == `run_ref` for SAFE2 in X, H, L, Q (explicit hp), tiny profile, eval every round, T long enough for some `sg_diag` f < 1. Compare `pc`, steps, history, theta vs `rows[0]`; PP2 vs `rows[1]` (new helper; `conftest.py:41` returns `rows[0]` only); `sg_diag` vs `row["sg"]` **exactly** (rounded to 5 dp, `dc_arms.py:178`).
4. The same on the demo profile. 5. Flower == in-process for SAFE2 + PP2 (X, T=3).
6. If every reporter fails in round 0: `sg_diag[0] == (0, eta, 0.0, None, 1.0, None)`, `_tr_hist` empty, `pp.den` still grows (`fedlora_dc.py:188-189`).
7. M6 shares sum to 1 under SAFE2; never assert LM10 check (c) on capped rounds.
8. `validate_stream` passes; PP2 only on the `last4` rounds (`core.py:259`).

Implementation: `pp.update` every round right after `server_round`, in the same `no_grad`, including rounds with no reporters. Plain eval non-finite → skip PP2 and set `summary["pp2"] = FDC.failed(...)`. Plain finite but PP2 not → fail only the PP2 row. Emit `{"sg": sg_diag}` only if `arm.sg`.

### 10.5 Bookkeeping and memguard scope
- Log every dry run and test run in `WORKLOG.md`, newest first.
- **memguard exemption covers only** Compose runs and the driver on the Windows laptop (per-container caps; deviation logged in WORKLOG with the first run). C's Linux runs and WSL Lean builds still run under `tools/memguard.sh` (`agent.md:30`).
- No new derivations are planned. If one appears (e.g. a cost identity on a slide), label it [derived, Lean pending] until checked in Lean under `lean/Audit/`.

### 10.7 Known CI gaps
- The guard regex in `flower.yml` misses `cover_fl/deploy.py` and `flwr_app/**`, which SPEC §1.1 protects (fix in H1).
- Dashboard tests are not in CI.
- README test counts are stale (M1 22, M2 6, total 33; WORKLOG:818 says 43 for M1+M6).
- #15 and #17 merged without CI (R23).
- A has no test home: `code/fl/tests/**` is protected (H3 adds `code/fl/docker/tests/`).

### 11. Low and accepted risks

| # | Risk | Likelihood / impact | Mitigation | Owner |
|---|---|---|---|---|
| R8 | **No GPU for new recordings** | certain | Compose on CPU only; Kaggle after the finals | A |
| R13 | **Victim not planned in the kill window** | low now | Pinned `--victim 2`; hard-coded tables (OP9); driver refuses a victim not training in r3–r5 | A, C |
| R14 | **Live and replay show different methods** (rtr2-r0 replays are dev seeds) | certain under NO-GO | Tag "dev seeds, not evidence"; live-arm line | B |
| R17 | **Flower message size** (226 MB sketch) | low | Confirmed by OP1 | A |

### 12. Closed decisions

| # | Decision | Resolution | Who | By |
|---|---|---|---|---|
| D2 | **Victim** | Client 2 (dialog), kill after r2, restart at its first failed round (r3); r4 ✕ at once, ok at r5. Pinned `--victim 2` (auto may pick client 1). Never client 0. | — | closed (round 3) |
| D3 | **Shard mounts** | BE6 cut; disclose (OP8). C confirms the wording in the deck. | C | closed |
| D7 | **memguard for Compose** | Exemption for laptop Compose and the driver only (§10.5). | A | closed |
| D8 | **Does FedAvg-n need the init sketch?** | Yes (`fedlora_dc.py:143`). | — | closed |
| D11 | **Weak clients barely train in the demo profile** | Schedule-only seed switch to 416 (c2 trains in every round r3–r6), gated on operational criteria at Mon 08:30 (or the 09:15 COVER-clip run if 08:30 is non-finite); fallback s100; rule logged before any s416 run (§3). PS-R2 shown by the coverage panel, PS-R5 by FE9. Post-finals floor: P2-19. | C + A | closed |

### Changelog

#### Round 1 (Sun 13 Dec)
- v0 → v1: corrected dates and freezes; SPEC §1.1 protected list; M4 split into M4a (live, gated) and M4b (after the finals); per-arm hp (BE1); victim client 4 → client 2 (its "restart after r5" was superseded in rounds 2 and 3); OP1/OP3 rewrites; Phase 0 and Laptop column; BE5/BE6 cut; FE order; §10.1 corrections from reviewer 3; risks R18–R22; D11, D12, T0 added.

#### Round 2 (Sun 13 Dec)
- Header: v2; freeze tags `finals-freeze-2026-12-13` and `finals-demo-2026-12-14[-rN]`, branch `finals/2026-12`; Mon freeze covers `arm_hp.py`.
- D11 resolved: schedule-only seed switch to 416 with the scan, the 9 passing seeds and the WORKLOG-first rule; demo runs non-evidential; §3 shows seeds 100 and 416 side by side.
- §1.2 PS rows; §1.6 rubric; §1.3/§1.5 tightened; §2.4 Mermaid; §2.5 failure costs and pre-`run_start` hang; §2.6 whitelist column; §3 environment (C: falling; host torch without `flwr`).
- E0 = free C:; E0b; E2 with `swap=0` and update pauses; E5 stage override; E6 Wi-Fi off; E7 cold boot. BE1 as `arm_hp.py`; M4a Compose check = Mon 08:30 dry run; FE0, FE8 added; FE9 MVP; OP1 extensions with unchanged defaults; OP4, OP9, OP10 added.
- Driver spec: pinned victim, manual cues, key drain, `--auto-cue`, `--attach`, watchdog, UNPLANNED EXIT, start offset from S. (Kill after r3 / restart after r4: superseded in round 3.)
- §6 timeline rebuilt; §7.1 judges' script; §7.2–§7.6 (rung 2 on 8502, gates, checklist, runbook, Q&A); §9 milestones H/S/V with an ID map; §10.2 layered matrix and merge rule; §10.5–§10.7; R23, R24.

#### Round 3 (Sun 13 Dec)
- **Stage kill after r2** (was after r3): the roster refresh at round start (`flower_apps.py:106-128`, `:308-309`) runs before a restarted node is up, so the round after the first ✕ is ✕ again. Now: ✕ r3, instant ✕ r4, ok r5. This changes §2.4, §2.5, §3, the driver spec, §7.1 (kill ~0:50–1:00, ✕ ~1:30–2:10, rejoin ~2:00–2:40, 3:00 fallback line), §7.3, §7.5, §10.3, OP1, R4, D2 and START HERE. Start offset uses S + 2 × round time and kill time = max(0:50, 2:30 − K). Late-kill limits: s100 after r5, s416 after r8 (C confirms from OP9). R1's tentative limits (s100 r6, s416 r9) are superseded.
- Stage line corrected: client 2 is the **dialog** device (`fedlora.py:13`), not code.
- OP1: `--compose-file` (repeatable, stage override); `out` folder and `.gitignore`; `DASHBOARD_PORT=8599`; hp flags dropped ((e) uses `arm_hp.hp`); (b) and (c) described correctly; eval-every-1 scaling before OP2. Kill after 2, restart after 3.
- Image rule and R25 (stale image). E0b checks `.Created`, `_Roster` and `rtr`. E5 mounts server + client0–4, paths relative to `code/fl/docker`, stage folder `dashboard\stage\`, `_Roster` acceptance probe.
- START HERE block added. Appendix created (§1.6, §2.6 details, §8, §9, §10.1, §10.5, §10.7, low risks, closed decisions, Changelog). Round 1 changelog collapsed. §10.4 and §8.3 folded in.
- BE1 API (`HP`, `hp()` → `None` for FedAvg-n); `compose_server.py` lines corrected (`:124-125` delete, `:127` in loop `:123-128`, `:144` archive print).
- Driver: DONE vs DEAD, exit codes 0/2/3/130, `--timeout`, `--S`, `--slot-start`, `--no-kill`, no auto-open, events via `exec cat` with `docker cp` fallback, `msvcrt`.
- IDs: PS-R1..PS-R5; SA-G1..SA-G7; research seed block 410–429; research D7 ext; BE2/3/5/6 mapped.
- Seed gate is "08:30 or the 09:15 COVER-clip run"; G2 run 1 rule; seed rule "every round r3–r6"; WORKLOG template; s100 fallback has no-kill recordings only.
- Facts: 386 Lean main theorems; −0.267 resolved (LM12 B1p vs tuned FedAvg-n, Holm 1.9e-6); `Compose.base` l.45; C: 0.876 GB; Docker off at ~19:25; L/QX schedule note; memory caps.
- Ops: OP2 provisional/final; OP4 commands; USB redo after `-rN`; FE1 loop `store.js:77-90`; FE3 per planned client; FE7 no dashboard code; FE8 launcher only; FE9 source `lm12d_wd00.jsonl`; dev dashboard on 8502; E7 skips the warm-up; T-60 warm-up `--no-kill`; Mon 12:00 freeze adds `compose_server.py` and `dropout_check.py`; stage data exempt.
- Timeline from 19:30: OP1 live 21:15–22:00; E5/E6 run in the Laptop column; FE10 stretch; deck PDF moved to C; 23:15 C merges PRs; C clone/push, laptop fetch; L2 on C's machine only; D1/D5/D12 by 20:00.

### Final test by the senior researcher (Sun 13 Dec, ~20:00)
- Checked against the code: OP1 flags (`dropout_check.py:186-199`; `--victim`, `--compose-file` are new), `$P` splat, image paths (`Dockerfile.cpu:17,29,46`; no ENTRYPOINT, so the E0b probes run as written), `DASHBOARD_PORT` (`docker-compose.yml`, dashboard ports), `run.py:15-22` flags for C's preview, FE9 source file exists, roster refresh before each round (`flower_apps.py:106-128`, `:308-309`), (b)/(c) semantics (`dropout_check.py:258-288`), Lean count (`lean/STATUS.md:4`).
- Late-kill limits recomputed from the §3 schedules: s100 kill after r5 → ok r8; s416 kill after r8 → ok r11 (r9 would leave no hello-miss margin). Matches §5.3.
- Kill-time window aligned to the §5.3 formula (~0:50–1:15) in START HERE and §7.1.
- Not verifiable tonight: image `.Created` (Docker off), real K/S/round times (OP1, 23:00 dry run), C: writer (E0).

### Freeze change (Sun 13 Dec, 23:10, B)
- Dashboard code now freezes with the demo scripts at Mon 14 Dec 12:00 (tag `finals-demo-2026-12-14`), not Sun 23:30. Core and protected files still freeze Sun 23:30. D1 decided: (b), mean/weak/worst headline; no FE2.
