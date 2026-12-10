# R4 (P4): one malicious weak client [toy only]

**Prediction (PHASE1 §5, before the run).** It hurts COVER and SAFE2 more than FedNova-clip, because full depth gives
it every block. The clip and trust region bound it but do not neutralise it.

**Test.** `scripts/p4_attack.py`, setting from R0 step 2, attacker = client 4 (the weakest device), seeds 2200–2299.
- Server steps as deployed (FedNova-clip (0.3, 0.5); TOP@1 = (1.0, 0.5)).
- "Honest loss" = the mean test loss of clients 0–3, paired with the no-attack run.
- "Raw pull" = displacement of the final model along the attacker's direction, in absolute units, comparable across
  arms.
  - The "pull" ratio in the output divides by each arm's own distance to the optimum, which favours FedNova-clip.
    Quote raw pull.

| attack | FedNova-clip (0.3, 0.5) | COVER-clip | **SAFE2** | FedAvg-n |
|---|---|---|---|---|
| scale ×5: explosive, honest loss median / q90 | 1, +0.1 % / +3 % | 36, +2.8 % / +45 % | **0, +0.2 % / +5 %** | 0, 0 % |
| sign flip | 0, +0.4 % / +2 % | 57, +3.7 % / +28 % | **20, +2.7 % / +18 %** | 0, 0 % |
| targeted push (3× honest norm): explosive, honest loss, raw pull | 0, +0.4 %, 0.30 | 53, +7.0 %, 2.00 | **7, +1.7 %, 1.92** | 0, 0 %, 0.01 |

**Verdict: prediction supported for direction attacks, refuted for scaling.**
- The clip handles scaling.
- A sign-flipping or targeted weak client does more damage under SAFE2 than under FedNova-clip:
  - **6.3× the raw pull** (1.92 vs 0.30);
  - 20/100 explosive runs vs 0 for a sign flip;
  - about 4–7× the median honest-loss change.
- Mechanism: under COVER the weak client votes on all blocks with weight 1/(number of reporters), not only on the top
  block, and the median clip limits only its norm.
- Naive FedAvg-n is immune: the weak client's data-size weight is 5 %.

**The trade-off.** COVER gives every device an equal voice so that no data-rich device can quietly dominate. A
data-poor malicious device gets the same equal voice.

**Transfer.** This is a server-rule question, so the toy is fit for it. The magnitudes are toy-specific. The earlier
GPT-2 attack checks covered DQ self-report lies, not SAFE2.

**Consequences.**
- Deck: COVER assumes honest-but-weak devices. A lying client is bounded by the clip and trust region, not
  neutralised. This matches the small-net strategic result.
- Untested fixes:
  - a centred clip around the previous aggregate (`02_math/05` item 4);
  - a leave-self-out cosine check (B report D3);
  - a cap on per-client cumulative pull.
- GPU probe drafted in `prereg_drafts/G4_attack.md` (≈ 1.8 T4-h).
