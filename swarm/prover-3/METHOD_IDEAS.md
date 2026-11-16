# METHOD_IDEAS (prover-3) — where the M0 analysis shows COVER is suboptimal, and what the maths says instead

Ranked by (derived from a theorem?) × (guarantee COVER/top-only lack) × (implementable at equal cost).

1. **PW-COVER: precision-weighted per-block aggregation** — *candidate for C.3, see C3_statement.md (DRAFT-PROOF).*
   Diagnosis (A2.M0 Thm 2 / C.1): COVER's uniform-over-reporters weights give a 1-step weak report (noise σ²) the same
   weight as a 40-step report (σ²/40); the noise term V = E Σ w²/n is what makes COVER lose in S1/H (ΔV_B = +0.027).
   Rule: w_k ∝ 1/(τ²_g + σ²_g/n_k) plus a participation-debias correction; closed-form KKT minimiser of the stationary
   RE error over all metadata-measurable normalised weights. Guarantee: ≤ min(COVER, top-only) with known inputs;
   plug-in regret exactly quadratic; safe gate with linear regret. In M0-lin-RE with GPT-2 law: 0.62–0.79× top-only in
   all of X/H/S1 (COVER: 0.65–2.0×). Weakness: needs R_HB (curvature) within ~×2; Bayes-optimal not per-instance.
2. **Participation debiasing.** COVER's renormalised weights have ‖ν − π‖² = 0.0286 (client 0 weighted 0.298, client 4
   0.093 vs π = 0.2): a stationary bias toward always-present clients, present in BOTH arms. Pure fix (σ² → 0 limit of
   idea 1): choose weights with E w = π (e.g. solve for per-client multipliers). Part of PW.
3. **Gate between COVER and top-only from measured (τ²_low, σ², R_HB)** — C.1 threshold H* (or R*). A pure gate is
   dominated by PW (PW is ≤ both), but the gate in C3(iv) is the safety net when R_HB is unknown.
4. **No interior mix split** (C.2): splitting a weak client's budget between full-depth and top-only steps never beats
   the better endpoint on GPT-2 constants (S2_top/S2_low = 0.016 ≪ c/(1−c)); worst split ρ ≈ 0.25. So "optimal ρ*" is not
   a method on GPT-2; dropped as a C.3 candidate (kept as a falsifiable prediction).
5. **Clip as crude precision weighting** (CLIP_note K3): in the noise-dominated regime the 2×-median clip shrinks
   1-step reports by ≈ 0.66 — a fixed, unprincipled version of idea 1. PW makes the clip unnecessary for variance
   (still possibly useful for robustness / transients — Track D).
6. **τ_eff rescale.** With PW weights the rescale τ_eff only sets the effective server step α; the stationary-optimal α
   trades bias decay vs variance (finite T). Not pursued (couples to Track D stability).
7. Open: drift-aware weights (exact M0 has Ḡ_k = φ_a(ηH)H; weights could also correct the drift bias), and a
   predictability-residual (r) borrowing rule for the lower block from top reports (prover-2/Track B territory).

Prior-art to check (Scribe; I have NOT checked any): FedNova (Wang et al. 2020) normalised averaging; FedAvg step/sample
weighting; inverse-variance / uncertainty-weighted FL aggregation papers; MIFA / FedVARP (participation bias);
"FedAvg with partial participation unbiased weights" (Horvitz–Thompson style). The claimed novelty is the per-block,
coverage-aware, heterogeneity-floored precision weight with participation correction, derived as the exact
stationary minimiser for a heavy-ball server.
