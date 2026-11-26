# Direction #1: wall-clock time and asynchrony (2026-11-26), dev only

Doc: `02_math/11_async_wallclock.md`. Lean: `lean/Audit/Async.lean` (21 theorems, clean). Code: `asim.py`, `run.py`,
`check_b1.py`, `analyze.py`. Tables: `out/summary.txt`. Everything here is M0 dev (block 8100+). No small-net run yet.

## Tried → numbers → verdict
- **B1, async fixed point** (Lean core, numeric check `out/check_b1.out`): ω_k ∝ c_k Λ_k φ̄_k. This is T1 with ν = report
  share. Noiseless prediction .02342 vs literal .02273 (π weights) and .00283 vs .00300 (HT). The mean-field step (SA averaging)
  is not formalised.
- **B1a, which tilt appears:** fixed-step jobs (FedBuff default) give report shares .51/.27/.15/.05/.03, and plain async is
  3.9–6.9× worse than sync COVER. COVER's allocation equalises job time, so the shares are ≈ .24–.14 and only the step tilt is left.
- **B2/B3, Horvitz–Thompson + DC:** HT removes the participation tilt, not the step tilt. The noise inflation is
  AM(λ)·AM(1/λ) ≥ 1 (2.8 here). With COVER's allocation DC makes HT unnecessary. With fixed-step jobs DC alone fails
  (1.59×) and DC+HT is best (0.32× in X).
- **C1, version grouping of first-step gradients:** correct, but no effect at normal noise (within 3 %).
- **C2, staleness-aware Kalman gain:** NEGATIVE. The naive gain is provably overconfident, yet it beats the aware one in
  dev (Xh .0120 vs .0158). The existing ageing machinery covers staleness unchanged.
- **A, round deadline:** no single closed form (Lean: breakpoint rule, Lambert-W stationarity, √ law D* = √(cB/A)).
  Running until the deadline needs DC: 0.40× in X at D = 1, against 1.43–3.33× without it.

## Caveat (lead review)
The headline "async COVER+DC 0.32× sync COVER" mixes two effects. In M0 the memory with q = 0 already gives sync 0.50× (X).
The **async-only gain at equal memory** (A-DCq0 vs S-DCq0) is **0.64× in X and 0.69× in H**. q = 0 is optimal in M0
because it has a common Hessian. On the small net q = 0 went stale (world L), so the small-net port must test q = 0.4 too.
The async gain also depends on the jitter model (CV 0.5, communication 0.1).

## Recommendation
Adopt async COVER+DC (COVER allocation, π weights) as a COVER variant, pending the small net. Use HT only with
fixed-step jobs. Drop the staleness-aware gain. Draft prereg: small-net dev seeds 300–309, confirmatory 310–319, worlds
X/H/S1/L, arms sync/async × COVER/COVER+DC, budget = 40 COVER rounds. P1: async DC < sync DC in X and H, ≥ 15/20.
P2: ≤ 1.02× sync COVER in S1 and L. P3: t_hit ≤ 0.8× in X. (Add the q = 0.4 arm before freezing.)

## Small-net test (2026-11-27, preregistered) — FAIL
`code/kill/async_smallnet.py`, prereg `code/results/async/prereg_async_sn.md`, result `code/results/async/conf310_rules.txt`
(seeds 310–329). Async COVER+DC (q = 0.4, M = 3) vs sync COVER+DC: X +.030 (2/20 wins), H +.007 (6/20) → P1 FAIL; P2 PASS
(S1 −.003, L +.008 vs sync COVER); P3 FAIL (t_hit 180 > 160). Async COVER ≈ sync COVER everywhere: no wall-clock gain on
the small net (async arms tune to η_s .03; buffer composition variance). Secondary: q = 0 async DC beats sync COVER in X/H
but is stale in L. WORKLOG 2026-11-27.
