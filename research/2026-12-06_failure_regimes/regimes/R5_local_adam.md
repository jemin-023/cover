# R5 (P5): local AdamW instead of SGD [toy only]

**Prediction (PHASE1 §5, low confidence).** COVER's gain over top-only shrinks by at least half; fewer blow-ups.

**Test.** `scripts/p5_adam.py`, best calibration config (R0 step 1), seeds 2300–2305 for tuning and 2310–2359 for
evaluation.
- AdamW: no weight decay, fresh moments each round.
- Tuned jointly: server (η_s, β) and the Adam lr ∈ {0.003, 0.01, 0.03, 0.1}.

| world | SGD: SAFE2 vs top-only | Adam: SAFE2 vs top-only |
|---|---|---|
| X | −65.5 % (50/50) | **−46.4 %** (50/50) |
| S1 | +61.6 % (1/50) | +66.4 % (2/50) |

- Both arms are worse with Adam: X top-only 12.2 → 14.3, SAFE2 4.2 → 8.2.
- No explosive runs in any arm. The tuned server steps (0.3, 0.5) sit below the unstable range, so this run says
  nothing about stability.
- SAFE2's best Adam lr is at the edge of the grid (0.1). The Adam numbers may be held back by the grid.

**Verdict.**
- Direction right, size wrong: the gain falls by about 30 %, not "at least half".
- The alike-world cost does not get worse.
- Mechanism as predicted: Adam's normalised first steps make the weak devices' 1–2-step reports carry less magnitude
  information, which FedNova normalisation then mis-scales.

**Transfer: weak.**
- Toy quadratics with Adam say little about Adam on a transformer.
- `02_math/05` item 13: on the small net, local Adam made CHORUS ≈ FedNova. That is a related, harsher precedent.

**Consequence.** The deck states that COVER is specified and tested with local SGD; local Adam is untested on GPT-2.
- A GPU check is low priority before the finals.
- After the finals: a GPT-2 dev probe with AdamW at a tuned lr (≈ 1 T4-h), because most practitioners will try it
  first.
