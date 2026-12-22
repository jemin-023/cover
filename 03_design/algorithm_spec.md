# Final scheme — implementation spec (2026-10-24; costs and overhead revised 2026-10-25)

**COVER** (coverage at equal compute) = FFA-LoRA adapters + FedNova-uniform aggregation + a tuned server optimizer +
**equal-compute full-depth steps for weak devices**. Devices that cannot hold full-depth activations can test **activation checkpointing** with ⌊c_ck·s + u⌋ full-depth steps at equal expected FLOPs: c_ck = 0.521 on GPT-2
small (measured; checkpointed full depth needs less activation memory than top-only there), 0.343 in the small-net cost
model (C3, step budget simulated: F_π −0.03 to −0.08, 8–9/10; worst-client −1 pt for 2-step budgets). Guarded cross-block borrowing for them was tested and is kept only as
an *experimental* option (it did not reliably help; §3). Math: `02_math/07_coverage_floor.md` (Thm 7.1/7.1′ floor, Thm 7.2 + Prop 7.4 borrowing, Props
7.3/7.5 equal compute). Reference code (numpy): `code/kill/wp2_scheme.py` (`deep_mem`, `nova_ck_plugin`), on top of
`code/smallnet.py` (`ADAPTER = "ffa"`). Evidence for the small-net numbers (C2, WP2a, WP2b, WP3): [`code/results/`](../code/results) and the [technical report](../docs/TECHNICAL_REPORT.md).

## 1. Model side (PEFT)
- Each targeted module gets an FFA-LoRA adapter: `y = W₀x + B(Ax)`. **A (r × n) is frozen** and set once to the top-r
  right singular vectors of the π-weighted gradient at W₀ (one sketch round; weak devices sketch only the layers they can
  reach). **B (m × r) is trained, initialised at 0.** The adapter is exactly linear in B, so averaging B is exact: no
  FedIT cross-term (`02_math/02` Prop 1). In PEFT: `LoraConfig(r=8, target_modules=[...])`, then
  `lora_A.requires_grad_(False)` and copy the sketch basis into `lora_A.weight`. Small-net evidence on capacity:
  E16 (0.484 vs 0.480 for inexact LoRA at equal size). That is one small comparison, not a guarantee: a frozen A
  cannot represent later updates outside its row space. (LM1's code sketched all layers on every client;
  `fedlora.py --sketch reach` implements the reachable-layers rule; with it COVER-clip won 10/10 in LM2.)
- **Stabiliser (GPT-2).** Cap each reporter's per-block report norm at 2× the median of that block's reporters
  (`fedlora.clip_reports`, the "-clip" arms of LM2). It lets COVER use the undamped server step, but 1 in 30 runs
  still blew up, and the checkpointed variant 3 in 10.
- **Aggregation blocks** collect the three B matrices per GPT-2 layer (c_attn, attention c_proj and MLP c_proj). A device trains the blocks of layers `≥ lowest_layer`; lower layers run without grad
  (`torch.no_grad()` or `requires_grad_(False)` on their B).

## 2. Client procedure (per round)
```
input  : B-blocks θ_t, config {lowest_layer ℓ, local_steps s, lr η, batch b}
B ← θ_t
for i in 1..s (until deadline or crash):
    sample a minibatch; loss = CE(model(B), batch)
    backprop to layer ℓ only; B_l ← B_l − η ∇_{B_l} loss  for l ≥ ℓ
report : for each trained block l, y_l = (θ_t,l − B_l)/(η · i)   (FedNova-normalised: progress per step actually run)
         metadata: steps run i, trained blocks
```
A device that crashes after i ≥ 1 steps still reports `y` (normalised by i). FedNova uses partial work this way;
FedAvg-style rules drop it.

## 3. Server procedure (per round t)
```
configure: for each device k pick (ℓ_k, s_k)
    strong device              : ℓ = 0,      s = s_k(budget)
    weak, FLOP-bound           : ℓ = 0,      s = ⌊s_k(budget) · c_top/c_full + u⌋, u ~ U(0,1)   (≈ s_k/2 for LoRA, see §5) ← coverage
    weak, memory-bound         : ℓ = 0 with activation checkpointing, s = ⌊s_k(budget) · c_top/c_ckpt + u⌋, u ~ U(0,1)
                                 (c_ckpt ≈ c_full + one forward of the blocks: 0.521·s_k on GPT-2 small,
                                  measured; ≈ 0.34·s_k in the testbed's cost model, C3)
    (fallback if even checkpointed activations do not fit: ℓ = ℓ_k^max, s = s_k, top only)
aggregate, per block l (DEFAULT):
    for LM2 -clip arms: cap each report norm at 2 × median reporter norm for l, preserving direction
    P_l   = devices that reported block l;   ĝ_l = Σ_{P_l} π_k y_{k,l} / Σ_{P_l} π_k          (FedNova, π uniform)
    server step (FedAvgM): buf_l ← β buf_l − η τ_eff ĝ_l ;  θ_{l} ← θ_l + η_s buf_l          ((η_s, β) tuned)
aggregate (EXPERIMENTAL worst-client mode, not recommended; `ofs_plugin(ck=True, guard=True)`):
    μ_l   = precision-weighted mean of offset-corrected reports;  offsets b_{k,l} ← EMA_0.2(y_{k,l} − μ_l)
    target = μ_l + Σ_k π_k b_{k,l} over every device ever seen (absent devices stay in the objective)
    for a top-only device w: b_{w,l} := Â_l b_{w,top}, Â_l ridge map fitted on devices with offsets in both blocks,
        used only while |J| ≥ 3 and its leave-one-device-out R² > 0                               ← empirical heuristic guard (not the population guarantee of Prop 7.4)
log: per-block objective weights (who the round optimised for), guard decisions, steps run
```
### 3a. Server trust region (LM8, arm `COVER-tr2-clip`; preregistered test `code/results/lm/prereg_lm8.md`)
**Why it is needed.** Under COVER, a weak device runs 1–3 full-depth steps. Its report y = Δ/(lr·s) is then a
1–3-step gradient, 10–40× the norm of a 40-step device's average report. The 2×median clip normally caps it. But the
median breaks down when weak devices are at least half of a round's reporters: with 2 reporters, max ≤ 2·median always
holds (Lean: `Audit.TrustRegion.clip_two_vacuous`). GPT-2 X seed 148, round 2: only devices 0 and 3 report, the clip is inactive, and the server step is 12× its
running median. Test loss goes from 3.1 to 10.5, and the run ends at 3.16 instead of ~2.85. This affected 6 of 20 LM7 X
seeds.

**Rule.** It runs once per round, after the per-block aggregation above and before θ is touched. It uses one global
norm over all blocks updated this round:
```
n_t = β·buf + Δ_t              (Δ_t = the per-block FedNova deltas −η τ_eff ĝ_l, stacked; blocks without reporters excluded)
u   = η_s·‖n_t‖
ρ_t = median of the last 5 accepted norms (empty at t = 0)
f_t = 1 if t = 0 else min(1, c·ρ_t / u)            c = 2
buf ← f_t·n_t ;  θ ← θ + η_s·buf ;  append f_t·u to the history
```
The stored buffer is the rescaled one, so momentum does not carry the excess. The accepted norm is ≤ c·ρ_t and ≤ u
(Lean: `Audit.TrustRegion.tr_accepted_le_cap`, `tr_accepted_le_u`). Log (t, u, c·ρ_t, f_t) in the round's
MetricRecord. On normal seeds the cap binds in few rounds: in dev it bound only in the predicted few-reporter rounds
(X 148: rounds 2–6; X 144: round 1).

**Flower.** Keep `hist` (a list of floats) as strategy state next to `buf`. Construct one `dc_arms.Arm("COVER-tr2-clip")`
per run (the state lives on it) and keep calling `dc_arms.server_round(arm, None, ...)`. The reference implementation is
`dc_arms.sg_step`, and `code/lm/check_lm8.py` checks it (existing arms bitwise unchanged). Also in `dc_arms`, as a dev
knob only, not recommended: `-wu<R>`, a linear server-step warm-up.

**Outcome of this first version: not adopted** (the preregistered LM8 rules P1-X and P1-H failed). The failures are in the warm-up: (i) round 0
has no reference, and (ii) a capped round stores c·ρ_t, so a run of capped rounds raises the reference by c each time
(H 159: 2.2 → 4.5 → 6.7 → 9.0). §3b is the fix that replaced it.

### 3b. Robust server trust region (final arm `COVER-rtr2-r0-clip`; preregistration `code/results/lm/prereg_lm9.md`)
Status: **adopted** as the final method (used in LM10 and later campaigns). The algebraic facts below are Lean-checked
(`lean/Audit/RobustTR.lean`); the effect on GPT-2 is measured, not proved.
```
u   = η_s·‖n_t‖                                   (as §3a)
ρ_t = median of the last 5 STORED entries; at t = 0 (empty history):
      ρ_0 = η_s·η·τ_eff·sqrt(Σ_l min_{k reports l} ‖ŷ_{k,l}‖²)   (per-layer minimum clipped report norm; "-r0")
if u ≤ c·ρ_t:  a = u,                               store u
else:          a = max((c·ρ_t)²/u, ρ_t),            store ρ_t          c = 2
f_t = a/u ;  buf ← f_t·n_t ;  θ ← θ + η_s·buf
```
- **No ratchet.** A capped round stores the reference itself, so stored entries and references stay below any bound of
  the uncapped proposals (Lean `Audit.RobustTR.stored_le_bound`, `ref_le_bound`; the window median enters as the
  hypothesis "ρ_t ≤ B when all earlier stored entries are ≤ B", true for an element or a midpoint, `mid_le`).
- **Redescending with a floor.** a ≤ c·ρ_t and a ≤ u (`acc_le_cap`, `acc_le_u`); a = u inside (`acc_inside`); outside,
  a is non-increasing in u (`acc_antitone`): the further a proposal is from the reference, the shorter the accepted step
  (LM8 X 168: a 6.5× proposal accepted at 2× still made a transient). a ≥ min(u, ρ_t) (`acc_ge_min`), so the safeguard
  cannot stall the run, even with a frozen reference.
- **Round 0.** ρ_0 ≤ the report norm of any single client that reports every layer, whatever the others report
  (`r0_le_reporter`): oversized reports cannot raise it. (The median of the reports would be raised by them in a
  weak-majority round, the §3a breakdown.)
- Exclusive with `-tr<c>`; existing arms bitwise unchanged (`code/lm/check_lm8.py`).

Why borrowing is not in the default: on plain FedNova it is inert (|Δ worst| ≤ 0.001; WP2a H6, WP2b world M H8). Inside the
OFS target it helped the worst client on the core-adapter testbed (+1.0 to +3.4 pts, 8–9/10) at 0.04–0.09 nats of F_π
(WP2a; the guard removes the REV harm, −1.1 → −0.0 pts). On FFA with a memory-bound device it did not help (worst +0.1,
F_π +0.035; WP2b H8′). It is kept as an **experimental, not recommended** option.
Defaults on the testbed: π uniform; r = 8; `τ_eff = Σ π_k τ_k`; local lr 0.15/(1 + t/60); (η_s, β) chosen on held-out
seeds from {1, 0} ∪ {0.1, 0.3, 1} × {0.5, 0.9}, or server Adam; ridge λ = 0.02·tr(XᵀX)/n; offset EMA 0.2.
Optional: capped π (`PROJECT_PLAN` §6, γ = 1.5) in place of uniform π (arm FINAL-cap in WP2b).

## 4. Proposed Flower mapping (version must be pinned and integration tested)
This is a proposed Flower Message-API mapping. Numeric layer IDs fit MetricRecord; string names require configuration metadata. Pin Flower/PEFT versions and run an equivalence test before claiming deployed integration.
| scheme step | Flower |
|---|---|
| per-device (ℓ, s) | `configure_train(server_round, arrays, config, grid)` returns one `Message` per node. Its `ConfigRecord` holds `{"lowest_layer": ℓ, "local_steps": s, "lr": η}`; for a FLOP-bound weak node `{"lowest_layer": 0, "local_steps": ⌊s/2⌋}` instead of `{"lowest_layer": ℓ_max, "local_steps": s}` |
| device class (FLOP- vs memory-bound) | static node property; `context.node_config` or a one-off capability report |
| client training | `ClientApp` `train` handler: set `requires_grad` on B blocks of layers ≥ ℓ, run s steps, return y in an `ArrayRecord` (only trained blocks) and `{"steps": i, "blocks": [layer indices]}` in a `MetricRecord` (numeric ids; string names need a `ConfigRecord`) |
| crash / no reply | `Message.has_error()` or no reply before the timeout ⇒ device absent this round (FedNova renormalises over who reported) |
| aggregation + server momentum (+ experimental borrowing) | `aggregate_train(server_round, replies)` keeps `buf` (and, in worst-client mode, offsets and Â) as strategy state; FedNova + momentum is ~20 lines, the worst-client mode ~50 (`k10_offset.ofs_plugin(ck=True, guard=True)`) |
| audit | `MetricRecord` from `aggregate_train`: per-block objective weights, guard on/off per block |

## 5. Overhead
At batch 8×128 on the measured T4 setup, the dominant-operation FLOP counter gives top/full=.699915. The .703546 allocation is about .52% above equality before crash rounding. Actual total work also depends on completed steps, sketch overhead and diagnostics. The small-net comparison uses an analytic cost budget.

C3 validates the simulated .343-step allocator, not a checkpoint engine. On the measured GPT-2 configuration, real checkpointing has top/ckpt FLOPs .520569 and a lower measured peak; LM2 M6 nevertheless fails its mean/win criterion with three blow-ups.

Measured peak allocated CUDA memory above the resident baseline is approximately 797 MiB top-only, 1518 MiB full-depth and 742 MiB checkpointed at batch 8×128, T4 fp16. This includes temporary tensors and gradients and is configuration-specific.

Core aggregation and momentum require linear work in received parameters and O(sum_b D_b) state. Optional memory/borrowing adds O(K sum_b D_b) storage and the stated implementation-dependent solves/products. The initial gradient sketch is an additional nonzero compute, communication and memory cost.

On the measured GPT-2 configurations, checkpointed full-depth steps have lower incremental peak allocated CUDA memory than top-only steps. Other devices require a configuration-specific end-to-end memory check, including sketch/setup and persistent state.
*Revised 2026-10-25 (audit D-payload, D-cost, D-memory, D-server): GPT-2 numbers are now measured
(`code/lm/bench_cost.py`, `results/lm/bench_cost.jsonl`, Kaggle T4, batch 8 × 128). The memory-bound column used to
describe borrowing; it now describes checkpointing, and borrowing has its own column.*

| item | top-only weak device | COVER (FLOP-bound weak device) | COVER (memory-bound weak device: checkpointing) | optional borrowing (not recommended) |
|---|---|---|---|---|
| device FLOPs per round | s · c_top | **same expected planned cost in the model** (⌊c·s + u⌋ full steps, c = c_top/c_full) | **same expected planned cost in the model** (⌊c_ck·s + u⌋ checkpointed full steps, c_ck = c_top/c_ckpt) | same as top-only |
| step cost | GPT-2 small: 366 GFLOP | 523 GFLOP → c = 0.700 measured (analytic 0.704; body-only model `F(1 + k/L)` vs `2F` gives 0.58 because it omits the LM head) | 704 GFLOP → c_ck = 0.521 | — |
| uplink floats | B of trained top layers | **B of all layers** (small net: 64 → 1,088; GPT-2 small, r = 8 on c_attn, attn.c_proj and mlp.c_proj: 61,440 → 368,640, 1.47 MB fp32) | same as FLOP-bound | unchanged |
| incremental peak allocated CUDA memory (GPT-2 small; includes temporaries and gradients) | +797 MiB (batch 8 × 128); +1.5 GB (4 × 512) | **+1518 MiB**; +2.8 GB (4 × 512) | **+742 MiB**: below top-only, since the 50k-vocab logits dominate; +1.4 GB (4 × 512) | unchanged |
| server memory | buf: Σ_b D_b | same | same | + one offset per (device, block): K·Σ_b D_b floats (as MIFA) |
| server compute | linear aggregation over received blocks, O(K·Σ D_b) | same | same | per lower block: n ridge solves of size n−1 for the guard + one of size n, each n × n plus D_b × D_t products |
| extra device gradients | FFA sketch once per run (≈ 1.2 full steps, dense weight gradients, +1.6 GB at 8 × 128) | same | same, restricted to reachable layers (`--sketch reach`) | same |

On the small nets the analytic cost model gives c_full/c_top = 12.5k/6.2k = 2.01 (3-layer) and 24.0k/12.0k = 2.005
(6-layer, top-2 weak devices); the numpy code itself forms dense gradients, so it is not a cost measurement. The
small-net checkpointing budget (C3) used 6.2k/18.1k = 0.343. Diagnostic passes in the numpy harness (split-batch
variance, secant) are measurement overhead of the CHORUS-era code, not part of COVER.

## 6. What each requirement maps to (measured numbers in the [technical report](../docs/TECHNICAL_REPORT.md) §3)
- **R2 (weak devices contribute):** coverage puts weak devices' data into *every* block. In the lower blocks their
  objective weight goes from 0 (top-only) to their participation share; see `results/r4_weights.txt`.
- **R3 (dropout):** partial work is used (FedNova normalisation), and absent devices drop out of the renormalised mean.
  Server momentum smooths the round-to-round change. This part is inherited from FedNova + momentum, not new.
- **R4 (no quiet dominance):** step normalisation removes the τ channel to first order in ηh only (at finite step size a
  curvature tilt remains, `02_math/08` Theorem T1), uniform π removes the data channel, and coverage
  removes the *compute-rich-devices-own-the-lower-layers* channel. The availability channel ρ_k remains: FedNova
  renormalises over who reported (see `r4_weights.txt`).

---

## Negative result / baseline: CHORUS (kept for the record)
CHORUS (`02_math/03`, `code/chorus.py`) was the first proposal: empirical-Bayes random-effects pooling of each block,
with per-client staleness-aware memory and an influence ceiling. Its identities hold (C1–C14, verified), but on the
small net a tuned FedNova-unif + server momentum **ties it on F_π and beats it on worst-client accuracy by ~2 pts**,
also under outage and departure (E18, E19, C1). Thm 7.1 bounds its fixed-parameter risk under the observation model; extending this through training needs the additional conditions of Thm 7.1s or 7.1′. It
stays in `code/` as a baseline (`method="CHORUS"`) and in the WP2b table. Original spec, for reference: client reports
`y_b = (θ_t,b − S_b)/(ηs)`, split-batch variance `σ²_b`, secant curvature `q_b`; the server calls
`ChorusAggregator.aggregate(reports, θ_t, eta_eff=η_t τ_eff)` and steps `θ ← θ − η_t τ_eff ĝ`. In Flower: `y` in the
`ArrayRecord`, `σ², q, steps` in the `MetricRecord`, and memory takes over on `has_error()`.

### Realized work under crashes

For planned integer S>0 and crash probability d, with a crash uniformly selecting completed work in {0,…,S−1}, E[completed|S]=(1−d/2)S−d/2. If S can be zero, average this as (1−d/2)E[S]−(d/2)P(S>0). Zero-step clients do not report. Thus unbiased rounding of the planned budget does not ensure exact equality of executed work or reporter weights after crashes. Setup/sketch and diagnostic costs must be added separately.
