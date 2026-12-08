# Task A1 (D10) — Byte-Level Communication Inventory

**Base Commit (`main`):** `aa63a48e5893cef1709b5ea74db39fe72c09ee2f` (`aa63a48`)  
**Scope:** Read-only, source-verified audit of all client ↔ server communications in `client_sketch`, `client_fit`, and the Flower runtime (`hello`, `sketch`, `fit`).  
**Measurement Environment:** GPT-2 small (`124M`) + PEFT LoRA (`r=8`, `L=12`, `K=5`), measured via `FL.Fed(dev='cpu', amp=False, compile_model=False)` and `flwr.app.ArrayRecord` (`Flower 1.45.0`).

---

## 1. Executive Summary

1. **No raw token sequences leave any client over the Flower wire.** Only floating-point gradients/deltas and scalar metadata are transmitted.
2. **`client_sketch` (once at initialization) is vastly larger and richer than `client_fit`:** It transmits **56,623,104 float32 gradient elements (`226,492,416` raw bytes / `216.00 MiB`; `226,497,024` `ArrayRecord` bytes)** of the **full-rank frozen base weights `W`** across all 12 layers (`c_attn`, `attn.c_proj`, `mlp.c_proj`), computed on `N_SKETCH` sequences (`8` in `full`, `2` in `tiny`/`demo`) with `B = 0`.
3. **`client_fit` (every planned round) transmits `2×` what `up_bytes` reports:** `core.client_fit` returns **both** `rep` and `raw` (where `rep = -raw / (lr * steps)`), and `flower_apps.py` transmits **both** `ArrayRecord`s on the wire:
   - **Full-depth (`lowest=0`, 12 layers):** `368,640` elements per array list (`1,474,560` raw bytes), so **`737,280` elements (`2,949,120` raw bytes / `2.81 MiB`; `2,958,336` `ArrayRecord` bytes)** transmitted per reporting client per round — whereas `core.py`'s `up_bytes` logs only `1,474,560` bytes (one list).
   - **Top-2 (`lowest=10`, layers `10..11`):** `61,440` elements per array list (`245,760` raw bytes), so **`122,880` elements (`491,520` raw bytes / `0.47 MiB`; `493,056` `ArrayRecord` bytes)** transmitted.
4. **Server → Client downlink (`down_bytes` vs. actual wire):** `core.py` logs `down_bytes = 1,474,560` bytes (`theta` only), whereas `flower_apps.py` sends **both `theta` (`1,474,560` raw bytes) and `A` (`442,368` elements = `1,769,472` raw bytes)** every `fit` round (`3,244,032` raw bytes / `3,253,248` `ArrayRecord` bytes total), plus `cfg` and `job` `ConfigRecord`s.

---

## 2. Source-Code References

| Component | File & Lines | Role |
|---|---|---|
| Base model, LoRA adapters (`W`, `A`, `B`), `local()` | `code/lm/fedlora.py:41-47, 114-137, 199-219` | Defines `L=12, R=8, K=5, N_SKETCH=8, BATCH=8, SEQ=128`, `LOWEST=[0,0,0,10,10]`, `Fed.local()` returning `(rep, raw)`. |
| `pack_blocks` / `unpack_blocks` | `code/fl/cover_fl/core.py:43-48, 154-168` | Converts tensors to `float32` numpy arrays (`_to_f32_np`). |
| `client_sketch` | `code/fl/cover_fl/core.py:172-189` | Computes `autograd.grad(fed.loss(fed.ids(train_k[idx])), Ws) / FL.LOSS_SCALE` for `l in lowest..L-1`, returns `{l: [3 f32 arrays]}`. |
| `client_fit` | `code/fl/cover_fl/core.py:192-224` | Runs `fed.local(...)`, returns `k, t, steps, lowest, rep, raw, train_s`. |
| `sketch_instructions`, `A_arrays`, `plan_round` | `code/fl/cover_fl/core.py:262-274, 291-294, 352-377` | Server→client payloads for `sketch` (`idx`, `lowest=0`) and `fit` (`theta`, `A`, `cfg`/`job`). |
| `up_bytes`, `down_bytes` accounting | `code/fl/cover_fl/core.py:500-506` | Computes `down_bytes` (`theta` only) and `up_bytes` (`rep` only). |
| Flower `hello`, `train` (client), `main` (server) | `code/fl/cover_fl/flower_apps.py:206-237, 253-325` | Wraps payloads into Flower `Message(RecordDict({...}))` using `ArrayRecord` and `ConfigRecord`. |

---

## 3. Detailed Tensor Inventory (GPT-2 Small, `R=8`, `L=12`)

Per layer `l ∈ {0, ..., 11}`, PEFT wraps 3 modules (`c_attn`, `attn.c_proj`, `mlp.c_proj`) with `d_model = 768`, `d_ff = 3072`:

| Group | Tensor Shapes per Layer (`j = 0, 1, 2`) | Elements / Layer | Layers (`lowest..11`) | Total Elements | Dtype | Raw Bytes Formula | Raw Bytes |
|---|---|---|---|---|---|---|---|
| **`W[l]`** (frozen base weights / sketch grads) | `(768, 2304)`, `(768, 768)`, `(3072, 768)` | `1,769,472 + 589,824 + 2,359,296 = 4,718,592` | `12` (`lowest=0`) | `56,623,104` | `float32` | `4 × 56,623,104` | `226,492,416` (`216.00 MiB`) |
| **`B[l]`** (LoRA-`B` / `theta` / `rep` / `raw`, full) | `(2304, 8)`, `(768, 8)`, `(768, 8)` | `18,432 + 6,144 + 6,144 = 30,720` | `12` (`lowest=0`) | `368,640` | `float32` | `4 × 368,640` | `1,474,560` (`1.41 MiB`) |
| **`B[l]`** (LoRA-`B` / `rep` / `raw`, top-2) | `(2304, 8)`, `(768, 8)`, `(768, 8)` | `30,720` | `2` (`lowest=10`) | `61,440` | `float32` | `4 × 61,440` | `245,760` (`0.23 MiB`) |
| **`A[l]`** (frozen LoRA-`A`, all layers) | `(8, 768)`, `(8, 768)`, `(8, 3072)` | `6,144 + 6,144 + 24,576 = 36,864` | `12` | `442,368` | `float32` | `4 × 442,368` | `1,769,472` (`1.69 MiB`) |

### Measured `ArrayRecord` Payload Sizes (Flower `1.45.0`)
Each `numpy` array inside `ArrayRecord(numpy_ndarrays=...)` is stored with a `128`-byte `.npy` header (`sum(len(v.data))` measured directly):
- `W` (`36` arrays, `12` layers): **`226,497,024` bytes** (`+4,608` B header overhead).
- `B` full (`36` arrays, `12` layers): **`1,479,168` bytes** (`+4,608` B header overhead).
- `B` top-2 (`6` arrays, `2` layers): **`493,056` bytes** for `rep + raw` (`2 × 246,528` B; `+768` B header overhead per list).
- `A` (`36` arrays, `12` layers): **`1,774,080` bytes** (`+4,608` B header overhead).
- *Note on full gRPC/protobuf wire framing:* Exact gRPC packet overhead on top of `RecordDict` (`ConfigRecord`s + Flower `Message` metadata) was **not** measured on the wire (`unknown` exact framing bytes).

---

## 4. Direction-by-Direction Message Breakdown

### A. `hello` (Client Discovery, Once at Run Start — `flower_apps.py:206-209, 253-258`)
- **Server → Client (`MessageType.QUERY`):** `ConfigRecord({"x": 1})`.
- **Client → Server:** `ConfigRecord({"cid": pid})` (integer partition ID `0..4`).

### B. `client_sketch` (FFA-LoRA Initialization, Once at Run Start — `core.py:172-189, 262-274`, `flower_apps.py:222-227, 270-294`)
- **Server → Client (`MessageType.TRAIN`):**
  - `cfg`: `ConfigRecord` of `RunConfig.to_flat()` (`world, arm, seed, T, lr0, decay, eval_every, eta_s, beta, profile, device, fail`).
  - `job`: `ConfigRecord({"task": "sketch", "k": k, "lowest": 0})` (`lowest` is hardcoded to `0` in `sketch_instructions()`).
  - `idx`: `ArrayRecord` containing `1` `int64` array of shape `(N_SKETCH,)` (`8` elements = `64` raw bytes in `full`; `2` elements = `16` raw bytes in `tiny`/`demo`).
- **Client → Server:**
  - `g`: `ArrayRecord` of `36` `float32` arrays (`W[0..11]` gradients `/ LOSS_SCALE` with `B = 0`). **`226,492,416` raw bytes** (`226,497,024` `ArrayRecord` bytes).
  - `meta`: `ConfigRecord({"k": k, "lowest": 0})`.
  - **Contains:** Full-parameter base-weight **gradients** (not model parameters) evaluated on `N_SKETCH` local training sequences.

### C. `client_fit` (Per Planned Client per Round `t = 0..T-1` — `core.py:192-224, 352-377`, `flower_apps.py:228-237, 300-325`)
- **Server → Client (`MessageType.TRAIN`):**
  - `cfg`: `ConfigRecord` of `RunConfig.to_flat()`.
  - `job`: `ConfigRecord({"task": "fit", "k": k, "t": t, "steps": steps, "lowest": lowest, "lr": lr})`.
  - `theta`: `ArrayRecord` of `36` `float32` arrays (`B[0..11]`). **`1,474,560` raw bytes** (`1,479,168` `ArrayRecord` bytes).
  - `A`: `ArrayRecord` of `36` `float32` arrays (`A[0..11]`). **`1,769,472` raw bytes** (`1,774,080` `ArrayRecord` bytes).
  - **Total downlink tensors per client per round:** **`3,244,032` raw bytes** (`3,253,248` `ArrayRecord` bytes).
- **Client → Server:**
  - `rep`: `ArrayRecord` of `3 * (12 - lowest)` `float32` arrays — FedNova step-normalized LoRA-`B` update `-raw / (lr * steps)`.
  - `raw`: `ArrayRecord` of `3 * (12 - lowest)` `float32` arrays — raw LoRA-`B` delta `B_local - theta`.
  - `meta`: `ConfigRecord({"k": k, "t": t, "steps": steps, "lowest": lowest, "train_s": float})`.
  - **Total uplink tensors per reporting client per round:**
    - Full-depth (`lowest=0`): **`2 × 1,474,560 = 2,949,120` raw bytes** (`2,958,336` `ArrayRecord` bytes).
    - Top-2 (`lowest=10`): **`2 × 245,760 = 491,520` raw bytes** (`493,056` `ArrayRecord` bytes).
  - **Contains:** Multi-step LoRA-`B` **parameter deltas** (not raw base gradients) + scalar execution metadata (`k, t, steps, lowest, train_s`).

*(Note: `_Roster` in `flower_apps.py:129-136` also sends lightweight `MessageType.QUERY` `{"q": {"x": 1}}` liveness probes to `silent` clients; no tensors are sent.)*

---

## 5. Side-by-Side Comparison: `client_sketch` vs. `client_fit`

| Dimension | `client_sketch` | `client_fit` (`lowest=0`, full depth) | `client_fit` (`lowest=10`, top-2) |
|---|---|---|---|
| **Frequency** | Once per run (init) | Up to `T` rounds per client (`T=40` full) | Up to `T` rounds per client |
| **Payload semantics** | Base-weight **gradients** (`∂L/∂W` at `B=0`) | Multi-step LoRA-`B` **parameter deltas** (`rep` + `raw`) | Multi-step LoRA-`B` **deltas**, layers `10..11` only |
| **Sample batch size** | `N_SKETCH = 8` (`2` in `tiny`/`demo`) | `steps × BATCH` (`tau_k × 8` in `full`) | `steps × BATCH` (`2..4 × 8` in `full`) |
| **Layers covered** | All `12` (`lowest=0` hardcoded) | All `12` (`0..11`) | Top `2` (`10..11`) |
| **Uplink elements** | `56,623,104` | `737,280` (`368,640` × 2) | `122,880` (`61,440` × 2) |
| **Uplink raw bytes** | `226,492,416` (`216.00 MiB`) | `2,949,120` (`2.81 MiB`) | `491,520` (`0.47 MiB`) |
| **Uplink `ArrayRecord` bytes** | `226,497,024` | `2,958,336` | `493,056` |
| **Downlink raw bytes** | `64` (`idx`, `full`) / `16` (`tiny`) | `3,244,032` (`theta` + `A`) | `3,244,032` (`theta` + `A`) |
| **Metadata transmitted** | `k, lowest` | `k, t, steps, lowest, train_s` | `k, t, steps, lowest, train_s` |

---

## 6. Privacy-Relevant Observations

1. **`client_sketch` is the single highest-dimensional leakage surface:** It exposes **56.6M full-rank gradient coordinates** (`c_attn`, `attn.c_proj`, `mlp.c_proj` across all 12 layers) computed on a tiny, single-pass batch (`N_SKETCH = 8` in `full`, `2` in `tiny`/`demo`) with `B = 0`. Unlike `02_math/13` (which analyzed LoRA-`B` and `z_k` in `COVER+DC`), `client_sketch` sends **base-weight `W` gradients**, which are `153.6×` larger than a full LoRA-`B` tensor set and are known in gradient-inversion literature to carry far stronger token/embedding-subspace signal than low-rank `B` updates.
2. **Redundant `rep` + `raw` transmission in `client_fit`:** Because `rep = -raw / (lr * steps)` (`fedlora.py:218`), `client_fit` doubles actual uplink traffic (`2.95 MB` vs `1.47 MB` logged in `up_bytes`) without adding information (the server could derive `raw = -lr * steps * rep`, though `core.py` sends both so `FedAvg-n` and `COVER` use identical transport payloads).
3. **`down_bytes` / `up_bytes` logging vs. wire reality:** `events.py` `up_bytes` (`1.47 MB`) reflects `rep` only, and `down_bytes` (`1.47 MB`) reflects `theta` only (omitting `A`, which is static after `finish_sketch` but re-sent every round in `flower_apps.py:305`).
4. **No SecAgg wrapper in `cover_fl`:** In `flower_apps.py`, the server receives individual `g`, `rep`, and `raw` per `cid` (required for `clip_reports` and M6 `influence` ledger, as noted in `02_math/13` §4).

---

## 7. Limitations and Unresolved Questions

- **gRPC/protobuf framing overhead:** Exact wire bytes including Flower `Message` protobuf headers and `ConfigRecord` serialization were not captured via packet inspection (`unknown` beyond `ArrayRecord` `.npy` payload sizes).
- **Sketch leakage mitigation:** `fedlora.py:163-171` supports `reach=True` (`--sketch reach`, where weak clients sketch only `LOWEST[k]..11`), but `core.py:270` hardcodes `"lowest": 0` in `sketch_instructions()`. Whether `N_SKETCH` or `client_sketch` noise/clipping should be evaluated in D10 is an open question for Owner C.
