# Claim B.1 — predictability-residual floor for top-only methods (statement)

Owner: prover-2. Status (self-assessed): **DRAFT-PROOF** for Thm B.1, Cor B.1-G, Cor B.1-L, Thm B.1-U in model M0;
**SKETCH** for Remark B.1-N (non-quadratic) and for any quantitative statement about the sketch="all" leak (open).
Proof: `B.1_proof.md`. Own sanity numerics (not the Falsifier's): `num/b1_floor_check.py` → `num/b1_floor_check.out`.

## Symbol table

| symbol | meaning |
|---|---|
| K, [K] | number of clients, client index set |
| W, S | weak clients (never report lower blocks) and strong clients; W ∩ S = ∅, W ∪ S = [K] |
| π_k | objective weights, Σ π_k = 1 |
| θ = (θ_ℓ, θ_t) | parameters; ℓ = all lower blocks (below LOWEST), t = all top blocks; dims D_ℓ, D_t, D = D_ℓ + D_t |
| F_k(θ) = ½θᵀH_kθ − b_kᵀθ + c_k | client objective in M0 (H_k symmetric PSD) |
| b_k = (b_{k,ℓ}, b_{k,t}) | client k's **gradient offset**: b_k = −∇F_k(0), the negative gradient at the reference point θ = 0 (the start point B = 0 of FFA-LoRA). Optimum offset θ_k = H_k^{-1} b_k when H_k ≻ 0 |
| F_π = Σ π_k F_k, H_π = Σ π_k H_k, b_π = Σ π_k b_k | target objective, its Hessian, its linear term; θ*_π = H_π^{-1} b_π, F_π* = F_π(θ*_π) |
| S_π = H_{π,ℓℓ} − H_{π,ℓt} H_{π,tt}^{-1} H_{π,tℓ} | Schur complement of H_π on the lower block (= ((H_π^{-1})_{ℓℓ})^{-1}) |
| S_ℓ = Σ_{k∈W} π_k b_{k,ℓ} | weak clients' aggregated lower-block gradient offset (the unknown) |
| Ξ | all exogenous randomness: oracle noise, participation and crash coins, step counts, server coins, θ_0, the sketch A when exogenous |
| 𝒢 | σ(b_S, (b_{k,t})_{k∈W}, Ξ): everything a top-only server could ever learn (plus all Hessians, granted) |
| ℋ_t | the server's history at round t: every report of every block from every client up to round t, its coins |
| V_W = E‖S_ℓ − E S_ℓ‖² | prior variance of the unknown; = Σ_{k∈W} π_k² D_ℓ τ²_{low,k} if the b_{k,ℓ} are uncorrelated across k |
| τ²_{low,k} = tr Cov(b_{k,ℓ}) / D_ℓ | lower-block heterogeneity (per coordinate) of client k |
| **r** = E‖S_ℓ − E[S_ℓ \| 𝒢]‖² / V_W | **predictability residual** = 1 − R² of the best (MMSE, possibly nonlinear) predictor of S_ℓ from 𝒢 (r := 0 if V_W = 0); r ∈ [0,1] |
| r_lin | same with E[·\|𝒢] replaced by the best affine predictor in Y = (b_S, (b_{k,t})_{k∈W}); r ≤ r_lin ≤ 1 |
| Σ^{(k)}, Σ^{(k)}_{ℓ\|t} | Cov(b_k); its Schur complement Σ_{ℓℓ} − Σ_{ℓt} Σ_{tt}^+ Σ_{tℓ} |

## Model M0 and assumptions

- **A1 (known curvature).** H_1, …, H_K are deterministic and the server is allowed to know them; H_π ≻ 0.
  (Granting knowledge only strengthens a lower bound. Heterogeneous H_k with nonzero cross-block parts H_{k,ℓt} allowed.)
- **A2 (random offsets).** b = (b_1, …, b_K) is random with E‖b‖² < ∞, prior law P arbitrary (no Gaussianity).
- **A3 (top-only oracle).** At a query point θ, a strong client's oracle returns H_kθ − b_k + ξ, a weak client's
  returns (H_kθ − b_k)_t + ξ_t. Clients may run any local procedure (e.g. a_k SGD steps, any step sizes, mid-round
  crash) whose output is a measurable function of their oracle outputs, the round's start point and Ξ.
  Weak clients send nothing else (no loss values, no lower-block quantities).
- **A4 (exogenous randomness).** Ξ is independent of b. The noise is generated as ξ = φ(θ, ζ) with ζ a component of Ξ,
  so the noise law may depend on the query point but not on b.
- **A5 (strict information structure; no side channel).** The parametrisation (the frozen FFA matrix A) and θ_0 are
  functions of Ξ and b_S only — not of any weak client's lower-block gradient. In `code/lm/fedlora.py` this is
  `sketch="reach"`; it is **violated by `sketch="all"`** (LM2 primary runs), treated in Part E below.
- **A6 (any server rule).** The server's iterate θ_t and output θ̂ are arbitrary measurable functions of ℋ_t
  (not required to be per-block, linear, or FedNova).

## Statements

**Lemma B1.1 (what a top-block oracle reveals; the cross-block-curvature leak).** (i) General: if F, G are C¹ on a
product of open convex sets U_ℓ × U_t and ∇_tF ≡ ∇_tG on it, then F − G is a function of θ_ℓ alone; conversely
adding any ψ(θ_ℓ) leaves ∇_tF unchanged. So a noiseless top-block oracle queried at *every* point identifies F_k
exactly modulo an "invisible part" ψ_k(θ_ℓ). (ii) In M0, ψ_k(θ_ℓ) = ½θ_ℓᵀH_{k,ℓℓ}θ_ℓ − b_{k,ℓ}ᵀθ_ℓ; the cross-block
curvature H_{k,tℓ} = H_{k,ℓt}ᵀ and b_{k,t} are visible. (iii) If optimum offsets are block-separable
(θ_k ~ (m, Σ_θ), Σ_θ block-diagonal) and H common, then Cov(b_k) = HΣ_θH has cross-block part
H_{ℓℓ}Σ_{θ,ℓℓ}H_{ℓt} + H_{ℓt}Σ_{θ,tt}H_{tt} ≠ 0 generically: **curvature makes separable optimum heterogeneity
predictable from top-block reports.** Scalar example H = [[1, c],[c, 1]], Σ_θ = I: r = ((1 − c²)/(1 + c²))².

**Theorem B.1 (floor, any prior, any rule).** Under A1–A6, for every round t and every ℋ_t-measurable θ̂:
```
(a)  E ‖∇_ℓ F_π(θ̂)‖²        ≥  E ‖S_ℓ − E[S_ℓ|𝒢]‖²  =  r · V_W                               (gradient units, curvature-free)
(b)  E [F_π(θ̂) − F_π*]      ≥  ½ E tr( S_π^{-1} Cov(S_ℓ | 𝒢) )  ≥  r · V_W / (2 λ_max(S_π))    (loss units)
```
with λ_max(S_π) ≤ λ_max(H_{π,ℓℓ}). (c) Both are equalities for θ̂_B = H_π^{-1} b̃_π, where b̃_π is b_π with S_ℓ
replaced by E[S_ℓ|𝒢] (θ̂_B is 𝒢-measurable; it is ℋ_t-measurable — hence implementable — once the history determines
b_S and b_{W,t}, e.g. noiseless oracles after D+1 affinely independent queries per client). (d) Consequently
liminf_t E[F_π(θ_t) − F_π*] ≥ ½E tr(S_π^{-1}Cov(S_ℓ|𝒢)) for every top-only algorithm: the floor holds at every round,
for every stationary law, and for every average of iterates. Under COVER's information structure (weak clients
report all blocks) the same argument gives 0, i.e. no floor.

**Corollary B.1-G (Gaussian ⇒ r is a Schur-complement ratio).** If in addition the b_k are independent across
clients and jointly Gaussian with known means and covariances Σ^{(k)}, then Cov(S_ℓ|𝒢) = Σ_{k∈W} π_k² Σ^{(k)}_{ℓ|t}
(deterministic), r = r_lin = Σ_W π_k² tr Σ^{(k)}_{ℓ|t} / Σ_W π_k² tr Σ^{(k)}_{ℓℓ}, and (b) reads
`E[F_π(θ̂) − F_π*] ≥ ½ Σ_{k∈W} π_k² tr(S_π^{-1} Σ^{(k)}_{ℓ|t})`. With unknown hyperparameters ψ = (means, covariances)
under any hyperprior, and b_k conditionally independent Gaussian given ψ, the bound holds with E_ψ of the right side.

**Corollary B.1-L (distribution-free, linear rules).** Assume A1–A5, only second moments for b, b_k uncorrelated
across clients (for the closed form), and E[ζ-noise | b, coins] = 0. Call a rule *linear* if, conditional on the
non-noise part of Ξ (coins, participation, steps), every query point and θ̂ are affine in the oracle outputs with
coefficients not depending on b (FedAvg/FedNova with participation-dependent weights, heavy ball, Nesterov, fixed-map
cross-block borrowing: yes; clipping, Adam, fitted-map borrowing: no). Then (a), (b) hold with r replaced by r_lin
and Cov(S_ℓ|𝒢) by the best-linear-predictor residual covariance; with uncorrelated clients this is
Σ_W π_k² Σ^{(k)}_{ℓ|t}, the same number as Cor B.1-G.

**Theorem B.1-U (unseen domain, any rule, no Gaussianity).** Domains d(k); a domain is *lower-unseen* if none of its
clients ever reports a lower block (in world X every client is its own domain, so both weak clients are lower-unseen).
Let W_u = weak clients in lower-unseen domains. Assume, besides A1–A6:
- U1. For k ∈ W_u: b_{k,ℓ} = μ_ℓ + A_{d(k)} x_k + e_k with x_k = b_{k,t} − μ_t, (μ_ℓ, μ_t) known.
- U2. A_d = Ā + Δ_d. The family ({Δ_d}_{d unseen}, {e_k}_{k∈W_u}) is independent of (Ā, b_S, (x_k)_{k∈W}, Ξ) and of the
  other weak clients' lower offsets; the Δ_d are independent across d with mean 0 and Γ_d := E[Δ_dᵀΔ_d]; the e_k are
  independent, mean 0, covariance Σ_{e,k}. Ā is random (hyperprior arbitrary, finite second moment).
Then, with 𝒢' := 𝒢 ∨ σ(b_{k,ℓ} : k ∈ W ∖ W_u) (the seen-domain weak clients' lower offsets granted to the server),
Ψ := E[(Ā − E[Ā|𝒢'])ᵀ(Ā − E[Ā|𝒢']) | 𝒢'] (posterior second moment of the transferable map, learnable only from
seen domains) and X_d := Σ_{k∈W_u, d(k)=d} π_k x_k,
```
E tr Cov(S_ℓ | 𝒢)  ≥  E[ (Σ_d X_d)ᵀ Ψ (Σ_d X_d) ]  +  Σ_{d unseen} E[ X_dᵀ Γ_d X_d ]  +  Σ_{k∈W_u} π_k² tr Σ_{e,k},
```
(equality when W_u = W, as in world X), so Thm B.1 holds with r ≥ r_U := (right side)/V_W, whatever the
distributions of x, Ā, Δ, e. One client per domain,
Ā known: r_{U,k} = [tr(Γ M_{x,k}) + tr Σ_{e,k}] / [tr(Ā M_{x,k} Āᵀ) + tr(Γ M_{x,k}) + tr Σ_{e,k}], M_{x,k} = E x_k x_kᵀ.
Within-domain predictability (what the server would get if Δ_d were known) is only tr Σ_e/V. **The gap between a
small within-domain residual and r_U ≈ 1 is exactly the non-transferable map variance tr(ΓM_x) plus the posterior
uncertainty of Ā from few seen domains.**

**Part E (the sketch side channel, addendum item 5).** (E1) For `sketch="all"` the theorem and corollaries hold
verbatim with 𝒢 replaced by 𝒢_all = 𝒢 ∨ σ(A_low) and r by r_all := E‖S_ℓ − E[S_ℓ|𝒢_all]‖²/V_W ≤ r. (E2) A_low is a
function of the step-0 π-weighted aggregate base-weight gradient, whose weak part is (in M0 with constant offsets)
exactly the weight-space form of the target S_ℓ, so the leak can be total (r_all = 0) if the server keeps the
aggregate gradient. The code keeps only the top-R (R = 8) input-space singular subspace; how much of S_ℓ that subspace
reveals is **not determined here** (open). No quantitative bound on r − r_all is claimed. (E3) The leak does **not** change top-only FedNova's own mean-field fixed-point identity
∇_ℓF_π(θ°) = Π_out,ℓ·∇_ℓF_Out(θ°) (it changes coordinates, not the aggregation rule); it only weakens the
*every-rule* floor.

**Remark B.1-N (beyond quadratics) [SKETCH].** Lemma B1.1(i) gives the general information structure. For non-quadratic
F_k the analogue of (a) holds at θ̂ with Cov(Σ_W π_k ∇ψ_k(θ̂_ℓ) | 𝒢) in place of Cov(S_ℓ|𝒢), provided the invisible
parts ψ_k are independent of 𝒢 given the visible parts; a time-uniform floor needs a uniform lower bound of this
conditional variance over the region the iterates visit (cf. AUDIT_FIXES R-persistent). Not proved here.

## Explicit headline (independent weak clients, equal τ²_low)
```
Φ_B^grad = r · D_ℓ τ²_low · Σ_{k∈W} π_k² ,      Φ_B^loss = r · D_ℓ τ²_low · Σ_{k∈W} π_k² / (2 λ_max(S_π)).
```
GPT-2 config: W = {3,4}, π uniform ⇒ Σ_W π_k² = 0.08.

## What this does NOT claim
It does not claim top-only FedNova attains the floor (it does not predict at all; in `num/b1_floor_check.out` it sits
1.7–3.3× above), nor a floor for non-quadratic models, nor that GPT-2 satisfies A1–A5 or U1–U2, nor any value of r
on GPT-2 in the direction a floor needs (see the D2 mapping below), nor anything about the sketch="all" runs beyond (E1)–(E3).

## Empirical status of each assumption (GPT-2 X/H/S1)
| assumption | status |
|---|---|
| A1 quadratic, known H | unmeasured (and false globally: GPT-2 is non-quadratic; M0 is a model) |
| A2 random offsets | modelling device (Bayes); no measurement needed, but V_W needs τ²_low: **measured** step 0, `WORKLOG.md` C47/G5: τ²_low X 1.24e-5, H 3.15e-6, S1 2.0e-7 (per coordinate) |
| A3 top-only oracle | holds by construction for top-only arms (`fedlora.local`, lowest = L−2) |
| A4 exogenous noise | **unmeasured; likely violated**: minibatch-noise laws are data/domain dependent, so top-block noise statistics may leak domain identity |
| A5 no side channel | **violated** in LM2 primary runs (`sketch="all"`, addendum item 5); holds for lm2s runs (`sketch="reach"`, X) and the small net |
| U1–U2 domain-specific maps | unmeasured; D2 is *consistent* with them (within small, new ≈ 1) but does not test independence |
| r (value) | proxy only. D2 (`code/results/lm/separability.txt`): start point θ = 0 ⇒ D2's (x, z) are exactly (−b_{k,t}, −b_{k,ℓ}) of M0 per pseudo-client. "new" (unseen domain, the world-X case): 0.911, 1.234 (seed 61, start), 0.933 (end) noise-corrected; "within" (shared-domain case): 0.168, 0.151, 0.076. These are ridge residuals with estimated maps, noisy x, n = 16/19: an **upper-type proxy** of r_lin ≥ r. They support r_U ≤ ~0.93 (sampling error unquantified); they do not certify r_U ≈ 1. Values > 1 are estimation error (true r ≤ 1). At the end point D2 measures gradient offsets at θ ≠ 0, which in M0 include (H_k − H̄)θ terms that A1 grants to the server; D2's predictor did not use them. |
| λ_max(S_π) | unmeasured on GPT-2 (no lower-block curvature estimate in the repo); needed only for loss units |
