# COVER — federated LoRA fine-tuning across weak, scattered devices

Problem: Theme 1 / Problem 1 (`00_problem/problem_statement.md`). The goal is federated LoRA fine-tuning in which:
- weak devices contribute meaningfully (R2);
- training survives dropout (R3);
- a data-rich device cannot quietly dominate (R4).

**COVER** (FFA-LoRA + FedNova-uniform per-block aggregation + a tuned heavy-ball server):
- Weak devices give up depth-restricted training. Instead they run *fewer full-depth steps* under the same compute
  budget, so every layer block is covered by every device.
- The math (derived, Lean pending for the probabilistic part) shows that a block nobody covers leaves an error floor
  that no server rule can remove, under the stated independence assumptions (`02_math/07`).

## Start here
| Read | What it is |
|---|---|
| `HANDOFF.md` | **Current state** (updated every session): what is running, what is next, who owns what |
| `00_problem/problem_statement.md` | Official PS, finals rules (demo 15–18 Dec, midway 1-page report due 1 Dec) |
| `updates/2026-11-21_session_update.pdf` | Last team update PDF (4 pages): tilt theorem T1, EB-DFC, Bayesian limits, optimizer |
| `SUBMISSION.md` | Round-1 hand-over: method, R2/R3/R4 numbers, theorems, limitations, how to reproduce |
| `ROUND1/COVER_Round1_Submission_v4.pdf`, `Trust_the_Gradient/` | Submitted Round-1 papers (full and 2-page) |
| `WORKLOG.md` | Lab notebook, newest first: what worked and what didn't, with every number |
| `lean/STATUS.md` | Which claims are Lean-verified (rule: no claim is "proved" without a Lean proof, see `agent.md`) |

## Current status (2026-11-28)
**Finals:** 15–18 Dec at Techfest, IIT Bombay. A working demo of the minimum-viable scope plus stretch goals is
required. The 1-page midway report is due 1 Dec (`updates/2026-12-01_midway_report.md`).

**Team split:**
- Jemin: research, GPT-2 / TinyLlama training, the protected Flower files (runtime, tests, SPEC).
- Surabhi: Flower implementation (`code/fl/cover_fl`: framework-free core + custom Flower `ServerApp`/`ClientApp`,
  not a built-in Flower Strategy, see `code/fl/SPEC.md` §7), Docker images and Compose.
- Tarun: dashboard UI (reads the `cover-fl/v1` event stream), deck and figures.

One method name on stage: **COVER**. Internal arm names (`COVER-clip`, `-tr2`, `-rtr2-r0`, PP2, DC, DQ) are variants
of it; DC and async were dropped with evidence (below).

**Settled (preregistered, GPT-2 small, F_π in nats/token, lower is better):**
- **COVER beats tuned FedNova when devices differ (world X), on typical seeds:** −0.145 (19/20 seeds, LM3, 95% CI
  [−0.167, −0.116]) at T=40, −0.216 at T=120 (LM6, 12/12). Weak clients −0.387 (20/20). Worst-client CE does *not*
  improve (+0.004, CI [−0.014, +0.028]): the gain moves loss towards the weak domains (`lm345_analysis.txt`).
- **When devices are alike (H, S1) COVER costs ~+0.025 at T=40** (0/20 wins; +0.0005 in H at T=120).
- **Stability is not yet solved.** Plain COVER-clip blows up early on some seeds: 6/20 X seeds in LM7 (seeds 130–149;
  mean vs FedNova +0.053, CI [−0.27, +0.38]) and 3/20 in LM8 (150, 159, 168). The LM8 server trust region (COVER-tr2)
  was **not adopted**: its preregistered stability rule P1 failed in X and H. The robust trust region
  (COVER-rtr2-r0) is under preregistered test now (LM9, seeds 170–189, frozen in ea85741).
- **Naive FedAvg:** COVER vs FedAvg-n has only dev seeds so far (X: FedAvg-n ~0.45 worse). The confirmatory tests are
  LM9 P4 (X, L) and LM10 (the other worlds plus the influence audit, `code/results/lm/prereg_lm10.md`).
- **Data-rich device (world Q):** not yet shown on GPT-2. Plain COVER-clip vs FedNova +0.010 (1/10, LM7 secondary);
  PP2 deployment −0.0098 vs COVER-clip (10/10). A per-client influence metric is LM10's job.
- **Departure (world L):** COVER-clip −0.124 vs FedNova (8/10), a *secondary* LM7 result (n=10, no pass rule).
- **Theory, what is Lean-checked (`lean/STATUS.md`):** the algebraic cores of the theory (180+ main theorems, standard
  axioms only): equal-compute crossover and heavy-ball horizon (Props 7.3, 7.5), the T1 fixed-point identity, the
  trust-region and robust-trust-region clamp lemmas, and directions #1–#3 (Async, Strategic, Privacy).
  **Derived, Lean pending** (hand proof + numerical check only): the coverage floor itself (Thm 7.1, 7.1s, 7.1′:
  independence, Gaussian minimax, conditioning) and T1's mean recursion under random participation.
- **Negative results:** COVER+DC does not transfer to GPT-2 (dev pilot, all 5 worlds); async gives no small-net gain
  (preregistered FAIL); the batched engine was removed (no T4 speed-up, failed fp16 equivalence).

**Flower and demo (2026-11-28):** M1 core, M2 Flower runtime, M3 failures + FedAvg-n vs COVER-clip comparison, M5a
Docker images, M5b Compose (1 server + 5 SuperNodes with CPU/memory limits) and M5c Windows are merged. Open: M4 (final
COVER arm in Flower, issue #4), M6 influence/cost event fields (#13), the dashboard (Tarun). The Compose default is
the `tiny` profile (local steps 4/2/2/2/2, T=5), a systems demo; the evidence is the full-profile GPU campaigns.

**Not yet done:** M4, M6, the dashboard, a measured per-client influence on GPT-2, and the theorems tested directly
on GPT-2 (TODOS item 2).

All simulator (M0) results are exploratory unless marked pre-registered. The 2026-11-27 research-direction details
(async, strategic, privacy) are in `WORKLOG.md` and `02_math/11`–`13`.

All simulator (M0) results are exploratory unless marked pre-registered.

## Layout
```
00_problem/        problem statement and requirements matrix (R1–R6)
01_research/       literature notes A–G, references.bib, novelty map (sweep/NOVELTY.md)
02_math/           01 setup · 02 failure modes · 03–04 CHORUS (negative result) · 05 open problems
                   06 early departure · 07 coverage floor · 08 tilt theorem T1 + EB-DFC · 09 drift-aware memory
                   10 data quantity (DQ) · 11 async · 12 strategic clients · 13 privacy/SecAgg
lean/              Lean 4 + Mathlib proofs of the derivations (lean/STATUS.md)
03_design/         algorithm_spec.md (COVER client/server, PEFT mapping, overhead) · experiment_plan.md
PROOF_PACKAGE/     notation, assumptions, what is and isn't proved, novelty
code/              small-net experiments (numpy) and code/lm/ (GPT-2 federated LoRA harness) — see code/README.md
swarm/             method-research simulators and reports — see swarm/README.md
ROUND1/, Trust_the_Gradient/   submitted Round-1 papers and figures
updates/           dated team updates (PDF + LaTeX source)
tools/memguard.sh  run any job in a memory-capped scope so it cannot crash the laptop
ARCHITECTURE.md    system architecture notes
HANDOFF.md         current session state · agent.md: binding rules for every agent
```

## Setup
- **Small nets and simulators:** Python 3 + numpy.
- **GPT-2:** `.venv-lm` with torch, transformers 5.20.2 and peft 0.21.2 (`code/README.md`).
- **On a laptop:** run every job through `tools/memguard.sh [-m 5G] <command>`.

Earlier working material is in git history before commit `2ce5e8a`: the independent audits, proof-swarm drafts and
reviews, literature search logs, and planning docs. Some older notes still cite those paths.
