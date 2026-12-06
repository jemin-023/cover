# R3 (P3): strong clients drop out (dropout bursts) [toy only]

**Prediction (PHASE1 §5, before the run).** When the strong clients drop out, SAFE2 gets degraded runs well above 0,
and more than FedNova-clip.

**Test.** `scripts/p3_dropout.py`, setting from R0 step 2, seeds 2100–2199.
- Forced absence bursts.
- Explosive = the per-round F exceeds 2×F(start).
- dF = paired change in final F against the no-burst run of the same seed.

| scenario | FedNova-clip (TOP) | COVER-clip | **SAFE2** | naive FedAvg-n |
|---|---|---|---|---|
| no burst, explosive | 2 | 17 | **0** | 0 |
| clients 0–2 absent rounds 1–3 | 80 | 98 | **1** | 0 |
| clients 0–2 absent rounds 15–17 | 37 (dF q90 +7 %) | 90 (q90 +122 %) | **1** (q90 +10 %) | 0 |
| clients 0–2 absent rounds 15–22 | 56 (median dF +14 %) | 99 (+851 %) | **4** (+3 %, q90 +71 %) | 0 |
| client 0 absent rounds 15–19 | 2 | 30 | 0 (q90 +19 %) | 0 |
| weak 3–4 absent rounds 10–19 | 2 | 16 | 0 (median dF **−13 %**) | 0 |
| only client 4 present rounds 15–22 | 53 | 98 | 6 (median dF **+25 %**, q90 +217 %) | 0 |

**Verdict: prediction wrong in direction.**
- SAFE2 is the **most stable clipped arm** under strong-client dropout. The trust region absorbs the weak-only rounds,
  which blow up FedNova-clip and COVER-clip.
- What remains for SAFE2:
  - a long weak-only stretch degrades it (+25 % median loss, 6 explosive with only client 4 for 8 rounds);
  - client-0 absence gives a q90 of +19 %.
- Naive FedAvg-n is immune. It does not amplify short local runs by τ_eff/i_k.
- Removing the weak clients for 10 rounds *helps* SAFE2 here (−13 %). In this toy, weak full-depth reports add noise
  early, and their value only shows later.

**Transfer.**
- This is a server-rule question, so the toy is fit for it (R0).
- The toy has no saturation-driven curvature growth, and GPT-2's FedNova-clip never blew up in any campaign. The size
  of the TOP numbers is the least reliable part.

**Consequences.**
1. **Demo risk (before finals).** The Flower demo still runs COVER-clip (M4 not merged). Killing strong nodes on stage
   is exactly the COVER-clip failure case (90–99 % explosive in the toy). Either land M4 (rtr2-r0 in Flower) first, or
   kill only weak nodes on stage.
2. **Deck answer.** "What if the strong nodes go down?" SAFE2's trust region is the part that handles it. FedNova-style
   amplification without it is fragile. Disclose that long weak-only stretches still degrade it.
3. **GPU check (optional, ≈ 1.2 T4-h, `prereg_drafts/G3_strong_burst.md`).** One burst scenario on GPT-2, used seeds.
