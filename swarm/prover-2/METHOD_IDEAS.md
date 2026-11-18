# prover-2 METHOD_IDEAS (GOAL_UPDATE.md): where my analysis shows COVER is suboptimal, and what the maths says instead

Criteria (GOAL_UPDATE): (i) minimiser of a stated problem, (ii) proven guarantee COVER and top-only FedNova lack,
(iii) same compute/memory/comm, (iv) wins in M0 → small net → GPT-2 on fresh seeds, (v) prior-art check.
Status per idea: DERIVED (I have the optimality proof), CANDIDATE (derivation sketched), or NOTE (not mine to prove).

## I1. Predictive completion = the Bayes-optimal top-only server (from Thm B.1(c)) — DERIVED, not new by itself
The every-rule floor of B.1 is attained by θ̂_B = H_π^{-1} b̃_π, b̃_π = b_π with S_ℓ replaced by E[S_ℓ | 𝒢]. In gradient
form (M0, common Hessian, so gradient offsets do not depend on θ): impute each weak client's missing lower-block report
  ŷ_{k,ℓ}(θ) = ȳ_{S,ℓ}(θ) + m̂(y_{k,t}(θ) − ȳ_{S,t}(θ)),   m̂ = E[b_{k,ℓ} − b̄_ℓ | b_{k,t} − b̄_t, strong clients' pairs],
then aggregate as if the weak client had reported. Gaussian / linear case: m̂(x) = Σ_{ℓt}Σ_{tt}^+ x, fitted on the strong
clients' (top, lower) offset pairs. Needs: (a) enough strong clients covering the weak client's *domain* (r small);
(b) a fitted map (Prop 7.4 risk factor (n−1)/(n−r−1)); (c) server memory O(Σ_b D_b) per weak client.
This is the repo's CK (07 Thm 7.2) — prior art in-repo; on world X it is inert because r_unseen ≈ 0.9+ (B.1-U, D2
"new"). Do not propose it alone. Guarantee it has that FedNova lacks: attains the floor (B.1(c)) in M0 when r is
known; top-only FedNova sits 1.7–3.3× above the floor in `num/b1_floor_check.out`.

## I2. Probe-and-predict (sparse coverage) — CANDIDATE, the most promising idea from Track B
The floor depends on 𝒢, and B.1-U shows *why* r is large on X: the cross-block map is domain-specific (D2 within
0.08–0.17 vs new ≥ 0.91). A weak client that runs a full-depth round only occasionally (probability ε per round,
"probe") puts its OWN (top, lower) pairs into 𝒢. Between probes it runs s_k top-only steps (full step budget on the
top block) and the server predicts its lower block from (last probe memory) + (own within-domain map applied to the
change of its top report). This moves the relevant residual from r_unseen (≈ 0.9) to r_within (≈ 0.1) while paying
the coverage step cost only on probe rounds. M0 (common H) version: lower offsets are θ-independent, so probe memory
is exact and the problem reduces to choosing ε to minimise [probe-noise variance of the stored lower estimate] +
[top-block variance with s vs ρs steps]; with offset drift (non-quadratic) a drift term (staleness × drift rate,
cf. 06 Prop 6.2) enters and the within-client map is what tracks it.
To make it a theorem: (1) M0 stationary risk of P&P as a function of ε (exact, linear recursion; prover-3's machinery);
(2) ε* closed form; (3) show P&P(ε*) ≤ min(COVER, top-only) in M0 with explicit margin; (4) a drift model for (3).
Prior art to check: MIFA / FedVARP memory (all blocks, no probing), FedRolex/FedRA (rotating depth, no prediction),
"partial-layer probing" in heterogeneous FL. Unchecked; do not call it novel yet.

## I3. Expected-step normalisation (variance-optimal per-client step weighting) — DERIVED (small lemma)
FedNova divides each report by the *realised* steps a_k (y = raw/(η a_k)); every report then counts as τ_eff steps,
so a 1-step crashed report carries single-minibatch noise at full weight (the ≈15× amplification). Among rescalings
c(a)·y with E c(a) = 1 (first-order unbiased, η → 0), the noise variance E[c(a)² σ²/a] is minimised by c*(a) = a/E[a]
(Cauchy–Schwarz: 1 = (E[(c/√a)√a])² ≤ E[c²/a]·E[a]), i.e. report raw/(η E[a_k]) — divide by the *expected* steps.
Gain factor E[a]E[1/a] ≥ 1 on that client's noise term (client 4 on GPT-2, no crash: 1.407 × 0.7964 = 1.12; larger
with crash truncation), and the weight of a 1-step report drops from 1 to 1/E[a]. Local-drift (second-order) terms and
the crash law (needs E[a_k] incl. truncation; estimable from reported a_k) not yet handled. Hand to prover-1 (Track D)
/ prover-3; prior-art check needed (FedNova variants, "anarchic FL", random-local-step papers).

## I4. Participation-unbiased (Horvitz–Thompson) weights — NOTE, prior art (FedAU-type), but needed for B.2
COVER as coded renormalises π over the present reporters, so its mean field targets F_ρ with
ρ_k = π_k E[I_k / Σ_{j∈R} π_j] ≠ π_k (computed for GPT-2 in `E.R4_statement.md`), an O(1) bias that no step-size
choice removes. Weights π_k I_k / p_k (not renormalised) make the mean field ∝ ∇F_π. Not new; the B.2 matching
theorem needs it (or ρ ∝ π) to hold at all. Variance cost of HT weights was why IPW lost in the repo (N-Knegative).

## I4b. Exact-M0 finding (E.R4 R4.5 r1): FedNova's 1/a normalisation is only first-order consistent
Along a curvature eigendirection h the coded COVER's objective weight is ω_k(h) ∝ ρ_k p̄_k(h), p̄_k(h) =
E[(1 − (1−ηh)^a)/(aηh)]. For ηh·a ≳ 1 long runs saturate and the step channel reverses (GPT-2 law, ηh = 0.2: client 0
at .091, weak clients at .283/.218). A fully consistent rule needs E[c_k(a)P_k(a)] ∝ π_k·I for all k, which depends on
H_k (not implementable without curvature); I3 (expected-step normalisation) does not fix this either. Any proposed
method should be checked at the exact ηh·a of the GPT-2 schedule, not at first order.

## I4c. Bias-only crossover (B.2 Cor B.2-X): COVER's stationary mean vs EVERY top-only rule
r* = Σ_k(ρ_k − π_k)²τ_k² / Σ_W π_k²τ_k² (= 0.357 on the GPT-2 law with equal τ²). With HT weights the numerator is 0, so
"COVER + HT weights" beats every top-only rule's Bayes floor for every r > 0 in the small-step limit — but pays HT
variance. A gate on r (I6) is only worth it when r < r*.

## I5. Noise-aware clipping — NOTE (prover-1 owns clip bias)
Clipping at c × median shrinks reports in expectation (E[clip(y)] = γμ, γ ≤ 1, `E.R4_statement.md` Lemma R4.6); if γ
is decreasing in the noise level (conjecture, MC-supported) it shrinks a noisy report more than a clean one: a quiet
down-weighting of weak clients, the opposite of what coverage is for.
A rule that clips the *deviation* from a robust centre, or scales the cap by the client's expected noise norm
σ/√E[a_k], would remove this. Not derived.

## I6. r-gated allocation / SafeCOVER link — CANDIDATE
Per weak client choose {COVER, top-only + I1, P&P (I2)} by comparing the B.1 floor r_k π_k² D_ℓ τ²_{low,k} (+ map
estimation penalty) with the variance cost of fewer steps (Track C crossover). r_k is not measurable without that
client's lower-block data, so the gate needs probes (I2) to estimate it: probe rounds double as the r-estimator
(predict the probe's lower offset from its top offset, measure the residual). A no-regret version (explore-then-
commit with a confidence bound on the gain) is the natural SafeCOVER (C.3) theorem. Not derived.
