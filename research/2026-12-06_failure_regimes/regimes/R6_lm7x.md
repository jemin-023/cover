# R6 (W19): the LM7 Q/L extension rows, analysed for the first time [existing GPT-2 rows]

`scripts/p2_lm7x.out`. Rows: `code/results/lm/lm7x_wL0.jsonl` (seeds 140–149, laptop bf16), paired per seed. The
original LM7 Q/L rows (seeds 130–139, same laptop) are pooled as a descriptive secondary. LM7's Q/L were secondary
with no pass rule, so all of this is exploratory. The arm is **COVER-clip**, not SAFE2.

| claim | seeds 130–139 (in README) | seeds 140–149 (new) | pooled 20 |
|---|---|---|---|
| Q: PP2 − plain, COVER-clip | −0.0098, 10/10 | **+0.0073 mean, 5/10** (median +0.0001) | HL −0.0058, 15/20 |
| Q: COVER-clip − FedNova-clip | +0.010, 1/10 | +0.413 mean (1 blow-up, seed 148), median +0.010, 1/10 | HL +0.008, 2/20 |
| L: COVER-clip − FedNova-clip | −0.124, 8/10 | −0.090 mean, median −0.159, 7/10 | HL −0.151, 15/20 |
| L: COVER-clip D1 (blow-ups) | 2 | 3 | **5/20** (FedNova-clip 1/20) |

**Verdict.**
- The README line "PP2 deployment −0.0098 vs COVER-clip (10/10)" in Q **does not replicate**. It should become
  "pooled 20 seeds: HL −0.006, 15/20 (exploratory)". This confirms the 3 Dec audit (#2).
- The L result for COVER-clip weakens: 15/20 wins, 5/20 blow-ups.
- Both are about the superseded COVER-clip arm. SAFE2 in LM9 L has 0 D1 and −0.175 vs FedNova-clip, 20/20.

**Consequence.** Replace README lines 50–51 with the pooled numbers. Cite LM9 (SAFE2) for L.
