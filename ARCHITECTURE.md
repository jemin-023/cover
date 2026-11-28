# COVER architecture

*COVER = **CO**verage at equal compute. This is the final scheme of the Theme 1 / Problem 1 submission ("Cheap
fine-tuning across weak, scattered devices"). Every number below comes from `03_design/algorithm_spec.md`,
`SUBMISSION.md` and `code/lm/fedlora.py`. The diagrams are Mermaid, so they render on GitHub and in most Markdown
viewers.*

---

## 1. The idea in one paragraph

In federated LoRA, a weak device usually trains only the **top** layers, because backprop to the bottom costs more
compute and memory. The consequence is that its data never produces a gradient report for the **lower** layers, so
those layers are fit only by the strong devices. COVER keeps the weak device's compute budget the same but spends it
differently: **fewer steps, each one full-depth** (about 70 % as many on GPT-2 small, about half on the small net). The
weak device's data then reaches every layer. Everything else in the scheme is a deliberately simple, well-tested
baseline: FFA-LoRA adapters, FedNova aggregation, server momentum.

| problem-statement requirement | which part of COVER handles it |
|---|---|
| **R2**: weak devices contribute *meaningfully* | Coverage: full-depth steps give weak devices a say in the lower layers |
| **R3**: survives dropout | FedNova uses partial work (a crashed device still reports); absent devices drop out of the renormalised mean; server momentum smooths the round-to-round change |
| **R4**: no quiet dominance | FedNova removes the "more local steps" channel, uniform π removes the "more data" channel, coverage removes the "strong devices own the lower layers" channel |
| **R1**: lightweight | Only the B matrices are trained and sent (GPT-2 small, r = 8: at most 368,640 floats ≈ 1.47 MB fp32 per round) |

---

## 2. System overview

```mermaid
flowchart TB
    subgraph SETUP["One-time setup (round 0)"]
        direction LR
        S0["Gradient sketch<br/>each client computes a base-weight gradient<br/>on 8 samples (weak clients: only layers they can reach)"]
        S1["Server forms the π-weighted gradient<br/>and takes the top-r SVD per module"]
        S2["Freeze A = top-r right singular vectors<br/>Initialise B = 0"]
        S0 --> S1 --> S2
    end

    subgraph SERVER["SERVER (custom Flower ServerApp, code/fl/SPEC.md §7)"]
        direction TB
        CFG["<b>configure_train</b><br/>pick (lowest_layer, local_steps) per device<br/>FLOP-aware allocator: weak devices get<br/>⌊c·s + u⌋ FULL-depth steps"]
        AGG["<b>aggregate_train</b><br/>1. optional report clipping<br/>2. FedNova mean per block, over reporters only<br/>3. server heavy-ball momentum"]
        STATE[("Server state<br/>θ: all B blocks<br/>buf: momentum buffer<br/>A: frozen bases")]
        CFG --> AGG
        AGG <--> STATE
        STATE --> CFG
    end

    subgraph CLIENTS["CLIENTS (Flower ClientApps, simulated nodes)"]
        direction TB
        STRONG["<b>Strong devices</b> (3 of 5)<br/>layers 0–11, s_k steps"]
        WEAKF["<b>Weak, FLOP-bound</b> (2 of 5)<br/>layers 0–11, ⌊0.70·s_k + u⌋ steps<br/>(was: top-2 layers, s_k steps)"]
        WEAKM["<b>Weak, memory-bound</b> (optional)<br/>layers 0–11 with activation checkpointing,<br/>⌊0.52·s_k + u⌋ steps"]
    end

    SETUP --> SERVER
    CFG -- "θ, A, config {lowest_layer, local_steps, lr}" --> CLIENTS
    CLIENTS -- "y per trained block + steps actually run<br/>(a crash still replies with partial work)" --> AGG
    EVAL["Evaluate per-client CE and accuracy<br/>→ F_π, worst-client, weak-client loss"]
    STATE -.-> EVAL
```

The same system as plain text:

```
                      ┌───────────────────────── SERVER ─────────────────────────┐
  round 0 (once)      │  state: θ (all B blocks), buf (momentum), A (frozen)      │
  gradient sketch ──► │                                                           │
  A ← top-r SVD       │  configure_train(t):  for each device k pick              │
  B ← 0               │    strong           → lowest_layer 0, steps s_k           │
                      │    weak, FLOP-bound → lowest_layer 0, steps ⌊0.70·s_k+u⌋  │ ← the COVER change
                      │    weak, mem-bound  → lowest_layer 0 + ckpt, ⌊0.52·s_k+u⌋ │
                      └──────────┬───────────────────────────────▲───────────────┘
                 θ, A, config    │                               │  y_l, steps_run (partial work counts)
                                 ▼                               │
        ┌──────────── device k ───────────────────────────────────┴───┐
        │  B ← θ;  repeat i = 1..steps (stop early on crash/deadline): │
        │      SGD step on the B blocks of layers ≥ lowest_layer       │
        │  report  y_l = (θ_l − B_l) / (η · i)   for each trained l    │
        └──────────────────────────────────────────────────────────────┘
                                 │
                      ┌──────────▼─────────── aggregate_train(t) ────────────────┐
                      │  per block l, reporters P_l:                              │
                      │    (optional) clip each ‖y_k,l‖ to 2 × median over P_l    │
                      │    ĝ_l = Σ_{P_l} π_k y_k,l / Σ_{P_l} π_k    (FedNova)     │
                      │    buf_l ← β·buf_l − η·τ_eff·ĝ_l                          │
                      │    θ_l   ← θ_l + η_s·buf_l                                │
                      └───────────────────────────────────────────────────────────┘
```

---

## 3. Components

### 3.1 Model side: FFA-LoRA adapters (`Fed` class)

Each targeted module (GPT-2: `c_attn`, attention `c_proj`, MLP `c_proj`, so **3 modules × 12 layers**) gets a
low-rank adapter, `y = W₀x + B(Ax)`, with r = 8.

| piece | status | why |
|---|---|---|
| **A** (r × n) | **frozen**, set once from the gradient sketch | A fixed A makes the model exactly linear in B |
| **B** (m × r) | **trained**, starts at 0 | The only thing that is sent or averaged |
| consequence | averaging B is **exact** | Standard LoRA averages A and B separately, so the average has a cross-term (FedIT error). Here there is none |

*Trade-off:* a frozen A cannot represent later updates outside its row space. The small-net comparison (E16) showed
no loss at equal size, but that is a single comparison, not a guarantee.

**Aggregation blocks.** The 3 B matrices of one GPT-2 layer form one *block* `l`. The server aggregates block by block,
which is what lets devices that trained different depths coexist.

### 3.2 Server side

#### a) The allocator (`configure_train`, `alloc()` in `fedlora.py`)

Per device and round it returns `(steps, lowest_layer)`:

| device class | lowest layer | steps | cost vs. top-only |
|---|---|---|---|
| strong | 0 | s_k | n/a |
| weak, top-only (**baseline**) | 10 (top 2 of 12) | s_k | 1× |
| **weak, FLOP-bound (COVER)** | **0** | **⌊c·s_k + u⌋**, c = 0.7035, u ~ U(0,1) | ≈ 1× in expectation |
| weak, memory-bound (checkpointed) | 0, with activation checkpointing | ⌊c_ck·s_k + u⌋, c_ck = 0.521 | ≈ 1× in expectation |
| fallback if even checkpointing doesn't fit | ℓ_max | s_k | 1× |

- `c = c_top / c_full` is the **measured** cost ratio of a top-only step to a full-depth step (T4, batch 8×128,
  0.6999; the code uses 0.7035). The small-net cost model gives about 0.5.
- `⌊c·s + u⌋` is **stochastic rounding**, so the *expected* step count equals c·s exactly. Without it, a weak device
  with 2 planned steps would get 1 step every round.

#### b) Aggregation (`aggregate_train`)

Per block `l`, over the devices `P_l` that actually reported it:

```
(optional)  clip:   cap each ‖y_k,l‖ at 2 × median(‖y_j,l‖ : j ∈ P_l), keeping its direction
FedNova:    ĝ_l   = Σ_{k∈P_l} π_k y_k,l / Σ_{k∈P_l} π_k          π uniform
momentum:   buf_l ← β·buf_l − η·τ_eff·ĝ_l ;   θ_l ← θ_l + η_s·buf_l        τ_eff = Σ π_k τ_k
```

| ingredient | what it does | which requirement it serves |
|---|---|---|
| **FedNova normalisation** (`y` is progress *per step actually run*) | A device that ran 3 steps and one that ran 40 contribute on the same scale. Partial work after a crash is usable | R3, R4 |
| **uniform π** | Weight comes from the declared target π, not from dataset size | R4 |
| **per-block renormalisation** | A block is averaged only over devices that reached it. A device that is absent is simply not in the denominator | R3 |
| **server momentum** (η_s, β tuned on held-out seeds) | Smooths round-to-round change, which is the stability you need under dropout | R3 |
| **report clipping** (the `-clip` arms; κ = 2) | FedNova multiplies a 1–2-step full-depth report by about 15× on GPT-2. Clipping at 2× the median keeps those reports from destabilising the lower layers | stability |

### 3.3 Client side (`Fed.local`)

```
input : θ (all B blocks), lowest_layer ℓ, steps s, lr η
B ← θ
for i in 1..s:                         # may stop early: crash / deadline
    minibatch → loss = CE(model(B))
    backprop only to layer ℓ;          # layers < ℓ run with no grad, so no activations are stored
    B_l ← B_l − η ∇ loss               # plain SGD, l ≥ ℓ
report : y_l = (θ_l − B_l)/(η·i) for each trained l,  plus  steps_run = i
```

Because nothing below `lowest_layer` requires grad, a top-only device never stores or backprops through the lower
activations. That is exactly the saving a full-depth step gives up, and why COVER shrinks `s` to compensate.

---

## 4. One round, step by step

```mermaid
sequenceDiagram
    autonumber
    participant S as Server (strategy)
    participant W as Weak device (e.g. k=4)
    participant G as Strong device (e.g. k=0)

    Note over S: lr = lr0 / (1 + t/decay)
    S->>S: which devices are present this round?
    S->>G: θ, A, {lowest_layer: 0, steps: 40, lr}
    S->>W: θ, A, {lowest_layer: 0, steps: ⌊0.70·2 + u⌋ = 1 or 2, lr}
    G->>G: 40 SGD steps on layers 0–11
    W->>W: 1–2 SGD steps on layers 0–11 (full depth)
    Note over W: may crash after i steps, still replies with partial work
    G-->>S: y for blocks 0–11, steps_run = 40
    W-->>S: y for blocks 0–11, steps_run = i
    S->>S: per block: clip → FedNova mean over reporters → momentum → update θ
    S->>S: every few rounds: evaluate per-client CE and accuracy
```

If a device does not reply (no reply before the timeout, or a `has_error()` message), it is treated as **absent for this
round**. FedNova renormalises over the others, and nothing else changes.

---

## 5. Why coverage matters: who updates which block

```
              layer:  0  1  2  3  4  5  6  7  8  9 10 11
  strong (×3)         ■  ■  ■  ■  ■  ■  ■  ■  ■  ■  ■  ■    many steps
  weak, top-only      ·  ·  ·  ·  ·  ·  ·  ·  ·  ·  ■  ■    s steps          ← lower layers: NO report
  weak, COVER         ■  ■  ■  ■  ■  ■  ■  ■  ■  ■  ■  ■    ≈ 0.7·s steps    ← reaches every layer
```

In layers 0–9 under the top-only scheme, the weak devices' objective weight is **0**, so the model optimises for the
strong devices only. Under COVER their weight in those layers rises to their participation share. Measured on a
cross-domain world, the weak devices' domains improve by 0.16–0.30 nats.

**Cost of coverage (be honest about this):**

- *Uplink* grows from 61,440 floats (the top 2 layers) to 368,640 (all 12 layers).
- *Activation memory* of a full-depth step is higher without checkpointing (+1518 MiB vs +797 MiB top-only). With
  checkpointing it is lower (+742 MiB), but the checkpointed variant blew up on 3 of 10 seeds in LM2.
- It is a **reallocation, not a free gain**: strong devices' domains lose 0.03–0.05 nats.

---

## 6. Code map

| layer | file | what is in it |
|---|---|---|
| **GPT-2 reference implementation** | `code/lm/fedlora.py` | `Fed` (PEFT model, sketch, `local`, `evaluate`), `alloc()`, `clip_reports()`, `run()` (the whole federated loop), `tau2()` (Step-0 heterogeneity diagnostic), `bench()` |
| cost measurement | `code/lm/bench_cost.py` | measured step FLOPs and peak memory (top-only / full / checkpointed) |
| analysis | `code/lm/analyze_lm.py`, `analyze_lm2.py` | the pre-registered statistics |
| cross-block predictability | `code/lm/separability.py` | D2, whether lower-layer offsets can be predicted from the top layer |
| run scripts | `code/lm/run_lm*.sh`, `kaggle_*.sh`, `laptop_*.sh` | batch launchers (laptop GPU and Kaggle T4) |
| **numpy testbed** | `code/smallnet.py`, `code/harness.py`, `code/kill/wp2_scheme.py` | the small-net worlds, tuning protocol and the reference scheme (`deep_mem`, `nova_ck_plugin`) |
| baselines | `code/chorus.py` (CHORUS, the first proposal, negative result), FedAvg / FedNova / MIFA inside `smallnet.py` | for the comparisons |
| checks | `code/check_identities.py`, `check_07_coverage.py` | numerical verification of the math |
| **Flower mapping** | *not yet in the repo* (`FLOWER_PLAN.md` (in git history) is the plan for `code/flower/`) | see §7 |
| math | `02_math/07_coverage_floor.md` | why top-only leaves a floor, why coverage removes it |
| design | `03_design/algorithm_spec.md` | the spec this document summarises |
| evidence | `SUBMISSION.md`, `WORKLOG.md` | all results, with their status tags |

---

## 7. Flower mapping

The mapping is **proposed, and there is no Flower code in the repo yet.** `FLOWER_PLAN.md` (in git history) describes the intended
`code/flower/` app. What exists is the plain-PyTorch loop in `fedlora.py::run`, which the Flower app is meant to
reproduce.

| COVER step | Flower (Message API) |
|---|---|
| per-device `(lowest_layer, steps)` | `configure_train` returns one `Message` per node. The `ConfigRecord` carries `{lowest_layer, local_steps, lr}` |
| device class (FLOP- vs memory-bound) | a static node property (`context.node_config`) or a one-off capability report |
| client training | `ClientApp` `train` handler: sets `requires_grad` on the B blocks of layers ≥ ℓ, runs s steps, returns y in an `ArrayRecord` and `{steps, blocks}` in a `MetricRecord` |
| crash or no reply | `Message.has_error()` or a timeout makes the device absent this round, and FedNova renormalises |
| aggregation and momentum | `aggregate_train` keeps `buf` as strategy state (about 20 lines) |
| audit | a `MetricRecord` of per-block weights and steps run |

---

## 8. What is solid and what is not

| claim | status |
|---|---|
| Averaging B with a frozen A is exact (no FedIT cross-term) | **proved** |
| Top-only reports leave the lower layers unobserved for weak devices; coverage fixes the missing-observation term | **proved** under stated assumptions (Thm 7.1s); the assumptions are **not** established for GPT-2 |
| COVER beats the strongest tuned baseline on the small-net testbed | **measured**, pre-registered, 10/10 and 18–20/20 seeds, 0.11–0.16 nats |
| COVER beats FedNova on GPT-2 in the cross-domain world X | **measured**: −0.116 nats, 9/10 seeds, Wilcoxon p = 0.042 (LM2, with clipping) |
| COVER on GPT-2 when clients are IID or only mildly different (H, S1) | **loses**: +0.02–0.025 nats, 0/10. A deployment would need a gate, which is untested |
| Stability | 1 blow-up in 30 runs even with clipping; the checkpointed variant blew up on 3 of 10 |
| Cross-block borrowing (predicting a top-only device's lower layers) | **experimental, not recommended**: inert on plain FedNova |
| CHORUS (empirical-Bayes pooling, the first proposal) | **dead**: a tuned FedNova plus momentum ties it on F_π and beats it on worst-client accuracy by about 2 pts |

Full details, with the evidence behind each row, are in `SUBMISSION.md` §3, §5.8–5.10 and §6.
