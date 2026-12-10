# R3 (P3): strong clients drop out (dropout bursts) [toy only]

**Prediction (PHASE1 §5, before the run).** When the strong clients drop out, SAFE2 gets degraded runs well above 0,
and more than FedNova-clip.

**Test.**
- `scripts/p3_dropout.py` (full budgets 40/20/10/4/2) and `scripts/p3_demo_budgets.py` (Compose demo budgets
  8/4/2/1/1). Setting from R0 step 2, seeds 2100–2199.
- Server steps as deployed on GPT-2 in world X (LM9 rows):
  - SAFE2 and COVER-clip (1.0, 0.5);
  - FedNova-clip (TOP) (0.3, 0.5);
  - FedAvg-n (1.0, 0.0).

  "TOP@1" is FedNova-clip at (1.0, 0.5), the setting of the first run.
- Explosive = the per-round F exceeds 2×F(start). dF = paired change in final F against the no-burst run.

| scenario (full budgets) | FedNova-clip (0.3, 0.5) | TOP@1 | COVER-clip | **SAFE2** | FedAvg-n |
|---|---|---|---|---|---|
| no burst, explosive | 0 | 2 | 17 | 0 | 0 |
| clients 0–2 absent r1–3 | 1 | 80 | 98 | 1 | 0 |
| clients 0–2 absent r15–17: explosive, dF q90 | 0, +3 % | 37, +7.5 % | 90, +122 % | 1, +10 % | 0, +1 % |
| clients 0–2 absent r15–22: explosive, dF median, q90 | 0, +5 %, +21 % | 56, +14 %, +762 % | 99, +851 % | **4, +3 %, +71 %** | 0, 0 % |
| only client 4 present r15–22 | 0, +4.6 %, +11 % | 53 | 98 | **6, +25 %, +217 %** | 0 |
| weak 3–4 absent r10–19 | 0, 0 % | 2 | 16 | 0, **−13 %** | 0 |

| scenario (demo budgets 8/4/2/1/1) | FedNova-clip | COVER-clip | SAFE2 | FedAvg-n |
|---|---|---|---|---|
| no burst | 0 | 0 | 0 | 0 |
| clients 0–2 absent r15–17: explosive, dF median | 0, −1 % | **2, +7.4 %** | 0, +0.6 % | 0 |
| only client 4 present r15–22: explosive, dF q90 | 0, +14 % | 15, +40 % | 0, +71 % | 0 |

**Verdict: prediction partly right.**
- Against FedNova-clip **at its deployed step (0.3, 0.5)**, SAFE2 is *not* more stable. Short bursts are a tie
  (1 vs 0 explosive). Long weak-only stretches give SAFE2 a heavier tail: q90 +71 % vs +21 %, and +217 % vs +11 % with
  only client 4. SAFE2's median degradation is similar or smaller.
- The first run's claim ("SAFE2 is the most stable clipped arm") came from giving FedNova-clip the harsher step
  (1.0, 0.5). It is withdrawn.
- SAFE2 is far more stable than **COVER-clip**, which explodes on 90–99/100 on full budgets. The trust region does
  that work.
- Naive FedAvg-n is immune: it does not amplify short local runs.
- Removing the weak clients for 10 rounds *helps* SAFE2 here (−13 %): their full-depth reports add noise early.

**Transfer.** This is a server-rule question, so the toy is fit for it (R0). The magnitudes are toy-specific. On
GPT-2, FedNova-clip never blew up in any campaign, which is consistent with the deployed-step rows above.

**Consequences.**
1. **Demo.** The Compose demo runs COVER-clip, and M4 is not merged.
   - On the demo budgets the strong-kill risk is small in the toy: 2/100 explosive, +7 % median.
   - It is still the most fragile arm, and the demo also has short sequences and few rounds, which the toy does not
     model.
   - Dry-run a strong-node kill on the demo profile before the finals. Prefer M4 (SAFE2 in Flower) if it lands in
     time.
2. **Deck answer.** "What if the strong nodes go down?" Short outages are absorbed. A long stretch where only weak
   devices report degrades SAFE2's worst runs more than FedNova's.
   - Untested fix: hold or shrink the server step when ≤ 1 client reports.
3. **GPU check (optional, ≈ 1.2 T4-h, `prereg_drafts/G3_strong_burst.md`).**
