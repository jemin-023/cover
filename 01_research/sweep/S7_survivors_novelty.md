# S7 survivors — novelty check for Idea X and Idea Y (2026-10-22)

Read-only arXiv API sweep (`export.arxiv.org/api/query`, Atom XML, titles + abstracts only). 48 queries, 3 s spacing, 193 unique records. "Useful" below is a judgment: records that directly bear on the novelty question for X or Y, not mere keyword matches. No paper is listed that the API did not return.

## Queries run

| # | query (`all:` fields) | total / useful |
|---|---|---|
| 1 | `"federated learning" AND "fixed effects"` | 1 / 0 |
| 2 | `"federated learning" AND "client offset"` | 0 / 0 |
| 3 | `"federated learning" AND "control variate" AND "partial participation"` | 1 / 0 |
| 4 | `"federated learning" AND "client drift" AND "partial participation"` | 7 / 3 |
| 5 | `"federated learning" AND "stale update" AND "correction"` | 0 / 0 |
| 6 | `"federated learning" AND "Hessian similarity"` | 6 / 3 |
| 7 | `"federated learning" AND "inverse variance" AND "aggregation"` | 2 / 1 |
| 8 | `"federated learning" AND "Kalman filter"` | 5 / 0 |
| 9 | `"federated learning" AND "panel data"` | 0 / 0 |
| 10 | `"federated learning" AND "departed clients"` | 1 / 0 |
| 11 | `"federated learning" AND "unbiased aggregation" AND "partial participation"` | 0 / 0 |
| 12 | `"federated learning" AND "missing" AND "layer" AND "gradient"` | 3 / 1 |
| 13 | `"federated learning" AND "heterogeneous" AND "lower layers"` | 3 / 1 |
| 14 | `"cross-layer" AND "federated learning"` | 19 / 2 |
| 15 | `"federated learning" AND "partial training"` | 12 / 4 |
| 16 | `"synthetic gradients" AND "federated"` | 0 / 0 |
| 17 | `"federated learning" AND "heterogeneous models" AND "depth"` | 1 / 1 |
| 18 | `"federated learning" AND "client sampling" AND "bias"` | 7 / 2 |
| 19 | `"federated learning" AND "imputation" AND "gradient"` | 0 / 0 |
| 20 | `"FedVARP" OR "MIFA" OR "FedAU" OR "FedEve"` | 16 / 6 |
| 21 | `"federated learning" AND "two-way fixed effects"` | 0 / 0 |
| 22 | `"federated learning" AND "weak clients"` | 7 / 3 |
| 23 | `"federated learning" AND "stale" AND "aggregation" AND "variance"` | 5 / 3 |
| 24 | `"federated learning" AND "personalized" AND "offset" AND "global"` | 1 / 0 |
| 25 | `"federated learning" AND "layer-wise" AND "heterogeneous"` | 42 / 4 |
| 26 | `"federated learning" AND "aggregation bias"` | 9 / 2 |
| 27 | `"federated learning" AND "variance reduction" AND "partial participation"` | 5 / 2 |
| 28 | `"DepthFL"` | 0 / 0 |
| 29 | `"federated learning" AND "missing layers"` | 0 / 0 |
| 30 | `"federated learning" AND "gradient imputation"` | 0 / 0 |
| 31 | `"synthetic gradients"` | 24 / 1 |
| 32 | `"federated learning" AND "knowledge distillation" AND "weak clients"` | 2 / 2 |
| 33 | `"federated learning" AND "client unavailability"` | 4 / 4 |
| 34 | `"federated learning" AND "momentum" AND "partial participation"` | 8 / 3 |
| 35 | `"federated learning" AND "random effects"` | 2 / 2 |
| 36 | `"federated learning" AND "regression" AND "missing" AND "update"` | 0 / 0 |
| 37 | `"federated learning" AND "fixed effect"` | 1 / 0 |
| 38 | `"federated learning" AND "missing data" AND "imputation"` | 7 / 1 |
| 39 | `"federated learning" AND "counterfactual"` | 12 / 1 |
| 40 | `"federated learning" AND "bias correction" AND "aggregation"` | 4 / 2 |
| 41 | `"federated learning" AND "meta-analysis"` | 9 / 1 |
| 42 | `"federated learning" AND "layer" AND "regression" AND "gradient"` | 3 / 0 |
| 43 | `"federated learning" AND "gradient prediction"` | 1 / 1 |
| 44 | `"federated learning" AND "module" AND "missing" AND "aggregation"` | 2 / 0 |
| 45 | `"federated learning" AND "co-kriging"` | 0 / 0 |
| 46 | `"federated learning" AND "two-phase sampling"` | 0 / 0 |
| 47 | `"federated learning" AND "matrix completion" AND "gradient"` | 2 / 0 |
| 48 | `"federated learning" AND "surrogate" AND "gradient" AND "client"` | 19 / 0 |

Notes:
- `all:"federated learning" AND all:"client offset"`, `"panel data"`, `"two-way fixed effects"`, `"co-kriging"`, `"two-phase sampling"`, `"gradient imputation"` and `"missing layers"` are empty on arXiv. The vocabulary of X and Y is genuinely unused in FL titles/abstracts.
- `"fixed effect(s)"` exists only in a federated GWAS meta-analysis paper (2609.02227), which does inverse-variance-weighted fixed-effect meta-analysis of per-site summary statistics, not of model updates.
- `"DepthFL"` returns 0 arXiv hits (the well-known DepthFL work is not indexed under that string; not verified here).
- `"synthetic gradients" AND "federated"` is empty; synthetic gradients exist only in the single-network / on-device literature.

## Closest prior work

| # | title | arXiv | year | what it does (abstract-level) | relation / difference |
|---|---|---|---|---|---|
| 1 | FedAR: Addressing Client Unavailability in Federated Learning with Local Update Approximation and Rectification | 2407.19103 | 2024 | Server keeps each client's latest update as a surrogate for its current update and assigns per-client weights so available and unavailable clients both shape the global model; optimal rates under unavailability. | Closest full mechanism to X: same "stored per-client state + target over all clients", but the surrogate is a raw stale update; no common-direction/client-offset decomposition, no EMA drift, no inverse-variance pooling. |
| 2 | FedVARP: Tackling the Variance Due to Partial Client Participation in Federated Learning | 2207.14130 | 2022 | Server stores the most recent update per client and uses non-participants' stored updates as surrogates; variance-reduced aggregation, plus a clustering variant for memory. | X's imputation step is essentially this, with a structured offset model instead of raw staleness. No drift model and no IV weights in FedVARP. |
| 3 | Asking the Crowd the Right Question: Bias-Cancelling Weights for Federated Learning (CROWD) | 2610.04671 | 2026 | Models each client as the common truth plus an independent distortion (bias + noise), recovers per-client second moments from disagreement, subtracts estimated client biases, and weights by inverse error energy; matches a Bayesian minimax bound. | Statistically the closest paper to X: common effect + persistent client bias + noise, and inverse-variance/error-energy weighting. Differs in that it stops at weighting (no absent-client imputation, no target over every client ever seen, no EMA-drifting offsets). Read this first. |
| 4 | FedStale: leveraging stale client updates in federated learning | 2405.04171 | 2024 | Global update is a convex combination of fresh participating updates and stale non-participating ones; interpolates FedAvg and FedVARP; analyzes heterogeneous participation. | X's present/absent mixing is a special case with one scalar weight; FedStale has no client-specific offsets. |
| 5 | FedSteer: Taming Extreme Gradient Staleness in Federated Learning with Corrective Projections and Caching | 2606.10124 | 2026 | Caches recent client gradients, builds a gradient subspace, and projects stale gradients along the evolved subspace to "steer" them to the current objective. | Same goal as X's drifting offsets, but a subspace projection rather than an additive common + client-offset decomposition. |
| 6 | Fast Federated Learning in the Presence of Arbitrary Device Unavailability (MIFA) | 2106.04159 | 2021 | Memorizes the latest update of each device and corrects gradient bias from unavailability; minimax-optimal rates for convex and non-convex smooth losses. | Origin of the "memorized per-client surrogate" family that X extends; no fixed-effects structure. |
| 7 | A Lightweight Method for Tackling Unknown Participation Statistics in Federated Averaging (FedAU) | 2306.03401 | 2023 | Adapts FedAvg aggregation weights online from participation history so the iterates converge to the original FL objective despite unknown heterogeneous participation. | X's π_k target over all clients is adjacent, but FedAU only reweights updates that arrive; it does not synthesize absent clients' updates. |
| 8 | FedEve: On Bridging the Client Drift and Period Drift for Cross-device Federated Learning | 2508.14539 | 2025 | Identifies "period drift" caused by partial participation changing the per-round objective, and compensates it with a predict-observe framework. | Same failure mode as X (participation-induced bias), but the remedy is drift compensation, not a two-way FE estimator with per-client offsets. |
| 9 | FedPop: A Bayesian Approach for Personalised Federated Learning | 2206.03611 | 2022 | Recasts personalised FL as a population model: fixed common population parameters plus client-specific random effects, inferred by federated MCMC. | Exactly the fixed + random-effects vocabulary of X, but for personalisation and uncertainty quantification, not for aggregating or imputing updates. |
| 10 | FedCFA: Alleviating Simpson's Paradox in Model Aggregation with Counterfactual Federated Learning | 2412.18904 | 2024 | Generates counterfactual samples by replacing client-specific data factors with global-average factors, aligning local and global distributions. | The "client effect vs common effect" intuition of X at the data level, not at the update level; no estimator. |
| 11 | CTP-FL: Common-Trajectory Gradient Prediction for Federated Learning | 2609.35130 | 2026 | All clients evaluate gradients along one shared predicted trajectory built from the previous global direction; the aggregate is an unbiased estimate of the global gradient along that path. | Uses a common direction like X's μ_t, but every client is present and there are no client offsets or missing-client targets. |
| 12 | Efficient Federated Learning against Heterogeneous and Non-stationary Client Unavailability (FedAPM) | 2409.17446 | 2024 | O(1)-memory compensation for missed computations plus implicit gossiping under heterogeneous, non-stationary availability; linear speedup. | Same availability setting; no per-client offset model or IV pooling. |
| 13 | Resilience Beyond Stationary Client Unavailability: Unlocking Efficient and Unbiased Federated Learning (FedSWE) | 2609.04763 | 2026 | Compensates missed computations and diffuses updates to remain unbiased under non-stationary stochastic availability. | A stabilization algorithm, not a statistical decomposition of updates into common and client effects. |
| 14 | Towards Bias Correction of FedAvg over Nonuniform and Time-Varying Communications (FedPBC) | 2306.00280 | 2023 | Shows FedAvg fails under non-uniform unknown link probabilities; postpones broadcast so active clients mix, restoring convergence to the original objective. | Communication-schedule fix, not an aggregation estimator; no client offsets. |
| 15 | Delayed Momentum Aggregation: Communication-efficient Byzantine-robust Federated Learning with Partial Participation (DeMoA) | 2509.02970 | 2025 | Server aggregates cached momentum of non-sampled clients together with fresh momentum from sampled clients. | Same "keep state for the absent and mix it in" pattern, but with momentum and a Byzantine-robustness goal; no offsets or IV weights. |
| 16 | FIVA: Federated Inverse Variance Averaging for Universal CT Segmentation with Uncertainty Estimation | 2508.09196 | 2025 | Bayesian-inspired aggregation of client weights using per-client uncertainty, i.e. inverse-variance weights, plus predictive uncertainty. | X's inverse-variance pooling ingredient, already published, but without bias/offset correction or imputation. |
| 17 | FedGS: Federated Graph-based Sampling with Arbitrary Client Availability | 2211.13975 | 2022 | Graph-based client sampling that reduces long-term bias under arbitrary availability. | Attacks the same bias by sampling, not by modelling per-client effects. |
| 18 | Fed-MIWAE: Federated Imputation of Incomplete Data via Deep Generative Models | 2304.08054 | 2023 | Federated deep generative model that imputes missing feature values locally without sharing data. | "Imputation" here is data-level, not update/ gradient-level; shows the term is unclaimed for updates. |
| 19 | Towards Global Federated Genome-Wide Association Meta-Analysis Using GA4GH TES | 2609.02227 | 2026 | Federated GWAS pipeline whose server performs inverse-variance-weighted fixed-effect meta-analysis of site summary statistics. | Owns the exact "fixed effect + inverse variance" phrase, but the object is a scalar effect estimate, not a model-update trajectory. |
| 20 | Embracing Federated Learning: Enabling Weak Client Participation via Partial Model Training (EmbracingFL) | 2406.15125 | 2024 | Each client trains as many consecutive output-side layers as its memory allows; convergence to a neighbourhood of stationary points; beats width-reduction baselines. | Closest framing to Y: weak clients train only top layers. Missing lower layers are simply not trained or aggregated; there is no prediction of them from the top-layer update. |
| 21 | No One Left Behind: Inclusive Federated Learning over Heterogeneous Devices (InclusiveFL) | 2202.08036 | 2022 | Assigns different-size local models to clients and transfers knowledge from big to small models with momentum knowledge distillation. | Solves weak-client participation by distillation, not by imputing missing-layer gradients. |
| 22 | FedRolex: Model-Heterogeneous Federated Learning with Rolling Sub-Model Extraction | 2212.01548 | 2022 | Partial-training scheme that rolls a sub-model window over the global model so every part gets trained over time. | Ensures coverage over rounds; does not estimate a specific client's missing lower-layer update. |
| 23 | FedPLT: Scalable, Resource-Efficient, and Heterogeneity-Aware Federated Learning via Partial Layer Training | 2605.02337 | 2026 | Assigns client-specific structured portions of the model according to compute/communication capacity. | Layer assignment, not cross-layer synthesis; no regression. |
| 24 | FedJigsaw: Multi-Agent Collaborative Model Reassembly for Decentralized Heterogeneous Federated Learning | 2608.01861 | 2026 | Clients assemble personalized models from reusable modules learned from neighbours in a decentralized setting. | Architecture assembly, not prediction of missing updates. |
| 25 | Stragglers-Aware Low-Latency Synchronous Federated Learning via Layer-Wise Model Updates (SALF) | 2403.18375 | 2024 | Stragglers send partial per-layer gradients; each global layer is updated from its own contributor set, with convergence guarantees. | Uses only real partial gradients; no imputation of the layers a weak client never computed. |
| 26 | Internal Cross-layer Gradients for Extending Homogeneity to Heterogeneity in Federated Learning (InCo) | 2308.11464 | 2023 | Mixes shallow-layer and deep-layer gradients inside the server model to raise layer similarity under system heterogeneity; plugs into FedAvg/FedProx/SCAFFOLD/MOON. | Closest mechanism to Y: cross-layer gradient borrowing, but as augmentation of present gradients, not a per-client regression predicting absent lower layers. |
| 27 | Optimization with Access to Auxiliary Information | 2206.00395 | 2022 | Target gradients are expensive/unavailable but cheap auxiliary gradients exist; two algorithms with provable benefit under Hessian similarity. | The theoretical template for "predict a missing gradient from a related one", but generic: no federation, no cross-client regression, no two-phase sampling. |
| 28 | Decoupled Neural Interfaces using Synthetic Gradients | 1608.05343 | 2016 | A learned model predicts future backpropagated gradients so layers/modules can update without update locking. | Mechanism ancestor of Y (learned gradient prediction), but within one network; no clients, no missing layers, no statistical estimator. |
| 29 | Efficient Wireless Federated Learning with Partial Model Aggregation (PMA-FL) | 2204.09746 | 2022 | Aggregates lower layers at the server and keeps upper layers local for personalization. | A split of which layers are aggregated, not a prediction of a client's missing lower-layer update. |
| 30 | TimelyFL: Heterogeneity-aware Asynchronous Federated Learning with Adaptive Partial Training | 2304.06947 | 2023 | Adjusts each client's local training workload to its real-time resources so more clients join without staleness. | Workload adaptation only; no missing-layer gradient estimation. |
| 31 | FedEL: Federated Elastic Learning for Heterogeneous Devices | 2509.16902 | 2025 | Window-based partial training with dynamic tensor selection and tensor-importance adjustment. | Selects which tensors to train; does not impute the unselected ones. |
| 32 | Towards Layer-Wise Personalized Federated Learning: Adaptive Layer Disentanglement via Conflicting Gradients (FedLAG) | 2410.02845 | 2024 | Uses layer-level gradient conflict to set layer-wise aggregation weights in personalized FL. | Reweights layers, does not synthesize a missing layer's update. |
| 33 | FedFIbOS: Fisher Importance based Optimal Submodelling for Heterogeneous Federated Learning | 2609.19559 | 2026 | Chooses capacity-constrained submodels by Fisher importance with convergence justification. | Submodel selection, not cross-layer gradient imputation. |

## Verdict for X and Y

**Idea X (two-way fixed-effects aggregation): high novelty risk.** Every moving part is already in print — cached per-client surrogate updates (FedVARP, FedAR, MIFA), fresh/stale mixing under skewed participation (FedStale, FedSteer, DeMoA), participation-history reweighting (FedAU, FedGS), and even the exact common-truth + client-bias + inverse-variance statistical model (CROWD, 2610.04671, three weeks before this sweep); the EMA-drifting offsets and the two-way fixed-effects label are a thin delta over that cluster. A reviewer will read it as FedAR/FedVARP plus a bias-corrected weighting scheme, so the burden is to prove the offset model buys something those papers provably cannot do (e.g. a rate that degrades with offset drift rather than staleness), not merely to show a better toy accuracy.

**Idea Y (cross-layer borrowing for weak clients): medium novelty risk.** Weak-client partial training is saturated (EmbracingFL, InclusiveFL, FedRolex, FedPLT, FedJigsaw) and cross-layer gradient mixing already exists (InCo), while synthetic gradients supply the learned-predictor mechanism, but none of the 193 returned records fits a cross-client regression on full-training clients to predict a weak client's missing lower-layer update from its observed top-layer update; the specific two-phase/co-kriging estimator appears unclaimed on arXiv. The risk is that reviewers view it as "synthetic gradients applied to heterogeneous-depth FL", so the contribution must be the identification argument (why top-layer updates are a sufficient statistic for the missing lower-layer update, and under what heterogeneity it fails), not the regression itself.

Confidence: medium. This is an arXiv-abstract sweep only; OpenReview, PMLR/NeurIPS/ICML proceedings, and non-arXiv venues (e.g. the DepthFL line) were not searched, and several 2026 records are very recent and may be unrefereed.
