# swarm/bayes — running notes (2026-11-21, opus-high session)

Question: can a Bayesian server (priors, hierarchical models, posterior inference) beat the coverage floor, or improve
COVER / EB-DFC in another way? Write area: `swarm/bayes/` only. Exploratory seeds >= 6000. CPU only.

## Reading done
- 07 (Thm 7.1(a) any estimator / mean-independence; 7.1(b) Gaussian minimax; 7.1s; 7.1'; 7.2 CK; Rem 7.1b; Prop 7.4).
- B.1 statement: already a Bayes floor under ANY prior, with hyperpriors (Cor B.1-G), random curvature (B.1-H),
  unseen domains (B.1-U). Lemma B1.1: top oracle identifies F_k modulo an invisible psi_k(theta_low).
- 08: T1 tilt, EB-DFC; S1 loss 1.01-1.24x COVER.
- qsim: 2 coordinates only (one per super-block). tau2_hat in EB-DFC is therefore estimated from 5 numbers per
  coordinate (4 df). Real blocks have D_b ~ 3e4 coordinates. Hypothesis H-S1: the S1 loss is a D=1 artefact of
  tau2 estimation noise; a hierarchical prior pooling tau2 over the coordinates of a block should remove it.

## Plan
1. Loophole map: master identity (L0) + one theorem per channel. Numpy checks in `checks_loopholes.py`.
2. Bayesian rules: Kalman offset memory, hyperprior/BMA shrinkage (posterior-mean lambda), posterior-loss gate.
3. qsim tests via `bsim.py` (general D per block, reproduces qsim at D=1).

## Log
- bsim.py written; selftest: D=1 reproduces qsim COVER / EB-DFC / top-only to 1e-12.
- checks_loopholes.py: L0, L0c, L2, L3, L4 (deep linear + FFA-LoRA identifiability), L5 (label shift), L7, N (normal
  means) all pass. N-table finding: 08's tau2_hat = max(0, spread - vbar) lacks the K/(K-1) factor -> inconsistent as
  D -> inf (ratio to oracle 1.10-1.21 at tau2/V = 0.1-0.3, D = 256); conservative (helps at tau2 = 0).
  At D = 1 nothing is near the oracle for tau2/V <= 0.3 (BMA best: 1.14-1.41x); at D >= 16 every consistent EB rule is
  within ~10 %. Theorem N1: at tau2 = 0 the zero rule (COVER) is the unique zero-risk rule.
- First batch had COVER's X optimum on the eta_s grid edge (0.02, 0.8) -> grid extended to eta_s 0.007..0.75,
  beta in {0,.5,.8,.9} (52 points) for every arm; batch 1 rerun (exp1_base.out). Old partial: exp1_base_oldgrid.out.
- Harness refused writing REPORT.md from this subagent ("subagents return findings as text"). Not circumvented: the
  full report text goes into the handback message for the parent to save as swarm/bayes/REPORT.md.
- BLAS thread oversubscription slowed batch 1 (289 threads); runjobs.sh now pins OMP/OPENBLAS threads to 1.
- Derived (for report): Prop B1 Kalman = EB-DFC memory (gmin <-> drift q = g^2 s2/(1-g); EB-DFC's V underestimates the
  Kalman P by ~(2-g) when drift is real). Prop N2 pooling excess ~ 2V^2/((tau2+V) nu), V/nu at tau2=0, nu = D(K-1):
  matches table N (D=16: predicted 1.031 vs 1.032 at tau2/V=1).
- Gate G written (bsim.make_gate): top-only for t < t0, then per-world switch to COVER iff pooled strong-client
  tau2_low_hat > tau2c. Smoke test D=16, t0=5: S1 tau2_hat 10-90% = [-0.054, 0.105] (too noisy at D=16, t0=5),
  H [0.10, 0.37].
- RULE (coordinator, 2026-11-21): every sim/sweep runs under tools/memguard.sh (cap <= 5G). Batch 1 was started before
  the rule (measured 1.36 GB total RSS, 12 procs) and is left to finish; everything after is launched as
  `tools/memguard.sh -m 4G ./runjobs.sh ...`.
- S1 D=1 diagnosis: COVER 0.003995, EBDFC 0.004238 (1.061x), EBDFC-oracle-tau2 0.004048 (1.013x), BMA 0.004192,
  KAL 0.004236, EBDFC-RE 0.002892 (0.72x!).  ~78 % of EB-DFC's S1 gap is tau2 estimation noise. diag_V.py: tracked V
  matches the true memory MSE (slightly conservative), so the remaining 1.3 % is not a V error.
- BATCH 1 DONE (exp1_base.out, X/H/S1 h=.6 lr0=.2, 52-pt grid, all optima interior). D=16 (S=500), ratio to COVER:
  X: EBDFC .39, EBDFC-pool .38, BMA-pool .38, oracle .38, RE-weights .55; H: EBDFC .80, pool/BMA/HB/oracle .78-.79,
  RE 1.01-1.04; S1: EBDFC 1.06, EBDFC-pool 1.01, oracle 1.01, BMA-pool 1.02, HB-pool 1.03, RE .56-.57, TOP .81.
  D=1: S1 EBDFC 1.06, oracle 1.01, BMA 1.05, HB 1.09, RE .64-.72. Kalman(q=0) == EBDFC to 4 digits everywhere.
  => H-S1 confirmed: pooling the hyperparameter (or knowing tau2) removes ~80 % of EB-DFC's S1 loss; full-Bayes
  hyperpriors (BMA/HB) do not beat the simple pooled plug-in. RE weights win S1 big but lose X/H 1.4-1.5x vs EB-DFC.
- Fixed pooled_tau2 for unseen clients (V=1e3 clip bug in first gate draft, never used in a reported run).
- Added comparators COVERW (fixed sample weights pi*a) and DFCW (BMA-pool DFC + sample weights) -> jobs4.
  Need these to know whether the S1 win of RE weights is "Bayesian" or just sample weighting in an IID world.
- BATCH 2 DONE (exp1_rob_cross.out, D=16, S=300). Robustness, ratio to COVER (EBDFC per-coord / BMA-pool / oracle):
  X hhet.7 .17/.18/.18; X h.2 .31/.30/.30; H hhet.7 .48/.49/.48; H h.2 .77/.73/.73;
  S1 hhet.7 1.04/1.02/0.96; S1 h.2 1.18/1.06/1.04 (TOP 1.06).  Pooling cuts the S1 h=.2 loss from 18 % to 6 %.
- Crossover sweep (S1 h=.6, t2 x {1,2,4,8,16}): TOP beats COVER-family only at x1 (crossover ~x1.5, tau2c_top ~0.019);
  RE-weights (BMA-RE-pool) beat pi-weights up to x4 and lose at x8 -> tau2c_RE ~ 0.07; RE beats TOP at every scale.
  => the allocation gate is dominated by a weight gate; G2 = WGATE_10_0.07 queued (jobs6, exp1_gate_baw.out),
  threshold calibrated on this sweep only (robustness worlds test transfer).
- Derived Prop W (bias-aware precision weights): min over w (sum w = 1) of rho2 |w - pi|^2 + sum w_k^2 s2/(a_k R) gives
  w_k = (pi_k rho2 + nu/2)/(rho2 + s2/(a_k R)); R -> inf: pi; rho2 -> 0: sample weights. Arm BAW_R (R = 3, 10, 30).
- jobs4 (exp1_weights.out, D=16 S=500): COVERW (fixed sample weights, no DFC) S1 0.00226 (0.59x COVER, ~= RE-DFC 0.00212-0.00217),
  X 0.1012 (7.2x), H 0.0272 (4.4x). DFCW S1 0.00225, X 0.00957, H 0.00782.  => the S1 win of RE weights is plain
  Gauss-Markov sample weighting in an IID world; NOT a Bayesian effect.  The Bayesian part can only be the decision
  WHEN to precision-weight (gate G2 / Prop W weights).
- jobs6 (exp1_gate_baw.out). G2 = WGATE_10_0.07 vs COVER: X .38, H .79, S1 .63 (D=16 S=500); X hhet.7 .18, X h.2 .30,
  H hhet.7 .49, H h.2 .74, S1 hhet.7 .97, S1 h.2 1.02.  diag_gate.out: RE chosen X 0 %, H 1 %, S1 88 %, S1-hhet.7 16 %
  (curvature heterogeneity makes offsets at the iterate genuinely heterogeneous); tau2_hat biased up in S1 (median
  .025 vs .0126 at t0=10). Threshold transfer imperfect: RE alone is .80x COVER in S1-hhet.7 (gate misses it) and
  1.07x in S1-h.2 (gate picks it 88 % -> 1.02x).
- BAW_R (Prop W weights, BMA-pool DFC), base worlds D=16 S=500, vs COVER: R=3 X .42 H .82 S1 .56; R=10 X .38 H .75
  S1 .57; R=30 X .37 H .74 S1 .61.  R=10 beats EB-DFC (per-coord) in all three: .97 / .93 / .54.  R chosen among 3
  on these seeds -> robustness (seed 6000) + fresh-seed (6100) replication running (exp1_baw_rob.out,
  exp1_fresh6100.out).
- checks_WB1.out: Prop W closed form = numerical optimum; Prop B1 Kalman == EB-DFC identities. 8/8.
- diag_baw.out: BAW_10 lower-block weights (full rounds, t>=30): X [.27 .26 .23 .15 .10], H similar, S1 [.43 .29 .18 .07 .04]. Max share 0.43 in S1 -> fairness flag (objective stays F_pi via DFC/T4, but aggregation weight concentrates on the 40-step client).
- FINAL BATCH (exp1_fresh6100.out seeds 6100/6101; exp1_baw_rob.out seed 6000). Fresh-seed base worlds, BAW_10 vs
  COVER / EBDFC: X .37/.96, H .73/.92, S1 .56/.53 (TOP .68x). Replicates seed-6000 numbers.
  Robustness BAW_10 vs COVER / EBDFC (S=300, same worlds as batch 2): X hhet.7 .17/1.00, X h.2 .32/1.04,
  H hhet.7 .46/.96, H h.2 .83/1.08, S1 hhet.7 .71/.68 (TOP .71), S1 h.2 .95/.81 (TOP .90).
  => BAW_10 < min(COVER, TOP) in all 9 worlds; vs EB-DFC wins 6/9, loses 4-8 % at h=.2 (R too short there:
  R_HB ~ 2/(alpha_eff h) grows as h falls).
- Seeds used this session: 6000/6001 (all), 6100/6101 (replication). Next free exploratory block: >= 6200.
- Report text delivered in the handback (file write of REPORT.md refused by harness for subagents).
