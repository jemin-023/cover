# Track 3 — Theory and its link to the GPT-2 evidence; Lean and claim bookkeeping (2026-12-03)

Thm 7.1(a)(b), 7.1s, 7.1′, 7.2, T1, T1b and Props 7.3/7.5 were re-derived by hand and with numpy Monte Carlo. **No algebra
error was found.** The problems are in how the theory is linked to the GPT-2 evidence. New or corrected statements are
**[derived, Lean pending]**. Scripts and outputs are in `scripts/theory/` (`d2_rows`, `d2_null_sim`, `t1_check`,
`floor_and_crossover`).

## T-F1 (High). The separability diagnostic D2 cannot tell separable from non-separable heterogeneity.
- **Claim in the docs.** "Separability FAILS on GPT-2 (D2: top-layer offsets predict 83–92 % … within a domain)". It appears in:
  - `TODOS.md:105`;
  - `SUBMISSION.md:488`;
  - `02_math/08:67`;
  - `ROUND1/ROUND1_ABSTRACT.md:48`;
  - `02_math/07:321`.
- **Evidence 1: "within" only finds sibling shards.**
  - `code/lm/separability.py:84`: the "within" scheme holds out one shard and keeps its 3 sibling shards from the same domain in the fit.
  - If the predictor only finds the siblings, then within-err ≈ (4/3)·noise_share.
  - Over all 63 rows of `separability.jsonl`: correlation 0.924, median ratio 1.02, OLS slope 0.87 (`d2_rows.out`).
- **Evidence 2: a null simulation reproduces the GPT-2 numbers.** It uses D2's code verbatim with exact separability (Σ_bt = 0): within err 0.372 at noise share 0.24, and 0.78 at 0.60.
  - GPT-2: X 0.26–0.44, H 0.67–0.82.
  - A strongly correlated model (R² = 0.8, rank 8) gives 0.375, the same.
  - Caveat: the shard variance in the null is a free parameter.
- **Evidence 3: "new" has no power either.** At R² = 0.8, rank 3 or 8, its err is 0.80–0.97, against 1.02 under separability.
- **Correct statement.** Additive separability cannot hold exactly in a deep net. Whether the Remark 7.1b leak is large on GPT-2 is **unmeasured**.
- **Fix.** Reword the five places. CPU/torch check with real power:
  - use the whole top-only history as features;
  - use ≥ 20 pseudo-domains;
  - use the domain mean as the within-domain baseline.

## T-F2 (High for the theory–evidence link). The cited GPT-2 runs use a data-dependent sketch that Thm 7.1s excludes.
- **Evidence.**
  - `02_math/07:94` excludes data-dependent sketches.
  - The default `set_sketch(reach=False)` (`code/lm/fedlora.py:163-186`, `sketch="all"`) has weak clients backpropagate a full-depth base-weight gradient once, and the lower-layer A matrices come from it.
  - LM3, the X headline, used `sketch "all"` (`prereg_lm3.md:13`).
  - The theorem-faithful runs use reach: LM2 M7 −0.142 (10/10) and LM5 −0.151 (20/20, `lm345_analysis.txt:13`).
- **Effect.** The win is similar under the faithful sketch, so it does not weaken the result.
- **Fix.** Cite LM5 as the result aligned with the theory. State that LM1–LM4 have a one-shot lower-layer side channel.

## T-F3 (High for any GPT-2 reading of T1). T1's premises fail on GPT-2.
- **Evidence** (`curvature_X_seed100.jsonl`; `t1_check.out`):
  - Client 0's top eigenvalue at the start is −21.5, so the Hessian is indefinite. Per-client λ_max is 10, 16, 123, 449, so curvature is not common.
  - lr·h_g is 13.8 and 11.1 for the weak clients at the start, against the required < 2.
  - φ_emp is 0.2433 at lr 0.2 and 0.2428 at lr 0.1, but a quadratic φ must change with lr. So φ_emp measures gradient alignment, not saturation.
  - φ_emp is negative for both weak clients mid-run.
  - Heterogeneous-curvature 1-D toy with the measured h_k: the true FedNova fixed point is 0.082, T1's formula gives 0.262 and argmin F_π is 0.397.
- **Fix.** Change `NEXT_STEPS.md:28` ("the step tilt is large on GPT-2") to "T1's premises are violated on GPT-2; the tilt's size there is unknown". Mark T1 "M0 only" wherever it is cited.

## T-F4 (Med). The headline floor is not in Lean, yet 07/08 still say [proved].
- **Lean-checked (algebraic cores):**
  - Props 7.3/7.5 (Yule–Walker taken as hypotheses);
  - Cor 7.1a's Σx² ≥ 1/n;
  - Prop 7.4's borrow-iff;
  - T1's normalisation only (`Misc.t1_fixed_point` assumes the stationarity equation and divides);
  - T1c's ratio step, T2 steps 1–2, and T3's algebra.
- **Not formalised:** 7.1(a)(b), 7.1s, 7.1′, 7.2, the 7.4 risk formula, 7.6, T1's mean recursion and ν·φ̄ factorisation, T1b, T2′, T2a, T4.
- **Still tagged [proved]:**
  - `02_math/07`: lines 63, 90, 139, 165, 202, 228, 300;
  - `02_math/08`: lines 91, 120, 176, 186, 194, 248;
  - `02_math/02:63`;
  - `ROUND1/ROUND1_ABSTRACT.md:11`.
  - README and SUBMISSION are already correct.
- **Faithfulness spot-checks: all OK.** `crossover_half`, `crossover_general`, `hb_variance`, `RHB_form`, `sq_sum_ge`, `a09_jury`, `t1_fixed_point`.
- **"180+ theorems" is accurate** (228 `#print axioms` lines), but none of it is the floor's information-theoretic content.
- **Fix.** Relabel the items above **[derived, Lean pending]**. Formalise what Lean can take:
  - the sign-flip identity ½(‖a−S‖² + ‖a+S‖²) = ‖a‖² + ‖S‖²;
  - T1's factorisation as a finite-law sum;
  - Thm 7.2's Schur-complement minimiser.

## T-F5 (Med). "No server rule can recover a layer a device never trains" is overstated.
- **Evidence against the slogan.**
  - Thm 7.1′: cross-block rules recover a fraction R².
  - Remark 7.1b: trajectory leakage can recover the offset exactly.
  - The T-F2 sketch side channel.
  - The floor is a Bayes risk: FedNova's estimate beats it on 3.4 % of draws (`floor_and_crossover.out`).
- **Strongest true statement, two regimes** [(A) Lean-checked 2026-12-10: `Dec10.two_world_avg`, `two_world_max`, `two_world_floor` (the norm identity and the bounds; "reports unchanged by the flip" is the modelling step); (B) derived, Lean pending (conditional symmetry)].
  - **(A) Two-world bound, any rule, at fixed θ.** Flipping only the Out clients' block-b offsets leaves every report unchanged. So for every rule and every realised S = Σ_Out π_k β_{k,b}: max(err(S), err(−S)) ≥ ½(err(S) + err(−S)) = ‖ĝ − A‖² + ‖S‖² ≥ ‖S‖².
  - **(B) Bayes floor 7.1(a).** It needs β_{Out,b} to be conditionally symmetric given the transcript. That holds for 𝒞_cov rules at fixed θ, or when Σ_bt = 0 together with separability and exogeneity through training.
- **Proposed wording.** "A per-layer server rule cannot estimate what the weak devices' lower layers would contribute. Its error is at least their share of the lower-layer heterogeneity. Cross-layer rules recover at most a fraction R² (Gaussian model). Through training this needs separable heterogeneity, which deep nets satisfy only approximately; the gap is unmeasured on GPT-2."
- **Changes a headline.** Yes, the midway report's `:34` line and the 07 header.

## T-F6 (Med). What the X win does and does not show.
- **Ruled out by existing data:**
  - server-step tuning: FedNova's grid is flat, and at the matched (0.3,0.5) COVER still wins −0.086 and −0.139;
  - step count: top-same vs FedNova +0.001;
  - π: it is the same in both arms.
- **Not ruled out:**
  - (a) the clip and stability: unclipped LM1 COVER is −0.037, p = 0.5, but 9/10 seeds are better;
  - (b) which domains are weak: legal and code may be the most distinct;
  - (c) new information vs simply more lower-layer optimisation.
- **GPU ablations** (preregister; about 0.1 T4-h per run):
  1. A 2×2 data swap.
  2. COVER-lowmask: the server drops weak devices' lower-block reports.
  3. Rotating the domain-to-device assignment.
  4. Dose–response over ρ and over 1 vs 2 weak devices.
  5. The never-run arms `full-same` and `NoWeak`.

## T-F7 (Med). Props 7.3/7.5 on GPT-2 get the sign right; the numbers are not identifiable.
- **Predicted R\*** (from `tau_start.jsonl`, c = 0.7035):
  - X 0.34 (s = 4), 0.68 (s = 2): win;
  - H 1.6 and 3.2: borderline;
  - S1 ≥ 8.8: loss.
  - Observed: X −0.145, H +0.026, S1 +0.024. **The sign matches.**
- **R_HB is not identifiable.** It spans 0.01–130, and 5–11 of 20 directions fall outside the stability region.
- **Fix.** Claim the sign only. Note that the top-only arm ignores Cor 7.1a's renormalisation penalty.

## T-F8 (Low–Med). Audit ledger.
- **B02.** `verify.sh` was fixed in a51ef72 but is still listed open. `audit/numeric_checks_1.py` and `swarm/optim/verify_o5b.py` have no FAIL path.
- **B01 (open).** The `PROOF_PACKAGE` ledgers are still empty.
- **B04 (open).** Dangling references: `07:4`, `07:16`, `08:250`, `08:331`.
- **New: stale header.** `08:5` ("Nothing here has been run on … GPT-2 yet") is stale.
- **New: missing outputs.** `check_tilt2`, `t1` and `t2` have no retained outputs; `t1_check.out` here reproduces T1a exactly.
- **New: PASS below the floor.** `check_07_coverage.txt` [6] prints PASS for MC values below the floor. Add a tolerance.

## T-F9 (Low). Unstated modelling assumptions.
- **Shared Σ.** It generalises to Σ_Out π_k² tr Σ_{k,bb} with the same proof [Lean-checked core (2026-12-09): `Dec09.weighted_offset_variance`, `offset_floor`; independence + mean 0 replaced by the orthogonality facts it implies, E⟨β_j,β_k⟩ = 0 and E⟨X, Σπβ⟩ = 0; tr Σ_{k,bb} = E‖β_{k,b}‖² for mean-zero offsets].
- **Random offsets.** "Random offsets" over 5 fixed domains is a modelling device, so the floor is a Bayes or two-world statement.

## What is solid
- **The floor proofs re-derive.** The μ-oracle reaches 4.003 against a floor of 4.000, and the sign-flip identity holds to 3.6e-15.
- **T1 re-derives.** ν, φ̄ and ω reproduce exactly.
- **The X win** is robust to FedNova's server-step grid and to step count, and holds under the faithful reach sketch (−0.151, 20/20).
- **Labels and Lean.** SUBMISSION and README are labelled correctly, and the spot-checked Lean statements are faithful.
