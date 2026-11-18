# Exploratory M0 facts, round 1 — EXPLORATORY, NOT CLAIMS

Script `swarm/falsifier/explore_round1.py` (raw output `explore_round1.out`, data `explore_round1.json`), simulator
`m0_sim.py` (self-test 11/11 PASS). Seeds ≥ 1000. Setting unless stated: GPT-2 participation/step constants
(K=5, s=(40,20,10,4,2), p=(1,.9,.8,.6,.5), q=(0,.05,.1,.3,.3), π uniform, clients 3,4 weak reaching the top 2 of
L=12 blocks, ρ=0.70355), d=2 (P=24), Hessian eigenvalues in [0.2,1], constant local lr 0.02, offsets per coordinate
std τ_top=τ_low=1 unless swept, F_π* ≈ 5.2–5.9 in these worlds (world seeds 1000–1002). "Excess" = F_π − F_π*.
These are toy numbers on arbitrary scales: they show mechanisms and signs, not GPT-2 magnitudes.

## (a) Is COVER's mean fixed point argmin F_π? — No.
Exact enumeration (`mean_fixed_point`, no clip; checked against MC mean map and the deterministic run to 1e-15).
Excess at the mean fixed point, 18 worlds (γ ∈ {0,.3,.8}, h ∈ {0,.5}): COVER 0.087–0.153, full-same oracle
0.071–0.125, top-only FedNova 0.55–0.82, top-same ≈ FedNova. Cross-block coupling γ barely matters for the fixed point.
**Mechanism (main one): availability distorts the weights.** As lr → 0 the fixed point minimises Σ_k ϖ_k F_k with
ϖ_k ∝ π_k·E[1{k∈R}/π(R)] — numerically ϖ = (0.298, 0.256, 0.217, 0.136, 0.093) under COVER (π = 0.2 each), because
the reporter-renormalised uniform mean favours always-present clients (02_math/02's objective inconsistency, here for
FedNova-uniform). The excess at lr → 0 is 0.125 (world 1000) and *falls* slightly with lr (0.092 at lr 0.02, 0.073
at 0.05): local drift partly offsets the distortion here — a coincidence of this world, not a law. So COVER removes the
lower-block coverage bias but keeps an O(‖ϖ − π‖²·heterogeneity) bias that neither arm fixes.
→ METHOD idea: inverse-availability per-block weights (π_k/P(k∈R_l) with a variance cost) — note the repo's E14–E19
IPW attempts, which lost at finite T; a theorem must price the variance.

## (b) Top-only lower-block bias vs heterogeneity
Mean-fixed-point excess vs τ_low (τ_top=1, γ=.3, h=.5, mean of 3 worlds):

| τ_low | 0 | 0.25 | 0.5 | 1 | 2 |
|---|---|---|---|---|---|
| FedNova (top-only) | 0.016 | 0.058 | 0.187 | 0.705 | 2.78 |
| COVER | 0.019 | 0.025 | 0.043 | 0.114 | 0.399 |
| full-same (oracle) | 0.015 | 0.020 | 0.035 | 0.093 | 0.327 |

Top-only bias grows ≈ ∝ τ²_low (×3.8 per doubling, the τ_low=0 intercept is the top/participation part); COVER's grows
≈ 7× slower. At τ_low = 0 COVER's fixed point is slightly *worse* than FedNova's (0.019 vs 0.016): with no lower
heterogeneity, sending weak clients' fewer-step reports to all blocks only adds weight distortion.

## (c) ρ-sweep and the equal-compute split — no clean U-curve; the dominant variance term is the τ_eff/a amplification
Stationary excess (exact engine, T=3000, S=200, burn-in half; world 1000, γ=.3, h=.5).
**(c1) ρ as a free parameter** (weak clients run ⌊ρs+u⌋ full-depth steps; ρ ≠ 0.70355 is *not* equal compute):

| σ, τ_low | FedNova | ρ=.1 | .25 | .4 | .55 | .7035 | .85 | 1.0 |
|---|---|---|---|---|---|---|---|---|
| .25, .25 | 0.064 | 0.087 | 0.055 | 0.043 | 0.035 | 0.032 | 0.030 | 0.028 |
| .25, 1 | 0.721 | 0.524 | 0.272 | 0.202 | 0.159 | 0.146 | 0.136 | 0.127 |
| 1, 1 | 0.769 | 0.598 | 0.391 | 0.318 | 0.269 | 0.244 | 0.225 | 0.208 |
| 3, .25 | **0.520** | 0.799 | 1.186 | 1.144 | 1.080 | 0.965 | 0.878 | 0.797 |
| 3, 1 | 1.177 | 1.236 | 1.405 | 1.304 | 1.204 | 1.079 | 0.984 | 0.896 |
(σ=1, τ_low=.25 row: see `explore_round1.out`.)
Monotone in ρ except at high noise, where excess **peaks at ρ≈0.25** and *falls* at ρ=0.1: at ρ=0.1 the weak clients
(s=4,2) mostly get a=0 and do not report at all, at ρ=.25 they send 1-step reports that FedNova-uniform scales by
τ_eff = 15.2. **Crossover reproduced in M0:** σ=3, τ_low=0.25 (noise ≫ lower heterogeneity, H/S1-like) top-only FedNova
0.520 beats COVER 0.965; at τ_low = 1 COVER wins at every σ tried.

**(c2) the real equal-compute knob: split φ** (`explore_split.py`, step engine, T=1500, S=100): weak client runs
⌊φρs+u⌋ full-depth then ⌊(1−φ)s+u⌋ top-only steps (expected cost s for all φ; φ=0 ≈ FedNova, φ=1 = COVER):

| σ, τ_low | φ=0 | .25 | .5 | .75 | 1 |
|---|---|---|---|---|---|
| .25, .25 | 0.063 | 0.040 | 0.034 | 0.032 | 0.032 |
| .25, 1 | 0.720 | 0.277 | 0.164 | **0.142** | 0.147 |
| 1, .25 | **0.111** | 0.150 | 0.155 | 0.143 | 0.130 |
| 1, 1 | 0.767 | 0.386 | 0.286 | 0.252 | 0.244 |
| 3, .25 | **0.519** | 1.084 | 1.190 | 1.083 | 0.964 |
| 3, 1 | 1.173 | 1.320 | 1.321 | 1.192 | **1.078** |
Interior optimum only once (φ=.75, low noise/high heterogeneity, 3% gain over COVER, within MC noise?). At moderate/high
noise the curve is an **inverted U** (worst at φ≈0.25–0.5): a small full-depth phase produces 0–1-step lower-block
reports that the τ_eff rescale amplifies 15×, so the variance cost is paid without much bias removal. So under the
coded aggregator the optimal split is bang-bang (φ ∈ {0,1}) in 5/6 regimes. A ρ*/φ* closed form for COVER-as-coded
would therefore mostly predict an endpoint; an interior U-curve needs an aggregator that does not amplify short
reports. → METHOD idea: weight reports by steps run (w ∝ π_k a_k / Σ π_j a_j, i.e. FedAvg-like per block, or the
inverse-variance weight a_k/(σ² + a_k·bias²)) — this kills the 1-step amplification and should restore an interior φ*.
Test it in m0_sim via `aggregate=` before anyone proves it.

## (d) Blow-up frontier in (η_s, β, c): it coincides with the MEAN map's spectral radius = 1; clip does not move it
Sources: `explore_round1.out` (L=12, GPT-2 grid + (1,.9),(2,.5),(3,0),(5,0); lr0 ∈ {.02,.05}; σ=1; Gauss and t3;
T=2000, S=200) and `explore_stab.out` (L=4, η_s ∈ {1…14}, β ∈ {0,.5,.9}, lr0=.05, with the exact mean-map spectral
radius from `mean_fixed_point`).
- L=12 grid: **0 blow-ups in all 64 (Gauss) + 16 (t3, lr .02) runs** except η_s=5, β=0, lr0=.05: 200/200 blow up for all
  four arms. The tuned GPT-2 grid {(1,0),(.3,.5),(1,.5),(.1,.9)} is deep inside the stable region in M0.
- L=4 frontier: blow-up fraction is **exactly 0 when the mean radius < 1 and exactly 1 when > 1**, for every arm, with
  and without clip, Gaussian and Student-t(3): β=0 edge between η_s=4 (radius .687) and 5 (1.109); β=.5 between 6 and 8;
  β=.9 between 8 and 10. Time to blow-up shrinks as the radius grows (median round 150 at radius 1.11, 9 at 4.9).
  COVER and FedNova radii differ only in the 3rd decimal.
- So in M0 with these constants there is **no stochastic (amplification-driven) blow-up regime**: the GPT-2 1-in-30
  COVER-clip blow-up (X seed 75) is NOT reproduced by the linear dynamics. Candidate explanations to test, not claims:
  non-quadratic loss (curvature growth along the trajectory), the decaying lr with T=40 (transient, not stationary),
  much heavier report tails than t3, or the second-moment edge being close to the mean edge only because σ is small
  relative to curvature here. Track D must either find a regime where the second-moment edge separates from the mean
  edge, or say the observed blow-up is outside M0.
- Clip at c=2 changes stationary excess by ≤ 10% (sometimes lower, e.g. η_s=5,lr .02: 1.16 vs 1.31) and never changes
  stability.

## (e) Clip binding vs |R_l| and noise — NOT RUN (job cut off before section (e)); analytic part only
- |R_l| ≤ 2 ⇒ the c=2 clip never binds (cap = 2·median = n₁+n₂ ≥ max); verified in the self-test (0 binds in 200×50
  block-rounds). On GPT-2 lower blocks under top-only R_l ⊆ {0,1,2} (≤ 3 reporters), under COVER up to 5.
- The binding-frequency table per |R_l| and σ is pending: one ~1-minute run of section (e) of `explore_round1.py`
  (counters already implemented in `make_clip_median`).

## One-line summary
(a) COVER's fixed point ≠ argmin F_π: availability distorts weights to ϖ≈(.30,.26,.22,.14,.09); excess 0.09–0.15 vs
top-only 0.55–0.82. (b) top-only bias ∝ τ²_low, COVER's ~7× flatter; at τ_low=0 COVER is slightly worse. (c) no U-curve
under the coded aggregator: equal-compute split is bang-bang, inverted-U at high noise from τ_eff/a amplification;
crossover (FedNova wins at σ ≫ τ_low) reproduced. (d) blow-up frontier = mean-map radius 1 exactly, clip-independent,
no stochastic blow-ups. (e) pending; c=2 never binds with ≤ 2 reporters.
