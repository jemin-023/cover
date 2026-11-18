# §5.3 numerical falsification — B.1 (prover-2, predictability-residual floor), falsifier

Script (own code; prover-2's `num/b1_*` not used or imported): `swarm/falsifier/check_B1.py` → `check_B1.out`.
Seeds 2101–2110. MC sizes 400k test draws (200k train draws for fitted rules); "OK" means value ≥ floor − 3 SE.
**Overall: PASS on every sub-claim tested. No violation of any stated bound in 14 checks / ~150 estimator-floor
comparisons.**

## (a) Thm B.1 (a),(c) and Cor B.1-G — Gaussian M0, deterministic client-specific curvature: PASS
Model: K = 5, π uniform, W = {3,4}, D_ℓ = D_t = 2; each H_k an independent random SPD matrix (eigenvalues in [0.5, 2],
generic eigenvectors, so cross-block H_{k,ℓt} ≠ 0); b_k ~ N(μ_k, Σ^{(k)}) independent, Σ^{(k)} random SPD with ℓ–t
cross-covariance. Floor r·V_W = Σ_W π_k² tr Σ^{(k)}_{ℓ|t} (Cor B.1-G).

| seed | r | floor (grad) | Bayes posterior mean | best other rule (ratio to floor) | worst rule |
|---|---|---|---|---|---|
| 2101 | 0.930 | 0.17060 | 0.17049 ± 0.00027 (0.999) | tuned linear 0.9994, quad features 0.9995, Bayes-from-noisy (s²=0.01) 1.0004 | ridge λ=0.1: 17.8× |
| 2102 | 0.906 | 0.11492 | 0.11499 ± 0.00018 (1.001) | tuned linear 1.0007 | ridge λ=0.1: 8.4× |
| 2103 | 0.819 | 0.09661 | 0.09629 ± 0.00017 (0.997, −1.9 SE) | tuned linear 0.9968 | ridge λ=0.1: 14.7× |

Rules tried (all ℋ_t- or 𝒢-measurable): Bayes posterior mean θ̂_B = H_π^{-1}b̃_π; prior-mean imputation (= r = 1
rule: lands exactly on V_W); top-only FedNova mean-field fixed point and a **literal** noisy top-only FedNova local-SGD
run (T = 300 rounds, 5 local steps, σ = 0.3); ridge cross-block map fitted per draw on the 3 strong clients
(λ ∈ {0.1, 1, 10}) and applied to the weak clients' top offsets; least-squares-tuned linear rules on all observables
(one tuned for the gradient metric, one for loss); quadratic + tanh feature rule; Bayes + 3 random linear
perturbations; Bayes from noisy top reports (s² ∈ {1, 0.1, 0.01}, approaches the floor from above as s² → 0).
- Attainment (c): Bayes is within 3 SE of the floor in both units on all three seeds. Tuned linear rules converge to
  the same value (Gaussian ⇒ linear MMSE = MMSE), never below.
- Top-only FedNova sits at 2.9–13.8× the floor here (larger than prover-2's 1.7–3.3× because my H_k are
  heterogeneous with cross-block terms: FedNova's lower-block fixed point uses the strong clients' curvature only).
- Literal SGD agrees with the fixed point (13.80 vs 13.68, 3.24 vs 2.87 (stationary noise), 6.58 vs 6.52).

**Non-Gaussian prior (Thm B.1 "any prior"; seed 2104):** b_{k,ℓ} = μ + A_k tanh(b_{k,t} − μ_t) + e_k. MMSE floor
Σ_W π_k² tr Σ_{e,k} = 0.02079 (r = 0.160). Bayes (uses tanh) 0.02082 ± 0.00004 (1.001): attained. Best linear rule
1.272× (r_lin > r, as Cor B.1-L says it must), quadratic+tanh features 1.077×. Nothing below the floor. PASS.

## (b) Boundary of A1: random curvature correlated with b — Thm B.1 fails, Cor B.1-H holds: PASS (both as stated)
Scalar blocks, b_k ~ N(0, I₂) iid (so r = 1 and the Thm B.1 floor computed with 𝒢 is Σ_W π² = 0.080);
H_k = [[H_{k,ℓℓ}, h_k],[h_k, 1]], h_k = 0.5 tanh(b_{k,ℓ} + ν_k), ν ~ N(0, s_ν²). The weak clients' h_k is read off
literally by two noiseless top-only queries (θ = (1,0) and (0,0)), so the rule is a strict top-only rule.
Cor B.1-H floor E inf_x tr Cov(V(x)|𝒢_H) computed per draw by 40-point Gauss–Hermite quadrature; L_max = empirical
sup λ_max(H_π) (smallest valid constant ⇒ strongest test).

| seed | variant | Thm B.1 floor | Cor B.1-H floor | H-aware attainer | curvature-blind Bayes | top-only FedNova |
|---|---|---|---|---|---|---|
| 2107 | H_ℓℓ = 1, s_ν = 0.5 | 0.080 | 0.01600 | 0.01601 ± 0.00004 | 0.0801 (5.0×) | 8.8× |
| 2108 | H_ℓℓ = 1, s_ν = 1.0 | 0.080 | 0.04000 | 0.03996 ± 0.00009 | 2.0× | 3.5× |
| 2109 | hidden H_ℓℓ = 1 + 0.3 tanh(b_ℓ), s_ν = 0.5 | 0.080 | 0.00225 | 0.00226 ± 0.00001 | 35.7× | 66.9× |
| 2110 | hidden H_ℓℓ, s_ν = 0.2 | 0.080 | 0.00044 | 0.00043 ± 0.000004 | 183× | 345× |

- **Thm B.1 without A1 is false** (as the statement says): the H-aware top-only rule beats 0.080 by 2–180× on every
  seed. Confirms the referee counterexample in a smoother (non-degenerate) family.
- **Cor B.1-H holds and is attained in gradient units**: no rule goes below its floor; the attainer (θ_ℓ = x*, θ_t
  chosen to zero the conditional mean of ∇_ℓF_π) hits it within 3 SE. In the hidden-H_ℓℓ variant the inf over x is
  active: the naive H-aware plug-in (impute b_ℓ and H_ℓℓ by posterior means, solve) sits at 7.2× the floor, so the
  inf_x term matters and is correctly placed.
- Loss form floor/(2 L_max): holds for every rule (plug-in 1.5× / 12×). Not tight here, and the gradient attainer
  has huge loss (θ_t = −…/Σπ_k h_k blows up when Σπ h ≈ 0): the gradient and loss floors are not attained by the same
  rule, consistent with the statement's claim that "the Schur-constant loss form of (b) does not survive". Not a
  defect, but the statement could say that Cor B.1-H's loss form is not shown to be attainable.

## (c) Loss-unit constant 1/(2 λ_max(S_π)): PASS
- On seeds 2101–2104 every rule satisfies E[F − F*] ≥ ½ tr(S_π^{-1}Cov(S_ℓ|𝒢)) (Bayes attains it: ratios 0.9994,
  1.0006, 0.9968, 1.0014) and hence the weaker r V_W/(2λ_max(S_π)). λ_max(S_π) ≤ λ_max(H_{π,ℓℓ}) held in all four
  (1.067 ≤ 1.069, 1.053 ≤ 1.055, 1.323 ≤ 1.343, 1.276 ≤ 1.279).
- **Tightness** (seeds 2105, 2106): with Cov(S_ℓ|𝒢) rank one along the top eigenvector of S_π, Bayes excess
  0.03377 ± 0.00008 vs rV/(2λ_max) = 0.03386, and 0.03371 ± 0.00008 vs 0.03363: the constant is attained, so it
  cannot be improved in general. A larger constant 1/(2λ_min(S_π)) (0.0354, 0.0447) is violated, as it must be.
  The coarser 1/(2λ_max(H_{π,ℓℓ})) (0.03372, 0.03337) is valid but not tight.

## What this check does NOT cover
Thm B.1-U, Cor B.1-M (minimax), Part E (sketch side channel), Remark B.1-N. No GPT-2 quantity is tested (the statement
claims none). The non-Gaussian check uses one prior family (tanh map + Gaussian noise).
