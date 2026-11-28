# Preregistration LM10 (FROZEN 2026-11-28): COVER vs naive FedAvg in the data-rich worlds, and a measured per-client influence on GPT-2 small

**STATUS: FROZEN 2026-11-28 (~23:30 IST), before any LM10 run and before any influence number exists.** The design,
metrics and pass rules below are fixed at this commit. The only fields that may be filled in later are the md5s of
the new harness files (`fedlora_inf.py`, `check_inf.py`, `analyze_lm10.py`). They are filled in at launch, after the
acceptance checks in "Implementation" pass on used seeds. No seed in 190–209 may be run before that. Nothing else
may change. The commit hash of the md5 fill-in is recorded in WORKLOG.

Framing: this is a **COVER** evaluation. It addresses the PS stretch goal "compare a smarter aggregation strategy
against naive averaging" in the worlds LM9 does not test as primary, and the PS clause "one data-rich device can't
quietly dominate the result" (`00_problem/PS_COVERAGE_AUDIT.md` H6, SG2). LM9 (`prereg_lm9.md`, seeds 170–189) is not
touched.

## What LM9 already covers (not duplicated here)
LM9 runs FedAvg-n against SAFE2 = `COVER-rtr2-r0-clip` on 20 seeds in X, H, L, Q, S1. Its **primary** test vs naive
averaging (P4) is in X and L. H, S1 and Q get SAFE2 − FedAvg-n only as a secondary report. LM9 logs no per-client influence.
LM10 therefore:
- adds the one world LM9 never runs, **QX** (client 0 holds 2400 of 4000 training sequences, cross-domain ρ = 1), as
  a primary COVER vs FedAvg-n test;
- measures the data-rich client's influence in **Q** and **QX** (Q: client 0 holds 2400, half-mixed ρ = 0.5), which
  needs new logging. Q's F comparison vs FedAvg-n is reported as secondary only, because LM9 already has it.
- does **not** rerun H or S1. When devices are alike, COVER is not expected to beat FedAvg-n (LM4: +0.025 vs FedNova;
  lm9dev H 159: FedAvg-n 0.014 better). LM9 reports those worlds, and we make no claim there.

## Dev / pilot numbers (used seeds, exploratory, NOT evidence)
These come from existing logs. Outcome gain share G_0 (defined below) is from `pc` and `base_pc`, plain rows.
| world, file | arm | n | F (xent) | G_0 (client 0's share of the total CE gain) | mean per-client gain g_k (k = 0..4) |
|---|---|---|---|---|---|
| Q, `dcp_wk210.jsonl` (100–102) | FedAvg-n | 3 | 2.7646 | 0.111 | .301 .463 .502 .742 .692 |
| Q, same | FedNova-clip | 3 | 2.7598 | 0.106 | .287 .496 .517 .739 .683 |
| Q, same | COVER-clip | 3 | 2.7648 | 0.106 | .286 .479 .511 .737 .685 |
| X, `lm9dev_wk00/10.jsonl` (used) | FedAvg-n | 4 | 3.2499 | 0.268 | .058 .352 .313 **−.257 −.239** |
| X, same | FedNova-clip | 4 | 2.9613 | 0.022 | .036 .404 .470 .384 .377 |
| X, same | COVER-rtr2-r0-clip | 4 | 2.8120 | 0.006 | .015 .427 .465 .853 .658 |
Reading:
- In X (cross-domain; the default split also gives client 0 half the data, 40 local steps and full availability),
  naive FedAvg gives client 0 about a quarter of all the gain, and leaves the two weak clients *worse than the
  untrained model*. That is quiet dominance, visible in outcomes.
- In Q (half-mixed data) the outcome shares do not separate the arms, because every client's data resembles client 0's.
- Hence QX (cross-domain + data-rich) is the main dominance world, and Q is kept for the update-share metric. No
  update-share number exists yet: the logging is new.

## Design
- **Arms (3):**
  - COVER = `COVER-rtr2-r0-clip` (LM9's SAFE2), server step (1.0, 0.5) as LM9.
  - FedNova-clip (smarter baseline): (1.0, 0.5) in Q (as LM7/LM9). (0.3, 0.5) in QX, which is X's tuned `lm2t` pick:
    QX is X's domain split with client 0 enlarged, and this is the closest tuned value.
  - **FedAvg-n** (naive: n-weighted raw deltas, weak devices top-only, crashed reports dropped), (1.0, 0.0) as LM9.

  The COVER arm is fixed now, whatever LM9's verdict. The update shares depend on the aggregation weights and the
  clip, not on the trust region, which rescales the whole aggregated step by one common factor. If LM9 is not
  adopted, the LM10 verdict is still reported, labelled "COVER with the robust trust region".
- **Worlds:** QX and Q (`fedlora_dc.WSPEC`). T = 40, lr0 0.2, decay 20, sketch "all", profile as LM9.
- **Seeds (fresh; GPT-2 registry in HANDOFF §3: 190+ never used):**
  - main: 190–209 (n = 20) in QX and Q, all 3 arms;
  - leave-one-out (LOO): 190–199 (n = 10) in QX, all 3 arms, client 0 excluded.
- **Runs:** main 2 × 3 × 20 = 120; LOO 1 × 3 × 10 = 30; total **150**.
- **Machines and accounts (all Kaggle 2×T4 fp16, one machine type for everything; ~7 min/run/T4):**
  - Kernel `pandeyysurabhi/iitb-lm10qx` (`kaggle-surabhi`): QX main (60 runs), then QX LOO (30 runs). LOO is on the
    same account and machine type as the QX full runs it is paired with, so precision cannot confound ΔF_LOO.
    It takes 90 runs, about 5.3 h wall. It goes after LM9's L/Q kernel on the same account (~9 h), about 14 h of that
    account's weekly quota in total.
  - Kernel `jeminm/iitb-lm10q` (`kaggle`): Q main (60 runs, about 3.5 h wall), after LM9's X/H kernel has finished.
  - d1 (RTX A400, bf16, ~490 s/run) is **not** used for LM10, because it is reserved for LM9 S1. It is the fallback only
    if a Kaggle account runs out of quota. In that case a *whole world* moves to d1 (main and, for QX, LOO), never
    part of an arm set, and the world is labelled bf16 in the analysis.
- **Compute:** about 0.1 T4-h per run (lm9dev: 383–418 s/run/T4). Main: 12 T4-h; LOO: 3 T4-h; total about 15 T4-h, as
  two kernels of about 5.3 h and 3.5 h wall, each under the 12 h limit. Launch after the acceptance checks pass and
  LM9's kernel on that account has finished. If a kernel stops early, the missing (world, arm, seed) runs go on a
  second kernel on the same account and machine type (no new seeds). Deadline: if QX LOO is not running by
  8 Dec 12:00 IST it is dropped, which affects only secondary results. Main results are due by about 10 Dec.
- **Files:** tag `lm10`, `code/results/lm/lm10_w*.jsonl`. Analysis `code/lm/analyze_lm10.py`, output `lm10_analysis.txt`.

## Metrics
Same as LM9 for F, D1 and D2: F = `xent`, plain rows, mean of the last 4 eval marks. D1 = the run is non-finite, or at
some eval mark the mean test loss exceeds the untrained round-0 loss. A non-finite run has F = 10.0.

**Update share (same definition as `code/fl/SPEC.md` §6.1, computed every round t).**
- R_l = the reporters of layer l; rep_{k,l} = client k's report of layer l (3 LoRA-B tensors; for FedAvg-n the raw delta).
- w_{k,l} = the weight `dc_arms.server_round` uses: π_k/π(R_l) for COVER and FedNova-clip, N_FRAC_k/N_FRAC(R_l) for FedAvg-n.
- c_{k,l} = the clip factor of `fedlora.clip_reports` (1.0 for FedAvg-n and for uncapped reports).
- C_{k,t} = concatenation over l of w_{k,l}·c_{k,l}·rep_{k,l} (the common factor −lr·τ_eff is dropped), and
  Δ_t = Σ_k C_{k,t}.
- s_{k,t} = ⟨C_{k,t}, Δ_t⟩/‖Δ_t‖², so the reporters' shares sum to 1. Rounds with ‖Δ_t‖ = 0 are skipped (none expected).

**Dominance ratio of client 0 (primary influence metric).**
- n_t = number of clients that reported at least one layer in round t; f_t = 1/n_t is the equal share among that
  round's reporters. f_t = 0.20 exactly when all 5 report, which is the "0.20 target" of the Round-1 plan, corrected
  for who is present.
- ρ_0 = mean_t s_{0,t} / mean_t f_t.
- Client 0 has availability 1.0 and crash rate 0, so it reports in every round of Q and QX.
- ρ_0 = 1 means client 0 pulls the shared model exactly as much as an equal reporter. ρ_0 > 1 means more.
- Under FedNova-clip and FedAvg-n, layers 0–8 are trained only by clients 0–2 (top-only weak devices), so the
  depth channel of dominance counts in ρ_0 by construction.

**Outcome gain share.** g_k = base_pc_k − pc_k (client k's test-CE gain over the untrained model). G_0 = g_0/Σ_k g_k.
If Σ_k g_k ≤ 0, the run made the model worse overall, so G_0 is undefined and the run is flagged.

**LOO (secondary).** For each arm and seed: ΔF_LOO = F(run with client 0 excluded) − F(full run).
- "Excluded" means client 0 never trains or reports (`present[:, 0] = False`).
- All schedule draws, the sketch and the FFA-LoRA basis A stay identical, so ΔF_LOO measures client 0's training
  contribution only.
- Also reported: per-client CE change.

## Primary rules (Holm over the four Wilcoxon tests I1-Q, I1-QX, O1-QX, A-QX at family-wise α = .05)
- **I1-Q, I1-QX (COVER curbs the data-rich client vs naive averaging):** d = ρ_0(COVER) − ρ_0(FedAvg-n), paired by
  seed. Pass if mean d < 0 and the one-sided exact Wilcoxon p (Holm-adjusted) < .05.
- **I2-Q, I2-QX (absolute: near its fair share):** COVER's ρ_0 has mean ≤ 1.25 and median ≤ 1.25 over the 20 seeds.
  - 1.25 means at most 25 % more pull than an equal reporter (0.25 instead of 0.20 when all five report).
  - The bound was fixed before any update share was measured. It is a threshold rule, not a test.
- **O1-QX (outcome: the shared model does not serve client 0 at the others' expense):**
  d = G_0(COVER) − G_0(FedAvg-n), paired. Pass if mean d < 0 and the Holm-adjusted one-sided Wilcoxon p < .05.
  - A seed where COVER's run is flagged (Σg ≤ 0) gets d = +1.
  - A seed where only FedAvg-n's run is flagged gets d = −1.
- **A-QX (beats naive averaging in F):** d = F(COVER) − F(FedAvg-n), paired. Pass if mean d < 0 and the Holm-adjusted
  one-sided Wilcoxon p < .05.
- **Completeness:** every arm must complete all 20 seeds of a world, or that world's rules FAIL.

## Secondary (reported, no claim on failure)
- I1/I2-style results for COVER vs **FedNova-clip** (ρ_0 and G_0) in Q and QX; ρ_0 of FedNova-clip and FedAvg-n
  against 1.25.
- ρ_k and per-round mean s_{k,t}, w_{k,l}, c_{k,l} for **every** client and arm. max_k ρ_k under COVER shows whether
  the weak clients' short-run reports over-pull, which is the clip's job; reported whatever it shows.
- The cumulative share Σ_t⟨C_{0,t},Δ_t⟩/Σ_t‖Δ_t‖² (weights rounds by update size).
- Q: A-Q (F(COVER) − F(FedAvg-n)) and O1-Q. COVER − FedNova-clip in F in both worlds. D1/D2 of every arm.
- LOO (QX, n = 10): ΔF_LOO per arm, and the paired difference COVER − FedAvg-n in ΔF_LOO.
- X, from LM9's existing rows (pc, base_pc; declared here before the LM9 X results are read): G_0 for SAFE2 vs
  FedAvg-n vs FedNova-clip, and the number of clients with g_k < 0 per arm. These are outcome metrics only: LM9 does not
  log update shares.

## Verdict wording
All primary rules pass → "On GPT-2 with a data-rich client (2400 of 4000 sequences), COVER keeps that client's pull on
the shared model within 25 % of an equal reporter's share, below naive FedAvg's, does not serve that client at the
others' expense, and beats naive FedAvg in the cross-domain data-rich world (preregistered, 20 fresh seeds per world,
T4 fp16)."
Any failed rule is reported as a failure, with its numbers, and with no re-analysis using other margins. A failure of
I2 with I1 passing is reported as "COVER reduces but does not remove the data-rich client's extra pull".

## Implementation (to be built by the harness agent; do NOT edit `fedlora.py`, `fedlora_dc.py` or `dc_arms.py`, which are LM9-frozen)
New files only:
1. **`code/lm/fedlora_inf.py`** (runner). Same CLI as `fedlora_dc.py run` plus `--exclude K` (default none). It
   imports `fedlora_dc` and calls `fedlora_dc.run_ref` unchanged. Two mechanisms:
   - **Influence hook:** during the run, `dc_arms.server_round` is replaced by a wrapper (module attribute, restored in
     `finally`). Before calling the original with the same arguments, the wrapper computes from (arm, reps, raws) the
     per-layer weights w_{k,l} (`FL.N_FRAC` for `arm.naive`, else `PI`), the clip factors c_{k,l} and the
     contributions C_{k,t}. The clip factors are recomputed with `fedlora.clip_reports`' formula on the same reports:
     c = min(1, CLIP_KAPPA·median/‖y‖), and 1.0 if `not arm.clip`. Arithmetic is float64 on CPU copies, so the
     training tensors are never modified.
     - It appends per round {t, n_rep, s: [5] (null for non-reporters), w: [5] (mean over the client's layers),
       c: [5] (min over layers), dnorm: ‖Δ_t‖}.
     - It adds the list as key `"inf"`, plus `"exclude"`, to both returned rows (plain and PP2).
     - Not supported: DQ/DFC arms (`st is not None`); raise if asked.
   - **Exclusion (`--exclude 0`):** set `FL.AVAIL[0] = 0.0` for the run and restore it in `finally`. `run_ref` draws
     `present` as `srng.random((T,K)) < FL.AVAIL`, so every random draw is unchanged and only client 0's presence
     changes. The sketch and A are unchanged.
2. **`code/lm/check_inf.py`** (acceptance; must pass on the GPU kernel before any seed 190+, and on CPU tiny/T=3 in CI):
   - (a) **Bitwise neutrality:** for (Q, COVER-rtr2-r0-clip, 100), (QX, FedAvg-n, 100) and (QX, FedNova-clip, 100),
     T = 10, `fedlora_inf` rows equal `fedlora_dc.run_ref` rows exactly in xent, pc and hist (the hook does not
     touch RNG or arithmetic).
   - (b) **Shares sum to 1:** |Σ_reporters s_{k,t} − 1| ≤ 1e-6 in every round.
   - (c) **Δ matches the real update:** with hp (1.0, 0.0), θ_{t+1} − θ_t equals −lr·τ_eff·Δ_t for FedNova-clip and
     COVER-clip, and Δ_t for FedAvg-n (relative error ≤ 1e-5, layer by layer, 3 rounds). This proves C_{k,t}
     reproduces the weights and clip that `server_round` used.
   - (d) **Exclusion:** with `--exclude 0`, client 0 is absent in every round. Clients 1–4 have the same presence,
     crash and frac draws as the full run (recompute the schedule from `default_rng(seed)`, compare columns 1–4).
     `FL.AVAIL` is restored afterwards.
   - (e) **Hand case:** a synthetic 2-layer, 3-client case with known reports gives the shares computed by hand,
     including a clipped report and a top-only reporter.
   - Writes `check_inf.jsonl` with one row per check plus a final `{"check": "all", "ok": true}`.
3. **`code/lm/analyze_lm10.py`:** computes ρ_0, G_0, F, D1/D2 and ΔF_LOO, then the rules above. Exact one-sided
   Wilcoxon and Holm as in `analyze_lm9.py` (reuse its helpers by import or copy). Writes `lm10_analysis.txt`.
4. **`code/lm/kaggle_lm10qx/`** (surabhi: QX main + LOO) and **`code/lm/kaggle_lm10q/`** (jeminm: Q main): kernels as `kaggle_lm9/` and `kaggle_lm9ql/`. It asserts the md5s of the frozen files (fedlora.py e5e4be07…,
   fedlora_dc.py 58f75c32…, dc_arms.py 047ac69c…) and of the new files (recorded here at launch). It runs `check_inf.py`
   first on GPU0 and stops if any check fails. Then each kernel runs its world (QX: main then LOO) across both GPUs.

Code md5s at launch (filled in once, at launch, 2026-11-28 22:27 IST): fedlora_inf.py `7399a13355c8d203fc4800660b636eda`, check_inf.py `f311995201fb64e13fb138d278532367`, analyze_lm10.py `299943f238dcc12a7f8311d4fc008e42`.
