# Dropout research, Phase 1: what is already shown, what is not, predictions (2026-12-09)

PS phrase under test: "training stays **stable** even when devices **drop out mid-run**" (H5) and the stretch goal
"simulate node dropout mid-training" (SG1). `PS_COVERAGE_REVIEW.md` rates both PARTIAL.

Everything here is about **COVER** as deployed: SAFE2 = `COVER-rtr2-r0-clip` at server step (1.0, 0.5), deployed with
PP2. Baselines: FedNova-clip at X's tuned step (0.3, 0.5) (best-step rule, R7 `x0` check) and naive FedAvg-n (1.0, 0.0).

## 1. What the repo already shows (verified against the files, not re-run)

| evidence | what it covers | source |
|---|---|---|
| random availability 1/.9/.8/.6/.5 and mid-round crashes 0/5/10/30/30 % in **every** GPT-2 run | i.i.d. per-round dropout; crashed clients' partial work is used (FedAvg-n drops it) | `code/lm/fedlora.py` header |
| world L: weak client 4 (code) leaves for good at round 15 | one **weak** client, permanent | `fedlora_dc.WSPEC["L"]` |
| LM9 L (d1, 20 seeds): SAFE2 0 D1; beats FedAvg-n 19/19 (1 FedAvg-n seed missing, so P4-L formally FAIL) | stability + gain under a weak departure | WORKLOG 2026-12-04 |
| SAFE2+PP2 tail in L flat (0.023 → 0.027) | deployed model is not oscillating in L | `research/d1/lm9_stability.txt` |
| R3 toy: strong clients 0-2 absent 3 or 8 rounds | SAFE2 ties FedNova-clip on short bursts; heavier tail on long weak-only stretches (q90 +71 % vs +21 %) | `research/2026-12-06_failure_regimes/regimes/R3` [toy only] |
| Flower: `dropout_check.py` kills client3, PR #15 (fast dropout + rejoin) merged | the demo survives a weak-node kill | `code/fl/README.md` |
| 06_early_departure: no memoryless rule keeps a departed client's unique data fitted (Remark 6.1) | the **fit** question, separate from stability | `02_math/06` |

## 2. What is not shown (the gap)

1. **A strong or data-rich device dropping out** on GPT-2. Every GPT-2 departure is the weakest client. Judges will
   ask about the strong node; the toy (R3) says that is exactly where SAFE2 is most exposed.
2. **Weak-only stretches.** With 1–2 reporters the in-round clip (2 × median) is vacuous, and a lone weak report of
   s steps is scaled to tau_eff = 15.2 steps' worth (amplification tau_eff / s, up to ~15× for the code client's 1–2
   steps). Only the robust trust region stands between that and the model. Never measured on GPT-2.
3. **Rejoin.** SAFE2's trust-region reference is the median of the last 5 stored update norms. A stretch of small
   updates shrinks it, and the region redescends outside c·ρ, so a returning strong client's report may be throttled.
   Recovery speed after a rejoin is unmeasured.
4. **Several devices leaving at once** (mass departure) and a **high-churn fleet** (every device at 50 %
   availability, 30 % crash rate).
5. **The time course.** Final-loss tables say nothing about the loss *during* an outage. "Stays stable" is a statement
   about the trajectory, so we need per-round traces.

Out of scope here: keeping a departed client's unique data fitted after it leaves for good. That is 02_math/06's
question (function-space exit memory), it is not "stability", and no deployed arm has memory. We report the
departed client's own loss honestly, separately from the stability readout.

## 3. Definitions used in this study

- **Event**: a forced absence applied to the presence mask **after** the usual availability / crash draw (so the
  random streams stay paired with the no-event run of the same seed).
- **Stable run**: no D1 (an eval mark above the untrained loss, LM9's definition) and finite everywhere.
- **Event cost dF**: final F (mean per-client CE, last 4 marks) of the event run minus the no-event run, same seed,
  same arm, same hardware. Read on the plain iterate and on PP2.
- **Survivor cost**: the same paired difference restricted to the clients that are present at the end of the run
  (the departed client's own loss is reported separately).
- **Spike**: the largest per-round trace value (GPT-2: cheap per-round eval on a fixed 48-block test subset per client)
  minus the event-free run's value at the same round.

## 4. Scenarios

Rounds are 0-based, T = 40, event start 15 (as world L).

| id | event | question |
|---|---|---|
| none | — | paired reference |
| S3 | clients 0-2 absent rounds 15-17 | short outage of every strong device |
| S8 | clients 0-2 absent rounds 15-22 | long weak-only stretch (R3's worst case) |
| D0 | client 0 (strongest, most data) leaves for good at 15 | strong permanent departure (mirror of L) |
| D4 | client 4 leaves for good at 15 | = world L (anchor) |
| DM | clients 0, 1, 2 leave for good at 15 | mass departure, only weak devices remain |
| RJ | client 0 absent rounds 15-24, back at 25 | rejoin after a long absence |
| CH | availability 0.5 and crash 30 % for every client, all run | high-churn fleet |

## 5. Predictions (written before any toy or GPT-2 run of this study)

- **P1 (S3)**: no arm destabilises; SAFE2's median dF within ±5 % of FedNova-clip's. (R3 says tie.)
- **P2 (S8)**: SAFE2 has a heavier dF tail than FedNova-clip (q90 larger), but no D1 on GPT-2.
- **P3 (D0)**: every arm loses client 0's domain (news) — dF > 0 for that client in all arms; survivor cost ≤ 0
  (the survivors gain the steps client 0 used to pull). SAFE2 stable.
- **P4 (DM)**: the hardest case for SAFE2 (only amplified weak reports for 25 rounds). Prediction: SAFE2 survivor
  cost worse than FedNova-clip's in the tail; still no D1 on GPT-2 because the trust region bounds every step.
  FedAvg-n is least affected in relative terms (it never amplifies), but it starts from a worse place.
- **P5 (RJ)**: the trust region binds in the round client 0 returns in ≥ 30 % of SAFE2 runs; the trace is back
  within 0.02 nats (GPT-2) of the event-free run ≤ 5 rounds after the return.
- **P6 (CH)**: SAFE2 has no D1; its paired cost vs the standard fleet is smaller than FedAvg-n's (FedAvg-n throws
  away crashed work).
- **P7 (all)**: SAFE2 still beats FedAvg-n in every scenario in X (P4-X margin −0.47 is large).
