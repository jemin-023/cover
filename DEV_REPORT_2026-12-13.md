# COVER software: consolidated development report (13 Dec 2026, HEAD d67b8cb)

Five Opus agents (medium effort) wrote the source reports for this summary, one each for architecture, backend, frontend, features and MVP. They read the repo at HEAD and changed nothing: no edits, builds or training runs. This file merges their findings, settles the points where they disagreed (§8), and leads into `DEVELOPMENT_PLAN.md`. Status tags on results (preregistered PASS, exploratory, Lean-verified, derived with Lean pending) follow `agent.md`.

Owners: **A** = Surabhi (Flower, Docker, demo), **B** = Tarun (dashboard, results, cost), **C** = Jemin (protected files, tests, research, deck). Finals are Mon 15 Dec. The checklist sets code freeze for Sat 13 evening.

---

## 1. What the software is

COVER is federated LoRA fine-tuning of GPT-2 across 5 heterogeneous devices. Its parts:
- **Coverage allocator.** Weak devices run ⌊c·s+u⌋ full-depth steps, with c ≈ 0.70.
- **FFA-LoRA.** A is frozen and B is trained, so averaging B is exact.
- **Aggregation.** FedNova-uniform, per block.
- **Server.** Heavy-ball momentum on the server, plus report clipping.
- **Deployed variant.** SAFE2+PP2, which is COVER-rtr2-r0-clip plus polynomial iterate averaging.

The software has three layers. Each layer calls only the one below it.

| Layer | Files | Protected? |
|---|---|---|
| Frozen math (reference) | `code/lm/fedlora.py`, `dc_arms.py`, `fedlora_dc.py` | yes |
| Framework-free core | `code/fl/cover_fl/core.py` (611 lines: `RunConfig`, `prepare`, `client_sketch`, `client_fit`, `ServerLogic`, `simulate_inprocess`) | **no** |
| Transport / runtime | `flower_apps.py` (`_Roster`: dropout and rejoin), `deploy.py` (`EventSink`), `run.py`, `flwr_app/` shims, `events.py` (`cover-fl/v1` schema), `profiles.py` | yes |
| Comparison | `compare.py` | no |
| Deployment | `code/fl/docker/` (`Dockerfile.cpu/.cuda`, `docker-compose.yml`: server + client0..4 at CPU caps 2.0/1.5/1.0/0.75/0.5 + dashboard; `compose_server.py`; `dropout_check.py`) | no |
| Frontend | `code/fl/dashboard/` (stdlib `server.py` with SSE `/api/stream` and `/api/replays`, `stream.py`, plain JS `store.js`/`charts.js`/`app.js`, `replays/`, `recordings/`) | no |

There are three engine modes, and all of them run the same `ServerLogic`:
- **inprocess.** Must equal `fedlora_dc.run_ref` to within 1e-6.
- **flower.** A Ray simulation, run in a child process.
- **deployment.** A SuperLink plus 5 SuperNodes in Compose, writing live JSONL to the `events` volume.

## 2. Verified state at HEAD

**Built and merged:**
- M1 core, M2 Flower runtime, M3 failures and compare CLI.
- M5a/b/c: Docker images, Compose, Windows support.
- #16 demo profile, #15 dropout and rejoin (`_Roster`), #17 M6 influence ledger and cost fields.
- dashboard/v1 (808b0a8). Its 18 unittest cases and `test_store.mjs` pass.

**Stale items in FINALS_CHECKLIST and READMEs:**
- dashboard/v1 is already merged.
- `train_s` is already forwarded (`flower_apps.py:236, :324`).
- `docker/dashboard.py` is dead code.

**Missing:**
- **M4.** No `rtr2` or PP2 in `core.py`, and no `tests/test_m4_final.py`.
- **`demo.sh`.** It does not exist anywhere.
- **Own-shard mounts.**
- **Kill-and-rejoin recordings.**
- **Results index.**

**Not verified on current main:**
- A live `dropout_check.py` run. Rejoin has never been seen live.
- CI. GitHub Actions has refused jobs since 28 Nov because of billing, so #15 and #17 merged without CI or a live kill test.

**Environment on this laptop:**
- The Docker daemon is down.
- C: has 1.5 GB free and D: has 47 GB.
- WORKLOG 12-01 says `cover-fl:cpu` does not fit on C:.
- RAM is 23.7 GB. The WSL2 default (~11.8 GB) is marginal for 5 × ~1.5 GB clients plus a server at 2.9 GB.

**Measured:**
- Two arms on the demo profile, T=12, take **10.5 min** in Compose. A full run does not fit in a 3-minute slot.

## 3. Architecture findings

Target finals topology: Compose with the server, 5 SuperNodes and the dashboard, offline.
- **Live arm.** The M4 arm if it lands in time, otherwise COVER-clip.
- **Shards.** Each client mounts only its own shard, read-only (if time allows).
- **Events.** JSONL goes to the events volume, and the dashboard reads it at 127.0.0.1:8501.
- **Fallback.** The dashboard also serves replays and recordings.

| # | Gap | Evidence |
|---|---|---|
| G1 | M4 has no test or spec; SPEC §9 says "tests will be added by Jemin" | HANDOFF.md:118 |
| G2 | Final-arm hyperparameters raise a KeyError. `resolve_hp` knows only COVER-clip and FedNova-clip, and the deploy path (`eta_s=-1`) calls it | core.py:51-57, deploy.py:51-57 |
| G2b | Worlds **Q, QX and L** raise the same KeyError for COVER-clip and FedNova-clip outside the tests. The tests pass hp explicitly, which hides this | core.py:31-35, pyproject.toml:35-36 |
| G3 | PP2 has no place in RunConfig, events or pyproject. `core.end()` emits only the plain row, and `eval_marks`' `last4` is discarded | core.py:259, :549 |
| G4 | It is unverified whether the M6 ledger holds for `-rtr` arms. It should hold, because the trust-region factor is a single global scalar | core.py:448-466 |
| G5 | No data isolation. The image bakes in all 10 pools, and `prepare` builds every shard in every process. `make_world` uses one RNG across all clients, so shards must be pre-exported | Dockerfile.cpu:29-30, fedlora.py:83-110 |
| G6 | `demo.sh` is absent. Compose is not offline-pinned (no `HF_HUB_OFFLINE`) | — |
| G7 | The live run and the replays show different methods. The replays of rtr2-r0 come from **dev seeds** 140/148/159 | make_replay.py:27 |
| G8 | Deployment is not hardened: `--insecure`, no runtime SecAgg, centralised evaluation | — |
| G9 | `cfg_from_run_config` silently drops unknown keys, so `pp2=true` could be ignored without an error | deploy.py |

## 4. Backend findings and designs

**M4 (A implements, C writes the test and edits the protected files):**
- **Arm constant.**
  - Add `FINAL_ARM = "COVER-rtr2-r0-clip"`.
  - Do **not** add it to `BASELINE_ARMS`: that would re-parametrize the protected M1 tests.
- **Hyperparameters.**
  - Add `TUNED_HP[(w, FINAL_ARM)] = (1.0, 0.5)` for X, H and S1. Comment them as inherited from LM2 and used in LM9/LM10, not as tuned values.
- **Arm state.**
  - Keep one `DC.Arm` per `ServerLogic`, because the trust-region state lives on the Arm.
  - Raise `NotImplementedError` if `arm.needs_z`.
- **Config.**
  - Add `pp2: bool = False` to `RunConfig` and `from_flat`.
  - Add `pp2 = false` to `flwr_app/pyproject.toml` (protected, C).
- **PP2 in the server.**
  - In `__init__`: `self.pp = DC.PP2(theta, lr0)`.
  - Call `pp.update(theta, t, lr0, decay)` in **every** round, right after `server_round` and inside the same `no_grad`, including rounds with no reporters. This mirrors `fedlora_dc.py:188-189`.
  - Evaluate `pp.theta()` on the `last4` rounds.
- **Events.** All of these are optional, and the current validator accepts extra keys:
  - `round.eval_pp2`
  - `run_end.summary["pp2"]`
  - `{"sg": arm.sg_diag}`
  - `round.server_step`
- **Comparison.** `compare.py` gains `xent_pp2`.
- **Equivalence.** Clients are untouched, so in-process == Flower holds by construction.
- **Test plan (`test_m4_final.py`, owner C):**
  - `resolve_hp` returns the expected values.
  - `pp2` survives the flat round-trip.
  - In-process == `run_ref` for X, H, L and Q at tiny and demo, atol 1e-6, covering plain, PP2 and `sg_diag`.
  - Flower == in-process.
  - All reporters failing in round 0 leaves theta unchanged.
  - M6 shares sum to 1.
  - `validate_stream` passes.
- **Effort.** About 1.5–3 h for C plus 2–4 h for A.

**Own-shard mounts (A; no rebuild, bind mounts only):**
- **Export.** A new `docker/make_shards.py` writes `shards/{profile}_{world}_s{seed}/client{k}/train.npy` plus a `manifest.json` with sha256 hashes.
- **Load hook.** `core.prepare` reads `COVER_FL_SHARD_DIR`, asserts the manifest matches, and returns only shard k. When the variable is unset the result is bit-identical to today.
- **Compose.** Mount `/shard:ro` and put a `tmpfs` over `/workspace/code/lm/data`.
- **Server.** It still holds every test set and n_k. This is a declared shortcut (SPEC §4.3).
- **Effort.** 2–4 h.

**`demo.sh` (A):**
- **What it is.** `code/fl/docker/demo.sh` plus a `.ps1` twin (the laptop runs Windows), with a stdlib `demo_driver.py` that reuses `dropout_check.Compose`.
- **Preflight.** `docker info`, `docker image inspect cover-fl:cpu` (never build on stage), check the shards, set `HF_HUB_OFFLINE=1` and `TRANSFORMERS_OFFLINE=1`.
- **Run.**
  - `down -v` first (after copying archives out).
  - `up -d` with `COMPOSE_ARMS=FedAvg-n,<live arm>`.
  - Open :8501.
  - Kill the victim after round `--kill-after` (3) and start it again after `--restart-after` (5–6).
  - **Never** call `down` at the end, because it would tear down the dashboard.
- **Summary.** Print per-arm xent (plain and PP2), the rounds the victim failed, and its rejoin round. Copy the archives to `docker/out/<ts>/`.
- **Flags.** `--T`, `--quick`, `--replay`, `--victim`.
- **Effort.** 1.5–3 h.

**Cost accounting.**
- Do not change the protected `up_bytes` definition; it is locked by a test.
- Report wire-true numbers in the dashboard and on slides instead:

| What | Bytes |
|---|---|
| Upload per report (`rep`+`raw` = 2 × `up_bytes`), full depth | 2,949,120 B |
| Upload per report, top-2 weak client | 491,520 B |
| Downlink per planned client per round (`down_bytes` 1,474,560 + A 1,769,472) | 3,244,032 B |
| One-time init sketch, per client | 226,492,416 B |
| One-time init sketch, 5 clients | 1.13 GB |

- The sketch is sent for every arm.
- After finals: drop `raw` and send A only once. That halves upload and cuts downlink by about 55 %.

## 5. Frontend findings (dashboard)

**Current panels:**
- KPIs, layer coverage, loss vs round, per-device gain.
- Participation timeline, influence/pull, cost, devices, stability.
- A stall notice after 15 s.

**Bugs and gaps, by priority:**
1. **The pull definition is wrong for the claim.** `store.js:85-89` averages pull only over rounds where the device reported. As a result COVER's weak devices show pull 2.0–2.4 and are flagged in 100 % of Q/QX runs. The fix is to count absent rounds as s = 0, which matches `analyze_lm10.py:61-68`. Pull for d[2] becomes ≈ 0.286, and `test_store.mjs:12,:19` must be updated. Flag client 0 only, and label the 1.25 line "preregistered threshold (LM10 I2)".
2. **Gain is not the primary view, and it disagrees with the final KPI.** Gain uses the last eval; the KPI uses `summary.xent`, the mean of the last 4 evals. Make "gain vs untrained" the primary panel, with a "devices worse than untrained, n of 5" KPI computed from one source.
3. **Cost undercount.** Show both "app-counted" and "wire, est." columns, plus a separate sketch line. Fix `index.html:76`.
4. **Status is shown by colour only.** Add glyphs (ok ●, crashed ◐, absent ○, skipped –, failed ✕), an always-visible legend, and a "rejoined" badge.
5. **No arm or lr0 label on screen.** Live and recorded runs are COVER-clip vs FedAvg-n at the **untuned** lr0 0.2. Show the arm code, lr0, profile and engine, and add a caveat to the recordings.
6. **README is stale** (`train_s`, the pull definition). Remove dead `docker/dashboard.py` or mark it dead.
7. **The "reached every layer" KPI is noise in world X.** Replace it.
8. **Accessibility and projector.** Add focus styles, `aria-live` on the stall notice, and a `?big=1` font scale.

**Data caveats:**
- Recordings: X, seed 100, T=12. They contain **no failed or crashed rounds and no `train_s`**.
- Replays: dev seeds, "not evidence".
- On the stage recording, COVER-clip leaves news (+0.071) and code (+0.032) worse than untrained, while FedAvg-n leaves none worse. COVER's mean xent is still lower: 3.911 vs 3.983 (one seed, demo profile).

## 6. Feature inventory (condensed)

| Feature | Status | Priority |
|---|---|---|
| F1 5 heterogeneous nodes (steps 8/4/2/1/1, CPU caps) | BUILT | done |
| F2 Worlds X/H/S1/Q/QX/L via CLI/Compose | PARTIAL (KeyError Q/QX/L) | **P0** |
| F3 COVER allocator | BUILT | done |
| F4 Arms FedAvg-n / FedNova-clip / COVER-clip + compare | BUILT | done |
| F5 Deployed COVER (rtr2-r0 + PP2, M4) | MISSING | **P0, gated** |
| F6 Stronger baselines (FedProx, FedAdam, MIFA, trimmed mean, tuned FedAvg-n) | research only. LM12/LM13-A and P2 are preregistered PASS in X | P1 (slides) |
| F7 Scheduled dropout / partial work | BUILT | done |
| F8 Live kill/rejoin | BUILT, never verified on main | **P0** |
| F9 Influence ledger / no quiet dominance | core BUILT; dashboard pull wrong | **P0** |
| F10 Cost (bytes, time, FLOPs, RAM) | PARTIAL (undercount; FLOPs/RAM outside the stream) | P1 |
| F11 Convergence: perplexity, gain view, 3-seed figure | PARTIAL | **P0** (ppl, gain); P1 (figure) |
| F12 Own-shard isolation | MISSING | P0 if ≤ 2 h, otherwise disclose |
| F13 Privacy evidence (COVER-SA G1-G6 PASS, **G7 FAIL** MIA 0.795; sketch AUC 1.000 exploratory) | research | P1 (slide) |
| F14 Event stream + validator | BUILT | done |
| F15 Dashboard | BUILT v1 | done + fixes |
| F16 Recordings fallback (X, L, QX; kill/rejoin) | PARTIAL | **P0** |
| F17 One-command `demo.sh` | MISSING | **P0** |
| F18 Results index with provenance | MISSING | P1 |
| F19 TinyLlama (SCALE3, all primary rules PASS, medians) | research only | P1 (slide) |
| F20 GPU/CPU profiles | BUILT | done |
| F21 Honest-limits slide | docs only | **P0** (slide) |
| F22 COVER+NR gate (D8, preregistered PASS) | research only | P2 |

**Do not build before finals:**
- TinyLlama in `cover_fl`.
- Runtime SecAgg or DP.
- PW, AG, SC or NR as demo arms.
- New event fields that need protected changes beyond M4.
- Tuned FedAvg-n live.
- New GPU runs or claims.

## 7. MVP

**MVP definition, mapped to the PS:**

| PS requirement | What shows it |
|---|---|
| 5 nodes (3–5 required) | 5 SuperNodes |
| Different data splits | World X domain mixes |
| Different compute budgets | CPU caps + demo-profile steps |
| Shared model converges | CE falls from the base model over T=12 |
| Stretch: dropout | Live kill + rejoin |
| Stretch: smarter vs naive aggregation | COVER vs FedAvg-n, live + preregistered GPU tables on slides |

**Scope decision.** Ship **COVER-clip live** unless M4 is green by the 20:00 gate.
- Say on stage: "Live: core COVER aggregator at stage size. Our preregistered results use the final variant SAFE2+PP2 at full GPT-2 size."
- Show rtr2-r0 only as replays tagged "dev seeds, not evidence".
- Do not rush M4 past the gate.

**3-minute demo:**
- The operator starts `demo.sh` about 6 minutes before the slot.
- 0:00–0:30: nodes panel.
- 0:30–1:15: CE falling.
- 1:15–1:45: kill (failed, no stall).
- 1:45–2:15: rejoin (10–20 s GPT-2 reload).
- 2:15–2:45: influence. FedAvg-n pull of client 0 is 3.01; COVER caps it at 0.55. LM10 is preregistered PASS (ρ₀ 0.29–0.35 vs ~2.9).
- 2:45–3:00: slide. LM12 −0.267 nats X 20/20 (PASS), SCALE3 PASS.

**Fallback ladder (switch within 15 s):**
1. Live `demo.sh`.
2. The kill/rejoin recording via `server.py --events … --replays code/fl/dashboard/recordings`.
3. GPT-2 replays.
4. Static figure plus a screen video.

**Go/no-go, Sun 14 18:00:**

| Gate | Condition |
|---|---|
| G0 | The image loads offline |
| G1 | `dropout_check --profile demo` passes (a)–(f) |
| G2 | 3 offline dry runs with kill+rejoin, each < 7 min, no manual fixes |
| G3 | 0 console errors, and the baseline is visible |
| G4 | The non-presenter has rehearsed the fallback switch |

**MVP v2 (after finals):**
- M4 live, so the live arm equals the evidence arm.
- Own shards.
- A strong-node kill under SAFE2+PP2.
- Full-profile recordings: X/L/QX × 2 arms × 3 seeds.
- `train_s` checked end to end.
- SecAgg design.
- COVER+PW, if its d1 preregistered test passes.

## 8. Conflicts between agents and how they are resolved

1. **Fixing the Q/QX/L KeyError.** Features proposed adding `TUNED_HP` rows. Backend found that `test_resolve_hp` asserts a KeyError for `("Q","COVER-clip")`, so new rows would break a protected test. **Resolution:** pass `eta_s`/`beta` explicitly from `compose_server.py` and `demo.sh` (non-protected) for Q/QX/L. C decides any `TUNED_HP` change together with the test.
2. **Which client to kill.** MVP said client3, because `dropout_check.py:33` hard-codes it and the recorded kill used it. Backend pointed out that the research evidence covers client 0 or client 4 (WORKLOG:278). **Resolution:**
   - Add a `--victim` flag.
   - With COVER-clip live, kill a weak node: **client 4**, falling back to client 3 if the flag isn't ready.
   - Never kill client 0 under COVER-clip.
   - Kill client 0 only if M4 lands and has passed a dry run.
3. **Own-shard mounts in the finals scope.** MVP said defer. Features said P0 if it takes ≤ 2 h. Architecture said cut it first. **Resolution:** it is the first item to cut. Build it only if M4, `demo.sh` and the dropout check are green by 21:00. Otherwise say plainly that every image carries all shards and that only LoRA updates cross the wire.
4. **Round timeout.** The reports differed on the Compose default (20 s vs 120 s). `docker-compose.yml:9` confirms **20 s** (`${COVER_FL_ROUND_TIMEOUT:-20}`). **Resolution:** after the dry run, set `COVER_FL_ROUND_TIMEOUT` (around 40 s) so the 0.5-CPU client4 isn't marked failed by mistake.
5. **Gain as the primary view.** It is honest, but on the stage seed it shows two COVER devices worse than untrained. **This is a team decision for tonight:** either make it primary and prepare the explanation (COVER moves loss toward weak domains; one seed, demo profile), or keep mean/weak/worst as the headline and show gain second.

## 9. Top risks

1. **Docker image and disk (the largest risk).** C: is full and the daemon is down, so the image may not exist. Mitigation: move Docker's disk image to D:, set `.wslconfig` memory ≥ 14 GB (a system setting, which needs the user's consent), build once tonight with internet, `docker save` to D: and two USBs, and use bind mounts afterwards.
2. **M4 slips.** The stage then runs the fragile arm. Mitigation: the 20:00 gate, a weak victim, seed 100.
3. **Rejoin has never run live, and there is no CI.** Mitigation: G1 tonight.
4. **The run is longer than the slot (10.5 min).** Mitigation: start at T−6, run COVER live, replay FedAvg-n.
5. **Overclaiming isolation and privacy.** Every image holds every shard, the server sees reports, the sketch AUC is 1.000, and G7 MIA is 0.795. Disclose these first.
6. **Strawman challenge.** Live FedAvg-n is untuned (lr0 0.2). Cite tuned LM12/LM13-A.
7. **The cost slide understates by 2×.** Use the wire-true numbers.
8. **No GPU for new recordings.** Recordings come from Compose on CPU only.

Source agent reports (raw): `C:\Users\TARUN\AppData\Local\Temp\claude\s\184394884445\scratchpad\reports\{architecture,backend,frontend,features,mvp}.md`.
