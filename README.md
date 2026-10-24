# Cheap federated fine-tuning across weak, scattered devices — research workspace

Problem: Theme 1 / Problem 1 (`00_problem/problem_statement.md`). Federated LoRA in which weak devices contribute
meaningfully (R2), training survives dropout (R3), and a data-rich device can't quietly dominate (R4).

**Hand-over document: `SUBMISSION.md`.** Lab notebook with every number and the claims scoreboard: `WORKLOG.md`.

## Status (2026-10-24)
- **Proposed scheme: COVER** = FFA-LoRA (frozen gradient-SVD A, train B) + FedNova-uniform aggregation + a tuned server
  optimizer + **equal-compute full-depth steps for weak devices**; memory-bound devices use activation checkpointing
  (≈ 0.34·s full-depth steps). Cross-block borrowing was tested and is not recommended: it is optimal in theory, but
  inert or adapter-dependent in practice. Spec:
  `03_design/algorithm_spec.md`.
- **Theory** (`02_math/07_coverage_floor.md`, checks `code/check_07_coverage.py`, all PASS):
  - the coverage floor (Thm 7.1): no rule that fuses a block only from the clients that train it can fit weak devices'
    data in the lower layers, including FedNova + momentum/Adam;
  - its all-rules version (Thm 7.1′);
  - borrowing (Thm 7.2) with a finite-sample guard (Prop 7.4);
  - the equal-compute crossover with the correct heavy-ball horizon (Props 7.3, 7.5).
- **Experiments** (numpy, small nets, 10–20 paired fresh seeds, pre-registered): see `SUBMISSION.md` §5 and WORKLOG
  (C2, WP2a, WP2b, WP3).
- **CHORUS** (the 2026-10-21 proposal, empirical-Bayes aggregation with memory) is a negative result: a tuned
  FedNova + server momentum ties or beats it (E18, E19, C1). It remains a baseline (`02_math/03`, `code/chorus.py`).
- No large-model training (user rule). The GPT-2 + PEFT + Flower path is written up as *proposed, untested*
  (`SUBMISSION.md` Appendix A).

## Start here
1. `SUBMISSION.md`: summary, method, R2/R3/R4 numbers, theorems, results, claims, novelty, limitations, how to reproduce.
2. `WORKLOG.md`: what worked and what didn't, newest first.
3. `02_math/07_coverage_floor.md` (current theory) and `02_math/02_failure_modes.md` (quiet dominance: FedAvg's effective
   weights are ≈ quadratic in data share).

## Layout
```
00_problem/      problem statement + requirements matrix (R1–R6)
01_research/     literature notes A–G; sweep/ S1–S11 search logs and NOVELTY.md
02_math/         01 setup · 02 failure modes · 03–04 CHORUS · 05 open problems · 06 early departure · 07 coverage floor
03_design/       algorithm_spec.md (COVER: client/server, Flower + PEFT mapping, overhead) · experiment_plan.md
code/            smallnet.py (3-layer net) · deepnet.py (6-layer net) · harness.py (worlds, tuning, paired seeds)
                 kill/ (confirm_c2.py, wp2_scheme.py, analyze*.py, ...) · check_07_coverage.py · results/
WORKLOG.md       running lab notebook (newest first)
SUBMISSION.md    the single document to hand over
```
Setup: Python 3 + numpy only (`code/README.md`).
