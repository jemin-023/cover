# E. Statistical foundations for aggregation (meta-analysis, empirical Bayes, Kalman)

This is the toolbox CHORUS is built from. ✔ = read; ○ = prior knowledge.

---

## E1. Meta-analysis: fixed effects vs random effects
K studies report estimates y_k with within-study variances v_k.
- **Fixed effects (FE):** all studies estimate one θ ⇒ weights `w_k ∝ 1/v_k` (inverse variance). The
  most precise (largest) study dominates without bound.
- **Random effects (RE):** `y_k = μ + b_k + ε_k`, `b_k ~ (0, τ²)`, `ε_k ~ (0, v_k)` ⇒ BLUE of μ uses
  `w_k = 1/(v_k + τ²) ≤ 1/τ²`, so **no study can dominate**, however large. As τ² → 0 it reduces to
  FE; as τ² ≫ v_k it approaches equal weights.
- **DerSimonian–Laird (1986)** method-of-moments estimate of τ²:
  `Q = Σ w_k^{FE}(y_k − ȳ_FE)²`, `τ̂² = max{0, (Q − (K−1)) / (Σw − Σw²/Σw)}`.
  With vector-valued y_k (dimension D), averaging Q over coordinates makes τ̂² precise even for K = 3–5.
- Alternatives: Paule–Mandel, REML, Knapp–Hartung adjustment for small K (○).

**FL mapping.** A client's work-normalised update is a "study" estimating the descent direction.
FedAvg ≈ FE weighting by data size. FIVA (below) is FE by precision × size.
**Nobody we found uses RE weighting with τ² estimated online for federated optimisation** (`gap_analysis.md`).

## E2. James–Stein and empirical Bayes
- James & Stein (1961): for dimension ≥ 3, shrinking the MLE `(1 − (D−2)σ²/‖y‖²)₊ y` dominates it in
  total MSE, for every true mean (frequentist guarantee).
- **Efron & Morris (1973):** shrink each group toward the pooled mean, with the factor estimated from the
  data (empirical Bayes). For the normal hierarchical model `y_k|g_k ~ N(g_k, v_k)`, `g_k ~ N(μ, τ²)` with
  a flat prior on μ:

```
E[g_k | y] = λ_k y_k + (1 − λ_k) μ̂,    λ_k = τ²/(τ² + v_k),    μ̂ = Σ w_j y_j / Σ w_j,  w_j = 1/(v_j+τ²)
```
  This posterior mean is used verbatim in CHORUS; for a target `g_π = Σ π_k g_k` we just take
  `Σ π_k E[g_k|y]` (`02_math/03` §3).
- **Multi-Task Averaging** — Feldman, Gupta, Frigyik, NeurIPS 2012 (arXiv 1107.4390) ✔(abstract): joint
  estimation of T means as convex combinations of single-task estimates; minimum-risk and minimax
  versions often beat James–Stein.
- **Donahue & Kleinberg's fine-grained federation weights = this posterior mean** (see `D_*.md`).

## E3. Bayesian FL methods (what exists)
| Method | What it does | Why it is not our solution |
|---|---|---|
| **FedPA** — Al-Shedivat et al., ICLR 2021 (arXiv 2010.05273) ✔(abstract) | global posterior = product of local Gaussian posteriors (precision-weighted), local covariances via MCMC + shrinkage, computed with delta vectors | Fixed-effects: precision ∝ data ⇒ the data-rich client dominates *more* |
| **FedHB** — Kim & Hospedales, JMLR 2025 (arXiv 2305.04979) ✔(abstract) | hierarchical Bayes: local models drawn from a global variable; VI recovers FedAvg/FedProx as special cases | Personalisation-oriented; no compute/staleness noise model |
| **FIVA** — arXiv 2508.09196 ✔(abstract) | inverse-variance averaging of parameters, weight ∝ sample share × precision, Bayesian variance carry-over with forgetting | FE × size, so dominance is amplified |
| **SureFED** — arXiv 2308.02747 ✔(snippet) | precision-weighted Gaussian posteriors + trust terms | Robustness focus |
| Laplace / online-Laplace FL — arXiv 2102.01936 ○ | Gaussian product at the server | FE |
| **FedEve** — arXiv 2508.14539 ✔ | Kalman fusion of momentum and client average, scalar gain | No per-client model (see `C_*.md`) |
| pFedGPT (EMNLP 2025) ✔(snippet) | hierarchical Bayesian *optimisation* of LoRA aggregation weights (personalised) | Weights tuned by search, not derived |

## E4. Kalman filtering pieces we reuse
- Scalar random walk + white noise: `P⁻ = P + Q`, gain `K = P⁻/(P⁻ + R)`, `P⁺ = (1−K)P⁻`; steady state
  `P* = (−Q + √(Q² + 4QR))/2 ≈ √(QR)` for Q ≪ R (verified numerically, `check_identities.py` [6]).
- **Joseph form** for a non-optimal gain: `P⁺ = (1−K)²P⁻ + K²R` (we use it to track the *true* error
  variance while the gain is chosen by an optimizer-aware criterion).
- **Adaptive (innovation-based) noise estimation** (Mehra 1970): estimate Q from innovation statistics.
  **Warning from our experiments (WORKLOG E4):** when per-round drift is tiny compared with measurement
  noise, this estimator is extremely noisy, and clipping it per round biases it badly. We replaced it
  with a secant curvature measured on a common minibatch.

## E5. SGD as a low-pass filter (why per-round MSE is the wrong criterion)
Linearised SGD around a fixed point with Hessian H, aggregate bias b and noise covariance Σ_ε:
stationary mean offset `−H⁻¹b`, stationary covariance ≈ `(η/2) H⁻¹ Σ_ε` (small η, commuting case). Hence
`E‖θ − θ*‖² ≈ ‖H⁻¹b‖² + (η/2) tr(H⁻¹Σ_ε)`; for H = μI, multiplying by μ² gives `‖b‖² + (ημ/2) tr Σ_ε`.
Zero-mean noise is attenuated by the **noise-transmission factor `c = ημ/2`**; bias is not. Basis of the
optimizer-aware shrinkage in `02_math/03` §5. Its empirical benefit is not yet demonstrated (WORKLOG C10).
