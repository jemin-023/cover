# C.3 (PW-COVER) — Conductor's questions for the referee and falsifier (2026-11-17 05:10; not a verdict)

Read from `swarm/prover-3/C3_statement.md` and `C3_mc_output.txt` (the prover was cut off before interpreting the MC).
1. **Is the win from coverage or from weighting?** In the S1-like draws PW (0.036) beats top-only (0.055) while COVER
   (0.107) loses. Top-only FedNova there uses uniform weights. The fair comparison set must include top-only with the
   same precision weights ("PW-top-only"). If PW-top-only ≈ PW-COVER in S1/H, the method's content there is
   re-weighting, and the no-regret statement (ii) against *uniform-weight* baselines overstates the contribution.
2. **τ² → 0 limit = step-proportional weights**, i.e. FedAvg-style weighting of raw deltas, which FedNova was designed
   to remove (objective inconsistency). Does PW reintroduce objective inconsistency once local drift is present
   (heterogeneous H_k)? The MC "drift" rows suggest not in these draws; needs an adversarial instance.
3. **Optimality is Bayes over a random-effects prior with common isotropic curvature H = hI.** One draw already has
   PW worse than COVER (draw 1 lin: 0.3736 vs 0.3723). What is the worst per-instance loss, and does the gate (iv)
   cover it?
4. **Needs R_HB (unmeasured on GPT-2)**; mis-specified by ×3–10 it is up to 1.7× worse than the better baseline.
   Is there an estimator of R_HB from quantities the server sees? Otherwise the method is not implementable (GOAL_UPDATE iii).
5. **Novelty:** inverse-variance weighting by local steps and participation debiasing are both known ideas; the
   claim must be narrowed to what is actually new (per-block, coverage-aware, heavy-ball-stationary-optimal, gated).
   Prior-art candidate list being collected in `swarm/priorart/pw_candidates.md` (cheap worker; Conductor verifies).
6. S1-like MC has COVER ≈ 2× top-only error, but on GPT-2 the H/S1 loss was +0.02 nats (<1 %). The model's S1
   prediction for COVER looks too pessimistic by a wide margin — check the mapping from stationary M0 error to nats at T=40.
