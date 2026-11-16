# Goal update from the user, 2026-11-17 (binding; overrides SWARM_PROMPT where they differ)

The package must deliver a **genuinely new training method**: effective, novel, and mathematically proven.
Analysing COVER as coded is necessary groundwork but is not the deliverable by itself.

What this changes
- The novelty gate (SWARM_PROMPT §8) is the primary target. Claim **C.3 (new method)** is required.
- Every prover, while analysing COVER, records in `swarm/<you>/METHOD_IDEAS.md` each place where the analysis shows
  COVER is suboptimal and what the mathematics says the better rule is (e.g. the variance-optimal aggregation
  weights when reports come from different step counts instead of the uniform mean with τ_eff rescale; the
  bias-variance-optimal per-block step split; a gate that provably never loses to top-only; using the measured
  predictability residual r to borrow lower-block information from top-block reports when r is small and to demand
  coverage only when r is large; a stable replacement for the 1–2-step amplified report).
- A candidate method counts only if (i) it is derived from a theorem, i.e. it is the minimiser/optimal rule of a
  stated problem and not a heuristic; (ii) it has a proven guarantee COVER and top-only FedNova lack (e.g. no-regret
  against both, or minimax optimality within a constant); (iii) it is implementable under the same compute, memory
  and communication constraints as COVER; (iv) it wins in simulation in M0 and then on the small nets and GPT-2 on
  pre-registered fresh seeds; (v) a primary-source prior-art check finds no paper that already has it.
- Honesty rule unchanged: if no such method survives, the package says so and gives the strongest true result.
