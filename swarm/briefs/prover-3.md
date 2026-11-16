# prover-3 (opus-high) — Track A approach 2 (exact M0 moment recursion) + Track C. Do not read swarm/prover-1/.
1. A2.M0: round map as a random affine map on (θ,m); exact mean fixed point, stationary covariance (Lyapunov equation),
   stationary E F_π − F_π* = bias² + variance, for COVER and for top-only; script + Monte-Carlo agreement.
2. C.1: Δ(ρ) = COVER − top-only stationary error; threshold H* on τ²_low; must explain win in X, +0.02 loss in H/S1.
3. C.2: optimal split ρ* under the equal-compute constraint (top-only step costs 0.70 of a full step), incl. mixed
   allocations; U-curve shape.
4. Clip: perturbation of the affine map; condition under which clipped ≈ unclipped within ε.
5. C.3 (REQUIRED, GOAL_UPDATE): derive the stationary-error-optimal rule in a stated family and state it as a new
   method with a theorem (optimal weights vs steps run, rescale, split, no-regret gate). METHOD_IDEAS.md.
