# Cheap federated fine-tuning across weak, scattered devices — research workspace

Problem: Theme 1 / Problem 1 (`00_problem/problem_statement.md`). Federated LoRA in which weak devices contribute
meaningfully (R2), training survives dropout (R3), and a data-rich device can't quietly dominate (R4).

**Hand-over document: `SUBMISSION.md`.** Lab notebook with every number and the claims scoreboard: `WORKLOG.md`.

## Status (2026-10-26, audit corrections applied)
- COVER uses FFA-LoRA, FedNova-uniform aggregation and a tuned server optimizer, reallocating weak-device work to full-depth steps under a cost model. LM2 clips each layer-block report at twice the reporter median norm before aggregation.
- The static floor separates a distribution-free independent-offset bound from a Gaussian minimax mean-estimation term. Sequential results require independent/exogenous allowed-gradient observations and initialization, plus block-separable perturbations or Gaussian linear tilts as specified in `02_math/07_coverage_floor.md`. A positive time-uniform floor needs a positive covariance lower bound along the trajectory. These are conditional results, not a universal GPT-2 impossibility theorem.
- Stored LM2 X results reproduce: mean difference −0.115863 nats, 9/10 wins, paired t p=.012937. M1–M3 and M7 pass; M4–M6 fail. S1/H worsen. Reach-sketch wins 10/10 on the final metric but has one threshold blow-up (seed 75); checkpointing has three in ten.
- Step-0 heterogeneity is exploratory, not a validated deployment switch. D2 shows poor transfer of the tested predictor across held-out domains; it does not establish an oracle floor or exclude other predictors. Its underlying gradient/fold data were not retained.
- Measured T4 top/full FLOPs=.699915 versus .703546 allocated (about .52% excess before crashes/setup). Checkpointed full depth has lower incremental peak memory in the measured configurations, not a guarantee for every device. Its GPT-2 training result is unstable.
- CHORUS remains a negative result against tuned FedNova. Flower wiring is proposed and untested.
- `AUDIT_FIXES.md` records applied corrections, validation, and unresolved evidence. The independent audit is in [`AUDIT/recheck_2026-10-26/`](AUDIT/recheck_2026-10-26/CURRENT_STATUS.md); its original verdicts describe the pre-fix commit.

## Start here
1. `SUBMISSION.md`: summary, method, R2/R3/R4 numbers, theorems, results, claims, novelty, limitations, how to reproduce.
2. `WORKLOG.md`: what worked and what didn't, newest first.
3. `02_math/07_coverage_floor.md` (current theory) and `02_math/02_failure_modes.md` (quiet dominance: FedAvg's effective
   weights are quadratic in data share only when local steps are proportional to data size).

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
