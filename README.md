# COVER — federated LoRA fine-tuning across weak, scattered devices

Problem: Theme 1 / Problem 1 (`00_problem/problem_statement.md`). The goal is federated LoRA fine-tuning in which:
- weak devices contribute meaningfully (R2);
- training survives dropout (R3);
- a data-rich device cannot quietly dominate (R4).

**COVER** (FFA-LoRA + FedNova-uniform per-block aggregation + a tuned heavy-ball server):
- Weak devices give up depth-restricted training. Instead they run *fewer full-depth steps* under the same compute
  budget, so every layer block is covered by every device.
- The math proves that a block nobody covers leaves an error floor that no server rule can remove.

## Start here
| Read | What it is |
|---|---|
| `updates/2026-11-21_session_update.pdf` | **Latest update** (4 pages): math recheck, tilt theorem T1, EB-DFC, Bayesian limits, COVER-fitted optimizer, with derivations |
| `SUBMISSION.md` | Round-1 hand-over: method, R2/R3/R4 numbers, theorems, results, limitations, how to reproduce |
| `ROUND1/COVER_Round1_Submission_v4.pdf`, `Trust_the_Gradient/` | Submitted Round-1 papers (full and 2-page) |
| `WORKLOG.md` | Lab notebook, newest first: what worked and what didn't, with every number |

## Current status (2026-11-21)
- **Coverage floor** (`02_math/07`):
  - With no lower-block reports, any estimator pays a floor of D_bτ_b²Σ_Out π_k².
  - The Bayesian study (`swarm/bayes/REPORT.md`, Theorem A0) shows that no prior beats this floor without new
    information.
- **Tilt theorem T1** (`02_math/08`):
  - COVER/FedNova does not converge to argmin F_π. Its limit weights client k by ν_k φ̄_k(ηh): a participation tilt
    times a step-heterogeneity tilt.
  - In the simulator this tilt is about 2/3 of tuned COVER's error.
- **EB-DFC** (`02_math/08`) is a drift-free control variate with empirical-Bayes shrinkage.
  - Its fixed point is exactly θ\*, at no extra client FLOPs.
  - Error vs COVER: 0.16–0.78× in heterogeneous worlds, but 1.01–1.24× in IID.
  - Pooling the heterogeneity estimate and using bias-aware weights (`swarm/bayes/`) bring this to
    0.38 / 0.75 / 0.57× COVER in worlds X / H / S1.
- **GPT-2 (LM2, world X):** COVER beats the baseline by −0.116 nats, 9/10 seeds, p = .013. S1 and H get worse.
- **Not yet done:** EB-DFC on GPT-2; Flower wiring.
- **Optimizer** (`swarm/optim/REPORT.md`): EB-DFC with Prop-W weights, plus polynomial iterate averaging (PP2) at
  deployment.
  - It passed a preregistered fresh-seed test: 0.35 / 0.68 / 0.49× COVER in X / H / S1, with IID non-regret.
  - A proven sample floor (O4) shows the remaining headroom is under 1.7×.

All simulator (M0) results are exploratory unless marked pre-registered.

## Layout
```
00_problem/        problem statement and requirements matrix (R1–R6)
01_research/       literature notes A–G, references.bib, novelty map (sweep/NOVELTY.md)
02_math/           01 setup · 02 failure modes · 03–04 CHORUS (negative result) · 05 open problems
                   06 early departure · 07 coverage floor · 08 tilt theorem T1 + EB-DFC
03_design/         algorithm_spec.md (COVER client/server, PEFT mapping, overhead) · experiment_plan.md
PROOF_PACKAGE/     notation, assumptions, what is and isn't proved, novelty
code/              small-net experiments (numpy) and code/lm/ (GPT-2 federated LoRA harness) — see code/README.md
swarm/             method-research simulators and reports — see swarm/README.md
ROUND1/, Trust_the_Gradient/   submitted Round-1 papers and figures
updates/           dated team updates (PDF + LaTeX source)
tools/memguard.sh  run any job in a memory-capped scope so it cannot crash the laptop
ARCHITECTURE.md    system architecture notes
```

## Setup
- **Small nets and simulators:** Python 3 + numpy.
- **GPT-2:** `.venv-lm` with torch, transformers 5.20.2 and peft 0.21.2 (`code/README.md`).
- **On a laptop:** run every job through `tools/memguard.sh [-m 5G] <command>`.

Earlier working material is in git history before commit `2ce5e8a`: the independent audits, proof-swarm drafts and
reviews, literature search logs, and planning docs. Some older notes still cite those paths.
