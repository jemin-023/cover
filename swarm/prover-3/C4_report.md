# C.4 report — the decisive P&P experiment (prover-3)

Scripts: `check_C4.py` (stationary) → `C4_check_output.txt`; `check_C4_T40.py <X|H|S1|ADV3|ADV03>` →
`C4_T40_<name>.txt`; `check_C4_T40b.py` (FedVARP/MIFA + probe allocation) → `C4_T40b_<name>.txt`. Engine
`pp_engine.py` (exact; validated against `m0_exact` to 1e-14 for COVER/top-only and transient to 3e-13).

## 1. Arms
COVER; top-only FedNova; PW-top / PW-COVER (oracle t², s²; = CHORUS memoryless at R = 1); COVER-cal / top-cal
(participation-calibrated normalised weights, exact enumeration); MIFA-COVER / MIFA-top (latest report per client and
block, π-mean over capable clients); FedVARP-COVER / FedVARP-top (memory mean + fresh-minus-memory correction);
FedVARP/MIFA + probe allocation (T = 40 only); P&P(ε, γ). Missing: SCAFFOLD (= FedVARP in M0-lin, see `C5_report.md`
§6), CK, CHORUS with memory.

## 2. Stationary (exact), best P&P vs best non-oracle baseline
| instance | model | best baseline (excess) | best P&P (ε,γ) excess | ratio |
|---|---|---|---|---|
| ADV(3,.3) | M0-lin | FedVARP-COVER 0.00846 | (1,.5) 0.01835 | **2.169** |
| ADV(.3,.3) | M0-lin | FedVARP-top 0.0198 | (.05,.05) 0.01918 | 0.969 |
| ADV(3,1) | M0-lin | top-only 0.05106 | (.05,.05) 0.03815 | 0.747 |
| X η=.02 / .05 | M0-lin | FedVARP-COVER .02670 / .05860 | (1,.05) .01512 / .04124 | 0.566 / 0.704 |
| H η=.02 / .05 | M0-lin | COVER .01461 / FedVARP-top | (1,.05) .00699 / .01920 | 0.479 / 0.623 |
| S1 η=.02 / .05 | M0-lin | top-only .00504 / .01338 | (1,.05) .00473 / .01307 | 0.940 / 0.977 |
| ADV(3,.3) | M0 | FedVARP-top | (.05,.05) 0.01213 | **1.193** |
| ADV(.3,.3) | M0 | FedVARP-top | (.05,.05) 0.01793 | 0.861 |
| ADV(3,1) | M0 | top-only 0.03637 | (.05,.05) 0.03397 | 0.934 |
| X | M0 | COVER .02896 / .06632 | (1,.05) | 0.470 / 0.540 |
| H | M0 | COVER .01372 / top-only .02955 | (1,.05) | 0.483 / 0.576 |
| S1 | M0 | top-only .00471 / .01122 | (1,.05) | 0.997 / **1.049** |

Server setting fixed per instance for all arms in the stationary table ((η_s, β) = (1, .9) ADV, (1, .5) RE).
The P&P optimum sits at the grid edge γ = 0.05 in most cases: in M0-lin with common H the offset is constant and
the optimal memory is infinite (stationary optimum degenerate; see C.5 Theorem D).

## 3. T = 40 (exact, M0-lin, every arm tuned on the same 4-point server grid)
| instance | best baseline | best P&P | ratio | FedVARP-probe best ε |
|---|---|---|---|---|
| X | FedVARP-COVER 0.03445 | ε=1, γ=.25: 0.02206 | 0.640 | .75: 0.04280 |
| H | COVER 0.01905 | ε=1, γ=.25: 0.01245 | 0.653 | .75: 0.04285 |
| S1 | top-only 0.00645 | ε=.1, γ=.25: 0.00843 | **1.306** | .75: 0.04285 |
| ADV3 | FedVARP-COVER 0.00090 | ε=1, γ=.5: 0.00739 | **8.17** | .75: 0.00101 |
| ADV03 | FedVARP-COVER 0.00157 | ε=1, γ=.5: 0.00631 | **4.01** | .75: 0.00180 |

Within P&P, ε = 1 (no probe allocation; the COVER allocation) is best on X, H, ADV3, ADV03: **probe allocation buys
nothing at T = 40; only the offset memory helps**, and only where it removes variance (X, H).

## 4. Diagnosis
P&P anchors the lower block on ȳ_S, the mean of the PRESENT strong clients (renormalised), and leaves the top block
on the code's renormalised weights. Both renormalisations keep a participation tilt in the mean fixed point
(bias² 0.0017 X, 0.0004 H, 0.006 ADV3 vs ≈ 0 for FedVARP-COVER). FedVARP-COVER is bias-free (memory for every
client and block, mean over all capable clients) but its memory stores single noisy short-step reports (1–3 steps for
the weak clients), whose noise σ²/a stays in the direction for the whole refresh interval: largest variance of all arms
on X/H/S1 (0.027 stationary at η = .02, 5× top-only on S1). This motivates C.5: FedVARP's all-client gauge
(bias-free) + a noise-dependent smoothing gain (low variance).

## 5. Limitations
- T = 40 server grid has 4 settings; the best (η_s, β) is (0.3, 0.5) for almost every arm, an interior point of a
  coarse grid — rankings could change on a finer grid (affects all arms equally in protocol, not necessarily in effect).
- Unequal tuning budget (P&P 35/12 configurations vs 1 for most baselines) biases the comparison TOWARDS P&P; the
  negative results (S1, ADV) are therefore robust, the X/H wins less so.
- d = 2 instances; τ², σ² are start-point proxies; drift only in the stationary runs.
- Monte-Carlo cross-check of the P&P rule itself was not run (the engine is exact given the rule function; the rule
  function is checked only by its special cases).

## 6a. Referee round 1: REJECT (`swarm/referee/review_C.4.md`); this supersedes §6
Read §2–§4 above only as M0-lin, coarse-grid, unequal-tuning numbers. The referee's points:
- **Wider grid.** COVER drops to X 0.0304, H 0.0089, S1 0.0030. P&P(1, .25) then ties FedVARP-COVER and MIFA-EMA in X
  (≈ 1.00×) and is 0.63× COVER in H (M0-lin).
- **Exact M0 (drift), literal MC.** ADV3: COVER 0.00100, P&P 0.00147, FedVARP-COVER 0.01279. At (0.075, 0.5):
  P&P/COVER is 0.96 in X and 1.33 in H.
- **Attribution.** ε* = 1, so probing contributes nothing; the gain is γ-smoothing, a knob the baselines were not given.
- **S1.** The ε = 0 endpoint is top-only, so the S1 loss is an artefact.

My own stationary output already showed the drift reversal (FedVARP-COVER 0.0195 vs COVER 0.0111 on ADV3, M0) and my
headline ignored it. That was my error.

## 6. Verdict (original, superseded by 6a)
P&P does not dominate: it loses 2.17× (stationary) and 8.2× / 4.0× (T = 40) to FedVARP-COVER on the adversarial
instance and 1.31× to top-only on S1 at T = 40. Claim C.4 as a new method: **REJECTED by its own decisive test.**
