# COVER: cheap federated LoRA where weak devices reach every layer
*Theme 1 / Problem 1, "Cheap fine-tuning across weak, scattered devices". Submission package, 2026-10-24; revised
2026-10-25 after an independent audit (removed from the repo, see git history; what changed: WORKLOG session 2026-10-25).*
Revised 2026-10-26 against the independent audit. Later results are independently reducible from stored records; some historical E2–E16 statistics lack per-seed artifacts. The applied corrections were recorded in `AUDIT_FIXES.md` (now in git history).
Tags: **[proved in Lean]** (Lean 4 + Mathlib, standard axioms; theorem named, see `lean/STATUS.md`),
**[derived, Lean pending]** (hand proof + numerical check; not Lean-checked, so not cited as proved), **[verified]**
(numerical check of a closed form), **[measured]** (small-net experiment), **[heuristic]**, **[conjecture]**.
*Status pass 2026-11-28 (rule in `agent.md`: no claim is "proved" without a Lean proof): the earlier tag "[proved]"
meant a hand proof. Every theorem tag below now matches `lean/STATUS.md` exactly. Where only the algebraic core is in
Lean, the tag names that core and says the probabilistic part (independence, Gaussian minimax, conditioning) is hand-checked. This file is the Round-1 hand-over; the current state is `README.md` "Current status" (log: `AUDIT_DISCREPANCIES.md` §I).*

## 1. Problem and plain-language summary
**Problem (verbatim intent).** Specialise a shared model on data spread over many machines, without moving the data, so
that (R2) low-power devices meaningfully contribute, (R3) training survives devices dropping out mid-run, and (R4) one
data-rich device cannot quietly dominate. Minimum viable: 3–5 simulated nodes with different data and compute; show
convergence. Stretch: dropout, and a smarter aggregation than naive averaging.

**Plain-language summary.** Top-only training gives a weak client's data no direct lower-layer gradient report. Under independent block-separable random perturbations, independent initialization, and reports generated only by the allowed gradient oracles and exogenous randomness, Theorem 7.1s bounds how well any server rule can estimate the target gradient from that transcript. The bound depends on the perturbation variance at the current iterate; a positive time-uniform floor needs a positive variance lower bound along training. These assumptions have not been established for GPT-2. D2 observes cross-block predictability within domains and poor transfer of the tested predictor to held-out domains; it neither measures a Gaussian oracle floor nor rules out other predictors.

**COVER reallocates a weak client's budget to fewer full-depth steps.** This removes the missing-observation term in the model when all target clients report each block; it does not remove every noise, bias or loss term. On the measured GPT-2 T4 configuration top/full FLOPs=.699915. The implemented allocator uses .703546, approximately .52% above planned equality before crashes and setup overhead. Checkpointing has ratio .520569 and lower incremental peak allocated memory in that configuration. This is not a guarantee for every device. The small-net checkpointing experiment simulates a step budget; actual GPT-2 checkpointed training fails M6, with three blow-ups in ten runs. Borrowing is optimal under known-moment Gaussian assumptions (or among linear predictors under second moments), but its implemented guard is heuristic and the recorded training benefit is unreliable.

On a 3-layer numpy testbed, COVER lowers the target loss in every heterogeneous world, by 0.11–0.16 nats against the
strongest tuned baseline (pre-registered; 10/10 and 18–20/20 seeds). Mixture accuracy also rises against that baseline;
naive FedAvg keeps 2–3 more points of mixture accuracy only by serving the data-rich client. On a 6-layer net the gain
grows with how much the clients differ in the lower layers (up to 0.05 nats), and it is about zero but harmless when they
differ only on top. COVER does not fix the departure of a device with unique data.

**On GPT-2 small (124M, PEFT FFA-LoRA, 5 clients on 5 text domains; pre-registered LM1, §5.8).**
- **The premise holds.** Between-client gradient heterogeneity sits mostly in the lower layers: ≈ 5× the top layers'
  when clients hold different domains, ≈ 0 when they are IID.
- **In the cross-domain world COVER wins** by its pre-registered rule (G1–G3 met).
  - F_π is lower on 9/10 seeds (median −0.093 nats/token; sign test p = 0.011).
  - The mean gain, −0.037, is not significant (paired t p = 0.52): one seed blew up.
  - The weak devices' domains gain 0.16–0.30 nats.
  - The gain is coverage, not step count.
- **It is a reallocation, not a free gain.** The strong devices' domains lose 0.06–0.14 nats, and the worst-off
  client's loss is higher on 10/10 seeds.
- **It fails in the other worlds.** With a quarter of that heterogeneity, or none, COVER is *worse* (+0.04 nats, 0/10).
- **The cause is a real-scale instability the small nets never showed.** FedNova scales up a weak device's 1–2-step
  full-depth update ≈ 15×. That destabilises the lower layers, blew up 1 seed of 10, and forces COVER onto a smaller
  server step than the baseline can use.
- **Report clipping fixes most of it (LM2, pre-registered, fresh seeds, §5.10).** Capping each report at 2× the
  median lets COVER use the undamped server step. In X the gain grows to −0.116 nats (9/10 seeds, Wilcoxon p 0.04,
  t p 0.01), and the strong domains' cost shrinks to +0.03–0.05. But 1 seed in 10 still blew up. Where heterogeneity
  is low (H) or absent (S1), COVER still costs +0.02–0.025 nats (0/10). With the honest sketch (weak devices sketch
  only the layers they reach) X wins 10/10. The checkpointed, memory-bound variant blew up on 3 of 10 seeds.
- **Status.** Step-0 heterogeneity is an exploratory screening diagnostic. A deployment switch or threshold requires independent validation against cost, domain harms and instability; the current evidence supports conditional X-world gains only.

## 2. Method (diagram-ready)
```
           ┌─────────── server (custom Flower ServerApp) ──────────┐
round t →  │ configure_train: per device k                        │
           │   strong            → {lowest_layer: 0,   steps: s_k} │
           │   weak, FLOP-bound  → {lowest_layer: 0,   steps: ⌊c·s_k+u⌋}  ← equal FLOPs: c = 0.70 on GPT-2 (§5.9),
           │                                                      │     1/2 on the small net (C2)
           │   weak, memory-bound→ {lowest_layer: 0, checkpointing,│
           │                        steps: ⌊0.52·s_k + u⌋}         │   ← same FLOPs (GPT-2, measured §5.9;
           │                                                      │     0.34 in the small-net model, C3)
           └───────────────┬──────────────────────────────────────┘
                           ▼  FFA-LoRA: A frozen (gradient-SVD basis), only B trained, B ← 0
   device k: s local SGD steps on the B blocks of layers ≥ lowest_layer;
             reports y_l = (θ_l − B_l)/(η · steps actually run) for each trained block (partial work counts)
                           ▼
           ┌────────────── aggregate_train ───────────────────────┐
           │ per block l: FedNova mean over reporters, π uniform  │
           │ server heavy-ball: buf ← β buf − ητ ĝ; θ ← θ + η_s buf │
           └──────────────────────────────────────────────────────┘
```
For LM2 -clip arms, first cap each reporter’s layer-block norm at twice the median norm among that layer’s reporters, preserving direction; then apply the displayed FedNova average and server momentum.

The diagram describes expected planned work under a chosen cost ratio; it is not an exact realized-compute identity.

Full spec, Flower/PEFT mapping and overhead: `03_design/algorithm_spec.md`. Cross-block borrowing (predicting a
top-only device's lower-layer update) is **not** in the recommended scheme. It is the tight escape from the floor in
theory (Thm 7.2, 7.1′), but in practice it was inert on plain FedNova, and with an OFS memory it helped the worst client
on one adapter and not on the other (§5.2, §5.4).

## 3. Requirements → measured numbers
Source: the WP2b table (FFA adapter, seeds 40–49, `results/wp2_table_analysis.txt`) and `results/r4_weights.txt`. S2 unless
noted. "FedNova" = the strongest tuned baseline: FedNova-uniform + server momentum, weak devices top-only.

| requirement | what we measure | top-only FedNova | **COVER** | naive FedAvg |
|---|---|---|---|---|
| **R2** weak devices *meaningfully* contribute | weak devices' own accuracy (excluding them entirely: 0.363) | 0.371 (+0.8 pts) | **0.405 (+4.2 pts)** | 0.367 |
| | F_π gain from having the weak devices at all (NoWeak − arm) | 0.127 nats | **0.291 nats (10/10)** | — |
| | weak devices' share of the lower-layer objective (target 0.40) | **0** | 0.22 | 0 |
| **R3** stable under mid-run dropout | F_π change with client 4 offline for rounds 60–110 (O − S2, same seeds) | −0.003 | +0.005 | — |
| | departed client's accuracy / cross-entropy (L) | 0.280 / 2.96 | 0.286 / **2.81** (xent better 9/10) | 0.287 / 3.74 |
| | partial work used (crashed device with ≥ 1 step still counts) | yes | yes | no |
| **R4** data-rich device can't quietly dominate | data-rich client's objective weight (target 0.20) | 0.29 top / 0.39 lower | **0.30 in every block** | 0.82 |
| | its accuracy vs the worst client's (gap) | 0.503 vs 0.306 (0.20) | 0.522 vs 0.320 (0.20) | 0.619 vs 0.282 (**0.34**) |
| overall | target loss F_π (uniform mean cross-entropy) | 1.720 | **1.556** (−0.164, 10/10) | 2.176 |

The participation-model coefficients are about 0.82 for naive FedAvg, 0.29 top/0.39 lower for top-only FedNova, and 0.30 in each block for COVER. They describe the modeled aggregation schedule rather than a measured scalar neural objective.

**Plainly:**
- **R2 is our contribution.** Coverage turns the weak devices' participation from nearly cosmetic into a real gain.
- **R3 is inherited.** Using partial work (FedNova normalisation) and smoothing the server step (momentum) are what keep
  training stable under outages and departure, and they are not ours. COVER's outage behaviour matches the baseline's;
  the departed device's cross-entropy is better only because its lower layers were fitted while it was present.
- **R4.** Uniform π removes the data channel; step normalisation (known, FedNova) removes the step channel only to first
  order in ηh. Coverage removes the depth channel, where top-only training hands the strong devices 100 % of the lower
  layers (Corollary 2d). The availability channel remains (a device present half the time gets about half its weight).
  *[Corrected 2026-11-22: by `02_math/08` Theorem T1 the fixed-point weights are ω_k(h) ∝ ν_kφ̄_k(ηh); long local runs
  saturate in sharp directions, so a curvature tilt remains at finite step size (on the GPT-2 law ω reaches
  (.12,.20,.26,.24,.18) at ηh = .12 against .20 each). EB-DFC (`08` §3–§5) removes both tilts.]*

## 4. Theory (`02_math/07_coverage_floor.md`; checks `code/check_07_coverage.py` → `results/check_07_coverage.txt`, all PASS)
Model: client k's block-b gradient is `μ_b + β_{k,b}`, with offsets iid across clients and covariance Σ (blocks Σ_{bb'}).
`τ_b² = tr Σ_{bb}/D_b`. Out_b = the clients that do not train block b; n_b = the number that do; Π_out = Out_b's target
weight.

*Revised 2026-10-25 after an independent audit (removed from the repo, see git history; the findings were re-derived and reproduced first):
the earlier claim that FedNova + momentum keeps the floor through training for every per-block rule was wrong,
and Thm 7.1/7.1′ were overstated. What follows is the corrected set.*

- **Thm 7.1 (coverage floor at a fixed θ) [derived, Lean pending: independence + Gaussian minimax are hand-checked; Lean-checked core only `Misc.sq_sum_ge` (Cor 7.1a); verified [1a]–[1d]].** For any rule whose block-b estimate depends
  only on block-b reports of the clients that train b: (a) for any offset distribution with independence across
  clients, `E‖ĝ_b − g_{π,b}‖² ≥ D_b τ_b² Σ_{Out} π_k²` at every μ; (b) for Gaussian offsets, in the worst case over μ_b
  (equivalently, under a flat prior), `≥ D_b τ_b² (Σ_{Out} π_k² + Π_out²/n_b)`, even with infinitely many noiseless
  reports. Without Gaussianity (b) holds for linear unbiased rules only ([1d]: 0.0425 < 0.05 for skewed offsets). The
  class 𝒞_cov contains FedAvg, FedNova, MIFA, FedVARP, FedAU, CHORUS, IPW/DR and every per-block or coordinate-wise
  server optimizer (heavy ball, Adam, Yogi, LAMB). *Sketch:* Out clients' offsets are independent of everything
  observed, so their best predictor is 0. The common part is estimated from n_b clients. Both risks add.
- **Thm 7.1s (the floor through training) [derived, Lean pending; verified [7]].** If each client's deviation from the shared loss is
  block-separable (independent lower- and top-layer parts), with independent initialization and reports restricted to permitted gradient oracles plus exogenous randomness, then at every round, **any** rule using everything the
  server has received (all blocks, all rounds, any optimizer) has `E‖ĝ_{b,t} − g_{π,b}(θ_t)‖² ≥ Σ_{Out} π_k² E tr Σ_{bb}(θ_t)`.
  No Gaussianity is needed. A positive time-uniform floor also requires covariance bounded away from zero along the trajectory. *Sketch:* by induction the whole history is independent of the Out clients' lower-layer
  perturbations, which have mean zero. Without separability, a per-block rule can learn about Out clients through the
  trajectory when curvature couples the blocks (the audit's counterexample, Remark 7.1b; check [7] measures 0.067
  against the per-block floor 0.111). **Measured on GPT-2 (D2, §5.11): cross-domain heterogeneity is not separable**,
  so this theorem is a statement about the separable case; on GPT-2 the practical barrier is that the cross-block link
  does not transfer to an unseen domain.
- **Thm 7.1′ (floor for every rule) [derived, Lean pending (Gaussian conditioning); verified [6], [7]].** Gaussian offsets: any rule using *all* reports
  satisfies `≥ Σ_{Out} π_k² tr Σ_{b|O_k}`, conditioning on every block O_k that client k trains. For top-only weak
  devices that is `tr(Σ_{bb} − Σ_{bt}Σ_{tt}^+Σ_{tb})`. It holds at a fixed θ, and through training for linear-tilt
  heterogeneity with the same exogenous oracle and initialization assumptions. *Sketch:* total-variance inequality plus Gaussian conditioning on the observed blocks. Hence
  cross-block information can help only through the cross-covariance, and with Σ_{bt} = 0 nothing beats the offset
  floor. Not vacuous: borrowing and coverage escape it.
- **Thm 7.2 (borrowing) [derived for known Σ, Lean pending (Schur complement / Gaussian conditioning); verified [2a], [2b]].** Predicting `β̂_{k,b} = Σ_{bt}Σ_{tt}^+ β_{k,t}`
  attains Thm 7.1′, cutting the offset floor by (1 − R_b²). It is optimal among linear and (Gaussian) all predictors.
- **Prop 7.4 (finite-n plug-in; guard) [derived by reduction to Belkin–Hsu–Xu 2020 Thm 1, Lean pending; the consequence `R² > r/(n−1)` and factor `(n−1)/(n−r−1)` proved in Lean (`Misc.borrow_iff`, `borrow_factor`); verified [5a], [5b]].** Rank-r
  offsets, min-norm least squares on n fitting clients: risk `(1 − R²)·(n − 1)/(n − r − 1)·tr Σ_bb` for n ≥ r + 2, and
  an infinite interpolation peak near n ≈ r only with positive residual noise; noiseless risk is zero for n≥r. Borrowing beats not borrowing iff `R² > r/(n − 1)`. The selected centered-ridge cross-validation guard is a heuristic, not this population test.
- **Props 7.3 + 7.5 (equal compute; heavy-ball horizon) [proved in Lean, stationary quadratic proxy: `Algebra1.crossover_half`, `crossover_general`, `Misc.ar2_variance`, `hb_variance`, `RHB_form`, `RHB_alpha_eff`; stability needs |β|<1 (`Fixes1.a09_jury`); verified [3], [4a]–[4c]].** Trade s top-only steps for
  s/2 full-depth steps. Full depth wins iff the averaging horizon `R > R* = (2D_low v_low + D_top v_top)/(s D_low τ_low²)`.
  For our FedAvgM-style server, `R_HB = (1−β)(2(1+β) − αh)/(αh(1+β)) ≈ 2/(α_eff h)`, and the bias shift b/h does not
  depend on (α, β). Momentum *at a fixed effective step* lengthens the horizon by less than one round
  (`R_HB = 2/(α_eff h) − (1−β)/(1+β)`); a small effective step and lr decay are what make it long. (This corrects our
  own 2026-10-22 claim.) For a general cost ratio c = c_top/c_full the crossover is
  `R* = [D_low v_low + (1−c) D_top v_top]/(c s D_low τ_low²)`. This is a stationary equal-curvature proxy, not a transient convergence guarantee under learning-rate decay.
- **Prop 7.6 (loss units) [derived under smoothness/PL, Lean pending].** At a fixed point of the full-participation mean field of
  top-only FedNova, `∇_low F_π = Π_out ∇_low F_Out` exactly. So re-fitting only the lower layers would still gain at
  least `Π_out²‖∇_low F_Out‖²/(2L)` nats. Measured: the gradients point roughly along the identity (cos 0.66–0.92,
  relative residual 0.38–0.80), and the training-set slack is not a usable predictor of the gain (§5.6).

At a full-participation mean-field fixed point, ∇_bFπ=Π_out∇_bF_Out. L-smoothness and a finite lower infimum give ||∇_lowFπ||²/(2L)≤Δ_low; a lower-block PL inequality additionally gives Δ_low≤||∇_lowFπ||²/(2μ). Full coverage implies stationarity, not zero global slack unless PL or another global-optimality condition holds. At fixed θ, E||∇F_Out||²=||μ||²+trΣ sum_Out π²/Π_out²; an adaptive fixed point needs a separate conditional calculation.

## 5. Main results
Testbed: numpy MLP 16-64-64-8 with exact adapters, 5 clients (data 2000/800/600/400/200; local steps 40/20/10/4/2;
availability 1/.9/.8/.6/.5; mid-round crashes 0–30 %). Clients 3 and 4 are weak (top layer only); client 4 is a distinct
domain. Worlds: S2 default · REV (the data-rich client is the weakest device) · S1 IID · O (client 4 offline in rounds
60–110) · L (client 4 leaves for good at round 15) · M (client 4 memory-bound). Server optimizers are tuned on held-out
seeds 100–102. COVER and the FedNova baseline search the same grid; other reference arms use method-specific grids
(CHORUS momentum only, after its Adam negative result; FedAdam its Adam grid; naive FedAvg untuned). Local learning
rates and round budgets are fixed. Comparisons are paired; WP3 and WP3b reuse C2's seed numbers with a different
generator, the rest use fresh seeds. Hypotheses are written in WORKLOG before each run. The log's timing is not
independently attested; from LM2 on, each pre-registration is committed to git before launch.

### 5.1 Equal-compute coverage: pre-registered confirmatory run C2 (seeds 20–39) → **WIN**
`results/confirm_c2_analysis.txt`. deep = weak devices run ⌊s/2⌋ full-depth steps instead of s top-only steps (equal
cost in the analytic FFA MAC model: 12.5k vs 6.2k MAC per sample-step. The numpy code forms dense gradients, so its
own run time is not the cost being equalised.)

| world | ΔF_π (deep − FedNova), 20 seeds | Δ mixture acc | Δ worst-client acc |
|---|---|---|---|
| S2 | **−0.105 ± 0.078 (19/20)** | +0.010 | **+0.013 (19/20)** |
| REV | **−0.139490 ± 0.072 (20/20)** | +0.009 | −0.002 (10/20) |
| O | **−0.118 ± 0.121 (19/20)** | +0.010 | **+0.014 (17/20)** |
| L | **−0.064 ± 0.056 (18/20)** | +0.007 | +0.006 (13/20) |
| S1 (IID) | −0.007 (13/20) | +0.002 | +0.002 (harmless) |
| all four heterogeneous worlds, per seed | **−0.107 ± 0.058, 20/20, t-test p = 5.5e-8** | | |

**Controls (is it really coverage?), cross-world, 20 seeds:**

| comparison | what it isolates | ΔF_π |
|---|---|---|
| deep − top-only with ⌊s/2⌋ steps | same step count, no coverage | −0.115 (20/20) |
| deep − top-only with 2s steps | twice deep's compute, no coverage | −0.092 (20/20) |
| top-only 2s − top-only s | more top-only compute | −0.015 (Thm 7.1: steps don't remove the floor) |
| full depth with s steps − deep | twice the compute, with coverage | −0.005 (13/20) |

The previous confirmatory run C1 (seeds 10–19) had missed its per-world bar in L (7/10). D1 diagnosed this as a smaller
effect: once the unique client leaves, only one weak client is left to cover. At that effect size the bar had 62 %
power. On C2's fresh seeds L passes (8/10, and 18/20). Every client's cross-entropy improves in every heterogeneous
world, and the weak clients' improves most.

### 5.2 Guarded cross-block borrowing (WP2a, seeds 40–49) → guard WORKS; borrowing is a TRADE-OFF that does not transfer
The displayed differences are COVER minus comparator. COVER improves F_pi over the listed baseline methods in S2, REV, O and L; its capped-pi variant is better in REV. H5 and H7 meet their recorded rules, while H6, H8 and H8′ do not.

`results/wp2_guard_analysis.txt`. Borrowing on top of OFS (keep every client ever seen in the target; predict a
top-only client's lower-block offset with a ridge map), with and without the cross-fitted R² > 0 guard:

| arm − FedNova | worst S2 | worst O | worst L | worst REV | F_π (S2/REV/O/L) |
|---|---|---|---|---|---|
| OFS+CK, unguarded (C1's arm) | +1.3 | +1.1 | +2.9 | **−1.1** | +0.09 / +0.12 / +0.09 / +0.11 |
| **OFS+CK, guarded** | **+1.4 (8/10)** | **+1.0 (9/10)** | **+3.4 (8/10)** | **−0.0** | +0.08 / +0.04 / +0.09 / +0.08 |
| borrowing on plain FedNova (guarded or not) | ≈ 0 | ≈ 0 | ≈ 0 | ≈ 0 | ≤ +0.008 |

(worst-client in accuracy points.) The guard does what it was designed to do: pre-registered H5 is met, and REV's
harm is removed. But borrowing helps the worst client only together with OFS's memory of absent clients, and that
combination costs 0.04–0.09 nats of F_π and 2 pts of mixture accuracy in L. On the FFA adapter with a memory-bound
device it did not help at all (§5.4). Borrowing is therefore **not** part of the recommended scheme.

### 5.3 The whole scheme against every baseline (WP2b, FFA-LoRA adapter, seeds 40–49) → pre-registered H7 **MET**
`results/wp2_table_analysis.txt`. Mean over 10 paired seeds. Every arm except the naive ones has its own tuned server
optimizer. ΔF_π is COVER − arm (negative = COVER better), with the number of seeds where COVER is better.

| arm | F_π S2 | F_π REV | F_π O | F_π L | worst S2 | mixt S2 | ΔF_π vs COVER, all four worlds |
|---|---|---|---|---|---|---|---|
| **COVER (FINAL)** | **1.556** | 1.727 | **1.561** | **1.681482** | **0.320** | 0.499 | — |
| FedNova-unif + momentum (top-only) | 1.720 | 1.881 | 1.717 | 1.794 | 0.306 | 0.478 | −0.11 to −0.16 (10/10 each) |
| CHORUS + momentum | 1.710 | 1.874 | 1.716 | 1.809 | 0.310 | 0.473 | −0.13 to −0.15 (10/10) |
| MIFA + momentum | 1.711 | 1.866 | 1.710 | 1.801 | 0.312 | 0.460 | −0.12 to −0.15 (10/10) |
| A5 cap + step-norm + momentum (PROJECT_PLAN) | 1.754 | 1.866 | 1.762 | 1.811 | 0.292 | 0.502 | −0.13 to −0.20 (10/10) |
| FedAdam | 2.069 | 2.108 | 2.068 | 2.069 | 0.283 | 0.532 | −0.38 to −0.51 (10/10) |
| FedAvg-uniform, naive | 1.913 | 2.441 | 1.914 | 1.957 | 0.292 | 0.526 | −0.28 to −0.71 (10/10) |
| FedAvg (data-weighted), naive | 2.176 | 2.271 | 2.177 | 2.181 | 0.282 | 0.532 | −0.50 to −0.62 (10/10) |
| COVER with capped π (FINAL-cap) | 1.638 | **1.640** | 1.648 | 1.739 | 0.305 | 0.514 | −0.06 to −0.09, but **+0.087 in REV (0/10)** |

- COVER has the lowest F_π in S2, O and L. Its capped-π variant wins REV, where the data-rich client is the weakest
  device. (The cap here, as in the A5 row, is applied once to the population weights and then renormalised over the
  reporters; PROJECT_PLAN §6 recaps each reporting set.)
- Worst-client accuracy: COVER is the best or within 1 pt of the best in every world. The exception is L, where MIFA's
  memory keeps the departed client 1.2 pts better at a cost of 5 pts of mixture accuracy.
- Naive FedAvg and FedAdam have 2–3 pts more mixture accuracy. They get it by serving the data-rich client (0.62 vs
  0.52), which is the dominance R4 rules out.
- COVER's REV jitter is higher (0.028 vs 0.007).
- S1 (IID): COVER 0.959 vs FedNova 0.969 F_π; worst-client +0.6 pts. Harmless.

### 5.4 A memory-bound weak device (world M: client 4 can never go full depth) → borrowing on FedNova adds **nothing**
Pre-registered H8 NOT MET. COVER = deep for client 3 + guarded borrowing for client 4: F_π 1.664. Without borrowing:
1.668 (Δ −0.004, 5/10; worst-client Δ −0.000). Against FedNova (1.720), covering only the one FLOP-bound weak device
still gains −0.057 (9/10), about a third of the full gain. Thm 7.1 predicts this, since one Out client remains. The
OFS-based worst-client mode of §5.2 was also tested here (pre-registered H8′). It does **not** transfer: worst-client
+0.1 pts (5/10), F_π +0.035 (3/10), mixture −1.8 pts. For memory-bound devices the recommended path is therefore
activation checkpointing: §5.7 tests its step budget on the testbed, and §5.9 measures its memory and cost on GPT-2.

### 5.5 Does it matter on a deeper net? Dose-response in lower-layer heterogeneity (WP3) → all pre-registered criteria MET
On the eight tested worlds, the measured gain has Spearman correlation 0.943 with lower-layer dose over the six fixed-top-dose worlds, and 0.810 with measured lower-gradient variance across all eight worlds. The descriptive fit is G=-0.01819+51.58 tau_low^2; neither its zero crossing nor monotonic improvement is a validated deployment threshold.

`results/wp3_analysis.txt`. A 6-layer MLP (10.4k weights, FFA adapters). Client teachers are shifted by `dose_low` in
layers 0–3 and `dose_top` in layers 4–5. Weak devices train the top two layers. G = gain of coverage in F_π (nats),
10 paired seeds.

| world | IID | top only (0.15) | top only (0.4) | low 0.1 | low 0.2 | low 0.3 | low 0.45 | low 0.6 |
|---|---|---|---|---|---|---|---|---|
| G | −0.005 | −0.003 | +0.003 | +0.001 | +0.010 (9/10) | +0.002 | **+0.027 (8/10)** | **+0.051 (10/10)** |
| Δ worst-client (pts) | +0.1 | +0.7 (9/10) | +1.1 (9/10) | +1.0 (9/10) | +1.8 (10/10) | +1.1 (9/10) | +1.6 (9/10) | +0.5 |
| τ_low² at end of top-only training | 2.7e-4 | 4.5e-4 | 8.7e-4 | 4.5e-4 | 4.9e-4 | 5.7e-4 | 6.5e-4 | 7.2e-4 |

- The gain rises with lower-layer heterogeneity: Spearman 0.94 with the dose, and 0.81 with the measured τ_low² (0.96
  without the top-only world). These are correlations over 8 world means, not 80 independent samples. It vanishes and
  does no harm when the lower layers carry no heterogeneity. Descriptive fit: G ≈ −0.018 + 52·τ_low², positive above
  τ_low² ≈ 3.5e-4. That is the small cost of halving the top steps at low heterogeneity, as predicted by Prop 7.3; the
  zero crossing is not a validated threshold.
- Worst-client accuracy is higher in all eight worlds (+0.1 to +1.8 pts), including top-only heterogeneity, where F_π
  does not move. The unique weak device (client 4) gains +0.5 to +1.8 pts in the seven heterogeneous worlds, and loses
  0.4 pts (3/10) in the IID one.
- The gains are about 3× smaller than on the 3-layer net. A top-only shift creates lower-block gradient heterogeneity
  that coverage cannot remove (W0_0.4), so τ_low² alone over-predicts.

### 5.6 The floor in loss units (Prop 7.6, WP3b) → gradients only roughly aligned with the identity; the slack does NOT predict the gain
The finite-refit training slack does not predict realized test-loss gain (deep-net Spearman −0.02381); residual ratios .38–.80 indicate only rough fixed-point alignment, not verification of the exact identity at these iterates.

`results/floor_slack_{small,deep}.txt`.
- At the end of top-only training, the lower-block gradient of F_π points roughly along the out-of-coverage clients'
  gradient (cosine 0.66–0.92), the direction Prop 7.6's identity gives. The relative residual is 0.38–0.80, so the
  identity holds only loosely at a finite-time iterate.
- Top-only also leaves more lower-block slack, i.e. loss removable by re-fitting only the lower layers: 0.17–0.24 vs
  0.08–0.19 nats (6-layer: 4–5/5 seeds in every world; 3-layer: L only 3/5).
- But the slack difference is about 0.09 nats in every 6-layer world, IID included. It does not track the realised
  gain (Spearman −0.02; pre-registered ≥ 0.7, NOT MET). Top-only lower blocks are simply less optimised (3 of 5 clients
  feed them); the training-set slack measures that, not the heterogeneity coverage removes.
- The measured τ_low² of §5.5 is the better predictor. A good loss-unit predictor of the gain is still open.
- The size of lower-layer heterogeneity in a pretrained LM on real data could not be settled on a small net. It was
  measured afterwards on GPT-2 small (§5.8, Step 0).

### 5.7 Memory-bound devices: the checkpointing step budget (C3, fresh seeds 50–59) → pre-registered H9 **MET**
The simulated C3 reduced-step arm meets H9 by its mean/win-count rule, not by uniform significance. Worst-client accuracy falls about one point in S2/O. Actual GPT-2 checkpointing is measured separately; its LM2 M6 training result fails the mean/win criterion.

`results/confirm_c3_analysis.txt`. In the analytic cost model, a checkpointed full-depth step costs ≈ 18.1k MAC/sample
(one extra forward) vs 6.2k top-only. So a weak device runs ⌊0.343·s + u⌋ full-depth steps (u uniform), with equal
*expected* cost. The testbed does not execute checkpointing. It does not need to for the training result:
checkpointing recomputes activations without changing the arithmetic (on GPT-2, checkpointed and plain runs give
identical F_π, §5.9), so C3 tests exactly the training a checkpointed device would do. Memory and cost are the
separate question, measured on GPT-2 in §5.9.

| world | ΔF_π (ckpt-coverage − FedNova) | Δ mixture | Δ worst-client | ΔF_π (plain deep − FedNova, replication) |
|---|---|---|---|---|
| S2 | **−0.063 (8/10)** | +1.8 pts | **−1.0 pts (3/10)** | −0.100 (9/10) |
| REV | **−0.071 (8/10)** | +0.1 | +0.2 | −0.099 (10/10) |
| O | **−0.077 (8/10)** | +2.6 pts | **−1.2 pts (3/10)** | −0.127 (8/10) |
| L | **−0.033 (9/10)** | +0.8 pts | +0.1 | −0.040 (8/10) |

- A device that cannot hold full-depth activations can still be covered, at equal expected compute, and F_π improves
  in every world. H9 is a mean and win-count rule, not a significance test: one-sided, L's paired t p is 0.096, and the
  8/10 worlds S2, REV and O have sign-test p = 0.055 (their t p ≤ 0.008).
- The price: with a 2-step budget the unique weak device skips about 31 % of its rounds, and worst-client accuracy
  drops about 1 pt in S2 and O. For very small budgets this is a worst-client trade-off.
- Plain deep replicates for the third time on fresh seeds.

### 5.8 Real-model validation: GPT-2 small (pre-registered LM1) → WIN in the cross-domain world; NOT harmless elsewhere
`code/lm/` (`fedlora.py`, `analyze_lm.py`), `code/results/lm/lm1_{X,H,S1}_analysis.txt`, WORKLOG session
2026-10-24 (c).

**Setup.**
- **Model.** GPT-2 small (124M). PEFT LoRA r=8 on c_attn, attn.c_proj and mlp.c_proj of all 12 layers. FFA: A is
  frozen at a gradient-SVD sketch; B is trained.
- **Sketch caveat (found by the audit).** In LM1 the sketch takes one full-depth gradient of 8 blocks from *every*
  client, weak ones included: a one-off ≈ 1.2 full-step cost, the same A for both arms, but a full backward that a
  top-only device is assumed unable to do. LM2 repeated X with a sketch restricted to the layers each device reaches,
  and COVER-clip won 10/10 (§5.10). The caveat does not drive the result.
- **Clients.** 5 clients and 128-token blocks, with the small-net budgets, availability and crashes (§5): data
  2000/800/600/400/200 blocks, local steps 40/20/10/4/2. Weak clients 3 and 4 train the top 2 of 12 layers.
- **Equal compute.** c = min(analytic MAC ratio 0.704, measured laptop wall clock 0.751) = 0.704. COVER's weak clients
  run ⌊0.704·s + u⌋ full-depth steps. Measured afterwards in executed FLOPs: 0.700 (§5.9), so they ran 0.6 % more FLOPs
  than top-only.
- **Worlds.** ρ = the fraction of each client's data from its own domain.
  - X (ρ = 1): news / wiki / dialog / legal / code, with code on the small, weak, distinct client 4.
  - H (ρ = 0.5).
  - S1 (ρ = 0, IID).
- **Protocol.** Local SGD 0.2/(1 + t/20), 40 rounds. The server optimizer is tuned per (world, arm) on seeds 100–101;
  fresh seeds 60–69 are used for evaluation. Metric: held-out next-token cross-entropy (nats/token).
- **Hardware.** X and H on an RTX 4050 (bf16), S1 on Kaggle T4s (fp16). Each world runs entirely on one platform.

**Step 0 (Appendix A's open question).** τ²_low per coordinate:

| world | τ²_low |
|---|---|
| X | 1.24e-5, ≈ 5× τ²_top |
| H | 3.15e-6, ≈ ¼ of X, as mixing predicts |
| S1 | 2.0e-7, ≈ 0 |

Heterogeneity is largest at layer 0 and decreases steadily toward the top.

| world | COVER − tuned FedNova: F_π | weak clients' CE | strong clients' CE | seeds COVER better |
|---|---|---|---|---|
| X | **−0.037** (median −0.093), t p 0.52, sign p 0.011, Wilcoxon p 0.042 | **−0.229** (p 0.02) | +0.06 / +0.14 / +0.08 | **9/10** |
| H | +0.044 (p 1e-6) | +0.049 | +0.02 to +0.07 | 0/10 |
| S1 | +0.043 (p 3e-9) | +0.044 | +0.04 | 0/10 |

p-values: paired t two-sided; sign test and Wilcoxon one-sided. The pre-registered G1 rule is a mean and win count,
which X meets. The mean itself is not significant because seed 66 blew up (+0.45). The worst-off client (wiki) is
worse on 10/10 X seeds (+0.14).
The step-count control is top-same: top-only training with COVER's step count. It equals FedNova (±0.002). So
COVER − top-same in X = −0.038 (9/10): the gain is coverage, as on the small nets (C32).
Naive data-weighted FedAvg stays at F_π ≈ 3.29 (pretrained: 3.31).

**Why COVER fails outside X: short-run amplification.**
- **Mechanism.** FedNova normalises a report by the client's own step count and rescales it by τ_eff = 15.2. A
  1–2-step weak client's *raw* gradient therefore enters the server step ≈ 15× amplified. Strong clients' 40-step
  averages are damped by their own local progress: report norm at layer 0 ≈ 0.06 vs 0.4–2.2.
- **Why top-only is safe.** Top-only confines these amplified reports to the top 2 layers. Coverage sends them into
  the lower layers, which are sharper.
- **Effect on tuning.** Undamped server steps blow COVER up (F_π 3.2–11.5). Tuning therefore gives COVER the damped
  (0.3, 0.5) in every world.
- **What it costs.** FedNova's best is the larger (1, 0.5) in H and S1, worth ≈ 0.035 nats; in X its best is the
  damped step anyway.
- **Residual instability.** Even damped, COVER blew up on 1 of 10 X seeds.
- **The trigger is numerical.** Rerunning X seed 60 on a T4 in fp16 moved FedNova by only 0.005 (2.956 → 2.950).
  The same COVER run blew up there (4.54 at round 10, 3.006 final) but not on the laptop (2.832).
  So the blow-up rate is a probability, and 1/10 understates the risk.

Read with Prop 7.3, COVER on a real LM wins only above a heterogeneity threshold (between H and X here). The
dominant cost is not the one the theory models (fewer top steps) but this stability ceiling. Fixing it is the next
step: per-block report clipping at 2× the reporters' median norm, applied to every arm (LM2, §5.10).

### 5.9 Measured step cost on GPT-2 small (`code/lm/bench_cost.py`, `results/lm/bench_cost.{jsonl,log}`)
The allocations above rest on cost models. Measured on a Kaggle T4 (fp16 autocast): executed FLOPs from torch's
FlopCounterMode (it also counts the recomputed forward), peak allocated CUDA memory above the resident baseline (including temporary tensors and gradients), and median
wall clock. Shape: batch 8 × 128 tokens, the LM1 step.

| step | GFLOP | peak activation memory | ms |
|---|---|---|---|
| top-only (top 2 of 12 layers) | 366 | +797 MiB | 58.7 |
| full depth | 523 | +1518 MiB | 89.8 |
| full depth + activation checkpointing of all 12 blocks | 704 | **+742 MiB** | 119.5 |
| FFA sketch, one client (dense base-weight gradient, once per run) | 639 | +1608 MiB | 95.9 |

- **Cost accounting.** At batch 8×128 on the measured T4 setup, the dominant-operation FLOP counter gives top/full=.699915. The .703546 allocation is about .52% above equality before crash rounding. Actual total work also depends on completed steps, sketch overhead and diagnostics. The small-net comparison uses an analytic cost budget.
- **Checkpointing scope.** C3 validates the simulated .343-step allocator, not a checkpoint engine. On the measured GPT-2 configuration, real checkpointing has top/ckpt FLOPs .520569 and a lower measured peak; LM2 M6 nevertheless fails its mean/win criterion with three blow-ups. On the measured GPT-2 configurations, checkpointed full-depth steps have lower incremental peak allocated CUDA memory than top-only steps. Other devices require a configuration-specific end-to-end memory check, including sketch/setup and persistent state.

- **The old memory rule of thumb was wrong.** At batch 4 × 512 the measured figures are top +1.5 GB, full +2.8 GB and
  checkpointed +1.4 GB, against the rule of thumb's 0.23 and 1.4 GB. Full depth costs 1.9× top-only's activation
  memory, not 6×.
- **The sketch is not free.** It costs ≈ 1.2 full steps once per run, and its dense gradients need more memory than
  a top-only step. A memory-bound device must sketch only the layers it reaches (`--sketch reach`; LM2 shows the
  result holds with it, §5.10).
- **Feasible is not the same as stable.** In training (LM2), the checkpointed variant's even shorter full-depth bursts
  blew up on 3 of 10 seeds (§5.10).

### 5.10 LM2: report clipping on GPT-2 small (pre-registered 2026-10-25) → **WIN in X only**; honest sketch 10/10; checkpointed variant unstable
Protocol: WORKLOG session 2026-10-25, commit 7848265. LM2 criteria and platform deviations precede the corresponding retained result commits in the supplied Git history. The actual launch times are not independently authenticated. Sketch pairs70–74 use the laptop and75–79 Kaggle, with both arms of each seed on the same platform. X/S1 and checkpointing use Kaggle T4 fp16; H uses the laptop. The reach-sketch comparison uses laptop seeds70–74 and Kaggle seeds75–79, with matched hardware within each pair. It shows COVER-clip beats its reach-sketch baseline10/10; it does not isolate a zero causal performance cost versus the all-sketch protocol.

Arms: FedNova-clip and COVER-clip (tuned), unclipped FedNova (LM1's steps, so clipping cannot handicap the baseline),
COVER-ckpt-clip (real checkpointing, ⌊0.521·s + u⌋ steps), and a reach-only sketch ablation. Primary criterion: in X,
COVER-clip beats FedNova-clip on F_π by mean, ≥ 8/10 seeds and a one-sided Wilcoxon p < 0.05. It must also be
harmless in H and S1 (≤ +0.005 against both baselines) and show no blow-up in 30 runs. Analysis:
`code/lm/analyze_lm2.py` → `results/lm/lm2_analysis.txt`.

**World X (complete, Kaggle T4).** Tuning picked the *undamped* step (1, 0.5) for COVER-clip, where unclipped COVER
had blown up in LM1; FedNova-clip kept (0.3, 0.5).

| X, 10 paired seeds | COVER-clip − FedNova-clip | COVER-clip − FedNova (unclipped) | LM1: COVER − FedNova |
|---|---|---|---|
| F_π | **−0.116** (median −0.155), 9/10, Wilcoxon p 0.042, t p 0.013, 95 % CI [−0.164, −0.038] | **−0.098**, 9/10 | −0.037, 9/10, t p 0.52 |
| weak clients' CE (legal, code) | **−0.340**, 9/10 | | −0.229 |
| worst-off client's CE | +0.025, 5/10 | +0.019 | +0.139, 0/10 |
| strong clients' CE (news / wiki / dialog) | +0.047 / +0.025 / +0.028 | | +0.06 / +0.14 / +0.08 |
| token accuracy | +1.3 pts, 9/10 | | |

- **M1, M2, M3 met.** Against LM1, COVER's mean gain is about three times larger and now significant. The strong
  clients' reallocation cost shrinks by about two thirds, and the worst-off client is no longer consistently worse.
  (LM1 used other seeds and, for X, the laptop GPU, so this comparison is descriptive.)
- **M5 not met: seed 75 blew up** (F_π 5.83 at round 10, finished +0.21 worse). Clipping at 2× the median report
  removes most of the amplification but not the hair trigger at the undamped step. Round-to-round jitter is higher
  than the baseline's (+0.024, 0/10).
- Clipping costs the baseline a little: unclipped FedNova beats FedNova-clip by 0.018 (10/10), mostly on the weak
  clients, whose amplified top-layer reports clipping also caps. M2 guards against exactly this, and COVER-clip
  still wins against the unclipped baseline.

**Worlds S1 (Kaggle) and H (laptop): COVER is still not harmless (M4 not met).** Every arm in both worlds tuned to
the undamped step (1, 0.5): clipping removed the step-size ceiling that made up about ⅔ of LM1's cost.

| 10 paired seeds | COVER-clip − FedNova-clip | COVER-clip − FedNova | LM1: COVER − FedNova |
|---|---|---|---|
| S1 (IID), F_π | +0.024991, 0/10 (t p 3e-5) | +0.021703, 0/10 | +0.043, 0/10 |
| H (ρ = 0.5), F_π | +0.023490, 0/10 (t p 0.002) | +0.021, 0/10 | +0.044, 0/10 |
| H, weak clients' CE | +0.026, 1/10 | | +0.049 |

- Clipping roughly halves COVER's cost where there is little lower-layer heterogeneity to remove, but the bar was
  ≤ +0.005, and every client is worse, the weak ones included. What is left is the extra noise that 1–2-step
  full-depth reports put into the lower layers (top-same ≡ FedNova in LM1, so fewer top steps are not the cause).
- **M5:** 1 blow-up in 30 COVER-clip runs (X, seed 75), none in the 60 FedNova runs.

**Secondary arms (X, 10 paired seeds against FedNova-clip):**

| arm | ΔF_π | seeds better | blow-ups | reading |
|---|---|---|---|---|
| COVER-clip with the reach-only sketch (weak devices sketch only their top 2 layers) | **−0.142**, t p 3e-7, 95 % CI [−0.159, −0.121] | **10/10** | 1/10 (seed 75 crossed the pretrained-loss threshold and recovered) | **M7 met.** M7 is a final-metric win; it does not establish zero instability or zero causal performance cost versus all-sketch |
| COVER-ckpt-clip (real activation checkpointing, ⌊0.521·s + u⌋ steps) | +0.257 mean, median **−0.116** | 7/10 | 3 (seeds 73, 75, 79) | **M6 not met.** On the 7 stable seeds it nearly matches COVER-clip |

The checkpointed arm runs the shortest full-depth bursts: a 2-step device mostly makes 1 step. Those are exactly the
reports FedNova amplifies most. It also reused COVER-clip's undamped step instead of being tuned. So on GPT-2,
memory-bound coverage is feasible in memory and FLOPs (§5.9) and works when it is stable, but it is the least stable
variant. It needs the stabiliser more than plain COVER does.

**Verdict (pre-registered rule): WIN in X only** (M1–M3 met; M4, M5 not met). That is the same outcome as LM1 (a
win in X, not harmless elsewhere), with a descriptively larger mean gain in X. The protocols, seeds and some platforms differ, so the ratio to LM1 does not isolate clipping causally.
Step-0 heterogeneity is an exploratory screening diagnostic. A deployment switch or threshold requires independent validation against cost, domain harms and instability; the current evidence supports conditional X-world gains only. The main clipped arm still has one threshold blow-up in 30 runs; the reach-sketch arm has one in ten.

### 5.11 Is GPT-2 heterogeneity block-separable? (D2, exploratory; `code/lm/separability.py`, `results/lm/separability.txt`)
Thm 7.1s assumes that a client's lower- and top-layer differences are independent. D2 tests that in world X. Each
client's data is split into 4 shards (20 pseudo-clients), and kernel ridge across pseudo-clients predicts a shard's
lower-layer gradient offset (layers 0–9) from its top-layer offset (layers 10–11). The two come from disjoint
minibatches, so sampling noise cannot link them. Residual error, relative to predicting the mean, after removing
minibatch noise:

| run | own domain also in the fit | unseen domain |
|---|---|---|
| seed 60, start point | 0.17 | 0.91 |
| seed 61, start point | 0.15 | 1.23 |
| seed 60, end of LM1's FedNova run | 0.08 | 0.93 |

D2 finds strong empirical cross-block predictability when a domain is represented in the fit and little or negative transfer for held-out domains in these three diagnostics. It does not validate the Gaussian or linear-tilt assumptions of Theorem7.1′, measure its oracle floor, or exclude other predictors. The practical coverage explanation remains empirical.

The retained D2 summaries reproduce the displayed algebraic noise correction. Independent reconstruction of the underlying ridge predictions is unavailable because gradient/fold sufficient statistics were not retained.

Scope: three exploratory diagnostics, two seeds, one domain mix. Twenty shards share five domains; they are not twenty independent domains. The noise-corrected ratios are estimated held-out prediction errors, not population Schur complements.

## 6. Claims table
| # | claim | status | evidence |
|---|---|---|---|
| 1 | FedAvg's first-order effective objective weights ∝ τ_k ρ_k, ρ_k = E[p_k I_k / Σ_j p_j I_j] (≈ quadratic in data share when τ_k ∝ n_k) | derived, Lean pending (first order; convergence at fixed η not claimed); verified | `02_math/02` Thm 2; E1, E3 |
| 2 | Top-only training gives strong devices 100 % of the lower-block objective (5th quiet channel) | derived, Lean pending (direct per-block coefficient); measured | `02` Cor 2d; `results/r4_weights.txt` |
| 3 | Coverage floor at a fixed θ for every coverage-restricted rule: offset part for any estimator; with the mean, Gaussian minimax | derived, Lean pending (core `Misc.sq_sum_ge` in Lean); verified [1a–d] | `02_math/07` Thm 7.1; `check_07_coverage.txt` |
| 3s | Floor through training for **every** rule (any history, any server optimizer) under block-separable heterogeneity and exogenous allowed-oracle/initialization assumptions | derived 2026-10-25, Lean pending; verified [7]. The assumption **fails** on GPT-2 cross-domain clients (D2), where the cross-block link exists within a domain but does not transfer to an unseen one | Thm 7.1s; §5.11 |
| 3x | ~~FedNova + momentum keeps the floor through training, for every per-block rule, with no further assumption~~ | ❌ **withdrawn** (audit counterexample: the trajectory leaks Out clients' information when curvature and offsets couple the blocks) | Remark 7.1b; [7] |
| 4 | Floor for every rule given the allocation: Σ_Out π² tr Σ_{b\|O_k}, conditioning on every block client k trains (= Σ_{b\|t} for top-only devices) | derived, Lean pending (Gaussian; fixed θ, or linear tilts through training); verified [6], [7] | Thm 7.1′ |
| 5 | Borrowing attains Thm 7.1′, cutting the floor by (1 − R²) | derived, Lean pending (known Σ); verified [2a,b] | Thm 7.2 |
| 6 | Finite-n plug-in risk (1−R²)(n−1)/(n−r−1); borrow iff R² > r/(n−1) | derived (reduction to Belkin–Hsu–Xu), Lean pending; borrow-iff and factor proved in Lean (`Misc.borrow_iff`, `borrow_factor`); verified [5a,b] | Prop 7.4 |
| 7 | Equal-compute crossover R*; heavy-ball horizon R_HB; at fixed α_eff momentum lengthens it by < 1 round | proved in Lean (stationary quadratic proxy; `Algebra1.crossover_*`, `Misc.RHB_*`); verified [3], [4a–c] | Props 7.3, 7.5 |
| 8 | Slack identity at the top-only fixed point (loss-unit floor) | derived, Lean pending (smoothness/PL, full-participation mean field); measured gradients only roughly aligned (cos 0.66–0.92, residual 0.38–0.80); as a *predictor* of the gain ❌ (Q2 NOT MET) | Prop 7.6; WP3b; `results/floor_slack_*.txt` |
| 9 | Equal-cost coverage lowers F_π in every heterogeneous world (3-layer testbed, analytic FFA cost model) | **measured, pre-registered WIN** (20 seeds, 20/20, p = 5.5e-8) | C2; `confirm_c2_analysis.txt` |
| 10 | The gain is coverage, not step count or extra compute | measured (controls, 20/20 each) | C2 K-a, K-b, K-c |
| 11 | COVER beats the listed baseline methods on F_π (S2/REV/O/L); its capped-π variant is better in REV; mixture up vs FedNova | **measured, pre-registered H7 MET** (10/10 each) | WP2b; `wp2_table_analysis.txt` |
| 12 | Guard removes borrowing's REV harm and keeps its worst-client gain | measured, H5 MET on the core testbed; still a TRADE-OFF on F_π; does **not** transfer to FFA + memory-bound device (H8′ NOT MET) | WP2a, WP2b M2 |
| 13 | Borrowing on plain FedNova helps (H6, H8) | ❌ NO BENEFIT (inert) | WP2a, WP2b world M |
| 14 | Coverage's gain scales with lower-layer heterogeneity on a deeper net, vanishes without it, is harmless | measured, all 4 pre-registered criteria MET (Spearman 0.94 dose, 0.81 τ) | WP3; `wp3_analysis.txt` |
| 15 | R3 (dropout robustness) is a contribution of ours | ❌ no: inherited from FedNova + momentum | WP2b R3 rows |
| 16 | CHORUS beats a tuned FedNova + momentum | ❌ (ties F_π, loses worst-client) | E18, E19, C1, WP2b |
| 17 | Lower-layer gradient heterogeneity is real and dominant on GPT-2 with cross-domain clients | measured (τ²_low ≈ 5× τ²_top; ≈ 0 IID) | LM1 Step 0 |
| 18 | Equal-compute coverage lowers F_π on GPT-2, cross-domain | **measured, pre-registered G1–G3 MET** by the count rule (9/10, sign p 0.011; weak domains −0.23); mean −0.037 not significant (t p 0.52, one blow-up); strong domains +0.06–0.14, worst client worse 10/10 | §5.8, LM1 X |
| 19 | Coverage is harmless without lower-layer heterogeneity on GPT-2 | ❌ G4 NOT MET (S1 +0.043, H +0.044, 0/10): FedNova's short-run amplification forces a smaller server step | §5.8, LM1 S1/H |
| 20 | Optimizer-invariant pooling (I4) beats FedNova + momentum | ❌ killed (toy) | K13 |
| 21 | Memory-bound devices can be covered via activation checkpointing at equal expected FLOPs | testbed: step budget simulated, **pre-registered H9 MET** (F_π −0.03 to −0.08, 8–9/10; worst-client −1 pt in S2/O). GPT-2: memory and cost **measured** (lower incremental peak on the measured configuration; 0.52·s steps). In training (LM2 M6) ❌ NOT MET: median −0.116, 7/10, but 3/10 blow-ups (shortest bursts, most amplified) | C3; §5.9, §5.10; `confirm_c3_analysis.txt`, `bench_cost.jsonl` |
| 24 | COVER's GPT-2 gain does not depend on weak clients' full-depth sketch gradients | ✅ LM2 M7 MET: reach-only sketch −0.142, 10/10 | §5.10 |
| 22 | Planned compute approximately matches the measured GPT-2 ratio | **measured** (top/full .699915 vs .703546 allocated; .52% excess before crashes/setup) | §5.9 |
| 23 | Report clipping removes COVER's LM-scale instability | ⚠️ **partly** (LM2, pre-registered): unlocks the undamped step, X gain −0.116 (9/10, Wilcoxon p 0.04; M1–M3 MET); still 1/10 blow-up (M5 ❌) and +0.02–0.025 in H/S1 (M4 ❌) → WIN in X only | §5.10 |

## 7. Novelty (`01_research/sweep/NOVELTY.md`; search logs S1–S11)
| claim | closest prior | exact difference | risk |
|---|---|---|---|
| Coverage floor, Thm 7.1/7.1s/7.1′ | EmbracingFL (2406.15125) Thm 1: an upper bound with a 14/(3s)σ̄_y² floor for its own method; LEFF (NeurIPS'25) Δ̄² floor; Every Parameter Matters (NeurIPS'23) min-coverage rate; SA-FL (ICML'24): a worst-case PAC limit for clients that never participate | a *lower* bound at block level with the weak client partially observed: at a fixed θ for per-block rules (offset part distribution-free, mean part Gaussian minimax); through training for every rule under block-separable heterogeneity (7.1s); the all-rules Gaussian version conditions on every block the client trains | medium (the proofs are elementary) |
| Cross-block borrowing, Thm 7.2 | multivariate meta-analysis "borrowing of strength" (Riley 2009; Jackson et al. 2011, 2017; Copas et al. 2018); InCo (ICLR'24, intra-model gradient mixing); DepthFL (self-distillation) | the classical estimator applied to a *missing parameter block of a participating client*, fitted across full-depth clients, with model-conditional tightness (Thm 7.1′); the empirical guard is heuristic | medium |
| Finite-n formula, Prop 7.4 | Breiman–Freedman 1983; Belkin–Hsu–Xu 2020 | the formula is theirs; ours is the reduction and the "borrow iff R² > r/(n−1)" guard | high (formula), low-medium (guard) |
| Equal-compute crossover, Props 7.3/7.5 | FedPLT uses explicit configuration-dependent costs; LEFF discusses efficiency versus approximation error. TimelyFL (2304.06947) evaluates a scheduler that prefers depth while reducing epochs; no controlled test of our exact s-versus-s/2 comparison was identified | closed-form crossover tied to the server's horizon, a floor theorem explaining why depth should win, and a pre-registered equal-FLOP test | medium-high |
No search found a paper that proves the coverage floor or applies borrowing to missing blocks (STOP FLAG none in all
four 2026-10-24 sweeps). This is not an exhaustive priority clearance. Unverified: FedHera, LOGIT (OpenReview bot
wall). DepthFL is confirmed at ICLR 2023. Most `references.bib` metadata has not been independently confirmed against the publisher (audit,
bibliography inventory).

## 8. Limitations
**Main open problem: short-run amplification (GPT-2, §5.8, §5.10).**
- **What happens.** FedNova rescales a 1–2-step full-depth report ≈ 15×. On a transformer's lower layers this blows
  COVER up at server steps the baseline uses freely.
- **What clipping fixed (LM2).** Capping reports at 2× the median lets COVER use the undamped step, which triples its
  gain in X and halves its cost elsewhere.
- **What is left.** +0.02–0.025 nats where heterogeneity is low (every client worse), and 1 blow-up in 30 runs at
  the undamped step. Candidates, untested: a tighter cap, clipping only the reports of 1–2-step clients, or
  pooling a weak client's steps over two rounds before it reports.
- **Status.** Step-0 heterogeneity is an exploratory screening diagnostic. A deployment switch or threshold requires independent validation against cost, domain harms and instability; the current evidence supports conditional X-world gains only.

1. **One real model, one task family.** Sections 5.8–5.11 concern GPT-2; the earlier training testbeds are numpy MLPs with synthetic teachers.
   - §5.8 measured τ_low² on GPT-2 small and found it large for cross-domain clients.
   - It still covers one model (124M), 40 rounds, 5 clients, a causal-LM objective and one domain mix.
   - It ran in plain PyTorch, not Flower.
   - Whether the threshold sits at the same heterogeneity for larger models (TinyLlama) or instruction data is untested.
2. **Where heterogeneity "sits" is not where its gradients sit.** A shift placed only in the top layers creates as much
   lower-block gradient heterogeneity τ_low² as a mid-size lower-layer shift (WP3, world W0_0.4), because label
   differences backpropagate through every layer. Coverage gains nothing there. So τ_low² over-predicts the gain when
   the heterogeneity originates on top. The loss-unit slack of Prop 7.6 was tried as a sharper predictor and failed
   (§5.6). On a real deployment τ_low² has to be measured on held-out client data; it cannot be read off "the domains
   differ in low-level features".
3. **Borrowing is optimal in theory and unreliable in practice.** Thm 7.2 makes it the tight escape when coverage is
   impossible, and the lower-block offsets are predictable (K6: 1 − R² = 0.09–0.19). But it moved nothing on plain FedNova.
   With an OFS memory it helped the worst client on one adapter (core: +1–3 pts at an F_π cost) and not on the other (FFA,
   world M). The guard removes harm but cannot create gain. Checkpointing has measured memory benefits, but its GPT-2 M6 criterion fails; superiority on memory-bound deployments is unestablished.
4. **Memory cost of coverage.** Full-depth steps need more activation memory (GPT-2 small, measured, batch 8 × 128:
   +1.5 GB vs +0.8 GB top-only; batch 4 × 512: +2.8 vs +1.5 GB; §5.9). Activation checkpointing brings it below
   top-only (+0.74 GB) at 0.52·s steps for equal FLOPs. The step-budget effect on training is tested on the testbed
   (§5.7, at its own 0.34·s) and on GPT-2 in LM2. Measured on one GPU type (T4); a phone or edge device has other
   kernels and memory overheads. Uplink grows from the top blocks to all blocks (GPT-2 small, r = 8 on three modules per
   layer: 61,440 → 368,640 floats, 1.47 MB in fp32, per round).
5. **Departure of a device with unique data is unsolved.** After it leaves, it is outside every block in every
   allocation (that client is in Out_b for each block). Pre-departure history can remain informative, so the static theorem alone does not prove a sequential departure floor. Coverage helps the remaining clients and, on average, the
   departed one (C2), but it cannot keep its domain fitted; the one method that did (function-space exit memory, E13)
   is not novel (FedRevive) and costs other clients 4–8 pts.
6. **R3 is mostly inherited.** Using partial work (FedNova normalisation) and smoothing the server step (momentum) are
   not our contribution. Coverage changes outage and departure behaviour only through the better lower layers (§3).
7. **The availability channel of dominance remains.** FedNova renormalises over whoever reported, so a device that is
   present half the time gets about half its target weight (`r4_weights.txt`). Memory-based fixes (MIFA, IPW/DR) trade
   mixture accuracy and F_π for it, and hurt in REV (E19, K2).
8. **Local optimizer.** All results use local SGD. With local Adam, update magnitudes stop carrying information (E15),
   and the aggregation arms look alike. Sending √v̂ restores most of it (K13 toy only).
9. **Novelty is medium at best** (§7). The floor's proof is elementary, borrowing is classical statistics, and
   TimelyFL's scheduler already prefers depth over local epochs as a heuristic.
10. **Very small budgets.** A device with a 2-step budget gets 1 full-depth step. A mid-round crash then leaves it 0
    steps, so it loses the whole round (`r4_weights.txt`: its top-block weight falls from 0.106 to 0.088). The deep arm
    also has higher round-to-round jitter in every world (C2, WP2b, WP3).
11. **The theory's assumptions mostly untested on real gradients, and one fails.** The floors assume random-effects
    offsets (Thm 7.1), block-separable heterogeneity (Thm 7.1s) or Gaussian linear tilts (Thm 7.1′ through training),
    and Prop 7.6 needs smoothness/PL. Separability was measured on GPT-2 and fails for cross-domain clients (§5.11);
    the others are unchecked. The numerical checks test the closed forms on the stated models, not the models.
12. **Historical reproducibility.** The later experiments (C1 on) keep per-seed JSON. Most of E2–E16 kept only rounded summaries. Some original numerical diagnostics are missing; rerunning would produce new evidence rather than independently recover the historical run.

## 9. How to reproduce
Requirements: Python 3 (tested 3.14) and numpy (tested 2.5.4); nothing else. 12 CPU cores assumed; scripts use
`multiprocessing` with one BLAS thread each. Every run is deterministic given its seed. Run from `code/`:
```
cd code
export OMP_NUM_THREADS=1
python3 check_07_coverage.py                 # theory checks [1]-[7]; exit 1 on any FAIL   ~4 min,  -> results/check_07_coverage.txt
python3 check_identities.py                  # CHORUS-era identities; exit 1 on any FAIL  seconds
python3 kill/diag_L.py                       # D1 world-L diagnosis (reads confirm_c1.json) ~1 min
python3 kill/confirm_c2.py                   # C2 confirmatory run, seeds 20-39            ~50 min  -> results/confirm_c2.{txt,json}
python3 kill/analyze_c2.py                   # C2 pre-registered statistics                 seconds -> results/confirm_c2_analysis.txt
python3 kill/wp2_scheme.py guard             # WP2a guarded borrowing, seeds 40-49          ~40 min  -> results/wp2_guard.{txt,json}
python3 kill/wp2_scheme.py table             # WP2b full scheme (FFA) + world M, seeds 40-49 ~85 min -> results/wp2_table*.{txt,json}
python3 kill/wp2_scheme.py m2                # WP2b world M, borrowing (H8')                 ~8 min  -> results/wp2_table_M2.{txt,json}
python3 kill/analyze_wp2.py guard|table|m2   # WP2 statistics                               seconds
python3 kill/floor_slack.py small|deep       # WP3b lower-block slack (Prop 7.6)            ~8 / ~12 min -> results/floor_slack_*.{txt,json}
python3 deepnet.py run && python3 deepnet.py tau   # WP3 deeper net                         ~45 min  -> results/wp3_*.{txt,json}
python3 kill/analyze_wp3.py                  # WP3 dose-response statistics                 seconds
python3 kill/confirm_c3_ckpt.py && python3 kill/analyze_c3.py   # C3 checkpointing, seeds 50-59  ~25 min -> results/confirm_c3_*
python3 kill/r4_weights.py                   # R4 effective objective weights               ~1 min
python3 kill/k13_i4_unprecondition.py        # WP6 toy                                      ~1 min
```
Earlier results (E1–E19, K1–K10, C1) come from deterministic scripts listed in `code/README.md`; for most of E1–E16
only rounded summaries were archived, so rerunning the script is the way to check them seed by seed.
GPT-2 (§5.8–5.10) needs `.venv-lm` (torch, transformers 5.20.2, peft 0.21.2) and a GPU; from the project root:
```
.venv-lm/bin/python code/lm/prep_data.py           # 5 domains -> code/lm/data/*.npy
.venv-lm/bin/python code/lm/bench_cost.py          # §5.9 step cost (FLOPs, memory, time) -> results/lm/bench_cost.jsonl
bash code/lm/kaggle_lm2.sh                         # LM2 on 2 GPUs (fp16), resumable -> results/lm/lm2{t,e,s}_wk*.jsonl
```

This is a proposed Flower Message-API mapping. Numeric layer IDs fit MetricRecord; string names require configuration metadata. Pin Flower/PEFT versions and run an equivalence test before claiming deployed integration.

## Appendix A. Real-model path (Step 0 and the PEFT side RUN on GPT-2 small, §5.8; the Flower wiring is NOT run)
Update 2026-10-25: Step 0 and the PEFT/FFA training loop below were executed on GPT-2 small in plain PyTorch
(`code/lm/fedlora.py`); results in §5.8. The Flower `configure_train`/`aggregate_train` wiring has still not been
run. Note §5.8's finding: the FedNova step needs a guard against amplified short full-depth runs. API names follow the Flower
v1.41 Message API and PEFT as recorded in `01_research/G_tooling_flower_peft.md`; verify them against the installed
versions before use.

**Step 0 — measure before you reallocate (cheap; answers the main open question).** Whether coverage pays on a real LM
depends on the lower-layer heterogeneity τ_low² (WP3). Before training, ask each *strong* device for one full-depth
gradient of the B blocks on a held-out batch: one backward pass, no training. The server computes the per-block
between-device variance τ_b² (`deepnet.block_tau2` is the reference). If τ_low² is small relative to the top-block
noise, Prop 7.3 says keep weak devices top-only. If it is not, switch them to full depth. The small-net threshold
(gain > 0 above τ_low² ≈ 3.5e-4, WP3) is testbed-specific and must not be transferred. The quantity, not the number,
carries over. Caveat (WP3, W0_0.4): heterogeneity that originates in the top layers also raises τ_low², so the measured
value is an upper bound on what coverage can remove.

**Model and adapters (PEFT, GPT-2 small, 12 layers).**
```python
cfg = LoraConfig(r=8, lora_alpha=8, target_modules=["c_attn", "c_proj"], fan_in_fan_out=True, lora_dropout=0.0)
model = get_peft_model(GPT2LMHeadModel.from_pretrained("gpt2"), cfg)   # "c_proj" matches attn.c_proj AND mlp.c_proj:
for name, p in model.named_parameters():          # 3 adapters per layer. FFA-LoRA: freeze A, train B only
    if "lora_A" in name: p.requires_grad_(False)
# one sketch round: A <- top-r input-space singular vectors of the pi-weighted gradient of each target weight.
# Weak devices should sketch only the layers they can reach (fedlora.py --sketch reach); LM1 sketched all layers on
# every client. The server can also sketch on a small public batch.
```
**Per-device payloads from `configure_train`** (one `Message` per node; `ConfigRecord` contents). The body-only cost
model `c_top ≈ F(1 + k/L)`, `c_full ≈ 2F` gives 0.58 for k = 2, L = 12, but it leaves out the LM head. Measured
executed FLOPs on GPT-2 small (§5.9): top/full 0.700, top/checkpointed 0.521.
```python
strong            : ConfigRecord({"lowest_layer": 0,  "local_steps": s_k,                    "lr": lr_t})
weak, FLOP-bound  : ConfigRecord({"lowest_layer": 0,  "local_steps": floor(0.70 * s_k + u), "lr": lr_t})   # coverage
weak, memory-bound: ConfigRecord({"lowest_layer": 0,  "local_steps": floor(0.52 * s_k + u), "lr": lr_t,
                                  "activation_checkpointing": True})                                          # §5.9
```
**Client `train` handler.** Set `requires_grad` on `lora_B` of layers ≥ `lowest_layer` only. Autograd then stores no
activations below that layer. Run SGD, not AdamW (E15: Adam erases the update magnitudes the server reads; or send √v̂,
K13). Reply with an `ArrayRecord` of the trained B tensors and a `MetricRecord {"steps_run": i, "lowest_layer": ℓ}`. A
crash after i ≥ 1 steps still replies.

**Server `aggregate_train`.** Per (layer, module) block: normalise each reply to `y = (θ − B)/(lr·steps_run)`; take
the π-uniform mean over repliers; then a heavy-ball step with (η_s, β) tuned on a held-out split (≈ 20 lines).
`Message.has_error()` or no reply means absent this round. (Borrowing, `kill/k10_offset.py::ofs_plugin(ck=True,
guard=True)`, is not recommended; see §5.2, §5.4.)

**Data and evaluation.** 5 nodes, quantity skew (`ExponentialPartitioner`) plus one distinct-domain node (e.g. a Dolly-15k
category), local-step budgets (40, 20, 10, 4, 2), node failures injected in the simulation engine. Metrics: per-node
held-out log-loss (F_π = their mean), worst-node and mixture accuracy or perplexity, outage drop.

**Untested risks.**
- (a) τ_low² on a pretrained LM may be small, in which case the gain is small (WP3 measures how gain scales with it).
- (b) Memory: checkpointed full depth has lower incremental peak allocated memory on the tested T4 configurations (§5.9). End-to-end fit, including persistent state and sketch setup, must be checked per device and configuration.
- (c) LoRA with plain SGD needs its own lr range.
- (d) The gradient-SVD sketch round costs ≈ 1.2 full-depth steps per device and more memory than a top-only step (dense
  weight gradients, §5.9). A memory-bound device must sketch only the layers it reaches.
- (e) This is a proposed integration against the documented Flower Message API, not a tested Flower deployment. Keep
  block identifiers numeric in a `MetricRecord` (strings need a `ConfigRecord`), implement the full Strategy interface,
  and pin the tested package versions. The v1.41 API notes in `01_research/G_tooling_flower_peft.md` were not
  re-verified against an installed Flower.
