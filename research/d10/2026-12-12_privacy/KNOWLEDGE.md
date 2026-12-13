# D10 privacy: what the repo knows (Step 0, 2026-12-12 23:50)

Sources read: research/d10/{A1_*, A2_*, D10_FINAL_RESEARCH_REPORT.md, privacy_probe.py}, 02_math/13_privacy_secagg.md (+ Lean
`Audit/Privacy.lean`, 26 theorems), code/lm/{fedlora.py, dc_arms.py, fedlora_dc.py, lm13_run.py}, code/results/lm/prereg_lm11/12/13_p2.md,
small-net harness research/d1/2026-12-11_stability/sc_smallnet.py, code/smallnet.py, code/kill/dfc_smallnet.py.

## 1. The deployed protocol and what the server sees per client per round
- Deployed COVER on GPT-2 = arm `COVER-rtr2-r0-clip`, server heavy ball (1.0, 0.5), local lr0 0.2, T = 40, world X
  (client k = domain k: news/wiki/dialog/legal/code, n = 2000/800/600/400/200 blocks of 128 tokens). Reference naive baseline =
  `FedAvg-n` untuned (1.0, 0.0), lr0 0.2 (prereg_lm11).
- Init ("sketch", `Fed.set_sketch`): every client sends the full base-weight gradient at B = 0 on N_SKETCH = 8 of its sequences
  (56,623,104 floats = 226 MB); the server forms G = sum_k pi_k g_k and sets A = top-8 left singular vectors per matrix. This is a
  pi-weighted SUM, so it is already SecAgg-compatible as an operation; the problem is size and that without SecAgg each g_k is
  seen in the clear (A2: update-alignment AUC 1.000, 18.75% exact tokens recovered by a single-sequence inversion).
- Round: client k runs `steps` SGD steps on LoRA-B of layers >= lowest and sends rep y_k = -(B_k - theta)/(lr*steps) (COVER) or
  raw delta (FedAvg-n). Per round per client: 368,640 floats (full depth) or 61,440 (top-2). Metadata: k, t, steps, lowest.
- COVER allocation: weak clients 3, 4 run floor(C_RATIO*s + u) FULL-depth steps (s = 4, 2), i.e. often 0 or 1 step of one
  8-sequence minibatch, across all 12 layers. FedAvg-n: weak clients run s steps on the top-2 layers only; crashed clients dropped.
- Server, COVER-rtr2-r0-clip (dc_arms.server_round, st None):
  (i) per layer, clip each report to 2 x MEDIAN of the reporters' report norms  -> needs per-client norms;
  (ii) pi-uniform mean of clipped reports, FedNova scaling lr*tau_eff;
  (iii) robust trust region on the global step norm (aggregate only -> SecAgg-compatible), with the round-0 reference
       rep_ref = lr tau_eff sqrt(sum_l min_k ||clipped y_kl||^2)  -> needs the per-layer MINIMUM norm (per-client norms).
  So exactly two order statistics per layer (median, minimum) block SecAgg. Everything else is a sum or public metadata.
- `set_sketch` SVD is not reproducible between calls on GPU (fix_sketch docstring): two runs of the same arm/seed differ slightly;
  a change of A pairs only through seeds.

## 2. Existing privacy results (numbers)
- 02_math/13 (Lean `Privacy`, 26 thms): plain COVER aggregation = one secure sum; COVER+DC SecAgg-exact except the gauge (centred
  memory fixes it); client-level DP infeasible at K = 5 (noise/signal ~1060 per round at eps 8); under SecAgg no per-round
  attribution (`secagg_no_attribution`), but participation-pattern regression attributes across rounds (P9b, model statement);
  "COVER's 2 x median clip: median is not a sum; replace by a public C or the RMS of the previous round" (P9d table) - not done.
- A2 (CPU `tiny` profile, T = 6, seeds 100-102, 3 seeds): global loss-MIA AUC 0.48-0.54 for c1..c4; c0 FedAvg-n 0.604 +- 0.014 vs
  COVER-clip 0.514 +- 0.064 (base-normalised). Update alignment on client 4, seed 100: AUC 1.000 both for client_sketch
  (cos 0.717 vs 0.139) and client_fit (0.312 vs 0.125). Single-sequence inversion: sketch 3/16 tokens, B-update 0/16.
- NO leakage measurement on GPT-2 at the real profile (T = 40, BATCH 8, N_SKETCH 8). No SecAgg-view measurement anywhere.

## 3. Open items (verified in code)
1. Shard isolation in Docker (all shards baked into every image): Surabhi's item, not ours.
2. Median clip + r0 min need per-client norms: COVER-rtr2-r0-clip is NOT SecAgg-compatible as deployed (verified in
   dc_arms.server_round lines 396-413).
3. client_sketch: 226 MB per client, most exposed message.
4. No GPT-2 leakage numbers; no measurement of what SecAgg would leave at K = 5 (differencing, 1-reporter cells).
5. Threat-model wording: literature (README a3-a5) shows a malicious server breaks SecAgg (model inconsistency, trap weights) and
   disaggregation across rounds works with participation info. Any claim must be scoped to an honest-but-curious server.

## 4. Tried and failed / not to repeat
- SA-C-DP (client-level DP on COVER+DC) worse than COVER-DP at every eps <= 100 (13 §5); DP at K = 5 is nominal.
- RMS-of-norms clip (13 P9d suggestion) is SecAgg-friendly but not robust: one report of norm N gives RMS >= N/sqrt(5), cap >=
  0.89 N, i.e. no clipping of the outlier the clip exists for. [arithmetic]
- Andrew et al. one-bit adaptive clip: tuned for m ~ 100, lags (geometric update eta_C = 0.2), tracks a quantile across rounds
  rather than the round's median; changes COVER's behaviour.
