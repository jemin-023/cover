# 07 — The coverage floor: what no aggregation rule can fix, and two ways around it

**Why this note exists.** After E14–E19, no *aggregation rule* (CHORUS, IPW, doubly robust, offset-corrected) beats
FedNova + a tuned server optimizer without a trade-off. The sweep logs in `01_research/sweep/` and the kill tests
K1/K6/K10 point elsewhere. Weak devices only train the top layers, so **the lower-layer adapters never see their
data**. When the clients' differences are block-separable, no server rule can repair that from any reports, at any
round (Thm 7.1s). This note proves that limit, says where it stops holding (Remark 7.1b, Thm 7.1′), and gives
the two exits:
- **coverage**: same compute, spent on full-depth steps;
- **cross-block borrowing**: no extra compute, because the weak device's *top-layer* report predicts its lower-layer
  gradient.

Status tags: **[proved]**, **[numerically verified]** (`code/check_07_coverage.py`), **[measured]** (small net),
**[conjecture]**.

**Audit corrections (2026-10-25).** An independent audit (`AUDIT (2)/`, ledger IDs A07-*) found the earlier
Corollary 7.1a wrong and Theorems 7.1 and 7.1′ overstated; each finding was re-derived and reproduced before this
revision. Changed: Thm 7.1 is split into an offset part that holds for any estimator and a mean part that needs
Gaussian offsets; the new Thm 7.1s carries the floor through training under block-separable heterogeneity, and
Remark 7.1b keeps the audit's counterexample; Thm 7.1′ conditions on every block the client trains; the wording of
Thm 7.2 (mean term), Props 7.3, 7.5, 7.6 and the K6 paragraph is corrected. New checks [1d] and [7].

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
observing more. Being in 𝒞_cov is a barrier at a fixed θ. Across rounds it is not one by itself: θ_t depends on the
reports of every block, so later block-b reports can carry information about Out clients through curvature that
couples the blocks (Remark 7.1b). The results that hold through training (Thm 7.1s, 7.1′) therefore assume
block-separable heterogeneity or linear tilts, and the exogenous observation model stated below.

## 7.2 Theorem 7.1 (coverage floor, at a fixed θ) [proved; numerically verified [1a]–[1d]]
Fix θ and the allocation. Assume n_b≥1 (if no client reports, an unrestricted unknown mean has infinite minimax risk). Let ĝ_b be any estimator of g_{π,b} that is a measurable function of the covering clients'
block-b reports (any number of them, noisy or noiseless) and of randomness independent of the offsets.

**(a) Offset part, any distribution.** If the offsets are independent across clients with mean 0 and covariance
Σ_{bb}, then for every value of μ_b
```
E‖ĝ_b − g_{π,b}‖²  ≥  D_b τ_b² Σ_{k∈Out_b} π_k² .
```
**(b) With the mean, Gaussian offsets.** If the offsets are also Gaussian, then
```
sup_{μ_b} E‖ĝ_b − g_{π,b}‖²  ≥  D_b τ_b² ( Σ_{k∈Out_b} π_k²  +  Π_out² / n_b ),
```
even with infinitely many noiseless reports from every covering client. The same number is the posterior risk under a
flat prior on μ_b. For any common Σ_{bb}, it is attained by `ĝ_b = Σ_{k∈N_b} π_k g_{k,b} + Π_out · ḡ_{N_b}` (ḡ the
plain mean over N_b) with noiseless reports. Without Gaussianity, (b) holds for estimators that are linear in the
reports and unbiased for every μ_b (best linear unbiased), not for every estimator: in check [1d], with skewed
offsets, an unbiased nonlinear estimator of μ_b reaches 0.0425 against the floor 0.05 (offset part 0.04).

*Proof.* Split `g_{π,b} = Σ_{N_b} π_k g_{k,b} + Π_out μ_b + S`, with `S = Σ_{Out_b} π_k β_{k,b}`. The reports are
functions of the covering clients' gradients and of independent noise, so S is independent of (ĝ_b, {g_{k,b}}_{N_b})
and has mean 0. The cross term vanishes and
`E‖ĝ_b − g_{π,b}‖² = E‖ĝ_b − Σ_{N_b} π_k g_{k,b} − Π_out μ_b‖² + Σ_{Out} π_k² tr Σ_{bb}`, which gives (a). For (b),
extra noise or staleness only garbles the data, so take noiseless reports: n_b iid draws from N(μ_b, Σ_{bb}). The first
term is then the risk of estimating Π_out μ_b from them. The sample mean is minimax for a Gaussian location with known
covariance, with risk `Π_out² tr Σ_{bb}/n_b`. ∎

**Theorem 7.1s (the floor through training) [proved 2026-10-25; numerically verified [7]].** Let client k's loss be
`F_k(θ) = F(θ) + h_k(θ)` with F shared and a **block-separable** perturbation `h_k(θ) = Σ_b h_{k,b}(θ_b)`: the random
functions h_{k,b} are independent across clients and across blocks, with `E ∇h_{k,b}(x) = 0` and
`Cov ∇h_{k,b}(x) = Σ_{bb}(x)` at every fixed x. Run any federated procedure in which client k evaluates gradients only
of the blocks it trains (C_k fixed). Initialization and F are independent of the perturbations. Reports, local choices, participation and noise are measurable functions only of the permitted gradient-oracle transcript and exogenous randomness independent of unobserved perturbations. No private-loss values, data-dependent initialization/sketches or other side channels may reveal unobserved perturbations. Let ĝ_{b,t} be
any function of everything the server has received up to round t, from every block and round, and of its own coins.
Then at every round t
```
E‖ĝ_{b,t} − g_{π,b}(θ_t)‖²  ≥  Σ_{k∈Out_b} π_k² · E tr Σ_{bb}(θ_{t,b}).
```
*Proof.* Let Z = {h_{k,b} : k ∈ Out_b}. An Out client never evaluates ∇_b F_k, and by separability its other block
gradients `∇_c F_k = ∇_c F + ∇h_{k,c}(θ_c)` do not involve h_{k,b}. By induction over rounds and local steps, every
report, θ_t and ĝ_{b,t} are functions of W = (F, every perturbation except Z, noise, coins), and Z is independent of
W. Write `g_{π,b}(θ_t) = A_t + S_t`, with `A_t = ∇_b F(θ_t) + Σ_{N_b} π_k ∇h_{k,b}(θ_{t,b})` a function of W and
`S_t = Σ_{Out_b} π_k ∇h_{k,b}(θ_{t,b})`. Given W, S_t has mean 0 and second moment Σ_Out π_k² tr Σ_{bb}(θ_{t,b}). So the
cross term vanishes and `E‖ĝ_{b,t} − g_{π,b}(θ_t)‖² = E‖ĝ_{b,t} − A_t‖² + E‖S_t‖²`. ∎

The missing-client term persists at each iterate to the extent that Σ_bb(θ_tb) remains positive. A positive time-uniform floor requires a positive lower bound along the trajectory. Coverage removes this term; it need not be the only way the term becomes zero.

Under the exogenous observation model this offset bound applies to every permitted server rule. Linear tilts with independent blocks give constant covariance as a special case; real data-dependent initialization requires a separate argument.

**Corollary 7.1a (FedNova + momentum) [restated 2026-10-25].** Under the assumptions of Thm 7.1s, FedNova + heavy-ball
momentum (or server Adam) with top-only weak devices keeps the offset floor in every lower block at every round, for
every (η_s, β). At a fixed θ its renormalised block estimate `Σ_{N_b} π_k g_{k,b}/Π_{N_b}` also pays an extra mean
penalty:

```
D_b τ_b² ( Σ_{Out} π_k² + Π_out² Σ_{N_b}(π_k/Π_{N_b})² )   ≥   floor of Thm 7.1(b)        ([1b]: Σ x_k² ≥ 1/n for Σ x_k = 1).
```

In mean-field terms (full participation; with random availability use expected normalized reporter weights ρ_k, which already include π_k; the full update needs E[τ_eff times the normalized coefficient]), its
expected block-b direction is `Σ_{N_b} (π_k/Π_{N_b}) ∇_b F_k`. A limit point θ° of that mean field therefore satisfies
`∇_b F_π(θ°) = Π_out (∇_b F_{Out}(θ°) − ∇_b F_{N_b}(θ°))` in the lower blocks: generically nonzero. This complements
EmbracingFL (Lee et al. 2024), which proves an *upper* bound containing such a floor for its own method only.

**Remark 7.1b (without separability the per-block barrier leaks; the audit's counterexample).** The 2026-10-24
version claimed the floor through training for every per-block rule, with no separability assumption. That is false.
Take `F_k(x, z) = ½(x² + z²) + c·x·z + b_k (x + z)`, with x the lower and z the top block, client 1 full depth,
client 2 top-only, b_k iid N(0, 1). After one FedNova step from 0, client 1's lower reports r_0, r_1 give
`z_1 = (r_1 − (1 − η) r_0)/c` and hence b_2. The target lower gradient is then known exactly from lower-block reports
alone, to machine precision: squared error 1.6e-30 against the static floor 0.5 (WORKLOG reproduction; no retained
script). The retained check [7] (`code/results/check_07_coverage.txt`) shows the same effect on its own instance
(ρ = 1, c = 0.5, π = 1/3): −1.4e-17 (i.e. 0 up to rounding) against the per-block floor 0.111. Two things are needed together: offsets correlated across
blocks (here perfectly), and curvature coupling the blocks (c ≠ 0), which carries top-block information into later
lower-block reports through the shared trajectory. Check [7] measures this for FedNova + heavy ball over 6 rounds. With
lower/top correlation ρ = 0.8 and c = 0.5, the best lower-reports-only rule reaches 0.067 against the per-block floor
0.111, and any rule reaches the Thm 7.1′ floor 0.040. With c = 0 the per-block rule stays at 0.111. With ρ = 0 every
rule stays at 0.111.

**Proposition 7.6 (the floor in loss units, at the fixed point) [proved under the stated smoothness/PL assumptions;
WP3b: measured gradients point roughly along the identity (cos 0.66–0.92, relative residual 0.38–0.80), and the
training-set slack does not predict the realised gain, since it is dominated by optimisation backlog; see WORKLOG].**
Take the mean field of FedNova with top-only weak devices: for each lower block b the expected
direction is `∇_b F_N(θ) = Σ_{N_b} w_k ∇_b F_k(θ)`, with w = π renormalised over N_b. (With random availability,
use expected normalized reporter coefficients; ρ already contains π, and the full update includes its joint factor τ_eff. The identity below assumes full participation.) At any fixed point θ° of this mean
field, `∇_b F_N(θ°) = 0`, hence exactly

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
`Π_out²‖∇F_Out‖²/(2L)` nats. At a full-participation mean-field fixed point, ∇_bFπ=Π_out∇_bF_Out. L-smoothness and a finite lower infimum give ||∇_lowFπ||²/(2L)≤Δ_low; a lower-block PL inequality additionally gives Δ_low≤||∇_lowFπ||²/(2μ). Full coverage implies stationarity, not zero global slack unless PL or another global-optimality condition holds. At fixed θ, E||∇F_Out||²=||μ||²+trΣ sum_Out π²/Π_out²; an adaptive fixed point needs a separate conditional calculation.

A finite refit's achieved improvement is a lower bound on the true global slack Δ_low; it does not compute the global infimum. When Π_out=0, use ∇_low F_π=0 directly without defining F_Out or dividing by Π_out.

**Theorem 7.1′ (the floor for every rule, given the allocation) [proved; numerically verified [6], [7]].** Gaussian
offsets, β_k iid N(0, Σ), and the means known (the case most favourable to the rule). Let O_k be the set of blocks
client k trains, and `Σ_{b|O_k} = Σ_{bb} − Σ_{bO_k} Σ_{O_kO_k}^+ Σ_{O_kb}`.
- *At a fixed θ*, **any** estimator ĝ_b measurable in *all* reports of all blocks satisfies
```
E‖ĝ_b − g_{π,b}‖²  ≥  Σ_{k∈Out_b} π_k² · tr Σ_{b|O_k}.
```
  For a top-only weak device, O_k = {t} and the bound reads `Σ_Out π_k² tr(Σ_{bb} − Σ_{bt}Σ_{tt}^+Σ_{tb})`. That is the
  case throughout this project.
- *Through training*, the same bound holds at every round for any rule using the whole history when the heterogeneity
  is a linear tilt, `F_k(θ) = F(θ) + β_k·θ`, with the same independent initialization and exogenous allowed-oracle/no-side-information conditions as Thm 7.1s. Check [7] attains it in every case it runs.

CK with the oracle map attains the bound (Thm 7.2). In particular, if Σ_{bO_k} = 0, no rule of any kind beats the offset
part `Σ_Out π_k² tr Σ_{bb}` of Thm 7.1. Cross-block rules (class (i) above) gain exactly the factor (1 − R_b²) and
nothing more.
*Proof.* Fixed θ: total variance, `Var(g_{π,b} | obs) ⪰ E[Var(g_{π,b} | obs, μ, {β_j}_{j∈N_b}) | obs]`. Given the
conditioning set, `g_{π,b}` equals a known quantity plus `Σ_{Out} π_k β_{k,b}`. The Out clients' offsets are
independent across clients and of everything else, except through their own observed blocks O_k, which are revealed
when the means are known. Gaussian conditioning on β_{k,O_k} leaves covariance Σ_{b|O_k} (Schur complement), and the
Bayes risk is at least the π²-weighted sum of traces. Through training, under linear tilts: write
`β_{k,b} = Σ_{bO_k}Σ_{O_kO_k}^+ β_{k,O_k} + e_k`. The whole history is a function of F, the covered clients'
offsets, the Out clients' β_{k,O_k}, noise and coins. e_k is Gaussian, independent of all of these, with covariance
Σ_{b|O_k}, and the argument of Thm 7.1s applies to e_k. ∎ Check [6] fits nonlinear predictors (polynomial and tanh
features, 200k samples): none goes below `tr Σ_{b|t}`.
(The 2026-10-24 version conditioned on the top block only. An Out client that also trains a middle block reveals
more. In the audit's example, β_low = z + e and β_mid = z with Var z = 1 and Var e = 0.01, the floor per Out client is
π²·0.01, not π²·1.01.)

**A natural rule that escapes Thm 7.1 (so the theorem is not vacuous):** CK (class (i)) whenever Σ_{bt} ≠ 0, and deep
coverage (class (ii)) always. **A natural rule that looks like an escape but is not:** global-norm clipping on the
server. It is formally outside 𝒞_cov, but the bound in Thm 7.1′ still applies to it. A scalar shared across blocks
carries no information about Out clients' lower-block offsets beyond what Σ_{bt} carries.

**What is new relative to known impossibilities.** SA-FL (Yang et al., ICML'24) establishes a worst-case PAC limitation under incomplete client participation and studies server assistance. Here the weak client *does* participate, in the top block. Theorem 7.1 is a
block-level statement about rules that discard that cross-block information, and Theorem 7.2 shows the
information is worth something.

## 7.3 Theorem 7.2 (cross-block borrowing) [proved for known Σ; numerically verified [2], [2b]]
Let a weak client k ∈ Out_b have observable top offset β_{k,t}. Assume known means to isolate the offset term. With known μ_t, residualization gives covariance Σ_b|t/n. If μ_t is estimated by the mean of the K observed top reports, the estimator mean_N(g_b)−A[mean_N(g_t)−mean_K(g_t)] instead has covariance Σ_b|t/n + AΣ_tt Aᵀ/K. The implemented CK risk with estimated means needs its own joint-error calculation.

With known top offsets, common known covariance and independent clients, A=Σ_btΣ_tt^+ is the best linear predictor. Under joint Gaussianity it is the conditional mean among all predictors. Its offset risk is sum_Out π² trΣ_b|t. Mean estimation, noisy reports and fitting A are separate sources of error.

Predicting `β̂_{k,b} = A_b β_{k,t}` with
`A_b = Σ_{bt} Σ_{tt}^+` gives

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
K6 reports held-out prediction error ratios about .20–.28 with the stated fresh guard and .13–.16 under hindsight tuning. These estimates are not measurements of the population Gaussian Schur-complement floor: offsets are empirically centered, means and maps are estimated, and selection changes risk.

**Proposition 7.4 (finite-n plug-in borrowing) [proved by reduction to a classical result; numerically verified [5a],
[5b]].** Rank-r heterogeneity: top offsets `x = Φu` with Φ ∈ ℝ^{D_t×r} of orthonormal columns, `u ~ N(0, I_r)`, and
`z = Bu + e`, `e ~ N(0, Σ_e)` independent (so `tr Σ_bb = ‖B‖_F² + tr Σ_e`, `1 − R² = tr Σ_e / tr Σ_bb`). The server fits
the minimum-norm least-squares map `Â = Z X^+` on n fitting clients (no knowledge of Φ or r) and predicts a new weak
client's block offset as `Â x₀`. Its risk is

```
n ≥ r + 2:   E‖z₀ − Âx₀‖²  =  (1 − R²) tr Σ_bb · (n − 1)/(n − r − 1)  =  (1 − R²)(1 + r/(n − r − 1)) tr Σ_bb
n ≤ r − 2:   E‖z₀ − Âx₀‖²  =  ‖B‖_F² (1 − n/r)  +  tr Σ_e (r − 1)/(r − n − 1)
r − 1 ≤ n ≤ r + 1:  +∞ only if tr Σ_e > 0 (positive-noise interpolation peak)
Σ_e = 0: risk = ‖B‖_F²(1−n/r) for n<r; risk = 0 for n≥r
```

*Proof.* For n ≥ r, `X = ΦU` with U of full row rank, so `X^+ x₀ = U^+ u₀`: the min-norm map is OLS in the latent
coordinates, found automatically. Then `z₀ − Âx₀ = e₀ − E Uᵀ(UUᵀ)^{-1} u₀`, and `E[(UUᵀ)^{-1}] = I_r/(n−r−1)` (inverse
Wishart) gives the first line. The case n ≤ r − 2 is Belkin, Hsu and Xu (2020, Thm 1) with p = r features.
Rotation invariance gives `E P_U = (n/r)I`, and `E (UᵀU)^{-1} = I_n/(r−n−1)` handles the noise term. ∎ The first line is
the conjectured form `(1 − R²)(1 + O(r/n))`, now exact. **Consequence (the guard):** for n ≥ r + 2, borrowing beats not
borrowing iff `R² > r/(n − 1)` ([5b], 2000 random cases, 0 mismatches). The server knows neither r nor R². Centered ridge regression with a selected leave-one-client-out score is a heuristic guard, not the exact population threshold above. Mean estimation, λ selection, dependent folds and noisy predictors require their own risk analysis. The threshold is exact only in the stated Gaussian OLS population model.

## 7.4 Proposition 7.3 (coverage at equal compute) [proved, elementary; numerically verified [3]]
A weak client with budget for s top-only steps per round can instead run s/2 full-depth steps (backprop to the bottom
costs ≈ 2× here: 12.5k vs 6.2k MAC/sample in the analytic FFA cost model; the numpy code itself forms dense gradients
and is not a cost measurement. On GPT-2 small the measured executed-FLOP ratio top/full is 0.700, `code/lm/bench_cost.py`). Suppose the server averages each block over an effective sample of R
rounds (EMA/momentum: R = (1+β)/(1−β); memory: rounds since the last report). Per-round noise variances are
v_top/s and v_low/s for a full step budget. The weak client's stationary contribution to the error, divided by π_k², is

```
top-only:  D_low τ_low²  +  D_top v_top/(sR)            (bias: never averages out)
full:      2 (D_low v_low + D_top v_top)/(sR)           (noise only)
⇒ full depth is better iff  R  >  R* := (2 D_low v_low + D_top v_top) / (s D_low τ_low²).
```

Within this stationary proxy and equal-curvature model, an averaging horizon beyond R* makes coverage strictly better. For a general cost ratio c = c_top/c_full (c s
full-depth steps), the threshold is `R* = [D_low v_low + (1 − c) D_top v_top]/(c s D_low τ_low²)`. **[measured]** K1:
F_π −0.09 to −0.13 nats in every world, 9–10/10 seeds, at equal cost in the analytic model.

**Correction (2026-10-24).** The 2026-10-22 text said "momentum makes R large, so the strong baseline itself is what
makes the reallocation worthwhile", and set R = (1+β)/(1−β). That is the effective sample size of an EMA of the
*direction* at a frozen θ. It is not the horizon that governs the *parameter* error under feedback. The correct
statement for the server we actually run is Prop 7.5.

**Proposition 7.5 (heavy-ball server: the meaning of R, and the crossover) [proved; numerically verified [4a]–[4c]].**
Our server is FedAvgM-style: `buf = β buf + Δ, θ += η_s buf`, with `Δ = −η τ_eff ĝ`. This is heavy ball
`θ_{t+1} = θ_t − α ĝ_t + β(θ_t − θ_{t−1})` with `α = η_s η τ_eff`. Take a block with locally quadratic F_π (curvature h
along a direction), and an aggregated direction `ĝ_t = ∇F_π(θ_t) + b + ξ_t` with constant bias b (the coverage error)
and iid noise of variance σ². For `|β| < 1` and `0 < αh < 2(1+β)` (together: the stability region), the stationary law has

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

*Verification status.* **Lean-verified (algebra only):** if (γ₀,γ₁,γ₂) satisfy the Yule–Walker equations of the AR(2) with
φ₁ = 1+β−αh, φ₂ = −β, σ_ε² = α²σ², then γ₀ = σ²α(1+β)/(h(1−β)(2(1+β)−αh)) = (1/h²)(σ²/R_HB)
[Lean: `Audit.Misc.ar2_variance`, `Misc.hb_variance`, `Misc.RHB_form`, and the corollary
`Audit.ReviewOptim.hb_variance_RHB_of_yw`; `Misc.RHB_alpha_eff` for the α_eff form]. **Not Lean-verified (numerical only,
[4a]–[4c], and standard time-series theory):** the stability region, existence of the stationary law, the Yule–Walker
equations themselves, the mean θ* − b/h, and the split E(θ−θ*)² = b²/h² + variance (bias/variance decomposition).

Plugging both arms of Prop 7.3 into this law, every term is divided by the same h². **Full depth wins iff
R_HB > R\* = (2 D_low v_low + D_top v_top)/(s D_low τ_low²)**, the same R* as before. Check [4c] shows the switch on both
sides, R_HB from 2 to 100, with β ∈ {0, 0.5, 0.9}. What sets R_HB:
- **A small effective server step α_eff h**, not momentum as such. At fixed α_eff,
  `R_HB = 2/(α_eff h) − (1 − β)/(1 + β)`: momentum lengthens the horizon, but by less than one round, and never past
  2/(α_eff h) ([4b]: 19 → 19.67 → 19.95 for β = 0, 0.5, 0.9 at α_eff h = 0.1). At fixed raw step α and small αh, more
  momentum *shortens* it by about the factor (1 − β). This is not uniform over the stability region: at αh = 1.5,
  β 0 → 0.2 raises R_HB from 0.33 to 0.40.
- **Learning-rate decay.** Our local step decays as η/(1 + t/60), so R_HB grows during training. Late in training
  the stationary proxy favors coverage if its other inputs stay fixed and τ_low²>0; this is not a transient convergence guarantee for a decaying-step run.

Revised reading of K1/C1: the reallocation pays because the effective step is small late in training. The
tuned (η_s, β) = (0.1, 0.9) has α_eff equal to plain FedNova's (η_s/(1 − β) = 1). **[proved]** for the quadratic model;
on the net, **[heuristic]**.

## 7.5 Protocol (PEFT + Flower) and overhead
- **Coverage ("deep").** The server's `configure_train` sends each weak device `{lowest_layer: 0, local_steps:
  ⌊s/2⌋}` instead of `{lowest_layer: t, local_steps: s}`. In PEFT, all FFA-LoRA B-blocks become trainable on that
  client. Uplink grows from the top block to all blocks (FFA-LoRA: m·r floats per block). Expected planned compute is matched in the chosen cost model. Measured top/full=.699915 versus allocated .703546 means about .52% excess before crash effects and setup overhead. Device
  **memory** for activations grows to full depth (GPT-2 small, batch 8 × 128: +1518 vs +797 MiB). Where memory, not
  FLOPs, is the binding constraint, use activation checkpointing. Measured on GPT-2 small, checkpointing all 12 blocks
  costs top/ckpt = 0.521 in executed FLOPs and needs *less* activation memory than a top-only step (+742 vs +797 MiB;
  the 50k-vocab logits dominate both). On the measured GPT-2 configurations, checkpointed full-depth steps have lower incremental peak allocated CUDA memory than top-only steps. Other devices require a configuration-specific end-to-end memory check, including sketch/setup and persistent state.

- **Borrowing (CK).** Server-only. Uplink is unchanged (weak devices already send the top block). Server memory:
  one offset per (client, block), `K·Σ_b D_b` floats, the same as MIFA. Server compute per lower block per round:
  one n×n solve and one `D_b × D_t` product per weak client. In a Flower `Strategy.aggregate_train`, about 40 lines
  (`code/kill/k10_offset.py::ofs_plugin(ck=True)` is the reference).

## 7.6 Limits (honest)
- Thm 7.1 is a statement about the *random-effects* model. If lower-layer offsets are tiny (τ_low² ≈ 0), the floor
  is tiny and so is the gain. On the small net, the gain is large in F_π (K1) but small in worst-client accuracy.
- Thm 7.1s needs block-separable heterogeneity, and Thm 7.1′'s training-time version needs linear tilts with Gaussian
  offsets and an exogenous allowed-oracle history. D2 finds strong empirical cross-block predictability when a domain is represented in the fit and little or negative transfer for held-out domains in these three diagnostics. It does not validate the Gaussian or linear-tilt assumptions of Theorem7.1′, measure its oracle floor, or exclude other predictors. The practical coverage explanation remains empirical. The retained D2 summaries reproduce the displayed algebraic noise correction. Independent reconstruction of the underlying ridge predictions is unavailable because gradient/fold sufficient statistics were not retained.

- Borrowing hurt in REV (K10). There the "weak" devices are the data-rich clients, so predicting their lower blocks
  replaces real coverage by others with an imperfect prediction. The cross-fitted guard of Prop 7.4 is implemented in
  `kill/k10_offset.py` and `kill/wp2_scheme.py`; its test is WP2a in WORKLOG.
- Covered now: the finite-n plug-in (Prop 7.4, exact for rank-r Gaussian offsets). Still not covered by any proof: the
  interaction of borrowing with the μ-estimation term, noisy top offsets, and nonstationarity (Σ changes as θ moves).
- Departure of a unique client (world L, D1 in WORKLOG): after it leaves, it is Out in *every* block, and coverage
  of the others cannot cover it. Thm 7.1s does not apply to it as stated, though: its reports from before it left are
  in the history. How much of its offset they still carry depends on how fast its offsets drift as θ moves, which
  needs a model of that drift (memory methods such as MIFA exploit exactly this). Covering the remaining weak clients
  can even move the lower blocks *away* from it, when their offsets point the other way.
- Gradient heterogeneity is not where the client shift sits in parameter space. On the deeper net (WP3), a shift placed
  *only in the top layers* (world W0_0.4) creates lower-block τ_low² as large as a mid-size lower-layer shift (start
  5.0e-3, end 8.7e-4), because label differences backpropagate through every layer. Yet coverage gains nothing there
  (G = +0.003). That part of τ_low² is not something re-fitting the lower layers can remove. τ_low² therefore predicts
  the gain only roughly (Spearman 0.81 over 8 worlds; 0.96 without W0_0.4). The lower-block slack Δ_low of Prop 7.6 was tried as a
  sharper measure and failed (WP3b: it is about the same in every world, IID included). (A 2026-10-24 pilot note, made under a world
  calibration later discarded, said start-point τ_low² "barely moves" with the lower-layer dose. In the final worlds it
  rises 2.7× from dose 0 to 0.6. Corrected here.)
