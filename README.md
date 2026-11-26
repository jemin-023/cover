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
| `HANDOFF.md` | **Current state** (updated every session): what is running, what is next, who owns what |
| `00_problem/problem_statement.md` | Official PS, finals rules (demo 15–18 Dec, midway 1-page report due 1 Dec) |
| `updates/2026-11-21_session_update.pdf` | Last team update PDF (4 pages): tilt theorem T1, EB-DFC, Bayesian limits, optimizer |
| `SUBMISSION.md` | Round-1 hand-over: method, R2/R3/R4 numbers, theorems, limitations, how to reproduce |
| `ROUND1/COVER_Round1_Submission_v4.pdf`, `Trust_the_Gradient/` | Submitted Round-1 papers (full and 2-page) |
| `WORKLOG.md` | Lab notebook, newest first: what worked and what didn't, with every number |
| `lean/STATUS.md` | Which claims are Lean-verified (rule: no claim is "proved" without a Lean proof, see `agent.md`) |

## Current status (2026-11-26)
**Finals:** 15–18 Dec at Techfest, IIT Bombay. A working demo of the minimum-viable scope plus stretch goals is
required. The 1-page midway report is due 1 Dec.

**Team split:**
- Jemin: research and LLM training (GPT-2 / TinyLlama / Qwen).
- Surabhi: Flower implementation (`COVERStrategy`).
- Tarun: dashboard UI, backend wiring, deck and figures.

**Settled (safe to build on):**
- **COVER on GPT-2 is confirmed** by preregistered fresh-seed runs (`code/results/lm/lm345_analysis.txt`,
  `lm6_analysis.txt`):
  - World X (heterogeneous devices): −0.145 nats vs FedNova-clip (19/20 seeds) at T=40, and −0.216 at T=120.
  - Weak clients gain −0.387 (20/20).
  - When devices are alike (H, S1) COVER costs ~+0.025 at T=40. At T=120 the cost in H is +0.0005.
- **Batched GPT-2 engine** `code/lm/fedlora_fast.py` passed its statistical equivalence check against `fedlora.py`.
- **Theory, Lean-verified:** coverage floor (`02_math/07`) and tilt theorem T1 (`02_math/08`), plus the audit files
  under `lean/Audit/`.

**In progress (not settled):**
- **COVER+DC / COVER+DC+DQ / PP2 on GPT-2** (`code/lm/dc_arms.py`, `fedlora_dc.py`).
  - A dev pilot is running on Kaggle (2 kernels, reference path; the batched engine was removed 2026-11-27).
  - At full strength DC is *worse* than COVER-clip in the smoke run, so the pilot scans weaker settings.
  - The LM7 preregistration is a draft.
- **Research directions** (status 2026-11-27; none is tested on the small net or GPT-2 yet):

  | # | Direction | Lean | M0 simulator | Small net | GPT-2 |
  |---|---|---|---|---|---|
  | 1 | async / wall-clock (`02_math/11`) | 21 thms | done (dev) | port `-async` not built; prereg seeds 300–319 | not started |
  | 2 | strategic clients (`02_math/12`) | 23 thms | done (dev) | prereg drafted, seeds 340–359, not run | ~16 runs planned; DQ cap not ported |
  | 3 | privacy / SecAgg (`02_math/13`) | 26 thms | running on Kaggle CPU (`iitb-priv`) | not started | not started |

  - #1 async / wall-clock (`02_math/11`, Lean `Async`): async COVER+DC reaches 0.64–0.69× the error of sync at
    equal memory.
  - #2 strategic clients (`02_math/12`, Lean `Strategic`): clients can capture DQ by misreporting their data size.
    Ship DQ only with a server-side ŝ² estimate and a 2π cap.
  - #3 privacy / SecAgg (`02_math/13`, Lean `Privacy`): M0 numerics running on Kaggle CPU (2026-11-27).
- **Small net and M0:**
  - COVER+DC is strong in M0 (0.35 / 0.68 / 0.49× COVER in X / H / S1 with PP2).
  - COVER+DQ's preregistered test was MIXED: it helps under quantity skew but is not shown safe in the
    unique-domain worlds.

**Not yet done:** the Flower implementation, the demo dashboard, and the theorems tested directly on GPT-2.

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
