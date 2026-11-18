# prover-3 NOTES (resume file)

Role: prover-3. Tracks A (approach 2: exact moment recursion in M0), C (C.1 crossover, C.2 rho*), C.3 new method.
Do NOT read swarm/prover-1/. Python: swarm/venv/bin/python (run scripts from swarm/prover-3 or by full path).

## Files
- Code: m0_exact.py (operator / exact / transient / lin_closed_form / participation), m0_mc.py (literal sim; clip,
  eta_sched+record, wfun hook), instances.py, crossover.py (part_moments, re_excess, R_HB), method.py (PW weights).
- Checks + outputs: check_A2.py -> A2M0_check_output.txt; check_C1.py -> C1_check_output.txt; check_C1_T40.py +
  check_C1_T40_lm2pairs.py -> C1_T40_output.txt; check_C2.py -> C2_check_output.txt; check_clip.py ->
  clip_check_output.txt; check_transient.py -> transient_check_output.txt; check_C3.py, check_C3_mc.py,
  check_C3_robust.py -> C3_*output.txt.
- Claims: A2M0_{statement,proof}.md, C1_{statement,proof}.md, C2_{statement,proof}.md, CLIP_note.md,
  C3_{statement,proof}.md, METHOD_IDEAS.md.

## Results (round 1)
- A2.M0 exact recursion: 10 exact-vs-MC, chi2/df 1.08, |z|<1.9; lin closed form = exact-lin to 1e-15; transient exact vs MC max|z| 2.1.
  Drift (exact M0 vs M0-lin) moves stationary error -42%..+7% at eta*lambda*s0 ~ 1-1.6.
- GPT-2 participation coefficients: delta_nu=0.11136, delta_C=0.01739, dV_low=0.02685, dV_top=0.00838,
  COVER ||nu-pi||^2 = 0.02855. Critical R_HB: X 0.41, H 1.25, S1 19.4 (stationary window (0.41,1.25)).
- T=40 transient at LM2-tuned pairs, h=0.6: X -0.03, H +0.020, S1 +0.096 nats (signs right, magnitudes not; D_b=30720 assumed).
- C.2: mix split curve is a HUMP (max at rho~0.25), minimum at an endpoint; relaxation rho_u=1/(k+sqrt(k S2top/S2low)) ~1.97>c.
- Clip: inactive unless noise-dominated (K3 ratio r*); S1-like MC: clip -29.5% COVER error.
- C.3 PW-COVER: Bayes-optimal metadata weights; 0.62-0.79x top-only in all worlds (model); sensitive to R_hat (x3-10 wrong -> up to 1.7x worse) => gate.

## Round 2 (Conductor part 2)
- A2.M0: referee SIGN-AFTER-FIXES, 7 minor fixes in swarm/referee/review_A2.M0.md §3 (do after P&P experiment).
- C.3 PW-COVER REJECTED (review_C.3.md): = CHORUS memoryless at R=1; adversarial curvature instance 2-14x worse;
  keep only as a lemma. Do not defend.
- NEW TASK C.4 Probe-and-Predict (swarm/METHOD_DIRECTION_2.md): weak client probes full-depth w.p. eps, else top-only s
  steps; server memory d_k of lower offset (y_kB - ybar_SB), EMA gain gamma; lower step = ybar_S + sum_w pi_w d_k.
  Baselines: COVER, top-only, PW-top-only, COVER-calibrated, MIFA/FedVARP memory, SCAFFOLD-style, CK, CHORUS.
  FIRST: cheapest decisive experiment (exact solver + MC on X/H/S1-like + referee adversarial instance). If no win: report.
  Implementation plan: generic engine pp_engine.py — enumerate per-client step SEQUENCES jointly (~9k configs on GPT-2
  law), per-config affine map by evaluating a vectorised server rule F(Z, Y) on basis vectors; exact moments via
  E[A(x)A]; MC calls the same F with literal local SGD.
  Analytic note: in M0 (affine offsets) EMA memory has NO staleness bias in the mean (E d_hat = offset at theta_bar);
  staleness only costs variance. Participation tilt among STRONG clients remains (ybar_S renormalised).

- A2M0 fixes R1.1-R1.7 APPLIED (statement; C2 statement for R1.6).
- pp_engine.py: generic exact engine (state = x + constant Theta; S_TT=E[Theta Theta'] gives RE average in 1 solve);
  validated vs m0_exact to 1e-14 (COVER, top). Rules: rule_code (+weight_fn), rule_pp, rule_mifa (MIFA / FedVARP).
  quad_ops: M0-lin operators are quadratic in eta -> 3 builds give any eta_t; transient() exact finite-T.
- Runs: check_C4.py (stationary, all arms, P&P grid) -> C4_check_output.txt;
  check_C4_T40.py {X,H,S1,ADV3,ADV03} (T=40, tuned server grid) -> C4_T40_<name>.txt (logs in scratchpad t40_*.log).
- Theory expectation: stationary M0-lin common-H optimum is degenerate (eps,gamma -> 0: memory averages a constant);
  the decisive criterion is T=40 (few probes) and heterogeneous H (offsets move with theta).

- FIRST RESULT (stationary, adversarial lam0=3, sigma=.3, M0-lin): P&P(simple) 2.17x WORSE than FedVARP-COVER
  (FedVARP-COVER: bias 0, var .0085; P&P .0184; COVER .0232; top .0327). FedVARP with probe allocation ("ts" eps=.1)
  .00695 beats FedVARP-COVER there, but loses in RE X/S1-like (.073 vs .059 at eta=.05).
  => memory-based variance reduction over ALL clients/blocks (FedVARP) is the baseline to beat; P&P's lower-only
  memory with strong-mean anchor keeps the strong participation tilt and top tilt.
- quad_ops bug fixed (eta=0 node -> NaN); nodes 0.01/0.02/0.03, interpolation exact to 4e-12; pp transient == m0_exact
  transient to 3e-13. T40 runs relaunched.

## Next steps (if continued)
- Bound |M0 - M0-lin| variance part; drift-aware PW weights (exact solver with omega-dependent weights: extend m0_exact
  to sequence-level configs).
- Estimate R_HB on GPT-2 (e.g. from iterate autocorrelation or curvature along update direction) -> turns C.1 window into a prediction.
- PW on small net / GPT-2 needs prereg via Conductor; prior-art check via Scribe.

## Key facts verified from code/lm/fedlora.py
- Empty block (no reporters): code `continue`s -> m_l AND theta_l unchanged that round.
- Top-only = arm "FedNova": weak a_k = s_k on top blocks; crash applies to all arms. rho = C_RATIO = 0.703546.
- tau_eff = PI@TAU from full budgets. Report = -(delta)/(lr*steps), steps after crash.
- Repo tau2 = mean_k ||mu_k - mean mu||^2 / D_b (gradient units, per coordinate); noise = per-coord per-minibatch var.
- P(report) clients 3/4: COVER 0.5344/0.3805, top 0.5550/0.4250 (matches referee).

## Round 3 (Conductor: C.4 hand-in, C.5 derivation)
- C.4 DONE: C4_statement.md + C4_report.md (verdict: P&P REJECTED by its own decisive test; tables verified from outputs).
- C.5 = "KOMA" (Kalman-gain offset memory aggregation): c5_rule.py (rule_c5, kalman_lambda). Per client/block offset
  memory, gain K=a/(a+lam), weights w∝K, anchor C = sum_R w (y - d), D = C + sum pi d, gauge sum pi d = 0.
  lam=0, wmode=pi, anchor=False == FedVARP (to be checked numerically).
- Validated: rule_c5(lam=0, wmode=pi, anchor=False) == FedVARP exactly (ADV3 M0-lin, 0.0084607 both, bias 1e-30).
  Oracle known-offset rule == Thm D(i) closed form (X eta=.02: 0.0026095847914 both).
- C5_statement.md, C5_proof.md (Thms A,B,C,D(i-iii) DRAFT-PROOF; D(iv) lam->inf limit SKETCH), C5_priorart_flags.md.
- Runs: check_C5.py <0..13> -> C5_stat_XX.txt (stationary; baselines parsed from C4_check_output.txt);
  check_C5_T40.py <X|H|S1|ADV3|ADV03> -> C5_T40_<name>.txt (8 configs, cover first; baselines parsed from C4_T40*).
  Logs in scratchpad c5t40_*.log, c5stat_*.log. Machine load ~27 on 12 cores -> slow (cover build ~30 s).
- Early stationary: KOMA bias2=0 everywhere (M0-lin); ADV3 0.00071 (lam=32) vs FedVARP-COVER 0.00846; X 0.0042 vs P&P .0151.
  Best lam at grid edge 32 (theory: stationary optimum degenerate, lam->inf).
- TODO after runs: C5_report.md (tables), C5_check_output.txt (concatenate), final message.
- REFEREE review_C.4.md: C.4 REJECTED (coarse grid D1, M0-lin invalid at T=40 step sizes D2, no probing D3, eps=0 endpoint D4).
  Recorded in C4_statement.md / C4_report.md §6a. Binding for any C.5 experiment: review §8 (exact M0 primary, 28-pt grid,
  knob parity, endpoints, full baseline list, het-H RE + weak-heterogeneous instance + h sweep, prereg rule, MC spot check).
- C5_decision_rule.md written BEFORE exact-M0 KOMA numbers. check_C5_screen.py <inst> <lin> -> C5_screen_<inst>_<M0|lin>.txt;
  all collected in C5_check_output.txt. RESULT: Stage-1 FAIL (exact M0 ratios X .714, H .692, S1 1.319 vs COVER-prec,
  ADV3 .926, ADV03 1.259 vs sFedVARP lam=8). KOMA withdrawn as method; Thms A, C kept as lemmas.
- T40 M0-lin runs killed (only lam=0.5 done, unused). C5_stat_0*.txt partial, superseded.
- Next if continued: exact-M0 T=40 needs a fast operator path (Chebyshev in eta_t + biquadratic in (eta_s,beta)) or
  literal MC; test "smoothed memory gain n/(n+lam)" (sFedVARP) and COVER-prec against review §8 — they beat KOMA.
