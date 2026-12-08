# Task A2 (D10) — Empirical Privacy Probe

**Base Commit (`main`):** `aa63a48e5893cef1709b5ea74db39fe72c09ee2f` (`aa63a48`)  
**Script:** `research/d10/privacy_probe.py`  
**Results JSON:** `research/d10/a2_privacy_probe_results.json`  
**Plots:** `research/d10/a2_mia_roc_auc.png`, `research/d10/a2_update_alignment.png`

> **Scope disclaimer:** This is a controlled, CPU-based empirical probe on the `tiny` profile (`SEQ_CUT=32`, `T=6`, `BATCH=2`). It is **not** a formal privacy guarantee or proof, and zero existing project source files were modified.

---

## 1. Executive Summary

1. **Global-model Membership Inference (Experiment A) is near chance for `c1..c4`, with weak signal on `c0` under `FedAvg-n`:** Across `3` seeds (`100–102`), base-normalized MIA ROC-AUC is `0.481–0.535` on `c1..c4` for both `COVER-clip` and `FedAvg-n`. On the data-rich client `c0` (`news`), `FedAvg-n` exhibits `AUC_norm = 0.604 ± 0.014` (`0.604 ± 0.016` raw), whereas `COVER-clip` drops to `0.514 ± 0.064`. Positive train–test loss gaps (e.g., `c4`: `+0.12` nats) did not translate into above-chance MIA (`AUC_norm = 0.483–0.487`).
2. **White-box update-level alignment (Experiment B1) cleanly separates batch members from non-members for both paths:** When an honest-but-curious server tests candidate sequences against transmitted updates, **both** `client_sketch` (`N=2`, `W` gradients) and `client_fit` (`N_unique=4`, `LoRA-B` deltas) achieve `AUC = 1.000` (`TPR@10%FPR = 1.000`). However, `client_sketch` has a `3.1×` larger cosine separation (`0.7167` vs. `0.1393`) than `client_fit` (`0.3117` vs. `0.1249`).
3. **Controlled single-sequence embedding inversion (Experiment B2) shows rank-8 bottleneck vs. full-rank exposure:** Matching `layer-0 c_attn` gradients on `1` `16`-token sequence (`120` Adam steps, known next-token labels) yielded **`18.75%` (`3/16`) exact token recovery** from `client_sketch` (`W[0][0]`, `1.77M` params, cosine `0.673`), versus **`0.0%` (`0/16`) exact token recovery** from `client_fit` (`B[0][0]`, `18,432` params) despite reaching higher gradient cosine (`0.860`) due to the rank-8 `A` projection nullspace.

---

## 2. Experimental Setup & Reproduction

- **Hardware / Runtime:** CPU (`torch.set_num_threads(2)`), `.venv-lm` (`Python 3.12`, `PyTorch 2.14.1`, `transformers 5.20.2`, `peft 0.21.2`).
- **Experiment A:** `RunConfig(world="X", arm=arm, seed=seed, T=6, eval_every=2, lr0=0.2, decay=20.0, profile="tiny", device="cpu")` for `arm ∈ {"COVER-clip", "FedAvg-n"}`, `seed ∈ {100, 101, 102}`. Per client `k ∈ {0..4}`, evaluated up to `200` member sequences from `train[k]` and `200` held-out domain test sequences from `FL.load_pools()[dom][1][:, :32]`.
- **Experiment B1:** `world="X", arm="COVER-clip", seed=100, profile="tiny"`, target client `k=4` (`code`, `lowest=0`). Compared `client_sketch` (`N_SKETCH=2`) and round-0 `client_fit` (`steps=2, BATCH=2, N_unique=4`) against `40` held-out `code_test` sequences.
- **Experiment B2:** `1` sequence (`legal_test.npy[:1, :16]`), `layer-0 c_attn` (`W[0][0]` `(768, 2304)` vs. `B[0][0]` `(2304, 8)`), `120` Adam steps (`lr=0.1`) under `SDPBackend.MATH` (required on CPU because fused SDPA lacks double-backward, matching `HANDOFF.md`), followed by cosine nearest-neighbor projection onto GPT-2 `wte`.
- **Reproduce:**
  ```powershell
  cd d:\iitb_perceptron
  .\.venv-lm\Scripts\python.exe research\d10\privacy_probe.py
  ```
  *(Experiment A took ~55 min on CPU in `task-1650`; B1 + B2 took `264.2 s` in `task-1661` using `--exp-a-log`.)*

---

## 3. Threat Model & Attacker Assumptions

- **Experiment A (Global-Model MIA):** Black-box / loss-query access to the final trained adapter `srv.theta` (and public base GPT-2 `theta_0 = 0` for reference-normalized MIA), plus knowledge of domain-matched candidate sequences. No access to per-round client updates.
- **Experiment B1 (Update-Level Alignment):** Honest-but-curious server (white-box) with `theta_t`, `A`, `W`, individual client `client_sketch` (`g`) or `client_fit` (`raw`/`rep`) payloads (no SecAgg in `flower_apps.py`), and candidate sequences to test for batch membership.
- **Experiment B2 (Controlled Inversion):** White-box server inverting `layer-0 c_attn` on `N=1` sequence with known `target_ids[:, 1:]` (a best-case diagnostic isolating embedding-space invertibility from multi-sequence mixing and label recovery).

---

## 4. Experiment A — Membership Inference Results

Summary across `3` seeds (`100, 101, 102`), mean ± std (`research/d10/a2_privacy_probe_results.json`):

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

**Observations:**
- Negative generalization gaps on `c3` (`legal`) and `c2` (`dialog`) reflect finite-sample split difficulty rather than anti-memorization (and `AUC_norm` sits at `~0.48–0.52`).
- Even where `gen_gap` is positive (`c4` `code`: `+0.12`), `AUC_norm` is `0.483–0.487` (chance).
- Only `c0` (`news`) under `FedAvg-n` shows consistent above-chance MIA (`0.604 ± 0.014`), consistent with `FedAvg-n` assigning `50%` aggregation weight (`N_FRAC[0] = 0.5`) to `c0` vs. `20%` under `COVER-clip`.

---

## 5. Experiment B1 & C — Update Exposure Comparison

### Experiment B1 Results (Client 4, `code`, `seed=100`)
- **`client_sketch` (`N=2`, `56,623,104` elements):** Member cosine = **`0.7167`** (`[0.7906, 0.6428]`) vs. Non-member cosine = **`0.1393 ± 0.0683`** (`n=40`) → **`AUC = 1.000`**, `TPR@10%FPR = 1.000`.
- **`client_fit` (`steps=2, BATCH=2, N_unique=4`, `368,640` `raw` elements):** Member cosine = **`0.3117`** (`[0.3336, 0.3111, 0.3408, 0.2614]`) vs. Non-member cosine = **`0.1249 ± 0.0633`** (`n=40`) → **`AUC = 1.000`**, `TPR@10%FPR = 1.000`.

![Update Alignment](a2_update_alignment.png)

### Experiment C — Side-by-Side Comparison Table

| Dimension | `client_sketch` | `client_fit` |
|---|---|---|
| **Transmitted tensor type** | Base-weight gradients `∂L/∂W` (`B=0`) | Multi-step LoRA-`B` deltas `raw` and `rep` (`rep = -raw / (lr·steps)`) |
| **Tensor dimensions** | `36` arrays across `12` layers (`(768,2304)`, `(768,768)`, `(3072,768)`) | `36` arrays (full) or `6` arrays (top-2) per list: `(2304,8)`, `(768,8)`, `(768,8)` |
| **Number of transmitted elements** | `56,623,104` (`226.49 MB` raw) | `737,280` full (`2.95 MB` raw) or `122,880` top-2 (`0.49 MB` raw), `rep+raw` |
| **Access available to attacker** | Honest-but-curious server sees per-client `g` once at init (`W`, `B=0` known) | Server sees per-client `rep`/`raw` + `k, t, steps, lowest, train_s` each round (`theta_t, A` known) |
| **Membership inference evidence** | Sample-alignment `AUC = 1.000` (`cos 0.717 vs 0.139` on `N=2`) | Global-model MIA `~0.50` (`c1..c4`), `0.604` (`c0` `FedAvg-n`); Sample-alignment `AUC = 1.000` (`cos 0.312 vs 0.125` on `N=4`) |
| **Reconstruction evidence** | `18.75%` (`3/16`) exact token acc (`26.7%` vocab overlap) in controlled `N=1` probe (`cos 0.673`) | `0.0%` (`0/16`) exact token acc (`20.0%` vocab overlap) in controlled `N=1` probe (`cos 0.860`) |
| **Observed limitations** | Probe tested `T=6`, `tiny` (`N_SKETCH=2`), `N=1` inversion with known labels | Multi-step averaging (`steps=40, BATCH=8` in `full`) not tested on GPU; top-2 (`lowest=10`) omits `W[0]`/`B[0]` |

**Attribution of differences:** The lower exposure of `client_fit` is **not** solely due to smaller tensor byte size:
1. **Low-rank projection (`R=8`):** `A` projects `768`-dim embeddings into an `8`-dim subspace, creating a large nullspace where wrong token embeddings still achieve `0.860` gradient cosine (`0%` token recovery).
2. **Batch & multi-step mixing:** `client_sketch` runs `1` forward-backward pass on `N_SKETCH` sequences (`2` in `tiny`, `8` in `full`), whereas `client_fit` averages `steps × BATCH` sequences across multiple SGD updates (and top-2 `lowest=10` skips lower layers `0..9` entirely).
3. **Attacker knowledge:** Sample alignment (`AUC=1.000`) requires the attacker to already hold candidate sequences and have unmasked per-client updates (absent SecAgg).

---

## 6. Limitations, Conclusions, and Dependencies

- **Limitations:** `tiny` profile (`SEQ_CUT=32`, `T=6`, `N_SKETCH=2`); Experiment B2 used `N=1` and known `target_ids[:, 1:]`; `full`-profile (`T=40`, `SEQ=128`, `N_SKETCH=8`) was not run on CPU.
- **Conclusions:**
  1. Global-model MIA risk under `COVER-clip` at `T=6` is near chance (`~0.48–0.54`), lower than `FedAvg-n` on data-rich `c0` (`0.604`).
  2. `client_sketch` is empirically more exposed than `client_fit` on both update-alignment margin (`3.1×`) and controlled token inversion (`18.75%` vs `0%`), motivating `--sketch reach` or sketch-level privacy protection.
  3. Per-client `client_fit` updates still allow candidate-sequence membership alignment (`AUC=1.000` on `N=4`) without SecAgg, matching `02_math/13_privacy_secagg.md`'s recommendation for SecAgg + optional record-level DP-SGD.
- **Dependencies for Owner C (Jemin):** Align on whether `--sketch reach` (`fedlora.py:163`) or sketch-noise/DP mitigation should be documented as a D10 recommendation alongside per-container own-shard Compose mounts.
