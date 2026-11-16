# prover-1 (opus-xhigh) — Track A approach 1 (Lyapunov / one-step descent) + Track D. Do not read swarm/prover-3/.
1. A1.M0: COVER exactly as in ALGO_AS_CODED in model M0 (quadratics, cross-block curvature): unclipped, then clip as a
   bias term from report-norm tails at c×median. Target E[F_π(θ_T)−F_π*] ≤ (1−ημ_eff)^T Δ₀ + Φ_A(σ²,ρ,c,β,η_s,K,p,s),
   all constants explicit. Quantify the fixed-point bias from reporter renormalisation and local drift; do not assume it away.
2. A1.PL: smooth + μ-PL with gradient dissimilarity split top/lower; non-convex 1/√T sketch.
3. D.1: mean-square stability region in (η·τ_eff·η_s, β, c); exact amplification factor; account of ~1-in-30 blow-ups.
4. METHOD_IDEAS.md per GOAL_UPDATE (optimal weights/rescale; stable replacement for the amplified short report).
