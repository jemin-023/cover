# D10 ideas (Step 2, 2026-12-13 00:05). Scores: N = novelty 1-5, W = chance to work 1-5.

Goal: make "only aggregated LoRA-B information leaves the device" TRUE for COVER as deployed (COVER-rtr2-r0-clip), measure on
GPT-2 what each server view leaks, and keep COVER's utility.

## I1. Count-query bisection for COVER's order statistics ("COVER-SA clip")  N 3, W 5
Mechanism: the median (clip cap) and the minimum (rtr r0 reference) of the K reporters' per-layer report norms are found by
bisection on x with secure sums of indicator bits c(x) = #{k : ||y_k|| <= x} (each pass one integer secure sum). The j-th
order statistic v satisfies c(x) >= j <=> v <= x, so the bracket (lo, hi] with c(lo) < j <= c(hi) always contains v and halves
each pass. Clients clip themselves with the broadcast cap, then the usual secure sum. Server learns the sum plus the counts at
the probed thresholds (anonymous, permutation-invariant).
Failure addressed: COVER-rtr2-r0-clip needs per-client norms (KNOWLEDGE 3.2). Prediction: identical utility to COVER up to the
bisection tolerance (|dF| < 1e-6 nats with 40 passes); the server's view becomes the sum. Cost: ~2 x 40 one-integer secure sums
per layer per round (negligible bytes). Risk: leaks coarse norm ranks; needs honest clients for the self-clip (or a norm range
proof, RoFL/ACORN [literature, snippet]). Lean: order-statistic <-> count characterization, bracket invariant, width halving,
clip Lipschitz in the cap, permutation invariance. Keeps deployed behaviour unchanged.

## I2. Secure-summed randomized range finder for the init sketch ("COVER-SA sketch")  N 3, W 4
Mechanism: replace the 226 MB per-client gradient upload by Halko et al. randomized SVD built only from secure sums: shared
Gaussian Omega (out x s, public seed); pass 1 sum pi_k g_k Omega (in x s); power pass sum pi_k g_k^T Q1 (out x s), then
sum pi_k g_k Q2'; last pass sum pi_k Q^T g_k (s x out); server SVDs the small matrix. Every pass is linear in g_k, so the
secure sum equals the pooled computation exactly. s = 16, q = 1: 270,336 floats per layer, 3.24 M total = 13 MB (17.5x less).
Failure: largest exposed message (KNOWLEDGE 3.3). Prediction: A's subspace overlap with the exact top-8 >= 0.9 (mean cos^2 of
principal angles), GPT-2 utility within 0.02 nats of COVER. Risk: approximation changes A (slow spectral decay). Lean: linearity
(sum of sketches = sketch of sum, every pass), size arithmetic. Numeric: subspace overlap on CPU GPT-2.

## I3. Minimum-reporter rule (release a layer's secure sum only if >= m reporters)  N 2, W 3
Mechanism: SecAgg with 1 reporter reveals that client's update. Rule: layers with < m reporters are not updated this round.
Prediction: fraction of 1-reporter (round, layer) cells (from the schedule) is small for COVER (client 0 always reports full
depth, so only layers... in fact every layer has client 0) - measure; cost small. Risk: client 0 is always present, so with
m = 2 the rule drops only rounds where client 0 is alone. Lean: trivial (sum over a singleton). Rank: low novelty, cheap metric.

## I4. Public data-independent clip bound (DP-FedAvg style)  N 1, W 2
Clip every report to a public constant C (or C_t schedule). SecAgg-trivial. Changes COVER's behaviour; C must be tuned; reports
shrink with lr decay while C does not (FedNova reports are lr-normalised, so less so). Expected utility cost unknown, needs a
tuning grid on GPT-2 we cannot afford. Kept as fallback only.

## I5. Lagged one-bit adaptive clip (Andrew et al. 2021)  N 1, W 2
C_{t+1} = C_t exp(-eta_C (b_t - 1/2)), b_t = secure mean of 1{||y_k|| <= C_t}. One bit per client per round; DP-able. At K = 5
b_t takes 6 values, the geometric tracker lags the median, and round 0 has no cap. Changes behaviour; I1 dominates it for an
honest-but-curious server (exact, same cost order). Cite as the DP-compatible variant.

## I6. Random-A init (no data at init, FFA-LoRA default)  N 1, W 2
A = fixed Gaussian; the sketch message disappears. Prediction: utility loss (the project chose gradient-SVD init for speed).
Cheap to test as one more arm if budget allows. Lean: nothing.

## I7. Record-level DP-SGD on weak clients' full-depth steps  N 2, W 1
Weak clients under COVER send 1-batch full-depth updates (most invertible). Per-example clip + noise there. Needs per-example
grads (8x cost on the compute-limited device) and noise at batch 8 destroys the signal. Not pursued.

## I8. Report = path average only for weak clients with >= 2 steps (no 1-step reports)  N 2, W 2
Hold a 1-step report until the client has 2 steps (next round). Changes allocation; utility risk. Not pursued.

## Ranking and choice
1. I1 (exact, guarantee fully Lean-checkable, zero utility cost by construction, makes the deployed COVER SecAgg-compatible).
2. I2 (the surface: 226 MB -> 13 MB, sum only; utility risk must be measured on GPT-2).
Carry forward I1 + I2 as one arm COVER-SA; I3 as a measured metric (fraction of single-reporter cells), not an arm.
Measurement (the main BAR item): attacks on BOTH server views (per-client = no SecAgg, sum = SecAgg) in the same runs, COVER vs
FedAvg-n, n = 20 seeds: (U) shard- and batch-level membership by update alignment, (D) domain inference per client and the
participation-differencing attribution attack on the SecAgg sums, (G) global-model loss MIA calibrated by the base model,
(S) sketch alignment (per-client g_k, SecAgg sum, per-client range-finder message, range-finder sum).
