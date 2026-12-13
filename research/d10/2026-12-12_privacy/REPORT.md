# D10 report: COVER-SA, COVER under secure aggregation (2026-12-13)

Status: BAR MET (13 Dec) with a preregistered partial negative: G1-G6 pass at the full 20 seeds, G7 fails. Lean v4 built (rc 0, standard axioms only).
Saved by the orchestrator from the D10 agent's hand-back (the agent could not write this file). Full text: COVER_SA.md section 5.

## Defence
COVER-SA runs the deployed COVER-rtr2-r0-clip under secure aggregation. The clip median and the round-0 trust-region minimum
come from bisection on secure sums of 1-bit counts #{k: |y_k| <= x}. The 226 MB per-client init upload becomes a range-finder
sketch built from 4 secure sums (17.4x smaller; the server sees only the sum).

## Numbers
1. Utility cost on GPT-2: +0.0004 nats (one-sided 95% upper bound +0.0024, target <= +0.02) [preregistered, interim n=10/20, G1 PASS].
   Order statistics exact; range-finder overlap with exact top-8 = 0.988. Small net: COVER-SA = COVER bit for bit over 40 seeds [preregistered, passed].
2. Domain of a client's data (chance 0.2): GPT-2 own report 0.966; one round's secure sum 0.278; cross-round differencing 0.923.
   Small net 0.892 / 0.264 / 0.944. [preregistered; GPT-2 interim G3/G4/G5 PASS]. SecAgg hides who sent what within a round, not across rounds at K=5.
3. Membership, COVER weak clients (batch AUC, per-client -> SecAgg view): client 3 0.732 -> 0.696; client 4 0.873 -> 0.854 [preregistered, interim, G6 PASS].
   vs FedAvg-n client 4 (SecAgg view): 0.854 vs 0.563; TPR@1%FPR 0.220 vs 0.021 [exploratory]. COVER's weak clients are more exposed (full-depth one-step updates).
4. Released-model membership attack: client 0 AUC 0.801 (FedAvg-n 0.911); G7 (<= 0.60) FAILS [preregistered, interim, failed]. Needs DP, not SecAgg.
5. Init-sketch membership AUC 0.85-1.00 (per-client view), 0.67-0.80 (secure-sum range finder) [exploratory].
6. Lean: lean/Audit/D10SecureClip.lean, 18 theorems, standard axioms only [proved, Lean]; built as a single module on a Kaggle CPU kernel;
   a v4 rebuild on pandeyysurabhi/iitb-d10-lean was pushed 03:25. Full `lake build Audit` not yet run.

## Judge-ready sentence
"COVER-SA runs COVER under secure aggregation at no measurable cost (+0.0004 nats on GPT-2), arithmetic core checked in Lean. It cuts the
server's single-round attribution of a client's domain from 97% to 28%. It does not protect against cross-round differencing (92%),
membership leakage from the released model (AUC 0.80 for the largest client), or a malicious server. COVER's small clients are more exposed than under FedAvg."

## Round 2
1. Fetch iiitpune/iitb-d10-k2 when COMPLETE: `--file-pattern "^d10s?_.*\.jsonl$"` into a new dir, copy to code/results/lm/d10/, run analyze_sa_gpt2.py for the 20-seed verdict.
2. Full lake build Audit. 3. DP-noised COVER-SA arm for released-model leakage. 4. Cap weak-client contribution / participation masking. 5. More clients per secure sum for the init sketch.

## Final result: GPT-2, 20 fresh seeds 341-360 [preregistered] (research/d10/2026-12-12_privacy/final_analysis.txt)
- G1 PASS: COVER-SA - COVER = +0.0003 nats (one-sided 95% upper bound +0.0023, target <= 0.02).
- G2 PASS: bisection order statistics exact (deviation 0); range-finder overlap 0.9865.
- G3 PASS: per-client view domain inference 0.979. G4 PASS: single-round SecAgg attribution 0.276 (drop 0.703). G5 PASS: cross-round differencing 0.949.
- G6 PASS: weak-client membership AUC per-client vs SecAgg view: client 3 0.750 -> 0.711 (p 6e-6), client 4 0.857 -> 0.830 (p 0.0036).
- G7 FAIL: released-model membership AUC per client, COVER [0.795, 0.608, 0.57, 0.517, 0.52]; max must be <= 0.60. FedAvg-n client 0: 0.906.
- [exploratory, descriptive] COVER's small clients leak more than FedAvg-n (client 4 SecAgg-view AUC 0.833 vs 0.545); FedAvg-n leaks more for the big client (client 0 0.552 vs 0.867).
- Lean: D10SecureClip v4 built on pandeyysurabhi/iitb-d10-lean, rc 0, 18 theorems on standard axioms; no sorry/admit/native_decide in the file. Full `lake build Audit` still not run (WSL cache stalled).
- Round 2 (optional, not needed for the bar): DP-noised COVER-SA arm for G7; weak-client contribution cap; more clients per secure sum for the init sketch.
