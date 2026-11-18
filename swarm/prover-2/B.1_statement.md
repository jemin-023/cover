# Claim B.1 — predictability-residual floor for top-only methods (statement, revision r1)

Owner: prover-2. Status (self-assessed): **DRAFT-PROOF** for Thm B.1, Cor B.1-G, Cor B.1-L, Cor B.1-M, Cor B.1-H,
Thm B.1-U in model M0; **SKETCH** for Remark B.1-N and for any quantitative statement about the sketch="all" leak.
Proof: `B.1_proof.md`. Referee r1 response: `B.1_response_r1.md`. Own sanity numerics (not the Falsifier's):
`num/b1_floor_check.{py,out}`, `num/b1_sympy.{py,out}`.

**Headline in one sentence.** In the quadratic model M0 with *deterministic* curvature (heterogeneity only in the
linear terms), averaged over a prior on the clients' offsets, every server rule of a strict top-only method
(sketch="reach") has E‖∇_ℓF_π(θ̂)‖² ≥ r·V_W at every round, and r is the MMSE residual of the weak clients' aggregated
lower-block offset given everything the server could ever observe. It is a **Bayes** floor; its frequentist form is
the minimax Cor B.1-M. **No positive GPT-2 value of the floor is certified by any measurement in the repo** (see
"Empirical status"). Scope: lm2s runs (M7, sketch="reach", world X) and the small net; **not** LM2's M1–M5
(sketch="all").

## Symbol table

| symbol | meaning |
|---|---|
| K, [K] | number of clients, client index set |
| W, S | weak clients (never report lower blocks) and strong clients; W ∩ S = ∅, W ∪ S = [K] |
| π_k | objective weights, Σ π_k = 1 |
| θ = (θ_ℓ, θ_t) | parameters; ℓ = all lower blocks (below LOWEST), t = all top blocks; dims D_ℓ, D_t, D = D_ℓ + D_t |
| F_k(θ) = ½θᵀH_kθ − b_kᵀθ + c_k | client objective in M0 (H_k symmetric PSD, **deterministic**) |
| b_k = (b_{k,ℓ}, b_{k,t}) | client k's **gradient offset**: b_k = −∇F_k(0), the negative gradient at the reference point θ = 0 (the start point B = 0 of FFA-LoRA). Optimum offset θ_k = H_k^{-1} b_k when H_k ≻ 0 |
| F_π = Σ π_k F_k, H_π = Σ π_k H_k, b_π = Σ π_k b_k | target objective, its Hessian, its linear term; θ*_π = H_π^{-1} b_π, F_π* = F_π(θ*_π) |
| S_π = H_{π,ℓℓ} − H_{π,ℓt} H_{π,tt}^{-1} H_{π,tℓ} | Schur complement of H_π on the lower block (= ((H_π^{-1})_{ℓℓ})^{-1}) |
| S_ℓ = Σ_{k∈W} π_k b_{k,ℓ} | weak clients' aggregated lower-block gradient offset (the unknown) |
| Ξ | all exogenous randomness: oracle noise, participation and crash coins, step counts, server coins, θ_0, the sketch A when exogenous |
| 𝒢 | σ(b_S, (b_{k,t})_{k∈W}, Ξ): everything a top-only server could ever learn |
| ℋ_t | the server's history at round t: every report of every block from every client up to round t, its coins |
| V_W = E‖S_ℓ − E S_ℓ‖² | prior variance of the unknown; = Σ_{k∈W} π_k² D_ℓ τ²_{low,k} if the b_{k,ℓ} are uncorrelated across k |
| τ²_{low,k} = tr Cov(b_{k,ℓ}) / D_ℓ | lower-block heterogeneity (per coordinate) of client k under the prior |
| **r** = E‖S_ℓ − E[S_ℓ \| 𝒢]‖² / V_W | **predictability residual** = 1 − R² of the best (MMSE, possibly nonlinear) predictor of S_ℓ from 𝒢 (r := 0 if V_W = 0); r ∈ [0,1] |
| r_lin | same with E[·\|𝒢] replaced by the best affine predictor in Y = (b_S, (b_{k,t})_{k∈W}); r ≤ r_lin ≤ 1 |
| Σ^{(k)}, Σ^{(k)}_{ℓ\|t} | Cov(b_k); its Schur complement Σ_{ℓℓ} − Σ_{ℓt} Σ_{tt}^+ Σ_{tℓ} |

## Model M0 and assumptions

- **A1 (deterministic curvature — a model restriction).** H_1, …, H_K are fixed, non-random matrices (client-specific
  values allowed, including cross-block parts H_{k,ℓt} ≠ 0); H_π ≻ 0. All client heterogeneity that the prior
  randomises is in the linear terms b_k. This is the linear-tilt setting of `02_math/07` Thm 7.1′ extended to
  deterministic client-specific Hessians. (The proof also lets the server know the H_k; that is harmless *given* A1,
  but A1 itself is a restriction: if curvature is random and correlated with b, the theorem as stated is false —
  referee counterexample `swarm/referee/scripts/b1_random_H_leak.py`. What survives without A1 is Cor B.1-H.)
- **A2 (random offsets).** b = (b_1, …, b_K) is random with E‖b‖² < ∞, prior law P arbitrary (no Gaussianity).
- **A3 (top-only oracle).** At a query point θ, a strong client's oracle returns H_kθ − b_k + ξ, a weak client's
  returns (H_kθ − b_k)_t + ξ_t. Clients may run any local procedure (e.g. a_k SGD steps, any step sizes, mid-round
  crash) whose output is a measurable function of their oracle outputs, the round's start point and Ξ.
  Weak clients send nothing else (no loss values, no lower-block quantities).
- **A4 (exogenous randomness).** Ξ is independent of b. The noise is generated as ξ = φ(θ, ζ) with ζ a component of Ξ,
  so the noise law may depend on the query point but not on b.
- **A5 (strict information structure; no side channel).** The parametrisation (the frozen FFA matrix A), θ_0 and any
  server hyperparameter choice are functions of Ξ and b_S only — not of any weak client's lower-block gradient or loss.
  In `code/lm/fedlora.py` the parametrisation part is `sketch="reach"`; it is **violated by `sketch="all"`** (LM2
  primary runs, Part E), and the hyperparameter part is violated by tuning (η_s, β) on a held-out F_π that includes
  the weak clients' losses (a choice among 4 grid points: a side channel of at most log₂4 = 2 bits per arm).
- **A6 (any server rule).** The server's iterate θ_t and output θ̂ are arbitrary measurable functions of ℋ_t
  (not required to be per-block, linear, or FedNova).

## Statements

**Lemma B1.1 (what a top-block oracle reveals; the cross-block-curvature leak).** (i) General: if F, G are C¹ on a
product of open convex sets U_ℓ × U_t and ∇_tF ≡ ∇_tG on it, then F − G is a function of θ_ℓ alone; conversely
adding any ψ(θ_ℓ) leaves ∇_tF unchanged. So a noiseless top-block oracle queried at *every* point identifies F_k
exactly modulo an "invisible part" ψ_k(θ_ℓ). *Scope:* (i) is an interpretation of what top-only information can
reveal at best; the history contains finitely many noisy queries, and the proof of the theorem does not use (i).
(ii) In M0, ψ_k(θ_ℓ) = ½θ_ℓᵀH_{k,ℓℓ}θ_ℓ − b_{k,ℓ}ᵀθ_ℓ; the cross-block curvature H_{k,tℓ} = H_{k,ℓt}ᵀ and b_{k,t} are
visible. (iii) If optimum offsets are block-separable (θ_k ~ (m, Σ_θ), Σ_θ block-diagonal) and H common, then
Cov(b_k) = HΣ_θH has cross-block part H_{ℓℓ}Σ_{θ,ℓℓ}H_{ℓt} + H_{ℓt}Σ_{θ,tt}H_{tt} ≠ 0 generically: **curvature makes
separable optimum heterogeneity predictable from top-block reports.** Scalar example H = [[1, c],[c, 1]], Σ_θ = I:
r = ((1 − c²)/(1 + c²))².

**Theorem B.1 (Bayes floor, any prior, any rule).** Under A1–A6, for every round t and every ℋ_t-measurable θ̂,
with expectations over the prior P on b and over Ξ:
```
(a)  E ‖∇_ℓ F_π(θ̂)‖²        ≥  E ‖S_ℓ − E[S_ℓ|𝒢]‖²  =  r · V_W                               (gradient units, curvature-free)
(b)  E [F_π(θ̂) − F_π*]      ≥  ½ E tr( S_π^{-1} Cov(S_ℓ | 𝒢) )  ≥  r · V_W / (2 λ_max(S_π))    (loss units)
```
with λ_max(S_π) ≤ λ_max(H_{π,ℓℓ}). (c) Both are equalities for θ̂_B = H_π^{-1} b̃_π, where b̃_π is b_π with S_ℓ
replaced by E[S_ℓ|𝒢] (θ̂_B is 𝒢-measurable; it is ℋ_t-measurable — hence implementable — once the history determines
b_S and b_{W,t}, e.g. noiseless oracles, one query per client). With noisy oracles, approach to the floor is shown
only numerically (Gaussian case, `num/b1_floor_check.out` rows "Bayes-impute"); no convergence theorem is claimed.
(d) liminf_t E[F_π(θ_t) − F_π*] ≥ ½E tr(S_π^{-1}Cov(S_ℓ|𝒢)) for every strict top-only algorithm: the floor holds at
every round, for every stationary law, and for every average of iterates.
(e) **What it says about COVER.** Under COVER's information structure (weak clients report all blocks) the same
argument gives an *information* floor of 0. COVER *as coded* nevertheless has its own *algorithmic* floor: its
mean-field fixed point solves Σ_kρ_kP̄_k∇F_k(θ) = 0 (the minimiser of the participation-tilted Σ_kρ_kF_k as η → 0),
not ∇F_π(θ) = 0 (E.R3 R3.1, E.R4 R4.5, B.2 Prop B.2-W: in M0 with common block-diagonal H and i.i.d. offsets, η → 0,
its stationary-mean lower-block gradient error is Σ_k(ρ_k − π_k)²D_ℓτ²_low = 0.0286·D_ℓτ²_low on the GPT-2 participation
law; the referee's `m0_cover.py` instance gives a
loss-unit COVER floor of 0.065). With participation-corrected (Horvitz–Thompson) weights that algorithmic floor is 0 *in M0 with common H as η → 0*;
with local drift and heterogeneous H_k the mean field weights ρ_kP̄_k, and HT weights do not remove the P̄_k distortion.

**Corollary B.1-G (Gaussian ⇒ r is a Schur-complement ratio).** If in addition the b_k are independent across
clients and jointly Gaussian with known means and covariances Σ^{(k)}, then Cov(S_ℓ|𝒢) = Σ_{k∈W} π_k² Σ^{(k)}_{ℓ|t}
(deterministic), r = r_lin = Σ_W π_k² tr Σ^{(k)}_{ℓ|t} / Σ_W π_k² tr Σ^{(k)}_{ℓℓ}, and (b) reads
`E[F_π(θ̂) − F_π*] ≥ ½ Σ_{k∈W} π_k² tr(S_π^{-1} Σ^{(k)}_{ℓ|t})`. With unknown hyperparameters ψ = (means, covariances)
under any hyperprior, and b_k conditionally independent Gaussian given ψ, the bound holds with E_ψ of the right side.
With a common H this is the number of 07 Thm 7.1′ (no novelty in that special case).

**Corollary B.1-L (distribution-free, linear rules).** Assume A1–A5, only second moments for b, b_k uncorrelated
across clients (for the closed form), and additive martingale-difference noise. Call a rule *linear* if, conditional
on the non-noise part of Ξ (coins, participation, steps), every query point and θ̂ are affine in the oracle outputs
with coefficients not depending on b (FedAvg/FedNova with participation-dependent weights, heavy ball, Nesterov,
fixed-map cross-block borrowing: yes; clipping, Adam, fitted-map borrowing: no). Then (a), (b) hold with r replaced
by r_lin and Cov(S_ℓ|𝒢) by the best-linear-predictor residual covariance; with uncorrelated clients this is
Σ_W π_k² Σ^{(k)}_{ℓ|t}, the same number as Cor B.1-G.

**Corollary B.1-M (frequentist minimax lower bound).** Fix A_k (D_ℓ × D_t), c_k, δ_k > 0 and let
𝔅 = {b : ‖b_{k,ℓ} − c_k − A_kb_{k,t}‖ ≤ δ_k for all k ∈ W} (strong offsets and weak top offsets unrestricted). Under
A1, A3–A6, for every strict top-only rule and every round t,
`sup_{b∈𝔅} E_Ξ[F_π(θ̂) − F_π*] ≥ ½ tr(S_π^{-1}) Σ_{k∈W} π_k² δ_k² / (D_ℓ + 2)`, and the same with
Σ_Wπ_k²δ_k²D_ℓ/(D_ℓ+2) for E‖∇_ℓF_π(θ̂)‖². This is a statement about a worst-case configuration in a class, not
about a fixed set of clients: for GPT-2's five fixed domains a rule tuned to them can beat the Bayes floor on that
realisation without contradicting Thm B.1 or Cor B.1-M.

**Corollary B.1-H (random client-specific curvature: what survives without A1).** Let H_k be random (jointly with
b, arbitrary dependence), H_π ≻ 0 a.s., λ_max(H_π) ≤ L_max a.s., Ξ ⊥ (H, b) and a noise law free of (H, b). Put 𝒢_H := σ(b_S, H_S, (b_{k,t}, H_{k,tℓ}, H_{k,tt})_{k∈W}, Ξ)
(the weak clients' visible curvature included) and V(x) := Σ_{k∈W}π_k(H_{k,ℓℓ}x − b_{k,ℓ}). Then for every ℋ_t-measurable θ̂
```
E‖∇_ℓF_π(θ̂)‖² ≥ E[ inf_{x∈ℝ^{D_ℓ}} tr Cov(V(x) | 𝒢_H) ],      E[F_π(θ̂) − F_π*] ≥ (that) / (2 L_max).
```
If the H_{k,ℓℓ} (k ∈ W) are 𝒢_H-measurable (e.g. deterministic), the right side is E tr Cov(S_ℓ | 𝒢_H): the floor of
Thm B.1(a) with the visible curvature added to the conditioning. In the referee's counterexample H_{k,tℓ} carries
sign(b_{k,ℓ}), so b_{k,ℓ} ∈ 𝒢_H and the floor is 0 — consistent. The Schur-constant loss form of (b) does not survive.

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
distributions of x, Ā, Δ, e. One client per domain, Ā known: r_{U,k} = [tr(Γ M_{x,k}) + tr Σ_{e,k}] /
[tr(Ā M_{x,k} Āᵀ) + tr(Γ M_{x,k}) + tr Σ_{e,k}], M_{x,k} = E x_k x_kᵀ. Within-domain predictability (what the server
would get if Δ_d were known) is only tr Σ_e/V. **The gap between a small within-domain residual and r_U ≈ 1 is
exactly the non-transferable map variance tr(ΓM_x) plus the posterior uncertainty of Ā from few seen domains.**

**Part E (the sketch side channel, addendum item 5).** (E1) For `sketch="all"` the theorem and corollaries hold
verbatim with 𝒢 replaced by 𝒢_all = 𝒢 ∨ σ(A_low) and r by r_all := E‖S_ℓ − E[S_ℓ|𝒢_all]‖²/V_W ≤ r. (E2) A_low is the
top-R (R = 8) input-space singular subspace of a step-0 π-weighted aggregate base-weight gradient computed from
N_SKETCH = 8 sequences per client (fedlora.py l.51, l.170). Even if the server had kept the whole aggregate (it keeps
only the subspace), it would hold one noisy (8-sequence) estimate of the weight-space form of the target at the start
point — a leak bounded by that estimate's noise, not a total leak; how much the subspace alone reveals is **not
determined here** (open). No quantitative bound on r − r_all is claimed. (E3) The leak does **not** change top-only
FedNova's own mean-field fixed-point identity ∇_ℓF_π(θ°) = Π_out,ℓ·∇_ℓF_Out(θ°) (it changes coordinates, not the
aggregation rule); it only weakens the *every-rule* floor.

**Remark B.1-N (beyond quadratics) [SKETCH].** Lemma B1.1(i) gives the general information structure. For non-quadratic
F_k the analogue of (a) holds at θ̂ with Cov(Σ_W π_k ∇ψ_k(θ̂_ℓ) | 𝒢) in place of Cov(S_ℓ|𝒢), provided the invisible
parts ψ_k are independent of 𝒢 given the visible parts; a time-uniform floor needs a uniform lower bound of this
conditional variance over the region the iterates visit (cf. AUDIT_FIXES R-persistent). Not proved here.

## Explicit headline (independent weak clients, equal τ²_low)
```
Φ_B^grad = r · D_ℓ τ²_low · Σ_{k∈W} π_k² ,      Φ_B^loss = r · D_ℓ τ²_low · Σ_{k∈W} π_k² / (2 λ_max(S_π)).
```
GPT-2 config: W = {3,4}, π uniform ⇒ Σ_W π_k² = 0.08.

## Relation to `02_math/07` Thm 7.1′ (for the novelty record)
7.1′ (through training) assumes a common Hessian (linear tilts F_k = F + β_k·θ), Gaussian offsets with known means,
and bounds an estimator of the lower gradient. B.1 keeps the same proof idea (total variance after conditioning on
everything observable) and adds: deterministic client-specific Hessians with cross-block terms; any prior (MMSE r,
not a Schur ratio); the loss-unit constant S_π^{-1}; exact attainment; the frequentist class version (Cor B.1-M);
the random-curvature version with visible curvature conditioned (Cor B.1-H); the unseen-domain structural floor
(Thm B.1-U); the sketch side channel (Part E). With a common H and Gaussian offsets B.1 *is* 7.1′. Any novelty claim
must rest on B.1-U/B.1-H/the r-parametrisation, after a primary-source prior-art check (not done by me).

## What this does NOT claim
It does not claim top-only FedNova attains the floor (it does not predict at all; in `num/b1_floor_check.out` it sits
1.7–3.3× above), nor a floor for non-quadratic models, nor that GPT-2 satisfies A1–A5 or U1–U2, nor any value of r
on GPT-2 in the direction a floor needs, nor a floor for a fixed set of clients (it is a prior average), nor anything
about the sketch="all" runs beyond (E1)–(E3).

## Empirical status of each assumption (GPT-2 X/H/S1) — and what would certify a GPT-2 floor
| assumption / input | status |
|---|---|
| A1 quadratic, deterministic H | model restriction; GPT-2 is non-quadratic and its local curvature is client/data dependent: **not satisfied**, only approximated locally |
| A2 random offsets | modelling device (Bayes average). V_W needs τ²_low: measured **only at the start point, in the sketch="all" basis**, as a 5-client dispersion (≈ (K−1)/K = 0.8 of the random-effects τ²): `WORKLOG.md` C47/G5: X 1.24e-5, H 3.15e-6, S1 2.0e-7 per coordinate. Not measured in the "reach" basis A5 requires. |
| A3 top-only oracle | holds by construction for top-only arms (`fedlora.local`, lowest = L−2) |
| A4 exogenous noise | **unmeasured; likely violated**: minibatch-noise laws are data/domain dependent, so top-block noise statistics may leak domain identity |
| A5 no side channel | **violated** in LM2 primary runs (`sketch="all"`); holds for lm2s (`sketch="reach"`, X) and the small net, except the hyperparameter channel: (η_s, β) chosen on held-out F_π including weak clients (≤ 2 bits per arm) |
| U1–U2 domain-specific maps | unmeasured; D2 is *consistent* with them (within small, new ≈ 1) but does not test independence |
| r (value) | **no lower bound exists in the repo.** D2 (`code/results/lm/separability.txt`) at θ = 0 has (x, z) = (−b_{k,t}, −b_{k,ℓ}) of M0 per pseudo-client; "new" (unseen domain, world X) 0.911 / 1.234 / 0.933 and "within" 0.168 / 0.151 / 0.076 (noise-corrected) are ridge residuals with estimated maps, noisy x and n = 16/19: **upper-type proxies of r_lin ≥ r**. They cannot certify r > 0. |
| non-vacuity | V_W ≈ 0.30–0.38 against ‖∇_ℓF_π(0)‖² ≈ 1.9 (referee, from the D2 logs, start point): the gradient floor is ≈ 16–20 % of the initial lower-gradient energy *if* r ≈ 1, and vacuous for small r. Nothing certifies r ≈ 1. |
| λ_max(S_π) | unmeasured (needed only for loss units) |

**What measurement would certify a positive GPT-2 floor (gradient units), under U1–U2.** By Thm B.1-U,
per unseen client r_{U,k} ≥ [tr(Γ M_{x,k}) + tr Σ_{e,k}]/V_k ≥ tr(Γ M_{x,k})/V_k (V_k := E‖b_{k,ℓ} − Eb_{k,ℓ}‖²; with the π_k²
weights and sums over unseen clients/domains in the pooled form of Thm B.1-U). So one needs a *lower* confidence bound
on tr(ΓM_{x,k}), the
across-domain dispersion of the within-domain cross-block maps: (1) a D2 variant with many domains (≫ 5; e.g. ≥ 20
domains × several shards each), fitting a map per domain from its own shards (in-domain regression is what D2
"within" shows is feasible) and estimating Γ by the debiased between-domain dispersion of the fitted maps (subtract
each map's estimation variance), giving a lower confidence bound on tr(Γ̂M̂_x)/V̂; (2) a test of U2 (between-domain
map correlations ≈ 0); (3) the measurement in the sketch="reach" basis and at the iterates where the floor is to be
applied, not only at θ = 0. For loss units additionally a certified **upper** bound on λ_max(S_π) ≤ λ_max(H_{π,ℓℓ}) along
the trajectory (power iteration gives only a lower estimate of λ_max; an upper bound needs e.g. a Lanczos error bound
or, for a locally PSD Hessian, tr H_{π,ℓℓ} by Hutchinson with a confidence interval). Until (1)–(3) exist, B.1 gives
a GPT-2 number only as a hypothetical "if r = r_proxy".
