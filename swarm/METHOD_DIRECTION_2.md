# New-method direction 2 (Conductor, after the rejection of PW-COVER) — "Probe-and-Predict" (working name P&P)

Why direction 1 died: `swarm/referee/review_C.3.md`. PW-COVER's weights are correct as an optimum in the linear
random-effects model but (a) equal this repo's CHORUS memoryless weights at R_HB = 1 (a known negative result),
(b) collapse to step-proportional weights and lose 2–14× to both baselines on an adversarial curvature instance while
the gate still selects them, (c) the S1 gain is re-weighting, not coverage, (d) need an inestimable input.
Lessons that bind direction 2: no guarantee may rest on a model-based estimate the adversarial instance can fool;
"contains both baselines, hence no worse" is optimality by construction, not a result; baselines must include the
same idea applied to top-only; novelty must be checked against this repo's own CHORUS/CK results first.

The idea (seed: prover-2 METHOD_IDEAS I2, I6; prover-1 I2, I3; prover-2 I3):
- A weak client spends most rounds on its full top-only budget s_k (long, low-noise reports) and, with probability ε,
  runs a full-depth **probe** round instead (⌊ρ s_k + u⌋ full-depth steps, same compute).
- The server keeps, per weak client, a **memory of its lower-block offset** d_k = (its lower-block report) − (the
  strong clients' lower-block mean), refreshed and averaged over probes, and between probes updates it through a
  **within-client cross-block map** fitted on that client's own probe pairs (top-offset → lower-offset).
- Lower-block server step = strong-client mean + Σ_weak (target weight) · d̂_k, every round, including rounds in which
  the weak client is absent. So coverage information persists, single-minibatch probe noise is averaged over probes
  instead of entering at full FedNova weight each round, and the weak client's absence no longer tilts the objective
  in the lower blocks.
- ε = 1 with no memory is COVER; ε = 0 is top-only (+ the repo's cross-block borrowing CK).

Why it might be a real method and not a repackaging
1. It is the estimator that attains the information floor of B.1 once probes are added to the observed history: the
   relevant residual moves from the unseen-domain r (≈ 0.9 measured) to the within-domain r (≈ 0.1 measured).
2. The earlier negative result "an interior split never beats an endpoint" (C.2) was for a memoryless per-round mix;
   memory changes the variance accounting (offset is persistent, probe noise is not).
3. The probe residual is a direct held-out measurement of how well prediction works for that client, so the safety
   gate can rest on a measured quantity instead of a model input.

What must be proved (claims C.4a–d), all in M0 first, then with client-specific curvature (the regime that killed PW):
- C.4a exact stationary error of P&P as a function of (ε, memory rule) — mean fixed point (is the participation tilt
  in the lower blocks removed?), variance, and the staleness bias when offsets depend on θ (heterogeneous H_k).
- C.4b optimal probe rate ε* and memory gain (Kalman / EMA) in closed form or as the unique root of an explicit equation.
- C.4c a strict-improvement theorem with an explicit margin and its region of validity: P&P(ε*) < min(COVER, top-only,
  PW-top-only, COVER-with-calibrated-weights) — and an honest statement of where it does NOT win.
- C.4d matching lower bound for the probe information structure (prover-2), and a gate with a guarantee that survives
  the referee's adversarial-curvature construction.
Mandatory baselines in every numeric check: COVER, top-only FedNova, SCAFFOLD-style control variates, MIFA / FedVARP-
style stale-update memory (all blocks), this repo's CHORUS and CK. If P&P is one of these under another name, say so.
