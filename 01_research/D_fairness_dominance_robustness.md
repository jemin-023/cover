# D. Fairness, dominance, and robust aggregation

✔ = read in the paper during this research; ○ = prior knowledge / abstract only.

---

## Fair objectives (change *what* is optimised)
| Method | Objective | Notes |
|---|---|---|
| **q-FFL** — Li, Sanjabi, Beirami, Smith, ICLR 2020 (arXiv 1905.10497) ○ | `min Σ p_k F_k^{q+1}/(q+1)` | Up-weights high-loss clients; needs a Lipschitz estimate; large q → AFL-like |
| **AFL** — Mohri, Sivek, Suresh, ICML 2019 (arXiv 1902.00146) ○ | `min_θ max_{λ∈Δ} Σ λ_k F_k` | Worst-case mixture; good for few clients; not robust to adversaries |
| **TERM** — Li, Beirami, Sanjabi, Smith, ICLR 2021 (arXiv 2007.01162) ✔(snippet) | `(1/t) log Σ p_k e^{t F_k}` | One knob interpolating average and worst case |
| **FedMGDA+** — Hu et al., IEEE TNSE 2022 (arXiv 2006.11489) ✔(snippet) | common descent direction (min-norm point in the convex hull of normalised client updates) | Pareto-stationary; robust to some attacks |
| **PropFair** — Zhang et al., TMLR 2023 (arXiv 2202.01666) ✔(snippet) | proportional fairness ≡ Nash bargaining, `max Σ log(utility_k)` | Convergence to a neighbourhood of the NBS |
| **AdaFed** (arXiv 2401.04993) ○ | adaptive common descent direction | — |

**Why we don't adopt these as the core:** they change the *objective* (often towards the worst-off
client), whereas the PS asks for the opposite guarantee: no client may take over the objective it
was supposed to share. We keep the objective explicit as a **constitution π** (`02_math/01`). These
methods remain options for *choosing* π (for example a TERM-style π).

## Dominance by data size
- FedAvg's `p_k = n_k/n` makes a data-rich client's objective dominate by construction. No paper we
  found **bounds** a client's influence as a function of its data (search notes in `gap_analysis.md`).
- **Zhao et al., COLT 2023, "The Aggregation–Heterogeneity Trade-off in FL"** ✔(abstract): weighted
  M-estimators interpolating FedAvg ↔ local; error = heterogeneity bias + aggregation variance; minimax
  rule FedKNN aggregates ⌊K^{2β/(2β+1)}/(n/σ²)^{1/(2β+1)}⌋ ∨ 1 nearest devices. "More data is not
  necessarily beneficial in the presence of heterogeneity."
- **Donahue & Kleinberg, AAAI 2021 "Model-sharing games" (arXiv 2010.00753)** ✔ (full text). The
  generative model is exactly random effects: player j has θ_j with Var = σ² across players and
  sample noise μ_e. Then:
  - local MSE `μ_e/n_j`;
  - uniform federation MSE `μ_e/N + (Σ_{i≠j} n_i² + (N−n_j)²)σ²/N²`;
  - **optimal fine-grained weights** with `V_i = σ² + μ_e/n_i`:
    `v_jj = (1 + σ² Σ_{i≠j} 1/V_i)/(1 + V_j Σ_{i≠j} 1/V_i)`,
    `v_jk = (1/V_k)(V_j − σ²)/(1 + V_j Σ_{i≠j} 1/V_i)`.
  - With fine-grained federation the grand coalition is core-stable for any sizes. Large players prefer
    local learning under *uniform* federation once `n > μ_e/σ²`.
  - **We proved (numerically, to 1e-17) that these weights equal the empirical-Bayes posterior-mean
    weights** used by CHORUS (`code/check_identities.py` [3]). So CHORUS's shared update is the
    π-average of every client's MSE-optimal personalised estimate, which gives it a game-theoretic
    reading: every client is optimally represented.
- **Optimality and stability in FL** — Donahue & Kleinberg, NeurIPS 2021 (arXiv 2106.09580) ✔(abstract):
  price of anarchy ≤ 9 for stable arrangements.

## Robust aggregation (Byzantine)
| Method | Rule | Comment |
|---|---|---|
| Coordinate-wise median / trimmed mean — Yin et al., ICML 2018 (arXiv 1803.01498) ✔(snippet) | per-coordinate median / trim β | trimmed mean order-optimal under assumptions |
| Krum — Blanchard et al., NeurIPS 2017 ○ | pick update closest to its neighbours | discards information |
| RFA / geometric median — Pillutla, Kakade, Harchaoui, IEEE TSP 2022 (arXiv 1912.13445) ○ | smoothed Weiszfeld | ~3× communication in secure setting |
| Centered clipping — Karimireddy, He, Jaggi, ICML 2021 (arXiv 2012.10333) ○ | clip around previous aggregate (momentum) | uses history |
| Huber-loss aggregation — arXiv 2308.12581 ○ | M-estimator | — |

**Relation to CHORUS:** robust rules bound influence by discarding or clipping *data*. CHORUS bounds it
by *statistics*: weight ≤ 1/τ² whatever a client reports. A client that lies about its variance
(σ² = 0) still cannot exceed the ceiling (`02_math/04` Thm 1). Kalman innovation tests (normalised
innovation squared) additionally flag inconsistent reports. A Huber-type reweighting can be layered on top.

## Take-aways
1. Fair-FL literature changes the objective; robust-FL literature discards data. Neither gives the
   PS's guarantee: a fixed, explicit objective that **no client can quietly take over, including
   through step counts, availability or update norms**.
2. The random-effects model from statistics and from Donahue–Kleinberg's game theory is the right
   lens. Between-client heterogeneity τ² is exactly what should cap the influence of a precise
   (data-rich) client.
