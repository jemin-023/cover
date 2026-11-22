# Can a Bayesian server beat the coverage floor? Loophole map, Bayesian rules, M0 evidence

Session 2026-11-21 (opus-high).
- Everything here is exploratory: seeds 6000/6001 and 6100/6101, not pre-registered, not refereed.
- No prior-art search was done. Most of Part A is textbook Bayesian decision theory applied to our setting. Nothing here should be called novel before a primary-source check.

Status tags: **[proved]**, **[numerically verified]** (script named), **[exploratory M0]** (literal Monte Carlo).

Files (all in `swarm/bayes/`):
- `bsim.py`: qsim generalised to D coordinates per super-block, plus the Bayesian rules. At D=1 it reproduces `swarm/conductor2/qsim.py` to 1e-12 (`selftest`).
- `checks_loopholes.py` → `checks_loopholes.out` (24/24) and `checks_WB1.out` (8/8).
- `exp1.py` (one tuned arm per call; 52-point (η_s, β) grid for every arm: η_s 0.007–0.75, β ∈ {0, .5, .8, .9}; all reported optima interior), launched via `runjobs.sh` / `runfresh.sh` under `tools/memguard.sh`. `tab.py` tabulates.
- Outputs: `exp1_base.out`, `exp1_rob_cross.out`, `exp1_weights.out`, `exp1_gate_baw.out`, `exp1_baw_rob.out`, `exp1_fresh6100.out`.
- Diagnostics: `diag_V.out`, `diag_gate.out`, `diag_baw.out`. Log: `NOTES.md`.

## 0. Verdict
1. **No Bayesian server gets below the floor with no extra information.** Thm 7.1(a), 7.1s, 7.1′ and B.1 *are* Bayes risks under their laws. A wrong prior only adds error (A0). No mathematical error was found; two wording qualifiers are listed in §A.8.
2. **Every escape is a failure of one assumption: mean-independence** of the hidden offsets from what the server sees. Part A gives the best Bayes risk per channel and whether weak devices here can supply that information.
3. **Two structural escapes are total in principle:**
   - **label shift:** the top block reveals the label histogram, which fixes the lower gradient (A5);
   - **deep linear nets:** top-only gradients along a moving trajectory identify the lower gradient (A4).

   Neither fits GPT-2 LM domains (D2: unseen-domain residual ≥ 0.91; LoRA's invisible part is not constant).
4. **Bayesian methods help COVER/EB-DFC's actual error, not the floor:**
   - Pooling the heterogeneity hyperparameter over a block's coordinates cuts EB-DFC's S1 loss from 1.06× to 1.01× COVER. That matches knowing τ² exactly.
   - Bias-aware precision weights (Prop W, R=10) beat EB-DFC in X, H and S1 (0.96–0.97×, 0.92–0.93×, 0.53–0.54×), on two seed blocks.
   - Full hyperpriors (BMA/HB), Kalman memory and the allocation gate add nothing.
5. **Recommendation:**
   - Adopt per-block pooled τ̂² (with the K/(K−1) correction) in EB-DFC now.
   - Pre-register the Prop W weights as an augmentation of EB-DFC, with three caveats:
     - a fixed horizon R loses 4–8 % at h=0.2;
     - aggregation weight concentrates on the 40-step client in IID-like worlds (43 %);
     - R was selected on the same seeds.

## Part A — the loophole map

### A.0 Theorem A0 (information is the only currency) [proved; verified L0]
Let P be the true law of the unknown U (S = Σ_{Out} π_k β_{k,b}, or g_{π,b}) and of everything the server sees, Y. For any measurable f, including the posterior mean under any prior Q:
`E_P‖U − f(Y)‖² = E_P tr Cov_P(U|Y) + E_P‖f(Y) − E_P[U|Y]‖²`.
- (a) A misspecified Bayesian pays the floor plus its posterior-mean error (L0: Monte-Carlo 0.4508 ≈ 0.36 + 0.09 = 0.45).
- (b) Extra information Y′ lowers the floor by exactly E‖E[U|Y,Y′] − E[U|Y]‖². The gain is zero iff the conditional mean is unchanged.
- (c) With U = A(Y) + S and A known, inf_f risk = Var S iff E[S|Y] = E S a.s. (mean-independence). For linear f, the condition is Cov(S, Y) = 0.

*Proof.* L² projection: the cross term has zero conditional mean. (b) and (c) apply the same identity. ∎

**Consequence.** Thm 7.1(a) is the case Y ⫫ S; 7.1′ and B.1 are E tr Cov(U|Y) under their laws. So "Bayes beats the floor with no information" is impossible. A Bayesian beats a floor only if:
1. the true law has more dependence than the floor's model (A.1–A.6), and the server has a model to exploit it;
2. the floor is minimax rather than Bayes (the 7.1(b) mean term, A.7); or
3. by per-realisation luck. A prior concentrated near the five fixed GPT-2 domains *is* information. This is B.1's A5 side channel, e.g. tuning on held-out F_π.

### A.1 Cross-block correlation (known: 07 Thm 7.1′/7.2)
- Best Bayes risk (Gaussian, means known): Σ_Out π_k² tr Σ_{b|t}; CK attains it.
- Realistic within a domain only. D2: within 0.08–0.17, unseen ≥ 0.91. In world X every weak client is lower-unseen (B.1-U).

### A.2 Theorem A2: hierarchical domain prior [proved; verified L2]
Model: β_k = γ_{d(k)} + η_k, with γ_d ~ N(0, Γ) and η_k ~ N(0, Σ_η) independent, means known. The weak client k reports its top block; n_d strong clients of its domain report everything (noiseless). Then
`Cov(β_{k,b}|obs) = Schur_t(P_n + Σ_η)`, where `P_n = Γ − Γ(Γ+Σ_η/n_d)⁻¹Γ` and `Schur_t(C) = C_bb − C_bt C_tt⁻¹ C_tb`.
- The floor is the π²-weighted sum (use the joint conditional for several weak clients in one domain).
- It falls monotonically from the unseen value tr Schur_t(Γ+Σ_η) to the within-domain value tr Schur_t(Σ_η).

*Proof.* γ̄ of the strong clients is sufficient for γ_d. Gaussian conditioning on it, then on the top block, gives the Schur complement. Loewner monotonicity gives the ordering. ∎

L2: Monte Carlo matches the formula within 0.2 % for n_d = 0, 1, 3, 10; r goes from 0.859 to 0.369.

Realistic only with same-domain strong clients and known (or inferred) membership. GPT-2 X has 5 clients in 5 domains, so the gain is 0. Under COVER the question does not arise.

### A.3 Theorem A3: temporal persistence [proved; verified L3]
- (a) If client k never reports block b and that block's path is mean-independent of all observations, persistence buys nothing. This is 7.1s/7.1′ at every round.
- (b) With one lower report Δ rounds ago (noise v) and AR(1) offsets (ρ, τ²): `Var = τ² − ρ^{2Δ}τ⁴/(τ²+v)`.
- (c) With a report every m rounds, the steady state is the fixed point of `P₋ = ρ^{2m}P₊ + (1−ρ^{2m})τ²`, `P₊ = P₋v/(P₋+v)`.

Realistic only through probes or departure. Probe-and-predict's best setting in exact M0 was ε = 1, i.e. COVER plus memory (review_C.4). ρ on GPT-2 is unmeasured.

### A.4 The trajectory leak
- (a) Linear tilts: nothing (7.1′).
- (b) Random visible curvature: B.1-H.
- (c) General losses: the floor is E tr Cov(Σ π_k∇ψ_k | visible fields), with ψ_k the invisible part of Lemma B1.1.

**Theorem A4 (deep linear nets)** [(i) proved; (ii) verified L4]. Model: F_k = ½E_k‖W₂W₁x − y‖².
- (i) ψ_k is constant, so the top-gradient field determines ∇_{W₁}F_k everywhere, with no prior.
  *Proof.* The difference of two clients' losses is a polynomial ψ(W₁) by Lemma B1.1. At W₂ = 0 it is constant. ∎
- (ii) Both gradients are linear in (Σ_k, C_k).
  - With d=5, m=2, o=3: 12 trajectory points with W₁ moving leave an unexplained fraction of 2e-15 (exact recovery).
  - With W₁ frozen (12 points): 0.71. The leak needs the lower block to move, which strong clients ensure in top-only FL.
  - FFA-LoRA rank 1 (gradients with respect to B only): 5 points give 1.5e-15.

Not realistic here:
- LoRA's ψ_k(θ_ℓ) = F_k(θ_ℓ, θ_t⁰) depends on the client.
- The unknowns (~10⁶ per layer at d=768) face one noisy top report per round.
- D2 measured at a single θ only.

A cheap test: regress lower offsets on top offsets at several iterates, held-out domain.

### A.5 Side information
**Theorem A5 (label shift)** [proved; verified L5]. If D_k = p_k(y)P(x|y), then g_k(θ) = Σ_y p_k(y)G_y(θ). If M_t = [G_{y,t}] has rank C, then `g_{k,b} = M_bM_t⁺g_{k,t}` exactly: floor 0, and the cross-block map does not depend on the domain, so CK transfers to unseen domains. *Proof:* linearity of expectation. ∎
- L5 (2-layer tanh net, Dirichlet(0.5) label skew, NNLS): r = 0.0006. Covariate-shift control: r = 0.69.
- Realistic for label-skew classification; not for GPT-2 LM, which D2 contradicts.

Other side information:
- Metadata → A2.
- Public data independent of the clients: μ term only (A0(c)).
- Soft labels from a top-only-trained client are a function of its top transcript, so they add nothing (A0(b)). Only messages computed from the client's own data are new information (class (iii)).

### A.6 Proposition A6: non-Gaussian structure [proved; verified L0c, 07 [1d]]
- (a) The offset part needs only mean-independence. Heavy tails, skew and scale coupling z = ‖x‖w give nothing: the residual of a rich nonlinear predictor stays at 1.0008 = Var z.
- (b) Mean term: the Gaussian is least favourable (Fisher information ≥ 1/σ²), so non-Gaussianity can only lower it ([1d]: 0.0425 < 0.05).
- (c) A nonlinear E[β_b|β_t] beats the Schur number. Example: Cov(x, z) = 0, so the linear floor is 1.1, while the Bayes risk is 0.1.

(c) is untested on GPT-2: D2 used ridge regression and did not retain the sufficient statistics.

### A.7 Proposition A7: a prior on μ [proved; verified L7]
- Bayes risk of the mean term: D Π_out²τ²s₀²/(τ² + n s₀²) < D Π_out²τ²/n.
- The offset part is unchanged.
- The Bayes rule's risk at μ = 3 is 0.250, above the minimax 0.053, so 7.1(b)'s sup statement stands.
- In the GPT-2 top-only configuration the mean term is 0.053 against an offset part of 0.08: at most 40 % of 7.1(b), 0 % of 7.1′/B.1.

### A.8 Errors?
No mathematical error in 7.1(a), (b), 7.1s, 7.1′, 7.2 or B.1. Qualifiers:
1. 7.1′'s "cross-block rules gain exactly (1−R²) and nothing more" holds only under its Gaussian hypothesis (A6c).
2. 7.1(b) must not be quoted as a Bayes bound (A7).

Method-level finding: 08's τ̂² = max(0, Σπ(δ̂−δ̄)² − ΣπV) omits K/(K−1). Then E τ̂² ≈ ((K−1)/K)τ² − V/K, which is biased low and inconsistent as D → ∞. In table N at D=256 it is 1.10–1.21× the oracle at τ²/V = 0.1–0.3.

### A.9 Summary table

| channel | assumption that fails | best Bayes risk per Out client (÷π²) | needs | realistic here? |
|---|---|---|---|---|
| none | – | floor (A0) | – | – |
| cross-block | block-b ⫫ own top | tr Σ_{b\|t} | fitted map | within domain only |
| shared domains | independent across clients | tr Schur_t(P_n + Σ_η) | membership, same-domain strong clients | not in GPT-2 X |
| persistence | path ⫫ all observations | τ² − ρ^{2Δ}τ⁴/(τ²+v) | a past lower report | probes lost in M0 |
| trajectory | exogenous history | E Var(∇ψ\|visible); 0 for deep linear | many θ, a structural model | unmeasured, impractical |
| label shift | per-class structure | 0 | class-conditional gradients | classification yes, LM no |
| soft labels / public data | – | offset part unchanged | – | nothing |
| nonlinear dependence | linear conditional mean | E Var(β_b\|β_t) < Schur | a model | untested |
| prior on μ | minimax | mean term × n s₀²/(τ² + n s₀²) | a correct prior | ≤ 40 % of 7.1(b) |

## Part B — Bayesian rules that need no loophole

**Prop B1 (Kalman = EB-DFC memory)** [proved; verified checks_WB1].
- For a static offset with prior N(0, τ²) and iid N(0, s²) measurements, the posterior mean after n reports is λ_n·(running mean), with λ_n = τ²/(τ² + s²/n). That is EB-DFC with gain 1/n.
- A gain floor g equals the steady-state Kalman gain for local-level drift q = g²s²/(1−g). EB-DFC's V then understates the Kalman P by about a factor (2−g) when drift is real.
- M0: Kalman (q=0) matches EB-DFC to 4 digits in every world. **No gain.**

**Hyperprior shrinkage (HB / BMA = spike-and-slab over "IID vs heterogeneous").** The rule λ_k = E[τ²/(τ²+V_k) | data] minimises the posterior expected residual Σπ‖δ_k − d_k‖². Hyperprior: w₀δ₀ + (1−w₀)·Uniform on B = V̄/(V̄+τ²) (Morris).

**Theorem N1 [proved].** At τ² = 0 the residual risk of a rule is E[λ̂²‖ε‖²], which is > 0 unless λ̂ ≡ 0 a.s. So no data-driven correction is never worse than COVER. The achievable goal is a vanishing price.

**Prop N2 (pooling) [delta method; verified table N].** With D exchangeable coordinates per block, ν = D(K−1):
- the plug-in's excess over the oracle residual τ²V/(τ²+V) is ≈ 2V²/((τ²+V)ν);
- at τ² = 0 it is V/ν (positive part).
- Predicted 1.031× vs measured 1.032× (D=16, τ² = V). Real blocks have ν ~ 10⁵, so the price is negligible.

**Rule G (allocation gate) — Theorem G [proved].**
- The posterior-expected-loss gate is Bayes-optimal among gates using the same data (pointwise minimisation).
- If the gap L_T − L_C is monotone in τ² and the posterior has the monotone-likelihood-ratio property, the optimal gate is a threshold on τ̂² (Karlin).
- The plug-in threshold rule has regret ≤ κ σ_n sup_x xΦ̄(x) ≈ 0.17 κ σ_n, where σ_n ≈ √(2/ν)(τ²+V) and κ is the local slope of the loss gap.
- Under exchangeability no exploration is needed: strong clients reveal τ²_low.

**Rule G2 (weight gate):** after 10 rounds, π weights if pooled τ̂²_low ≥ 0.07, random-effects weights otherwise.

**Prop W (bias-aware precision weights) [proved; verified checks_WB1].**
- Model: corrected report_k = ∇F_π + r_k + ξ_k, with persistent residual r_k ~ (0, ρ²) and fresh noise s²/a_k averaged over a horizon of R rounds.
- min_{Σw=1} ρ²‖w − π‖² + Σ w_k² s²/(a_kR) gives `w_k = (π_kρ² + ν/2)/(ρ² + s²/(a_kR))`, with ν fixed by Σw = 1.
- Limits: ρ² → 0 gives sample weights (Gauss–Markov); R → ∞ gives π.
- Plug-in: ρ² = π-average of (1−λ)²τ̂² + λ²V.
- 08's random-effects weights are the R = 1 case, which overweights precision when the bias persists.

### B.results [exploratory M0; h=0.6, lr0=0.2, T=40]

**Base worlds, D=16, ratio to COVER** (`exp1_base.out`, `exp1_weights.out`, `exp1_gate_baw.out`):

| arm | X | H | S1 |
|---|---|---|---|
| COVER (absolute) | 0.01406 | 0.00615 | 0.00381 |
| top-only | 7.27 | 4.36 | 0.81 |
| EB-DFC (08, per-coordinate τ̂²) | 0.39 | 0.80 | 1.06 |
| EB-DFC, pooled τ̂² | 0.38 | 0.78 | 1.01 |
| EB-DFC, oracle τ² | 0.38 | 0.79 | 1.01 |
| BMA-pool / HB-pool | 0.38 / 0.38 | 0.79 / 0.79 | 1.02 / 1.03 |
| Kalman | 0.38 | 0.78 | 1.01 |
| random-effects weights (BMA-RE-pool) | 0.55 | 1.01 | 0.57 |
| COVER + sample weights (no DFC) | 7.20 | 4.42 | 0.59 |
| G2 weight gate | 0.38 | 0.79 | 0.63 |
| **Prop W, R=10** | **0.38** | **0.75** | **0.57** |
| Prop W, R=3 / R=30 | 0.42 / 0.37 | 0.82 / 0.74 | 0.56 / 0.61 |

D=1 (S=1500) gives the same picture:
- S1: EB-DFC 1.06, oracle τ² 1.01 (so ~78 % of the S1 gap is τ̂² noise), BMA 1.05, HB 1.09.
- X: EB-DFC 0.41.

`diag_V`: the tracked V matches the true memory MSE. The remaining ~1 % with oracle τ² is unexplained by Lemma T3.

**Fresh seeds 6100, D=16, S=300** (`exp1_fresh6100.out`), Prop W R=10 vs COVER / EB-DFC / top-only:

| world | vs COVER | vs EB-DFC | vs top-only |
|---|---|---|---|
| X | 0.37 | 0.96 | – |
| H | 0.73 | 0.92 | – |
| S1 | 0.56 | 0.53 | 0.68 |

G2 replicates too: 0.38 / 0.79 / 0.64 vs COVER.

**Robustness, D=16, S=300** (`exp1_rob_cross.out`, `exp1_gate_baw.out`, `exp1_baw_rob.out`), ratio to COVER:

| world | top-only | EB-DFC | BMA-pool | G2 | Prop W R=10 |
|---|---|---|---|---|---|
| X hhet=.7 | 4.62 | 0.17 | 0.18 | 0.18 | 0.17 |
| X h=.2 | 5.39 | 0.31 | 0.30 | 0.30 | 0.32 |
| H hhet=.7 | 3.67 | 0.48 | 0.49 | 0.49 | 0.46 |
| H h=.2 | 4.33 | 0.77 | 0.73 | 0.74 | 0.83 |
| S1 hhet=.7 | 0.99 | 1.04 | 1.02 | 0.97 | **0.71** |
| S1 h=.2 | 1.06 | 1.18 | 1.06 | 1.02 | **0.95** |

**Crossover sweep** (S1 with τ² × {1, 2, 4, 8, 16}):
- top-only beats the COVER family only below ×1.5;
- random-effects weights beat π weights up to ×4 and lose at ×8 (threshold τ²_c ≈ 0.07);
- random-effects beats top-only at every scale.

So the allocation gate is dominated.

**Caveats:**
1. **The S1 gain comes from sample weighting in an IID world.** Plain COVER with sample weights gets 0.59× in S1 (but 7.2× in X). The Bayesian content is *when* to precision-weight.
2. **R was chosen from {3, 10, 30} on seed 6000.** Seed 6100 replicates the result. The fixed R=10 loses 4–8 % to EB-DFC at h=0.2, consistent with R_HB ≈ 2/(α_eff h).
3. **Fairness.** Realised Prop-W weights (`diag_baw`): X [.27 .26 .23 .15 .10], S1 [.43 .29 .18 .07 .04]. The objective stays F_π through DFC decoupling (T4), but the 40-step client carries 43 % of the S1 aggregation weight.
4. **G2 threshold transfer is imperfect.** τ̂² is biased up early (median 0.025 vs 0.0126), hhet inflates it (random-effects weights chosen in only 16 % of S1-hhet worlds), and the gate picks random-effects weights at h=0.2, where they hurt.
5. **Model limits.** D=16 stands in for D_b ~ 3e4. M0 only: no small-net or GPT-2 runs. Prior-art check (random-effects meta-analysis weights, SCAFFOLD variants) not done.

## Verdict on EB-DFC
- **Replace** 08's plug-in with a per-block pooled, K/(K−1)-corrected τ̂². The pooled arm tested was the uncorrected version; the corrected one is untested in qsim.
- **Augment, not yet replace**, with Prop W weights. Fix R by a rule (e.g. R ∝ 1/(α_eff ĥ)) and resolve the fairness concern before a pre-registered screen on seeds ≥ 6200.
- **Do not adopt** BMA/HB hyperpriors, Kalman memory, or the allocation gate: no measurable gain.
- **Bayesian methods cannot lower the coverage floor itself.** Only coverage, or new information (domains, probes, side channels), does that.
