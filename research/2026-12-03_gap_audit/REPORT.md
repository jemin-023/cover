# COVER — gaps and flaws in the current research (audit, 2026-12-03)

**What this is.** Four research tracks ran in parallel and audited the project as it stands on `main` (491a0af). This
document synthesises them. The full track reports are next to this file:

| Track | File | Scripts and kept outputs |
|---|---|---|
| Evaluation design and statistics | `eval.md` | `scripts/eval/` |
| Method: dominance, stability, dropout | `method.md` | `scripts/method/` |
| Theory vs GPT-2; Lean and claim bookkeeping | `theory.md` | `scripts/theory/` |
| Prior art and novelty (web) | `priorart.md` | — |

**Ground rules this audit kept.**
- It is read-only on the repo apart from this folder.
- Every number is a CPU re-analysis of existing rows or a small numpy (M0) simulation. **No new GPU run, no fresh seed.**
- Any new math is **[derived, Lean pending]**. No Lean toolchain was available on this machine.
- Every High finding was re-checked against the cited file lines before it was written here.

**Not covered: LM9, LM10 and the TinyLlama scale check.** Their outputs are still on Kaggle (`jeminm/iitb-lm9`,
`pandeyysurabhi/iitb-lm9ql`, `iitb-lm10qx`, `iitb-lm10q`, `iitb-lm-scale`) and on d1. They were never fetched into
any branch. The two questions they were built to answer, stability and COVER vs naive FedAvg, are therefore still open
here. §4 gives predictions and analysis fixes to apply **before** those results are read.

---

## 1. The short version

1. **The X win over tuned FedNova is real in location, but the headline overstates it.**
   - It holds in median in every campaign (51/60 seeds; HL −0.149), under the reach sketch that matches the theory (LM5 −0.151, 20/20) and under the n-weighted metric for LM3/LM6.
   - Over all 60 fresh X seeds, though, the **mean** gain is −0.015 with **11/60 blow-ups**.
   - Pooled under the n-weighted metric, the mean is +0.081. The headline −0.145 (19/20) is the best of three campaigns.
2. **One mechanism explains R4, the blow-ups and the dropout sensitivity.** The server applies each client's own local displacement scaled by **A_k = w_k·τ_eff / i_k** [derived, Lean pending].
   - GPT-2 local runs are saturated (|y|·i ≈ constant), so COVER does not "cap the data-rich client at π". It **weights clients by roughly 1/steps**.
   - The data-rich client 0 gets a smaller gain than under FedNova on 18/19 X seeds, about 0.02 nats in absolute terms.
   - The 1–2-step weak clients get amplified. In weak-majority early rounds that amplification is what blows up.
   - The trust region caps the norm of the step, not A_k.
3. **"Beats naive FedAvg" compares against a baseline that was never tuned.** About two thirds of the gap (−0.29 of −0.44 on dev seeds) is already closed by FedNova-style aggregation, before coverage plays any part.
4. **LM10's influence metric cannot certify R4 for COVER.**
   - Its "share" is about the squared-norm share (r = 0.965).
   - Under COVER the data size n_k never enters the update, so I2 (ρ_0 ≤ 1.25) is close to automatic.
   - The clip's own envelope puts weak clients at pull 2.3–2.5 = nκ²/(κ² + n − 1), which matches the demo exactly.
   - G_0 is ill-conditioned.
   - The dashboard and `analyze_lm10.py` use two different definitions of pull.
5. **A published but unanalysed result changes two quoted claims.** The LM7 Q/L extension (seeds 140–149) is in the repo, committed in ce75ce1, and was never analysed.
   - The Q PP2 claim (−0.0098, 10/10) does not replicate (+0.0073, 5/10).
   - The departure result L weakens to −0.107 (15/20, pooled), with 5/20 COVER blow-ups in bf16.
6. **The theory is correct as algebra, but its link to GPT-2 is weak.**
   - The D2 test that "separability fails on GPT-2" has no power: a separable null reproduces its numbers.
   - The X headline (LM3) used a data-dependent sketch that the floor theorem excludes.
   - T1's premises are violated on GPT-2 (indefinite Hessian, lr·h up to 13.8 against the required < 2).
   - 02_math/07 and 08 still tag hand proofs [proved].
7. **Two novelty claims are published prior art.**
   - "Depth as a dominance channel" is FedRA's "feature imbalance" (ECCV 2024; also FedRolex and Every Parameter Matters).
   - The client procedure is FedProx/FedNova variable work.
   - What survives: the controlled equal-FLOP test, the block-level lower bound, the crossover, and the preregistered GPT-2 evidence.
   - Missing citations: FLAME, Li–Ngai–Voigt (same as tr2), LoRA-GA (same as the A sketch), LEGEND, FedQuad, Fed-HeLLo, FedPart, and Charles & Konečný.
   - There is no FedRA-style coverage-in-expectation baseline.
8. **The demo does not show the method that the evidence supports.**
   - It runs COVER-clip with no trust region (M4 is not done).
   - In about 30 % of rounds the weak demo devices round to 0 steps.
   - Its τ_eff hides the amplification.
   - "Partial work is used" holds only for simulated crashes; a real failure in Flower loses the round.
   - A strong client never drops out in any world.

## 2. Ranked gaps and flaws

Severity H means it changes a headline claim or a judge would catch it; M means it weakens a claim or a design; L is
bookkeeping. "Fix" says whether it needs CPU time only or GPU time.

| # | Sev | Gap / flaw | Evidence (re-checked) | Fix |
|---|---|---|---|---|
| 1 | H | X headline overstated: unconditional mean ≈ 0, 11/60 blow-ups; LM7 CI is a t-interval on kurtosis-14 data | `scripts/eval/a6_pooled.out:2-6`; `README.md:44`; `analyze_lm7.py:30` | CPU: headline = HL [Wilcoxon CI] + D1 rate [Clopper-Pearson] per campaign and pooled |
| 2 | H | LM7 Q/L extension run but never analysed; Q PP2 claim fails to replicate; L weaker | `code/results/lm/lm7x_wL0.jsonl` (80 rows, ce75ce1); `scripts/eval/a7_pp2ext.out`, `a6_pooled.out:9-12`; `README.md:50-51` | CPU: addendum, replace README/midway lines, WORKLOG note |
| 3 | H | Step-count amplification A_k = w_k·τ_eff/i_k: data-rich client loses gain (18/19), weak clients amplified; same channel as blow-ups | `fedlora.py:218`, `dc_arms.py:401`; `scripts/method/s3_client_gains.out`, `s6_amplification.out` | CPU now: state the trade in R4 wording. Research: equal-steps/batch-size variant in M0, then GPU |
| 4 | H | FedAvg-n never tuned; most of the gap to it is aggregation, not coverage | `fedlora.py:410-411`; `core.py:30`; `scripts/eval/a3_fedavg.out` | CPU: show the ladder FedAvg-n → FedNova → COVER. GPU about 2 T4-h: tuned FedAvg-n |
| 5 | H | LM10 metric cannot certify R4 (share ≈ squared-norm share; I2 ~automatic; 1.25 has no derivation; G_0 ill-conditioned; two pull definitions) | `scripts/method/s1_share_vs_norm.out`, `s4_predict_rho_full.out`; `prereg_lm10.md:108-109`; `store.js:72-91` vs `analyze_lm10.py:60-67` | CPU before reading LM10: report LOO and finite-difference influence and per-client gains next to ρ_0; one pull definition |
| 6 | H | Blow-ups predictable from the schedule; demo arm unprotected | `scripts/method/s2b_oos.out` (7/26 vs 1/27, p 0.022); `core.py:28-36` (no rtr) | Flower: rtr2-r0 in M4; clip reference across rounds. Check LM9 against §4 predictions |
| 7 | H | Novelty: depth-as-dominance-channel and the client procedure are prior art; no FedRA-style baseline; missing citations; "tested against TimelyFL" unsupported | `priorart.md` PA-1…PA-9; `ROUND1_ABSTRACT.md:45`; `dc_arms.py:109` | CPU: rewrite novelty statement, add citations. GPU about 2–4 T4-h: FLOP-matched random-layer arm |
| 8 | H | D2 "separability fails on GPT-2" is unsupported (no power) | `separability.py:84`; `scripts/theory/d2_rows.out`, `d2_null_sim.out` | CPU: reword 5 places; build a leak test that has power |
| 9 | H | X headline (LM3) used the "all" sketch, which the floor excludes | `fedlora.py:163-186`; `prereg_lm3.md:13`; LM5 reach −0.151 | CPU: cite LM5 as the theory-aligned result |
| 10 | H | T1 premises violated on GPT-2; "tilt is large on GPT-2" not established | `scripts/theory/t1_check.out`; `NEXT_STEPS.md:28` | CPU: mark T1 "M0 only"; GPU: measure tilt directly |
| 11 | M | [proved] tags on non-Lean results in 02_math/07, 08, 02 and the Round-1 abstract | `theory.md` T-F4 (line list) | CPU: relabel; formalise the sign-flip identity, T1 factorisation, Thm 7.2 minimiser |
| 12 | M | Floor slogan "no server rule can recover…" overstated | `theory.md` T-F5; midway `:34` | CPU: two-regime statement (A) two-world bound / (B) Bayes floor |
| 13 | M | COVER server step is an aggressive edge pick (0.0036 margin, 2 seeds); smaller step never tried on blow-up seeds | `scripts/eval/a1_tuning.out`, `a8_step.out`; `prereg_lm8.md:47-49` | GPU about 3 T4-h |
| 14 | M | Mechanism of the X win not isolated (new information vs extra lower-layer optimisation vs which domains are weak) | `theory.md` T-F6 | GPU: COVER-lowmask, data swap, domain rotation, `full-same`/`NoWeak` |
| 15 | M | World design is COVER's best case (data, steps, availability, crashes rank-aligned; weak devices hold unique domains); Q ≈ H | `fedlora.py:42-49`; `fedlora_dc.py:44-46` | CPU: state as a scope condition. GPU: X-perm world, Q at 80–90 % |
| 16 | M | R3 narrower than claimed: partial work only simulated; strong-client dropout never tested; rejoin unverified; early transients unchecked | `fedlora.py:48-49`; `core.py:344-349`; `prereg_lm9.md:92` | Flower: client deadline returning i steps; strong-absence world; dense early evals |
| 17 | M | Midway "(H, IID) ~0 at 120" unsupported for IID; T = 40 not converged | `scripts/eval/a5_traj.out`; LM6 has no S1 | CPU: reword. GPU about 6 d1-h: S1 at T = 120 |
| 18 | M | Blow-up accounting inconsistent (LM3 2/20 strict vs WORKLOG "0/20"; LM6 seed 114 unreported) | `lm345_analysis.txt:6`; `WORKLOG.md:316` | CPU: one D1 table, all campaigns |
| 19 | M | Zero-failure stability rule bounds the rate only below 13.9 % | `eval.md` E8 | CPU: Clopper-Pearson wording in the LM9 verdict |
| 20 | M | Median clip is itself a quiet norm channel against distinct domains | `scripts/method/s5_m0_influence.out` (M0) | GPU: log clip factors by domain |
| 21 | M | Demo misrepresents method (0-step rounds, no TR, τ_eff hides amplification, client 0 regresses on stage) | `profiles.py:34`; WORKLOG 2026-12-01 | Flower/CPU: weak demo steps ≥ 1, rtr in Flower |
| 22 | L | Multiplicity: about 41 decision rules, Holm only within LM7/LM10 (X headlines survive Bonferroni) | `eval.md` E12 | CPU: one table of all tests |
| 23 | L | Audit ledger: B01, B04 open; B02 fixed but listed open; checks with no FAIL path; stale `08:5` header | `theory.md` T-F8 | CPU housekeeping |

## 3. What is solid (keep saying this)
- COVER beats **tuned FedNova-clip in world X in location**:
  - LM3 19/20; LM5 (reach sketch) 20/20;
  - LM7 and LM8 medians −0.144 and −0.161, with HL CIs below 0;
  - −0.216 at T = 120;
  - robust to FedNova's server-step grid and to step count;
  - holds under the n-weighted metric (LM3 −0.044, LM6 −0.085) and accuracy (+1.6 points).
- **The weak domains gain a lot** (−0.39 at T = 40, −0.54 at T = 120). FedAvg-n leaves the weak clients worse than untrained, and COVER removes that.
- **The cost when devices are alike is real but transient** in H (+0.019 → +0.0005 by T = 120).
- **The algebra re-derives with no errors:** the floor, T1, Props 7.3/7.5. The spot-checked Lean statements are faithful, and Props 7.3/7.5 predict the **sign** of the X/H/S1 outcomes correctly.
- **The process is strong:** md5-frozen code, preregistration with fresh seeds, failures reported as failures (LM8 not adopted), disclosed deviations.
- **The robust trust region is a principled norm safeguard.** Its algebra is in Lean, and in M0 it neutralises weak-only divergence at no baseline cost.

## 4. Before reading LM9 / LM10 (do this first, so the analysis stays honest)
1. **Fetch** all five Kaggle outputs and the d1 S1 log (commands in `HANDOFF.md` top table). Check each LM10 log for the `check_inf … "ok": true` line.
2. **Test this prediction**, written before the data are seen (method track, `scripts/method/s2b_oos.py`):
   - COVER-clip's D1 seeds should concentrate in the flagged X/L seeds {170, 172, 173, 174, 178, 179, 182, 183, 184, 186, 188} and the QX seeds {190, 191, 195, 196, 197, 201, 205, 206}.
   - If SAFE2 (rtr2-r0) has no D1 on the flagged seeds, that is direct evidence it closes this channel.
3. **LM9 verdict wording.** Report SAFE2's D1 count with a Clopper-Pearson upper bound (0/20 means < 13.9 %), pooled over all LM9 worlds as a secondary. Do not write "removes blow-ups".
4. **LM10 reporting.**
   - Run the frozen rules as preregistered.
   - Add, labelled exploratory: the QX leave-one-out ΔF, per-client gains g_k with min_k g_k, the ratio-of-means G_0, and the predicted ρ_0(COVER) range 0.21–0.32.
   - State that I1/I2 passing is a mechanism check, not evidence for R4.
5. **A-QX (COVER vs FedAvg-n) wording.** "vs untuned naive FedAvg", next to the FedNova ladder.

## 5. Research agenda to the finals (15 Dec), in priority order

**P0: CPU only, 1–2 days (docs and analysis; no new claims)**
- Rewrite the headline numbers (#1, #2, #17, #18) in README, the midway report, SUBMISSION and the deck. Add the D1 table and the per-client/n-weighted tables.
- R4 wording (#3, #5): "COVER removes FedAvg's quiet dominance (weak clients no longer end worse than untrained). It trades a small loss for the data-rich client (≈ 0.02 nats) for large weak-domain gains, because its weights scale with 1/steps." Do not claim a per-client influence cap.
- Theory wording (#8–#12): cite LM5; D2 inconclusive; T1 "M0 only"; relabel [proved] → [derived, Lean pending]; two-regime floor statement.
- Novelty (#7): the deck statement in `priorart.md`, plus the missing citations.
- Dashboard (Tarun): use the `analyze_lm10.py` definition of pull (absent rounds count as 0), or show both with labels; mark the 1.25 line "preregistered threshold, not derived".

**P1: GPU, about 12–15 T4-h total (preregister each; fresh seeds from the registry)**
1. Tuned FedAvg-n in X and L (about 2 T4-h). This turns "beats naive" into a fair claim.
2. A FLOP-matched FedRA-style random-layer arm in X (about 2–4 T4-h). This answers the judge question "why not cover in expectation?".
3. Smaller server step on the 9 blown-up X seeds plus 5 normal ones (about 3 T4-h). This tests whether instability is just step size.
4. COVER-lowmask and `full-same`/`NoWeak` in X (about 3 T4-h). This isolates the coverage mechanism, the floor's actual prediction.
5. Optional: X-perm world (budgets swapped) and S1 at T = 120.

**P1: Flower/demo (Surabhi and Jemin)**
- M4 with rtr2-r0.
- Weak demo devices ≥ 1 step.
- A client-side deadline that returns partial steps, so "partial work is used" holds for real failures.
- A strong-client dropout scenario on stage.

**P2: research directions this audit opens (exploratory)**
- **Equal step counts, with compute spent on batch size.** This removes the 1/steps amplification at its source (`08` §2.3: zero tilt with equal steps). Test in M0 first. A naive cap A_k ≤ 1 was tried in M0 and made things worse.
- **A clip reference that does not collapse** with ≤ 2 reporters (across rounds or from an anchor client).
- **A leak test with power** for cross-block information on GPT-2.
- **A valid influence measure:** linear response or finite difference with common random numbers.
- **Lean:** the sign-flip identity, T1's finite-law factorisation, Thm 7.2's Schur minimiser.

## 6. Decisions for the team
1. Whether to change the R4 claim from "caps a data-rich device" to "removes FedAvg's quiet dominance, at a stated small cost to the data-rich device". The data support only the second.
2. Whether to spend about 12–15 T4-h on P1 before the finals, or report the gaps as limitations.
3. Whether the demo should run COVER-rtr2-r0, which needs M4, rather than COVER-clip.
