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

**Settled (safe to build on), updated 2026-11-27:**
- **COVER beats FedNova on GPT-2 when devices differ, on typical seeds** (preregistered: `lm345_analysis.txt`, `lm6_analysis.txt`):
  - World X: −0.145 nats vs FedNova-clip (19/20 seeds, LM3) at T=40, −0.216 at T=120 (LM6). Weak clients −0.387 (20/20).
  - When devices are alike (H, S1) COVER costs ~+0.025 at T=40 (+0.0005 in H at T=120).
  - **Caveat (LM7, 2026-11-27):** COVER-clip at server step (1.0, 0.5) is unstable early on some seeds (6/20 in X on seeds
    130–149; seed 148 also in H). Reproduced in bf16 and in the frozen `fedlora.run`, so it is real, not a harness bug; fp16
    makes it worse. A server-side safeguard is being developed (WORKLOG 2026-11-27). Median X gain vs FedNova on LM7: −0.14.
- **PP2 deployment helps COVER** when devices are alike or data quantity is skewed (LM7: H −0.0017 16/20, S1 −0.0036 17/20,
  Q −0.0098 10/10), not in X. `code/results/lm/lm7_analysis.txt`.
- **Theory, Lean-verified:** coverage floor (`02_math/07`), tilt theorem T1 (`02_math/08`), and directions #1–#3 (Async 21,
  Strategic 23, Privacy 26 theorems), all under `lean/Audit/`, standard axioms only.
- **Negative results:** COVER+DC does not transfer to GPT-2 (dev pilot, all 5 worlds); async gives no small-net gain
  (preregistered FAIL); the batched engine was removed (no T4 speed-up, failed fp16 equivalence).

**In progress (not settled):**
- **COVER stability safeguard on GPT-2** (dev, then preregistered LM8 on seeds 150–169).
  - At full strength DC is *worse* than COVER-clip in the smoke run, so the pilot scans weaker settings.
  - The LM7 preregistration is a draft.
- **Research directions** (status 2026-11-27 morning; small-net tests preregistered and run overnight):

  | # | Direction | Lean | M0 simulator | Small net | GPT-2 |
  |---|---|---|---|---|---|
  | 1 | async / wall-clock (`02_math/11`) | 21 thms | done (dev) | **FAIL** (prereg, seeds 310–329): async DC loses to sync DC in X/H; no wall-clock gain | not started |
  | 2 | strategic clients (`02_math/12`) | 23 thms | done (dev) | capture **real**; ŝ² + cap 2π **bounds** it at no honest cost; does **not** neutralise (seeds 340–359) | defence ported (`-cap2-shat`); dev attack check: uncapped +.16…+.35, capped ≤ +.005 |
  | 3 | privacy / SecAgg (`02_math/13`) | 26 thms | running on Kaggle CPU (`iitb-priv`) | not started | not started |

  - #1 async / wall-clock (`02_math/11`, Lean `Async`): M0 dev 0.64–0.69× sync at equal memory, but the preregistered
    small-net test FAILS (P1 X +.030, 2/20; H +.007, 6/20; P3 t_hit 180 > 160; P2 passes). Do not present it as a gain.
  - #2 strategic clients (`02_math/12`, Lean `Strategic`): misreporting n and s² captures DQ (small net: weight share
    .96–.98, honest clients +.41…+1.04 nats). DQ ships only with server-side ŝ² and the 2π cap (GPT-2 arm
    `EBDFC-k0.4-dq-tz-cap2-shat-clip`): it removes 80–99 % of the damage; a claimed-n liar keeps the 2× cap weight.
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
