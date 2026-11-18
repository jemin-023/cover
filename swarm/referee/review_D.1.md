# Referee review — D.1 (prover-1): stability of COVER as coded — round 1

**Version reviewed** (prover-1 may edit these files while working on C.5-CONV):
- `swarm/prover-1/D1_statement.md`, mtime 2026-11-17 04:48:02 +0530.
- `swarm/prover-1/D1_proof.md`, mtime **2026-11-18 20:39:11** +0530 (edited today).
- `checks/check_d1.py`, `.out`: 2026-11-17 04:36 and 04:38.

Cross-checked against:
- the falsifier's `explore_stab.out` and `explore_round1.md` (d);
- WORKLOG LM1/LM2 blow-up records;
- my own `algo_check.md` and `scripts/schedule_lm2.py`;
- the exact-M0 regime used in `review_C.4.md`.

Referee scripts, in `swarm/referee/scripts/`:
- `d1_ms_check.py` → `.out`: independent η_s\* recomputation and iff check.
- `d1_seed_excursion.py` → `.out`: D.1's model on the actual LM2 schedules.

## 0. Claim in one line
Along a direction v that all clients share (exact M0 with drift, noiseless along v for the clip statements), D.1 claims four things:
- **(a)** COVER multiplies an a-step report by τ_eff/a.
- **(b)** The scalar heavy ball with i.i.d. random gain α_tA_t is mean-square stable iff η_s < η_s\*(x, β), with a closed form for η_s\*.
- **(c)** Finite-time excursion probabilities are exact products over independent rounds.
- **(d)** Heuristically, this accounts for the GPT-2 pattern: unclipped undamped COVER diverges, the damped step is stable, the clipped undamped step has rare excursions, and FedNova is stable.

## 1. Verification

**(a) Amplification factor: correct.** delta = −lr·τ_eff·Σw y with y = −raw/(lr·steps) gives τ_eff Σ w raw/a. This matches `algo_check.md` and ALGO addendum item 3.
- At x = 1, φ_a(1) = 1/a.
- The example configuration R = {0, 4} with a₄ = 1 has P = 0.238·0.1023·0.208·0.4656 = 0.00236 and α_tA_t = 15.2·0.5125 = 7.79.
- I recomputed every factor from the code's law. The P(report) values of clients 1–3 are 0.8977, 0.792 and 0.5344.

**(b) MS region: correct, reproduced exactly.**
- *Sufficiency* is A1.M0 Lemma 7 in the scalar case. I signed A1.M0 and confirmed (d) to 7 digits in `review_A1.M0.md`.
- *Necessity* by the renewal identity u_t = ẽ_t² + cΣg²u_s is correct:
  - The cross terms vanish because w_s = −α(A_s − Ā)e_s is a martingale difference.
  - Summing over t requires γ_1 < ∞, i.e. mean stability, which part (i) handles separately.
  - Σẽ² ≥ e_0² > 0 makes the inequality strict.
- The η_s form follows algebraically. I checked the substitution αĀ = η_s m_1, α²Var A = η_s² v_1.
- **Independent recomputation** (`d1_ms_check.out`) uses prover-3's `step_sequences` law, not prover-1's `law.py`. Every entry of the statement's table is reproduced to the printed digits, e.g. COVER 1.29/1.65/0.95 at x = 0.25 and FedNova-low-clip 1.83/1.92/0.72 at x = 1.5.
- "Stable iff η_s < η_s\*" is confirmed at all 60 table points: the spectral radius of the exact 3×3 second-moment map crosses 1 between 0.999η_s\* and 1.001η_s\*.

**(c) Exact formula: correct.** From rest, e_{t+1} = (1 − α_tA_t)e_t for every β, and rounds are independent. I did not re-run the 20 000-path table. My per-seed check (§2) uses the same recursion.

## 2. Consistency with the evidence

**Falsifier's `explore_stab.out` ("blow-up iff mean radius > 1; clip never moves the edge; no stochastic blow-up regime in M0") is consistent with D.1, not a contradiction.**
- The falsifier ran lr0 = 0.05 with curvatures ≤ 1, so x ≲ 0.05.
- There φ_a(x) ≈ x for every a: there is no amplification and κ_A = v_1/m_1² → 0. D.1's MS edge then coincides with the mean edge. `d1_ms_check.out` at x = 0.05: 3.75 vs 3.78 (β = 0) and 5.53 vs 5.68 (β = 0.5).
- The clip is also inert there: COVER and COVER-clip are identical at x = 0.05.
- The two edges separate only for x ≳ 0.25. At x = 1, β = 0.5 the MS edge is 0.49 against a mean edge of 1.06.
- The two analyses therefore cover different x. The statement should say this explicitly and cite `explore_stab.out` as the x → 0 check.

**Actual LM2 schedules (`d1_seed_excursion.out`).** I ran D.1's scalar noiseless recursion (clip at 2× median, (1, 0.5), x_t = x_0/(1+t/20)) on the participation draws that `fedlora.run` makes for seeds 70–79.
- **COVER-clip.** At x_0 = 1 and 1.5 the model's largest peak |e|/|e_0| is on **seed 75**: 14× and 21×, against ≤ 5× for every other seed. Seed 75 is the only COVER-clip blow-up observed in LM2 (X, F_π 5.83 at round 10). The configuration is the one D.1 names: round 1 has R = {0, 4} with client 4 running one step (`schedule_lm2.py`).
- **COVER-ckpt-clip (ρ = 0.521).** Model peaks rank seed 75 (49–110×) first, then 76 (3.4–5.7×) and 79 (2.3–3.3×). Observed blow-ups were 73, 75 and 79. That is 2 of 3 hits, one miss (73, model peak 1.0) and one false alarm (76).
- This is real, though post-hoc (n = 10), support for (d). It is stronger than the "order of magnitude" the statement claims, and should be added to (d) as a retrodiction, not a prediction.

**Not explained by the model (add to "does NOT claim"):**
1. **Participation schedules are world-independent** (same seed → same draws in X, H and S1). The model therefore predicts a seed-75 excursion in all three worlds unless x differs by world. LM2 saw it only in X. So D.1 needs x_X ≳ 1 > x_H, x_S1. That is unmeasured, though plausible: X's lower blocks would be sharper.
2. **Platform hair-trigger.** WORKLOG LM1 item 5: the same seed (60, X, unclipped COVER) blew up on the T4 (fp16) and not on the laptop (bf16). In the noiseless linear model the gain sequence and hence the excursion are fixed by the schedule. Numerics cannot flip it. A platform-dependent trigger means the real threshold sits near a nonlinearity (loss growth, fp16 overflow or loss-scale) that the model lacks.

**Cross-track inconsistency of the curvature scale (important for C.1/C.4/C.5).**
- D.1's account needs **x_0 = η_0h ≈ 1–1.5**, i.e. h ≈ 5–7.5 at η_0 = 0.2.
- prover-3's GPT-2 mappings (C.1 T = 40, C.4 X/H/S1) use **h = 0.6**, i.e. x_0 = 0.12. In that regime D.1 predicts no amplification-driven excursions at all (MS edge ≈ mean edge ≈ 2–4).
- Both values are unmeasured (A2.M0 R1.7). They cannot both be the GPT-2 regime.
- If D.1's account is right, the M0-lin transients of C.1/C.4 are in the wrong regime. At x_0 ≈ 1 the 40-step client essentially solves its local problem every round, and M0-lin is meaningless there.
- The package needs one curvature scale, used everywhere, or every downstream number must be reported as a sweep over h (cf. `review_C.4.md` §8 item 6).

## 3. Defects
1. **"The MS threshold is set by the size of the most amplified configurations, not by their frequency" (S (b)) is overstated.** For β = 0, η_s\* = 2E A/E A². Rare configurations enter through p·X², so frequency matters.
   - The toy with "A ≈ 0 otherwise" is degenerate.
   - With the GPT-2 law, the single configuration {0, 4}, a₄ = 1 contributes p·X² = 0.00236·7.79² = 0.14 to E[(αA)²] at x = 1.
   - Suggested wording: "set by the second moment E[A²], to which rare highly amplified configurations contribute p·X²".
2. **MS-instability is not pathwise divergence.** At the LM2 operating point (COVER-clip, (1, 0.5), x = 1) the model is MS-unstable (η_s\* = 0.79 < 1), yet the median |e_T/e_0| = 2e-5 (the prover's own table): trajectories converge almost surely and E e² diverges through rare excursions.
   - The statement should say so in (b).
   - It should then point to (c) for the pathwise question, which is what a "blow-up" is. Otherwise readers will take (b) as a blow-up threshold, as the falsifier did.
3. **Noise is excluded from (c)–(d)** (A9, σ = 0 along v), and so is heterogeneity along v. Say whether the excursion probabilities can only rise with noise, or leave it open. In the linear model noise adds an independent forced term, so the peak ratio is unchanged in distribution only when e_0 dominates.
4. **(d) evidence.** Add the per-seed retrodiction (§2), the world-independence and platform caveats, and the fact that COVER-ckpt-clip and reach-sketch blow-ups (3/10 and 1/10) belong to the same account. Seed 75 is common to all three arms.
5. **Version drift.** The proof was edited on 2026-11-18 20:39 (after the statement, 2026-11-17). Before signing, the Scribe must diff the two for consistency. This review is of the versions with the mtimes above.

## 4. Verdict
**SIGN-AFTER-FIXES (minor).**
- (a), (b) and (c) are correct and independently reproduced: the table matches exactly and the iff holds at 60 of 60 points.
- (d) is honestly labelled HEURISTIC. It is better supported than claimed (seed-75 retrodiction), but it rests on x_0 ≈ 1–1.5. That is unmeasured and contradicts the h = 0.6 mapping used in C.1/C.4; the Conductor must resolve this across tracks.
