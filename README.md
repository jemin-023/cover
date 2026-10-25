# Cheap federated fine-tuning across weak, scattered devices — research workspace

Problem: Theme 1 / Problem 1 (`00_problem/problem_statement.md`). Federated LoRA in which weak devices contribute
meaningfully (R2), training survives dropout (R3), and a data-rich device can't quietly dominate (R4).

**Hand-over document: `SUBMISSION.md`.** Lab notebook with every number and the claims scoreboard: `WORKLOG.md`.

## Status (2026-10-25)
- **Proposed scheme: COVER** = FFA-LoRA (frozen gradient-SVD A, train B) + FedNova-uniform aggregation + a tuned server
  optimizer + **equal-compute full-depth steps for weak devices**; memory-bound devices use activation checkpointing
  (0.52·s full-depth steps on GPT-2, measured). Cross-block borrowing was tested and is not recommended: it is optimal
  in theory, but inert or adapter-dependent in practice. Spec: `03_design/algorithm_spec.md`.
- **Theory** (`02_math/07_coverage_floor.md`, checks `code/check_07_coverage.py`, all PASS; revised 2026-10-25 after an
  independent audit, `AUDIT (2)/`):
  - the coverage floor at a fixed θ (Thm 7.1): a rule that fuses a block only from the clients that train it cannot
    fit weak devices' data in the lower layers (offset part for any estimator; with the mean, Gaussian minimax);
  - through training (Thm 7.1s): under block-separable heterogeneity, no rule at all can, at any round, whatever the
    server optimizer. Without separability a per-block rule can leak information through the trajectory (Remark 7.1b).
    On GPT-2, cross-domain heterogeneity is not separable, but the cross-block link does not transfer to an unseen
    domain (D2, `SUBMISSION.md` §5.11);
  - its all-rules version (Thm 7.1′), conditioning on every block the client trains;
  - borrowing (Thm 7.2) with a finite-sample guard (Prop 7.4);
  - the equal-compute crossover with the correct heavy-ball horizon (Props 7.3, 7.5).
- **Experiments**: numpy small nets (10–20 paired seeds, pre-registered; `SUBMISSION.md` §5.1–5.7) and GPT-2 small
  with PEFT FFA-LoRA (LM1 §5.8: a conditional win; measured step cost §5.9; LM2 §5.10, report clipping: a
  significant win in the cross-domain world, −0.116 nats 9/10, still ≈ +0.02 where heterogeneity is low).
- **CHORUS** (the 2026-10-21 proposal, empirical-Bayes aggregation with memory) is a negative result: a tuned
  FedNova + server momentum ties or beats it (E18, E19, C1). It remains a baseline (`02_math/03`, `code/chorus.py`).
- The Flower wiring (`SUBMISSION.md` Appendix A) is proposed and untested; the GPT-2 runs use plain PyTorch.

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
                 lm/ (GPT-2: fedlora.py harness, bench_cost.py, analyze_lm.py, Kaggle launchers)
AUDIT (2)/       a teammate's independent audit (2026-10-25); verified findings are folded into SUBMISSION and 07
WORKLOG.md       running lab notebook (newest first)
SUBMISSION.md    the single document to hand over
```
Setup: Python 3 + numpy for the small nets (`code/README.md`); `.venv-lm` (torch, transformers 5.20.2, peft 0.21.2)
for `code/lm/`.
