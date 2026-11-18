# Referee review, round 1 — claim E.R4 (prover-2). Verdict: SIGN-AFTER-FIXES
(Transcribed by the Conductor from the referee's hand-back message of 2026-11-17 ~05:20.)

1. **R4.2 upper bound is not tight.** n=3, uniform weights, other norms (1e-3, 1), c=2: true worst case 1.333 = the
   lower bound; claimed upper bound 2.665. Reporters below c·M_lo never change. The 0.9994 search result comes from
   random weights that test only the attained term.
2. **"Clipping cannot restore the availability weights" (R4.5) is unproven and false in general**: clipping a
   large-norm client 0 lowers its weight.
3. **"Noisier reports are shrunk more" (R4.6) needs γ monotone in the noise level** — unproven (Monte Carlo monotone in
   6 cases, `scripts/gamma_monotone.py`).
4. **First-order assumption fails at η·a = 8**: client 0's 40-step path saturates, so the step channel reverses; use the
   exact M0 form.
5. **State which sense of R4 is proved.** The per-round cap holds only when n ≥ 3. P(n ≤ 2) = 0.094 / 0.289 (verified),
   the very rounds where amplified 1-step reports get weight ½. The availability channel (client 0 at 1.49× its target
   weight) is quiet dominance by the data-rich device under `00_problem`'s reading.
