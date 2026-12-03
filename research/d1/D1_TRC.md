# D1 (stability): temporal reference clip (TRC) for COVER, the LM9 stability audit, and PP2 as a stabiliser

Status: exploration (2026-12-04). Nothing here has been run in a confirmatory way on GPT-2.

## 0. What LM9 says about stability (fetched from d1 on 4 Dec, analysed in `research/d1/lm9_res/lm9_analysis.txt`)
- SAFE2 = COVER-rtr2-r0-clip had **0 blow-ups (D1) in 80 runs** (X/H/L/S1 × 20 seeds, fresh seeds 170-189). COVER-tr2-clip
  had 3, and FedAvg-n had D1 flags on 17/20 X and 15/19 L seeds.
- P1-X still FAILS as preregistered, because of one degraded run (D2): X seed 175, F 2.907 against an arm median of 2.8195
  (+0.087 > 0.08). That run was still 0.085 better than FedNova-clip on the same seed. The trace shows late transients:
  the trust region binds at rounds 27 and 30 (|u| 0.77 and 1.25 against a cap of 0.48), and weak client 3's test CE jumps
  1.86 → 2.67 at the round-29 eval.
- P4-L FAILS only because the data are incomplete: 1 FedAvg-n L seed is missing, while SAFE2 wins 19/19.
- Post-hoc, descriptive (`lm9_stability.txt`): the PP2 deployment of SAFE2 has 0 D2 flags in all 4 worlds and a smaller
  upper tail (max − median F: X 0.087 → 0.027, H 0.029 → 0.020, S1 0.053 → 0.038, L 0.023 → 0.027), with lower median F.
  The residual instability is round-to-round oscillation of the last iterate, not divergence.

## 1. Mechanism (from LM8, WORKLOG 2026-11-27)
COVER gives weak clients 1-3 full-depth steps. FedNova divides their delta by a_k and multiplies by τ_eff. Strong
clients' local runs saturate (lr·h·s = 2-55 on GPT-2), so a short report, amplified ~τ_eff times, overshoots. The in-round
clip at κ·median is vacuous with ≤ 2 reporters (Lean `TrustRegion.clip_two_vacuous`). The server trust region (rtr2-r0)
caps the norm of the combined update but keeps its direction, and that direction is dominated by the overshooting report.

## 2. TRC (the report-level safeguard proposed here)
For each block l and round t, with in-round median report norm med:
`ref = median(stored_l[-5:] ∪ {med})`, `cap = min(κ·med, κ·ref)` (κ = 2), and each report is scaled by `min(1, cap/‖y‖)`.
The stored entry is `min(med, κ·ref)`. With no history, TRC is the plain in-round clip.

Lemmas. **L1-L4: Lean-verified** (`lean/Audit/D1Trc.lean`, standard axioms only, full `lake build Audit` OK on
2026-12-04). L5 is numerically checked only. All five are numerically checked in `check_trc_lemmas.txt` (200k random
cases, 0 violations).
- L1: cap ≤ κ·med and cap ≤ κ·ref; cap = κ·med when med ≤ ref (TRC never loosens the in-round clip, and equals it when the
  history is calm).
- L2: a clipped report has norm ≤ cap, for any number of reporters.
- L3: with two reporters a ≤ b, the in-round cap is ≥ b (never binds), but TRC scales b whenever b > κ·ref.
- L4: stored ≤ med (the reference comes down with the reports, so it cannot freeze above them), stored ≤ κ·ref, and
  ref ≤ B ⇒ stored ≤ κB.
- L5 (numeric only): if the window has ≥ 2 history entries ≤ B, numpy's median of the window plus one arbitrary med is ≤ B.
  So one inflated round cannot raise ref.

Not claimed: anything about loss, convergence or stability. Those are only measured (toy model, GPT-2 smoke).

## 3. Toy model (`toy_trc.py`, numpy; prereg `prereg_toy_trc.md`; outputs `toy_*`)
Quadratic clients with the COVER step allocation, FedNova normalisation, random availability and heavy ball. The toy
reproduces the GPT-2 pattern: at η = 0.12 COVER-clip blows up on 30/200 dev seeds and rtr removes all of them.
Mechanism-off checks: κ = ∞ gives TRC ≡ clip bitwise. With full availability (no few-reporter rounds) TRC ≈ clip (median F
3.65 vs 3.68).
Confirmation on toy seeds 1000-1999 (prereg rule fixed before running), η = 0.12, rtr+trc vs rtr:
- oscillation: paired median −0.89, wins 765/1000 (T1 PASS);
- q95 final excess: 26.0 vs 32.4 (T2 PASS);
- median paired dF: −0.71, wins 639 (T4 PASS);
- blow-ups: rtr+trc 1 vs rtr 7. **T3 (0 blow-ups) FAILS.**

Verdict as preregistered: **FAIL (T3)**. TRC cuts blow-ups (7 → 1, and 10 → 5 at η = 0.16) but does not remove them.

## 4. GPT-2 smoke (laptop RTX 4050, bf16, used seeds only, T = 40) — see WORKLOG for numbers
`run_trc.py` (does not edit code/lm). Mechanism-off: `~trcinf` (κ = ∞) is bitwise equal to SAFE2 (xent, per-client CE and
sg trace equal; `check_trcinf.txt`).

Results on seeds X 175/170/179/148/168 (`smoke_trc_X_pairs.txt`):
- Plain iterate: SAFE2+TRC − SAFE2 has mean −0.0073 and median −0.0029, 5/5 wins, range [−0.0215, −0.0016].
  Oscillation over the last 4 marks is lower on 5/5 seeds.
- PP2 (deployed) iterate: mean +0.0049, median +0.0002, 2/5 wins (seed 148: +0.027).
- TRC binds about 85 % of the time in rounds with ≥ 3 reporters. So it acts as a general extra clip, not as the
  few-reporter fix it was designed to be.

**Verdict:** TRC gives a small smoke-test signal on the plain iterate only, with nothing left after PP2. It does not
justify a GPU campaign. The supported stable configuration is SAFE2 + PP2.
