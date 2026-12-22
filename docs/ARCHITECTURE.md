# COVER architecture

COVER = **CO**verage at equal compute. This page describes the method and the system that runs it. The precise
algorithm is in [`03_design/algorithm_spec.md`](../03_design/algorithm_spec.md), the runtime design in
[`code/fl/SPEC.md`](../code/fl/SPEC.md), and the measurements in [`RESULTS.md`](RESULTS.md).

## 1. The idea

In federated LoRA, a weak device usually trains only the **top** layers, because backpropagating to the bottom costs
more compute and memory. Its data then never produces a gradient report for the **lower** layers, so those layers are
fitted only by the strong devices. COVER keeps the weak device's compute budget and spends it differently: **fewer
steps, each one full-depth** (about 70% as many on GPT-2 small).

```
              layer:  0  1  2  3  4  5  6  7  8  9 10 11
  strong (×3)         ■  ■  ■  ■  ■  ■  ■  ■  ■  ■  ■  ■    many steps
  weak, top-only      ·  ·  ·  ·  ·  ·  ·  ·  ·  ·  ■  ■    s steps          lower layers: no report
  weak, COVER         ■  ■  ■  ■  ■  ■  ■  ■  ■  ■  ■  ■    ≈ 0.7·s steps    reaches every layer
```

| Requirement | Part of COVER that handles it |
|---|---|
| Lightweight fine-tuning | Only the LoRA `B` matrices are trained and sent (GPT-2 small, r = 8: at most 368,640 floats, 1.47 MB per round) |
| Weak devices contribute | Coverage: full-depth steps give them a say in every layer |
| Survives dropout | Partial work counts; absent devices leave the average; momentum smooths the step |
| No quiet dominance | Step normalisation, equal client weights, and coverage of the lower layers |

## 2. System overview

```mermaid
flowchart TB
    subgraph SETUP["One-time setup"]
        direction LR
        S0["Gradient sketch<br/>each client sends a base-model gradient<br/>on 8 samples"]
        S1["Server takes the top-r SVD<br/>of the weighted gradient per module"]
        S2["Freeze A, start B at 0"]
        S0 --> S1 --> S2
    end

    subgraph SERVER["Server: Flower ServerApp"]
        direction TB
        CFG["Plan the round<br/>layers and steps per device"]
        AGG["Aggregate<br/>clip → average per block → momentum → trust region"]
        STATE[("B blocks, momentum buffer, frozen A")]
        CFG --> AGG
        AGG <--> STATE
        STATE --> CFG
    end

    subgraph CLIENTS["Clients: Flower ClientApps"]
        direction TB
        STRONG["Strong devices<br/>all 12 layers, s steps"]
        WEAK["Weak devices<br/>all 12 layers, ⌊0.70·s + u⌋ steps"]
    end

    EVENTS["JSON event stream → live dashboard"]

    SETUP --> SERVER
    CFG -- "θ, A, {lowest_layer, local_steps, lr}" --> CLIENTS
    CLIENTS -- "update per block + steps actually run" --> AGG
    AGG --> EVENTS
```

## 3. One round

```mermaid
sequenceDiagram
    autonumber
    participant S as Server
    participant W as Weak device
    participant G as Strong device

    S->>G: θ, A, {all layers, 40 steps, lr}
    S->>W: θ, A, {all layers, 1 or 2 steps, lr}
    G->>G: 40 SGD steps
    W->>W: 1 or 2 full-depth SGD steps
    Note over W: may crash after i steps and still replies with partial work
    G-->>S: update per block, steps run
    W-->>S: update per block, steps run
    S->>S: clip → average each block over its reporters → momentum → trust region
    S->>S: evaluate per-client loss and emit a round event
```

A device that does not reply before its deadline is treated as absent for the round. The average is renormalised over
the others and nothing else changes.

## 4. Components

### 4.1 Model: FFA-LoRA adapters

Each targeted module (GPT-2: `c_attn` and both `c_proj`, over 12 layers) gets a low-rank adapter `y = W₀x + B(Ax)`
with r = 8. `A` is frozen, chosen once from the gradient sketch. Only `B` is trained and sent. Because the model is then
linear in `B`, averaging `B` is exact: there is no cross-term from averaging two factors separately.

### 4.2 Allocator

| Device | Layers trained | Steps | Compute against top-only |
|---|---|---|---|
| strong | all | s | — |
| weak, compute-bound | all | ⌊0.70·s + u⌋, u ~ U(0,1) | about equal in expectation |
| weak, memory-bound | all, with activation checkpointing | ⌊0.52·s + u⌋ | about equal in expectation |

0.70 and 0.52 are measured FLOP ratios. Adding the uniform `u` before rounding keeps the expected step count exact.

### 4.3 Server aggregation

For each layer block, over the devices that reported it:

```
clip        cap each report norm at 2 × the median of that block's reports, keeping its direction
average     ĝ = mean of the reports, each normalised per step actually run (FedNova), equal client weights
momentum    buf ← β·buf − η·τ_eff·ĝ ;  θ ← θ + η_s·buf
trust       if the step is more than 2 × the recent median step norm, shrink it before applying
```

The trust region is needed because a 1–2 step report from a weak device can be 10–40× larger than a 40-step average,
and the median clip cannot catch it when only two devices report.

### 4.4 Client

```
B ← θ
repeat for the planned steps (may stop early on a crash or deadline):
    loss on a mini-batch; backpropagate into layers ≥ lowest_layer; SGD step on B
report (θ − B) / (η · steps run) for every trained layer, plus the step count
```

## 5. Runtime

| Piece | What it does |
|---|---|
| `code/fl/cover_fl/core.py` | Framework-free round logic, matched number for number against the research harness |
| `code/fl/cover_fl/flower_apps.py` | Flower `ServerApp` and `ClientApp` (Message API), liveness checks, per-client deadlines, rejoin |
| `code/fl/cover_fl/events.py` | The `cover-fl/v1` event schema and validator: one JSON event per round |
| `code/fl/dashboard/` | Live web view of the event stream: losses, per-device status, influence and cost |
| `code/fl/docker/` | CPU and CUDA images; Compose with one server and five clients under CPU and memory limits; an automated kill-and-rejoin test; a driver for the live demo |
| `code/fl/desktop/` | Desktop console (Electron) that runs the live demo and shows the dashboard in one window |

The runtime ships the arms FedAvg, FedNova + clipping and COVER with clipping. The server trust region is implemented
in the research harness, `code/lm/dc_arms.py`.

## 6. Code map

| Layer | Files |
|---|---|
| GPT-2 / TinyLlama harness | `code/lm/fedlora.py` (model, sketch, local training, evaluation, allocator), `fedlora_dc.py` (runs), `dc_arms.py` (server rules), `fedlora_scale.py` (TinyLlama) |
| Cost measurement | `code/lm/bench_cost.py` |
| Analysis | `code/lm/analyze_*.py` |
| NumPy testbed | `code/smallnet.py`, `code/harness.py`, `code/kill/wp2_scheme.py` |
| Theory and proofs | `02_math/`, `lean/` |

## 7. Status of the main claims

| Claim | Status |
|---|---|
| Averaging `B` with a frozen `A` is exact | proved in Lean (`Extra.lora_core_exact`) |
| Without coverage an error floor remains that no server rule removes | derived under block-separability assumptions; algebraic core Lean-checked. The assumptions do not hold exactly on GPT-2 |
| COVER beats FedNova, FedAvg and other baselines on GPT-2 across domains | measured, preregistered, 20 paired seeds |
| COVER on devices with similar data | slightly worse than FedAvg; a step-0 gate chooses between them |
| COVER under secure aggregation | measured at negligible cost; does not protect against cross-round or released-model leakage |
| Borrowing information across layers instead of coverage | not recommended: no reliable benefit in training |
