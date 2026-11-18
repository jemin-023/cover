# prover-1 METHOD_IDEAS (per swarm/GOAL_UPDATE.md). Each item: where the analysis shows COVER is suboptimal, what the
# mathematics says the better rule is, its theorem basis, guarantee, cost, status. None is a proven method yet.

## Defects of COVER-as-coded found by A1.M0 / D.1 (facts, with references)
F1. **Participation tilt (exact).** The stationary mean is θ̄ ≠ θ*; the participation part of the bias is
    −Ā^{-1}Σ_k(ν_k − π_k)g_k*, ν_k = π_kP^rep_kω_k (A1.M0 (b)). GPT-2 law: ν = (.298,.256,.217,.136,.093), χ²(ν‖π) = 0.143. The
    renormalised mean over the random reporter set under-weights rarely-present clients (client 4: 0.093 instead of 0.2).
    It does not shrink with α, η, σ or T. Top-only FedNova has the same tilt in its top blocks.
F2. **Amplification.** A report from a_k steps enters with factor τ_eff/a_k (15.2 for a = 1) relative to its own work
    (D.1 (a)). In directions where one local step saturates (x = ηh ≈ 1) the server curvature equals the w-mean of τ_eff/a_k;
    MS stability needs η_s < η_s*(x,β) (closed form, D.1 (b)), which is set by the SIZE of the most amplified configurations.
F3. **Noise.** The aggregate noise is σ²E Σ_R w_k²/a_k (A1.M0 Lemma 4), dominated on GPT-2 by the weak 1–3-step reports
    (≈ 86 % of the sum with π-uniform weights), in every block under COVER.
F4. **Clip blind spots.** c×median cannot act when |R_l| ≤ 2 (c = 2) or when amplified reports are ≥ half of R_l (A1.M0 Lemma 9).

## I1. Calibrated renormalised weights (fixes F1 exactly, keeps Σ_R w = 1)  [most theorem-ready]
Rule: w_k^R = λ_k/Σ_{j∈R}λ_j with static λ solving ν(λ) := (E[χ_kλ_k/λ(R)])_k = π. Then A1.M0 (b)'s participation term is
exactly 0 (only the O(ηΛ a) drift term remains); unlike Horvitz–Thompson w = π_k/P^rep_k it keeps the weights normalised, so the
common-gradient component gets no extra multiplicative variance (A1.M0 Lemma 6's E_t is unchanged in flat directions).
To prove: existence/uniqueness of λ (ν is continuous on the simplex; raising λ_k raises ν_k and lowers every ν_j, j ≠ k —
gross substitutes — which should give uniqueness; fixed-point iteration λ ← λ·π/ν(λ)). Needs P^rep_k (known to the server: it
schedules rounds; or estimated online). Guarantee vs COVER and FedNova: zero first-order participation bias (theirs χ² = 0.143
on GPT-2). Cost: raises client 4's weight by ≈ 2×, hence its amplified contribution → combine with I3/I4.
Prior-art risk: HIGH (inverse-participation reweighting: FedAU-type, MIFA; must be checked by the Scribe — not checked by me).

## I2. "No free lunch" for curvature-blind linear aggregation (a candidate theorem, explains why F2 cannot be weighted away)
Rules Δ = Σ_{k∈R} c_k(R, a) raw_k with c independent of curvature. First-order (flat-direction, x → 0) unbiasedness for F_π
requires E[χ_kc_ka_k] ∝ π_kτ_eff. At x = 1 every raw_k = −e (one step saturates), so client k's sharp-direction contribution
has mean E[χ_kc_k] ≥ π_kτ_eff/a_max,k and second moment ≥ (E[χ_kc_k])²/P^rep_k (Cauchy–Schwarz). For client 4 (a ≤ 2,
q = .38): mean ≥ 1.52 η_s, second moment ≥ 6.1 η_s². Hence, by D.1 (b), every first-order-unbiased curvature-blind rule has
η_s* bounded above by an explicit function of (π_k, P^rep_k, a_max,k, τ_eff), whatever the weights. Consequence: only a rule that
uses curvature information (the clip does, crudely, through the median of saturated reports) can widen the region without
re-introducing bias. Status: idea; the inequality chain above is elementary and should be written as Claim D.2.

## I3. Curvature-saturated report (stable replacement for the amplified 1–2-step report)  [best stability candidate]
In M0 along an eigen-direction, a τ-step run would report φ_τ(x)/φ_a(x) times the a-step report. So the client (or server)
multiplies the a-step report by ψ(a, x̂_k) := φ_τ(x̂_k)/φ_a(x̂_k) = (a/τ)(1 − (1−x̂)^τ)/(1 − (1−x̂)^a), τ = τ_eff — the factor
that converts an a-step path average into the τ_eff-step path average — and the server keeps τ_eff as coded; x̂_k is a
secant (Barzilai–Borwein) estimate of ηh along the report from two consecutive local gradients (a ≥ 2) or from one extra
gradient at θ − ηg_0 (a = 1; at equal compute the weak client gives up one step). ψ → 1 for x → 0 (no change in flat
directions, so first-order unbiasedness is kept) and ψ(a, 1) = a/τ (cancels the amplification exactly). With exact x̂ the
server curvature becomes α_tA_t = η_s Σ_R w_k(1 − (1 − x)^{τ_eff}) ≤ 2η_s for all x ∈ [0, 2]: the MS region of a full-budget
FedNova, uniform in curvature — a guarantee COVER (I2) and clip lack. Communication: one scalar per block. Open: multi-
direction reports (the secant gives one Rayleigh quotient per block, so ψ is exact only for rank-one sharp structure);
noise in x̂; proof that a per-block scalar ψ never increases the MS curvature variance.

## I4. Bias–variance–stability optimal per-block weights (variance-optimal aggregation; a SafeCOVER generalisation)
Small-α stationary error of A1.M0 (d)/(e): B_fp(ν) + (α_eff/4)(V_het + σ²E Σ_R w_k²/a_k). For a target expected weight ν_k the
noise term is minimised by c_k(a) ∝ a (Lagrangian of min E[χc²/a] s.t. E[χc] = ν_k): normalise by EXPECTED steps, not realised
steps (gain on GPT-2 only ≈ 10–13 %, Jensen gap E[1/a] vs 1/E[a]). The larger lever is ν itself: per block l, minimise over
ν_l the explicit quadratic δᵀG_lδ + C_l Σ_k ν_{k,l}²v_k (G_l = heterogeneity Gram of block-l optimum gradients, v_k = σ_l²/E a_k,
δ = ν_l − π); closed form δ* = −(G_l + C_lD_v)^{-1}(C_lD_vπ − λ1). Predicts: IID (G ≈ 0, worlds S1/H) → shift lower-block weight
to long-run reports (COVER → FedNova-like, removing the +0.02 nats); cross-domain (X, G large) → keep π (COVER's gain). If the
family also contains the allocation choice (weak client top-only vs full depth, randomised), it contains both COVER and
top-only FedNova, so its optimum is never worse than either *for the objective being optimised* (M0 stationary error, exact
in the commuting case by A1.M0 (d)). Needs per-block estimates of G_l (cf. `fedlora.tau2` cross-fitted half-means) and σ_l².
Open: estimation error (plug-in), the gap between M0 stationary error and GPT-2 held-out CE, prior art (optimal client
weighting / shrinkage in FL — not checked).

## I5. Majority-safe cap (fixes F4)
Cap relative to the step-weighted median (median of report norms with weights a_k) or relative to the long-run reporters only:
binds whenever amplified reports carry < half of the steps run (always on GPT-2: weak reports carry ≤ 3 of ≥ 40 steps).
Guarantee (in the D.1 scalar model): α_tA^c_t ≤ c·η_sτ_eff·(median saturated φ) in every configuration, including |R| = 2.
Cost: a curvature-blind nonlinear rule, so I2 does not bind it, but it adds clip bias (A1.M0 (f)). Status: idea; easy to test
in check_d1.py (replace the median).

Priority for round 2: I2 (write as Claim D.2, short proof), I3 (M0 theorem along eigen-directions + numerics), I4 (closed form
+ the no-worse-than-both property in M0), I1 existence lemma. I5 as a cheap numeric baseline.
