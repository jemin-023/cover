# Does COVER stay stable when devices drop out mid-run? (dropout workstream, 2026-12-09)

PS phrase: "training stays **stable** even when devices **drop out mid-run**" (H5) and stretch goal SG1. Phase 1
(inventory, gap, predictions written before any run) is in `PHASE1.md`. GPT-2 plan and frozen reading rules:
`prereg_dr1.md`. Scope tags: [toy only], [GPT-2 test run] (n = 4 fresh seeds, exploratory), [existing GPT-2 rows].

## Executive summary

1. **Weak devices leaving is covered** [existing GPT-2 rows]. World L (weak client 4 leaves at round 15): SAFE2 has
   0 D1 in 20 seeds and beats FedAvg-n 19/19 (LM9). Random availability and mid-round crashes run in every GPT-2
   campaign.
2. **The open risk is strong devices leaving, so that only weak devices report** [toy only, 100 fresh seeds + 100
   held-out seeds]. On GPT-2 the effect is much smaller than the toy says (item 4).
   - Mechanism: SAFE2 gives every reporter an equal (π) share and scales each per-step report to τ_eff = 15.2 steps.
     A round in which only a weak device reports therefore applies its 1–2 noisy steps ×8–15 (15.2/2 = 7.6 and 15.2/1)
     [Lean-checked core: `Dec09.amplification_identity` (applied update = w·τ_eff/i × own displacement),
     τ_eff = 15.2 in `Dec09.x20_world`]. With one reporter the in-round clip (2 × median) does nothing
     [Lean: `TrustRegion.clip_two_vacuous` with a = b, the one-reporter instance], so only the trust region acts. The trust region bounds each jump, but
     its reference can still grow by ×2 every few rounds.
   - Short outage of all strong devices (3 rounds): a tie, as R3 found.
   - **High-churn fleet** (every device at 50 % availability, 30 % crashes): SAFE2 explodes in 46–52/100 toy runs.
     FedNova-clip explodes in 0–1, FedAvg-n in 0.
   - **Mass departure** (clients 0–2 leave for good at round 15): SAFE2 explodes in 6–11/100 and loses to FedAvg-n
     95/100. FedNova-clip at its tuned step (0.3, 0.5) is far more robust.
   - Strong client 0 leaving for good, or leaving and rejoining: SAFE2 is stable, but its toy event cost is about
     twice FedNova-clip's, and it recovers more slowly after a rejoin (median 13 vs 3 rounds to within 5 %).
     On GPT-2 the costs are equal (PP2 dF +0.010 for both).
3. **Candidate fix `~pm`** [toy only]: scale each block's server step by the π-mass of the devices that reported it.
   That is 1 with full participation, so the result is bitwise SAFE2 there (checked on GPT-2 too).
   - On held-out toy seeds 2600–2699, churn explosions fall from 46 to 12/100 (better than SAFE2 in 96/100). D0 and RJ
     improve (92/100, 85/100) and so does the no-event case.
   - It does **not** fix mass departure: there `hold1` (no server step when ≤ 1 device reports) helps (87/100), and
     `pm` does not.
4. **GPT-2 test run DR1** [GPT-2 test run, seeds 600–603, frozen rules in `prereg_dr1.md`]:
   - **Strong devices dropping out mid-run is fine.** This covers a 3-device outage of rounds 15–22, the strongest
     device leaving for good, and the strongest device leaving and rejoining. SAFE2 is stable under rule R1 on all 4
     seeds, and the deployed model's (PP2) event cost is ≤ +0.012 nats.
   - **Under the frozen rule R1, SAFE2 is not stable in the two cases the toy flagged.**
     - **High churn**: at the frozen eval marks, the training iterate crosses the untrained loss at round 9 on 2/4
       seeds (+0.43 and +0.12 nats).
       - The eval marks are sparse. Per-round traces (post hoc, 48-sequence subset) suggest it crosses on all 4 seeds,
         by +0.45 to +1.5 at rounds 4–15.
       - The deployed model's event cost is +0.056, just above the 0.05 "materially hurt" bar.
     - **Mass departure** (only the 2 weakest devices remain from round 15): the iterate crosses the untrained loss
       at round 24 on 1/4 seeds (+0.17).
     - Plain-iterate checks only: PP2 rows carry only marks 24–39, so they cannot see these rounds.
   - **Every deployed COVER model still ends ahead of both baselines**, with 0 D1 at marks 24–39, in every scenario on
     every seed:
     - ahead of FedNova-clip by 0.10–0.19 nats;
     - ahead of FedAvg-n by 0.19–0.39 nats.
     The toy over-predicted how much SAFE2 would lose against the baselines.
   - **`~pm` is dropped under R5.** It removes the D1 marks, but it costs +0.015 with no event and does not
     improve the deployed model under mass departure (0/4).
   - Verdict: H5 stays **PARTIAL**. The stability claim holds for strong devices leaving, leaving for good, or
     rejoining. Churn and mass departure of the strong devices are disclosed risks.

## Toy results

`scripts/p_scen.out` (seeds 2400–2499, written predictions P1–P7 in PHASE1 §5), `scripts/p_fix_dev.out` (2500–2549,
selection), `scripts/p_fix_confirm.out` (2600–2699, held out). Server steps as deployed on GPT-2 in world X.

| scenario (toy, seeds 2400–2499) | SAFE2 expl / D1 | SAFE2 dF med / q90 | FedNova-clip expl, dF med / q90 | FedAvg-n dF med | SAFE2 beats FedAvg-n |
|---|---|---|---|---|---|
| none | 1 / 0 | — | 0 | — | 93/100 |
| S3 strong 0–2 out r15–17 | 2 / 0 | −0.9 % / +17 % | 0, +0.4 % / +2.7 % | −0.2 % | 94 |
| S8 strong 0–2 out r15–22 | 7 / 6 | +5.7 % / +83 % | 0, +4.9 % / +24 % | −0.1 % | 85 |
| D0 client 0 leaves r15 | 3 / 2 | +64 % / +227 % | 0, +32 % / +52 % | +12 % | 60 |
| D4 client 4 leaves r15 (= L) | 1 / 0 | +16 % / +69 % | 0, +4.6 % / +13 % | +0.5 % | 90 |
| DM clients 0–2 leave r15 | **11 / 23** | +348 % / +914 % | 0, +57 % / +136 % | +22 % | **2** |
| RJ client 0 out r15–24 | 1 / 1 | +17 % / +73 % | 0, +7.3 % / +16 % | +2.1 % | 84 |
| CH churn (av .5, crash .3) | **52 / 44** | +203 % / +696 % | 1, +33 % / +65 % | +21 % | **26** |

Toy dF is relative to the excess loss over the optimum, which is small late in a run, so percentages run large.
Read them as rankings between arms, not as GPT-2 magnitudes. The toy reproduces world L's GPT-2 ranking (SAFE2 beats
FedAvg-n, 90/100 vs 19/19 on GPT-2). That is the only scenario where it can be checked against existing GPT-2 rows.

**Prediction scorecard (toy)**:
- P1 (S3 tie) held.
- P2 (S8 heavier SAFE2 tail) held.
- P3 (D0: departed client's domain lost in every arm, SAFE2 stable) held in part. The domain is lost in every arm
  (+63 % SAFE2 and FedNova-clip, +858 % FedAvg-n). 3/100 SAFE2 runs explode, and the survivors are *worse* under
  SAFE2 (+5 %), not better.
- P4 (DM: SAFE2 tail worse but stable) failed on stability: 11 explosive.
- P5 (RJ: TR binds at the return, recovery ≤ 5 rounds) failed. The TR binds at the return in only 12–23 %, and SAFE2
  recovery is slow (median 13 rounds).
- P6 (CH: SAFE2 stable, cheaper than FedAvg-n) failed badly.
- P7 (SAFE2 beats FedAvg-n everywhere) failed in DM and CH.

## GPT-2 test run DR1

**Setup**
- Kaggle kernel `tarunahujawork/iitb-dr1` (2×T4, about 6.6 h).
- Gate `check --run` on used seed 100 was ALL OK:
  - masks;
  - trace on/off bitwise for 3 arms;
  - `~pm` ≡ SAFE2 bitwise at full participation.
- 96 runs: 6 scenarios × 4 arms × seeds 600–603. No crashes or retries.

**Files**
- Rows: `code/results/lm/dr1/` (`dr1_wk0.jsonl`, `dr1_wk1.jsonl`, `check_dropout.jsonl`, `kernel.log`).
- Frozen analysis: `scripts/analyze_dr1.out`.
- Post hoc checks (R7: they never decide a rule; where cited they are labelled post hoc): `scripts/posthoc_dr1.py` → `scripts/posthoc_dr1.out`.

**Table notes**
- F = mean per-client test CE, last 4 marks.
- dF = F(scenario) − F(X), same arm and seed.
- D1 = an eval mark above the untrained CE. Plain marks are rounds 9–39; PP2 marks are 24–39 only.
- SAFE2 = deployed COVER, `COVER-rtr2-r0-clip` (1.0, 0.5) + PP2.

| scenario | SAFE2 D1 plain / PP2 | SAFE2 PP2 dF | FedNova-clip PP2 dF | FedAvg-n PP2 dF | SAFE2 − FedNova-clip (PP2), wins | SAFE2 − FedAvg-n (PP2), wins |
|---|---|---|---|---|---|---|
| X (no event) | 0/4 / 0/4 | — (F 2.814) | — (F 3.001) | — (F 3.200) | −0.187, 4/4 | −0.386, 4/4 |
| CH churn (av .5, crash .3, all run) | **2/4** / 0/4 | **+0.056** | −0.027 | −0.135 | −0.104, 4/4 | −0.195, 4/4 |
| DM clients 0–2 leave r15 | **1/4** / 0/4 | +0.041 | −0.026 | −0.112 | −0.120, 4/4 | −0.233, 4/4 |
| S8 clients 0–2 out r15–22 | 0/4 / 0/4 | +0.012 | −0.021 | −0.076 | −0.154, 4/4 | −0.299, 4/4 |
| D0 client 0 leaves r15 | 0/4 / 0/4 | +0.010 | +0.010 | −0.094 | −0.187, 4/4 | −0.283, 4/4 |
| RJ client 0 out r15–24 | 0/4 / 0/4 | +0.006 | +0.004 | −0.084 | −0.184, 4/4 | −0.296, 4/4 |

**SAFE2 plain-iterate D1 marks**
- CH seed 602: round 9, +0.43 nats over untrained.
- CH seed 603: round 9, +0.12.
- DM seed 600: round 24, +0.17.

All three recover by the end of the run.

The eval marks are sparse (6 per run), so these counts are a lower bound. Per-round traces (post hoc, section 5 of
`posthoc_dr1.out`) are rough: a 48-sequence subset against the full-test-set untrained CE, and they cross by
+0.11/+0.17 in rounds 0–1 even with no event. After round 1 they show:
- SAFE2 above the untrained loss on **4/4** CH seeds (largest +0.63, +0.73, +0.45, +1.50; rounds 4–15);
- on 1/4 DM seeds (seed 600: +0.21 at r24; +0.01 at r16);
- `~pm` on 1/4 CH seeds (+0.17 at r7);
- FedNova-clip on 1/4 CH seeds (+0.14 at r5). FedAvg-n also fails R1 in no-event X, but those are near-threshold
oscillations (+0.006 to +0.025 at rounds 24–39, plain only), not dropout blow-ups.

**Departed devices and rejoin**
- Departed devices lose their own domain in every arm. In D0, client 0's CE rises by +0.031 to +0.066 (PP2).
- In D0, survivors are not better off under SAFE2: their PP2 cost is +0.002 (plain +0.052).
- RJ: SAFE2 recovers to within 0.02 nats of X in [3, 0, 14, 1] rounds after the return. The trust region does not
  cap in rounds 25–27 on any seed.
- Trust-region caps in rounds 15–39: 13–19 per seed for SAFE2 in DM, against 1–3 for `~pm`.

**Reading rules (frozen)**
- **R1 (stable)**:
  - SAFE2 fails in CH and DM and passes in X, S8, D0 and RJ.
  - `~pm` and FedNova-clip pass everywhere.
  - FedAvg-n fails in X only (no event; see above).
- **R2 (materially hurt, PP2 dF > +0.05)**: SAFE2 in CH only (+0.056).
- **R3 (SAFE2 worse than FedNova-clip)**: never. SAFE2's deployed model is ahead by 0.10–0.19 nats on every seed of
  every scenario.
  - The R3 trigger for calling the toy mechanism "supported on GPT-2" is therefore **not met**.
  - The toy over-predicted the size of SAFE2's dropout weakness. In the toy, SAFE2 beat FedAvg-n in only 2/100 DM
    runs and 26/100 CH runs; on GPT-2 it beats FedAvg-n 4/4 in both.
- **R4 (P7)**: SAFE2 beats FedAvg-n on 4/4 seeds in all 6 scenarios.
- **R5 (`~pm`)**: stable everywhere, but its X cost vs SAFE2 is +0.0149 (> +0.01). It wins CH on 3/4 seeds and DM
  on 0/4 (PP2). **Not worth a confirmatory run; dropped as a GPT-2 candidate.**
  - The no-event cost is not zero because world X already has partial availability and mid-round crashes. There,
    `~pm` is a different algorithm from SAFE2. The bitwise gate covered full participation only.

**Prediction scorecard on GPT-2** (P1 not in DR1: S3 is a toy tie):
- **P2 (S8: heavier cost than FedNova-clip, no D1)**: held. PP2 dF is +0.012 vs −0.021, spike 0.16 vs 0.00, no D1.
  With n = 4 this is read on mean dF and spike, not on the q90 the prediction names.
- **P3 (D0)**: held in part. The domain is lost in every arm and SAFE2 is stable. Survivor cost ≤ 0 fails for SAFE2
  (+0.002 PP2, +0.052 plain). It holds for `~pm` (−0.006) and FedAvg-n (−0.134); FedNova-clip is +0.002.
- **P4 (DM: survivor tail worse than FedNova-clip, no D1)**:
  - The tail half held: survivors −0.024 vs −0.117 (PP2).
  - "No D1" failed: plain D1 on 1/4 seeds.
- **P5 (RJ: TR caps at the return in ≥ 30 %; recovery ≤ 5 rounds)**: failed. Caps on 0/4 seeds; recovery ≤ 5 rounds
  on only 3/4.
- **P6 (CH: no D1, cheaper than FedAvg-n)**: failed on both halves.
  - FedAvg-n's dF is negative in every scenario that removes the 40-step client: losing that client's drift helps
    naive averaging in world X.
  - So "cheaper than FedAvg-n" compared SAFE2 against a baseline that gains from the event.
- **P7 (beats FedAvg-n everywhere)**: held, 24/24 seed-scenario pairs.

**Post hoc observations** (R7: hypotheses for a follow-up, not claims):
- **Mass departure**: 10 of SAFE2's 12 largest per-round excursions fall in rounds with ≤ 1 reporter. This fits the
  toy mechanism: a single weak report amplified to τ_eff, with the in-round clip doing nothing.
- **Churn**: the frozen spike window (rounds 15–39) misses the early rounds. Over all rounds, SAFE2's excursions are
  [0.93, 1.24, 0.85, 1.99] nats, all at rounds 4–13. `~pm` gives [0.26, 0.11, 0.26, 0.61]; FedNova-clip ≤ 0.36;
  FedAvg-n ≤ 0.13.
  - These churn excursions occur with 2–4 reporters, not 1.
  - So the GPT-2 churn failure is not the single-reporter case.
  - A plausible candidate, untested: crashed reports with few local steps, each scaled up to τ_eff while the
    learning rate is still high.

## Consequences

1. **What can be claimed for the PS phrase "stays stable when devices drop out mid-run"** (test-run scope, n = 4):
   - Covered: a weak device leaving (LM9, 20 seeds). Also, from this run: the strong devices dropping out for 8
     rounds, the strongest device leaving for good, and the strongest device leaving and rejoining.
   - In all of these, no eval mark of the training iterate is above the untrained loss, and the deployed model loses
     ≤ 0.012 nats against the no-event run.
   - The per-round traces show nothing beyond the round 0–1 noise also seen with no event, except +0.01 at round 16 of
     S8 seed 600.
   - This is a test run, not a confirmatory one. Say "in a 4-seed GPT-2 test run".
2. **Disclose**:
   - Under high churn, and when all strong devices leave together, COVER's raw iterate can transiently go above the
     untrained loss. Churn: 2/4 seeds at the frozen eval marks, likely all 4 by the per-round traces. Mass departure:
     1/4.
   - The deployed model (PP2) is still the best of the three methods on every seed. Its late marks (24–39) stay
     below the untrained loss, but PP2 does not exist before round 24, so it cannot hide an early spike.
   - Under churn, the deployed model's event cost (+0.056) is just above the 0.05 bar.
   - H5 / SG1 in `PS_COVERAGE_REVIEW.md` stay PARTIAL, with this split stated.
3. **Demo**:
   - Removing the strongest device (client 0, this run) or the weakest (client 4, LM9) is supported in simulation.
     Clients 1–3 were never removed alone.
   - The fast dropout and rejoin handling is merged (PR #15, main `189572e`). The live dropout check against current
     main (`dropout_check.py`, FINALS_CHECKLIST section 0) has not been run yet.
   - Do not demo a churn storm or "kill all the strong devices" as a stability showcase.
   - Show the deployed (PP2) curve, not the raw iterate.
4. **Fixes**:
   - `~pm` is dropped (R5).
   - A churn-specific fix (e.g. capping the per-step scale-up of short reports) and `hold1` for mass departure are
     toy or post hoc ideas only.
   - Either needs a new preregistration on fresh seeds (604+) before any claim.
   - Any closed-form bound written for them must be marked [derived, Lean pending] until it is checked in Lean.
