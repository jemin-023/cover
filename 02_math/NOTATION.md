# NOTATION — one symbol table for the proof package

Status: groundwork by the Scribe (falsifier), 2026-11-17. Swarm symbols follow `swarm/BRIEF_COMMON.md` rule 7.
Where a repo document uses the same letter for something else, **the swarm meaning wins in this notation file** and the
repo meaning is renamed as shown. Every draft must use the left column.

## Core symbols

| Swarm symbol | Meaning | Code (`code/lm/fedlora.py`) | `docs/TECHNICAL_REPORT.md` | `02_math/07_coverage_floor.md` |
|---|---|---|---|---|
| K | number of clients | `K` (=5) | K | K |
| L | number of blocks (layers); block l = 0 (bottom) … L−1 (top) | `L` (=12) | 12 layers | B blocks, b = 1…B, top block `t` |
| d, D_l | block dimension (M0: d; GPT-2: D_l = # entries of a layer's 3 LoRA-B matrices) | `fed.D[l]` | D_b | D_b |
| π_k | objective weights, F_π = Σ π_k F_k | `PI` (uniform 1/K) | π_k | π_k |
| F_π, F_π* | intended objective and its minimum (M0) | metric `xent` (held-out) | F_π | F_π |
| p_k | availability (presence probability per round) | `AVAIL` | availability | (02_math/02: availability) |
| q_k | mid-round crash probability | `MIDDROP` | crash prob | — |
| s_k | step budget of client k | `TAU` = (40,20,10,4,2) | s_k, also τ_k in 02_math/02 | s |
| a_k | steps actually run this round (after rounding and crash) | `steps` in `run` | "steps actually run" | — |
| ρ | weak-device step ratio (full-depth steps per top-only step at equal compute) | `C_RATIO` (= analytic `C_RATIO_MACS` = 0.70355; `C_RATIO_CKPT` = 0.521) | **c** ("cost ratio", c = 0.70 / 0.704) | **c** = c_top/c_full in Prop 7.3 |
| c | clip level (cap = c · median reporter norm) | `CLIP_KAPPA` (= 2.0) | "2× the median" | — |
| η, η_t | local learning rate, η_t = η_0/(1 + t/decay) | `lr`, `lr0`=0.2, `decay`=20 | η | α (Prop 7.5 server step uses α) |
| η_s | server step | `eta_s` | η_s | α (Prop 7.5: α, α_eff) |
| β | server heavy-ball momentum | `beta` | β | β (Prop 7.5) — **but 7.1 uses β_{k,b} for offsets, see collisions** |
| τ_eff | Σ_k π_k s_k (full budgets) | `tau_eff` (= 15.2) | τ_eff = 15.2 | — |
| y_{k,l} | report: −(θ^{(k)}_{l,end} − θ_{t,l})/(η_t a_k) = path-average stochastic gradient | `rep` in `Fed.local` | y_l = (θ_l − B_l)/(η·steps) | y_{k,b,s} |
| R_l | reporters of block l this round | `ks` in `run` | — | N_b (covering set, full participation); Out_b its complement |
| Π_out,l | π-mass of clients that never reach block l | — | — | Π_out |
| ℓ_k | lowest block client k trains | `LOWEST[k]` (0 or L−2) | lowest_layer | ℓ_k, C_k = {b ≥ ℓ_k} |
| σ² | per-step gradient-noise variance **per coordinate** | `tau2(...)["noise"]` (per coordinate, per minibatch of 8) | v_b in 07 | v_low, v_top |
| τ²_low | lower-block heterogeneity per coordinate = mean over lower blocks of tr Σ_ll/D_l | `tau2(...)["tau2"]`, blocks 0–9 | τ²_low | τ_b² = tr Σ_bb/D_b |
| r | predictability residual 1 − R² (top → lower offsets) | `separability` logs (err) | 1 − R² (D2) | 1 − R_b²; Σ_{b|t} Schur complement |
| H_k | client Hessian (M0: exact) | — | — | — |
| γ | M0 cross-block coupling knob (falsifier simulator) | — | — | the toy's c in Remark 7.1b |
| T | rounds | `CFG["T"]` = 40 | T | R (averaging horizon in Prop 7.3/7.5) |

## Collisions that must be renamed when importing repo results

1. **c**: SUBMISSION and 07 (Prop 7.3) use c for the cost ratio → swarm **ρ**. 07 Remark 7.1b uses c for a cross-block
   curvature coefficient → swarm **γ**. Swarm **c** is only the clip level (code `CLIP_KAPPA`).
2. **ρ**: SUBMISSION §5.9 and `fedlora.py` (`WORLDS`, `make_world(rho)`) use ρ for the own-domain data fraction of a
   world (X ρ=1, H ρ=0.5, S1 ρ=0) → swarm writes **ω** (world mixing). 02_math/02 uses ρ_k for expected normalised
   reporter weights → swarm writes **ϖ_k** (= E[p_k I_k/Σ_j p_j I_j]-type weights). 07 §7.1′ remark uses ρ = 0.8 for a
   lower/top correlation → write **corr**.
3. **β**: 07 §7.1 uses β_{k,b} for client offsets → swarm writes **δ_{k,l}** for offsets; β is momentum only.
4. **R**: 07 uses R, R*, R_HB for averaging horizons (rounds) → swarm writes **N_hor, N*_hor**; R_l is the reporter set;
   `fedlora.R` = LoRA rank 8 → swarm writes **r_LoRA**; r alone is the predictability residual.
5. **τ**: code `TAU` and 02_math/02 τ_k are step budgets → swarm **s_k**; τ²_low / τ_eff keep τ.
6. **t**: 07 uses t for the top block → swarm writes **top**; t is the round index.
7. **N_b, n_b** (07): covering set and its size under full participation; with partial participation the random
   reporter set is R_l ⊆ N_l.

## Conventions
- Blocks are ordered bottom (0) to top (L−1); "lower" = blocks below the weak clients' reach, l < L − 2 on GPT-2.
- Expectations: say over what (presence, rounding u, crash f, minibatch noise) and conditioned on which history F_t.
- Loss unit: nats/token on GPT-2; F_π − F_π* in M0.
