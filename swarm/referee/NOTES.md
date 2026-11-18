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

## Batch 3 DONE: + review_E.R3 SIGN-AFTER-FIXES(3), review_E.IMP SIGN-AFTER-FIXES(4; C2 violated in world L
## by common shift smallnet l.86-88, and X by shared language component).
## Batch 3 status: review_B.1_r2 SIGN; review_E.R4_r2 SIGN-AFTER-FIXES(3 small); review_B.2 SIGN-AFTER-FIXES(5)
## (r* ranges .115-.797 with eta*h; heavy-ball B.2-N unproved; Gaussian needed). Remaining: E.R3, E.IMP.
## Batch 3 (in progress): re-sign B.1 r1, E.R4 r1 (verify in files, new Cor B.1-G/L/M/H, B.1-U, S*), first review
## B.2, E.R3, E.IMP -> review_B.1_r2.md, review_E.R4_r2.md, review_B.2.md, review_E.R3.md, review_E.IMP.md.
## Batch 2 DONE: review_A2.M0.md SIGN-AFTER-FIXES (minor; cross-check scripts/a2m0_crosscheck.py z=+.77,-1.1).
## Batch 2 progress: review_C.3.md DONE (math SIGN-AFTER-FIXES; method claim REJECT: scripts/pw_adversarial.out
## 2-14x worse + gate picks PW; PW(R=1) == CHORUS-noMem to 2e-16; MC used R_HB=1). Next: review_A2.M0.md.
## Phase 2 batch 2 (in progress): C.3 PW-COVER (prover-3) then A2.M0. Write swarm/referee/review_<claim>.md
## (report_* name was refused). Answer swarm/disputes/C.3_conductor_questions.md Q1-Q6. N1-N11 tests.

## Phase 2 batch 1 DONE (report files were BLOCKED by the harness: "subagents return findings as text";
## both reports delivered in the handback message instead). Verdicts: B.1 SIGN-AFTER-FIXES, E.R4 SIGN-AFTER-FIXES.
- E.R4 checks: R4.4 0.0942 verified; R4.2 example n=3 unif, o=(1e-3,1), c=2: sup sens 1.333 = lower bound, claimed
  upper 2.665 (2x loose).
- report_B.1.md WRITTEN: SIGN-AFTER-FIXES (9 defects; major: A1 random-H leak counterexample scripts/b1_random_H_leak.py,
  Bayes quantifier, D2 cannot lower-bound r + tau2 mis-scoped, non-vacuity numbers V_W~.30-.38 vs |grad_l F(0)|^2~1.9).
- E.R4 findings so far: R4.2 upper bound not tight for c=2 (others below median never change; their random-w search
  tests only the attained part); R4.5 "clipping does not remove availability channel" unproven/false in general
  (clip can shrink client 0); R4.6 "noisier => shrunk more" needs monotonicity in sigma (MC scripts/gamma_monotone.py:
  monotone in 6 cases, unproven); R4 per 00_problem = honest channels (steps, availability, norms), ceiling
  independent of data size; R4.1-3 are adversarial one-round impulses.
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

## Batch 4 (2026-11-18): C.4 audit + A1.M0 first review
- review_A1.M0.md DONE: SIGN-AFTER-FIXES (6 minor). A1(b) theta_bar == A2 to 2e-16; A1(d) commuting formula == A2 exact
  to 7 digits (scripts/a1m0_reconcile.out); noncomm bound 1.002x exact (a1m0_noncomm.out); B_fp closed bound 23-1800x
  loose (a1m0_bfp.out). A2.M0 fixes R1.1-R1.7 confirmed applied. No dispute needed.
- C.4: engine validated by own literal MC (scripts/c4_mc.py, c4_mc_check.out: |z|<=1.3, 5 cases). Wider grid
  scripts/c4_grid.py -> c4_grid_<inst>.out (+ c4_gridsmall_*); drift vs lin MC scripts/c4_drift.py -> c4_drift_<inst>.out.
  MIFA (Gu+21 Alg 1; Remark 5.2: all devices respond in round 1 / wait) and FedVARP (Jhunjhunwala+22 Alg 2: uniform
  sampling w/o replacement, y init 0, v = ybar + 1/|S| sum(Delta - y)) checked from primary PDFs.
- review_C.4.md WRITTEN: REJECT (D1-D9). Key: (D1) prover grid edge; COVER tuned X .0304 H .0089 S1 .0030 vs prover
  .0487/.0191/.0108 (best eff step ~0.15 = (0.075,.5)); (D2) exact-M0 drift reverses ADV3: COVER .00100, FedVARP-COVER
  .01279, P&P(.5,.25) .00147 (M0-lin: .0117/.0009/.0080); X drift P&P .0261 vs COVER .0345; S1 drift P&P(.1) .0112 vs
  top .0060; (D3) best P&P eps=1 => no probing, gain = gamma EMA; P&P(1,1)==MIFA-COVER; (D4) eps=0 == top-only.
  Section 8 = C.5 checklist. D.1 NOT reviewed (time); skimmed: (b) MS condition consistent with A1 gamma_1 and A2 A5.
- C.4 final numbers: M0-lin wider grid (0.075,.5): X COVER .0304 FedVARP-C .0102 MIFA-EMA .0100 P&P(1,.25) .01025 (tie);
  H COVER .0089 FedVARP .0102 MIFA-EMA .0093 P&P .0056 (0.63x); S1 COVER .0030 top .0027. Exact M0 at (0.075,.5):
  X COVER .01458 P&P .01403 (0.96); H COVER .00617 P&P .00818 (1.33 LOSS); FedVARP .028/.017. => nothing survives.
  Remaining grid jobs killed (S1 P&P eps=0/.05 not finished).
