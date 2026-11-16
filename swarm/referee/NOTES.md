# Referee NOTES (resume file)

Role: referee, prep phase. Deliverables in swarm/referee/: algo_check.md, reuse_table.md, attack_checklist.md
(+ "new method" tests per swarm/GOAL_UPDATE.md), measured_inputs.md. Final message <= 300 words via handback.

## Progress
- [x] read BRIEF_COMMON, SWARM_PROMPT, ALGO_AS_CODED, GOAL_UPDATE, code/lm/fedlora.py
- [x] harness.py / smallnet.py / code/kill  -> algo_check.md DONE (scripts/eff_weights.py gives exact weights)
- [x] 07_coverage_floor, AUDIT_FIXES, 01_math_ledger -> reuse_table.md DONE
- [x] attack_checklist.md DONE (incl. N1-N11 new-method tests)
- PREP PHASE COMPLETE 2026-11-17. Next: review drafts in swarm/prover-{1,2,3}/ when sent. Did NOT write a dispute file
  (Conductor said write only under swarm/referee/); discrepancies reported in final message instead.
- [x] measured_inputs.md DONE (tau2 estimator biased by (K-1)/K=0.8; relevant r in X is new-domain 0.91-1.23)

## Phase 2 batch 1 (in progress)
- Review prover-2 B.1 and E.R4 -> report_B.1.md, report_E.R4.md, verdict SIGN / SIGN-AFTER-FIXES / REJECT.
- Press points B.1: G-measurability (H_k granted?), r measurable & D2 direction, Schur loss-unit w/ cross-curv no PL,
  which part distribution-free, sketch leak, any-round vs stationary, non-vacuous (sum_W pi^2=.08).
  E.R4: n<=2 unbounded, n>=3 tightness, coalition breakdown, influence def vs R4 in 00_problem/.

## Referee tools
- scripts/m0_cover.py: COVER/top-only as coded on M0 quadratics (clip, heavy ball, decay, crash). Verified:
  noiseless, homogeneous H, lr->0: COVER limit excess F_pi 0.0648 == F_pi(argmin F_wbar) - F_pi* 0.0650 (seed 1000
  problem). COVER has its own renormalisation floor; any "COVER -> argmin F_pi" claim is false as coded.
- scripts/eff_weights.py, scripts/schedule_lm2.py.

## More facts (for measured_inputs / Track D)
- Platform: lm2e X and S1 ran on Kaggle T4 (fp16, loss scale 1024), H on laptop (bf16). lm2s: 70-74 laptop, 75-79 Kaggle.
- Blow-ups: COVER-clip X seed 75 (r10 F=5.83 vs base 3.30, final 3.19, included in M1 mean); reach-sketch seed 75
  (excess .215); COVER-ckpt 73,75,79. Seed 75 common to all three -> schedule-driven? scripts/schedule_lm2.py:
  seed 75 has the largest early weak load (5.40 vs 2.6-4.5) and round 1 R={0,4} with client 4 one-step (clip void).
  Post-hoc, n=10, hypothesis only.
- N-R4 (AUDIT_FIXES) weights .30 COVER / .29 top, .39 lower top-only = my exact numbers.

## Facts found (fedlora.py @ a4d4cbc)
- C_RATIO = C_RATIO_MACS = analytic MAC ratio 0.70355 (line 541), NOT the measured 0.6999. COVER-ckpt uses 0.521.
  Weak a_k: client3 s=4 -> {2,3} (P(3)=.814); client4 s=2 -> {1,2} (P(2)=.407).
- tau_eff = PI@TAU = 15.2, from full budgets. Weights uniform over reporters (renormalised over random R_l).
- Client 0: AVAIL=1, MIDDROP=0 -> always reports all blocks (it's in every R_l, every round).
- Clip: Frobenius over 3 B matrices of a block; cap=2*np.median; void for |R|<=2; |R|=4 cap = n(2)+n(3).
- Heavy ball buffer only touched for blocks with reporters (never empty here because of client 0).
- Blow-up = non-finite CE at an eval mark (evals at rounds 10,20,25,30,35,40); metric = mean over evals 25..40.
- Common random numbers: present/drop/frac/U from seed shared across arms; minibatch rng per (seed,t,k).
- Crash: steps=int(frac*steps); for a=1 report survives crash w.p. 0 (f<1 always) -> crash kills 1-step client.
- bf16 autocast; lr_t = 0.2/(1+t/20), t=0..39.
