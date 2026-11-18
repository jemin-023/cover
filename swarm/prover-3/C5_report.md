# C.5 report — KOMA (Kalman-gain Offset-Memory Aggregation): derivation summary and decisive exact check

Claim files: `C5_statement.md`, `C5_proof.md`, `C5_priorart_flags.md`. Code: `c5_rule.py` (rule, λ* root),
`check_C5_screen.py` (Stage-1 screen) → `C5_screen_*.txt` [`check_C5.py`, `check_C5_T40.py`: stopped, partial]; all collected in
`C5_check_output.txt`.

## 1. From the C.4 data to the rule
C.4 showed: (i) memory for every client and block with the mean over all capable clients (FedVARP/MIFA) removes the
participation tilt; (ii) P&P's EMA on a persistent offset removes variance but its strong-client anchor and untouched
top block keep the tilt. KOMA keeps (i) exactly (Theorem A: tilt-free for ANY metadata-dependent gains/weights, no
estimated input) and chooses the smoothing by an optimality statement (Theorem C: the stationary-MSE-optimal gain
for a local-level offset observed with noise σ²/n is n/(n+λ*), so 1–2-step reports get small gains), plus the
precision-weighted fresh anchor (BLUE given the memories). One hyper-parameter λ (FedVARP = λ = 0 corner, π-weights,
no anchor; verified to 1e-30).

## 2. Validation of the implementation
- FedVARP special case: `rule_c5(λ=0, wmode="pi", anchor=False)` and `rule_mifa(varp=True)` give identical exact
  stationary moments on ADV(3,.3) M0-lin (excess 0.0084607, bias² ≈ 1e-30, ϱ₂ 0.88862 both).
- Theorem A: bias² ≤ 2e-26 (round-off) in every M0-lin KOMA configuration on every instance, including both adversarial
  curvature instances (`C5_screen_*_lin.txt`, bias2 column).
- Theorem D(i): known-offset oracle in the exact engine = closed form (X-like η = .02: 0.0026095847914 vs
  0.0026095847914).

## 3. Referee review of C.4 arrived mid-run → plan changed
`swarm/referee/review_C.4.md` (REJECT) makes exact M0 (drift) the primary model, demands a wide server grid, knob parity
for baselines, and a decision rule fixed beforehand. I stopped the M0-lin T = 40 runs (coarse grid, now secondary; only
λ = 0.5 finished: X .02393, H .02397, S1 .02398, ADV3 .00069, ADV03 .00121 — not used) and the M0-lin-only stationary
runs (`C5_stat_0*.txt`, partial, superseded). I wrote `C5_decision_rule.md` BEFORE any exact-M0 KOMA number existed,
and ran only the Stage-1 screen that fits this round (`check_C5_screen.py`).

## 4. Stage-1 screen (stationary, exact; fixed C.4 server setting for every arm; `C5_check_output.txt`)
Excess (bias² | var). KOMA best is always λ = 32 (the grid edge; the theory says the stationary optimum is λ → ∞).
| instance | model | best KOMA | COVER | top-only | best non-oracle baseline | ratio |
|---|---|---|---|---|---|---|
| X | **M0** | .00583 (.00161 / .00421) | .02896 | .07697 | sFedVARP λ=8 .00816 | **0.714** |
| H | **M0** | .00459 (.00037 / .00422) | .01372 | .02045 | P&P(1,.05) .00663 | **0.692** |
| S1 | **M0** | .00424 (.00002 / .00422) | .00948 | .00471 | COVER-prec λ=32 .00321 | **1.319** |
| ADV3 | **M0** | .00780 (.00682 / .00098) | .01111 | .01523 | sFedVARP λ=8 .00842 | **0.926** |
| ADV03 | **M0** | .00488 (.00002 / .00486) | .02278 | .04039 | sFedVARP λ=8 .00388 | **1.259** |
| X | lin | .00418 (0 / .00418) | .03498 | .08173 | sFedVARP λ=8 .00579 | 0.722 |
| H | lin | .00419 (0 / .00419) | .01461 | .02175 | sFedVARP λ=8 .00580 | 0.722 |
| S1 | lin | .00419 (0 / .00419) | .00894 | .00504 | COVER-prec λ=32 .00388 | 1.078 |
| ADV3 | lin | .00071 (0 / .00071) | .02316 | .03271 | sFedVARP λ=8 .00103 | 0.694 |
| ADV03 | lin | .00511 (0 / .00511) | .02378 | .04060 | sFedVARP λ=8 .00355 | 1.440 |

**Pre-registered decision: Stage-1 FAIL** (exact M0: only 2 of 5 instances ≤ 0.9×, and S1 1.32×, ADV03 1.26× exceed 1.1×).
KOMA does NOT proceed as a method claim.

What the screen does show (descriptive only):
- Theorem A holds exactly in M0-lin: bias² = 0 on every instance, including ADV. Under drift it fails as predicted:
  the ADV3 bias² is .0068, i.e. 87 % of KOMA's excess.
- The memory + noise-dependent-gain family beats COVER (0.20–0.70×) and top-only (0.08–0.90×) in all 5 instances in
  exact M0 at this fixed setting. But that is at the stationary η = .02 (η h s₀ = 0.8), far less drift than the T = 40
  regime the referee flags (η h s ≈ 3–5). It is NOT evidence for T = 40.
- KOMA's distinctive ingredients lose to simpler relatives:
  - The anchor + gauge loses to plain smoothed FedVARP-style memory on ADV03 (.00488 vs .00388).
  - KOMA's precision weights applied to plain COVER beat KOMA on S1, where heterogeneity is small and memory only adds
    staleness variance.
  - The ingredient that carries the gains is "smoothed memory with gain n/(n+λ)", i.e. Theorem C's gain law on a
    FedVARP-style table. That is close to known variance-reduction methods (`C5_priorart_flags.md`).
- Unequal knobs: KOMA had λ up to 32 and sFedVARP only up to 8, which disadvantages the baseline in this table.

## 5. Theorem C numbers (GPT-2 participation law, lower block, COVER allocation)
For λ*(q/σ²) with q/σ² = 0.001, 0.01, 0.1:
| client | λ* | K*(1), K*(2), K*(3), K*(40) |
|---|---|---|
| client 0 (always reports) | 181, 46, 8.3 | at q/σ² = .01: K*(40) = 0.46 |
| client 4 (P(report B) = .38) | 22, 6.5, 1.7 | at q/σ² = .01: K*(1) = .13, K*(2) = .24 |

λ* is per client: rarer reporters get a larger gain. The numerics used one common λ, a simplification.
A server-side estimator would regress the squared innovation (y − Ĉ − d)² on 1/n (slope σ², intercept ≈ V⁻), giving
λ̂ = slope/intercept, biased toward larger gains. It is proposed only; not implemented, no guarantee.

## 6. SCAFFOLD in M0-lin
In M0-lin, SCAFFOLD's server aggregate equals FedVARP. The report is the start-point gradient, so the client
correction −c_k + c shifts it to y − c_k + c, and Σ_R w(y − c_k) + Σπc_k is FedVARP's form. Option-II c_k ← y is
FedVARP's table refresh. The two differ only through local drift (exact M0), which was not run here.

## 7. Not done (review §8 items still open for any memory method)
- T = 40 exact M0 on the 28-point server grid.
- IPW-FedVARP, warm-start memories, CK, CHORUS-with-memory, PW plug-in.
- Heterogeneous-H RE worlds, an h sweep, and an instance where the heterogeneous client is weak.
- Literal-MC spot check of rule_c5. Its only validation is the exact FedVARP special case plus the Theorem A/D(i)
  identities.
