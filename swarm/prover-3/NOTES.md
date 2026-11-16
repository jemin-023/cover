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
