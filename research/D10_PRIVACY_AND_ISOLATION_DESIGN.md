# D10 — Privacy, Data Loading Trace & Isolation Design

**Owner:** Owner A (primary; Owner C contributes to theory — `PS_TEAM_PLAN.md` §1–2)  
**Base Commit (`main`):** `aa63a48e5893cef1709b5ea74db39fe72c09ee2f` (`aa63a48`)  
**Status:** Read-only trace of dataset loading, Docker/Compose isolation, SecAgg/DP theory, and feasible empirical privacy evaluations.

---

## 1. Trace of Dataset Loading & Actual Data Isolation

### End-to-End Trace (`Dockerfile.*` → `core.prepare` → `FL.make_world` → `fedlora.load_pools`)
1. **Docker image build (`code/fl/docker/Dockerfile.cpu:29-30`, `Dockerfile.cuda:52-53`, `.dockerignore:14-19`):**
   - Both images execute:
     ```dockerfile
     COPY --chown=appuser:appuser code/lm/data/*.npy /workspace/code/lm/data/
     ```
   - This copies **all 10 `.npy` files** (`news`, `wiki`, `dialog`, `legal`, `code` train `614,528` bytes each and test `76,928` bytes each — `~3.5 MB` total) into **every** image (`cover-fl:cpu` and `cover-fl:cuda`).
   - Consequently, in `docker-compose.yml`, `server`, `client0..client4`, and `dashboard` all share `image: cover-fl:cpu` and all contain every client's raw token dataset on disk.
2. **Client and Server Startup (`core.py:130-141, 240`, `flower_apps.py:48, 87-89`):**
   - Every client's `train()` (`flower_apps.py:220`) calls `train_d, _ = core.prepare(cfg)`.
   - `ServerLogic.__init__` (`core.py:240`) calls `self.train, self.test = prepare(cfg)`.
   - `core.prepare(cfg)` calls `profiles.load_pools(cfg.profile)` → `FL.load_pools()` (`fedlora.py:78-80`), which `np.load`s **all 5 domains' train and test `.npy` files**.
   - `core.prepare(cfg)` then calls `FL.make_world(pools, rho, seed)` (`fedlora.py:83-110`), which constructs `train[0..4]` and `test[0..4]` for **all 5 clients** inside **every** process (server and all 5 clients).
   - **What `ServerLogic` actually uses `self.train` and `self.test` for:**
     - `self.train`: used **only** for `len(self.train[k])` in `sketch_instructions()` (`core.py:269`) to sample `N_SKETCH` indices! The server never reads `self.train[k]` token IDs.
     - `self.test`: used in `begin()` (`core.py:297`) and `aggregate_round()` (`core.py:413`) for centralized evaluation `self.fed.evaluate(self.theta, self.test)`.
3. **Wire Protocol (`flower_apps.py:222-237`):**
   - **Sketch phase:** Client `k` computes `core.client_sketch(fed, train_d[k], idx, lowest)` (`core.py:172-189`) — the gradient of `fed.loss(train_k[idx])` w.r.t. base weights `W[lowest..11]` with `B = 0`, divided by `LOSS_SCALE` — and sends `g` (`ArrayRecord`) + `meta` (`k, lowest`).
   - **Fit phase:** Client `k` computes `core.client_fit(fed, train_d[k], payload)` — `steps` of plain SGD on `B[lowest..11]` — and sends `rep` and `raw` (`ArrayRecord` of LoRA-B deltas) + `meta` (`k, t, steps, lowest, train_s`).
   - **Verified property:** Raw token IDs never cross the Flower network.

---

## 2. Existing SecAgg / DP Theoretical Documentation (`02_math/13_privacy_secagg.md`, `lean/Audit/Privacy.lean`)

- **Lean coverage:** 26 theorems in `lean/Audit/Privacy.lean` (`propext`, `Classical.choice`, `Quot.sound` only) + M0 numerics (`swarm/privacy/`).
- **What `02_math/13_privacy_secagg.md` establishes:**
  - Plain `COVER` (`Σ_R π_k y_k / π(R)`) is **directly SecAgg-compatible** (one secure sum; `π(R)` is public metadata).
  - `COVER+DC` is SecAgg-compatible except for the gauge $G$, solvable by moving memory to clients + pooled $\lambda$ or centred memory (note: DC is dropped in M4 `#4`).
  - **Client-level DP is infeasible at $K=5$** (`P6d`): at $\varepsilon=8$ over 40 rounds, noise-to-signal ratio on the GPT-2 B-block sum is $\approx 1060$ per round ($\approx 150$ at $\varepsilon=100$).
  - **Impossibility under SecAgg + client-level DP (`§4`, `P9`):** Per-round lie detection / influence attribution (`M/C/Y` ledger, per-client $\hat{s}^2$) is incompatible with SecAgg (`secagg_no_attribution`) and client-level DP, leaving only norm-bound checks (clipping, DQ cap).
  - **Recommended privacy mode (`02_math/13` §0.5):** SecAgg + optional **record-level DP-SGD** on each device (where COVER's reduced step budget for weak devices lowers weak-client privacy loss by $\approx \sqrt{0.70}$).
- **What is missing (`PS_TEAM_PLAN.md` §1 D10):**
  - No **per-container own-shard isolation** in Docker/Compose (`PS_COVERAGE_REVIEW.md` C3).
  - No **empirical privacy / leakage measurement on GPT-2** (e.g., gradient inversion / token reconstruction from `client_sketch` base gradients `g` or `client_fit` LoRA-B deltas `rep`/`raw`, or membership inference on the shared adapter).

---

## 3. Proposed Own-Shard Mounting Architecture (Compose / Docker)

To satisfy `PS_COVERAGE_REVIEW.md` C3 (*"a judge can open a client container and find the other clients' data"*):

1. **Problem with current setup:** `Dockerfile.cpu` bakes `code/lm/data/*.npy` into `cover-fl:cpu`, and `core.prepare(cfg)` expects all 5 domains in `code/lm/data/` to run `FL.make_world(...)`.
2. **Clean isolation architecture (no modification to frozen `fedlora.py`):**
   - **Build-time image (`Dockerfile.cpu`):** Keep `code/lm/data/*.npy` out of a Compose-isolated image (or mount an empty/client-only `/workspace/code/lm/data` directory in `docker-compose.yml` so the baked `data/` is shadowed or omitted!).
   - **Pre-generated per-client shard files (host-side script):** For a fixed `(profile, world, seed)`, pre-export `client_0_train.npy .. client_4_train.npy` and `test.npy` (server eval only) using `FL.make_world` once on the host.
   - **Compose volume mounts (`docker-compose.yml`):**
     - `clientk` mounts **only** `./shards/client_k_train.npy:/data/train.npy:ro` (it physically cannot see `client_j != k` on disk).
     - `server` mounts **only** `./shards/test.npy:/data/test.npy:ro` + a JSON metadata file `{"n_train": [2000, 800, 600, 400, 200]}` (no training tokens on the server!).
   - **Loader hook:** Either a tiny environment variable in `core.py` (e.g. `COVER_FL_CLIENT_SHARD=/data/train.npy` and `COVER_FL_SERVER_META` / `COVER_FL_TEST_SHARDS`, subject to Jemin's review of `core.py` changes) or a Compose entrypoint wrapper that supplies only client `k`'s array to `client_fit`/`client_sketch`, preserving `test_m1_core.py` bit-for-bit when unset.
   - **Important check:** Verify `docker exec client0 ls /workspace/code/lm/data` (or `/data`) shows **only** client 0's shard!

---

## 4. Empirical Privacy Evaluations (Independent Research)

Owner A can independently investigate and run **read-only / sandboxed empirical evaluations** under `research/d10/` using frozen `fedlora.py` / `core.py` (without modifying `code/fl/` or `code/lm/`):

1. **Gradient / Update Leakage Risk Audit (Theoretical + Empirical on GPT-2 `tiny`/`full`):**
   - **Attack surface 1 — `client_sketch` (`g`, base-weight gradient at `B=0` on `N_SKETCH=8` sequences):** Note `client_sketch` sends the raw gradient w.r.t. frozen `W` (`c_attn`, `c_proj`) across `L=12` layers (`~85M` parameters vs `~1.47M` for LoRA-B!). Prior art (DLG / Tag / LAMP on Transformers) shows token reconstruction is far easier from full-layer `W` gradients of a small batch (`N_SKETCH=8`) than from low-rank `B` updates! Investigating whether `client_sketch` leaks more than `client_fit` (and whether `--sketch reach` or `N_SKETCH` / `B`-only / DP noise mitigates it) is a high-value D10 research question.
   - **Attack surface 2 — `client_fit` (`rep` / `raw`, rank-8 LoRA-B deltas after `tau_k` SGD steps):** Measure cosine similarity / rank-8 projection / DLG-style optimization leakage on a single sequence (`BATCH=1..8`, `steps=1..40`) to test whether multi-step LoRA-B updates resist token inversion compared to 1-step gradients.
   - **Attack surface 3 — Membership Inference (MIA) on the global model `theta`:** Measure train-vs-held-out loss gap (`ce_train[k] - ce_test[k]`) across clients `0..4` under `COVER-clip` vs `FedAvg-n` (especially weak client 4 with `N_TRAIN=200` vs strong client 0 with `N_TRAIN=2000`).
2. **What leaves the device inventory:** Produce a verified byte-level table of every tensor and scalar transmitted in `client_sketch` and `client_fit` for the presentation slide (`PS_COVERAGE_REVIEW.md` C3).

---

## 5. Independent Work vs. External Dependencies

| Task | Status | Can Be Done Independently | External Dependencies | Recommended Next Action |
|---|---|---|---|---|
| Byte-level "What leaves the device" inventory & `client_sketch` vs `client_fit` exposure analysis | Not started | **Yes** (`research/d10/`) | None | Write exact tensor/byte breakdown from `fedlora.py` + `flower_apps.py` |
| Empirical MIA (train vs test loss gap per client) & LoRA-B vs sketch inversion smoke on CPU (`tiny`) | Not started | **Yes** (`research/d10/`, uses existing `core.py` / `fedlora.py` read-only) | Owner C (Jemin) for framing/theory alignment on sketch vs B leakage | Run small CPU MIA + inversion diagnostic script in `research/d10/` |
| Design per-container own-shard Compose mount (`Dockerfile` + `docker-compose.yml` + `COVER_FL_CLIENT_SHARD` spec) | Not started | **Design only** is independent | Jemin's approval for `core.py` shard-loader hook + `Dockerfile.cpu` change | Draft concrete design & verify `ServerLogic` never needs `self.train` contents |
| SecAgg runtime integration in Flower | Not in `cover_fl` | No (`flower_apps.py` is protected) | Jemin (`02_math/13` notes SecAgg is analytical/M0; check if needed for finals) | Clarify with Jemin whether runtime SecAgg is out of scope for 15 Dec finals |
