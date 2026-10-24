# 07 — The coverage floor: what no aggregation rule can fix, and two ways around it

**Why this note exists.** After E14–E19, no *aggregation rule* (CHORUS, IPW, doubly robust, offset-corrected) beats
FedNova + a tuned server optimizer without a trade-off. The sweep logs in `01_research/sweep/` and the kill tests
K1/K6/K10 point elsewhere. Weak devices only train the top layers, so **the lower-layer adapters never see their
data**, and no server rule can repair that from lower-layer reports alone. This note proves that limit and gives
the two exits:
- **coverage**: same compute, spent on full-depth steps;
- **cross-block borrowing**: no extra compute, because the weak device's *top-layer* report predicts its lower-layer
  gradient.

Status tags: **[proved]**, **[numerically verified]** (`code/check_07_coverage.py`), **[measured]** (small net),
**[conjecture]**.

---

## 7.1 Setup
Blocks b = 1…B (adapter B-blocks of FFA-LoRA, or the r×r cores here), ordered bottom to top; t = top block.
Client k trains the blocks `C_k = {b ≥ ℓ_k}`; a weak device has ℓ_k = t. For block b, the **covering set** is
`N_b = {k : b ∈ C_k}` with `n_b = |N_b|`, and its complement is `Out_b`, with `Π_out = Σ_{k∈Out_b} π_k`.
The target direction is `g_{π,b}(θ) = Σ_k π_k g_{k,b}(θ)`, where `g_{k,b} = ∇_b F_k`.

**Random-effects model (A4 of `03`, per block, now joint across blocks).**
`g_{k,b} = μ_b + β_{k,b}`. The client offsets `β_k = (β_{k,1}, …, β_{k,B})` are independent across clients, with
mean 0 and joint covariance Σ, whose blocks are `Σ_{bb'}`, shared by all clients. Write `τ_b² = tr Σ_{bb}/D_b`.

**Coverage-restricted aggregator.** The block-b update at round t is a measurable function of the block-b reports
up to round t, i.e. of `{y_{k,b,s} : k ∈ N_b, s ≤ t}`. Every method in this project except CK is coverage-restricted:
FedAvg, FedNova, MIFA, FedVARP, CHORUS, IPW/DR and OFS. So is any per-block server optimizer applied after them
(heavy-ball momentum, Adam), since it acts coordinate-wise on the block's own pseudo-gradient.

**Scope of the class, stated precisely (WP4, 2026-10-24).** The information structure is fixed by the *allocation*:
client k reports block b only if b ∈ C_k. A rule is in the class 𝒞_cov if, for every b and t, its block-b update is
measurable with respect to `σ(y_{k,b,s} : k ∈ N_b, s ≤ t) ∨ σ(ξ)`, where ξ is randomness independent of all offsets
(the server's own coins, a public dataset unrelated to the clients). The class contains:
- FedAvg, FedProx and FedNova aggregation, with any weights;
- MIFA, FedVARP and FedAU-type memory and reweighting, and SCAFFOLD's server-side control variates kept per block;
- CHORUS, IPW/DR and OFS;
- any coordinate-wise or per-block server optimizer (heavy ball, Nesterov, Adam, Yogi, Adagrad), per-layer trust ratios
  (LAMB) and per-block clipping.

It does **not** contain:
- (i) rules that couple blocks through the reports, such as cross-block borrowing (CK) or global-norm clipping;
- (ii) anything that changes the allocation `C_k`, such as deep coverage, rolling sub-model windows (FedRolex) or random
  depth allocation (FedRA);
- (iii) rules that receive other information about a weak client's lower blocks, such as function-space distillation
  from its soft labels (FedRevive, our CHORUS-fs) or zero-order probes of the lower blocks.

Theorem 7.1′ below shows that (i) gains *only* through cross-block correlation Σ_{bt}. (ii) and (iii) escape by
observing more.

## 7.2 Theorem 7.1 (coverage floor) [proved; numerically verified [1]]
Under the model, with a flat prior on μ_b, **any** coverage-restricted estimator ĝ_b of g_{π,b} satisfies

```
E‖ĝ_b − g_{π,b}‖²  ≥  D_b τ_b² ( Σ_{k∈Out_b} π_k²  +  Π_out² / n_b ),
```

even with infinitely many noiseless reports from every covering client. The bound is attained by
`ĝ_b = Σ_{k∈N_b} π_k g_{k,b} + Π_out · ḡ_{N_b}` (with ḡ the plain mean over N_b) when Σ_{bb} is isotropic.

*Proof.* Noiseless reports reveal at most `{g_{k,b} : k ∈ N_b}`. Extra noise or staleness can only coarsen this
σ-field, and conditioning on a coarser σ-field cannot lower the Bayes risk. Split
`g_{π,b} = Σ_{N_b} π_k g_{k,b} + Π_out μ_b + Σ_{Out_b} π_k β_{k,b}`. The first term is known. The offsets of
the Out clients are independent of everything observed: under the Gaussian model these are exact independence
statements, and in general they hold for the best linear predictor, mean 0 and covariance Σ_{bb}. So their best
predictor is 0, with risk `Σ_{Out}π_k² tr Σ_{bb}`. The common part: given `g_{k,b} = μ_b + β_{k,b}` for k ∈ N_b
and a flat prior, `E[μ_b | ·] = ḡ_{N_b}` (GLS with equal covariances) with error covariance Σ_{bb}/n_b. Its risk
is `Π_out² tr Σ_{bb}/n_b`. The two errors are independent, so the risks add. ∎

**Corollary 7.1a (the strong baseline provably keeps the floor).** FedNova + heavy-ball momentum (or + server Adam)
with top-only weak devices is coverage-restricted. Its block-b error is at least the floor at every round, for
every (η_s, β), and the floor does not shrink with T, local steps, batch size or the momentum horizon. Its
renormalised block estimate `Σ_{N_b} π_k g_{k,b}/Π_{N_b}` pays

```
D_b τ_b² ( Σ_{Out} π_k² + Π_out² Σ_{N_b}(π_k/Π_{N_b})² )   ≥   floor        ([1b]: Σ x_k² ≥ 1/n for Σ x_k = 1).
```

In dynamics terms, its expected block-b direction is `Σ_{N_b} (π_k/Π_{N_b}) ∇_b F_k`. Any limit point θ° therefore
satisfies `∇_b F_π(θ°) = Π_out (∇_b F_{Out}(θ°) − ∇_b F_{N_b}(θ°))` in the lower blocks: generically nonzero. FedNova
converges to a stationary point of a *different* objective in the blocks the weak devices cannot reach. This
complements EmbracingFL (Lee et al. 2024), which proves an *upper* bound containing such a floor for its own
method only.

**Proposition 7.6 (the floor in loss units, at the fixed point) [proved under the stated smoothness/PL assumptions;
WP3b: identity holds approximately (cos 0.66–0.92), but the training-set slack does not predict the realised gain, since
it is dominated by optimisation backlog; see WORKLOG].** Take the mean field of FedNova with top-only weak devices: for each lower block b the expected
direction is `∇_b F_N(θ) = Σ_{N_b} w_k ∇_b F_k(θ)`, with w = π renormalised over N_b. (With random availability,
w_k ∝ π_k ρ_k: Thm 2 of `02`.) At any fixed point θ° of this mean field, `∇_b F_N(θ°) = 0`, hence exactly

```
∇_b F_π(θ°) = Π_out,b · ∇_b F_Out(θ°),        F_Out = Σ_{Out_b} π_k F_k / Π_out,b .
```

Suppose F_π, viewed as a function of the lower blocks alone (other blocks held at θ°), is L-smooth and bounded below.
Then the **lower-block slack**, `Δ_low(θ°) := F_π(θ°) − inf_{θ_low} F_π(θ°_top, θ_low)`, satisfies

```
Π_out² ‖∇_low F_Out(θ°)‖² / (2L)   ≤   Δ_low(θ°)   ≤   Π_out² ‖∇_low F_Out(θ°)‖² / (2μ)     (the upper bound if PL with μ)
```

*Proof.* The identity follows from `F_π = Π_N F_N + Π_out F_Out` and `∇F_N(θ°) = 0`. The lower bound is the descent
lemma, `inf F ≤ F(θ − ∇F/L) ≤ F(θ) − ‖∇F‖²/(2L)`; the upper bound is the PL inequality. ∎ Reading: top-only
FedNova stops at a point where re-fitting only the lower layers to the full objective would still gain at least
`Π_out²‖∇F_Out‖²/(2L)` nats. Under the random-effects model, `E‖∇_low F_Out‖²` is the offset part of Thm 7.1 divided
by Π_out². Coverage (every client in N_b) makes the identity read `∇_b F_π(θ°) = 0`, so the slack vanishes at its
fixed point. **Measurable on any deployment:** Δ_low and the stationarity gap can be computed wherever F_π can be
evaluated, i.e. on the testbed and on held-out client data.

**Theorem 7.1′ (the floor for every rule, given the allocation) [proved; numerically verified [6]].** Same Gaussian
model, μ_t known (the case most favourable to the rule). Then **any** estimator ĝ_b, measurable in *all* reports of all
blocks, satisfies

```
E‖ĝ_b − g_{π,b}‖²  ≥  Σ_{k∈Out_b} π_k² · tr(Σ_{bb} − Σ_{bt} Σ_{tt}^+ Σ_{tb}),
```

and CK with the oracle map attains it (Thm 7.2). In particular, if Σ_{bt} = 0 (lower and top offsets uncorrelated), no
rule of any kind beats the offset part `Σ_Out π_k² tr Σ_{bb}` of Thm 7.1. Cross-block rules (class (i) above) gain
exactly the factor (1 − R_b²) and nothing more.
*Proof.* Total variance: `Var(g_{π,b} | obs) ⪰ E[Var(g_{π,b} | obs, μ_b, {β_{j,b}}_{j∈N_b}) | obs]`. Given the
conditioning set, `g_{π,b}` equals a known quantity plus `Σ_{Out} π_k β_{k,b}`. Out clients' offsets are independent
across clients and independent of everything else except their own top offsets, which are observed when μ_t is known.
So the inner variance is `Σ_Out π_k² Σ_{b|t}` (Gaussian conditioning, Schur complement), and the Bayes risk is at least
its trace. ∎ Check [6] fits nonlinear predictors (polynomial and tanh features, 200k samples): none goes below
`tr Σ_{b|t}`.

**A natural rule that escapes Thm 7.1 (so the theorem is not vacuous):** CK (class (i)) whenever Σ_{bt} ≠ 0, and deep
coverage (class (ii)) always. **A natural rule that looks like an escape but is not:** global-norm clipping on the
server. It is formally outside 𝒞_cov, but the bound in Thm 7.1′ still applies to it. A scalar shared across blocks
carries no information about Out clients' lower-block offsets beyond what Σ_{bt} carries.

**What is new relative to known impossibilities.** SA-FL (Yang et al., ICML'24) shows that a client that *never*
participates is unlearnable. Here the weak client *does* participate, in the top block. Theorem 7.1 is a
block-level statement about rules that discard that cross-block information, and Theorem 7.2 shows the
information is worth something.

## 7.3 Theorem 7.2 (cross-block borrowing) [proved for known Σ; numerically verified [2], [2b]]
Let a weak client k ∈ Out_b report its top block, so its offset `β_{k,t}` is observable in the limit of many
rounds. Assume μ_b is known, to isolate the offset term; the μ-estimation term `Π_out² tr Σ_{bb}/n_b` of Thm 7.1 is
unchanged by borrowing. Predicting `β̂_{k,b} = A_b β_{k,t}` with `A_b = Σ_{bt} Σ_{tt}^+` gives

```
E‖Σ_{Out} π_k (β̂_{k,b} − β_{k,b})‖²  =  Σ_{Out} π_k² · tr(Σ_{bb} − Σ_{bt} Σ_{tt}^+ Σ_{tb})  =  (1 − R_b²) · [offset part of the floor],
R_b² := tr(Σ_{bt} Σ_{tt}^+ Σ_{tb}) / tr Σ_{bb}.
```

This is the minimum over all predictors that are measurable in the top-block reports (Gaussian case), and over
all linear predictors in general. No rule can do better from the same reports, so the bound is tight.

*Proof.* Standard Gaussian conditioning: `E[β_{k,b} | β_{k,t}] = Σ_{bt}Σ_{tt}^+ β_{k,t}`, with conditional
covariance the Schur complement. Offsets are independent across clients, so the errors are too, and the risk is
the π²-weighted sum. Optimality among linear A: `E‖β_b − Aβ_t‖² = tr Σ_{bb} − 2tr(AΣ_{tb}) + tr(AΣ_{tt}Aᵀ)` is
convex in A with minimiser `Σ_{bt}Σ_{tt}^+` ([2b]). ∎

**Plug-in.** A_b is unknown. The server estimates it by ridge regression, using the clients that cover both
blocks as samples of (β_t, β_b) pairs: `Â_b = Z(XᵀX + λI)^{-1}Xᵀ` in dual form, with X, Z the stacked offset
estimates. When client heterogeneity is low-rank (rank r), a few clients suffice once n ≳ r ([2c]).
**[measured]** On the small net (K6), with only 3 fitting clients, `1 − R²` was 0.09–0.19 for client 4
(0.13–0.28 on fresh draws from its domain). So borrowing removes **72–91 %** of the offset floor at zero device
cost.

**Proposition 7.4 (finite-n plug-in borrowing) [proved by reduction to a classical result; numerically verified [5a],
[5b]].** Rank-r heterogeneity: top offsets `x = Φu` with Φ ∈ ℝ^{D_t×r} of orthonormal columns, `u ~ N(0, I_r)`, and
`z = Bu + e`, `e ~ N(0, Σ_e)` independent (so `tr Σ_bb = ‖B‖_F² + tr Σ_e`, `1 − R² = tr Σ_e / tr Σ_bb`). The server fits
the minimum-norm least-squares map `Â = Z X^+` on n fitting clients (no knowledge of Φ or r) and predicts a new weak
client's block offset as `Â x₀`. Its risk is

```
n ≥ r + 2:   E‖z₀ − Âx₀‖²  =  (1 − R²) tr Σ_bb · (n − 1)/(n − r − 1)  =  (1 − R²)(1 + r/(n − r − 1)) tr Σ_bb
n ≤ r − 2:   E‖z₀ − Âx₀‖²  =  ‖B‖_F² (1 − n/r)  +  tr Σ_e (r − 1)/(r − n − 1)
r − 1 ≤ n ≤ r + 1:  +∞  (interpolation peak)
```

*Proof.* For n ≥ r, `X = ΦU` with U of full row rank, so `X^+ x₀ = U^+ u₀`: the min-norm map is OLS in the latent
coordinates, found automatically. Then `z₀ − Âx₀ = e₀ − E Uᵀ(UUᵀ)^{-1} u₀`, and `E[(UUᵀ)^{-1}] = I_r/(n−r−1)` (inverse
Wishart) gives the first line. The case n ≤ r − 2 is Belkin, Hsu and Xu (2020, Thm 1) with p = r features.
Rotation invariance gives `E P_U = (n/r)I`, and `E (UᵀU)^{-1} = I_n/(r−n−1)` handles the noise term. ∎ The first line is
the conjectured form `(1 − R²)(1 + O(r/n))`, now exact. **Consequence (the guard):** for n ≥ r + 2, borrowing beats not
borrowing iff `R² > r/(n − 1)` ([5b], 2000 random cases, 0 mismatches). The server knows neither r nor R². Leave-one-
client-out cross-fitting estimates the out-of-sample risk with n − 1 fitting clients, so "**cross-fitted R² > 0**" is the
finite-sample version of this test. It is slightly conservative, because the risk falls with n. **[conjecture, not
proved]:** with noisy top offsets (x not exactly rank r), ridge rather than min-norm is needed, and the same guard still
applies.

## 7.4 Proposition 7.3 (coverage at equal compute) [proved, elementary; numerically verified [3]]
A weak client with budget for s top-only steps per round can instead run s/2 full-depth steps (backprop to the bottom
costs ≈ 2× here: 12.5k vs 6.2k MAC/sample). Suppose the server averages each block over an effective sample of R
rounds (EMA/momentum: R = (1+β)/(1−β); memory: rounds since the last report). Per-round noise variances are
v_top/s and v_low/s for a full step budget. The weak client's stationary contribution to the error, divided by π_k², is

```
top-only:  D_low τ_low²  +  D_top v_top/(sR)            (bias: never averages out)
full:      2 (D_low v_low + D_top v_top)/(sR)           (noise only)
⇒ full depth is better iff  R  >  R* := (2 D_low v_low + D_top v_top) / (s D_low τ_low²).
```

Any averaging horizon beyond R* makes coverage strictly better. **[measured]** K1: F_π −0.09 to −0.13 nats in
every world, 9–10/10 seeds, at equal FLOPs.

**Correction (2026-10-24).** The 2026-10-22 text said "momentum makes R large, so the strong baseline itself is what
makes the reallocation worthwhile", and set R = (1+β)/(1−β). That is the effective sample size of an EMA of the
*direction* at a frozen θ. It is not the horizon that governs the *parameter* error under feedback. The correct
statement for the server we actually run is Prop 7.5.

**Proposition 7.5 (heavy-ball server: the meaning of R, and the crossover) [proved; numerically verified [4a]–[4c]].**
Our server is FedAvgM-style: `buf = β buf + Δ, θ += η_s buf`, with `Δ = −η τ_eff ĝ`. This is heavy ball
`θ_{t+1} = θ_t − α ĝ_t + β(θ_t − θ_{t−1})` with `α = η_s η τ_eff`. Take a block with locally quadratic F_π (curvature h
along a direction), and an aggregated direction `ĝ_t = ∇F_π(θ_t) + b + ξ_t` with constant bias b (the coverage error)
and iid noise of variance σ². For `0 < αh < 2(1+β)`, the stationary law has

```
mean  θ* − b/h                                      (the bias shift: independent of α and β)
E(θ − θ*)²  =  b²/h²  +  σ² · α(1+β) / ( h (1−β)(2(1+β) − αh) )   =:  (1/h²) ( b² + σ²/R_HB ),
R_HB  =  (1−β)(2(1+β) − αh) / (αh(1+β))   ≈   2/(α_eff h),    α_eff = α/(1−β).
```

*Proof.* The fixed point of the mean recursion is `θ* − b/h`. The fluctuation `y_t` obeys the AR(2)
`y_{t+1} = (1+β−αh) y_t − β y_{t−1} − α ξ_t`. This is stable iff `|β| < 1` and `0 < αh < 2(1+β)`. The AR(2)
stationary variance `γ₀ = (1−φ₂)σ_ε² / ((1+φ₂)((1−φ₂)² − φ₁²))`, with `φ₁ = 1+β−αh`, `φ₂ = −β` and `σ_ε² = α²σ²`, gives
the formula. ∎ (S11 found the formula only as approximations in the ML papers checked; the derivation above is
standard time-series algebra and is checked to ≤ 0.2 % by [4a].)

Plugging both arms of Prop 7.3 into this law, every term is divided by the same h². **Full depth wins iff
R_HB > R\* = (2 D_low v_low + D_top v_top)/(s D_low τ_low²)**, the same R* as before. Check [4c] shows the switch on both
sides, R_HB from 2 to 100, with β ∈ {0, 0.5, 0.9}. What sets R_HB:
- **A small effective server step α_eff h**, not momentum as such. At fixed α_eff, R_HB ≤ 2/(α_eff h) for every β
  ([4b]). At fixed raw step α, more momentum *shortens* the horizon by the factor (1 − β).
- **Learning-rate decay.** Our local step decays as η/(1 + t/60), so R_HB grows during training. Late in training
  coverage is always the better allocation whenever τ_low² > 0.

Revised reading of K1/C1: the reallocation pays because the effective step is small late in training. The
tuned (η_s, β) = (0.1, 0.9) has α_eff equal to plain FedNova's (η_s/(1 − β) = 1). **[proved]** for the quadratic model;
on the net, **[heuristic]**.

## 7.5 Protocol (PEFT + Flower) and overhead
- **Coverage ("deep").** The server's `configure_train` sends each weak device `{lowest_layer: 0, local_steps:
  ⌊s/2⌋}` instead of `{lowest_layer: t, local_steps: s}`. In PEFT, all FFA-LoRA B-blocks become trainable on that
  client. Uplink grows from the top block to all blocks (FFA-LoRA: m·r floats per block). Device compute is
  unchanged by construction. Device **memory** for activations grows to full depth. Where memory, not FLOPs, is
  the binding constraint, use activation checkpointing (≈ +1 forward) or the borrowing route instead.
- **Borrowing (CK).** Server-only. Uplink is unchanged (weak devices already send the top block). Server memory:
  one offset per (client, block), `K·Σ_b D_b` floats, the same as MIFA. Server compute per lower block per round:
  one n×n solve and one `D_b × D_t` product per weak client. In a Flower `Strategy.aggregate_train`, about 40 lines
  (`code/kill/k10_offset.py::ofs_plugin(ck=True)` is the reference).

## 7.6 Limits (honest)
- Thm 7.1 is a statement about the *random-effects* model. If lower-layer offsets are tiny (τ_low² ≈ 0), the floor
  is tiny and so is the gain. On the small net, the gain is large in F_π (K1) but small in worst-client accuracy.
- Borrowing hurt in REV (K10). There the "weak" devices are the data-rich clients, so predicting their lower blocks
  replaces real coverage by others with an imperfect prediction. The cross-fitted guard of Prop 7.4 is implemented in
  `kill/k10_offset.py` and `kill/wp2_scheme.py`; its test is WP2a in WORKLOG.
- Covered now: the finite-n plug-in (Prop 7.4, exact for rank-r Gaussian offsets). Still not covered by any proof: the
  interaction of borrowing with the μ-estimation term, noisy top offsets, and nonstationarity (Σ changes as θ moves).
- Departure of a unique client (world L, D1 in WORKLOG): after it leaves, it is Out in *every* allocation, so the floor
  for its offset cannot be removed by coverage. Covering the remaining weak clients can even move the lower blocks
  *away* from it, when their offsets point the other way.
- Gradient heterogeneity is not where the client shift sits in parameter space. On the deeper net (WP3), a shift placed
  *only in the top layers* (world W0_0.4) creates lower-block τ_low² as large as a mid-size lower-layer shift (start
  5.0e-3, end 8.7e-4), because label differences backpropagate through every layer. Yet coverage gains nothing there
  (G = +0.003). That part of τ_low² is not something re-fitting the lower layers can remove. τ_low² therefore predicts
  the gain only roughly (Spearman 0.81 over 8 worlds; 0.96 without W0_0.4). The lower-block slack Δ_low of Prop 7.6 was tried as a
  sharper measure and failed (WP3b: it is about the same in every world, IID included). (A 2026-10-24 pilot note, made under a world
  calibration later discarded, said start-point τ_low² "barely moves" with the lower-layer dose. In the final worlds it
  rises 2.7× from dose 0 to 0.6. Corrected here.)
