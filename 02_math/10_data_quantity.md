# 10 — Data quantity: how each device's amount of data should change COVER (COVER+DQ)

Written 2026-11-23 (session "data quantity"). Builds on `08` (T1 tilt, DC, Lemma T3, Theorem T4 decoupling), `09`
(Kalman memory, τ̂² identity), `swarm/optim/theory.md` (Prop W) and, importantly, `03`/`04` (CHORUS: the same weight
formula, used there per round). Diagnostic: `code/kill/dq_diag.py`, output `code/results/dq/diag.txt` (d1, dev seeds 0–2).

**Verification status (`agent.md`).** The algebraic core is Lean-verified in `lean/Audit/DataQuantity.lean`:
27 theorems, standard axioms only, rows in `lean/STATUS.md`. Each claim below carries its tag:
- **[Lean: names]**: the statement as written is the Lean statement, with the added hypotheses listed in `STATUS.md`;
- **[numeric]**: a probabilistic step checked by Monte Carlo (output kept);
- **[standard]**: a textbook result, cited and not re-proved.

## 0. Summary

- **The gap.** Every COVER variant so far sees a client's data only through its *minibatch* noise s². That noise
  is fresh every step, so averaging over rounds and iterate averaging (PP2) remove it. A client's *training sample*
  is drawn once. Its empirical objective F̂_k differs from the population objective F_k by a **persistent** error of
  variance σ_k²/n_k (σ_k² = per-sample gradient variance), and no number of rounds removes it. COVER+DC makes this
  worse in one respect: its fixed point is *exactly* argmin Σ_kπ_kF̂_k (`08` T2), so with uniform π it fits the
  200-sample client's sampling noise with the same weight as the 2000-sample client's.
- **Measured on the small net (§1):**
  - The sample-noise model holds: ‖ĝ_k − g_k‖² / (σ_k²/n_k + test noise) = 0.3–3.0, median ≈ 0.95, over 180 client-layer
    cells.
  - World S2 (heterogeneous): v_k/τ² = 0.01–0.66 for clients 0–3 and 0.04–1.6 for the 200-sample client.
    The optimal weights move by at most 0.09 from 0.2, and the predicted sample-noise excess drops by 1.0–1.26×.
  - World S1 (IID): τ² ≈ 0, so the optimal weights are close to data-proportional, w* ≈ (.40–.53, .18–.23,
    .14–.18, .09–.13, .04–.09), and the predicted excess drops by **1.40–1.91×**.
  - S1 is exactly where COVER+DC has never beaten COVER (`08` §6, the M0 7300 failure, the small-net S1 ties).
- **Results so far (dev seeds only, §7):**
  - M0-DQ: COVER+DC+DQ reaches 0.40–0.70× COVER+PP2 in S1/H with small data, against 1.00–1.02× for COVER+DC. In
    the IID small-step world where COVER+DC failed its 7300 preregistration it reaches 0.88–0.90× (provisional,
    grid edge).
  - Small net: COVER+DC+DQ (`-dq-tz`) gains −.09 to −.11 xent in the quantity-skew worlds Q/Q0 and is within ±.014
    of COVER+DC elsewhere.
  - COVER+DQ (plain COVER) is never worse than +.006 and gains −.08 to −.09 in Q/Q0.
  - The first variant, which estimated τ̂²_pop from the memory, failed in the unique-domain worlds; the z-spread
    estimator fixes this (§7.3).
- **Three mechanisms, ranked:**
  1. **DQ1 — sample-noise-aware target weights (main).** Under DC the target weights are a free choice (T4). The
     weights that minimise expected *population* excess are the finite-population BLUP weights
     w*_k = (π_kτ² + μ)/(τ² + v_k), with v_k = σ_k²/n_k. They come with a domination ceiling that does not depend on
     n_k (R4), a floor w*_k ≥ π_kα_k (R2), and a de-biased τ̂². Everything they need is already measured, so they
     cost nothing extra.
  2. **DQ2 — reshuffled local sampling.** Draw each round's minibatches without replacement. Report noise falls by
     the factor (n_k − B·a_eff,k)/(n_k − 1), which is largest for long runs on small datasets. A client whose round
     covers a full epoch reports its exact empirical path. Cheap; the expected gain is smaller (it only cuts
     minibatch noise, which PP2 already averages).
  3. **DQ3 (not pursued; listed for completeness).** Local SVRG for clients whose budget covers a full pass. This is
     known (FedSVRG, local-SVRG). On the default worlds the small clients are also the weak ones, so it does not
     apply there.
- **Internal prior art: this is the CHORUS weight.** w* is exactly the weight ω_k of `03` Thm 3.1 / Cor 3.2
  (BLUP under random effects), taken with every client informative (J = all) and with v_k := σ_k²/n_k (Lean
  `wstar_eq_om`). CHORUS used the formula per round, with v = the round's *report noise*, and it failed (E18/E19/C1).
  That failure is consistent with this note: report noise is fresh every round, so the server's averaging over rounds
  already removes it and the per-round BLUP has nothing left to gain. Sample noise is the one noise that does *not*
  average out, so it is where the BLUP should pay. The floor and ceiling of `04` Thm 1 carry over unchanged.
- **What is new relative to prior art (§2):** (a) using the BLUP / random-effects weights for a *fixed global target*
  (uniform π) inside federated training, implemented exactly through DC's gauge weights, and their domination
  ceiling; (b) the de-biasing of EB-DFC's τ̂² for persistent sample noise; (c) the observation that the sample-noise
  term survives both DC and PP2, together with the matching floor (DQ1c). The weight formula itself is classical
  statistics (Fay–Herriot / BLUP / Royall), and personalised versions exist in FL (Donahue–Kleinberg, Grimberg et
  al.). DQ2's finite-population correction is classical sampling theory. FedShuffle covers reshuffling in FL, but
  with data-proportional targets.

---

## 1. Model: finite client samples (M0-DQ)

**M0 as coded has no data amount.** `swarm/bayes/bsim.World2` and `swarm/optim/osim` draw fresh N(0, s²) noise on every
local step and every client minimises its population quadratic. So every client effectively holds infinite data.

**Extension (location model, exact).** Per-sample loss ℓ(θ; x) = ½(θ − x)ᵀH(θ − x) with x ~ (θ_k, Ω_k) for client k.
Then:
- the population objective is F_k(θ) = ½(θ − θ_k)ᵀH(θ − θ_k) + const;
- client k holds n_k samples, and its empirical objective is F̂_k(θ) = ½(θ − θ̂_k)ᵀH(θ − θ̂_k) + const, with
  θ̂_k = θ_k + e_k, E e_k = 0, Cov e_k = Ω_k/n_k (exact, no asymptotics);
- in gradient units, ĝ_k(θ) − g_k(θ) = −He_k, with per-coordinate variance v_k := σ_k²/n_k, where σ_k² is the
  per-sample gradient variance. The minibatch noise of a batch of B is s_k² ≈ σ_k²/B (with replacement), so
  **v_k = B·s_k²/n_k**, which is computable from quantities COVER+DC already measures (the half-batch s²) plus n_k.
- Random effects as in `08` T1b: θ_k = c + o_k, o_k iid with mean 0, gradient-unit variance τ² = h²·Var o per
  direction; e and o independent.
- Target: the *population* objective F_π = Σπ_kF_k, minimiser θ* = Σπ_kθ_k (common H).
- Implementation in M0 (planned): `World2` subclass with m_k = n_k/B, training on θ̂_k (e_k drawn once per world),
  metric on θ_k.

**Small-net check (`code/results/dq/diag.txt`, seeds 0–2, worlds S2/S1, at θ = 0 and at a central-training point θ_c).**
Per core layer and client:
- ĝ_k = full training-set gradient;
- g_k ≈ gradient on 2000 fresh test samples;
- σ_k² = per-sample gradient variance;
- τ² = DerSimonian–Kacker spread of the g_k, with the test noise removed.

| world | ratio ‖ĝ−g‖²/(v + σ²_test/2000) | v_k/τ² (client 0 … client 4) | w* (layer 0 / layers 1–2) | E(π)/E(w*) |
|---|---|---|---|---|
| S2 | 0.31–1.80 (median ≈ 0.95) | layer 0: .10–.13 … .52–1.58; layers 1–2: .01–.04 … .04–.45 | (.24–.27 … .12–.17) / (.20–.23 … .16–.20) | 1.00–1.26 |
| S1 | 0.44–2.98 (median ≈ 1.0) | τ² ≈ 0 (≤ 1e-4): v ≫ τ² | ≈ (.40–.53, .18–.23, .14–.18, .09–.13, .04–.09) | **1.40–1.91** |

**Note on τ̂² (feeds DQ1d).** The spread of the *empirical* offsets is inflated by sample noise. In S1 it is
τ²_emp = 1.3–3.4e-3 at θ_0, against a true ≈ 0 and a de-biased value of 0–4e-4. EB-DFC's τ̂² therefore sees
"heterogeneity" in an IID world. Part of that is real for the empirical objective it targets, but none of it is
real for the population.

**Rough size in nats (not a claim; order of magnitude only).** Suppose the model is near well-specified
(Fisher ≈ Hessian). Then the sample-noise part of the excess population loss with weights w is
≈ ½·d·Σ_k w_k²/n_k, with d = 192 core parameters. With uniform π that is ≈ 0.042; with data-proportional weights
(S1 optimum) ≈ 0.024. The available S1 gain is then ≈ 0.018 nats, the same order as the DC gains seen so far
(0.02–0.06). In S2 the predicted gain is ≈ 0.002–0.008. To be measured.

## 2. Prior art (primary sources; Haiku-assisted read; FedShuffle and Donahue–Kleinberg spot-checked by me)

| Topic | Source | What it covers | What it does not |
|---|---|---|---|
| Unequal |D_i|, local epochs, reshuffling | FedShuffle (Horváth et al., 2204.13169): Alg. 1 (E epochs of RR, step η/|D_i|), Eq. (1) w_i = |D_i|/|D| (footnote: other w_i change the solution), Eq. 31 general-w̃ tilt; Thm 5.1 | Local RR in FL with data-size-scaled steps; consistency for a chosen w | Choosing w for population risk / sample noise; any shrinkage; variance-vs-n_i weighting |
| Unequal data in normalised averaging | FedNova (2007.07481) §2 (p_i = n_i/n, τ_i = ⌊En_i/B⌋), §4.1, Eq. 12 | p_i and τ_i ∝ n_i | Non-data-proportional targets with finite-sample error |
| Fair objectives | q-FFL (1905.10497), AFL (1902.00146) [abstracts] | Fairness through the objective (loss exponent / minimax mixture) | No influence ceiling stated (bodies unread) |
| Bias–variance weights with n_k | Donahue & Kleinberg, *Fairness in model-sharing games* (2112.00818), weights with V_i = σ² + μ_e/n_i (after Lemma 2); *Model-sharing games* (2010.00753) [abs] | Inverse-variance-type weights depending on n_i and heterogeneity | Personalised targets (each player's own error), mean estimation, no federated training dynamics |
| | Grimberg et al. (2110.12946) Thm 1: α* = e0/(e0+e1), e0 = σ²/n_X | Two-agent shrinkage weight | Personalised, two agents |
| | Even, Massoulié, Scaman (2201.13097) | Sample optimality of personalised FL | Filtering weights, not n_k weights |
| | Garin, Evgeniou, Vayatis, one-shot FL weighting (HAL) [snippet only] | Bias–variance weights from local sizes (ridge, one-shot) | Formula unverified; one-shot, not iterative |
| Generalisation of FL | Sun, Niu, Wei (2306.03824) | Stability bounds, balanced p_i = n_i/n | No Σw_k²/n_k term |
| Random reshuffling | Mishchenko–Khaled–Richtárik (2006.05988) [abs]; FedRR (2102.06704) §7: pads unequal N_m, uniform averaging, σ²_rad Lemma 3; Safran–Shamir (1908.00045) [abs] | RR variance theory; FL RR with equal sizes | Weighted saturating-path FPC for FedNova reports |
| Local VR | FedSVRG (1610.02527): n_k/n only in the objective (Eqs. 7–8), uniform aggregation; FedPD, FedLin [unread bodies] | Local SVRG | — |
| Classical | Fay–Herriot (1979), Battese–Harter–Fuller (1988), Royall (finite-population prediction), DerSimonian–Kacker (2007) | BLUP of a finite-population mean under random effects, and the τ² estimator | FL |

**Spot-checks (done by me, 2026-11-23).**
- FedShuffle (PDF text): footnote 1, verbatim: "Although we focus on the setting with weights w_i = |D_i|/|D| so that
  the overall objective is equivalent to a standard, centralized empirical risk minimization problem … this is not
  essential to our analysis, which could accommodate any choice of w_i. Of course, using a different choice of w_i
  will change the solution." So FedShuffle treats w as an exogenous choice and never selects it for population risk.
- Donahue–Kleinberg 2112.00818 (HTML): V_i = σ² + μ_e/n_i. Their global model weights by n_i (Eq. 1). Their optimal
  weights v_jj, v_jk target *each player's own* error (personalised). Our `03` Cor 3.4 already showed that the CHORUS
  weight is the π-weighted vote of these personalised estimates.

**Verdict for novelty claims.**
- **The weight formula is KNOWN:** classical BLUP / small-area estimation (Fay–Herriot, Battese–Harter–Fuller,
  Royall). Inside this project it is CHORUS (`03` Thm 3.1, `04` Thm 1). Present it as such.
- **Claimed as new**, unless further reading finds them:
  - (i) the FL *fixed-point* target choice that DC enables (T4). With DC the population-optimal weights are the
    training target itself, set through the gauge mean (DQ1e), rather than a per-round estimator. Without DC, any
    target weights are re-tilted by ν·φ̄ (T1).
  - (ii) the free estimate v_k = B·s_k²/n_k from the first-step half-batch difference that COVER+DC already computes.
  - (iii) the de-biased τ̂²_pop (DQ1d): the DC τ̂² is inflated by sample noise (Lean `tau_emp_inflated`).
  - (iv) the n_k-free domination ceiling as an R4 statement, with the IID reading and the manipulation bound below.
    The ceiling inequality itself is `04` Thm 1.
- **Supporting, not claimed as new:** persistence. Σw_k²v_k is untouched by PP2 and DC. This explains why the
  per-round CHORUS failed while the fixed-point DQ can work.
- **DQ2: PARTLY KNOWN.** FPC and RR are standard, and FedShuffle uses local RR. The saturating-path effective count
  a_eff = (Σc)²/Σc² in the FedNova-report FPC was not found.

Still to read before any paper claim: the bodies of q-FFL/AFL (influence caps), Hu et al. / Yuan et al. (FL
generalisation), FedPD, the Garin et al. formula, and the exact FedShuffle Thm 5.1 constants.

## 3. DQ1 — sample-noise-aware target weights

**Setting.** Any method whose (mean) fixed point is θ°(w) = argmin Σ_kw_kF̂_k with fixed weights w, Σw_k = 1. Under
exact DC this holds for *any* w chosen as the gauge weights (`08` T2/T4, with π → w in v_k = λδ̂_k − Σ_jw_jλδ̂_j).
Common H; work per eigen-direction h, in gradient units.

**Lemma DQ1a (population excess of a weighting) [Lean: `excess_decomp`, `second_moment` (covariance algebra of a finite law); the random-effects expectation numeric].**
θ°(w) − θ* = Σ_k(w_k − π_k)o_k + Σ_kw_ke_k (c cancels because Σw = Σπ = 1). Hence

```
E[F_π(θ°(w)) − F_π*] = (1/2h) · E(w),     E(w) = τ² Σ_k (w_k − π_k)²  +  Σ_k w_k² v_k .
```
The first term is the heterogeneity (bias) price of moving away from π. The second is the persistent sample noise.
Weights π give E(π) = Σπ_k²v_k. That is what COVER+DC (π) pays at its fixed point, and PP2 does not reduce it.

**Theorem DQ1 (optimal weights) [Lean: `wstar_eq_om`, `dq_sum_one`, `dq_excess`, `dq_optimal`, `dq_unique`, `dq_gain_pi`; Lean adds τ² > 0, v ≥ 0, Σπ = 1; the τ² = 0 case is `wstar_zero`, `iid_*`].** Assume τ² ≥ 0, v_k > 0 (or τ² > 0 with v_k ≥ 0). Over
{Σw_k = 1}, E is minimised uniquely (uniqueness: `dq_unique`) by

```
w*_k = (π_k τ² + μ) / (τ² + v_k),      μ = (1 − Σ_j π_j α_j) / Σ_j (τ² + v_j)⁻¹ ≥ 0,      α_k = τ²/(τ² + v_k).
```
Equivalent BLUP form: w*_k = π_kα_k + (1 − Σ_jπ_jα_j)·β_k, with β_k = (τ² + v_k)⁻¹/Σ_j(τ² + v_j)⁻¹. In words: keep
the fraction α_k of each client's constitutional weight, and hand the weight that noisy clients cannot carry to the
precision-weighted pool.

For every w with Σw = 1, the exact expansion is
```
E(w) − E(w*) = Σ_k (w_k − w*_k)² (τ² + v_k) ;      in particular  gain = E(π) − E(w*) = Σ_k (π_k − w*_k)² (τ² + v_k).
```
*Proof sketch.* The stationarity condition is (w_k − π_k)τ² + w_kv_k = μ for all k. Summing w_k = (π_kτ² + μ)/(τ² + v_k)
to 1 gives μ. E is a separable quadratic with Hessian diag(2(τ² + v_k)). The gradient at w* is 2μ·1, which is orthogonal
to the feasible directions (Σd = 0), so the expansion holds. ∎

**Corollary DQ1b (limits, domination ceiling, floor) [Lean: (i) `wstar_zero`, `iid_sum_one`, `iid_excess`, `iid_value`, `iid_ratio_smallnet` (= 131/75); (iii) `dq_floor`; (iv) `dq_ceiling` (the sharper `04` form π_k + Λ₋ₖ/(1+τ²W₋ₖ)), `dq_ceiling_simple`; (v) `dq_mono`].**
- (i) **IID (τ² = 0):** w*_k = v_k⁻¹/Σ_jv_j⁻¹, i.e. ∝ n_k/σ_k², data-proportional for equal σ. E* = (Σ_jv_j⁻¹)⁻¹ = σ²/N
  for equal σ. Uniform π pays E(π)/E* = N·Σπ_k²/n_k, which is **1.75** for the small net's (2000, 800, 600, 400, 200).
- (ii) **Strong heterogeneity (v_k/τ² → 0):** w* → π. COVER's uniform target is recovered.
- (iii) **Floor for small clients (R2):** w*_k ≥ π_kα_k. A tiny client keeps at least the fraction τ²/(τ² + v_k) of its
  constitutional weight. For the 200-sample client in S2 at θ_0, α ≈ .39–.89.
- (iv) **Domination ceiling (R4):** w*_k − π_k ≤ Σ_{j≠k} π_j(1 − α_j) = Σ_{j≠k}π_jv_j/(τ² + v_j), for every n_k
  including n_k → ∞. A data-rich client absorbs at most the weight the *other* clients cannot carry because of their
  own sampling noise. Its own data size does not enter the bound, so a client that over-reports n_k gains at most
  this ceiling.
  *Proof:* 1 − Σπα = π_k(1 − α_k) + Σ_{j≠k}π_j(1 − α_j) and β_k ≤ 1. ∎
  The bound is vacuous in exactly IID worlds (τ² = 0 gives a ceiling of 1 − π_k). There, domination by the data-rich
  client is statistically optimal and harmless, because all clients share one distribution. If a hard policy cap
  w_k ≤ c·π_k is required, the capped optimum is the same quadratic programme with box constraints: water-filling
  on μ (option DQ1-cap).
- (v) **Monotonicity [Lean: `dq_mono_own`, `dq_mono`]:** w*_k is non-increasing in client k's own v_k, holding every
  other v_j, π and τ² fixed (`dq_mono_own`, any π ≥ 0 with Σπ = 1; uniform π is not needed), so more data never lowers
  a client's weight. The cross-client form is `dq_mono`: if π_j = π_k and v_k ≤ v_j then w*_j ≤ w*_k.

**Domination, stated precisely (R4) [Lean: `client_decomp`, `second_moment`, `client_risk`, `client_risk_iid`; the moments of o, e are hypotheses].**
Client i's *own* population excess under weights w is (1/2h)·R_i(w), with

```
R_i(w) = τ² Σ_k (w_k − 1{k=i})²  +  Σ_k w_k² v_k .
```
- **IID (τ² = 0):** R_i(w) = Σ_k w_k²v_k for *every* client i (`client_risk_iid`: the second moment of
  `client_decomp`'s error, via `second_moment` with a = w − 1_i, equals Σw²v for every i; `client_risk` is the
  general τ² form). One weight vector, w* = v⁻¹/Σv⁻¹, minimises every
  client's risk at once. So a data-rich device gets extra weight only to the extent that the clients are
  exchangeable, i.e. when its extra influence costs no one anything. That is why the ceiling is vacuous there: the
  domination is a Pareto improvement.
- **Heterogeneous (τ² > 0):** extra weight on client k moves w away from every other client's own indicator 1_i,
  so it costs them through the τ² term. The ceiling (iv) caps this at Σ_{j≠k}π_j(1 − α_j), whatever n_k is.

**Manipulation (over-reporting n_k) [Lean core: `liar_harm`, `ceiling_mul_tau_le`; the moment step numeric].**
v_k is computed from the reported n_k, so a client can claim n_k → ∞ (v_k → 0). But τ̂²_pop is *estimated from the
offsets* (DQ1d), not reported.
- If the liar's distribution is the same as the others' (offset d = 0), its extra weight costs nobody (IID reading
  above), whatever it reports.
- If its offset is d ≠ 0, its own spread raises the estimated heterogeneity, by κd² in expectation with
  κ = π_k(1 − π_k)/(1 − Σπ²) = .2 for five equal clients. That lowers the ceiling C ≤ A/τ̂², with A = Σ_{j≠k}π_jv_j.
- Its harm to the π-target, (extra weight)²·d² ≤ C²d², is then at most **A/κ**. This bound depends neither on the
  claimed n_k nor on d. It is of the order of the honest clients' own sample noise.
- Caveat: the bound uses the *expected* τ̂². With few clients τ̂² is noisy. A conservative deployment can floor τ̂²
  or add the hard cap `-dqc2`.

**Corollary DQ1e (which weights carry the effect: gauge vs aggregation) [Lean: `eff_target`].** Under DC with a
common shrinkage λ, aggregation (tilt) weights ν̃ and gauge weights w, the mean fixed point per direction is

```
θ° = (1 − λ) Σ_k ν̃_k θ̂_k  +  λ Σ_j w_j θ̂_j .
```
- With exact correction (λ = 1), only the **gauge** weights set the target (T4).
- With λ < 1, the uncorrected part follows the **aggregation** weights, re-tilted by T1.
- In IID worlds τ̂²_emp is small, so λ is small and the aggregation weights carry most of the effect. In heterogeneous
  worlds λ → 1 and the gauge carries it.
- So `-dq` puts w* in both places. `-dqg` (gauge only) is the ablation. On plain COVER (no gauge) only the
  aggregation route exists, and the target is ν·φ̄-tilted w*.

**Proposition DQ1c (floor: no method beats E(w*) in the location model) [standard; the oracle arm ODFC-DQ of M0-DQ is its numeric counterpart].** Take
Gaussian o and e, c with a flat prior, and known τ² and v. The posterior of Σπ_kθ_k given all clients' data has mean
Σw*_kθ̂_k (the BLUP) and variance E(w*)/h² per direction. Hence every federated estimator, using any number of rounds
and any server rule, has Bayes risk (and, by the flat-prior limit, worst-case risk over c) ≥ (1/2h)E(w*). COVER+DC (π)
sits at E(π), and COVER+DC+DQ attains the floor up to estimation of τ² and v. This is the data-quantity analogue of
`07` Thm 7.1(b) and O4. Lean: only the Gauss–Markov algebra (DQ1's minimisation). The Bayes step is textbook.

**Proposition DQ1d (de-biased heterogeneity) [Lean: `tau_pop_unbiased`, `tau_emp_inflated`; Lean adds Σp = 1, 1 − Σp² ≠ 0].** The
offset memory converges to *empirical* offsets ĝ_k − ĝ_π. With memory error variance V_k, E Q = (1 − Σp²)τ²
+ Σp_k(1 − p_k)(V_k + v_k). So:
- **τ̂²_pop = max(0, [Q − Σp_k(1 − p_k)(V_k + v_k)]/(1 − Σp²))** is the plug-in for w*;
- the *undebiased* τ̂² (V only) stays the right signal for λ_k, because the correction targets the empirical offsets.

Two different τ² enter, for two different purposes.

**Where it helps and where it costs.**
- *Helps:* IID or mildly heterogeneous worlds with unequal n (S1, the planned Q0); any world with a tiny client.
  It reduces the persistent noise E(π) − E(w*) and does nothing to the dynamics.
- *Costs:*
  - (a) The error in τ̂² and v̂. If τ̂²_pop is underestimated in a heterogeneous world, weight shifts toward
    data-rich clients, and the price is the τ²‖w − w*‖² term. That is first order in the τ̂² error but small, since
    E is flat near w*.
  - (b) Heterogeneous curvature. With H_k ≠ H the weights act per eigen-direction, while the scalar v/τ² is a pooled
    average.
  - (c) Without DC the target is re-tilted by T1: using w* as COVER's aggregation weights gives ω ∝ w*·ν·φ̄,
    which is not optimal. So DQ1 belongs with COVER+DC; on plain COVER it is a heuristic (still tested).
  - (d) n_k must be reported. A false n_k is bounded by (iv).

## 4. DQ2 — without-replacement (reshuffled) local sampling

**Setting.** Client k runs a steps with batch B, aB ≤ n_k, and draws the aB samples without replacement (a fresh
permutation, or one continuing across rounds with a reshuffle per epoch). Location model, constant lr η, 0 < ηh < 2. **Part (b) below (a_eff ∈ [1, a] and Var_WOR ≤ Var_WR) needs 0 < ηh ≤ 1**;
for 1 < ηh < 2 it is false (see the counterexample).

**Lemma DQ2 (report-noise reduction) [Lean: `wor_var_identity`, `wor_full_epoch_zero`, `wor_nonneg`, `wor_le_wr`, `wor_factorised`, `aeff_le`, `aeff_ge_one`, `cpath_dq2`, `dq2_counterexample`; the WOR covariance structure numeric (permutation MC: 2.994e-3 vs formula 3.004e-3)].** The report's sampling noise
is Σ_jc_jξ̄_j with c_j = (1 − ηh)^{a−1−j}/a (the T1 filter weights) and batch means ξ̄_j of the centred sample
(finite-population variance σ̂²). Then:
- without replacement, Var ξ̄_j = (σ̂²/B)(n − B)/(n − 1) and Cov(ξ̄_j, ξ̄_l) = −σ̂²/(n − 1) for j ≠ l, so

```
Var_WOR = σ̂²/(n−1) · [ (n/B) Σc_j² − (Σc_j)² ]  =  Var_WR · (n − B·a_eff)/(n − 1),     a_eff = (Σc_j)²/Σc_j²,   Var_WR = (σ̂²/B) Σc_j².
```
  The identity and the factorised form hold for every ηh (`wor_var_identity`, `wor_factorised`; Σc² ≠ 0 holds
  always since c_{a−1} = 1/a), and a_eff ≤ a holds for any c by Cauchy–Schwarz (`aeff_le`).
- **For 0 < ηh ≤ 1** all c_j ≥ 0, hence **a_eff ∈ [1, a]** and **Var_WOR ≤ Var_WR** (given aB ≤ n, B ≥ 1;
  `aeff_ge_one`, `cpath_dq2`, `wor_le_wr`; Var_WOR ≥ 0 by `wor_nonneg`).
- **For 1 < ηh < 2 this fails** (corrected 2026-11-25; the earlier text claimed it for all 0 < ηh < 2). Then
  c_j alternates in sign (1 − ηh < 0), Σc² can exceed (Σc)², a_eff < 1, and Var_WOR can exceed Var_WR.
  Exact counterexample [Lean: `dq2_counterexample`; script `swarm/dq/dq2_counterexample_check.py`]: a = 2, B = 1,
  n = 6, ηh = 3/2 gives c = (−1/4, 1/2), a_eff = 1/5, Var_WOR = 29/80 σ̂² > Var_WR = 5/16 σ̂² (Var_WOR is still ≥ 0 when
  aB ≤ n, `wor_nonneg`). The full-epoch zero (aB = n) needs equal weights c = 1/a, i.e. the small-step limit
  (`wor_full_epoch_zero`); it is not claimed for ηh of order one.
- At ηh → 0, a_eff = a, giving the classical FPC (n − aB)/(n − 1). A client whose round is exactly one epoch (aB = n)
  reports its empirical gradient path with **zero** sampling noise at small step.
- Saturation lowers a_eff, so long runs on sharp directions gain less.

Small-net budgets aB/n per round:
- S2: (.64, .80, .53, .32, .32). With COVER's halving of weak clients' steps: .64, .80, .53, .16, .16. Variance
  factors at ηh → 0: ≈ .36, .20, .47, .84, .84.
- REV: client 4 (200 samples) runs 40 steps = 6.4 epochs per round, the regime of whole-epoch noise cancellation.
  Partial epochs need the block version of the formula.

**Where it helps / costs.** It cuts only minibatch noise. That noise is fresh, so PP2 and the server momentum
already average much of it. Expected gain is small except for the plain (non-averaged) iterate and for Prop-W weights,
whose q_k term should use the factor. The first-step offset z_k is unchanged (one minibatch). It costs nothing in
compute and needs a little client state (a permutation pointer).

**Interaction with DQ1.** None at the fixed point. DQ2 changes minibatch noise, DQ1 the persistent sample noise.

## 5. Lean status (`lean/Audit/DataQuantity.lean`, built 2026-11-23)

The module had 27 theorems at the 2026-11-23 build; the 2026-11-25 review pass (this file) adds `dq_unique`, `dq_mono_own`, `client_risk`, `wor_factorised`, `aeff_le`, `aeff_ge_one`, `cpath_dq2`, `dq2_counterexample` (and `client_risk_iid` is now a real theorem), checked with the standard axioms only on 2026-11-25 (full `lake build Audit` exit 0, all rows in `lean/Audit/Axioms.lean`, log `lean/axioms_2026-11-25.log`). Code conformance of `dq_weights` and the `-rr` sampler: `code/check_review_2026_11_25.py`. Every one depends only on `propext`, `Classical.choice` and `Quot.sound` (checked with
`lake env lean Audit/Axioms.lean`). The full `lake build Audit` succeeds, and there is no sorry, admit or
native_decide. The rows are in `lean/STATUS.md`. The plan above changed in one way: the weight theorems are proved
by **identifying w* with the existing `Chorus.om`** (`wstar_eq_om`) and instantiating the already-verified
`Chorus.sum_om`, `Chorus2.excess_risk`, `Chorus.lower_bound` and `Chorus.upper_bound`, instead of re-proving them.

| Doc item | Lean |
|---|---|
| Thm DQ1 | `wstar_eq_om`, `dq_sum_one`, `dq_excess`, `dq_optimal`, `dq_unique`, `dq_gain_pi` |
| Cor DQ1b | `wstar_zero`, `iid_sum_one`, `iid_excess`, `iid_value`, `iid_ratio_smallnet`, `dq_floor`, `dq_ceiling`, `dq_ceiling_simple`, `dq_mono`, `dq_mono_own` |
| Lemma DQ1a, domination | `excess_decomp`, `client_decomp`, `second_moment`, `client_risk`, `client_risk_iid` |
| DQ1d | `tau_pop_unbiased`, `tau_emp_inflated` |
| DQ1e | `eff_target` |
| Manipulation | `liar_harm`, `ceiling_mul_tau_le` |
| Lemma DQ2 | `wor_var_identity`, `wor_full_epoch_zero`, `wor_nonneg`, `wor_le_wr`, `wor_factorised`, `aeff_le`, `aeff_ge_one`, `cpath_dq2` (0 < ηh ≤ 1), `dq2_counterexample` (ηh = 3/2) |

Numeric only:
- the random-effects expectations, i.e. that o and e have the stated moments (`second_moment` takes them as
  hypotheses);
- the Bayes/BLUP floor DQ1c (standard);
- the WOR covariance structure (permutation MC above);
- that κ is the expected rise of τ̂² in the manipulation remark.

## 6. Planned implementation and stress tests (after review)

**Small net (`code/kill/dfc_smallnet.py`, additive suffixes; old arms bit-identical, to be checked by rerunning
`COVER`, `EBDFC-k0.4` on one world/seed and comparing to the last digit):**
- `-dq`: target weights w* per layer, used both in the aggregation and in the DC gauge mean Σ_jw_jλ_jδ̂_j.
  - Inputs: v_{k,l} = B·s̄²_{k,l}/n_k, with s̄² an EWMA of the client's own first-step s².
  - τ̂²_pop from DQ1d. For non-DC arms, use the same-round spread of the first-step z_k over reporters, minus
    Σp(1 − p)(s²_k + v_k), smoothed over rounds.
  - Weights over a round's reporters: w* recomputed on the reporter set with π renormalised.
- `-dqn`: data-proportional w = n/N (contrast; the "dominated" end).
- `-dqc<c>`: DQ1 with hard cap w ≤ cπ (water-filling).
- `-rr`: within-round without-replacement sampling. Uses a separate per-client rng/permutation stream, so other arms'
  draws are untouched.
- Arms per run, all paired: COVER, COVER-dq, COVER-rr, EBDFC-k0.4, EBDFC-k0.4-dq, EBDFC-k0.4-dq-rr, plus EBDFC-k0.4-dqn
  as a control. Each is evaluated plain and with PP2, so COVER+PP2 is in every run.

**Changes after the coordinator's review (2026-11-23):**
- DQ3 is dropped.
- `-rr` is combined only with COVER and EBDFC-k0.4-dq.
- One capped control, `EBDFC-k0.4-dqc2`.
- The gauge-only ablation `EBDFC-k0.4-dqg` (DQ1e).
- DQ1 on plain COVER (`COVER-dq`), labelled a heuristic because of T1.
- The final small-net arm set: COVER, COVER-dq, COVER-rr, EBDFC-k0.4, EBDFC-k0.4-dq, EBDFC-k0.4-dqg,
  EBDFC-k0.4-dqn, EBDFC-k0.4-dqc2, EBDFC-k0.4-dq-rr.
- Implementation details: v_k uses an EWMA (.9) of the client's own first-step s². τ̂²_pop is the DQ1d estimator
  (EBDFC) or the EWMA z-spread estimator (COVER). For the first 5 rounds π is used. Old arms were verified
  bit-identical after the edit (`code/kill/dq_bitcheck.py`, 7 arms × S2/L).

**New worlds isolating quantity skew** (defined inside `dfc_smallnet.py` via a world hook; `harness.py` untouched):
- `Q`: equal compute (TAU = 10 for all, full depth, equal availability .8, no crashes), moderate heterogeneity
  (SPEC .35 for all), N_TRAIN = (3000, 400, 200, 100, 50). This includes a 50-sample client.
- `Q0`: as Q but IID (SPEC 0).
- `QS`: the data-rich client is also the strongest. This is the default S2 compute with N_TRAIN = (3000, 400, 200, 100, 50).

**Reproducibility note (coordinator, 2026-11-23):** the top-layer core basis V[2] has one BLAS-dependent direction
(rank-7 SVD), worth about 1e-2 in xent. Until the deterministic `core_bases` fix lands, every arm of a comparison runs
in one d1 process pool, and nothing is compared with older stored results. Baselines are rerun after the fix. Big
sweeps go through the validated JAX port (`code/kill/dfc_jax.py`) once the DQ arms have a numpy reference.

**Runs on d1:** dev seeds 0–4, worlds S2, REV, S1, O, L, Q, Q0, QS, server tuned on 100–102 as usual. At most
20 processes (the JAX worker shares the box).

**M0-DQ** (`swarm/dq/dqsim.py`, a new `World2` subclass: train on θ̂_k, evaluate on θ_k):
- worlds X/H/S1 × m = (62.5, 25, 18.75, 12.5, 6.25) (small-net-like) and a "tiny client" m = (62.5, 25, 18.75, 12.5, 1.5);
- arms COVER, COVER+PP2, EBDFC-K0.4, EBDFC-K0.4-DQ (±PP2), and the oracle w* (true τ², v) as a ceiling;
- blocks 7200–7299 (dev), not 7300.

**Predictions (stated before running):**
- S1/Q0: COVER+DC+DQ beats COVER+DC (π) by roughly the persistent-noise share. M0-DQ S1: ratio ≈ E(w*)/E(π)
  ≈ 0.57–0.7 on the sample-noise part.
- S2/X/H: within ±0.005 nats (w* ≈ π).
- Q (heterogeneous, 50-sample client): a small gain. The 50-sample client keeps w ≥ π·α.
- DQ2: ≤ 0.005 nats with PP2; possibly visible on the plain iterate.

## 7. Results (dev seeds only; exploratory, not preregistered)

### 7.1 Small net, dev v1 (`code/results/dq/dev_dq.{txt,json}`, `dev_dq_analysis.txt`; seeds 0–4, d1, one pool)
Every arm tuned on seeds 100–102. Δ xent vs COVER+PP2 (PP2 deployment; seeds better /5):

| world | COVER-dq | EBDFC-k0.4 | EBDFC-k0.4-dq | -dqg | -dqn (data-prop.) | -dqc2 | COVER-rr |
|---|---|---|---|---|---|---|---|
| S2 | +.001 | −.017 | +.037 | −.013 | +.052 | +.027 | −.009 (5) |
| REV | −.012 (5) | −.014 | −.025 | −.004 | +.008 | −.021 | −.003 |
| S1 | −.007 (5) | −.001 | −.003 | .000 | −.009 | −.005 | +.004 |
| O | +.006 | −.019 | +.045 | −.013 | +.054 | +.029 | −.002 |
| L | +.003 | +.006 | +.097 | +.006 | +.037 | +.084 | −.016 (4) |
| Q | −.087 (5) | −.004 | −.041 | −.080 (5) | +.008 | −.111 (5) | −.010 |
| Q0 | −.076 (5) | +.018 | −.104 (5) | −.022 (5) | −.113 (5) | −.069 (5) | −.004 |
| QS | +.006 | −.002 | +.144 | −.023 (4) | +.232 | +.036 | +.009 |

**Against the predictions of §6, which were written before running:**
- Q0: a clear gain, as predicted.
- S1: the gain is smaller than predicted (−.003 to −.007 with PP2, −.021 on the plain iterate).
- S2: within ±.005 only for COVER-dq and -dqg. EBDFC-dq loses +.037.
- Q: the gain is much larger than predicted (−.08 to −.11).
- DQ2: COVER-rr is within −.016 … +.009 (the prediction was ≤ .005).

**Reading:**
- (1) On plain COVER the DQ aggregation weights are safe (worst +.006) and win the quantity-skew worlds.
- (2) On COVER+DC, w* in *both* the gauge and the aggregation fails wherever the unique-domain client is present
  (S2/O/L/QS). The 08 §4 caveat applies: under DC, concentrated aggregation weights re-expose memory errors.
- (3) Gauge only is safe but gains little in IID, because λ is small there and DQ1e puts the effect in the
  aggregation weights.
- (4) Data-proportional weights reproduce the domination failure (QS +.23, worst-client accuracy −.04 to −.06).

These findings motivate `-dqa`, which follows from DQ1e: the gauge uses w*, and the aggregation uses
(1 − λ̄)w* + λ̄π.

### 7.2 M0-DQ (`swarm/dq/dqsim.py`, dev block 7210, S = 400, D = 16, T = 40; table `swarm/dq/out/dev7210_table.txt`)
Ratio to COVER+PP2, PP2 deployment, every arm tuned on `osim.GRID`. "sn" means m = n/B for the small net's n;
"tiny" sets m_5 = 1.5.

| world | EBDFC-K0.4 | +DQ (memory τ̂²) | +DQZ (z-spread τ̂²) | COVER-DQ | +DQG | oracle ODFC-DQ |
|---|---|---|---|---|---|---|
| X, sn | .767 | .756 | .763 | 1.005 | .760 | .628 |
| X, tiny | .919 | .813 | .816 | .972 | .824 | .759 |
| H, sn | .981 | .900 | .907 | .933 | .955 | .843 |
| H, tiny | 1.020 | .695 | .701 | .722 | .886 | .680 |
| S1, sn | 1.001 | .638 | .696 | .697 | .991 | .763 |
| S1, tiny | 1.017 | .400 | .435 | .436 | .944 | .468 |
| S1, lr0 .02 (the 7300 failure world) | 1.007 [edge] | .897 | .880 [edge] | .880 [edge] | .999 | .914 |

- With m = ∞ the DQ arms equal the non-DQ arms exactly (sanity check).
- The S1 prediction of §6 (≈ .57–.7) holds.
- DQ never loses to EBDFC-K0.4 in any M0 world.
- The S1 lr0 = .02 row has grid-edge optima, so it is provisional.

### 7.3 `-dqa` and the diagnosis (`dev_dq2*`)
`-dqa` (aggregation (1 − λ̄)w* + λ̄π) reproduced both the wins and the losses of `-dq`. An instrumented run (S2,
seed 0) found the cause: the memory-based τ̂²_pop (DQ1d with the Kalman V) is 0 in layer 0 for most of training.
Even the undebiased τ̂² is ~0 there, because V is inflated by the fixed drift q = 0.4 s². So w* collapses to
inverse-variance (data-proportional) weights (.74/.20/.05) and starves the unique-domain client. The z-spread
estimator (same-round first-step gradients, noise s² + v measured exactly) finds τ̂² ≈ 1e-3 and keeps the weights
near π. It is DQ1d with V := s², so it is also unbiased by Lean `tau_pop_unbiased`. This motivates the suffix `-tz`.

### 7.4 Small net, dev v3 (`dev_dq3*`; seeds 0–4; all arms in one pool; fixed `core_bases`)
Δ xent vs COVER+PP2, PP2 deployment (seeds better /5):

| world | COVER-dq | EBDFC-k0.4 (COVER+DC) | -dqg | **-dq-tz** | -dqa-tz |
|---|---|---|---|---|---|
| S2 | +.001 (2) | −.017 (3) | −.013 (4) | −.003 (4) | −.008 (4) |
| REV | −.012 (5) | −.014 (4) | −.004 (4) | −.023 (4) | −.008 (4) |
| S1 | −.007 (5) | .000 (3) | .000 (4) | −.007 (5) | −.007 (5) |
| O | +.006 (1) | −.019 (3) | −.013 (3) | −.008 (4) | −.011 (4) |
| L | +.003 (2) | +.006 (2) | +.006 (2) | +.010 (2) | +.007 (2) |
| Q | −.087 (5) | −.004 (3) | −.080 (5) | **−.114 (5)** | −.102 (5) |
| Q0 | −.076 (5) | +.018 (0) | −.021 (5) | **−.088 (5)** | −.084 (5) |
| QS | +.006 (2) | −.002 (2) | −.023 (4) | −.004 (2) | +.028 (0) |

**`-dq-tz` against COVER+DC (EBDFC-k0.4, same deployment):**
- S2 +.014, REV −.009, S1 −.007, O +.011, L +.004, Q −.110, Q0 −.106, QS −.002.
- The catastrophic losses of `-dq` are gone (S2 +.037 → −.003, O +.045 → −.008, L +.097 → +.010, QS +.144 → −.004
  vs COVER+PP2).
- What remains is a small cost in the unique-domain worlds S2 and O, within one seed-sd (≈ .03–.04), and large gains
  under quantity skew.
- Worst-client accuracy vs COVER stays within ±.016 in every world.

**COVER-dq (plain COVER, no DC)** is never worse than +.006 vs COVER+PP2 and wins Q −.087, Q0 −.076, REV −.012 and
S1 −.007. That matters for the GPT-2 Round-1 arm, which is plain COVER(-clip). It is a heuristic (T1 re-tilts its
target).

### 7.5 Verdict (dev evidence only)
- **Adopt for a preregistered test:**
  - (a) **COVER+DQ** = COVER-dq;
  - (b) **COVER+DC+DQ** = EBDFC-k0.4-dq-tz.
  Both use the z-spread τ̂²_pop and v = B·s̄²/n.
- **Drop:**
  - `-dq` with the memory τ̂² (fragile under Kalman drift inflation);
  - `-dqa` (no gain over -tz);
  - `-dqn` (the domination failure);
  - `-dqc2` (no robust gain);
  - `-rr` (≤ .016, mixed sign).
- **Keep as the ablation:** `-dqg` (it confirms DQ1e).
- **Untested, dev only, after the preregistration:**
  - the remaining COVER+DC+DQ cost vs COVER+DC in S2/O/L (+.004 to +.014 on the dev seeds);
  - the ideas for removing it: a floor on τ̂²_pop, or heteroscedastic τ_k² for the unique-domain client.
  These are not part of the preregistered method (`code/results/dq/prereg_dq140.md`, `swarm/dq/prereg_7400.md`).

## 8. Preregistered test (2026-11-23; `code/results/dq/prereg_dq140.md`, `swarm/dq/prereg_7400.md`; commit 2186b8c, before any run)

### 8.1 Small net, seeds 140–159
JAX float64 on d1, frozen hashes re-checked. Output: `code/results/dq/conf140/{conf140.json, conf140.txt, rules.txt}`.
No arm diverged.

| Rule | Comparison | Result | Verdict |
|---|---|---|---|
| R1 | COVER+DC+DQ vs COVER+DC (PP2), Q | Δ −.050, 15/20 better, Wilcoxon p = 1.3e-4 | ok |
| R1 | same, Q0 | Δ −.133, 20/20 better, p = 9.5e-7 | ok |
| | | Holm: both rejected | **R1 PASS** |
| R2 | COVER+DC+DQ vs COVER+DC, ≤ +.02 | S2 +.084 (3/20); O +.265 (2/20) | **R2 FAIL** |
| R2 | same, other worlds | REV −.051, S1 −.010, L −.002, QS −.018 | ok |
| R3 | COVER+DQ vs COVER+PP2, ≤ +.01 | O +.0118 (4/20) | **R3 FAIL** |
| R3 | same, other worlds | S2 +.008, REV −.014, S1 −.010, L .000, Q −.072, Q0 −.095, QS −.018 | ok |

**Verdict:** COVER+DC+DQ is **not confirmed** (R2 fails). COVER+DQ is **not confirmed safe** (R3 misses its +.01
bound by .002 in O).

**Descriptive, no rule:**
- The S2/O failure of COVER+DC+DQ has two parts:
  - 2 blow-up seeds per world under PP2 (+1.25, +4.8), at the tuned server point (1.0, 0.5). The other arms were
    tuned to (0.3, 0.9).
  - A systematic cost: median +.020 (S2) and +.016 (O); +.006 on the plain iterate.
- The large gains replicate: Q0 −.13, Q −.05, REV −.05, S1 −.01 vs COVER+DC.

### 8.2 M0-DQ, block 7400
Output: `swarm/dq/out/conf7400{.txt,_rules.txt,_hashes.txt}`.

**The sanity check S0 failed, so by the preregistration this run is invalid and is not interpreted.**
- At m = ∞, EBDFC-K0.4-DQZ (PP2) printed 0.007597 against EBDFC-K0.4's 0.007599. That is a 2.6e-4 relative
  difference. Plain values and COVER-DQ were identical.
- The likely cause is rounding in the w* path (all v equal, so w* = π only up to floating point), amplified by the
  dynamics. The criterion "printed values identical" was stricter than the numerics.

**Recorded for completeness, not interpreted:**

| Rule | Result | Verdict |
|---|---|---|
| M1 | X small step 1.078 [edge], H small step 1.104 [edge]; all other worlds ≤ .998 | FAIL |
| M2 | .878 [edge] | PASS |
| M3 | X sn 1.009; X small step 1.069; H small step 1.118 [edge] | FAIL |
| M4 | .72 / .70 / .45 | PASS |

M1 and M3 would fail even with S0 waived, through the X/H small-step worlds, which were not in the dev block.

### 8.3 What stands
- Confirmed (R1): the gain under quantity skew, about −.05 to −.13 xent vs COVER+DC.
- Not confirmed: safety elsewhere. COVER+DC+DQ has PP2 blow-ups and a small systematic cost in the unique-domain
  worlds. In M0, DQ loses at small step in X/H.
- Untested, dev only, as before: a τ̂² floor or heteroscedastic τ_k², and DQ without PP2.
