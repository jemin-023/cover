# D1 and D4 reports (saved 2026-12-04) and the runs they recommend

Status: both reports are agent self-reports, not independently verified. Nothing is committed. No GPU job has been launched.
GPU jobs below need the user's go-ahead before launch. Preregister before running. Run under `tools/memguard.sh`.
Directions come from `PS_TEAM_PLAN.md` (D1 = stability safeguards, D4 = how weak devices spend compute).

## D1: stability safeguards (agent acaa06ba86edc8c15, workstream C)

Verdict: no stability improvement that justifies a GPU run. TRC (temporal reference clip) gave a small gain on the raw model and nothing on the deployed model (with PP2). The stable configuration the data support is SAFE2 (COVER-rtr2-r0-clip) deployed with PP2.

### 1. LM9 fetched and read
Rows pulled from d1 into `research/d1/lm9_res/` (not copied into `code/results/lm/`). Analysis output: `research/d1/lm9_res/lm9_analysis.txt`.
- SAFE2: 0 blow-ups in all 80 runs (X/H/L/S1 x 20 seeds). COVER-tr2-clip: 3. FedAvg-n flagged on 17/20 X seeds and 15/19 L seeds.
- Pass: P1-H, P2-X (-0.165, 20/20), P3-X, P3-H, P4-X (-0.470, 20/20).
- **P1-X fails**: X seed 175, F 2.907 vs median 2.8195, 0.087 over the 0.08 margin. Late transients (rounds 27-30). The run was still 0.085 better than FedNova on that seed.
- **P4-L fails only because one FedAvg-n L seed is missing** (SAFE2 wins 19/19). Rerun is about 10 GPU-minutes (same seed, allowed by the prereg).
- Preregistered verdict: NOT ALL PASS.
- Post-hoc (`research/d1/lm9_stability.txt`, not preregistered): SAFE2 deployed with PP2 has no degraded runs in any world. Worst-seed-minus-median gap shrinks in X (0.087 -> 0.027), H and S1, flat in L. What remains is round-to-round wobble of the final model, not divergence.

### 2. TRC
Idea: when only 1-2 clients report, the 2x-median clip can never bind, so TRC also caps each report against a reference built from earlier rounds. Details: `research/d1/D1_TRC.md`.
- Lean: 8 theorems in `lean/Audit/D1Trc.lean` (L1-L4: never loosens the existing clip, equals it when history is calm, binds with two reporters, reference cannot ratchet upward). Standard axioms only. `lake build Audit` passes (5774 jobs). Registered in `Audit.lean`, `Axioms.lean`, `STATUS.md`.
- Numeric only: L5 (one inflated round cannot raise the reference); all five lemmas pass 200k random cases with 0 violations (`check_trc_lemmas.txt`).
- Nothing claimed about loss or convergence.

### 3. Toy model (`research/d1/toy_trc.py`)
- Reproduces the GPT-2 pattern: plain clip blows up on 30/200 dev seeds; the server trust region removes all of them. TRC off gives bit-identical results to the plain clip.
- Preregistered confirmation (seeds 1000-1999, `prereg_toy_trc.md`): TRC on top of the trust region cut oscillation (765/1000 wins), 95th percentile loss (26.0 vs 32.4) and median loss (-0.71), but left 1 blow-up vs 7. The "0 blow-ups" rule fails, so the toy verdict is FAIL.

### 4. GPT-2 smoke (laptop RTX 4050, bf16, seeds X 175/170/179/148/168, 40 rounds)
Files: `run_trc.py`, `smoke_trc_X.jsonl`, `smoke_trc_X_pairs.txt`, `check_trcinf.txt`.
- TRC off is bit-identical to SAFE2.
- Raw final model: mean -0.0073 nats, median -0.0029, 5/5 wins, range [-0.0215, -0.0016], less oscillation on 5/5 seeds.
- Deployed model (with PP2): mean +0.0049, median +0.0002, 2/5 wins, seed 148 is 0.027 worse.
- About 85% of TRC's interventions happen in rounds with 3 or more reporters: it acts as a general extra clip, not the few-reporter fix it was designed as.
- Laptop bf16 does not reproduce the Kaggle fp16 degradation at X 175.

### 5. D1 recommended runs (need user approval)
- (a) **Finish LM9:** rerun the one missing FedAvg-n L seed, about 10 minutes. Completes P4-L.
- (b) **Stability claim for the deck:** preregister "SAFE2 deployed with PP2 has 0 blow-ups and 0 degraded runs in X, H and L" on fresh seeds 216-235. SAFE2 runs only (PP2 is evaluated from the same run): 60 runs, about 7-9 T4-hours.
- A larger TRC run is not justified.

Seeds 216-235 are still free (NEXT_STEPS.md has the D1 note).

## D4: weak-device compute (session iitb-6b, CPU pass finished)

Status: CPU pass done. The GPT-2 test is waiting on the user's GPU go-ahead (about 14 T4-h). Nothing committed. Seed block 400-499 recorded.

- Finding: per-step compute for weak devices is dominated by the forward pass and LM head. Full depth costs only 30% of their steps; LoRA rank changes compute by <1% (Lean: `Audit.D4.cost_*`). COVER's real cost to a weak device is upload: 6x top-only (1.475 vs 0.246 MB per report).
- Proposed: **COVER-clip-r4**. Weak devices train and upload only the first 4 of 8 LoRA-B columns; the server averages each column over the clients that reported it. Halves their upload at the same compute. CPU GPT-2 diagnostic: those columns hold 93% of the weak clients' heterogeneity energy in X. Prediction is a cost saving, not an accuracy gain.
- Math: per-direction bias-vs-noise inclusion rule. Algebraic core in Lean (8 theorems, standard axioms). The random-effects expectation part is numeric only (Monte Carlo within 3%).
- Files: `research/d4/` (theory.md, prereg_d4_draft.md, fedlora_d4.py + test, cost/toy/diagnostic outputs), `lean/Audit/D4.lean` (+ entries in `Audit.lean`, `Axioms.lean`, `STATUS.md`), WORKLOG and NEXT_STEPS entries.

### D4 recommended run (needs user approval)
- GPT-2 test of COVER-clip-r4 per `research/d4/prereg_d4_draft.md`, about 14 T4-h. Finalise and freeze the prereg before launch.

## Housekeeping
- `lean/Audit.lean`, `lean/Audit/Axioms.lean`, `lean/STATUS.md` were edited by both the D1 and D4 sessions: they need ONE joint commit (check that `lake build Audit` and `lake env lean Audit/Axioms.lean` pass with both D1Trc and D4 imports present before committing).
- Commit as jemin-023 (`Jemin Morabiya`), no Claude trailer.
- Other new uncommitted files: `PS_COVERAGE_REVIEW.md`, `PS_TEAM_PLAN.md`, `research/d1/`, `research/d4/`, `research/REPORTS_D1_D4.md`.

## Suggested run order (cheapest first)
1. D1 (a): missing FedAvg-n L seed (~10 min) to complete LM9 P4-L.
2. D4 GPT-2 test (~14 T4-h), already in progress/awaiting go-ahead.
3. D1 (b): SAFE2+PP2 stability preregistration on seeds 216-235 (~7-9 T4-h).
