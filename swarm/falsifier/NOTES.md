# Falsifier NOTES (resume file)

## Status (2026-11-17)
- venv: swarm/venv OK on py3.14.8: numpy 2.5.5, scipy 1.18.1, sympy 1.14.0, mpmath 1.3.0 (wheels, no compile).
- GOAL_UPDATE.md read: simulator must have pluggable aggregation / step allocation / clip (new methods vs COVER, top-only at equal compute).
- C_RATIO (analytic MACs, what the code actually uses for rho) = 0.70355. (bench measured 0.6999; ckpt 0.521)

## Code facts checked against code/lm/fedlora.py (beyond ALGO_AS_CODED.md)
- Block with no reporters: neither momentum buffer nor theta updated that round (no "coasting" momentum step).
  Irrelevant for GPT-2 constants (client 0: p=1, q=0, s=40 always reports every block), relevant in general M0.
- Server step: delta = -lr*tau_eff*mean_w(y), y = -raw/(lr*a) => delta = tau_eff*mean_w(raw/a): local lr cancels except along path.
- Crash applies in every arm (FedAvg-n drops crashed clients). U shared by arms (paired).
- plain (eta_s=1,beta=0) branch == heavy-ball with beta=0. Equivalent.
- clip: norm over all 3 matrices of block; max(n,1e-30); np.median (even -> mean of middle two).
- Eval: mean of last 4 evals = rounds 25,30,35,40 (T=40); non-finite eval => run returns None (blow-up).

## Todo
1 venv DONE  2 m0_sim.py DONE (selftest 11/11 PASS)  3 explore_round1.py running -> .out/.json, then write .md
4 PROOF_PACKAGE skeleton DONE (NOTATION, ASSUMPTIONS, NOT_PROVED, NOVELTY, verify/verify.sh runs clean)  5 inputs.md DONE

## m0_sim design
- pluggable: Algo(alloc=, clip=, aggregate=) — signatures in m0_sim.py "pluggable pieces"; alloc may return
  phases list [(a,low),...] (step engine only). exact engine: const lr + gauss, ~10x faster.
- mean_fixed_point(w, arm): exact enumeration (default agg, no clip). mean_map_mc: generic for any linear method.

## Running / results so far (exploratory)
- explore_round1.py (bg) -> explore_round1.out ; explore_split.py (bg; phi = equal-compute full/top split, the real U-curve candidate) -> explore_split.out
- (a) COVER mean fixed point != argmin F_pi: availability weight distortion varpi=(.298,.256,.217,.136,.093); excess ~0.09-0.15 vs FedNova 0.55-0.82 (F*~5.2)
- (b) top-only bias ~ tau_low^2; COVER ~7x smaller slope; at tau_low=0 COVER slightly worse (0.019 vs 0.016)
- (c) rho sweep (rho as free param = more compute) is monotone decreasing -> not the U-curve; U-curve must be the split phi.
- explore_round1.md: (a),(b) written; (c)-(e) pending
- (c) written in explore_round1.md. split phi: inverted-U at moderate/high noise, bang-bang optimum; 1-step amplification is the variance cost.
- (d) GPT-2-grid in explore_round1: NO blow-ups at lr0 .02/.05 (mean map stable there) -> launched explore_stab.py (L=4, eta_s up to 14, mean spectral radius vs blow frac) -> explore_stab.out
- (e) pending in explore_round1.out
