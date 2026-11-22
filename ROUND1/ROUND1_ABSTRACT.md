# COVER: Cheap Federated LoRA Where Weak Devices Reach Every Layer

**Theme 1, Problem 1: Cheap Fine-Tuning Across Weak, Scattered Devices**

## 1. Problem understanding
The usual way to include a weak device, training only its top LoRA layers, causes two of the brief's three failures. A top-only device reports nothing about the lower layers, so they are fitted only to the strong devices' data. Strong devices hold 100% of the lower-layer objective (a fifth dominance channel beside data size, local steps, availability and update size), and a weak device's data barely moves the model.

## 2. Core theory: the coverage floor
**Model.** Device k's gradient on a block b (one layer's LoRA matrix, D_b entries) is g_kb = μ_b + β_kb: shared signal plus device-specific heterogeneity β_kb, independent across devices, mean zero, variance τ_b² per entry. The target is g_πb = Σ_k π_k g_kb with fixed weights π (uniform). Out_b is the set of devices that do not train block b; n_b is the number that do.

**Theorem 1 (coverage floor; proved, numerically verified).** For any server rule that estimates block b from the reports of the devices that train it, and every μ_b:

 E‖ĝ_b − g_πb‖² ≥ D_b τ_b² Σ_{k∈Out_b} π_k².

For Gaussian offsets the worst case over μ_b adds D_b τ_b² (Σ_{Out_b} π_k)² / n_b even with noiseless reports.

*Why.* Offsets of devices in Out_b are independent of everything the server sees and have mean zero, so the best prediction of their share is 0, leaving error π_k² D_b τ_b² each. The shared part is estimated from only n_b devices. The errors add.

*Consequence.* In top-only training the weak devices are in Out_b for every lower layer, so the floor is positive there. No reweighting, FedNova, MIFA, momentum or Adam lowers it: the information is never sent. With full coverage Out_b is empty and the offset term vanishes. **Theorem 2** carries the floor through every training round, for any rule using the full history, under block-separable heterogeneity.

**Proposition 3 (equal-compute crossover; proved for a quadratic model).** Trade a weak device's s top-only steps for ⌊c·s⌋ full-depth steps, c being the FLOP ratio (measured 0.70 on GPT-2 small). Full depth wins when the rounds R the server effectively averages over satisfy

 R > R* = [D_low v_low + (1−c) D_top v_top] / (c · s · D_low τ_low²),

with v the per-step gradient noise. The numerator is the noise price of fewer steps; the denominator is the floor removed. Coverage pays when τ_low² is large; one backward pass per strong device measures it first (Step 0).

## 3. The scheme, and why it meets each requirement
- **R2.** A weak device runs ⌊c·s⌋ full-depth steps at the cost of s top-only steps (c = 0.52 with activation checkpointing if memory-bound), removing its share of the floor.
- **R3.** Each report is divided by the steps actually run, y = (θ − B)/(η · steps), so a device that crashes after one step still gives a valid gradient. The server averages whoever reported, per block, with heavy-ball momentum.
- **R4.** FedAvg's first-order effective weight on device k scales with local steps × availability-weighted data share, roughly quadratic in data share. Uniform π removes the data channel and step normalisation removes the step channel to first order in ηh only, coverage removes the depth channel, and clipping each report at twice the median norm limits large norms. *[Corrected 2026-11-22 (`02_math/08` §1 rows 6–7): at COVER's fixed point the effective weights are ω_k(h) ∝ ν_kφ̄_k(ηh) (Theorem T1), so a curvature tilt from saturated long local runs and the availability tilt ν both remain; the clip is not an influence ceiling, since with ≤ 2 reporters 2·median ≥ max and it never binds. The submitted PDF already states the clipping caveat.]*
- **Lightweight.** A is frozen (FFA-LoRA); only B is trained and sent, so averaging B exactly averages weight updates (1.5 MB per round).

## 4. Evaluation plan
**Setup.** GPT-2 small (TinyLlama as scale-up), five nodes, step budgets 40/20/10/4/2, two weak. Worlds: cross-domain, half-mixed, IID (harmlessness), crashes, a 50-round outage, permanent departure.

**Baselines.** FedAvg, top-only FedNova with tuned momentum, FedAdam, MIFA; controls: top-only at COVER's step count.

**Metrics.** *R2:* weak-node loss. *R3:* loss under outage, departed node's loss, blow-up rate. *R4:* each device's effective weight against its 0.20 target. *Overall:* mean and worst-client loss, cost. **Theory test:** measure τ_low² and check that the gain follows Proposition 3.

**Rigor.** Pass/fail bars written before each run; tuning on held-out seeds; 10 fresh paired seeds.

**Pilot evidence.** Numerical checks of Theorems 1–2 and Proposition 3 pass. In pre-registered runs on a 3-layer testbed, COVER lowers loss by 0.107 nats against tuned FedNova (20 of 20 seeds) and raises weak-node accuracy from 0.371 to 0.405. On GPT-2 cross-domain data, lower-layer heterogeneity is about 5× the top layers' and COVER gains 0.116 nats on 9 of 10 seeds (Wilcoxon p=0.04).

## 5. Novelty
A lower bound, a decision rule and a controlled test, not a new optimizer. (i) A block-level lower bound for partially observed devices; related work (EmbracingFL, LEFF) bounds its own method from above. (ii) Depth as a dominance channel. (iii) Equal-FLOP reallocation from top-only to full-depth steps with a closed-form crossover; TimelyFL's depth-first heuristic lacks a controlled test.

## 6. Limits and readiness
- **Conditional.** Theorem 1 needs independent offsets. Theorem 2 needs block-separability, which fails on GPT-2 cross-domain data; Theorem 1 does not need it.
- **Not free.** Strong domains lose 0.03–0.05 nats; at low heterogeneity COVER costs 0.02. The Step-0 gate is not yet validated.
- **Instability.** One run in 30 diverged (checkpointed variants, 3 of 10); a tighter clip is next.
- **Inherited.** Dropout robustness is FedNova's and momentum's, not ours.
- **Readiness.** Theory, checks, a small-net testbed and a GPT-2 harness are built and logged; an independent 95-item audit is applied.
