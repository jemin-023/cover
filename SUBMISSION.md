# COVER: cheap federated LoRA where weak devices reach every layer
*Theme 1 / Problem 1, "Cheap fine-tuning across weak, scattered devices". Submission package, 2026-10-24.*
Every number below traces to a file in `code/results/` and an entry in `WORKLOG.md` (session 2026-10-24 unless noted).
Tags: **[proved]**, **[verified]** (numerical check of a closed form), **[measured]** (small-net experiment),
**[heuristic]**, **[conjecture]**.

## 1. Problem and plain-language summary
**Problem (verbatim intent).** Specialise a shared model on data spread over many machines, without moving the data, so
that (R2) low-power devices meaningfully contribute, (R3) training survives devices dropping out mid-run, and (R4) one
data-rich device cannot quietly dominate. Minimum viable: 3–5 simulated nodes with different data and compute; show
convergence. Stretch: dropout, and a smarter aggregation than naive averaging.

**Plain-language summary.** In federated LoRA, a weak device can usually afford to backpropagate only through the top
layers. Its data then never reaches the lower layers. We prove that **no aggregation rule can repair this** from the
reports it receives: FedAvg, FedNova, MIFA, our own earlier CHORUS, and any server momentum or Adam all keep an error
floor in the lower layers. That explains why every aggregation rule we tried (CHORUS, MIFA, IPW, doubly robust,
offset-corrected) only ties a well-tuned FedNova + momentum. The fix
is not a new average; it is a different use of the same compute. **A weak device runs half as many local steps, but
through all layers**, which costs about the same FLOPs in LoRA. We call this COVER (FFA-LoRA adapters, FedNova
weighting and server momentum around it). Devices that cannot hold full-depth activations use activation
checkpointing: about a third of the steps, full depth, at the same expected FLOPs. That also wins on the target loss,
at a small worst-client cost when budgets are tiny (§5.7). We also tested
letting the server **predict** their missing lower-layer update from their top-layer update, the theoretically optimal
escape. With a cross-fitted guard it no longer hurts, but it did not reliably help, so it is not part of the scheme.

On a 3-layer numpy testbed, COVER lowers the target loss in every heterogeneous world, by 0.11–0.16 nats against the
strongest tuned baseline (pre-registered; 10/10 and 18–20/20 seeds). Mixture accuracy also rises against that baseline;
naive FedAvg keeps 2–3 more points of mixture accuracy only by serving the data-rich client. On a 6-layer net the gain
grows with how much the clients differ in the lower layers (up to 0.05 nats), and it is about zero but harmless when they
differ only on top. COVER does not fix the departure of a device with unique data.

**On GPT-2 small (124M, PEFT FFA-LoRA, 5 clients on 5 text domains; pre-registered LM1, §5.8).**
- **The premise holds.** Between-client gradient heterogeneity sits mostly in the lower layers: ≈ 5× the top layers'
  when clients hold different domains, ≈ 0 when they are IID.
- **In the cross-domain world COVER wins** (pre-registered G1–G3 met).
  - F_π is lower on 9/10 seeds (median −0.093 nats/token).
  - The weak devices' domains gain 0.16–0.30 nats.
  - The gain is coverage, not step count.
- **It is a reallocation, not a free gain.** The strong devices' domains lose 0.06–0.14 nats.
- **It fails in the other worlds.** With a quarter of that heterogeneity, or none, COVER is *worse* (+0.04 nats, 0/10).
- **The cause is a real-scale instability the small nets never showed.** FedNova scales up a weak device's 1–2-step
  full-depth update ≈ 15×. That destabilises the lower layers, blew up 1 seed of 10, and forces COVER onto a smaller
  server step than the baseline can use.
- **Status.** At LM scale COVER is a *conditional* win. It needs that amplification fixed before it is safe to
  recommend. A stabilised variant (report clipping) is implemented and is the next test.

## 2. Method (diagram-ready)
```
           ┌────────────── server (Flower Strategy) ──────────────┐
round t →  │ configure_train: per device k                        │
           │   strong            → {lowest_layer: 0,   steps: s_k} │
           │   weak, FLOP-bound  → {lowest_layer: 0,   steps: ⌊s_k/2⌋}   ← equal-compute coverage
           │   weak, memory-bound→ {lowest_layer: 0, checkpointing,│
           │                        steps: ⌊0.34·s_k + u⌋}         │   ← same expected FLOPs (C3)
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
| | its accuracy vs the worst client's (gap) | 0.503 vs 0.306 (0.22) | 0.522 vs 0.320 (0.22) | 0.619 vs 0.282 (**0.34**) |
| overall | target loss F_π (uniform mean cross-entropy) | 1.720 | **1.556** (−0.164, 10/10) | 2.176 |

**Plainly:**
- **R2 is our contribution.** Coverage turns the weak devices' participation from nearly cosmetic into a real gain.
- **R3 is inherited.** Using partial work (FedNova normalisation) and smoothing the server step (momentum) are what keep
  training stable under outages and departure, and they are not ours. COVER's outage behaviour matches the baseline's;
  the departed device's cross-entropy is better only because its lower layers were fitted while it was present.
- **R4.** Uniform π and step normalisation remove the data and step channels (known, FedNova). Coverage removes the
  depth channel, where top-only training hands the strong devices 100 % of the lower layers (Corollary 2d). The
  availability channel remains (a device present half the time gets about half its weight).

## 4. Theory (`02_math/07_coverage_floor.md`; checks `code/check_07_coverage.py` → `results/check_07_coverage.txt`, all PASS)
Model: client k's block-b gradient is `μ_b + β_{k,b}`, with offsets iid across clients and covariance Σ (blocks Σ_{bb'}).
`τ_b² = tr Σ_{bb}/D_b`. Out_b = the clients that do not train block b; n_b = the number that do; Π_out = Out_b's target
weight.

- **Thm 7.1 (coverage floor) [proved; verified [1a]–[1c]].** Every rule whose block-b update depends only on block-b
  reports of the clients that train b satisfies `E‖ĝ_b − g_{π,b}‖² ≥ D_b τ_b² (Σ_{Out} π_k² + Π_out²/n_b)`, even with
  infinitely many noiseless reports. The class 𝒞_cov contains FedAvg, FedNova, MIFA, FedVARP, FedAU, CHORUS, IPW/DR and
  every per-block or coordinate-wise server optimizer (heavy ball, Adam, Yogi, LAMB). *Sketch:* Out clients' offsets are
  independent of everything observed, so their best predictor is 0. The common part is estimated from n_b clients.
  Both risks add.
- **Thm 7.1′ (floor for every rule) [proved; verified [6]].** Any rule using *all* reports satisfies
  `≥ Σ_{Out} π_k² tr(Σ_{bb} − Σ_{bt}Σ_{tt}^+Σ_{tb})`. *Sketch:* total-variance inequality plus Gaussian conditioning on the
  observed top-block offsets. Hence cross-block information can help only through Σ_{bt}, and with Σ_{bt} = 0 nothing
  beats Thm 7.1. Not vacuous: borrowing and coverage escape it.
- **Thm 7.2 (borrowing) [proved for known Σ; verified [2a], [2b]].** Predicting `β̂_{k,b} = Σ_{bt}Σ_{tt}^+ β_{k,t}`
  attains Thm 7.1′, cutting the offset floor by (1 − R_b²). It is optimal among linear and (Gaussian) all predictors.
- **Prop 7.4 (finite-n plug-in; guard) [proved by reduction to Belkin–Hsu–Xu 2020 Thm 1; verified [5a], [5b]].** Rank-r
  offsets, min-norm least squares on n fitting clients: risk `(1 − R²)·(n − 1)/(n − r − 1)·tr Σ_bb` for n ≥ r + 2, and
  an interpolation peak near n ≈ r. Borrowing beats not borrowing iff `R² > r/(n − 1)`. The cross-fitted R² > 0 guard is
  its finite-sample test.
- **Props 7.3 + 7.5 (equal compute; heavy-ball horizon) [proved; verified [3], [4a]–[4c]].** Trade s top-only steps for
  s/2 full-depth steps. Full depth wins iff the averaging horizon `R > R* = (2D_low v_low + D_top v_top)/(s D_low τ_low²)`.
  For our FedAvgM-style server, `R_HB = (1−β)(2(1+β) − αh)/(αh(1+β)) ≈ 2/(α_eff h)`, and the bias shift b/h does not
  depend on (α, β). Momentum *at a fixed effective step* does not lengthen the horizon; a small effective step and lr
  decay do. (This corrects our own 2026-10-22 claim.)
- **Prop 7.6 (loss units) [proved under smoothness/PL].** At a fixed point of top-only FedNova,
  `∇_low F_π = Π_out ∇_low F_Out` exactly. So re-fitting only the lower layers would still gain at least
  `Π_out²‖∇_low F_Out‖²/(2L)` nats. Measured: the identity holds approximately, but the training-set slack is not a
  usable predictor of the gain (§5.6).

## 5. Main results
Testbed: numpy MLP 16-64-64-8 with exact adapters, 5 clients (data 2000/800/600/400/200; local steps 40/20/10/4/2;
availability 1/.9/.8/.6/.5; mid-round crashes 0–30 %). Clients 3 and 4 are weak (top layer only); client 4 is a distinct
domain. Worlds: S2 default · REV (the data-rich client is the weakest device) · S1 IID · O (client 4 offline in rounds
60–110) · L (client 4 leaves for good at round 15) · M (client 4 memory-bound). Every arm's server optimizer is tuned on
seeds 100–102, every comparison is paired on fresh seeds, and hypotheses were pre-registered in WORKLOG before each run.

### 5.1 Equal-compute coverage: pre-registered confirmatory run C2 (seeds 20–39) → **WIN**
`results/confirm_c2_analysis.txt`. deep = weak devices run ⌊s/2⌋ full-depth steps instead of s top-only steps (equal
FLOPs: 12.5k vs 6.2k MAC per sample-step).

| world | ΔF_π (deep − FedNova), 20 seeds | Δ mixture acc | Δ worst-client acc |
|---|---|---|---|
| S2 | **−0.105 ± 0.078 (19/20)** | +0.010 | **+0.013 (19/20)** |
| REV | **−0.140 ± 0.072 (20/20)** | +0.009 | −0.002 (10/20) |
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
| **COVER (FINAL)** | **1.556** | 1.727 | **1.561** | **1.682** | **0.320** | 0.499 | — |
| FedNova-unif + momentum (top-only) | 1.720 | 1.881 | 1.717 | 1.794 | 0.306 | 0.478 | −0.11 to −0.16 (10/10 each) |
| CHORUS + momentum | 1.710 | 1.874 | 1.716 | 1.809 | 0.310 | 0.473 | −0.13 to −0.15 (10/10) |
| MIFA + momentum | 1.711 | 1.866 | 1.710 | 1.801 | 0.312 | 0.460 | −0.12 to −0.15 (10/10) |
| A5 cap + step-norm + momentum (PROJECT_PLAN) | 1.754 | 1.866 | 1.762 | 1.811 | 0.292 | 0.502 | −0.13 to −0.20 (10/10) |
| FedAdam | 2.069 | 2.108 | 2.068 | 2.069 | 0.283 | 0.532 | −0.38 to −0.51 (10/10) |
| FedAvg-uniform, naive | 1.913 | 2.441 | 1.914 | 1.957 | 0.292 | 0.526 | −0.28 to −0.71 (10/10) |
| FedAvg (data-weighted), naive | 2.176 | 2.271 | 2.177 | 2.181 | 0.282 | 0.532 | −0.50 to −0.62 (10/10) |
| COVER with capped π (FINAL-cap) | 1.638 | **1.640** | 1.648 | 1.739 | 0.305 | 0.514 | −0.06 to −0.09, but **+0.087 in REV (0/10)** |

- COVER has the lowest F_π in S2, O and L. Its capped-π variant wins REV, where the data-rich client is the weakest
  device.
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
activation checkpointing, which does work (§5.7).

### 5.5 Does it matter on a deeper net? Dose-response in lower-layer heterogeneity (WP3) → all pre-registered criteria MET
`results/wp3_analysis.txt`. A 6-layer MLP (10.4k weights, FFA adapters). Client teachers are shifted by `dose_low` in
layers 0–3 and `dose_top` in layers 4–5. Weak devices train the top two layers. G = gain of coverage in F_π (nats),
10 paired seeds.

| world | IID | top only (0.15) | top only (0.4) | low 0.1 | low 0.2 | low 0.3 | low 0.45 | low 0.6 |
|---|---|---|---|---|---|---|---|---|
| G | −0.005 | −0.003 | +0.003 | +0.001 | +0.010 (9/10) | +0.002 | **+0.027 (8/10)** | **+0.051 (10/10)** |
| Δ worst-client (pts) | +0.1 | +0.7 (9/10) | +1.1 (9/10) | +1.0 (9/10) | +1.8 (10/10) | +1.1 (9/10) | +1.6 (9/10) | +0.5 |
| τ_low² at end of top-only training | 2.7e-4 | 4.5e-4 | 8.7e-4 | 4.5e-4 | 4.9e-4 | 5.7e-4 | 6.5e-4 | 7.2e-4 |

- The gain rises with lower-layer heterogeneity: Spearman 0.94 with the dose, and 0.81 with the measured τ_low² (0.96
  without the top-only world). It vanishes and does no harm when the lower layers carry no heterogeneity. Fit:
  G ≈ −0.018 + 52·τ_low², positive above τ_low² ≈ 3.5e-4. That is the small cost of halving the top steps at low
  heterogeneity, as predicted by Prop 7.3.
- The unique weak device's accuracy improves in every world (worst-client +0.5 to +1.8 pts), including top-only
  heterogeneity, where F_π does not move.
- The gains are about 3× smaller than on the 3-layer net. A top-only shift creates lower-block gradient heterogeneity
  that coverage cannot remove (W0_0.4), so τ_low² alone over-predicts.

### 5.6 The floor in loss units (Prop 7.6, WP3b) → identity holds approximately; the slack does NOT predict the gain
`results/floor_slack_{small,deep}.txt`.
- At the end of top-only training, the lower-block gradient of F_π points along the out-of-coverage clients' gradient
  (cosine 0.66–0.92), as Prop 7.6's identity says.
- Top-only also leaves more lower-block slack, i.e. loss removable by re-fitting only the lower layers: 0.17–0.24 vs
  0.08–0.19 nats (6-layer: 4–5/5 seeds in every world; 3-layer: L only 3/5).
- But the slack difference is about 0.09 nats in every 6-layer world, IID included. It does not track the realised
  gain (Spearman −0.02; pre-registered ≥ 0.7, NOT MET). Top-only lower blocks are simply less optimised (3 of 5 clients
  feed them); the training-set slack measures that, not the heterogeneity coverage removes.
- The measured τ_low² of §5.5 is the better predictor. A good loss-unit predictor of the gain is still open.
- **Not shown:** the size of lower-layer heterogeneity in a pretrained LM on real data. That is one measurement on a
  real model (Appendix A), not something a small net can settle.

### 5.7 Memory-bound devices via activation checkpointing (C3, fresh seeds 50–59) → pre-registered H9 **MET**
`results/confirm_c3_analysis.txt`. A checkpointed full-depth step costs ≈ 18.1k MAC/sample (one extra forward) vs 6.2k
top-only. So a weak device runs ⌊0.343·s + u⌋ full-depth steps (u uniform), with equal *expected* FLOPs.

| world | ΔF_π (ckpt-coverage − FedNova) | Δ mixture | Δ worst-client | ΔF_π (plain deep − FedNova, replication) |
|---|---|---|---|---|
| S2 | **−0.063 (8/10)** | +1.8 pts | **−1.0 pts (3/10)** | −0.100 (9/10) |
| REV | **−0.071 (8/10)** | +0.1 | +0.2 | −0.099 (10/10) |
| O | **−0.077 (8/10)** | +2.6 pts | **−1.2 pts (3/10)** | −0.127 (8/10) |
| L | **−0.033 (9/10)** | +0.8 pts | +0.1 | −0.040 (8/10) |

- A device that cannot hold full-depth activations can still be covered, at equal expected compute, and F_π improves
  in every world.
- The price: with a 2-step budget the unique weak device skips about 31 % of its rounds, and worst-client accuracy
  drops about 1 pt in S2 and O. For very small budgets this is a worst-client trade-off.
- Plain deep replicates for the third time on fresh seeds.

### 5.8 Real-model validation: GPT-2 small (pre-registered LM1) → WIN in the cross-domain world; NOT harmless elsewhere
`code/lm/` (`fedlora.py`, `analyze_lm.py`), `code/results/lm/lm1_{X,H,S1}_analysis.txt`, WORKLOG session
2026-10-24 (c).

**Setup.**
- **Model.** GPT-2 small (124M). PEFT LoRA r=8 on c_attn, attn.c_proj and mlp.c_proj of all 12 layers. FFA: A is
  frozen at a gradient-SVD sketch; B is trained.
- **Clients.** 5 clients and 128-token blocks, with the small-net budgets, availability and crashes (§5): data
  2000/800/600/400/200 blocks, local steps 40/20/10/4/2. Weak clients 3 and 4 train the top 2 of 12 layers.
- **Equal compute.** c = min(analytic MAC ratio 0.704, measured 0.751) = 0.704. COVER's weak clients run
  ⌊0.704·s + u⌋ full-depth steps.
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
| X | **−0.037** (median −0.093), t p 0.5 | **−0.229** (p 0.02) | +0.06 / +0.14 / +0.08 | **9/10** |
| H | +0.044 (p 1e-6) | +0.049 | +0.02 to +0.07 | 0/10 |
| S1 | +0.043 (p 3e-9) | +0.044 | +0.04 | 0/10 |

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
step: per-block report clipping at 2× the reporters' median norm, applied to every arm (implemented, LM2, not yet run).

## 6. Claims table
| # | claim | status | evidence |
|---|---|---|---|
| 1 | FedAvg's effective objective weights ∝ p_k τ_k ρ_k (≈ quadratic in data share) | proved; verified | `02_math/02` Thm 2; E1, E3 |
| 2 | Top-only training gives strong devices 100 % of the lower-block objective (5th quiet channel) | proved; measured | `02` Cor 2d; `results/r4_weights.txt` |
| 3 | Coverage floor for every coverage-restricted rule, incl. FedNova + any per-block server optimizer | proved; verified [1a–c] | `02_math/07` Thm 7.1; `check_07_coverage.txt` |
| 4 | Floor for every rule given the allocation: Σ_Out π² tr Σ_{b\|t} | proved; verified [6] | Thm 7.1′ |
| 5 | Borrowing attains Thm 7.1′, cutting the floor by (1 − R²) | proved (known Σ); verified [2a,b] | Thm 7.2 |
| 6 | Finite-n plug-in risk (1−R²)(n−1)/(n−r−1); borrow iff R² > r/(n−1) | proved (reduction to Belkin–Hsu–Xu); verified [5a,b] | Prop 7.4 |
| 7 | Equal-compute crossover R*; heavy-ball horizon R_HB; momentum does not lengthen it at fixed α_eff | proved; verified [3], [4a–c] | Props 7.3, 7.5 |
| 8 | Slack identity at the top-only fixed point (loss-unit floor) | proved (smoothness/PL); identity holds approx. (cos 0.66–0.92); as a *predictor* of the gain ❌ (Q2 NOT MET) | Prop 7.6; WP3b; `results/floor_slack_*.txt` |
| 9 | Equal-FLOP coverage lowers F_π in every heterogeneous world (3-layer testbed) | **measured, pre-registered WIN** (20 seeds, 20/20, p = 5.5e-8) | C2; `confirm_c2_analysis.txt` |
| 10 | The gain is coverage, not step count or extra compute | measured (controls, 20/20 each) | C2 K-a, K-b, K-c |
| 11 | The whole scheme beats every baseline on F_π (S2/REV/O/L), mixture up vs FedNova | **measured, pre-registered H7 MET** (10/10 each) | WP2b; `wp2_table_analysis.txt` |
| 12 | Guard removes borrowing's REV harm and keeps its worst-client gain | measured, H5 MET on the core testbed; still a TRADE-OFF on F_π; does **not** transfer to FFA + memory-bound device (H8′ NOT MET) | WP2a, WP2b M2 |
| 13 | Borrowing on plain FedNova helps (H6, H8) | ❌ NO BENEFIT (inert) | WP2a, WP2b world M |
| 14 | Coverage's gain scales with lower-layer heterogeneity on a deeper net, vanishes without it, is harmless | measured, all 4 pre-registered criteria MET (Spearman 0.94 dose, 0.81 τ) | WP3; `wp3_analysis.txt` |
| 15 | R3 (dropout robustness) is a contribution of ours | ❌ no: inherited from FedNova + momentum | WP2b R3 rows |
| 16 | CHORUS beats a tuned FedNova + momentum | ❌ (ties F_π, loses worst-client) | E18, E19, C1, WP2b |
| 17 | Lower-layer gradient heterogeneity is real and dominant on GPT-2 with cross-domain clients | measured (τ²_low ≈ 5× τ²_top; ≈ 0 IID) | LM1 Step 0 |
| 18 | Equal-compute coverage lowers F_π on GPT-2, cross-domain | **measured, pre-registered G1–G3 MET** (9/10; weak domains −0.23); strong domains +0.06–0.14; one blow-up | §5.8, LM1 X |
| 19 | Coverage is harmless without lower-layer heterogeneity on GPT-2 | ❌ G4 NOT MET (S1 +0.043, H +0.044, 0/10): FedNova's short-run amplification forces a smaller server step | §5.8, LM1 S1/H |
| 17 | Optimizer-invariant pooling (I4) beats FedNova + momentum | ❌ killed (toy) | K13 |
| 18 | τ_low² is large enough on real LMs for the gain to matter | **unverified** (no big-model runs) | §8 |
| 19 | Memory-bound devices can be covered via activation checkpointing at equal expected FLOPs | **measured, pre-registered H9 MET** (F_π −0.03 to −0.08, 8–9/10); worst-client −1 pt in S2/O | C3; `confirm_c3_analysis.txt` |

## 7. Novelty (`01_research/sweep/NOVELTY.md`; search logs S1–S11)
| claim | closest prior | exact difference | risk |
|---|---|---|---|
| Coverage floor, Thm 7.1/7.1′ | EmbracingFL (2406.15125) Thm 1: an upper bound with a 14/(3s)σ̄_y² floor for its own method; LEFF (NeurIPS'25) Δ̄² floor; Every Parameter Matters (NeurIPS'23) min-coverage rate; SA-FL (ICML'24): never-participating clients unlearnable | a Bayes-risk *lower* bound for a whole class of rules, including FedNova + any server optimizer, at block level with the weak client partially observed; plus the all-rules version | medium (the proof is elementary) |
| Cross-block borrowing, Thm 7.2 | multivariate meta-analysis "borrowing of strength" (Riley 2009; Jackson et al. 2011, 2017; Copas et al. 2018); InCo (ICLR'24, intra-model gradient mixing); DepthFL (self-distillation) | the classical estimator applied to a *missing parameter block of a participating client*, fitted across full-depth clients, with tightness (Thm 7.1′) and a finite-sample guard | medium |
| Finite-n formula, Prop 7.4 | Breiman–Freedman 1983; Belkin–Hsu–Xu 2020 | the formula is theirs; ours is the reduction and the "borrow iff R² > r/(n−1)" guard | high (formula), low-medium (guard) |
| Equal-compute crossover, Props 7.3/7.5 | FedPLT, LEFF (≈2× backward cost models, no trade-off); **TimelyFL (2304.06947): its scheduler already cuts local epochs to 1 before cutting depth, a heuristic with no theory or test** | closed-form crossover tied to the server's horizon, a floor theorem explaining why depth should win, and a pre-registered equal-FLOP test | medium-high |
No search found a paper that proves the coverage floor or applies borrowing to missing blocks (STOP FLAG none in all
four 2026-10-24 sweeps). Unverified: FedHera, LOGIT (OpenReview bot wall).

## 8. Limitations
**Main open problem: short-run amplification (GPT-2, §5.8).**
- **What happens.** FedNova rescales a 1–2-step full-depth report ≈ 15×. On a transformer's lower layers this blows
  COVER up at server steps the baseline uses freely.
- **What it costs.** ≈ 0.04 nats where heterogeneity is low, and one seed of ten diverged.
- **Status.** Until a stabiliser (report clipping, LM2) is validated, COVER is only a win when lower-layer
  heterogeneity is high.

1. **One real model, one task family.** Apart from §5.8 every experiment is a numpy MLP with synthetic teachers.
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
   world M). The guard removes harm but cannot create gain. Memory-bound devices are better served by activation
   checkpointing (§5.7).
4. **Memory cost of coverage.** Full-depth steps need full-depth activation memory (GPT-2 small, seq 512, batch 4:
   ≈ 1.4 GB vs ≈ 0.23 GB for the top two layers; rough estimate). Activation checkpointing restores the memory at about
   +1 forward, i.e. ≈ 0.34·s instead of s/2 steps at equal FLOPs. On the testbed this still wins on F_π (§5.7), but the
   real activation-memory saving and the real cost of the extra forward were not measured on a device. Uplink grows
   from the top blocks to all blocks (GPT-2 small, r = 8: 49k → 295k floats per round).
5. **Departure of a device with unique data is unsolved.** After it leaves, it is outside every block in every
   allocation (Thm 7.1 applies to it with Out = everyone). Coverage helps the remaining clients and, on average, the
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

## 9. How to reproduce
Requirements: Python 3 (tested 3.14) and numpy (tested 2.5.4); nothing else. 12 CPU cores assumed; scripts use
`multiprocessing` with one BLAS thread each. Every run is deterministic given its seed. Run from `code/`:
```
cd code
export OMP_NUM_THREADS=1
python3 check_07_coverage.py                 # theory checks [1]-[6]                      ~4 min,  -> results/check_07_coverage.txt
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
Earlier results (E1–E19, K1–K10, C1) reproduce bit for bit with the scripts listed in `code/README.md`.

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
model = get_peft_model(GPT2LMHeadModel.from_pretrained("gpt2"), cfg)
for name, p in model.named_parameters():          # FFA-LoRA: freeze A, train B only
    if "lora_A" in name: p.requires_grad_(False)
# one sketch round: A <- top-r right singular vectors of the pi-weighted gradient of each target weight
# (weak devices sketch only the layers they can reach; the server can also sketch on a small public batch)
```
**Per-device payloads from `configure_train`** (one `Message` per node; `ConfigRecord` contents). Cost model for top-k of
L layers: `c_top ≈ F(1 + k/L)`, `c_full ≈ 2F`, so for k = 2, L = 12: `c_top/c_full ≈ 0.58`.
```python
strong            : ConfigRecord({"lowest_layer": 0,  "local_steps": s_k,                 "lr": lr_t})
weak, FLOP-bound  : ConfigRecord({"lowest_layer": 0,  "local_steps": int(0.58 * s_k),     "lr": lr_t})   # coverage
weak, memory-bound: ConfigRecord({"lowest_layer": 0,  "local_steps": floor(0.34 * s_k + u), "lr": lr_t,
                                  "activation_checkpointing": True})                                       # C3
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
- (b) Activation memory: checkpointing (≈ 0.34·s steps at equal FLOPs; testbed result §5.7) must actually fit the device.
- (c) LoRA with plain SGD needs its own lr range.
- (d) The gradient-SVD sketch round costs one full backward per device.
