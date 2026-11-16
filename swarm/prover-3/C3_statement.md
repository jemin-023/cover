# Claim C.3 — new method: precision-weighted coverage (PW-COVER) (prover-3)

Status: **DRAFT-PROOF** for Thm C3 (i)–(iv) in model M0-lin-RE; numerics in `C3_check_output.txt`,
`C3_mc_output.txt`, `C3_robust_output.txt`. Prior-art check: **not done** (required, GOAL_UPDATE (v)).
Requirement (iv) "wins on small nets and GPT-2 on fresh seeds": **not run**.

## The method
Same client work as COVER (weak clients run ⌊ρs+u⌋ full-depth steps; each client also sends its step count a_k,
already known to the server in the code via `steps`), same FedNova report y_k and τ_eff rescale, same heavy-ball
server. Only the per-block aggregation weights change: for block group g and reporter set R_g with steps n_k,
  **w*_k = h_k (λ + b_k),  h_k = 1/(τ²_g + σ²_g/n_k),  b_k = τ²_g R π_k − τ²_g (R − 1) ν*_k,  λ = (1 − Σ_{R_g} h_j b_j)/Σ_{R_g} h_j,**
where ν* (a K-vector per group, computed once from the participation law) solves the linear system of Thm C3(i),
R is the server's averaging horizon R_HB, and τ²_g, σ²_g are the per-coordinate heterogeneity and per-step noise of
group g (the quantities `fedlora.tau2` already estimates). Δ_g = −ητ_eff Σ_k w*_k y_k. Limits: τ² → 0 gives
w*_k = n_k/Σ_{R_g} n_j (step-proportional, i.e. FedAvg-of-raw-deltas rescaled); σ² → 0 gives a participation-
corrected uniform rule. Compute, memory and communication: identical to COVER (plus one integer per client per round).

## Symbols
As in A2M0/C1; ω = report metadata of a round (who reported which group, steps n_{g,k}); 𝒲 = family of weights
w^g(ω) with w^g_k = 0 off R_g and Σ_k w^g_k = 1 on {R_g ≠ ∅} (any function of ω, signs unrestricted);
𝔄 = finite set of weak-client allocations (COVER ⌊ρs+u⌋ full depth; top-only s; mix(ρ) grid).

## Assumptions
A1–A4, A7–A10 of A2.M0, C-A1 (H = hI), σ²_g > 0, R_HB > 0 known (for (iv): misspecified inputs).

## Theorem C3
(i) **(Optimal weights.)** For each allocation 𝔞 ∈ 𝔄 the RE-averaged stationary excess is
𝓔(𝔞, w) = (D_b/(2hR_HB)) Σ_g J_g(w^g), J_g(w) = T2_g R‖ν − π‖² − T2_g‖ν‖² + E Σ_k (T2_g + S2_g/n_{g,k}) w_k², ν = E w,
a strictly convex quadratic on the affine set 𝒲. Its unique minimiser is w* above, with ν* the unique solution of
  (I + T2_g(R − 1)L) ν = m + T2_g R L π,   m_k = E[1_k h_k/H_R],  L_kj = E[1_k1_j(h_kδ_kj − h_kh_j/H_R)],  H_R = Σ_{R_g} h_j
(the matrix is nonsingular).
(ii) **(No regret against COVER and top-only, known inputs.)** min_{𝔞∈𝔄} 𝓔(𝔞, w*_𝔞) ≤ min(𝓔_COVER, 𝓔_top-only),
strictly unless uniform weights are already optimal for the minimising allocation.
(iii) **(Exact plug-in regret.)** For any feasible ŵ (e.g. w* computed from estimates), J_g(ŵ) − J_g(w*) =
Q_g(ŵ − w*) with Q_g(δ) = T2_g(R − 1)‖Eδ‖² + E Σ_k (T2_g + S2_g/n_k)δ_k² ≥ 0 — second order in the input error.
(iv) **(Safe gate.)** Let the server select, among candidates {COVER, top-only, PW(ŵ)}, the one minimising the
estimated objective Ĵ (same formula, estimated (T2, S2, R)). For any fixed candidate,
|Ĵ − J| ≤ e := |T̂2R̂ − T2R|‖ν−π‖² + |T̂2 − T2| tr C + |Ŝ2 − S2| V (per group, summed), so the selected candidate's regret against the
best of COVER/top-only is ≤ 2 max_candidates |Ĵ − J| (no regret up to estimation error, linear in it).

## Numbers (GPT-2 participation law, measured τ², σ² of X/H/S1; normalised J, ratio to top-only FedNova)
| world | R_HB | COVER | PW-COVER | best possible (PW) |
|---|---|---|---|---|
| X | 0.5 / 0.8 / 1.2 / 3 / 10 | 0.93 / 0.77 / 0.65 / 0.43 / 0.28 | 0.74 / 0.69 / 0.62 / 0.40 / 0.17 | same |
| H | same | 1.36 / 1.18 / 1.02 / 0.67 / 0.38 | 0.79 / 0.79 / 0.76 / 0.61 / 0.33 | same |
| S1 | same | 2.04 / 2.01 / 1.96 / 1.77 / 1.31 | 0.68 / 0.70 / 0.72 / 0.77 / 0.79 | same |
PW-COVER removes the H/S1 loss in this model (it is ≤ top-only in all 15 cells) and improves X.
Literal-MC confirmation on RE draws (`C3_mc_output.txt`): see NOTES / final message.
**Robustness caveat (`C3_robust_output.txt`):** with R̂ wrong by ×3–10 the plug-in can be up to 1.7× worse than the
better baseline (X, true R = 0.5, R̂ = 10); with R̂ within ×2 of R and τ² within ×2 it stays ≤ 1.07× and mostly < 1.
Hence the gate (iv) is part of the method.

## What this does NOT claim
No result outside M0-lin-RE (no drift, common isotropic H, RE offsets): the optimality is Bayes (RE-averaged), not
per instance (MC draw 1 in `C3_mc_output.txt`: PW 0.3736 vs COVER 0.3723 in M0-lin). Not run on small nets / GPT-2.
No prior-art clearance. R_HB is unmeasured on GPT-2.

## Empirical status
τ²_g, σ²_g: measured at the start point (tau_start.jsonl); estimable online. R_HB: unmeasured. All model assumptions as in C1.
