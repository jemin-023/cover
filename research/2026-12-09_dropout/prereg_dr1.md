# DR1: GPT-2 dropout test run — plan and frozen reading rules (2026-12-09, written before any DR1 row exists)

Status: **exploratory test run** (n = 4 fresh seeds). It can show a failure or a mechanism. It cannot confirm a claim
at the bar of LM9/LM10; a confirmatory follow-up needs its own prereg and fresh seeds.

## What runs
- Code: `code/lm/fedlora_dropout.py` (md5 in the kernel's EXPECT table) on the unchanged reference path
  (`fedlora.py` e5e4be07…, `fedlora_dc.py` 58f75c32…, `dc_arms.py` 047ac69c…). Kaggle 2×T4, fp16, `FEDLORA_COMPILE=0`,
  transformers 5.20.2, peft 0.21.2 (as LM10).
- Gate: `fedlora_dropout.py check --run` on GPU0 with used seed 100 (masks; trace on/off bitwise; `~pm` ≡ SAFE2
  bitwise under full participation). If any check fails, no DR1 seed runs.
- World X, T = 40, lr0 0.2, decay 20 (CFG). One sketch A per seed, replayed in every scenario and arm.
- Scenarios (`PLANS["dr1"]`, PHASE1 §4): X (no event), X~CH, X~DM, X~S8, X~D0, X~RJ.
- Arms and server steps (no retuning):
  - SAFE2 = `COVER-rtr2-r0-clip` (1.0, 0.5): deployed COVER;
  - `FedNova-clip` (0.3, 0.5): X's best of its candidate steps (R7 x0 check);
  - `FedAvg-n` (1.0, 0.0): naive averaging;
  - `COVER-rtr2-r0-clip~pm` (1.0, 0.5): dev candidate fix, chosen on toy dev seeds 2500-2549 (`scripts/p_fix_dev.out`).
- Seeds **600, 601, 602, 603** (fresh; block 600-649 claimed for the dropout workstream in `NEXT_STEPS.md`).
  GPU0: 600, 602; GPU1: 601, 603. 6 × 4 × 4 = 96 runs, ≈ 7.5 min each, ≈ 6 h wall.
- Every row also carries PP2 (deployed model) from the same trajectory.

## Metrics (all paired within a seed; F = `xent`, mean per-client CE over the last 4 marks)
- **D1**: an eval mark whose mean test CE exceeds the untrained mean CE (`base_pc` mean); non-finite counts as D1.
- **Event cost** dF = F(scenario) − F(X), same arm and seed; plain and PP2.
- **Survivor cost**: the same on the mean CE of clients present at the end (D0 drops client 0; DM drops 0-2).
- **Departed-client loss**: the change in the departed clients' own CE (reported, not a stability criterion).
- **Spike**: max over rounds 15-39 of (trace mean CE − the same arm's X trace at that round).
- **Rejoin** (X~RJ): trust-region caps in rounds 25-27 (`sg` entries with factor < 1) and recovery = the first round
  ≥ 25 after which the trace stays within 0.02 nats of X's trace.
- **Gaps**: SAFE2 − FedNova-clip and SAFE2 − FedAvg-n in each scenario (PP2 and plain), mean and wins / 4.

## Reading rules (frozen)
1. **Stable** (per arm, per scenario): 0 D1 on all 4 seeds, plain and PP2.
2. **Materially hurt by the event**: PP2 mean dF > +0.05 nats.
3. **SAFE2 worse than FedNova-clip under dropout**: in a scenario, PP2 mean gap > +0.02 and SAFE2 worse on ≥ 3/4
   seeds. Any such scenario is a disclosed weakness. If it is DM or CH, the toy mechanism (amplified weak-only rounds)
   is called supported on GPT-2.
4. **P7 (beats naive averaging)**: SAFE2 PP2 better than FedAvg-n on ≥ 3/4 seeds in a scenario.
5. **pm candidate worth a confirmatory run** if all of: stable everywhere (rule 1); X cost vs SAFE2 ≤ +0.01 (PP2 mean);
   better than SAFE2 in X~CH and X~DM on ≥ 3/4 seeds each (PP2). Otherwise it is dropped or kept as a toy-only idea.
6. Predictions P1-P7 (PHASE1 §5) are scored held / partly / failed from these numbers; S3 and D4 are not in DR1
   (S3: toy tie; D4 = world L, LM9).
7. No other comparison is used for a claim. Anything else is labelled post hoc.

Analysis script: `scripts/analyze_dr1.py`, written before the rows are fetched.
