# R4 (P4): one malicious weak client [toy only]

**Prediction (PHASE1 §5, before the run).** It hurts COVER and SAFE2 more than FedNova-clip, because full depth gives
it every block. The clip and trust region bound it but do not neutralise it.

**Test.** `scripts/p4_attack.py`, setting from R0 step 2, attacker = client 4 (the weakest device), seeds 2200–2299.
- "Honest loss" = the mean test loss of clients 0–3, paired with the no-attack run.
- "Pull" = how far the final model moves along the attacker's chosen direction, in units of the arm's own distance to
  the optimum.

| attack | FedNova-clip (TOP) | COVER-clip | **SAFE2** | naive FedAvg-n |
|---|---|---|---|---|
| scale ×5 (claims 1/5 of its steps): explosive / honest loss median, q90 | 14 / +0.1 %, +12 % | 36 / +2.8 %, +45 % | **0 / +0.2 %, +5 %** | 0 / 0 % |
| sign flip | 2 / +0.9 %, +9 % | 57 / +3.7 %, +28 % | **20 / +2.7 %, +18 %** | 0 / 0 % |
| targeted push (3× honest norm) | 12 / +0.9 %, pull 0.06 | 53 / +7.0 %, pull 0.57 | **7 / +1.7 %, pull 0.55** | 0 / 0 %, pull 0.00 |

**Verdict: prediction supported for direction and sign attacks, refuted for scaling.**
- The clip handles scaling: a scaled report is just capped.
- A **sign-flipping** or **targeted** weak client gets far more leverage under SAFE2 than under FedNova-clip:
  - 9× the pull along its direction (0.55 vs 0.06);
  - 20/100 explosive runs against 2/100 for a sign flip.
- Mechanism: under COVER the weak client votes on all blocks with weight 1/(number of reporters), not only on the top
  block, and the median clip limits only its norm, not its direction.
- **Naive FedAvg-n is immune here**, because the weak client's data-size weight is 5 %.

**The trade-off.** COVER's answer to "a data-rich device can't quietly dominate" is to give every device an equal
voice. A *data-poor malicious* device gets the same equal voice. That is the other side of the R4 requirement.

**Transfer.** This is a server-rule question, so the toy is fit for it. The magnitudes are toy-specific. The earlier
GPT-2 attack checks (direction #2) covered DQ self-report lies, not SAFE2.

**Consequences.**
- Deck: state the trade-off and the threat model. COVER assumes honest-but-weak devices. Byzantine robustness is out
  of scope, and its stated defences bound but do not neutralise a lying client (consistent with the strategic-client
  result on the small net).
- Possible fixes, all untested:
  - direction-aware clipping: centred clip around the previous aggregate (`02_math/05` item 4);
  - a leave-self-out cosine check (B report D3);
  - capping per-client cumulative pull.
- GPU probe drafted in `prereg_drafts/G4_attack.md` (≈ 1.8 T4-h).
