# prover-2 NOTES (resume file; update after every finished lemma)

Tracks: B (B.1, B.2) and E (E.R4, E.R3, E.IMP). Also METHOD_IDEAS.md (GOAL_UPDATE.md).
Inputs read: BRIEF_COMMON, SWARM_PROMPT §0-2,§5, ALGO_AS_CODED (+ addendum items 1-9), 07, AUDIT_FIXES, 02/04/06, D2
(code/lm/separability.py, results/lm/separability*), GOAL_UPDATE, referee r1 reviews (swarm/reviews/*_r1.md).

## State at end of round 1 (all files under swarm/prover-2/)
| claim | files | status (self) |
|---|---|---|
| B.1 | B.1_statement.md (rev r1 + E1–E5), B.1_proof.md, B.1_response_r1/r2.md | REFEREE-SIGNED; DRAFT-PROOF (Thm B.1, Cor G/L/M/H, Thm U); Part E quant. + Remark N SKETCH |
| B.2 | B.2_statement.md (rev r1, proofs inline), B.2_response_r1.md | DRAFT-PROOF B.2a (Gaussian, known H, oracle attains), B.2b, B.2-W, B.2-N (HB β<1, common H), B.2-X r*(ηh); B.2d OPEN |
| E.R4 | E.R4_statement.md (rev r1 + r2 fixes), E.R4_proof.md, E.R4_response_r1/r2.md | DRAFT-PROOF (R4.1-R4.5 exact, R4.6 γ≤1); γ-monotone = conjecture |
| E.R3 | E.R3_statement.md (rev r1), E.R3_proof.md, E.R3_response_r1.md | DRAFT-PROOF unclipped exact; R3.4 clipped conditional on B1 (strong monotonicity) |
| E.IMP | E.IMP_statement.md (rev r1, C2′), E.IMP_proof.md, E.IMP_response_r1.md | DRAFT-PROOF (any prior); IMP.3 first order |
Numerics (seeds used 1001,1007,1009,1011,1013,1017,1019): num/b1_floor_check, b1_sympy, r4_check, r4_exact, r3_check,
b2_check (.py + .out). All pass.

## Key decisions (do not re-derive)
- M0: F_k = ½θᵀH_kθ − b_kᵀθ, H_k DETERMINISTIC (A1 is a model restriction; random H correlated with b breaks the
  theorem — referee scripts/b1_random_H_leak.py; Cor B.1-H is what survives: condition on visible curvature, inf over x).
- 𝒢 = σ(b_S, b_{W,t}, Ξ); r = E‖S_ℓ − E[S_ℓ|𝒢]‖²/V_W. Floors: grad E‖∇_ℓF_π(θ̂)‖² ≥ rV_W; loss ½E tr(S_π^{-1}Cov) ≥ rV_W/(2λ_max(S_π)).
  It is a BAYES floor; frequentist form Cor B.1-M (uniform-ball class, ½tr(S_π^{-1})Σπ_k²δ_k²/(D_ℓ+2)).
- No GPT-2 floor certified: D2 = upper-type proxy. Certification needs many-domain Γ lower bound (Thm B.1-U) + λ_max upper bound.
- COVER as coded: information floor 0 but algorithmic participation-tilt floor; B.2-W: E‖∇_ℓF_π(θ°)‖² = Σ(ω_k(h)−π_k)²τ²
  (η→0: ‖ρ−π‖²D_ℓτ²; COVER 0.0286, top-only lower 0.1399). B.2-N: constant-factor matching with 𝔐_C FAILS for COVER as
  coded (ρ≠π); needs HT weights + decaying steps + non-binding clip (B.2d sketch). r* = 0.357 (B.2-X).
- R4 exact worst case S* = max(2w c M_hi, w(cM_hi + λ_lo) + Ψ(M_hi) − Ψ(M_lo)); n ≤ 2 unbounded (P = .0942 COVER,
  .2890 top-only lower); availability tilt = quiet dominance (client 0 .298); exact M0 weights reverse at ηh≈0.2.
- R3 exact: θ°'−θ° = G'^{-1}[ρ_kP̄_k∇F_k(θ°) − Σ_{j≠k}(ρ'_j−ρ_j)P̄_j∇F_j(θ°)], Σ(ρ'−ρ) = ρ_k on GPT-2.
- IMP: floor π_k²E tr Cov(b_k|𝒵_k) (innovations ỹ = y − U_aθ), invariant to others' allocation; coded algos pay prior var.

## Round 2 (referee: B.1 SIGNED; others SIGN-AFTER-FIXES; reviews in swarm/referee/review_*.md)
Progress: [x] B.1 E1–E5 + B.1_response_r2  [x] E.R4 r2 fixes 1–3 + E.R4_response_r2
[x] B.2 fixes 1–5 (+ num/b2_hb_check) + B.2_response_r1 DONE — (Gaussian+known H headline; oracle estimator, achievability OPEN; δ>0 conditional; HB β>0 proof via
    per-eigendirection 2x2 companion norm; r*(ηh) table .357/.263/.115/.131/.287/.797) + B.2_response_r1
[x] E.R3 fixes 1–3 + E.R3_response_r1 DONE — (empty post-drop set: conditioned recursion, same fixed point; retitle; η-dependence) + response
[x] E.IMP fixes 1–4 + E.IMP_response_r1 DONE — (C2′: b_k = m_k(ψ) + ε_k; idiosyncratic floor invariant; shared part = what coverage of others
    recovers: E‖E[b_k|𝒢∨ψ] − E[b_k|𝒢]‖²; worlds L (common teacher shift) and X (shared base component) violate C2;
    no GPT-2 departure experiment; first-order bullet; "under C2") + response

## Open / next round
1. B.1 Part E: quantify what the top-8 sketch subspace reveals (random-matrix conditioning) — open.
2. R3.4: prove or refute strong monotonicity of the clipped mean field in M0 (maybe for isotropic H).
3. B.2d: prove the matching upper bound with HT weights (coordinate with prover-1/3 constants).
4. γ monotone in noise (R4.6 conjecture).
5. METHOD_IDEAS I2 (probe-and-predict) — M0 exact risk vs ε, needs prover-3's recursion; I3 expected-step normalisation
   (hand to prover-1 for stability).
