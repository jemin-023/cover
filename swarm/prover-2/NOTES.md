# prover-2 NOTES (resume file; update after every finished lemma)

Tracks: B (lower bound: B.1, B.2) and E (E.R4, E.R3, E.IMP). Also METHOD_IDEAS.md (GOAL_UPDATE.md).
Binding inputs read: BRIEF_COMMON, SWARM_PROMPT §0-2,§5, ALGO_AS_CODED (+ addendum 04:35, items 1-9), 07_coverage_floor,
AUDIT_FIXES (A07-*, R-*), 02/04/06, D2 (code/lm/separability.py + results/lm/separability*), GOAL_UPDATE.

## Key decisions (do not re-derive)
- M0 parametrisation: F_k(θ) = ½θᵀH_kθ − b_kᵀθ (+const). Gradient g_k(θ) = H_kθ − b_k. Offsets in GRADIENT units
  b_k (= −g_k(0), the gradient at the reference/start point). Optimum offsets θ_k = H_k^{-1}b_k.
- Visible/invisible split (Lemma B1.1): a weak client's top-block oracle ∇_tF_k(θ) at ALL θ identifies F_k modulo a
  function of θ_low alone. In M0 the invisible part is ψ_k(θ_ℓ) = ½θ_ℓᵀH_{k,ℓℓ}θ_ℓ − b_{k,ℓ}ᵀθ_ℓ; H_{k,ℓt} is VISIBLE
  (symmetry). So the cross-block-curvature leak is inside the conditioning automatically when r is defined on b.
- 𝒢 = σ(all H_k (granted), strong b_k, weak b_{k,t}, noise, coins, exogenous sketch A). History ⊆ 𝒢 (Lemma B1.2, induction).
- r := E tr Cov(S_ℓ | 𝒢) / tr Cov(S_ℓ), S_ℓ = Σ_{k∈W} π_k b_{k,ℓ}; V_W := tr Cov(S_ℓ).
- Floors (any θ̂ measurable in history, any round): gradient units E‖∇_ℓF_π(θ̂)‖² ≥ r·V_W (curvature-free);
  loss units E[F_π(θ̂) − F*] ≥ ½E tr(S_π^{-1}Cov(S_ℓ|𝒢)) ≥ r·V_W/(2λ_max(S_π)), S_π = Schur compl. of H_π on low block.
  Exact (attained by posterior mean with 𝒢 known). No Gaussianity needed for these (r is the MMSE residual).
  Gaussian => r = r_lin (Schur complement of Σ_b). Linear rules (affine in obs., coins-dependent coefficients) =>
  floor with r_lin, distribution-free.
- Unseen domain (Thm B.1-U): b_{k,ℓ} = μ_ℓ + A_{d}(x_k − μ_t) + e_k, maps A_d indep across domains, E A_d = Ā;
  domain "lower-unseen" => r_unseen = [tr(ΓΣ_x)+trΣ_e]/V, Γ = E(A_d−Ā)ᵀ(A_d−Ā). Any rule, no Gaussianity.
- Sketch (addendum item 5): strict structure = sketch "reach" (A exogenous to weak lower offsets) -> floor as above.
  sketch "all": theorem holds with r_all = residual given 𝒢 ∨ σ(A) ≤ r_reach; not quantified (open). Top-only FedNova's
  own fixed-point identity is unaffected by the sketch (it changes coordinates, not the aggregation rule).
- D2 mapping: at start point (B=0) D2's z,x are exactly −b_{k,ℓ}, −b_{k,t} (gradient at 0) of M0; D2 uses ridge
  (linear, estimated map, noisy x, n=16/19) => D2 err is an UPPER-type proxy of r_lin ≥ r_MMSE. Within (0.08-0.17)
  = shared-domain case; new (0.91-1.23) = unseen case (world X: client k = domain k, so the weak clients are unseen).
- COVER-as-coded mean field (unclipped, M0, const η): drift ∝ Σ_k ρ_k P̄_k ∇F_k, ρ_k = π_k E[I_k/Σ_{R}π_j], P̄_k =
  E[(1/a)Σ_{s<a}(I−ηH_k)^s]. Fixed point θ°=argmin F_ρ-like, NOT θ*_π (participation bias) -> B.2 constant-factor
  matching FAILS for COVER-as-coded under heterogeneous availability; holds only if ρ ∝ π (or HT/IPW weights).
- R4: n=|R_l|. n≤2: unbounded for every c>0 (cap grows with own norm). n≥3: own term ≤ w_k c M_hi(others);
  sensitivity ∈ [2w_k c M_hi, 2w_k c M_hi + (1−w_k)c(M_hi−M_lo)]. Coalition breakdown at m ≥ ⌈n/2⌉.
  Clip shrinks noisy (weak) reports more: a quiet down-weighting channel (E clip(y) = γ μ, γ<1).
- R3 (unclipped M0, exact): θ°_{−k} − θ° = G'^{-1}[ρ_kP̄_k∇F_k(θ°) − Σ_{j≠k}(ρ'_j−ρ_j)P̄_j∇F_j(θ°)], ρ' ≥ ρ, Σ(ρ'−ρ) ≤ ρ_k.
  Clipped: transfer via strong monotonicity μ of clipped mean field (assumption) + R4 sensitivity.
- IMP: departed unique-domain client: floor ½π_k² E tr(H_π^{-1}Cov(b_k|𝒢_dep)), invariant to other clients' allocation.

## Numbers (GPT-2 config, from addendum)
P(report) COVER: (1, .89775, .792, .5344, .3805); top-only: (1, .89775, .792, .5550, .4250). Σ_W π_k² = 0.08.

## Status / files
- [x] B.1 statement/proof (DRAFT-PROOF; B.1_statement.md, B.1_proof.md; num/b1_floor_check.{py,out}, num/b1_sympy.{py,out})
      Part E (sketch=all) and Remark B.1-N are SKETCH/open.
- [x] METHOD_IDEAS.md first version (I1-I6; I2 probe-and-predict and I3 expected-step normalisation are the leads)
- [x] E.R4 (DRAFT-PROOF; E.R4_statement.md, E.R4_proof.md; num/r4_check.{py,out}, seed 1011).
      Key numbers: P(n≤2) COVER 0.0942, top-only lower 0.2890; COVER objective weights ρ = (.298,.256,.217,.136,.093).
- [x] E.R3 (DRAFT-PROOF unclipped exact; clipped R3.4 conditional on strong monotonicity B1). num/r3_check (seed 1013).
- [x] E.IMP (DRAFT-PROOF, any prior; innovations ỹ = y − U_aθ make 𝒵_k free of other clients). IMP.4: coded algos'
      stationary mean pays prior variance π_k² tr Cov(b_k); floor pays posterior; gap = value of memory.
- [ ] B.2 statement
- numerics: swarm/prover-2/num/*.py, seeds >= 1000 (used: 1001, 1007, 1009).
