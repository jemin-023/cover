# COVER+PW: plan-normalised partial work (D2 dropout and churn, 2026-12-11)

Status: maths **Lean-checked** (`lean/Audit/D2PartialWork.lean`, 11 theorems, standard axioms, full build 2026-12-11).
Small-net prereg (`prereg_pw_smallnet.md`, seeds 4100-4139, `conf_pw_rules.txt`): **NOT ALL PASS**. H1 failed
(CH plain blow-ups 23 vs SAFE2 40, a 42 % cut; the rule needed ≤ 20). H2-H4 passed: X PP2 cost +0.003 (S2) / +0.0075
(REV); DM/S8/D0/RJ PP2 dF ≤ +0.0071 with no extra blow-ups; CH PP2 mean dF −0.015 in both worlds, PP2 blow-ups 6 vs 8.
So no GPT-2 prereg (step 5b). PW is a partial churn stabiliser with near-zero cost elsewhere.

## 1. Problem (from DR1, `research/2026-12-09_dropout/REPORT.md`)
Under high churn (every device 50 % available, 30 % mid-round crashes) SAFE2's raw iterate went above the untrained
loss on 2/4 GPT-2 seeds at the eval marks (4/4 by per-round traces), with excursions at rounds 4-13 when **2-4 devices
reported**, not 1. DR1's post hoc hypothesis: crashed reports with few local steps, each scaled up to τ_eff while the
local learning rate is still high. The small net reproduces the failure (SAFE2 plain blow-ups 6/10 dev seeds in CH, both
worlds S2 and REV).

## 2. Mechanism and rule
COVER aggregates FedNova-style: client k, allocated τ_k local steps, reports its per-step displacement Δ_k/(lr·a_k)
where a_k is the number of steps it actually completed, and the server applies τ_eff × the weighted mean. A crash
(or a deadline) gives a_k < τ_k, so its displacement is amplified by τ_eff/a_k, up to τ_eff (15.2 on GPT-2) for a
1-step report.

Linear extrapolation is wrong when the local run saturates. On a local quadratic with contraction ρ = 1 − lr·h ∈ [0,1),
Δ(a) = (1 − ρ^a) e = lr·h·s(a)·e with s(a) = Σ_{i<a} ρ^i. Then:

- **PW3 lemma** s(a)/a is nonincreasing (b·s(a) ≥ a·s(b) for a ≤ b). [Lean: `avg_anti`, `s_mono`, `geom_s_mul`, `disp_eq`]
- **PW3a (FedNova overshoot)** for 0 < a ≤ b: (b/a)(1 − ρ^a) ≥ 1 − ρ^b, i.e. a short run extrapolated linearly to
  b steps overshoots the true b-step displacement. [Lean: `fednova_overshoot`]
- **PW3b** for a 1-step report scaled to τ steps the overshoot ratio is τ/s(τ) ≥ τ(1 − ρ) = τ·lr·h (ρ ≥ 0, τ ≥ 1).
  GPT-2 measured lr·h·s = 2-55 (NEXT_STEPS curvature row), so the overshoot is large there. [Lean: `overshoot_one`]

**COVER+PW rule.** Each client normalises its displacement by its *allocated* step count instead of the completed
one: report Δ_k/(lr·τ_k). Everything else (FedNova-π weights, τ_eff, clip, trust region, PP2) is unchanged.

- **PW1** a_k = τ_k ⇒ the report is unchanged: bitwise SAFE2 in any round without a cut-short report. [`pw_at_plan`]
- **PW2** the PW report is (a_k/τ_k) × the FedNova report, factor in (0,1]: PW only ever shrinks. [`pw_factor`]
- **PW3c** a cut-short report never exceeds the same client's complete report: 0 ≤ 1 − ρ^a ≤ 1 − ρ^τ for a ≤ τ, and
  for a separable quadratic with every ρ_i ∈ [0,1], ‖Δ(a)‖² ≤ ‖Δ(τ)‖². So a crash cannot produce a larger step than
  that client gives in a normal round. [`pw_no_overshoot`, `pw_no_overshoot_sep`]
- **PW4 (cost)** in the linear (non-saturated) regime with constant gradients g_k, FedNova is exact and PW is biased:
  ‖Σ w_k (1 − a_k/τ_k) g_k‖ ≤ Σ w_k (1 − a_k/τ_k)‖g_k‖. The bias is bounded by the crash-weighted mass and is zero in
  rounds without crashes. [`pw_bias_bound`]

Hypotheses (all in the Lean statements): local quadratic model, 0 ≤ ρ ≤ 1 (lr·h ≤ 1; the oscillating regime
lr·h ∈ (1,2) is **not** covered), same start point for the a-step and τ-step runs, separable curvature for the vector
version, w_k ≥ 0 and a_k ≤ τ_k for PW4. Not formalised: stochastic noise, the effect on the full nonconvex training
dynamics (this is what the small net tests).

Deployment notes: PW is a client-side change (the client knows τ_k from COVER's allocation and a_k from its own run);
no extra upload, nothing new for the server, compatible with secure aggregation. In the code a crash keeps partial work
(`core.py` `_plan_meta`), which is the case PW changes.

## 3. Dev evidence (seeds 4000-4009, used; `dev3.jsonl`, `dev5r.jsonl`)
- S2: CH plain blow-ups 3 vs SAFE2 6; X PP2 dF +0.003; other scenarios |PP2 dF| ≤ 0.003.
- REV: CH 1 vs 6; X PP2 dF +0.0097 (in REV the 40-step client is the one with 30 % crashes); DM/D0 +0.010/+0.009.
- Thresholded variants (normalise by max(a, α τ), α = 0.5, 0.25) were weaker on CH; dropping crashed reports
  (DROPC) was worse than SAFE2 on CH. Noise-based server shrinkage (noise floor, Wiener ratio, noise budget,
  finite-population sampling variance) did not reduce CH blow-ups or cost ≥ +0.015 PP2 in X (IDEAS.md).
