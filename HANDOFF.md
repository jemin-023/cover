# HANDOFF — start here (written 2026-11-23, end of session; overwrite at the end of each session)

The binding rules are in `agent.md`: every derivation is Lean-verified before it is called proved; memguard; WORKLOG;
fresh seeds; COVER framing. The results log is `WORKLOG.md` (newest first), the long-range work list is `NEXT_STEPS.md`,
the short to-do list is `TODOS.md`. Deadline: venue / hackathon 2026-12-15.

## 000000000000. UPDATE 2026-12-11 (read first): D1/D2/D3 research pass done, all pushed; d1 GPT-2 queue launched (see section below if present)
Three Opus-medium agents ran the research pipeline (repo knowledge -> Haiku web research -> ideas ranked -> Lean -> small-net prereg on d1, stop before GPT-2). Outputs under `research/d1|d2|d3/2026-12-11_*/` (start with `COVER_SC.md`, `COVER_PW.md`/`IDEAS.md`, `COVER_AG.md`/`COVER_CERT.md`). Lean: 404 theorems, standard axioms only (`lean/Audit/D1Bounce.lean`, `D2PartialWork.lean`, `D3Guard.lean`, `D3Cert.lean`; `lean/axioms_2026-12-11*.log`). No GPT-2 prereg was written by those agents because each missed a small-net rule.
| Dir | Idea | Lean | Small net (d1, fresh seeds) | Verdict |
|---|---|---|---|---|
| D1 stability | COVER+SC bounce-back step control | 11 thms | 2/4 rules failed (blow-ups 11 vs 19 SAFE2; PP2 not improved); seeds 3000-3139 | stop; SAFE2+PP2 stays deployed |
| D2 dropout/churn | COVER+PW (divide report by planned steps, not finished steps) | 11 thms | H2-H4 pass, H1 churn blow-ups 23 vs 40 (need <=20); seeds 4000-4139 | promising; GPT-2 test queued on d1 |
| D3 influence | COVER+AG anti-consensus guard; runner-up certificate "max pull per device" | 15 + 3 thms | H2-H4 pass, H1 IPM ratio 0.566 vs 0.5; seeds 5000-5139 | opt-in guard, no GPT-2 claim; certificate is open-loop only |
- Open items: B's citation Sendros et al. arXiv 2611.16065 was not found by search; verify before any slide. D3: in world REV a weak client flipping sign / pushing a fixed direction blows SAFE2 up in 40/40 runs with or without AG (disclose).
- Rules for agents (user, 2026-12-11): research agents do not WebSearch themselves, a Haiku subagent does all web work; run directions one at a time; push only when the user says.
- Seeds: next fresh GPT-2/TinyLlama seed 281 (SCALE3 uses 271-280). Dropout GPT-2 block 604-649 is the D2 PW test block. Small-net blocks 3000-3999 (D1), 4000-4999 (D2), 5000-5999 (D3).
- d1: back online 11 Dec (RTX A400 4 GB, 87 % disk). Details of what was queued, how to fetch and how to cancel: section "D1 GPT-2 queue" in this file once the launching agent has written it, else WORKLOG top entry.

## D1 GPT-2 queue (launched 2026-12-11 03:46 IST)
Systemd user service `iitb-d1queue.service` on d1 (enabled, linger on: starts at boot and resumes after a power cut; no laptop
or ssh needed). Code `code/lm/d1queue/` (`queue.sh`, `jobs.py`, `qrun.py`, unit file); commit bafebb2 froze everything before
the first run. One job = one seed (all arms x scenarios of the seed), seed-major, so a stop leaves complete paired seeds.
Each job runs under `tools/memguard.sh -m 12G` with a timeout; rows are fsynced after every run; a crashed job is logged and
retried once at the end; restart resumes from the rows (resume tested: killed mid-job, restarted, no duplicate rows).
| # | Item | Seeds | Runs | Est. hours (cumulative) | Status of the claim |
|---|---|---|---|---|---|
| 1 | LM12-E bf16 device check (`prereg_lm12.md` + 2026-12-11 amendment) | 238-240 | 6 | ~1 (1) | descriptive, preregistered |
| 2 | COVER+PW on GPT-2, block A (`research/d2/2026-12-11_dropout/prereg_pw_gpt2.md`), X~CH + X, SAFE2 vs SAFE2~pw | 604-623 | 80 | ~12.5 (13.5) | **preregistered** H1-H4; verdict only if all 20 seeds done |
| 3 | COVER+AG attack probe (`research/d3/2026-12-11_influence/prereg_ag_gpt2.md`), X / X~ipm / X~flip, client 4 attacks | 281-284 | 24 | ~4 (17.5) | **exploratory** (E1-E3 MET/NOT MET) |
| 4 | Filler: COVER+PW block B (same prereg) | 624-649 | 104 | ~16.5 (34) | descriptive, pooled with A |
Timing from the d1 smoke (T = 5): ~9 s/round, 12.7 s/eval; X run ~680 s, CH ~450 s at T = 40 (estimate, check `secs_job` in rows).
If stopped in the morning (~8 h), expect LM12-E done and ~7 PW seeds (exploratory only). G1/G2: no frozen confirmatory prereg exists, not queued.
- **Results/logs:** d1 `~/iitb/code/results/lm/d1queue_2026-12-11/` (`lm12e_wD0.jsonl`, `pwg_wD.jsonl`, `agg_wD.jsonl`, `queue.log`, `gpu.log`, `logs/<job>.log`, `failures.json`).
- **Progress:** `ssh d1 'tail -5 ~/iitb/code/results/lm/d1queue_2026-12-11/queue.log; ~/iitb/.venv-lm/bin/python ~/iitb/code/lm/d1queue/jobs.py status | tail -1'`
- **Fetch (into a NEW empty dir):** `D=~/scratch_lm/d1q_$(date +%m%d_%H%M) && mkdir -p $D && ssh d1 'cd ~/iitb/code/results/lm && tar czf - d1queue_2026-12-11' | tar xzf - -C $D`
- **Analysis:** `python -I code/lm/analyze_pw_gpt2.py $D/d1queue_2026-12-11`; `python -I code/lm/analyze_ag_gpt2.py $D/d1queue_2026-12-11`;
  LM12-E: `cp $D/d1queue_2026-12-11/lm12e_wD0.jsonl code/results/lm/lm12/ && .venv-lm/bin/python code/lm/analyze_lm12.py`.
- **Cancel:** clean, between jobs: `ssh d1 'touch ~/iitb/queue_d1/STOP'`; at once (kills the running job, its partial seed
  is redone on resume): `ssh d1 'systemctl --user stop iitb-d1queue'`; so it does not come back at boot:
  `ssh d1 'systemctl --user disable iitb-d1queue'`. Resume: `rm ~/iitb/queue_d1/STOP; systemctl --user start iitb-d1queue`.
- **What results mean:** PW block A ALL PASS = preregistered GPT-2 result for COVER+PW (churn stabiliser at no deployed cost);
  H1 fail = PW stays opt-in, churn disclosed. AG = exploratory only (guard off in round 0 on GPT-2, a stated deviation).
  `fedlora_dropout.py` md5 changed (DR1 56d631be -> 895ec0fb) by adding `~pw` + fsync; `check --run` on d1 re-verified the DR1
  paths bitwise (ALL OK, incl. `~pw` == SAFE2 at full participation). Note: the A400 ran at 80 C in the smoke test.

## 00000000000. UPDATE 2026-11-30 ~21:45 IST (read first): LM10 PASSED; LM9 + TinyLlama SCALE2 queued (d1 allowed again 22:10: jeminm quota ~4 h left)
Fetched 30 Nov: LM10 both legs (ALL PRIMARY PASS, `code/results/lm/lm10_analysis.txt`), LM9 S1 (d1, complete), LM9 X 8/20 seeds (kernel
cancelled), LM9 L/Q 0 rows (died: missing data), TinyLlama scale check (2 dev seeds). WORKLOG 2026-11-30. Fetch into a NEW empty dir.
| Run | Where | Fetch |
|---|---|---|
| LM9 X rest, H, L, Q (288 runs, ~520 s/run => X ~7 h, +H ~12 h, +L ~12 h, +Q ~12 h) | d1 tmux `lm9rest`, `code/lm/run_lm9_rest_d1.sh`, log `code/results/lm/lm9_rest_d1.log` (jeminm kernels DELETED: quota ~4 h left) | `ssh d1 'cd ~/iitb && tar czf - code/results/lm/lm9_wd0.jsonl code/results/lm/lm9_rest_d1.log' \| tar xzf -` |
| SCALE2 TinyLlama (18 runs, ~9.5 h; prereg_scale2.md) | **`alibabawan/iitb-lm-scale2`** (3rd account, CLI `kaggle-acct3`; dataset `alibabawan/iitb-lm-code`), pushed ~22:55 IST 30 Nov, QUEUED. If it never gets a GPU (account not phone-verified?), check `kaggle-acct3 kernels output` log for `nvidia-smi` | `kaggle-acct3 kernels output alibabawan/iitb-lm-scale2 -p $D`; copy `scale2X_*.jsonl` |
- All three were QUEUED at 21:40 IST 30 Nov. Then `.venv-lm/bin/python code/lm/analyze_lm9.py` (globs lm9_w*: old wk + new wr/wm + wd0).
  SCALE2 has no analysis script yet: paired per seed, rules S-A/S-B/S-C in the prereg (write `analyze_scale2.py` before reading rows).
- Midway report (due 1 Dec): use LM10 (passed) + TinyLlama exploratory + LM9 partial (X 8 seeds, S1) as "running".

## 0000000000. UPDATE 2026-11-28 22:30 IST, END OF SESSION (read first): everything is QUEUED; fetch and analyze next session
Nothing below needs a live session: all outputs are stored on Kaggle / d1 until fetched. Always fetch into a NEW empty dir.
| Run | Where | Status at 22:30 | Fetch |
|---|---|---|---|
| LM9 X then H (160 runs) | `jeminm/iitb-lm9` | QUEUED | `D=$(mktemp -d -p ~/scratch_lm) ; kaggle kernels output jeminm/iitb-lm9 -p $D`; copy `lm9_wk*.jsonl` to `code/results/lm/`, log to `code/results/lm/lm9/` |
| LM9 L then Q (160 runs) | `pandeyysurabhi/iitb-lm9ql` (pushed 21:38; jeminm copy deleted) | QUEUED | `kaggle-surabhi kernels output pandeyysurabhi/iitb-lm9ql -p $D`; copy `lm9_ws*.jsonl` |
| LM9 S1 (80 runs) | d1 tmux `lm9s1`, `code/lm/run_lm9_s1_d1.sh`, log `code/results/lm/lm9_s1_d1.log` | RUNNING. Stopped 22:24 for disk work with 24 rows done, restarted 22:26 (resumable: done keys are skipped; the killed FedNova 172/173 job reruns) | `ssh d1 'cd ~/iitb && tar czf - code/results/lm/lm9_wd0.jsonl code/results/lm/lm9_s1_d1.log' \| tar xzf -` |
| LM10 QX main 60 + LOO 30 | `pandeyysurabhi/iitb-lm10qx` | RUNNING (pushed 22:27) | `kaggle-surabhi kernels output pandeyysurabhi/iitb-lm10qx -p $D`; copy rows + `check_inf.jsonl` to `code/results/lm/lm10/` |
| LM10 Q main 60 | `jeminm/iitb-lm10q` | RUNNING (pushed 22:27) | `kaggle kernels output jeminm/iitb-lm10q -p $D`; same |
- **LM10 gate is inside each kernel:** GPU0 runs `check_inf.py` (scope full) first and asserts the md5s; if it fails, no seed 190+
  runs. The separate acceptance kernel `iitb-lm10chk` was DELETED (redundant; Surabhi's account hit the 2-GPU-session limit), so
  `launch_lm10.sh` is NOT needed. First thing next session: check each LM10 log's `check_inf exit 0 ... "ok": true` line before
  analysing anything. Md5s were filled in both kernels and in the prereg ("Code md5s at launch") at 22:27.
- **Then:** `.venv-lm/bin/python code/lm/analyze_lm9.py` (all three LM9 legs) and `code/lm/analyze_lm10.py`; WORKLOG verdicts as
  preregistered; fill the midway report's [LM9] slot (`updates/2026-12-01_midway_report.md`, due 1 Dec, render, 1 page).
- **PRs at session end:** #16 demo profile MERGED (squash, CI green). #15 dropout + rejoin (`flower/dropout-rejoin`, rebased on
  #16) NOT merged: GitHub Actions refuses to start jobs since ~17:35 UTC 28 Nov ("recent account payments have failed or your
  spending limit needs to be increased"). Fix billing (or wait for the minutes reset), then `gh run rerun` / re-run the `flower`
  workflow on #15; merge only when green. Its kill-test check (c) rewrite (4ee0696) and the old m2/m3 simulation tests have not run
  since the last change. Issue #4 (M4) unblocked, unassigned. Panel verdict and
  two-week plan: this session's notes in WORKLOG 2026-11-28; dashboard plan for Tarun: https://claude.ai/artifact/QQ5zGuEDhB4Fm6DLLZvCK2

## 000000000. UPDATE 2026-11-28 ~22:00 IST (read first): LM10 harness BUILT, acceptance check QUEUED, no LM10 seed run yet
- **Prereg** `code/results/lm/prereg_lm10.md` (frozen 2eb0f13): QX COVER vs FedAvg-n (primary), influence audit Q/QX, QX leave-one-out;
  seeds 190-209 (150 runs, ~15 T4-h). **Built (new files only):** `code/lm/fedlora_inf.py`, `check_inf.py`, `analyze_lm10.py`,
  kernels `code/lm/kaggle_lm10qx/` (pandeyysurabhi: QX main 60 + LOO 30, ~5.3 h) and `code/lm/kaggle_lm10q/` (jeminm: Q main 60, ~3.5 h),
  acceptance kernel `code/lm/kaggle_lm10chk/`, and `code/lm/launch_lm10.sh`.
- **Gate:** `pandeyysurabhi/iitb-lm10chk` (check_inf.py on a T4, seed 100) pushed ~21:45 IST, QUEUED (Kaggle GPU queue is slow today; LM9's
  `jeminm/iitb-lm9` was still queued too). d1 GPU is full (LM9 S1 until ~08:30 IST 29 Nov): a d1 GPU check fits after that
  (`FEDLORA_COMPILE=0 .venv-lm/bin/python code/lm/check_inf.py`, ~25 min).
- **When `kaggle-surabhi kernels status pandeyysurabhi/iitb-lm10chk` is COMPLETE:** `bash code/lm/launch_lm10.sh` (fetches the check output,
  requires `{"check": "all", "ok": true, "scope": "full"}` and equal md5s, fills the md5s into both kernels, pushes
  `kaggle-surabhi kernels push -p code/lm/kaggle_lm10qx` and `kaggle kernels push -p code/lm/kaggle_lm10q`). Then fill the prereg line
  "Code md5s at launch" (the script prints it), commit, and record the hash in WORKLOG. If the check FAILS: ESCALATE, fix the new files
  only, re-version both datasets (`kaggle datasets version`, staging dirs need ALL files), re-run the check.
  Quota: QX kernel after LM9's L/Q if that runs on the same account (it needs the GPT-2 data now in Surabhi's dataset version);
  Q kernel after `jeminm/iitb-lm9` and `jeminm/iitb-lm9ql` (jeminm has both LM9 legs queued: ~18 h of quota; LM10 Q adds ~7 T4-h).
- **Fetch after the kernels finish:** QX `D=<new empty dir outside the repo> && mkdir -p $D && kaggle-surabhi kernels output
  pandeyysurabhi/iitb-lm10qx -p $D`, copy `$D/lm10_ws*.jsonl` and `$D/check_inf.jsonl` (to `code/results/lm/lm10/`); Q the same with
  `kaggle kernels output jeminm/iitb-lm10q`, files `lm10_wk*.jsonl`. Then `.venv-lm/bin/python code/lm/analyze_lm10.py` ->
  `code/results/lm/lm10_analysis.txt`; WORKLOG; README "Settled". A kernel that stops early: rerun the missing runs on the same account
  (the runner skips finished (world, arm, seed, hp, exclude) keys; no new seeds).
- **Dataset fix:** Surabhi's `iitb-lm-code` lacked the GPT-2 npy data before this; fixed (LM9 L/Q on that account would have failed).

## 00000000. UPDATE 2026-11-28 ~20:00 IST (read first): LM9 FROZEN (ea85741) and RUNNING (TODOS item 1)
- **Dev done** (`jeminm/iitb-lm9dev`, WORKLOG 2026-11-28 ~20:00): GPU check_lm8 all ok. Arm rule picks **SAFE2 =
  COVER-rtr2-r0-clip** (no D1 on H 159 / X 168 / 148 / 130 / 140; -0.012 and -0.024 vs tr2 on X 130/140). P4 worlds: X and
  **L** (Q moved to secondary). Prereg `code/results/lm/prereg_lm9.md` frozen + pushed in **ea85741**; analysis
  `code/lm/analyze_lm9.py`.
- **Running: Kaggle `jeminm/iitb-lm9`** (X then H, seeds 170-189, 4 arms, 160 runs) pushed 19:49 IST 28 Nov (was QUEUED for a
  GPU at first). ~9 h of running (~400 s/run/T4, 2 GPUs) -> **ETA ~05:00-05:30 IST 29 Nov** (later if the queue was long).
  Fetch: `D=<new empty dir outside the repo> && mkdir -p $D && kaggle kernels output jeminm/iitb-lm9 -p $D`, copy
  `$D/lm9_wk*.jsonl` to `code/results/lm/`, keep the log in `code/results/lm/lm9/`. If it hit the 12 h limit, rerun the
  missing (world, seed, arm) on the same machine type (prereg: no new seeds).
- **Also running:** `pandeyysurabhi/iitb-lm9ql` (L then Q, 160 runs, ~9 h of running; files `lm9_ws*.jsonl`), pushed
  21:38 IST 28 Nov from `code/lm/kaggle_lm9ql` (the queued jeminm copy was deleted). Fetch: `mkdir -p <new empty dir> &&
  kaggle-surabhi kernels output pandeyysurabhi/iitb-lm9ql -p <dir>`, copy `lm9_ws*.jsonl`. Both kernels were QUEUED for a
  GPU at 21:40; ETA = start + ~9 h each.
  **d1 tmux `lm9s1`** (S1, 80 runs, ~12 h -> ~08:30 IST 29 Nov): `ssh d1 'cd ~/iitb && tar czf - code/results/lm/lm9_wd0.jsonl
  code/results/lm/lm9_s1_d1.log' | tar xzf -`.
- Then `.venv-lm/bin/python code/lm/analyze_lm9.py` -> `lm9_analysis.txt`; WORKLOG; README "Settled".
- **Issue #4 (Flower M4) unblocked:** target COVER-rtr2-r0-clip (fallback COVER-clip), PP2 as `RunConfig.pp2`, DC dropped;
  Jemin writes `code/fl/tests/test_m4_final.py` (checklist in the issue body) + SPEC section. Unassigned.

## 0000000. UPDATE 2026-11-28 ~02:00 IST (read first): TinyLlama scale check running on Surabhi's Kaggle (TODOS item 3, EXPLORATORY)
- **Kaggle `pandeyysurabhi/iitb-lm-scale`** pushed 01:52 IST 28 Nov (dataset `pandeyysurabhi/iitb-lm-code`, new; code md5
  `fedlora_scale.py` fb73d2d2). In-kernel order: smoke (T=2) -> **local-lr pilot** (the GPT-2 lr0 = 0.2 DIVERGES on TinyLlama:
  base F_pi 2.35 -> 11.06 after 2 rounds, `code/results/lm/scalesmoke_lr0.2_k.jsonl`; grid 0.05/0.02/0.01/0.005/0.002, X seed 100,
  T=20, COVER-clip + FedNova-clip, lowest mean F_pi that beats the base) -> main plan: world X, seeds 100,101,102, arms COVER-clip,
  FedNova-clip, COVER-rtr2-r0-clip, FedAvg-n, T=40 (auto-cut to 2 seeds / T=30 if the estimate exceeds 9 h). Server steps are
  GPT-2's (UNTUNED for TinyLlama). Timing measured on a T4 in the smoke: setup 65 s, 30 s/round, 29 s/eval -> ~33 min per run,
  est. 3.2 h for the 12 runs on 2 T4s. **Expected finish ~06:45 IST 28 Nov.**
  Fetch: `D=$(mktemp -d) && kaggle-surabhi kernels output pandeyysurabhi/iitb-lm-scale -p $D`, then copy `scaleX_wk*.jsonl`,
  `scalepilot*_w*.jsonl`, `scalesmoke16_w0.jsonl` to `code/results/lm/`; the log (`iitb-lm-scale.log`) has the lines `PILOT ...`,
  `PLAN chosen ...` and one result line per run. Analysis: paired by seed (COVER-clip vs FedNova-clip vs FedAvg-n vs rtr2-r0), F_pi
  (`xent`), also `worst`/`weak`; only 3 seeds, so descriptive only.
- Code: `code/lm/fedlora_scale.py` (runner, `--model gpt2|tinyllama|llama-tiny`, imports `fedlora_dc.run_ref` and `dc_arms` unchanged),
  `code/lm/check_scale.py` (acceptance A: GPT-2 through ScaleFed is BITWISE equal to the frozen path; B: Llama structure),
  `code/lm/prep_data_llama.py` (+ `code/lm/data_llama/`, TinyLlama-tokenised twin of the data), `code/lm/kaggle_scale/`.
  Details and numbers in WORKLOG 2026-11-28 "TinyLlama scale check".

## 000000. UPDATE 2026-11-28 ~01:30 IST (read first): LM9 dev running (TODOS item 1)
- **Fix for the TR warm-up implemented:** `dc_arms -rtr<c>[-r0]` (robust trust region: capped rounds store the reference,
  so no ratchet; redescending accepted norm max((cρ)²/u, ρ); `-r0` = round-0 reference from the per-layer minimum
  clipped report norm). Spec `03_design/algorithm_spec.md` §3b; Lean `lean/Audit/RobustTR.lean` (9 theorems, full build OK).
  Existing arms bitwise unchanged (synthetic CPU check; GPT-2 check_lm8 runs first in the kernel below).
- **Kaggle `jeminm/iitb-lm9dev`** pushed 01:10 IST 28 Nov (dataset `jeminm/iitb-lm-code` new version, dc_arms md5
  047ac69c). 30 runs (H 159, X 168/148/130/140 x COVER-rtr2-r0-clip, COVER-rtr2-clip, COVER-tr2-clip, COVER-clip,
  FedNova-clip, FedAvg-n) + check_lm8 on GPU0. **Expected finish ~03:15 IST** (7 min/run/T4).
  Fetch: `mkdir -p <empty dir> && kaggle kernels output jeminm/iitb-lm9dev -p <empty dir>`, then copy `lm9dev_wk*.jsonl`
  to `code/results/lm/` and `check_lm8.jsonl` to `code/results/lm/lm9dev/`. Check `check_lm8.jsonl` last row `"check": "all", "ok": true`.
- **Draft prereg** `code/results/lm/prereg_lm9.md` (seeds 170–189 reserved for LM9, NOT used yet): fill the dev table,
  apply its arm-decision rule, decide P4-Q vs L (risk noted there), write `analyze_lm9.py`, then commit before any run.

## 00000. UPDATE 2026-11-27 ~22:40 IST (read first)
- **LM8 X/H done (Kaggle): NOT ADOPTED.** P2-X, P3-X, P3-H pass; P1-X (tr2 D1 seed 168) and P1-H (D1/D2 seed 159) fail.
  `code/results/lm/lm8_analysis.txt`, WORKLOG "2026-11-27 night". Cause: TR warm-up (no round-0 reference, ratcheting
  history). Fix queued as TODOS item 1 (Jemin later); M4 waits for it. Kaggle idle.
- **d1 rebooted ~18:00**; LM8 S1 restarted 20:46 in tmux `lm8s1` (resumable), ETA ~04:40 28 Nov. Fetch
  `ssh d1 'cd ~/iitb && tar czf - code/results/lm/lm8_wd0.jsonl' | tar xzf -`, rerun `analyze_lm8.py` (S1 is secondary).
- **Flower PRs:** #10 (M5c README), #12 (protected files: Windows CI matrix, process group, `--engine auto`, guard fix,
  `.gitattributes`, CI `docker` job), #11 (M5a images; CUDA base now ubuntu:24.04) all merged; #7 and #8 closed.
  **Surabhi's next: #9 (M5b compose)** — first a comment on #9 with the protected-side hooks she needs.
- **Docker is installed on the laptop** (29.9.3 + nvidia-container-toolkit; user in group `docker`). Images verified:
  CPU all 33 tests (Flower tests need container memory >= 6.5 GB), CUDA sees the RTX 4050.
- Product vision proposed to the user (not yet confirmed): COVER as a drop-in Flower strategy (`cover-fl` package) +
  on stage a compose "federation in a box" with coordinator/admin dashboard, worker nodes, and an audit (influence) view.

## 0000. START HERE — end of lead session 2026-11-27 (~15:30 IST)

**Running (do not restart; fetch when done):**
- **LM8** (prereg `code/results/lm/prereg_lm8.md`, 26023bd): COVER-tr2-clip (server trust region, `dc_arms.sg_step`) vs
  COVER-clip vs FedNova-clip, seeds 150–169.
  - Kaggle `jeminm/iitb-lm8`: X then H, ~21:45–22:00 IST 27 Nov.
  - d1 tmux `lm8s1`: S1, until ~01:45 IST 28 Nov.
  - Fetch commands are in the LM7/LM8 block below. Then run `analyze_lm8.py` and write WORKLOG plus the README "Settled" section.
- Nothing runs on the laptop. Train on d1 and Kaggle only.
- **Second Kaggle account (Surabhi, `pandeyysurabhi`), for when jeminm's weekly GPU quota runs out:** use `kaggle-surabhi <args>`
  instead of `kaggle` (wrapper `~/.local/bin/kaggle-surabhi`, credentials in `~/.kaggle-surabhi/`, outside the repo; tested).
  Before the first push: create the code dataset under her account (`kaggle-surabhi datasets create -p <staging>`, id
  `pandeyysurabhi/iitb-lm-code`), and set `dataset_sources` and the kernel `id` in the kernel-metadata.json to her namespace.

**State of the science (details in README "Current status" and WORKLOG 2026-11-27):**
- COVER > FedNova in X on typical seeds. The early instability (the clip goes vacuous when weak clients are ≥ half the
  reporters) is fixed in dev by the trust region; LM8 confirms or refutes it.
- PP2 helps COVER in H/S1/Q, not X (LM7).
- COVER+DC does not transfer to GPT-2. Async small-net FAIL. Strategic: the defence bounds the attack (small net, preregistered).
- Privacy simulator fixed (SA-P was a NaN bug): SecAgg is free without DP; with DP the gap equals the budget spent on the memory.
- Lean: + Privacy (26) and TrustRegion (4) are in the build.

**Team:**
- Surabhi: M1 (#5) and M3 (#6) merged. M5c/M5a/M5b Docker + Windows issues (#7, #8, #9) assigned (order: #7, #8, #9).
  M4 (#4, final method in Flower) waits for LM8; then Jemin writes the M4 tests and the SPEC section, from `03_design/algorithm_spec.md` §3a.
- Tarun: dashboard (done in ~2 days). Send him the event schema `code/fl/cover_fl/events.py` and the M5b compose design.

**Next session, in order:** see `TODOS.md` "Next session (from 2026-11-27)".

## 000. LM7 RUNNING (2026-11-27 07:45 IST)
- Prereg `code/results/lm/prereg_lm7.md` (718fb1a): PP2 deployment for COVER; DC dropped after the pilot (WORKLOG).
- Kaggle `jeminm/iitb-lm7a` (X then H, ~12:45) and `jeminm/iitb-lm7b` (S1, ~10:15): fetch `kaggle kernels output <id> -p <empty dir>`,
  copy `lm7_wk*.jsonl` into `code/results/lm/` (rename if both kernels produce the same file name, e.g. lm7_wk00 → lm7_wkb00).
- Laptop tmux `lm7L` (Q, L; `code/results/lm/lm7_laptop.log`, rows `lm7_wL0.jsonl`).
- Then `.venv-lm/bin/python code/lm/analyze_lm7.py` → `lm7_analysis.txt`.
- **LM8 (running, prereg `code/results/lm/prereg_lm8.md`, 26023bd):** Kaggle `jeminm/iitb-lm8` (X then H, ~7 h from 14:41) →
  `kaggle kernels output jeminm/iitb-lm8 -p <empty dir>`, copy `lm8_wk*.jsonl` to `code/results/lm/`; d1 tmux `lm8s1` (S1) →
  `ssh d1 'cd ~/iitb && tar czf - code/results/lm/lm8_wd0.jsonl' | tar xzf -`; then `.venv-lm/bin/python code/lm/analyze_lm8.py`.

## 000. SESSION 2026-11-27 night (overnight agent), read first
- **Task 1 (GPT-2 DQ defence):** `dc_arms.py` suffixes `-cap<c>` (water-filled DQ cap) and `-shat` (server-side s²-hat =
  median of reported s² per layer); `fedlora_dc.py --attack nlie:<a>|nslie:<a>`. Existing arms bitwise unchanged (check
  `code/lm/check_dqcap.py`). Adopted: `EBDFC-k0.4-dq-tz-cap2-shat-clip`, `COVER-dq-tz-cap2-shat-clip`. Laptop GPU results
  (tags `dcpL`, `dq2hon`, `dq2att_*`, node L) in `code/results/lm/`; summary `code/lm/analyze_dq2.py` ->
  `code/results/lm/dq2/dq2_analysis.txt`. Attack check (Q, dev): nslie by client 3/4 costs uncapped DQ +.33/+.77 nats, defended ≤ +.008; honest cost of the defence +.004 in Q. Defended arm also run in X/L (dcpL) for comparison with Kaggle dcp. GPU idle since 06:28.
- **Task 2 (async, small net): preregistered FAIL** (`code/results/async/conf310_rules.txt`). Seeds used: 300–309 dev, 310–329 conf.
- **Task 3 (strategic, small net):** capture real, defence bounds it at no honest cost, does not neutralise
  (`code/results/strategic/conf340_rules.txt`). Seeds used: 330–339 dev, 340–359 conf.
- Seeds now used on the small net: 300–359. Next free block: 360+.

## 000. SESSION 2026-11-27 (lead), read first
- **Batched engine removed.** Kaggle phase 1 (`iitb-dc1`): no speed-up on T4 (R=1 279 s/run, R>=2 ~350 s/run) and the fp16
  engine-vs-reference check FAILED (COVER-clip d up to +2.26; WORKLOG 2026-11-27). Deleted `fedlora_fast.py`, `run_fast.py`,
  `test_fast_equiv.py`, `kaggle_dc1/`; the `--engine fast` path, `equiv_fast` and `profile` commands are gone from `fedlora_dc.py`
  (reference path, `run_ref`, `equiv` and everything the Flower code imports are unchanged). Kept: result files/logs
  (`fast_equiv/`, `lm6_*`, `profile_k`, `equivfast_k`) and `analyze_lm6.py`. Old code is in git history.
- **DC dev pilot now runs on Kaggle, reference path, 2 kernels x 2 T4 (pushed 2026-11-27 ~03:20 IST):**
  `jeminm/iitb-dcp` = X (GPU0), S1 (GPU1); `jeminm/iitb-dcp2` = H (GPU0), Q then L (GPU1). Tag `dcp`, seeds 100-102, T=40,
  grid of `run_dcpilot_d1.sh` (Q/L: smaller grid). Estimate ~4-5 h. Fetch each with `kaggle kernels output <id> -p <empty dir>`,
  copy `dcp_wk*.jsonl` to `code/results/lm/`, run `analyze_dcpilot.py`. If d1 comes back with its own world-H rows (node d),
  drop the duplicate H block before analysing (analysis globs every `dcp_w*.jsonl`).
- **Research #3 M0 numerics** run on Kaggle CPU: kernel `jeminm/iitb-priv` (dataset `jeminm/iitb-swarm-priv` = swarm/privacy +
  optim/bayes/conductor2 code). Outputs `out/check_eq.out`, `campaign.jsonl`, `tables.txt` -> copy into `swarm/privacy/out/`,
  then fill doc 13 §5 and `swarm/privacy/REPORT.md`.
- **Gap:** the GPT-2 DQ arm (`-dq-tz`) is the uncapped DQ of doc 10; direction #2 says DQ ships only with server-side ŝ² +
  cap 2π. Port that before any confirmatory DQ claim.
- d1 unreachable all session (ssh timeout).

## 000. SESSION 2026-11-26 (lead), read first
- **Finals rules** (official PDF in the repo; summary in 00_problem/problem_statement.md): finals 15–18 Dec need a WORKING DEMO
  of the MV scope plus stretch goals; **midway 1-page report due 1 Dec** (the Team Leader submits it on Techfest); no prior publication (rule 4).
- **Team split:** Jemin = research + GPT-2/TinyLlama/Qwen training; Surabhi = Flower (`COVERStrategy` importing `code/lm/dc_arms.py`);
  Tarun = dashboard UI + backend wiring (JSON event per round), deck, figures. No d1 access for them now.
- **Done today:** LM6 + engine check ALL PASS (f3b8792: X −0.216 at T=120, H cost +0.0005; engine verified).
  Research #1 async (b690fb5, Lean 21 thms): async COVER+DC 0.64–0.69× sync at equal memory in M0; the small net is next (seeds 300–319).
  Research #2 strategic (24476a5, Lean 23 thms): DQ can be taken over through self-reports → ship DQ only with server ŝ² + cap 2π; influence ledger.
  Research #3 privacy/SecAgg: committed in 80c1be0 (Lean Privacy, 26 thms); M0 numerics pending.
- **GPT-2:** fedlora_dc.py + dc_arms.py (77e6db2, 457c660), worlds Q/QX/L + FedAvg-n; d1 + Kaggle DC pilot running (see §00 /
  the agent's notes). Next: run analyze_dcpilot.py, fill code/results/lm/prereg_lm7_draft.md, commit + push the prereg, launch the LM7 campaign.
- **Rules learned:** research directions go one at a time, each as a fresh agent with a short brief (never parallel research agents).
- **Open question to the user:** may the laptop RTX 4050 run the campaign overnight?

## 000. UPDATE 2026-11-26 — GPT-2 COVER+DC pilot (read first)
- New: `code/lm/dc_arms.py` + `code/lm/fedlora_dc.py` (COVER+DC = `EBDFC-k0.4-clip`, COVER+DC+DQ = `EBDFC-k0.4-dq-tz-clip`,
  PP2 rows `<arm>+PP2`, FedAvg-n, worlds Q/QX/L; reference path bitwise equal to `fedlora.run` for the baselines; `--engine fast`
  = batched path). Analysis: `.venv-lm/bin/python code/lm/analyze_dcpilot.py` -> `code/results/lm/dcpilot_analysis.txt`.
- **Running (dev pilot, seeds 100-102, T=40, tag `dcp`, 36 runs per world):**
  - d1 world H, reference path, tmux `dcp` (restarted 19:39 after the Q/L smoke; resumable), ~9 min/run, expected done
    ~2026-11-27 01:30 IST. Progress `ssh d1 'grep -a seed ~/iitb/dcpilot_d1.log | tail'`. Fetch:
    `ssh d1 'tar czf - -C ~/iitb code/results/lm/dcp_wd0.jsonl code/results/lm/dcworlds_wd0.jsonl code/results/lm/equiv_d1.jsonl' | tar xzf -`.
  - Kaggle phase 1 `jeminm/iitb-dc1` (GPU0 engine profile per R -> `profile_k.jsonl`, `dcktime_wk0.jsonl`; GPU1 engine-vs-reference
    check of COVER-clip / EBDFC-k0.4 / -dq-tz, X, seeds 100-102, T=15 -> `equivfast_k.jsonl`). Was RUNNING at 19:50; fetch with
    `kaggle kernels output jeminm/iitb-dc1 -p <empty dir>`.
- **Not yet launched:** Kaggle pilot share (worlds X on GPU0, S1 on GPU1): kernel `code/lm/kaggle_dcp/kernel.py`. Before pushing:
  set `RUNS_PER_BATCH` from the profile (or `ENGINE="ref"` if the check fails / no gain), upload the current
  `fedlora_dc.py`/`dc_arms.py` to dataset `jeminm/iitb-lm-code` (staging dir recipe in WORKLOG), then `kaggle kernels push -p code/lm/kaggle_dcp`.
  If it sits QUEUED > 1 h, run X/S1 on d1 after H (`DCP_WORLDS="X S1" code/lm/run_dcpilot_d1.sh`).
- **Smoke warning:** full-strength DC is worse than COVER-clip (X T=10: +0.35) and near-diverges in L (7.3 nats at T=6);
  the pilot scans `-s0.5`, `-s0.25`, `-k1.6`. Draft prereg (uncommitted): `code/results/lm/prereg_lm7_draft.md`.
- The engine `fedlora_fast.py` passed its statistical check (Part A, `lm6_analysis.txt`); the 2026-11-24 note below is outdated.

## 00. UPDATE 2026-11-24
- **d1 is running a ~18-20 h unattended queue** (tmux `d1q`, `ssh d1 'tail ~/iitb/queue_d1_24h.log'`): A engine check (`lmf_check_wf0.jsonl`),
  B LM6 T=120 X/H (`lm6_wd0.jsonl`), C exploratory separability. Rules: `code/results/lm/prereg_lm6.md`. Copy results back with
  `ssh d1 'tar czf - -C ~/iitb code/results/lm/lm6_wd0.jsonl code/results/lm/lmf_check_wf0.jsonl code/results/lm/separability.*' | tar xzf -`.
  Analysis scripts for Parts A and B are NOT written yet (write them applying the prereg rules exactly).
- **Engine `fedlora_fast.py`: NOT verified.** fp32 test `test_fast_equiv.py` fails the preregistered CE bar on 2/4 (gradients and theta pass;
  reference-vs-itself noise is 2-3x smaller); post-hoc statistical check = Part A. `run_fast.py` is its CLI. Logs `code/results/lm/fast_equiv/`.
  The sketch SVD is not reproducible across calls, in `fedlora.py` too.
- Still to do: T4 profile, port COVER+DC / k0.4 / DQ / PP2 into the engine, new prereg, campaign, tilt and floor checks (TODOS 1-2).

## 0. GPT-2 LM3 / LM4 / LM5 are FINISHED (2026-11-23); nothing is running anywhere
Final numbers and the per-machine breakdown: `code/results/lm/lm345_analysis.txt` (script `code/lm/analyze_lm345.py`,
run with `.venv-lm/bin/python` on the laptop). Preregistrations: `prereg_lm3.md`, `prereg_lm4_lm5.md` (+ Addenda 1 and 2:
the three-machine split, then Kaggle's seeds moved to the laptop). 80 seed pairs = 160 runs, 0 failures.
- **LM3 (X, d1): L1, L2, L3 all PASS.** Delta -0.145 nats, 19/20 pairs, p 1.9e-6; weak clients -0.387, 20/20.
- **LM5 (X, reach sketch, d1): P1, P2 PASS.** Delta -0.151, 20/20, p 9.5e-7.
- **LM4 (no-regret): N1 FAILS in H (+0.0255, 0/20) and S1 (+0.0241, 0/20)**, consistent across machines; it reproduces LM2.
  Claim to make: COVER-clip wins by ~0.15 when devices differ (X) and costs ~0.025 when they do not (H, S1).
- **Not tested by any of this:** the theorems themselves (see `TODOS.md` item 2). Present the coverage mechanism as empirical.
- Untested draft, never run: `code/lm/fedlora_fast.py` + `code/lm/test_fast_equiv.py` (batched engine; acceptance bars are in
  the test header). Step 1 of `TODOS.md` item 1 continues from there.
- Machines: laptop `.venv-lm` is now a clone of d1's pip freeze (RTX 4050 does an arm in ~215-250 s, ~2x d1's A400);
  laptop queue `code/lm/run_queue_laptop.sh` (tmux `lmL`, done); d1 queue closed. Kaggle CLI works
  (`uv tool install --with six kaggle`) but its GPU queue stalled for 4.5 h today; dataset `jeminm/iitb-lm-code` holds the
  frozen `fedlora.py`, data and `lm2t_*`; the kernel template is `code/lm/kaggle_lm4/` (the kernel itself was deleted).

## 1. Where the science stands
Everything is presented as improvements to **COVER** (the Round-1 method).

| Track | Status | Where |
|---|---|---|
| COVER+DC (drift-free control, EB shrinkage) | Strong in M0. On the small net the old slow memory goes stale. | `02_math/08` |
| Drift-aware (Kalman) memory, 09 | Fixed q = 0.4 s² is **safe everywhere** (never worse than COVER in 24 M0 worlds; small net ≤ COVER), but has a small gain. The online κ̂ (`-ka`) and MMAE (`-m`) failed. | `02_math/09`, Lean `DriftMemory.lean` (30), `MultiModel.lean` (8) |
| **COVER+DQ (data quantity), 10** | **Preregistered, 2186b8c, MIXED.** See below. | `02_math/10`, Lean `DataQuantity.lean` (27) |

**COVER+DQ preregistration results (small net seeds 140–159, M0 block 7400; `code/results/dq/conf140/rules.txt`,
`swarm/dq/out/conf7400_rules.txt`):**
- **R1 PASS:** the quantity-skew gain is confirmed. COVER+DC+DQ vs COVER+DC: Q −.050 (15/20, p 1e-4) and Q0 −.133
  (20/20). COVER+DQ vs COVER+PP2: Q −.072, Q0 −.095.
- **R2 FAIL:** S2 +.084 and O +.265. Each world has 2 PP2 blow-up seeds at the tuned point (1.0, 0.5) plus a
  systematic cost (median +.02). REV −.051, S1 −.010, L, QS fine.
- **R3 FAIL by .002:** O +.0118.
- **M0 run INVALID:** sanity check S0 failed (infinite data: DQZ+PP2 differs from non-DQ by 2.6e-4 relative). On
  record only: M1/M3 fail at X/H small step (1.07–1.12, edge-flagged), which the dev block never covered; M2 and M4
  pass.
- **Allowed claim:** DQ helps when client data sizes are very unequal. It is **not** shown to be safe in the
  unique-domain worlds (S2, O).
- **Dev-only ideas, untested:**
  - a τ̂² floor or heteroscedastic τ_k² (the unique-domain client violates the iid random-effects assumption);
  - DQ without PP2 (the blow-ups are PP2 + server step (1.0, 0.5));
  - find out why S0 broke (rounding in the weight path?) before any M0 rerun.

## 2. Infrastructure (all working)
- **d1** (`ssh d1`, Tailscale, user d1): i9-14900, 32 threads, 30 GB.
  - Repo mirror at `~/iitb`; copy with `tar czf - <paths> | ssh d1 'tar xzf - -C ~/iitb'` (there is no rsync).
  - venvs: `~/iitb/.venv` (numpy/scipy/CPU-JAX) and `~/iitb/.venv-lm` (torch 2.14.1+cu130, transformers 5.20.2,
    peft 0.21.2).
  - CPU for small-net/M0. The A400 (4 GB) is allowed for LLM dev. Run long jobs in tmux.
  - The user's PTCG `evaloop.py` runs there (CPU only); leave it alone.
- **The laptop does no compute** except Lean (Mathlib lives only there: `cd lean && ./chk.sh Audit/X.lean`;
  `lake` = `$HOME/.elan/bin/lake`).
  - `~/.venvs/jax-cuda` is for the laptop RTX 4050, only if the user asks. Its last install attempt hit a DNS error;
    the retry status is unknown, so check with `~/.venvs/jax-cuda/bin/python -c "import jax"`.
- **Small-net engines:**
  - `code/kill/dfc_smallnet.py` (numpy reference).
  - `code/kill/dfc_jax.py` (batched JAX, same CLI/JSON). It is verified equal to numpy to ≤ 1.6e-13 for all arms
    (`code/results/dfc/jax_equivalence.txt`). Use float64 for confirmatory runs. The server points (1.0, 0.9) and
    (1.0, 0.97) are chaotic.
- **Reproducibility fix:** `smallnet.core_bases` is now deterministic (the rank-7 SVD gauge). This was the cause of
  the irreproducible `conf_sn80`. Small-net numbers from before 2026-11-23 differ by ~1e-2.
- **M0:** `swarm/optim/osim.py` (arms EBDFC-K/-G/-M, BAWK), `swarm/robust/rexp.py`, `swarm/dq/dqsim.py`. d1 is
  bit-identical to the laptop for M0.
- **GitHub:** private `jemin-023/iitb-cover-fedlora`. Pushed through 2186b8c; this session's later commits may not
  be pushed yet (check `git status -sb`). Commit as jemin-023, with no Claude trailer lines (memory rule).

## 3. Seed registry
- **Small net:**
  - 0–4: dev
  - 0–99: old
  - 100–102: tuning
  - 120–139: **reserved** for the COVER+DC preregistered retest (unused)
  - 140–159: **used** (COVER+DQ preregistration)
  - 200–219: JAX checks
- **M0 blocks:**
  - 7000/7100: optim
  - 7200/7210: dev
  - 7300: used confirmation
  - 7400: **used** (COVER+DQ)
  - 7500: reserved for the swarm/robust rerun with the final memory rule
- **Small net (2026-11-27):** 300–329 used (async), 330–359 used (strategic). Next free: 360+.
- **GPT-2:** 60–79 used (LM1/LM2), 100–102 tuning, **80–99 USED (LM3, LM4, LM5)**, 110–121 used (LM6), 130–149 used (LM7,
  LM7 Q/L extension 140–149), **150–169 USED (LM8, launched 2026-11-27 14:41)**, **170–189 USED (LM9, frozen ea85741, launched 2026-11-28 19:49)**, **190–209 RESERVED (LM10, `prereg_lm10.md`, frozen 2026-11-28; not yet run)**. Next free: 210+.

## 4. Next steps, in priority order
1. **Build the model-agnostic PyTorch LLM engine** (phase 2; decided: worth it).
   - Measured on the A400: the batched-LoRA wrapper is 1.9× per step (2.6× with a hand-written forward plus
     torch.compile).
   - Projected 2×T4: ~50–56 runs/h vs ~21 today, so 500 runs take ~9–10 h instead of ~23. This is extrapolated;
     measure on T4 first.
   - Design (from the checkpoint-1 report, WORKLOG 2026-11-23 part 2):
     - `BLoRA` wrappers around Linear/Conv1D by name pattern (GPT-2 `c_attn`/`c_proj`; Llama/Qwen
       `q,k,v,o,gate,up,down_proj`);
     - inputs batched as 8R sequences through the shared frozen weights;
     - per-run CE via `get_output_embeddings()` under checkpoint (no stored logits);
     - host-replayed RNG so the engine can be compared per step with `fedlora.py`;
     - lockstep per (round, client); one process per GPU.
   - Open answers to decide:
     - a ≤ 30-min Kaggle T4 profile first;
     - torch.compile only on the fixed-shape step, with an eager fallback;
     - Qwen/Llama LoRA targets mirroring GPT-2's (attention + MLP output projections);
     - fp16 fixed loss scale 1024 with an overflow check.
   - Then port COVER+DC (k0.4), COVER-dq, COVER+DC+DQ and PP2 from the small-net spec.
   - Equivalence: fp32 per-round vs fedlora.py at T = 3; statistical over 10 seeds for fp16/bf16.
   - New file `code/lm/fedlora_fast.py`; fedlora.py stays as the reference.
2. **GPT-2 confirmatory campaign** (after the engine).
   - Size: worlds X/H/S1 × arms (COVER-clip, COVER-dq, COVER+DC, COVER+DC+DQ; PP2 is free) × ~25–30 paired seeds,
     about 500 runs.
   - Kaggle 2×T4 (API, private kernel, dataset `jeminm/iitb-lm-code`, request the default GPU) plus d1's A400 for
     dev.
   - GitHub protocol:
     - short-lived branch per code change → merge;
     - preregistration committed, pushed and tagged before running;
     - one result file per run at `results/<exp>/<world>/<arm>/seed<N>.json`, with the commit hash;
     - aggregation by script;
     - seed registry above.
3. Optional dev work on DQ safety (τ̂² floor / heteroscedastic τ_k², no-PP2), then a new preregistration on fresh
   seeds (160–179, M0 block 7600).
4. Theory: the fixed-point bias vs memory gain bound (NEXT_STEPS A4); write-up from about Dec 8.

## 5. Agents and budget
- The token budget is tight: resuming large-context agents burns the 5-hour limit (memory `token-budget-agents`).
- Both of this session's agents (the JAX/engine worker and the data-quantity researcher) are done. Their contexts
  are ~430–460k tokens, so start fresh agents with short briefs that point to this file, rather than resuming them.
- Routing used: sonnet-high for engineering with checkpoints (the coordinator is the advisor), opus-high for
  research, haiku for sweeps/searches. Brief agents with the d1/memguard/Lean rules.
