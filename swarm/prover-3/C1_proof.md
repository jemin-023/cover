# Proof of Theorem C1 (prover-3)

**Step 1 (per-arm excess).** A2.M0 Cor 3 with H = hI applies to each arm separately (both arms satisfy A9 since
client 0 reports every block in both). With blocks as groups of D_b coordinates, per-block σ²_l, τ²_l, and
participation moments depending on the block only through its group g(l) ∈ {T, B} (all blocks of a group share
the reporter set, ALGO_AS_CODED step 3):
  𝓔_arm = (D_b/(2hR_HB)) Σ_l [τ²_l(R_HB‖ν^{g(l)}_arm − π‖² + tr C^{g(l)}_arm) + σ²_l V^{g(l)}_arm].
(Cor 3 is stated with one τ²_g per group; splitting a group into blocks with different τ²_l, σ²_l is the same
computation because E[P_lZXZᵀP_l] = τ²_l tr(X)P_l block by block and the participation moments are block-independent
within a group.)
**Step 2 (difference).** Same (η, η_s, β) ⇒ same h, R_HB, so Δ = 𝓔_COVER − 𝓔_top is the stated linear expression;
under COVER ν^T = ν^B (one reporter set), so the top-group differences are Δ‖ν^T − π‖² = ‖ν_C − π‖² − ‖ν^T_top − π‖² etc.
**Step 3 (threshold).** Δ < 0 ⇔ T2_low(R_HBδ_ν − δ_C) > S2_lowΔV_B + S2_topΔV_T + T2_top(R_HBΔ‖ν^T−π‖² + Δ tr C^T),
dividing by R_HBδ_ν − δ_C > 0 gives H*. Solving the same inequality for R_HB (linear in R_HB) gives R*.
**Step 4 (small-αh form).** R_HB = (1−β)(2(1+β) − αh)/(αh(1+β)) = 2(1−β)/(αh) − (1−β)/(1+β) = 2/(α_eff h) + O(1).
**Step 5 (numbers).** Exact enumeration (`crossover.part_moments`, 2^5 reporter patterns × step laws); the report
probabilities 0.5344/0.3805 (COVER) and 0.5550/0.4250 (top-only) for clients 3/4 coincide with the referee's
independent enumeration (`swarm/referee/algo_check.md` D4). Cor 3 itself was checked against 4000 random-effect draws
of the exact Thm 2 closed form (z = −0.70, −0.35, `C1_check_output.txt`(a)). ∎

| assumption | used in |
|---|---|
| A1–A4, A7–A9 | Step 1 via A2.M0 Thm 2 |
| A10 | Step 1 via Cor 3 |
| C-A1 (H = hI) | Step 1 (traces), Steps 3–4 |
| same (η, η_s, β) for both arms | Step 2 (for separately tuned arms use C1-T40 / evaluate each arm's 𝓔 at its own R_HB) |
