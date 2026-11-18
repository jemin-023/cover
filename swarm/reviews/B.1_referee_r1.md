# Referee review, round 1 — claim B.1 (prover-2). Verdict: SIGN-AFTER-FIXES
(Transcribed by the Conductor from the referee's hand-back message of 2026-11-17 ~05:20; the referee could not write
its own report file. Wording condensed by the referee; scripts in `swarm/referee/scripts/`.)

The M0 proof checks out line by line; no counterexample to the theorem as stated. Required fixes:
1. **A1 is a model restriction, not knowledge "granted" to the server.** Curvature is deterministic, so heterogeneity
   lives only in the linear terms (the linear-tilt case of 07 Thm 7.1′). The claim "drop A1, the bound remains valid"
   (proof l.187–188, statement l.32) is FALSE. Counterexample `scripts/b1_random_H_leak.py`: if cross-block curvature
   carries the sign of the lower offset, two broadcasts reveal it exactly; claimed floor π², achieved error 0.
   Relate B.1 to 7.1′ in the novelty record.
2. **The bound is a Bayes risk averaged over a prior on clients.** GPT-2's five domains are fixed, so a rule tuned to
   them can beat it on X without contradicting the theorem. The headline must say so.
3. **D2 cannot lower-bound r.** Its ridge errors are upper-type proxies, so no positive GPT-2 floor follows. The τ²_low
   row says "measured" but it is start-point only, a 5-client dispersion (0.8× the random-effects τ²), and in the
   sketch="all" basis while A5 needs "reach". Hyperparameter tuning on held-out F_π (includes weak clients' loss) is
   a ≤ 2-bit side channel.
4. **Non-vacuity is not established.** V_W ≈ 0.30–0.38 against ‖∇_ℓF_π(0)‖² ≈ 1.9 is non-vacuous only if r ≈ 1, which
   nothing certifies. The loss-unit floor needs λ_max, unmeasured.
5. **"COVER: no floor" (statement l.66–67, proof l.87–88) is misleading.** COVER has its own floor from targeting the
   reweighted objective (0.065 in M0).
6. **Part E "total leak" overstated.** The sketch uses only 8 noisy sequences per client. Headline must say B.1 covers
   M7 (sketch="reach") and the small net, not LM2's M1–M5.
7. Minor: under noise, tightness shown only numerically; B1.1(i) reading needs a scope note; Remark B.1-N stays SKETCH.
