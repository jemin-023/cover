# COVER-SA: the deployed COVER under secure aggregation, and what each server view leaks (D10, 2026-12-13)

Labels: **[proved, Lean]** = `lean/Audit/D10SecureClip.lean` (namespace `Audit.D10SecureClip`), **[derived, Lean pending]**
until that file builds; **[preregistered, passed/failed]**; **[exploratory]**; **[literature]** (README.md, verified-by-fetch
column).

## 1. Problem
COVER as deployed (`COVER-rtr2-r0-clip`) aggregates per layer l the reporters' FedNova reports y_k after clipping each to
κ·median_k ‖y_kl‖ (κ = 2) and, in round 0 only, sets the trust-region reference from Σ_l min_k ‖clip(y_kl)‖². Both are
order statistics of per-client norms: with secure aggregation (SecAgg, the server learns only Σ_k u_k over the round's
reporters R_t) they cannot be computed. Everything else in the server step is a weighted sum with public weights
(π uniform, R_t public) or a function of the aggregate (trust region on the global step). So COVER is one step away from
SecAgg: replace the two order statistics.

## 2. Protocol COVER-SA
Per round and layer, with reporters R (|R| = n):
1. **Count oracle.** For a threshold x broadcast by the server, every reporter submits the bit 1{‖y_k‖ ≤ x} to a secure sum;
   the server learns c(x) = #{k ∈ R : ‖y_k‖ ≤ x}.
2. **Bisection.** For the j-th order statistic (j = (n+1)/2 for odd n; j = n/2 and n/2+1 for even n, averaged as
   numpy's median; j = 1 for the minimum): bracket lo = −1 (c = 0), hi = 1 doubled until c(hi) ≥ j, then N = 60 halvings
   keeping c(lo) < j ≤ c(hi). Estimate m̂ = hi.
3. **Self-clip and sum.** The server broadcasts cap = κ·m̂; each reporter clips its own report y_k·min(1, cap/‖y_k‖) and
   submits π-weighted to the secure sum. The r0 reference uses step 2 on the clipped norms (j = 1).
4. Server step (FedNova scaling, robust trust region, heavy ball) unchanged: it only needs the sum.
5. **Init sketch (range finder).** Instead of the 226 MB per-client base-weight gradient g_k, four secure-sum passes per
   matrix with a public Gaussian Ω (out × s, s = R + 8 = 16): Σπ_k g_kΩ → Q1; Σπ_k g_kᵀQ1 → Q2; Σπ_k g_kQ2 → Q;
   Σπ_k Qᵀg_k → SVD → A = (Q U_b[:, :R])ᵀ (Halko, Martinsson, Tropp 2011 [literature, verified by fetch (ar5iv)]).

## 3. Guarantees
- **SA1 [proved, Lean: `cnt_mono`, `cnt_perm`]** c(x) is monotone in x and invariant under any relabelling of the
  clients; so is the whole bisection transcript (**SA3c, `bis_perm`**). The server cannot attribute a count to a client
  (the same structure as 13's `secagg_no_attribution`).
- **SA2 [proved, Lean: `orderstat_count`]** For 1 ≤ j ≤ n there is a reporter i with (j ≤ c(x) ⇔ ‖y_i‖ ≤ x) for all x: ‖y_i‖ is the
  j-th order statistic, and it is determined by counts alone.
- **SA3 [proved, Lean: `bis_bracket`, `bis_orderstat`]** From c(lo) < j ≤ c(hi), after N passes the upper end m̂ satisfies
  v_j ≤ m̂ ≤ v_j + (hi − lo)/2^N (v_j the j-th order statistic). Lean adds no hypothesis beyond 1 ≤ j ≤ n and the
  starting bracket (the doc's step 2 guarantees both).
- **SA4 [proved, Lean: `clip_lipschitz`, `secure_clip_error`, `median_avg_err`]** The clip y ↦ (min(‖y‖, c)/‖y‖)·y is 1-Lipschitz in c;
  an error w in the median moves every clipped report by ≤ κw; the even-n median (mean of two order statistics with error
  ≤ w each) has error ≤ w. Hypothesis added by Lean: κ ≥ 0. Consequence: with w = (hi − lo)/2^60 the clipped reports, and
  hence the whole COVER trajectory, equal the deployed ones up to floating-point resolution (measured: identical F on all
  small-net seeds, §5).
- **SA5 [proved, Lean: `rf_range`, `rf_power`, `rf_project`]** Each range-finder pass is a π-weighted sum of per-client products, so the
  secure sums equal the passes on the pooled gradient G = Σπ_k g_k exactly. Accuracy of the subspace is NOT a theorem here
  (the Halko bound is loose at width 768, README c1): measured (§5).
- **SA6 [proved, Lean: `sketch_full_size`, `rf_size`, `rf_ratio`]** Per-client init message 56,623,104 → 3,244,032 floats (17.4×
  smaller), and only its sum is seen.
- **SA7 [proved, Lean: `single_reporter`]** A secure sum over one reporter is that reporter's vector: SecAgg protects nothing in
  (round, layer) cells with one reporter. Measured fraction of such cells: §5.

What the server still learns per round and layer: the sum, R_t, and ≈ 2·(60 + a few) anonymous counts (a coarse picture
of where the norms lie, which reveals the median and minimum norms by design). Not protected: a malicious server (it can
send inconsistent models or thresholds; Pasquini et al. 2022, Boenisch et al. 2023 [literature, verified by fetch, abstract
only]); clients that lie about their bits or skip the self-clip (needs a norm proof, RoFL/ACORN [literature, snippet only]);
cross-round differencing with participation patterns (Lam et al. 2021 [literature, verified by fetch, abstract]; 13 P9b),
measured in §5.

## 4. Leakage measurement (what each view reveals)
Two views of the same run: the per-client report (no SecAgg) and the round's aggregate (SecAgg, what COVER-SA exposes).
Attacks: update-alignment membership (shard and batch level), domain inference (per client; single-round attribution from the
sum; cross-round participation differencing on the sums), global-model loss MIA (base-calibrated), init-sketch membership.
Definitions: `d10_smallnet.py` and `code/lm/d10_run.py` docstrings.

## 5. Results
### 5.1 Small net [preregistered, passed] (`prereg_sa_smallnet.md`, frozen `frozen_md5.txt`; seeds 7100-7139; `conf_sa_rules.txt`)
All primary rules H1-H5 PASS (n = 40 seeds):
- H1 COVER-SA reproduces COVER exactly: max |dF| = 0, blow-up flags equal, order statistics recovered with rel. dev 0.
- H2 domain of a client's data from its own report (per-client view): 0.892 (chance 0.2).
- H3 from one round's secure sum (symmetric attribution): 0.264; drop 0.629.
- H4 cross-round participation differencing on the secure sums: 0.944 over 160 (client, seed) pairs -> SecAgg at K = 5 does
  NOT hide which domain a partially-available client holds once rounds are compared.
- H5 batch-level membership, weak clients 3-4: per-client 0.584 vs SecAgg 0.566, paired diff 0.018, one-sided p 2.8e-9.
Descriptive (H6, two-sided): F COVER 1.962 vs FedAvg-n 2.260; shard-level membership and the global-model MIA at chance
(0.49-0.52) in every arm; COVER weak clients' per-client batch MIA 0.573/0.595 vs FedAvg-n 0.524/0.550 (COVER gives them
full-depth one-batch updates); single-reporter (round, layer) cells 0.7 % (COVER) vs 3.4 % (FedAvg-n); differencing
0.944 (COVER-SA) vs 0.806 (FedAvg-n).

### 5.2 GPT-2 (`prereg_sa_gpt2.md`, frozen `frozen_md5_gpt2.txt` 00:28 IST 13 Dec, before the push)
Kernels pandeyysurabhi/iitb-d10-k1 (341-350) and iiitpune/iitb-d10-k2 (351-360), pushed 00:30.
**Interim, k1 only (seeds 341-350, n 10; k2 still QUEUED at 03:20; prereg final = all 20 seeds)**, frozen analysis output
`interim_k1_analysis.txt`, rows `code/results/lm/d10/`. Smoke passed (2 GPUs, 430 s); 30/30 runs finished, ~9.6 min/attack run.
- G1 PASS: COVER-SA - COVER F_pi +0.0004 nats, one-sided 95 % UB +0.0024 (<= 0.02). G2 PASS: order statistics exact (dev 0,
  41,332 count queries per run); range-finder overlap mean 0.988 (min run 0.983).
- G3 PASS per-client domain inference 0.966; G4 PASS single-round SecAgg 0.278 (drop 0.689); G5 PASS cross-round
  differencing 0.923 (39 pairs) -> SecAgg does not hide the domain across rounds.
- G6 PASS weak-client batch MIA per-client -> SecAgg: client 3 0.732 -> 0.696 (p 0.0012), client 4 0.873 -> 0.854 (p 0.031).
- **G7 FAIL**: final-model base-calibrated loss MIA, COVER client 0 0.801 (clients 1-4: 0.617, 0.570, 0.520, 0.528); FedAvg-n
  client 0 0.911. The released global model leaks membership of the largest client; SecAgg cannot change this.
- Descriptive: COVER's weak clients are far more exposed than FedAvg-n's (batch MIA client 4 0.873 vs 0.560; even in the SecAgg
  view 0.854 vs 0.563; pooled TPR@1%FPR SecAgg view 0.220 vs 0.021) because COVER makes them send full-depth 1-step updates
  that dominate rare cells; FedAvg-n leaks more for the big client (client 0 SecAgg batch MIA 0.864 vs COVER 0.535).
  Single-reporter cells 1.3 % (COVER) vs 4.1 % (FedAvg-n). Init-sketch membership is high: per-client view AUC 0.85-1.00, the
  secure-sum (range-finder) view 0.67-0.80 -> the init upload is the most revealing message, and COVER-SA only partly hides it.
Pre-push checks: model-free selftest (order statistics == numpy on 2000 sets, server_round_sa == frozen server_round, rel.
diff 0), CPU tiny world: attack hook neutral (COVER), COVER-SA row == COVER row (xent 3.3545374832754065 both), range
finder on real GPT-2 at seed 100: subspace overlap with the exact top-8 mean 0.983, worst layer 0.913 (G1 risk noted, not
tuned); analysis dry-run on these rows (`checks/dryrun_analysis*.txt`).

### 5.3 Lean
`lean/Audit/D10SecureClip.lean`: 18 theorems built (rc 0) on Kaggle CPU kernel pandeyysurabhi/iitb-d10-lean (v4), standard axioms
only (`lean/axioms_2026-12-13_d10.log`). v1-v3 failed on proof-script/API issues (noncomputable defs; a shadowed name;
`Matrix.transpose_sum` absent; a `rw` pattern), no statement changed. SA1-SA7 are **[proved, Lean]**; subspace accuracy
(SA5) and all leakage numbers are measured, not proved. Not yet in a full `lake build Audit`.
