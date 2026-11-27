# Structure audit — 2026-11-27 (read-only; no existing file changed)

Scope: README, HANDOFF, TODOS, NEXT_STEPS, agent.md, ARCHITECTURE, code/README, code/fl/SPEC, plus a skim of the tree.
Aims: (1) find where things are falling apart, (2) stabilise the layout, (3) later turn it into a framework.
Frozen anchor checked: `code/lm/fedlora.py` md5 = e5e4be071253ae2d732dcbc2b375e8f0 (OK, matches the CI check).

## 0. Five findings that matter most for the demo (15–18 Dec)
1. **The headline docs contradict the latest preregistered result.** README:34–37 says "COVER on GPT-2 is confirmed
   (X −0.145)". LM7 (`code/results/lm/lm7_analysis.txt`, 20 fresh seeds) shows plain COVER-clip − FedNova-clip at X **+0.0525**
   and H **+0.2197**, because COVER-clip at (1.0, 0.5) diverged on some fp16 Kaggle seeds (WORKLOG top). README, HANDOFF §1 and
   ARCHITECTURE do not mention this. The medians still favour COVER, but the stability risk is new and not in the docs.
2. **The Flower core is not on `main`.** `code/fl/cover_fl/core.py` on main has 21 `NotImplementedError("M1")` stubs. The M1
   implementation is only on `origin/flower/m1-core` (1bf438a). So the demo path cannot run on main today.
3. **Each algorithm exists 3–5 times** (see §3). The DQ weights alone have 5 copies (`swarm/dq/dqsim.py:56`,
   `swarm/strategic/ssim.py:51`, `code/kill/dfc_smallnet.py:77`, `code/kill/dfc_jax.py:336`, `code/lm/dc_arms.py:98,107`).
   The run schedule (RNG draws) is copied 3 times: `fedlora.run`, `fedlora_dc.run_ref`, and `core.ServerLogic` on the m1 branch.
4. **`lean/Audit/Privacy.lean` (26 theorems) is not part of the build.** It is not imported in `lean/Audit.lean`, has no
   `#print axioms` in `Axioms.lean` and no row in `lean/STATUS.md`. That breaks agent.md, yet README presents it as Lean-verified.
5. **The seed registry is stale and lives in the wrong place.** HANDOFF §3 says "GPT-2: next confirmatory set 110+". But LM6
   used 110–121 (`prereg_lm6.md:32`) and LM7 used 130–149. The small-net blocks 300–359 appear only in a session note
   (HANDOFF:23). agent.md says the seeds are listed in NEXT_STEPS, but they are not there.

## 1. Inventory by layer

| Layer | Live | Dead / superseded | Duplicated | Referenced but missing |
|---|---|---|---|---|
| Theory `02_math/` (13 docs) | 07 coverage floor, 08 T1 + EB-DFC, 09 drift memory, 10 DQ, 11 async, 12 strategic, 13 privacy | 03 CHORUS (negative result), 04 guarantees (CHORUS-era), 05 open problems (partly answered) | 08 §5 and 09 each describe DC; `03_design/algorithm_spec.md` describes it again | 12 and 13 still carry "[derived, Lean pending]" labels |
| Lean `lean/Audit/` (17 files, 190 `#print axioms`) | Algebra1, Misc (07, T1), DriftMemory, DataQuantity, Async, Strategic | Chorus, Chorus2 (theory of a dead method; keep as an archive) | Fixes1–3 patch earlier files: split by doc item, not by history | `Privacy.lean` not imported, not in Axioms, no STATUS row |
| Simulators M0 `swarm/` | conductor2/qsim (the base), bayes/bsim, optim/osim, robust/rexp, dq/dqsim, async/asim, strategic/ssim, privacy/psim | conductor2/t0–t10 + `*.out` (one-off exploration); `swarm/prereg/` and `swarm/priorart/` are empty | A chain of `sys.path.insert` imports: qsim → bsim → osim → rexp → dqsim → ssim/psim. Each layer re-wraps COVER/DC | `swarm/privacy/REPORT.md` (HANDOFF:36 says to fill it) |
| Small net `code/`, `code/kill/` | smallnet.py, harness.py, kill/dfc_smallnet.py, async_smallnet.py, strategic_smallnet.py, rules_dq140.py, analyze_sn80 | chorus.py, toy_sim.py, plan_check.py, adam_check.py, server_adam/mom.py, k6–k13, wp2/wp3, confirm_c1–c3 (Oct, CHORUS / Round-1 era) | dfc_jax.py is a second DC + DQ implementation (JAX), and test_dfc_jax.py tests only that one | code/README lists none of the live files (dfc_smallnet, async, strategic, dq) |
| GPT-2 harness `code/lm/` | fedlora.py (frozen), fedlora_dc.py (run_ref, local_ref), dc_arms.py (Arm, DCState, server_round, PP2), check_dqcap.py | fedlora_fast.py was deleted on 2026-11-27, but README:39 and TODOS §1 still cite it. curvature.py and separability.py are exploratory | `run_ref` copies the `fedlora.run` loop; `local_ref` copies `Fed.local` (+ z/s2); `server_round` re-states the FedNova/heavy-ball lines of `fedlora.run:312–330` "verbatim" | — |
| Flower `code/fl/` | SPEC, profiles, events (dashboard contract), flower_apps, run, tests M1–M3, CI `flower.yml` | — | m1 `core.py` hard-codes a `TUNED_HP` table copied from lm2t; `fedlora_dc` reads it via `FL.pick(tag)` | `core.py` bodies (on a branch only), `compare.py` (M3), `code/fl/README.md`, M4 (DC/PP2) |
| Analysis | analyze_lm7, analyze_lm6, analyze_lm345, analyze_dcpilot, analyze_dq2, kill/analyze_*, swarm/*/analyze.py, rules*.py | analyze_lm.py, analyze_lm2.py (LM1/LM2, closed) | Wilcoxon / Holm / paired / describe re-written in each file (≥ 8 copies) | — |
| Run scripts | run_dq2_laptop*.sh, run_lm7diag_laptop.sh (untracked), kaggle_lm7a/b, kaggle_priv | 11 Oct-era scripts: run_lm1*.sh, laptop_lm2*.sh, kaggle_{b,s1,lm2,lm2b}.sh, pinggy_renew.sh; run_queue_d1_24h.sh, run_dcpilot_d1.sh (d1 offline) | 6 Kaggle kernel dirs with near-identical `kernel.py` (lm7a vs lm7b differ in 4 lines) | — |
| Results | code/results/lm (206 files, tag-named jsonl), code/results/{dfc,dq,async,strategic}, swarm/*/out | theta_lm1e_* .npz (ignored, still on disk) | Analyses written next to raw rows; the same tag is split across nodes (`_wka`, `_wkb`, `_wL0`, `_wd0`) | No index that maps a tag to its prereg, seeds, code commit, device or precision |

## 2. What is falling apart

| # | Problem | Evidence | Risk |
|---|---|---|---|
| F1 | Stale docs vs current results | README:34–39 ("confirmed", "fedlora_fast passed"); README:67 "Not yet done: Flower"; HANDOFF header "written 2026-11-23" with §4.1 "build the batched engine" (removed); TODOS §1 is the removed engine; NEXT_STEPS:59 (item 6) says "implement COVER+DC in `code/lm/fedlora.py`" (frozen!); ARCHITECTURE:228,238 say "Flower not yet in the repo, `code/flower/`"; code/README title "CPU-only, numpy-only" while it documents lm/ | High: the midway report (1 Dec) and the deck read these |
| F2 | HANDOFF is an append log, not a state file | 5 stacked "000/00" blocks, some contradicting (HANDOFF:74 vs 26–29 on the engine) | Medium |
| F3 | Dead scripts | 11 Oct-era `code/lm/*.sh`; Oct `code/*.py` CHORUS tools; `swarm/conductor2/t*.py`; empty `swarm/prereg/`, `swarm/priorart/` | Low; mainly noise |
| F4 | Server logic that can drift | FedNova + clip + heavy ball in `fedlora.run:312–330` and `dc_arms.server_round:266–311`; schedule in `fedlora.run:285–290`, `fedlora_dc.run_ref`, m1 `core.py:246–252`; DC in bsim, dfc_smallnet, dfc_jax, dc_arms | High: only `check_dqcap.py` + the M1 tests guard bit-equality, and only for GPT-2 baselines |
| F5 | Hard-coded paths and hosts | `~/iitb`, `ssh d1`, `/kaggle/` in 18 files (all 6 kaggle_*/kernel.py, run_queue*.sh, pinggy_renew.sh, run_conf140.sh, swarm/dq/run_conf7400.sh) | Medium: d1 has been unreachable since 2026-11-27 |
| F6 | No single entry point | No pyproject, Makefile or CLI. Three venvs (`.venv-lm`, `swarm/venv`, `code/fl` requirements). Every layer uses `sys.path.insert` (`profiles.py`, kill/*, swarm/*) | High for "framework" |
| F7 | Results scattered across tags | ~40 tag prefixes in code/results/lm; node suffixes; manual renames (HANDOFF:12 "rename lm7_wk00 → lm7_wkb00"); analysis globs `dcp_w*.jsonl`, which double-counts if a node is re-fetched (HANDOFF:33) | High: silent duplicate rows in a confirmatory analysis |
| F8 | Analysis scripts re-code the rules | Wilcoxon is exact in analyze_lm7:29 but not in analyze_lm345:75 / lm6:49; the CI quantile was hard-coded until today; analyze_dq2 keyed by (arm, seed) without the world (WORKLOG bug fix today) | High: two bugs already found in one day |
| F9 | Tests do not cover the research code | CI runs only `code/fl/tests`. There are no tests for dc_arms DCState/PP2, dfc_smallnet, the swarm sims or the analysis rules. `swarm/*/selftest.py` and `check_dqcap.py` are run by hand | Medium |
| F10 | Seed registry is inconsistent | See finding 5. LM7 rows also mix fp16 (Kaggle T4) and bf16 (laptop), and precision is the leading suspect for the divergences | High for the next prereg |
| F11 | Untracked `lm_queue_done_laptop/` | 35 empty `.ok` markers (lm4_H_85–99, lm4_S1_80–99) from `run_queue_laptop.sh:3`, dated 2026-11-23; state of a finished queue | Low: delete it or add it to .gitignore (`*_queue_done*/`) |
| F12 | Other uncommitted work | Modified `02_math/13`, `swarm/privacy/*`; untracked `swarm/privacy/out/*`, `prereg_lm7_draft.md` (superseded by prereg_lm7.md), lm7x/lm7diag logs | Medium: privacy numerics could be lost |
| F13 | Lean wiring gap | finding 4; Fixes1–3 hide which file proves which doc item (STATUS is the only map) | Medium |

## 3. Single source of truth (owner per algorithm)

Rule: GPT-2 behaviour is defined by `fedlora.py` (frozen) plus `dc_arms.py`. Everything else imports it or is marked as
a *model* of it (M0 and the small net are separate numerical models, so a copy there is acceptable only if it is tested
against the same spec vectors).

| Algorithm | Today (copies) | Owner now (stabilise) | Owner later (framework) |
|---|---|---|---|
| COVER allocation `⌊c·s+u⌋`, lowest layer | `fedlora.alloc:267`; qsim.rule_cover; bsim alloc:327; harness/smallnet; core imports `FL.alloc` ✔ | `fedlora.alloc` | `cover/core/allocation.py` (pure; wraps the alloc formula, golden-tested against `fedlora.alloc`) |
| Report clipping (κ·median) | `fedlora.clip_reports:259`; ssim.centred_clip:73 and psim.l2clip:66 are *different* rules | `fedlora.clip_reports` | `cover/core/robust.py` (`median_clip`; centred/L2 clip as named variants) |
| FedNova normalisation `y = −Δ/(lr·steps)`, π-weighted mean over reporters | `Fed.local`, `local_ref`, `fedlora.run`, `server_round`, smallnet | `dc_arms.server_round` (already verbatim) | `cover/core/aggregate.py` |
| Heavy-ball server step | `fedlora.run:330`, `server_round:289,305`, smallnet.e6b, qsim | `dc_arms.server_round` | `cover/core/server_opt.py` (`HeavyBall(eta_s, beta)`) |
| DC memory (EB-DFC + Kalman k) | bsim.make_bdfc:166, dfc_smallnet, dfc_jax, `dc_arms.DCState` | `dc_arms.DCState` (GPT-2); `dfc_smallnet` is the spec for the small net | `cover/core/dc.py` (framework-free numpy/torch; `DCState.update(reports, z, s2)`) |
| DQ weights + cap 2π + server ŝ² | dqsim:56, ssim:51, dfc_smallnet:77, dfc_jax:336, `dc_arms.dq_weights(_cap)`, `server_s2` | `dc_arms` | `cover/core/dq.py` + `defences.py` |
| PP2 deployment average | `dc_arms.PP2:314`; osim (M0) | `dc_arms.PP2` | `cover/deploy/pp2.py` |
| Run schedule (presence, drop, frac, U, departures) | `fedlora.run:285`, `run_ref`, m1 `core.py:246` | `fedlora_dc` (add a `schedule(seed,T)` helper there; never inside fedlora.py) | `cover/worlds/schedule.py` |
| Tuned (η_s, β) | `FL.pick("lm2t")` from jsonl; m1 `core.TUNED_HP` literal table | the jsonl via `FL.pick`; core keeps its table only with a test that it equals `pick` | `configs/hp/*.yaml`, generated once from the tuning rows |

Hard constraints: never edit `code/lm/fedlora.py` (CI md5 check). `code/fl` must import from `fedlora`/`dc_arms`/
`fedlora_dc`, never copy formulas (SPEC §1.2). New shared code may *wrap* the frozen functions, and must not change
their RNG order.

## 4. Target structure

### 4a. Stabilise (now → 1 Dec; no code moves, nothing preregistered breaks)
```
README.md            one screen: what COVER is, current status table (generated from results/INDEX), how to run the demo
STATE.md             replaces HANDOFF's stacked blocks: running / next / owners; history goes to WORKLOG
SEEDS.md             single seed registry (all layers), referenced by agent.md and every prereg
results/INDEX.csv    tag, layer, prereg file, seeds, code commit, md5 of fedlora.py, device, precision, files, analysis, verdict
archive/             git mv of the dead code (CHORUS tools, Oct scripts, conductor2/t*), with a README saying why
code/, swarm/, lean/ unchanged paths (prereg docs cite them)
```

### 4b. Framework (after finals; new package next to the frozen research code)
```
cover/                         pip-installable (pyproject.toml), no sys.path hacks
  core/        allocation.py aggregate.py server_opt.py robust.py dc.py dq.py defences.py   (pure, framework-free)
  strategy/    flower.py   -> COVERStrategy(fl.server.strategy.Strategy) built on core/
  server/      loop.py     -> CoverServer: configure(round) / aggregate(reports) for a plain PyTorch loop
  client/      lora.py     -> FFA-LoRA adapter injection by module-name pattern (GPT-2, Llama/Qwen), local_train()
  deploy/      pp2.py      -> PP2 averager
  worlds/      schedule.py profiles.py worlds.py (X, H, S1, Q, QX, L)
  metrics/     events.py (the dashboard contract, moved from code/fl) eval.py stats.py (Wilcoxon/Holm/CI once)
  registry/    runs.py     -> append-only run store + INDEX
configs/       worlds/*.yaml arms/*.yaml hp/*.yaml experiments/lm7.yaml
research/      code/lm (frozen), code/kill, swarm, 02_math, lean   (moved only after the paper is out)
results/       raw/<tag>/<node>.jsonl  analysis/<tag>.txt  INDEX.csv
apps/demo/     Flower run + Tarun's dashboard
```
Public API a user would call:
```python
from cover import CoverConfig, COVERStrategy, CoverServer, attach_ffa_lora
cfg = CoverConfig.from_yaml("configs/arms/cover_clip.yaml")      # arm, clip, eta_s, beta, dc, dq, pp2
strategy = COVERStrategy(cfg, model_blocks=...)                     # Flower
srv = CoverServer(cfg, blocks); plan = srv.configure(t, devices)   # plain PyTorch: plan[k] = (steps, lowest_layer)
srv.aggregate({k: report_k}); theta = srv.deploy()                  # report_k = {"y": per-block, "steps": n, "z": .., "s2": ..}
```
CLI: one `cover run configs/experiments/<x>.yaml --node <name>` replaces the 20 `code/lm/*.sh` and 6 kernel dirs (the
Kaggle kernel becomes a 10-line shim that calls the CLI with a config path).

### 4c. Migration order

| Step | What | Risk | Guard |
|---|---|---|---|
| 1 | Docs: fix F1 (README/TODOS/NEXT_STEPS/ARCHITECTURE/code README), write STATE.md and SEEDS.md | none | review the diff |
| 2 | Wire `Privacy.lean` into Audit.lean, Axioms and STATUS; build | low | `lake build Audit` |
| 3 | Merge the M1 core into main (after tests are green); delete stale branches `ci-probe`, `ccr-*` | low–med | CI flower-tests |
| 4 | `results/INDEX.csv` backfilled by a script; analyses read the INDEX instead of globs | low | re-run every analyze_*.py; outputs byte-identical |
| 5 | `cover/metrics/stats.py` (one Wilcoxon/Holm/CI); analysis scripts import it; keep each prereg's test variant explicit (exact vs approx) | med (rule drift) | old vs new outputs identical per prereg |
| 6 | `git mv` dead code to `archive/`; gitignore queue markers | low | grep for references first |
| 7 | Golden tests: fixed seed → `fedlora.run`, `run_ref`, `core.simulate_inprocess` give identical θ; DCState/PP2/DQ spec vectors shared by dc_arms, dfc_smallnet, dqsim | low | add to CI |
| 8 | `cover/core/*` wrapping frozen functions; core.py imports `cover.core`, which delegates to fedlora/dc_arms | med | the golden tests from step 7 |
| 9 | Configs + `cover run` CLI; Kaggle shim | med | reproduce one LM7 seed bit-for-bit |
| 10 | Swarm sims import `cover.core` (M0 versions as a backend) instead of the sys.path chain | high (M0 numbers shift) | only after the paper; re-run selftests |

## 5. Top 10 actions (ranked by value/effort)

| # | Action | Value | Effort |
|---|---|---|---|
| 1 | Correct README/HANDOFF/ARCHITECTURE status with the LM7 result (X/H divergence, medians) before the 1 Dec report | very high | 1 h |
| 2 | Merge `flower/m1-core` once green; get `simulate_inprocess` + one Flower run on main = demo baseline | very high | 2–4 h review |
| 3 | Single `SEEDS.md` (LM6 110–121, LM7 130–149, small net 300–359, M0 blocks); agent.md and preregs point to it | high | 30 min |
| 4 | Wire `Privacy.lean` into the build/Axioms/STATUS (or relabel doc 13 claims as Lean pending) | high (agent.md rule) | 30–60 min |
| 5 | Diagnose the COVER-clip divergence (fp16 vs bf16; run already planned) and add a divergence guard to the demo config | high | 2–4 h GPU |
| 6 | `results/INDEX.csv` with device/precision/commit columns; stop glob-based analysis | high | 3 h |
| 7 | Shared `stats.py` + one golden-output test per analyze script | high | 3–4 h |
| 8 | Collapse HANDOFF into STATE.md; move the session blocks to WORKLOG; delete TODOS §1 | medium | 1 h |
| 9 | Archive the dead code (11 Oct scripts, CHORUS tools, conductor2/t*, empty dirs, `lm_queue_done_laptop/`); commit or stash the privacy WIP | medium | 1 h |
| 10 | Golden equality tests (fedlora.run ≡ run_ref ≡ core) + DC/DQ/PP2 spec vectors in CI → prerequisite for `cover/` | high (framework) | 1 day |

After finals: steps 8–10 of §4c (package, configs/CLI, swarm on `cover.core`), about 3–5 days.
