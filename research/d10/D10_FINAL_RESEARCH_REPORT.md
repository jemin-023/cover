# D10 — Consolidated Privacy Research Report (COVER-FedLoRA)

**Owner:** Owner A (Primary) & Owner C (Theory)  
**Base Commit (`main`):** `aa63a48e5893cef1709b5ea74db39fe72c09ee2f` (`aa63a48`)  
**Scope:** Consolidated synthesis of D10 architecture, byte-level communication inventory (A1), empirical CPU privacy probes (A2), and existing SecAgg/DP theory (`02_math/13_privacy_secagg.md`).  

> **Formal guarantee disclaimer:** The empirical results in Sections 5–8 are CPU diagnostic measurements on the `tiny` profile (`T=6`, `SEQ_CUT=32`, `BATCH=2`, `N_SKETCH=2`). They do **not** constitute a formal differential privacy guarantee or cryptographic proof of non-invertibility.

---

## 1. Executive Summary

1. **Network isolation vs. container isolation:** On the Flower wire (`flower_apps.py`), raw token sequences never leave any client; only `client_sketch` base-weight gradients (`W`) and `client_fit` LoRA-`B` deltas (`rep`, `raw`) are transmitted. However, at the **container/process level**, `Dockerfile.cpu` and `Dockerfile.cuda` bake all 10 domain `.npy` files (`~3.5 MB` total) into every image, and `core.prepare(cfg)` calls `FL.make_world(...)` in every client container and on the server.
2. **Asymmetry between `client_sketch` and `client_fit`:** `client_sketch` runs once at initialization and transmits **`56,623,104` float32 elements (`226,492,416` raw bytes / `216.00 MiB`; `226,497,024` `ArrayRecord` bytes)** of full-rank base-weight gradients (`W[0..11]`, `B=0`). By contrast, full-depth `client_fit` transmits `737,280` elements (`2,949,120` raw bytes for `rep + raw`), and top-2 `client_fit` transmits `122,880` elements (`491,520` raw bytes).
3. **Global-model Membership Inference (MIA) vs. Update-level Exposure:**
   - **Global-model MIA (`tiny`, `T=6`, seeds `100–102`):** Near chance (`AUC_norm = 0.481–0.535`) on `c1..c4` for both `COVER-clip` and `FedAvg-n`. Only data-rich `c0` (`news`) under `FedAvg-n` shows consistent above-chance MIA (`AUC_norm = 0.604 ± 0.014`), whereas `COVER-clip` reduces `c0` to `0.514 ± 0.064`.
   - **White-box Update Alignment (`c4`, `seed=100`):** Without SecAgg, an honest-but-curious server testing candidate sequences achieves **`AUC = 1.000`** for both `client_sketch` (`cos 0.7167 vs 0.1393`) and `client_fit` (`cos 0.3117 vs 0.1249`), with `client_sketch` showing a `3.1×` larger cosine margin.
   - **Controlled Single-Sequence Embedding Inversion (`seq_len=16`, `120` Adam steps):** `client_sketch` (`W[0][0]`) yielded **`18.75%` (`3/16`) exact token recovery** (`26.7%` vocab overlap, cosine `0.673`), while `client_fit` (`B[0][0]`) yielded **`0.0%` (`0/16`) exact token recovery** (`20.0%` vocab overlap) despite higher gradient cosine (`0.860`) due to the rank-8 `A` projection nullspace.

---

## 2. System and Communication Architecture

- **Data loading (`fedlora.py:78-110`, `core.py:130-141, 240`, `flower_apps.py:220`):**
  - `Dockerfile.cpu:29-30` and `Dockerfile.cuda:52-53` copy all 5 domains (`news`, `wiki`, `dialog`, `legal`, `code` train `614,528` B each and test `76,928` B each) into `/workspace/code/lm/data/`.
  - Both `ServerLogic.__init__` and every client's `train()` call `core.prepare(cfg)` → `FL.load_pools()` → `FL.make_world(...)`, instantiating `train[0..4]` and `test[0..4]` in memory in every container.
  - `ServerLogic` uses `self.train` solely for `len(self.train[k])` in `sketch_instructions()` (`core.py:269`) and `self.test` for centralized `fed.evaluate(self.theta, self.test)`.
- **Wire transport (`flower_apps.py:206-237, 253-325`):**
  - `hello`: `ConfigRecord({"cid": pid})`.
  - `sketch` (init): server sends `cfg`, `job`, `idx`; client returns `g` (`ArrayRecord` of `36` `float32` `W` gradients) + `meta` (`k, lowest=0`).
  - `fit` (per round): server sends `cfg`, `job`, `theta`, `A`; client returns `rep`, `raw` (`ArrayRecord`s) + `meta` (`k, t, steps, lowest, train_s`).

---

## 3. Byte-Level Communication Inventory (A1)

Measured directly from `FL.Fed(dev='cpu', amp=False, compile_model=False)` (`GPT-2 small 124M`, `R=8`, `L=12`) and `flwr.app.ArrayRecord` (`Flower 1.45.0`):

| Operation & Direction | Tensor / Group | Shapes per Layer (`j=0,1,2`) | Layers | Elements | Raw Bytes (`4 × numel`) | Measured `ArrayRecord` Bytes |
|---|---|---|---|---|---|---|
| `client_sketch` (C→S) | `g` (`∂L/∂W`, `B=0`) | `(768,2304)`, `(768,768)`, `(3072,768)` | `12` (`0..11`) | `56,623,104` | `226,492,416` (`216.00 MiB`) | `226,497,024` |
| `client_fit` (C→S, full) | `rep` + `raw` (`2× B`) | `(2304,8)`, `(768,8)`, `(768,8)` | `12` (`0..11`) | `737,280` (`2×368,640`) | `2,949,120` (`2.81 MiB`) | `2,958,336` (`2×1,479,168`) |
| `client_fit` (C→S, top-2) | `rep` + `raw` (`2× B`) | `(2304,8)`, `(768,8)`, `(768,8)` | `2` (`10..11`) | `122,880` (`2×61,440`) | `491,520` (`0.47 MiB`) | `493,056` (`2×246,528`) |
| `client_fit` (S→C) | `theta` (`B[0..11]`) | `(2304,8)`, `(768,8)`, `(768,8)` | `12` | `368,640` | `1,474,560` (`1.41 MiB`) | `1,479,168` |
| `client_fit` (S→C) | `A` (`A[0..11]`) | `(8,768)`, `(8,768)`, `(8,3072)` | `12` | `442,368` | `1,769,472` (`1.69 MiB`) | `1,774,080` |

*Discrepancies observed vs. `core.py` event logging:* `up_bytes` logs one list (`1,474,560` B full / `245,760` B top-2), whereas the wire carries `rep + raw` (`2×`); `down_bytes` logs `theta` (`1,474,560` B), omitting `A` (`1,769,472` B). Exact gRPC/protobuf packet framing overhead is unmeasured.

---

## 4. Threat Model and Attacker Assumptions

1. **Global-Model MIA (Experiment A):** Black-box loss-query attacker observing the final shared model `srv.theta` (and public base GPT-2 `theta_0=0` for reference-normalized MIA) plus domain-matched candidate sequences. No access to per-round client updates.
2. **Update-Level Alignment (Experiment B1):** Honest-but-curious server with white-box access to `theta_t`, `A`, `W`, unmasked per-client `client_sketch` (`g`) and `client_fit` (`raw`) payloads (no SecAgg in `flower_apps.py`), and candidate sequences to test for batch membership.
3. **Controlled Embedding Inversion (Experiment B2):** Best-case white-box diagnostic on `N=1` `16`-token sequence at `layer-0 c_attn` with known `target_ids[:, 1:]`, isolating embedding-space invertibility from multi-sequence mixing and label recovery.

---

## 5. Membership Inference Experiment and Results (A2 Exp A)

Evaluated `RunConfig(world="X", arm=arm, seed=seed, T=6, eval_every=2, lr0=0.2, decay=20.0, profile="tiny", device="cpu")` across `3` seeds (`100, 101, 102`), comparing `200` member sequences from `train[k]` against `200` held-out domain test sequences (`FL.load_pools()[dom][1][:, :32]`):

| Client (Domain) | Arm | Gen. Gap (`test - train` CE) | Raw-Loss MIA ROC-AUC | Base-Normalized MIA ROC-AUC |
|---|---|---|---|---|
| `c0` (`news`) | `COVER-clip` | `+0.1448 ± 0.1012` | `0.553 ± 0.046` | `0.514 ± 0.064` |
| `c0` (`news`) | `FedAvg-n` | `+0.2478 ± 0.0231` | **`0.604 ± 0.016`** | **`0.604 ± 0.014`** |
| `c1` (`wiki`) | `COVER-clip` | `+0.0184 ± 0.0437` | `0.512 ± 0.019` | `0.535 ± 0.012` |
| `c1` (`wiki`) | `FedAvg-n` | `-0.0164 ± 0.0539` | `0.499 ± 0.025` | `0.523 ± 0.034` |
| `c2` (`dialog`) | `COVER-clip` | `-0.0102 ± 0.0159` | `0.489 ± 0.013` | `0.524 ± 0.015` |
| `c2` (`dialog`) | `FedAvg-n` | `-0.0440 ± 0.0446` | `0.473 ± 0.026` | `0.510 ± 0.015` |
| `c3` (`legal`) | `COVER-clip` | `-0.1099 ± 0.0800` | `0.463 ± 0.038` | `0.517 ± 0.016` |
| `c3` (`legal`) | `FedAvg-n` | `-0.1596 ± 0.1063` | `0.446 ± 0.040` | `0.481 ± 0.017` |
| `c4` (`code`) | `COVER-clip` | `+0.1216 ± 0.0670` | `0.520 ± 0.021` | `0.483 ± 0.022` |
| `c4` (`code`) | `FedAvg-n` | `+0.1230 ± 0.0555` | `0.515 ± 0.014` | `0.487 ± 0.026` |

![MIA ROC-AUC](a2_mia_roc_auc.png)

**Distinction between global-model MIA and update-level attacks:** Global-model MIA at `T=6` is near random (`~0.48–0.54`) for `c1..c4`, and even a positive `gen_gap` on `c4` (`+0.12`) yields chance `AUC_norm` (`0.483–0.487`). Only `c0` under `FedAvg-n` (`N_FRAC[0] = 0.5`) exhibits consistent weak MIA (`0.604`), reflecting `FedAvg-n`'s `50%` weighting of `c0` vs. `COVER-clip`'s `20%`.

---

## 6. Update-Level Sample Alignment Experiment (A2 Exp B1)

On target client `k=4` (`code`, `world=X`, `COVER-clip`, `seed=100`, `lowest=0`), cosine similarity between the transmitted update and single-sequence gradients (`n=40` held-out non-members):
- **`client_sketch` (`N=2`, `D=56,623,104`):** Member cosine **`0.7167`** (`[0.7906, 0.6428]`) vs. non-member **`0.1393 ± 0.0683`** → **`AUC = 1.000`**, `TPR@10%FPR = 1.000`.
- **`client_fit` (`steps=2, BATCH=2, N_unique=4`, `D=368,640` `raw`):** Member cosine **`0.3117`** (`[0.3336, 0.3111, 0.3408, 0.2614]`) vs. non-member **`0.1249 ± 0.0633`** → **`AUC = 1.000`**, `TPR@10%FPR = 1.000`.

![Update Alignment](a2_update_alignment.png)

---

## 7. Controlled Embedding Inversion Experiment (A2 Exp B2)

Single `16`-token sequence (`legal_test.npy[:1, :16]`), `layer-0 c_attn`, `120` Adam steps (`lr=0.1`) under `SDPBackend.MATH`:
- **`client_sketch` (`W[0][0]`, shape `(768, 2304)`, `1,769,472` params):** Reached gradient cosine similarity **`0.673`** (`cos_loss = 0.3266`), yielding **`18.75%` (`3/16`) exact token accuracy** and **`26.7%` vocab set overlap**.
- **`client_fit` (`B[0][0]`, shape `(2304, 8)`, `18,432` params):** Reached higher gradient cosine similarity **`0.860`** (`cos_loss = 0.1402`), yet **`0.0%` (`0/16`) exact token accuracy** and **`20.0%` vocab set overlap**.

---

## 8. Comparative Analysis of `client_sketch` and `client_fit`

| Dimension | `client_sketch` | `client_fit` |
|---|---|---|
| **Transmitted tensor type** | Base-weight gradients `∂L/∂W` (`B=0`) | Multi-step LoRA-`B` deltas `raw` and `rep` |
| **Tensor dimensions** | `36` arrays across `12` layers (`W[0..11]`) | `36` arrays (full) or `6` arrays (top-2) per list |
| **Number of transmitted elements** | `56,623,104` (`226.49 MB` raw) | `737,280` full (`2.95 MB` raw) / `122,880` top-2 (`0.49 MB` raw) |
| **Access available to attacker** | Per-client `g` once at init (`W`, `B=0` known) | Per-client `rep`/`raw` + `k, t, steps, lowest, train_s` per round |
| **Membership inference evidence** | Update alignment `AUC = 1.000` (`cos 0.717 vs 0.139`) | Global MIA `~0.50` (`c1..c4`), `0.604` (`c0` `FedAvg-n`); Update alignment `AUC = 1.000` (`cos 0.312 vs 0.125`) |
| **Reconstruction evidence** | `18.75%` (`3/16`) exact token acc (`cos 0.673`) | `0.0%` (`0/16`) exact token acc (`cos 0.860`) |
| **Observed limitations** | `tiny` (`N_SKETCH=2`), `N=1` known-label inversion | `T=6`, `BATCH=2`; `full` (`steps=40, BATCH=8`) untested on GPU |

**Why they differ:** Lower exposure in `client_fit` stems from (a) the **rank-8 `A` bottleneck** (many wrong token embeddings match `B[0]` gradients with `0.860` cosine while recovering `0%` tokens), (b) **multi-step & batch mixing** (`steps × BATCH` sequences vs. single-step `N_SKETCH`), and (c) **depth restriction** (top-2 `FedAvg-n` never sends `B[0..9]`).

---

## 9. Privacy Implications

1. **Docker/Compose isolation gap:** Baking `code/lm/data/*.npy` into `cover-fl:cpu` and calling `FL.make_world(...)` in every container lets any client container inspect all 5 clients' shards locally (`PS_COVERAGE_REVIEW.md` C3).
2. **`client_sketch` is the primary wire exposure:** Even though it runs only once, sending `56.6M` full-rank `W` gradient coordinates on a small batch (`N_SKETCH=2` or `8`) produces `3.1×` higher member-alignment separation and partial (`18.75%`) single-sequence inversion compared to `0%` for `client_fit`.
3. **Uniform $\pi$ vs. `FedAvg-n`:** By weighting clients equally (`0.2`) rather than by `N_TRAIN` (`0.5` for `c0`), `COVER-clip` also reduced `c0`'s global-model MIA signal (`0.604` → `0.514`).

---

## 10. Relationship to Existing SecAgg/DP Theory (`02_math/13_privacy_secagg.md`)

- **Theory vs. Empirical Alignment:**
  - `02_math/13_privacy_secagg.md` (Lean `Privacy.lean`, 26 theorems on algebraic cores) proves plain `COVER` aggregation is directly SecAgg-compatible, shows client-level DP is infeasible at $K=5$ (`NSR ≈ 1060` at $\varepsilon=8$), and proves per-round attribution (`M/C/Y` ledger) conflicts with SecAgg (`secagg_no_attribution`).
  - **Empirical confirmation:** Experiment B1 confirms *why* SecAgg (or record-level DP-SGD) matters when per-client updates are exposed to an honest-but-curious server (`AUC = 1.000` sample alignment without SecAgg), whereas global-model MIA (Experiment A) is already near chance for `c1..c4`.
  - **Gap in `02_math/13`:** `02_math/13` focused on LoRA-`B` and `COVER+DC` `z_k`, and did not analyze the `56.6M`-parameter `client_sketch` base-weight gradient `g` (`B=0`).

---

## 11. Limitations and Unresolved Questions

- **Small-scale CPU scope:** `tiny` profile (`T=6`, `SEQ_CUT=32`, `BATCH=2`, `N_SKETCH=2`); full-profile (`T=40`, `SEQ=128`, `BATCH=8`, `N_SKETCH=8`) GPU runs were not executed.
- **Controlled B2 assumptions:** Single sequence (`N=1`) with known next-token labels (`target_ids[:, 1:]`) and `layer-0 c_attn` only; multi-sequence blind inversion remains untested.
- **Unresolved architectural questions (awaiting Jemin & Owner C):**
  1. Approval for a minimal `core.py` shard-loader hook (e.g., `COVER_FL_CLIENT_SHARD`) + per-client Compose mounts so `clientk` sees only its own `.npy` shard.
  2. Whether `--sketch reach` (`fedlora.py:163`) or sketch-level DP/clipping should be recommended/documented for `client_sketch`.
  3. Confirmation that runtime SecAgg in `flower_apps.py` remains out of scope for the 15 Dec finals.

---

## 12. Recommendations for Further Work

*(Proposals only — require Jemin / Owner C approval before modifying project architecture or source files):*
1. **Per-container own-shard Compose mounts** (Owner A + Jemin): Mount only `client_k_train.npy` in `clientk` and only `test.npy` + `n_train` metadata in `server`.
2. **Mitigate `client_sketch` exposure** (Owner C + Owner A): Evaluate `--sketch reach` or sketch clipping/Gaussian noise if `sketch` privacy is probed by judges.
3. **Optional `full`-profile (`T=40`) MIA check on GPU** (Owner B / Owner C): Verify whether longer training increases `c0`–`c4` global-model MIA beyond `0.604`.

---

## 13. References to Source Files and Experiment Outputs

- **Investigations & Outputs:**
  - `research/d10/A1_BYTE_LEVEL_COMMUNICATION_INVENTORY.md`
  - `research/d10/A2_EMPIRICAL_PRIVACY_PROBE.md`
  - `research/d10/privacy_probe.py`, `research/d10/a2_privacy_probe_results.json`
  - `research/d10/a2_mia_roc_auc.png`, `research/d10/a2_update_alignment.png`
  - `research/D10_PRIVACY_AND_ISOLATION_DESIGN.md`
- **Repository Code & Theory:**
  - `code/lm/fedlora.py`, `code/fl/cover_fl/core.py`, `code/fl/cover_fl/flower_apps.py`
  - `code/fl/docker/Dockerfile.cpu`, `code/fl/docker/Dockerfile.cuda`, `code/fl/docker/docker-compose.yml`
  - `02_math/13_privacy_secagg.md`, `lean/Audit/Privacy.lean`
