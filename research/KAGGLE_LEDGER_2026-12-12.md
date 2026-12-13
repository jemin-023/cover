# Kaggle ledger (opened Sat 2026-12-12 23:15 local). Keep this file current: one line per kernel pushed or finished.

Accounts usable from this laptop: `alibabawan`, `pandeyysurabhi`, `iiitpune` (CLI wrapper `tools\kg.ps1 <account> <kaggle args>`; keys live in `%USERPROFILE%\.kaggle\accounts\`, never copy them anywhere).
The user's main account (`tarunahujawork`, owner of the `iitb-dr1` kernel) has **no credentials on this laptop**: it is NOT usable until the user supplies them. Do not guess or look for them.
Limits: ~30 T4-h per account per week (the remaining weekly balance is unknown; earlier campaigns already spent a lot), at most 2 GPU sessions per account at the same time, kernel hard limit 12 h, GPU queues can wait for hours.
One GPT-2 run costs about 0.1 T4-h (T = 40, X world). A kernel with 2 GPUs finishes N runs in about N x 0.05 h.

## Allocation (orchestrator decision; ask the orchestrator before exceeding a line)
| Account | D7 (launched 12 Dec 23:00) | D10 (priority 1) | D8 (priority 2) | Notes |
|---|---|---|---|---|
| alibabawan | `iitb-d7x-k1` (48 runs, ~5 T4-h) | overflow only | **primary: up to 14 T4-h** | holds code datasets `iitb-lm13-code`, `iitb-scale3-code` |
| pandeyysurabhi | `iitb-d7x-k2` (48 runs, ~5 T4-h) | **primary: up to 14 T4-h** | overflow only | |
| iiitpune | `iitb-d7x-k3` (60 runs, ~6 T4-h) | **primary: up to 14 T4-h** | overflow only | |
Rules: (1) D7 kernels hold one GPU session on each account until they finish; so each of D8/D10 may run at most ONE more kernel at a time per account until the D7 kernel on that account is COMPLETE (check with `tools\kg.ps1 <acct> kernels status <acct>/<slug>`). (2) A direction may use another direction's primary account only if that account has no queued/running kernel of its owner and the ledger line is added first. (3) Round 2 reallocates; the orchestrator decides.
Seed blocks (fresh, GPT-2/TinyLlama): **D10: 341-380; D8: 301-340.** Never use 238-257 (used), 261-300 (used/claimed), 400-499 (D4), 500-549, 600-649 (D2). Small-net (numpy) seeds: **D8: 6000-6999; D10: 7000-7999.**

## Log (newest first; add a line when you push or fetch a kernel)
| When | Account/kernel | Direction | What | Status |
|---|---|---|---|---|
| 13 Dec 03:25 | pandeyysurabhi/iitb-d10-lean | D10 | CPU-only Lean build v4 of Audit.D10SecureClip (dataset pandeyysurabhi/iitb-d10-lean-src); pushed after iitb-d10-k1 COMPLETE, so it is the one extra kernel on this account | pushed |
| 13 Dec 03:20 | pandeyysurabhi/iitb-d10-k1 | D10 | 30/30 runs, rows fetched to code/results/lm/d10/ | COMPLETE, fetched |
| 13 Dec 00:30 | iiitpune/iitb-d10-k2 | D10 | COVER-SA prereg (research/d10/2026-12-12_privacy/prereg_sa_gpt2.md): COVER + FedAvg-n with --attack, COVER-SA; seeds 351-360 + smoke dev 100; dataset iiitpune/iitb-d10-code; est. 4-6 T4-h (iitb-d10-lean CPU v3 COMPLETE before this push) | pushed |
| 13 Dec 00:30 | pandeyysurabhi/iitb-d10-k1 | D10 | same, seeds 341-350 + smoke dev 100; dataset pandeyysurabhi/iitb-d10-code; est. 4-6 T4-h | pushed |
| 13 Dec 00:10 | alibabawan/iitb-d8-lean | D8 | CPU-only Lean build of Audit.D8Gate (WSL cache stalled at 38 %); dataset alibabawan/iitb-d8-lean-src; no GPU | v2 COMPLETE 00:24, build rc 0, 13 thms std axioms (fetch with --file-pattern: full output is 2 GB of .lake) |
| 13 Dec 00:05 | alibabawan/iitb-d8-nr | D8 | COVER+NR prereg (research/d8/2026-12-12_alike/prereg_nr_gpt2.md): 216 probes + 96 runs H/S1 seeds 301-316 + 2 re-exec; ~10-11 T4-h; dataset alibabawan/iitb-d8-code | pushed |
| 12 Dec 23:55 | iiitpune/iitb-d10-lean | D10 | CPU-only Lean build of Audit.D10SecureClip (WSL Mathlib cache download stalled); dataset iiitpune/iitb-d10-lean-src; no GPU | pushed |
| 12 Dec 23:05 | iiitpune/iitb-d7x-k3 | D7 | P2 baselines, QX seeds 243-257, lr0 0.02 (60 runs) | queued |
| 12 Dec 23:05 | pandeyysurabhi/iitb-d7x-k2 | D7 | FedAdam + TrimMean at lr0 0.00632, re-tune + X 238-257 (48 runs) | queued |
| 12 Dec 23:05 | alibabawan/iitb-d7x-k1 | D7 | FedProx + MIFA at lr0 0.00632, re-tune + X 238-257 (48 runs) | running |
| 13 Dec 03:35 | alibabawan/iitb-d7x-k1 | D7 | COMPLETE; rows fetched to code/results/lm/lm13x/ (analysis: code/results/lm/lm13x_analysis.txt, [exploratory]) | COMPLETE, fetched |
| 13 Dec 17:00 | alibabawan/iitb-d8-nr, pandeyysurabhi/iitb-d7x-k2, iiitpune/iitb-d7x-k3, iiitpune/iitb-d10-k2, pandeyysurabhi/iitb-d10-lean | D8/D7/D10 | all COMPLETE and fetched; D8 rows in code/results/lm/d8/, D7 rows in code/results/lm/lm13x/k1-k3/, D10 rows in code/results/lm/d10/ | COMPLETE, fetched |
