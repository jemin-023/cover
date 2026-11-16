# m0_sim.py — API (falsifier's independent M0 simulator)

Run with `swarm/venv/bin/python` from `swarm/falsifier/`. Self-test: `python m0_sim.py selftest` (11 checks, ~20 s).

## Model
`World` (dataclass): `H (K,P,P)`, `th (K,P)` client minimisers, `L, d` (P=L·d), `pi, s, p, q, lowest, sigma (K,)`,
`noise` = `"gauss"` or `"t<nu>"` (Student-t scaled to variance σ²; ν>2). σ_k is the **per-coordinate** std of the
additive per-step gradient noise (same convention as `fedlora.tau2` "noise"). `w.opt()` → (θ*, F*), `w.F(TH)`,
`w.tau_eff` = Σ π_k s_k.

`make_world(seed, K=5, L=12, d=2, lam=(.2,1), gamma, h_het, tau_top, tau_low, r_low, top_k=2, s,p,q,pi,weak, sigma,
noise)` — defaults are the GPT-2 constants (s=(40,20,10,4,2), p, q, π uniform, clients 3,4 weak reaching the top 2
blocks). `gamma`: cross-block coupling (0 = block-diagonal H). `h_het`: Hessian heterogeneity. `tau_low/tau_top`:
per-coordinate std of client offsets on lower/top blocks. `r_low`: lower offsets = √(1−r)·(linear map of top offsets)
+ √r·noise (predictability residual knob).

## Algorithm
`Algo(arm, rho=0.70355 (=C_RATIO), eta_s, beta, lr0, decay=None|float, clip=None|c|callable, alloc=None|callable,
aggregate=None|callable)`. Built-in arms: `COVER`, `FedNova` (top-only, s steps), `top-same` (top-only, ⌊ρs+u⌋),
`full-same` (oracle, not equal compute); suffix `-clip` → c=2 median clip.

Pluggable functions (for new candidate methods at equal compute):
- `alloc(w, rho, U, t) -> (a (S,K) int, low (S,K) int)` steps before presence/crash, lowest trained block; or a list
  of phases `[(a1,low1),(a2,low2)]` (step engine only; crash truncates phases in order).
- `clip(y (S,K,L,d), R (S,K,L) bool, ctx) -> ytilde`. `make_clip_median(c)` = code's `clip_reports`.
- `aggregate(ytilde, R, counts (S,K,L), ctx) -> (g (S,L,d), has (S,L))`; server applies m←βm−lr·g, θ←θ+η_s m on
  blocks with `has`. Default `agg_fednova_uniform` (τ_eff·reporter-renormalised π-mean). `ctx` has `world, algo,
  t, lr, a, present, raw (S,K,L,d), counts, stats`.
- Reports passed in are y = −raw/(lr·counts) per block (path-average gradient), as coded.

`simulate(w, algo, T, S, seed, engine="auto"|"exact"|"step", th0, rec_every, burn=0.5, blow=1e6, part_seed)` →
dict: `traj (n_rec,S)` excess F_π−F* (NaN after blow-up), `rec_t`, `blown, blow_t`, `stat_mean, stat_cov,
stat_excess` (rounds ≥ burn·T, non-blown seeds), `excess_final, th_final, stats` (clip-binding counts by |R_l|,
steps run), `secs`. Use the same `part_seed` across arms for paired participation/crash/rounding draws.
`exact` engine (constant lr, Gaussian) samples the local run from its exact Gaussian law; `step` is the explicit loop.

Mean dynamics: `mean_fixed_point(w, arm, rho, lr)` exact enumeration (default aggregator, no clip) →
(θ̄, B_k) with E[g(θ)] = Σ_k B_k(θ−θ_k). `mean_map_mc(w, algo, n)` → MC affine one-round map + fixed point for ANY
linear pluggable method (β=0).

## CLI
`python m0_sim.py run --arms COVER FedNova COVER-clip --T 2000 --S 200 --sigma 1 --eta_s 1 --beta 0.5`
`python m0_sim.py fixedpoint --arms COVER FedNova top-same --gamma 0.3`

## Differences from fedlora.py (deliberate)
Quadratic losses + additive noise instead of GPT-2 minibatches; participation draws are generated per round (same law,
different stream order); θ₀ = 0; blow-up = non-finite or ‖θ−θ*‖_∞ > `blow`.
