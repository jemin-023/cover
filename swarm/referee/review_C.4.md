# Referee review — C.4 decisive experiment (Probe-and-Predict vs baselines; prover-3) — round 1

Files audited (read-only, 2026-11-18): `swarm/prover-3/pp_engine.py`, `check_C4.py`, `check_C4_T40.py`,
`check_C4_T40b.py`, `C4_check_output.txt`, `C4_T40_*.txt`, `C4_T40b_*.txt`, `instances.py`, `m0_exact.py`, NOTES.md.
Primary sources read:
- MIFA: Gu, Huang, Zhang, Liu, NeurIPS 2021, arXiv 2106.04159, Algorithm 1 and Remark 5.2.
- FedVARP: Jhunjhunwala, Sharma, Nagarkatti, Joshi, UAI 2022, arXiv 2207.14130, Algorithm 2.

Referee scripts (all seeds ≥ 1000) in `swarm/referee/scripts/`:
- `c4_mc.py`: independent literal Monte Carlo of the round map, M0-lin and exact M0. Written from ALGO_AS_CODED, not
  from pp_engine.
- `c4_mc_check.py` → `.out`: engine vs MC.
- `c4_grid.py` → `c4_grid_<inst>.out` and `c4_gridsmall_<inst>.out`: wider server grid plus missing arms. Exact T = 40
  M0-lin via the validated engine.
- `c4_drift.py`, `c4_drift1.py` → `c4_drift_<inst>.out`, `c4_drift1.out`: exact M0 with local drift vs M0-lin.

**The conclusion under audit:**
- P&P wins in the random-effects X/H worlds (≈ 0.5–0.65× the best baseline).
- P&P loses 4–8× to FedVARP-COVER on the adversarial-curvature instances at T = 40.
- P&P loses 1.3× to top-only on S1.

## 1. Engine validity (item 4): PASS (in M0-lin)
**Literal MC vs engine.** T = 40, decaying η_t, (η_s, β) = (0.3, 0.5), 200 000 chains; metric = mean E F at
t = 25, 30, 35, 40.

| instance | arm | MC (M0-lin) | engine | z |
|---|---|---|---|---|
| X | P&P ε = 0.5, γ = 0.25 | 0.02844 ± 0.00007 | 0.02842 | +0.22 |
| X | FedVARP-COVER | 0.03450 ± 0.00007 | 0.03445 | +0.77 |
| X | COVER | 0.04877 ± 0.00012 | 0.04870 | +0.56 |
| ADV3 | P&P ε = 0.5, γ = 0.5 | 0.00799 ± 0.00001 | 0.00800 | −1.31 |
| ADV3 | FedVARP-COVER | 0.000903 | 0.00090 | agrees to the 5 printed digits |

**Code read.**
- `build` evaluates the linear rule on basis vectors.
- E[A⊗A], E[A_xx S A_xTᵀ], Q and E[LVLᵀ] are the right second-moment terms.
- Θ is held constant and noise is independent across clients.
- `transient` is the correct exact recursion.
- The quadratic-in-η claim holds for M0-lin: A and L are affine in η, while G and V do not depend on η. This includes
  the memory rows, which store η-free reports.

**Restriction.** The T = 40 runs are M0-lin only (`quad_ops` needs lin = True). That restriction is decisive; see D2.

## 2. Are the baselines the published methods? (item 1)
**MIFA as published (Alg. 1).**
- The server stores G^i = (w_t − w^i_{t,K})/η_t for every device, initialised to 0.
- The update is w_{t+1} = w_t − η_t·(1/N)Σ_i G^i, over all devices, absent ones included with their latest G^i.
- The analysis assumes all devices respond in round 1 (Remark 5.2). The experiments wait for all devices once to
  initialise the array.

**Engine's MIFA.**
- Memory per (client, group) holds the latest step-normalised report.
- The direction is the π-mean over capable clients; the server step is −η_tτ_eff·dir with heavy ball.
- **Faithful, with three adaptations:**
  - step-normalised reports × τ_eff (FedNova-style; the same for every arm);
  - server momentum (not in the paper; the same for every arm);
  - **zero-initialised memory with no warm-up round**. That is a slight handicap against the published protocol, and it
    is the same for P&P's memory.

**FedVARP as published (Alg. 2).**
- Clients are sampled uniformly without replacement; y_i^(0) = 0.
- The direction is v = (1/N)Σ y_i + (1/|S|)Σ_{i∈S}(Δ_i − y_i); then y_i ← Δ_i for i ∈ S.
- The correction is **unbiased because sampling is uniform**.

**Engine's FedVARP.**
- Same structure, but the correction uses π-weights renormalised over the realised reporters.
- Availability is heterogeneous (p = 1 … 0.5, crash 0–0.3), so this correction is **not** unbiased. The faithful
  generalisation of FedVARP's principle is the IPW correction Σ_{i∈S}(π_i/P(i reports))(Δ_i − y_i).
- In stationarity E[Δ_i − y_i] is only a staleness term, so the effect is second order. It should still be labelled
  "FedVARP-style (renormalised correction)".

**Strawman or oracle?** Neither. No arm uses hidden information (PW is labelled oracle and is excluded from verdicts).

**Block-wise adaptation.** "Capable" sets are the natural adaptation:
- COVER: every client is capable on both groups.
- top-only: only strong clients are capable on the lower group, so FedVARP-top targets the strong-only lower objective
  by design.
- It is not over-strong. But MIFA/FedVARP keep **K × d server memory** (5 adapter copies) against P&P's 2 × d_low. That
  is not a client constraint, but it must be reported (N5).

## 3. Equal compute, memory, communication (item 2): PASS
- `step_sequences(..., 'ts', lam=ε)`: with probability ε the round is a COVER round (⌊ρs_k + u⌋ full-depth steps, cost
  ρs_k full units in expectation). Otherwise it is s_k top steps at ρ each, cost ρs_k. Equal in expectation; the crash
  law applies to both.
- Peak device memory on probe rounds equals COVER's, so P&P needs COVER's full-depth memory capability (more than
  top-only).
- Uplink is ≤ COVER's (top rounds send only top blocks).
- Server memory: see §2.

## 4. Instances (item 5)
**ADV3 / ADV03 are the C.3 construction.** λ = (λ₀, 1, 1, 1, 1), θ_k = (1/λ_k)·𝟙, σ = 0.3, d = 1 + 1; λ₀ = 3 and 0.3.
At T = 40 there are two changes:
- lr0 = 3 × the stationary η, with decay 20;
- (η_s, β) is tuned instead of fixed at (1, 0.9).

The construction was built to fool a start-point τ̂² estimator, and **P&P uses no estimator**. Here it only acts as
"deterministic curvature heterogeneity concentrated in client 0". Client 0 is strong and always present (p = 1, q = 0),
so the instance measures the **strong-client participation tilt**:
- P&P as specified leaves this tilt untouched (code weights on top; renormalised strong mean on lower).
- MIFA, FedVARP and COVER-cal remove it.

The ADV loss therefore says P&P lacks a de-tilting component. It says nothing about probing or prediction. The exact-M0
results (D2) undo even that.

**X/H/S1.**
- The participation law is the code's (p, q, s, π, ρ = 0.703546; P(report) of clients 3 and 4 matches `algo_check.md`).
- τ²_g, σ²_g and μ²_g come from `tau_start.jsonl`. They are start-point proxies (0.8× the random-effects τ², `sketch=all`
  basis; A2.M0 R1.4).
- h = 0.6 is assumed (unidentified, A2.M0 R1.7).
- d = 1 + 1 (block sums).
- **H is common and isotropic.** So the RE worlds have no curvature heterogeneity and no θ-dependent offsets. METHOD_DIRECTION_2
  named the staleness bias of the memory "the decisive criterion", and it is structurally absent from the three worlds
  in which P&P wins.

## 5. Defects (numbered)
**D1. Server grid too coarse; every verdict sits on the grid edge.**
- In `C4_T40_*` every baseline (and almost every P&P configuration) picks (0.3, 0.5). That point is the smallest
  effective step in the grid: η_s/(1−β) = 0.6, against 1, 2 and 1 for the other points.
- Widening the grid (`c4_grid_*.out`, `c4_gridsmall_*.out`; same metric, exact) moves the baselines by more than the
  claimed P&P margins:

| world | COVER: prover grid → (0.15, 0.5) → (0.075, 0.5) | top-only: same three points |
|---|---|---|
| X | 0.0487 → 0.0362 → **0.0304** | 0.1301 → 0.1222 → 0.1185 |
| H | 0.0191 → 0.0122 → **0.0089** | 0.0334 → 0.0297 → 0.0280 |
| S1 | 0.0108 → 0.0055 → **0.0030** | 0.0065 → 0.0039 → **0.0027** |

- The tuned COVER in H (0.0089) is already **below P&P's claimed best (0.01245)**.
- In S1 the COVER/top-only ratio falls from 1.67 to 1.08.
- P&P arms on the wider grid: see the addendum §7.
- The optimum lies at an effective step of about 0.15 (the interior: (0.05, 0.7) is worse again).

**D2. M0-lin is not M0 at these step sizes, and the ADV verdict reverses under exact M0.**
- At t = 0, ηh·s₀ = 0.2·0.6·40 = 4.8 (X/H/S1) and 0.0268·3·40 = 3.2 (ADV3, client 0). Local drift is first-order,
  and A2.M0 R1.5 already labels M0-lin "a model, not an approximation".
- Literal MC with drift (`c4_drift_*.out`; (0.3, 0.5), 10⁵ chains):

| instance | arm | M0-lin | exact M0 |
|---|---|---|---|
| ADV3 | COVER | 0.01173 | **0.00100** |
| ADV3 | top-only | 0.02227 | 0.00395 |
| ADV3 | FedVARP-COVER | 0.00091 | **0.01279** |
| X | COVER | 0.0490 | 0.0345 |
| X | FedVARP-COVER | 0.0345 | 0.0589 |
| H | FedVARP-COVER | 0.0345 | 0.0500 |
| S1 | FedVARP-COVER | 0.0345 | 0.0476 |

- On ADV3, FedVARP-COVER goes from best (13× better than COVER) to 13× worse than COVER.
- prover-3's own stationary output already shows this (`C4_check_output.txt` l.148–161: under drift FedVARP-COVER is
  0.0195 vs COVER 0.0111). The headline used only the M0-lin T = 40 table.
- Mechanism: memory methods weight every client by π, so drift-shrunk reports (M_{k,a} ≠ H_k for the 40-step client)
  enter with full weight. COVER's participation tilt toward client 0 happens to offset that shrinkage on this instance
  (A1.M0 (b): the participation and drift terms of the bias have opposite signs here).
- **"P&P loses 4–8× to FedVARP-COVER" is a property of M0-lin, not of M0.** P&P under drift: addendum §7.

**D3. The X/H "win" contains no probing.**
- The best P&P configuration is **ε = 1** in X, H, ADV3 and ADV03 (`C4_T40_*` VERDICT lines). Every weak round is then
  a COVER round, so P&P = COVER allocation + EMA(γ) memory of the weak clients' lower offsets.
- P&P(ε = 1, γ = 1) equals MIFA-COVER on X to 3 digits (0.03848 vs 0.03845).
- So the whole gain over MIFA-COVER comes from **γ < 1, i.e. smoothing the stale noisy one- and two-step lower reports**.
  That is a variance-reduction knob the baselines were not given.
- Fair comparators are MIFA/FedVARP with the same EMA (`MIFA-EMA.25-*` in `c4_grid_*`) and COVER with
  inverse-variance weights. PW-COVER (oracle) was **dropped from the T = 40 runs**. On the wider grid it is 0.0051 / 0.0198 /
  0.0037 in X / H / S1; it is the best arm in S1.
- The claim "P&P wins in X/H" must be restated as "EMA-smoothed memory on COVER's allocation wins in M0-lin", and tested
  against the EMA baselines.

**D4. Tuning asymmetry and grid-boundary optima.**
- P&P gets 12 (ε, γ) configurations × 4 server points = 48 evaluations. Every baseline gets 4.
- The best P&P γ is the grid minimum (0.25) in X and H.
- The best ε is the grid minimum (0.1) in S1.
- **P&P(ε = 0) is exactly top-only:** memory stays 0, and the lower group is the renormalised strong mean.
  - So "loses 1.3× to top-only on S1" is an artefact of omitting ε = 0. The correct statement is "the optimum is ε → 0:
    probing does not pay in S1".
  - Conversely, "P&P ⊇ top-only, hence never worse" would be optimality by construction (C.3 lesson) and is not a
    result either.

**D5. FedVARP correction not unbiased under heterogeneous availability (§2).** Label it "FedVARP-style". Add the IPW
variant as a check.

**D6. MIFA/FedVARP memory starts at 0 with no warm-up.** MIFA's published protocol waits until every device has
reported once. Effect at t ≥ 25: P(client 4 never reported its lower block by round 5) ≈ 0.62⁵ ≈ 0.09, so it is small
but non-zero. The same initialisation is used for P&P's offsets, so this is a protocol choice to state, not a bias in
P&P's favour.

**D7. Mandatory baselines missing** (METHOD_DIRECTION_2):
- SCAFFOLD-style control variates;
- CHORUS with memory;
- CK cross-block borrowing;
- PW-COVER at T = 40.

**D8. The stationary table (`check_C4.py`) is untuned.** It uses a single (η_s, β) = (1, 0.5) and η ∈ {0.02, 0.05} for
every arm. It is fair as a fixed-hyperparameter comparison but is not evidence of a tuned win.

**D9. Missing regime (§4).** None of the worlds in which P&P wins has client-specific curvature or θ-dependent
offsets, which is where memory goes stale. The only heterogeneous-H instance (ADV) is the one P&P loses, and D2 shows
that loss is model-dependent.

## 6. Verdict on "the C.4 experiment supports the stated conclusions"
**REJECT.**
- The engine is correct (in M0-lin), the compute accounting is equal, and the baselines are reasonable adaptations
  (with a FedVARP caveat).
- But none of the three headline numbers survives the audit:
  - (i) The X/H win is attributable to the γ smoothing knob, not to probing (ε* = 1). It was measured against
    baselines tuned on an edge-of-grid server step at which COVER is 1.6–3.6× above its own optimum. With the grid
    widened, the X win disappears (1.00× vs FedVARP-COVER and MIFA-EMA) and the H win stays (0.63×).
  - (ii) The ADV "4–8× loss to FedVARP-COVER" reverses in exact M0, where FedVARP-COVER is 13× worse than COVER.
  - (iii) The S1 "1.3× loss" is a grid-boundary artefact (ε = 0 ≡ top-only).
- What *does* survive (§7):
  - In H, P&P at ε = 1, i.e. COVER plus EMA smoothing of the weak lower offsets against a fresh strong mean, is 0.63×
    the fairly tuned best baseline in M0-lin. It also beats MIFA with the same EMA.
  - In exact M0 that H win reverses: at the fairly tuned (0.075, 0.5), P&P is 1.33× COVER in H and 0.96× in X.
    At the prover's point it is 1.47× COVER on ADV3 and 1.86× top-only on S1.
  - So nothing survives both a fair grid and the exact model. At most a hypothesis carries into C.5: "**targeted
    smoothing of the noisy weak-client lower reports**" (not probe-and-predict). It must be re-tested under §8.
  - The memory baselines (MIFA/FedVARP) are also not robust: they are the worst arms in exact M0 everywhere tested,
    so "FedVARP-COVER is the baseline to beat" (prover-3 NOTES) is itself an M0-lin artefact.

## 7. Addendum: wider-grid and drift numbers for P&P and the EMA baselines
**(a) Exact M0 with drift.** (η_s, β) = (0.3, 0.5) is the prover's tuned point. Literal MC; 5·10⁴ chains for P&P
(`c4_drift1.out`), 10⁵ for the rest (`c4_drift_*.out`).

| instance | COVER | top-only | FedVARP-COVER | FedVARP-top | MIFA-COVER | P&P (1, .25) | P&P (.5, .25) | P&P (1, .5) | P&P (.1, .25) | P&P best / best baseline |
|---|---|---|---|---|---|---|---|---|---|---|
| X | 0.0345 | 0.1252 | 0.0589 | – | 0.0635 | 0.0269 | **0.0261** | – | – | **0.76** (vs COVER) |
| ADV3 | **0.00100** | 0.00395 | 0.01279 | 0.00663 | – | – | 0.00147 | 0.00328 | – | **1.47** (vs COVER) |
| S1 | 0.0128 | **0.0060** | 0.0476 | – | – | – | – | – | 0.0112 | **1.86** (vs top-only) |

Standard errors are ≤ 0.00026 in every cell.

How this reads:
- Under drift, P&P **beats** FedVARP-COVER on ADV3 by 8.7×, the reverse of the M0-lin headline.
- On ADV3 P&P loses to plain COVER by 1.5×.
- In X it still wins at this single server point (0.76×), and there ε = 0.5 edges ε = 1, so probing has a small role
  under drift.
- Memory baselines (MIFA/FedVARP) are the worst arms under drift in all three instances. Their memory replays
  drift-distorted reports.

**(b) M0-lin, wider server grid** (exact engine). Grid: the prover's 4 points plus (0.15, 0.5), (0.2, 0.5),
(0.45, 0), (0.1, 0.7), (0.1, 0.5), (0.075, 0.5), (0.05, 0.7). Each cell is the arm's best value with its tuned point
in brackets; the P&P and EMA arms only ran on (0.15/0.1/0.075, 0.5).

| world | COVER | top-only | PW-COVER (oracle) | FedVARP-COVER | MIFA-EMA.25-COVER | P&P (1, .25) | P&P / best non-oracle baseline |
|---|---|---|---|---|---|---|---|
| X | 0.0304 (.075) | 0.1185 | 0.0463 | **0.0102** (.075) | **0.0100** (.1) | 0.01025 (.075, edge) | **≈ 1.00** (prover: 0.64) |
| H | 0.0089 (.075) | 0.0280 | 0.0182 | 0.0102 | 0.0093 | **0.0056** (.075, edge) | **0.63** vs COVER (prover: 0.65) |
| S1 | 0.0030 | **0.0027** | 0.0030 | 0.0102 | – | not run to completion (stopped for time) | – |

**Reading.**
- With fair tuning, the X win disappears: P&P ties FedVARP-COVER and MIFA with the same EMA knob.
- The H win survives in M0-lin at 0.63× COVER, and it also beats MIFA-EMA (0.0093). That is the one surviving signal.
  - Its mechanism is ε = 1 + γ-smoothing of the two weak clients' lower offsets, with the strong mean fresh each round.
  - In other words: smoothing applied only where reports are 1–3-step noisy. It is not probing.
- In S1 the COVER / top-only gap shrinks to 1.08× under fair tuning.
- In exact M0 at the prover's server point, P&P beats COVER in X (0.76×).

**(c) Exact M0 (drift) at the wider-grid optimum (0.075, 0.5).** Literal MC, 5·10⁴ chains (`c4_drift1.out`).

| world | COVER | FedVARP-COVER | P&P (1, .25) | P&P / COVER |
|---|---|---|---|---|
| X | 0.01458 ± 0.00009 | 0.02842 | 0.01403 ± 0.00008 | **0.96** |
| H | **0.00617** ± 0.00003 | 0.01712 | 0.00818 ± 0.00004 | **1.33 (P&P loses)** |

**The surviving M0-lin H win reverses in exact M0, and X is a 4 % tie.** No P&P advantage survives the combination of a
fair server grid and the exact model.

## 8. Checks a C.5 experiment must pass (binding for the Conductor's judging)
1. **Model.** Report every verdict in **exact M0 (drift)** as well as M0-lin, at the T = 40 schedule. The engine's
   `build(..., lin=False)` per η_t (40 builds), or a literal MC with ≥ 10⁵ chains, does this. A verdict that flips
   between models is reported as model-dependent, not as a win.
2. **Server grid.** At least effective steps η_s/(1−β) ∈ {0.1, 0.15, 0.2, 0.3, 0.45, 0.6, 1} × β ∈ {0, 0.5, 0.7, 0.9}.
   The same grid for every arm. Report each arm's tuned point and show it is interior.
3. **Method knobs.** Any knob the new method has (γ, ε, gain, threshold) must either be fixed by its theorem (N1) or be
   given to the baselines in the same form: EMA or Kalman memory for MIFA/FedVARP, precision weights for COVER and
   top-only. Count total tuned evaluations per arm and equalise them, or report the method's untuned
   (theorem-prescribed) value.
4. **Endpoints.** Include the method's degenerate endpoints (ε = 0, ε = 1, γ = 1) as explicit arms, so that a "win" is
   attributable to the new ingredient.
5. **Baselines.**
   - COVER, top-only, PW-COVER and PW-top (oracle and plug-in), COVER-cal and top-cal.
   - MIFA and FedVARP: renormalised and IPW-corrected, zero-init and warm-start, plus their EMA variants.
   - SCAFFOLD-style control variates, CHORUS with memory, CK.
6. **Instances.**
   - X/H/S1 RE worlds with common H.
   - **RE worlds with client-specific curvature** (H_k random around H, as in `instances.make` with het_H), so that
     offsets move with θ and the memory goes stale.
   - ADV3/ADV03.
   - At least one instance where the heterogeneous client is **weak** (so the method's mechanism is exercised).
   - A sweep of h ∈ {0.2, 0.6, 1.5}, since h is unidentified.
7. **Decision rule fixed before the run.** Name the comparator ("best non-oracle baseline after equal tuning") and the
   win threshold, e.g. ≤ 0.9× in ≥ 3 of 4 worlds in both models, with no world worse than 1.1×. Write them into the
   C.5 statement before the numbers are produced.
8. **Validation.** One independent literal-MC spot-check per new rule (|z| < 3), as in §1.
9. **Reporting.** Absolute excess values, not only ratios, with the bias²/variance split. State server memory and
   uplink per arm (N5).
