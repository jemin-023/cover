# D1 stability safeguards: raw research notes (2026-12-11)

Raw notes, not compiled. Part A = what the repo already knows; part B = web literature (searches 2026-12-11).

## A. Repo knowledge (sources: WORKLOG, research/d1/*, code/lm/dc_arms.py, code/lm/fedlora.py)

- COVER aggregation: pi weights, per-layer report clip at kappa*median (kappa 2) (`fedlora.clip_reports`),
  FedNova delta (divide by a_k, multiply by tau_eff), server heavy ball (eta_s 1.0, beta 0.5).
- FedNova amplification: weak clients run 1-3 full-depth steps; strong local runs saturate (lr*h*s = 2-55 on GPT-2), a
  short report amplified ~tau_eff overshoots (LM8 mechanism).
- In-round clip at kappa*median is vacuous with <= 2 reporters (Lean `TrustRegion.clip_two_vacuous`).
- LM8 trust region -tr<c>: |eta buf| <= c*median(last 5 accepted norms). Failure modes found: ratchet (accepted norm
  stored, grows), unprotected round 0, warm-up failures.
- LM9 robust TR -rtr2-r0 (SAFE2 = COVER-rtr2-r0-clip): stored entry = ref if capped (no ratchet, Lean
  `RobustTR.stored_le_bound`); redescending accepted norm max((c rho)^2/|u|, rho); round 0 reference from per-layer
  minimum clipped report norm. Buffer is rescaled with the step (momentum does not carry the excess).
- LM9: SAFE2 0 blow-ups (D1) in 80 runs; P1-X FAIL by one D2 (X 175: F 2.907 vs median 2.8195). Trace: TR binds at
  rounds 27 and 30 (|u| 0.77 and 1.25 vs cap 0.48); weak client 3 CE 1.86 -> 2.67. The TR keeps the DIRECTION, which is
  dominated by the overshooting report.
- Post-hoc: PP2 (polynomial averaging, weights eta_s (s+1)^2) removes the D2 tail (X tail 0.087 -> 0.027). Residual
  instability = last-iterate oscillation, not divergence.
- SAFE2+PP2 prereg (seeds 216-235, X/H/L): PASS, 0 blow-ups / 60, 0 degraded / 60.
- TRC (temporal reference clip, 2026-12-04): Lean L1-L4 (`D1Trc.lean`). Toy prereg FAIL T3 (blow-ups 7 -> 1, not 0).
  GPT-2 smoke: plain-iterate gain -0.007 (5/5), none after PP2 (+0.005). Binds in >= 3-reporter rounds (acts as
  general extra clip), not where designed. Verdict: not worth GPU.
- SCALE2 TinyLlama-1.1B: SAFE2 diverged on 1/6 seeds (seed 210, F 3.692 vs ~2.10, above base 2.340); FedAvg-n
  diverged on seed 214 (6.93). Open question: different TR / smaller lr0 on TinyLlama. SCALE3 (271-280) running.
- Toy model `research/d1/toy_trc.py` reproduces GPT-2 blow-up pattern (COVER-clip 30/200 blow-ups at eta .12; rtr 0
  at .12, 7/1000 at confirm). Blow-ups remain at eta .16 (rtr+trc 5).
- Failure-regime workstream: J01: clip envelope n k^2/(k^2+n-1) only holds for equal report norms.
- FedAvg-n flagged D1 on X 17/20, L 15/19 (naive baseline is unstable).
- Momentum: rtr scales buf by f, but heavy ball with beta 0.5 means a bad direction persists ~2 rounds at half weight.
- No loss-based acceptance test exists (the server has no validation data in the PS; clients do report test CE in
  sim). No NaN rollback beyond `np.isfinite(ce)` check in fedlora.py (line ~334, crash detection only).

## B. Literature

1. Andrew, Thakkar, McMahan, Ramaswamy, "DP learning with adaptive clipping" (NeurIPS 2021, arXiv 1905.03871): clip
   norm tracks a target quantile of update norms online (geometric update C <- C exp(-eta_C (b - gamma))); median
   clipping works across tasks without tuning. Relevant: COVER's clip already uses an in-round median; a cross-round
   quantile tracker is the TRC idea (already tried).
2. Allouah et al., "Adaptive Robust Clipping (ARC)" (ICLR 2025, arXiv 2405.14432): clip the k largest inputs to the
   (k+1)-th largest norm; keeps robustness of robust aggregators, needs no prior on honest norms. Relevant: an
   order-statistic clip that is not vacuous with 2 reporters (with k = 1 the larger of two is clipped to the smaller).
3. Karimireddy, He, Jaggi, "Learning from History for Byzantine Robust Optimization" (ICML 2021, arXiv 2012.10333):
   centered clipping around the previous aggregate (or momentum): v <- v + mean(clip(x_i - v, tau)). Robust aggregators
   can fail even without attackers; worker momentum reduces variance and helps. Centered clipping interpolates mean
   (large tau) and geometric median (small tau) (Gorbunov et al., arXiv 2106.11257).
4. Ozfatura et al., "Byzantines can also learn from history" (arXiv 2208.09894): centered clipping can be evaded by a
   momentum-aware attack (adversarial, less relevant for benign instability).
5. RFA (Pillutla et al.): geometric median of updates (Weiszfeld); robust to outliers, costs a few passes.
6. FedExP (Jhunjhunwala, Wang, Joshi, ICLR 2023, arXiv 2301.09604): server step eta_g = max(1, sum ||Delta_i||^2 /
   (2 M (||mean Delta||^2 + eps))). Adaptive server lr from the dispersion of client updates; eps interpolates to
   FedAvg. Insight: the ratio of the mean-of-squares to square-of-mean measures client agreement. When clients
   disagree, FedExP extrapolates (larger step) - the opposite of what a stability safeguard wants for the overshoot
   case, but the AGREEMENT statistic itself is a usable signal.
7. "Painless FL: line search + extrapolation" (arXiv 2408.17145): server Armijo-type line search on pseudo-gradient.
8. FedProx (Li et al. 2020): proximal term mu/2 ||w - w_t||^2 limits local drift; client-side change (not available
   to COVER weak clients' 1-3 steps; acts on strong clients' saturated runs).
9. SCAFFOLD (Karimireddy et al. 2020): control variates; needs clipping in practice (2024 study: SCAFFOLD/FedDyn more
   failure-prone on heterogeneous data, gradient clipping important).
10. FedNova (Wang et al. 2020): rate needs Kmax/Kmin = O(M); normalising by step count over-weights clients with small
    smoothness constant (critique); FedShuffle (arXiv 2204.13169) keeps objective weights, different normalisation.
    Directly relevant: COVER's amplification tau_eff/a_k of weak clients' short runs IS the overshoot channel.
11. FedAvgM: sensitive to server lr and momentum; fails to converge at some settings (HVAC study, arXiv 2405.00389).
12. SPAM (Huang et al., ICLR 2025, arXiv 2501.06842): spikes accumulate in momentum; periodic momentum reset + spike-
    aware clipping (clip coordinates with g^2 > theta * v). Stable-SPAM adds adaptive thresholds and normalisation.
    Relevant: COVER's heavy ball carries a spiked direction for ~1/(1-beta) rounds; rtr rescales the buffer but does
    not reset it.
13. LLM spike handling (PaLM arXiv 2204.02311; K2-V2 arXiv 2512.06201; LING arXiv 2503.05139): detect spikes with a
    rolling-median z-score; skip the update / roll back to a checkpoint and skip batches; narrow vs wide spikes.
    Relevant: server-side "skip/rollback" analog = reject a round's update when a client-reported loss signal spikes.
14. SlowFed / CARE-FL (arXiv 2611.06169): accept a trial global update only if the server-side validation drop is below
    a threshold, else fall back to a conservative scaled update. COVER has no server data; client-side validation
    (SLVR arXiv 2502.08055) is the alternative (clients evaluate the candidate before it is committed).
15. Federated LoRA instability: SFed-LoRA (arXiv 2603.08058): scaling alpha/r unstable under aggregation; derives
    alpha sqrt(N/r). raFLoRA (arXiv 2602.13486): rank collapse with heterogeneous ranks; per-rank-partition weights.
    FedSA-LoRA (ICLR 2025): A learns general, B client-specific knowledge. DP federated LoRA over wireless (arXiv
    2411.07806): with large lr the change in BA amplifies noise -> instability. FedHL (arXiv 2505.18494): unbiased
    heterogeneous-rank aggregation. ILoRA (arXiv 2511.16069): QR concatenation.
    COVER trains only B (A frozen), so the product non-commutativity issue does not arise; rank heterogeneity is D4.
16. SecureAFL (arXiv 2604.03862): coordinate-wise median + norm clip at G bounding each client's influence.
17. Stale-client dampening (FedLesScan arXiv 2211.05739), temporal weight decay; reuse of last update (2605.18020).
18. Clipped heavy-ball analysis (arXiv 2609.12119): almost-sure convergence of clipped noisy heavy ball; generic.

## C. Gaps noted while reading
- No paper combines a server trust region with direction control (only norm control) under partial participation.
- Leave-one-out / influence-bounded aggregation (cap each report's share of the AGGREGATE, not its own norm) appears
  only implicitly in robust-aggregation work (ARC, centered clipping).
- Momentum reset on a capped round (SPAM idea) has no FL counterpart in the results found.

## D. Added after compile
19. FedHyper (Wang, Wang, Li, ICLR 2024, arXiv 2310.03156): hypergradient learning-rate scheduler for FL; the global
    scheduler changes the server lr by the inner product of the last two pseudo-gradients (Baydin et al. 2017
    hypergradient descent). Two-sided (raises and lowers lr). Closest prior art for a server-side step controller
    driven by consecutive-update inner products; a decrease-only, bounded "bounce" version is a stability safeguard.
