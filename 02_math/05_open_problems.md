# 05 — Open problems and known weaknesses

Ranked by how much they matter for the PS. Status tags match `WORKLOG.md`.

1. **Does the optimizer-aware factor c ever help?** (C10, open)
   Tied on the toy; vacuous on the small net (c saturates at 1). Decisive test: a regime with
   ημ ≪ 1 *and* very noisy clients *and* sparse reporting, where memory alone cannot denoise. If it
   never helps, drop it and keep c = 1 (plain per-round empirical Bayes) for simplicity.

2. **Isotropic variances.** σ², τ², q are scalars per block. LoRA cores have structure (singular-value
   ordering), so a diagonal per-coordinate version (variances per core entry, smoothed over rounds) is the
   natural next step. Cost: 2× server memory.

3. **Estimating τ² when it is tiny or when K is very small.** DerSimonian–Laird clips at 0. With τ² = 0,
   ω reduces to inverse-variance weights (fixed effects) and the influence ceiling disappears.
   Mitigations: floor τ² at a small fraction of the median v; or a Paule–Mandel/REML estimator; or pool
   τ² across blocks with a hierarchical prior.

4. **Adversarial clients.** Thm 1 caps influence against *variance* misreports. A client can still send
   a biased y. Options: Huber-type reweighting inside the random-effects model (M-estimation), NIS test
   (Prop. 6), or centred clipping around the memory. Note too that a client can raise τ̂² by reporting
   outliers, which lowers everyone's ceiling (harmless) and slightly flattens weights.

5. **Departure** (C11, and the user's early-departure question → `06_early_departure.md`). Two separate
   issues. (a) *Keeping* a departed unique client fitted: curvature-corrected memory works exactly on the toy
   and is being tested on the small net (WORKLOG E10/E11). Still open: the cheaper empirical-Fisher variant,
   exit summaries, and hazard-aware curvature requests. (b) *Forgetting* on purpose needs a policy
   (timeout ⇒ π_k := 0, renormalise) and a test that the switch is smooth.

6. **Secure aggregation with memory.** Prop. 7 covers only the memoryless variant. Could clients hold
   their own memory and send `λ_k`-weighted deltas when they return?

7. **Correlated drift.** The memory model treats clients' staleness errors as independent. When the
   server moves along one direction, all stale memories err coherently. A shared-drift term in R(a)
   would capture this.

8. **Choosing the constitution π.** Uniform, tempered and capped are all defensible; the PS says
   only "can't quietly dominate". A principled choice: `π ∝ n^β` with β chosen by the D–K core-stability
   condition (no coalition prefers to leave). Unexplored.

9. **Compute allocation as experimental design.** Posterior variance per block is known at the server, so
   it could *assign* layers/steps to devices to minimise `Var(g_π|y)` under their budgets (a small knapsack
   per round). Turns CHORUS from passive to active.

10. **Plain LoRA (A and B trainable).** CHORUS needs a linear update space. For standard PEFT LoRA, work
    in ΔW-space: Gram entries `⟨B_iA_i, B_jA_j⟩_F = tr((B_iᵀB_j)(A_jA_iᵀ))` are cheap in factored form;
    aggregate by stacking, then re-factorise by truncated SVD (FLoRA/FlexLoRA), folding the residual into
    W₀ (FedEx-LoRA). Variances in ΔW-space then come from per-step factor snapshots. Not implemented.

11. **Exactness vs capacity** (C12b). On the small net, exactness bought nothing and the core lost
    capacity. Compare at equal parameter counts and at higher heterogeneity before claiming accuracy
    benefits from exactness. Its real role in CHORUS is to make the update space linear.
    **Update (E16):** capacity part resolved. FFA-style `ΔW = B Vᵀ` (V = gradient-SVD basis, B trained) is
    exactly linear and matches/beats inexact LoRA at equal size. A random frozen A costs 1.3–2.5 pts.

13. **Local optimizer (E15, from PROJECT_PLAN D6).** All of CHORUS's reports assume SGD: `y = −Δ/(ητ)` is
    a mean gradient and σ² is its noise. With local Adam the step is sign-like (‖Δ‖/τ ≈ equal across clients,
    cos with the gradient ≈ 0.6), FedNova's noise problem disappears and CHORUS ≈ FedNova. Options: (a) mandate
    local SGD (with momentum, normalise by FedNova's ‖a‖₁ = [τ − ρ(1−ρ^τ)/(1−ρ)]/(1−ρ), not τ); (b) an
    Adam-aware report (send raw-gradient running mean m and v instead of Δ); (c) server-side Adam (FedOpt) on
    the CHORUS estimate with local SGD. (c) is the cleanest fit to the theory.
    **Update (E17): (c) fails.** Server Adam worsens CHORUS (10/10 seeds) and rescues the baselines instead.
    Working hypothesis: EB shrinkage lives in update *magnitudes*, which any per-coordinate normalising
    optimizer (local or server) undoes. Remaining options: (a) plain SGD at both ends (current best), server
    momentum-SGD (untested), or (b) an Adam-aware report.
    **Update (E18):** server momentum doesn't reliably help CHORUS either, and FedNova + momentum ties CHORUS on
    F_π while beating it on worst-client accuracy. In steady state, a scalar momentum buffer captures what the
    per-client EB memory buys. Whatever is left must show up under participation shocks (outage, departure).

14. **Reversed compute (E14 REV).** When the data-rich client is the weakest device, FedAvg's p·τ bias
    accidentally rebalances, and step normalisation makes the worst client *worse*. So "fixing" quiet
    dominance is only good relative to the chosen π. Choosing π (problem 8) must not assume the data-rich
    client is also the compute-rich one.

12. **Progressive sharpening** (E8 hypothesis). Secant curvature grew 5 → 56 on the small net. If confirmed,
    staleness variance should be computed with the *current* curvature, not an EMA of old reports.
