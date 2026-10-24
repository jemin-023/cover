# Topic 4: optimizer-invariant / adaptive-optimizer-aware aggregation — sweep log (2026-10-22)

Stopped early because the coordinator asked us to wrap up and the session's web-search budget ran out. Items marked
"(abstract only)" were not checked against full text. Items marked "(not checked)" were never opened.

## Queries run
- local adaptive optimizer FL objective inconsistency Adam preconditioner aggregation → web → 2 (Wang et al. 2106.02305, FedNova)
- Momentum benefits non-IID FL simply and provably Cheng → web → 1
- FedLALR local adaptive learning rate linear speedup → web → 3 (FedLALR, Fed-LAMB, FedLADA)
- FedDA restarted dual averaging → web → 1
- aggregating second-moment estimates Adam FL / clients send optimizer states → web → 2 (FedAdamW, refs to FAFED/FedLADA)
- signSGD majority vote FL heterogeneous robustness → web → 4 (Chen et al. 1906.01736, Jin et al. 2002.10940, signSGD-FV)
- FedNAR normalized annealing regularization → web → 1
- server momentum FL theory FedAvgM partial participation → web → 2 (Sun et al. AAAI'24 FedGM)
- MIME mimicking centralized algorithms → web → 1
- FedCAMS / FedAMS → web → 1
- model merging uncertainty-based gradient matching / Adam second moment precision weighting → web → 2 (Daheim et al., "Fishers for free")
- Efficient adaptive federated optimization FedAda2 → web → 1
- federated LoRA AdamW optimizer-state aggregation drift → web → 3 (FedGaLore, ILoRA, FedAdamW)
- Momentum ensures convergence of signSGD (Sun et al.) → web → 2
- FedNova generalized to adaptive local solver → web → 0 direct hits (the closest is Wang et al. 2106.02305; see below)
- Local Adam convergence (Cheng & Glasgow) → web → 1
- On the role of server momentum in FL (FedGM) → web → 1
- Momentum provably improves error feedback → web → 1
- z-SignFedAvg → web → 1
- Kalman filter server aggregation / momentum as estimator → web → 3 (FedEve [already in notes], FedGLOMO, DOMO)
- Fisher-weighted aggregation FL (FedFisher/FedFish/FIPA) → web → 4
- importance weighting ineffective with Adam → web → 1 (indirect)
- normalized client updates / scale-invariant aggregation → web → 1 (FedMRUR)
- FedLion / distributed Lion → web → 1
- Local AdaAlter → web → 1
- Understanding outer optimizers in local SGD (Khaled et al.) → web → 1
- DiLoCo inner AdamW / outer Nesterov theory → web → 3 (DiLoCo, MuLoCo, SNOO; abstract only)
- FedLADA amended optimizer → web → 1
- Dissecting Adam (Balles & Hennig) → web → 1
- client-sampling variance and server momentum / heavy-ball denoising → web → 2 (GHBM, DeMoA)
- shared preconditioner fixed during local round → web → 3 (Local methods with scaling, FedPAC, PreFed)
- signSGD majority vote fault tolerant (Bernstein ICLR'19) → web → 1
- Bayesian filtering unifies adaptive optimizers (Aitchison) → web → 1
- Adam scale invariance and client weights ignored → web → 0 (no paper found)
- per-coordinate SNR / inverse-variance weighted aggregation → web → 2 (FIVA [already in notes], 2101.06171)
- FAILED (budget): "local Adam heterogeneous noise → implicit client weighting / dominance"; "Allouah et al. robust
  aggregation lower bound under heterogeneity". These are **not checked**.

## Closest prior work
| paper (authors, venue year, arXiv id/URL) | what it proves / does (1–2 lines, precise) | relevance to us |
|---|---|---|
| Wang, Xu, Garrett, Charles, Liu, Joshi, "Local Adaptivity in FL: Convergence and Consistency", arXiv 2106.02305 (2021; no venue listed on abs page) | On quadratics with fixed client preconditioner P_i, the FedOpt fixed point is x̃ → (Σ w_i τ_i η_i P_i H_i)^{-1} Σ w_i τ_i η_i P_i H_i x_i* ≠ x*. The bias does not vanish as η→0 when P_i, τ_i or η_i differ (Thm 2). Thm 1: under a contractive local operator plus bounded cumulative variance, convergence to x̃. Fixes: restart optimizer states; a **local correction** where the client sends N_i^{-1}(x−A_i(x)) with N_i=η_i Σ_k P_i^(k); a **global correction** that rescales by N_s=Σ w_i N_i^{-1}. (Full text read via ar5iv, first ~75%.) | **Closest.** This is already "FedNova for preconditioned solvers". It shows that local Adam enters the effective weight as w_i·τ_i·η_i·P_i, per coordinate. It does NOT frame this as influence/dominance and has no variance-aware (precision) weighting. |
| Cheng, Huang, Wu, Yuan, "Momentum Benefits Non-IID FL Simply and Provably", ICLR 2024, arXiv 2306.16504 | FedAvg-M: the client step uses βĝ + (1−β)g^r, where g^r is the server's global momentum (round-level). Under L-smoothness and bounded variance only (no heterogeneity bound): E‖∇f‖² ≲ √(LΔσ²/(NKR)) + LΔ/R. SCAFFOLD-M with S-of-N sampling: √(LΔσ²/(SKR)) + (LΔ/R)(1+N^{2/3}/S). VR variants give (·)^{2/3} rates. (HTML read.) | Server-anchored momentum removes the heterogeneity term. It is a pure SGD analysis with no preconditioning, and momentum acts as drift anchor rather than denoiser. |
| Khaled, Kale, Douillard, Jin, Fergus, Zaheer, "Understanding Outer Optimizers in Local SGD", NeurIPS 2025, arXiv 2509.10439 | **i.i.d. data, convex**. Outer heavy-ball x_{r+1}=x_r+γΔ+μ(x_r−x_{r−1}). Thm 1: O(D²/(ηγRH) + ησ²max(γ,1)/M + Lη²σ²H). Momentum only changes the effective lr to γ/(1−μ) and *adds* ηγμσ²/((1−μ)M), so it gives no variance reduction. Outer Nesterov improves the R-dependence. (HTML read.) | Direct evidence that the current theory does **not** support "server momentum = temporal denoiser". It also leaves heterogeneity open (stated as future work). |
| Zaccone, Karimireddy, Masone, Ciccone, "Generalized Heavy-Ball Momentum" (GHBM), TMLR 2025, arXiv 2311.18578 | Claims classical server momentum is biased toward recently sampled clients under partial participation, which is why it fails to beat FedAvg. GHBM converges under unbounded heterogeneity with **cyclic** participation. (abstract only) | Relevant to R3/R4: server momentum *amplifies* recency, a dominance channel through participation timing. |
| Sun, Wu, Huang, Zhang, "On the Role of Server Momentum in FL" (FedGM), AAAI 2024, arXiv 2312.12670 | General server-momentum family (lr, momentum, instant discount factor) plus a stagewise scheduler. Convergence under heterogeneous/asynchronous local computation, full and partial participation. (abstract only) | Server-momentum theory with system heterogeneity. No noise-optimal β, no preconditioning. |
| FedAdamW, arXiv 2510.27486 (AAAI 2026) | Clients send Δ_i plus a **block-mean of the Adam second moment** v̄_i; the server averages v̄ and re-initialises clients' v. m is reset each round. Thm 1 (β1=0, λ=0, uniform 1/S average): O(√(LΔσ²/(SKRε²)) + LΔ/R). Thm 2 is a PAC-Bayes generalization bound in terms of v. (HTML read.) | Second-moment aggregation exists. The weighting is uniform, there is no influence analysis, and magnitude is not studied. |
| Peng, Yu, Li, Yang, "Rethinking LoRA for Data-Heterogeneous FL: Subspace and State Alignment" (FedGaLore), arXiv 2602.01746 (2026) | Identifies (i) an update-space mismatch and (ii) an **optimizer-state mismatch**: unsynchronised Adam states amplify drift. The server syncs projected second-moment states by spectral shared-signal extraction. Uses a "w.h.p. robustness analysis". (abstract only) | Closest **federated-LoRA + AdamW** work. Need to check that it has no precision weighting or dominance result. |
| Liu et al., "Taming Preconditioner Drift … Second-Order Optimizers for FL on Non-IID" (FedPAC), arXiv 2602.19271 (2026) | Averaging updates computed under different client preconditioners ("incompatible metrics") corrupts the descent direction. FedPAC aggregates preconditioners into a global reference, warm-starts clients with it, and steers local steps. Claims non-convex rates with linear speedup under PP. (abstract only) | Covers the "aggregate in a common geometry" framing for second-order methods. It sharply raises the novelty risk of a plain "aggregate in the preconditioned geometry" idea. |
| Chezhegov et al., "Local Methods with Adaptivity via Scaling", arXiv 2406.00846 (2024) | Local SGD with a generic diagonal scaling (Adam/RMSProp/OASIS) in one analysis. (abstract only; aggregation of preconditioner not checked) | Generic theory with a shared preconditioner. |
| Lee, Sharma, Zaheer, Li, "Efficient Adaptive Federated Optimization" (FedAda2), arXiv 2410.18117 | Joint server+client adaptivity. Client preconditioners start from zero (no preconditioner broadcast), at FedAvg communication cost. Non-convex rate matches prior adaptive FL. Claims to give the first joint-adaptivity convergence result. (abstract only) | Baseline for local+server Adam. |
| Li, Huang, Huang, FedDA, ICLR 2024 (arXiv 2302.06103) | Restarted dual averaging. Per search snippets (not the abs page), the mirror map is refreshed per round and clients average **dual** states, which is unbiased in the constrained case. FedDA-MVR: Õ(ε^-1.5) gradient and Õ(ε^-1) communication complexity. (abstract only) | "Aggregate in dual (gradient) space" ≈ aggregate sufficient statistics instead of primal Δ. Close in spirit to idea 1. |
| Wang, Lin, Chen, FedAMS/FedCAMS, ICML 2022, arXiv 2205.02719 | Server AMSGrad with max-stabilisation. Rate O(1/√(TKm)), kept under error-feedback compression. (abstract only) | Server-side adaptivity baseline. |
| Karimireddy et al., Mime, arXiv 2008.03606 (ICML'21 / NeurIPS'21 version) | Clients apply the server's frozen optimizer state (momentum/Adam statistics) plus SVRG control variates at every local step. A reduction shows centralized convergence transfers to FL. MimeMVR beats centralized. (abstract only) | The "shared frozen preconditioner during local steps" design. It removes heterogeneity in P_i, and with it the preconditioner dominance channel, at about 2× uplink (full-batch gradient). |
| Sun, Shen et al., FedLALR arXiv 2309.09719; FedLADA arXiv 2308.00522 (TPAMI) | Client-specific AMSGrad lr (FedLALR) and a locally amended Adam with global-offset correction (FedLADA). Both claim linear speedup for non-convex objectives under PP. (abstract only) | Local-adaptivity baselines. No aggregation-weight analysis. |
| Xie, Koyejo, Gupta, Lin, Local AdaAlter, arXiv 1911.09030 | Local SGD + AdaGrad, with the adaptive accumulators synchronised only at communication rounds. Non-convex convergence. (abstract only) | Earliest "sync the preconditioner" local method. |
| Cheng & Glasgow, "Convergence of Distributed Adaptive Optimization with Local Updates", ICLR 2025, arXiv 2409.13155 | Local SGDM (convex) and Local Adam (weakly convex) provably beat their minibatch versions under some conditions. Proof uses contraction during local steps with generalized smoothness and clipping. (abstract only) | Theory of Local Adam with **homogeneous** data focus (heterogeneity handling not checked). |
| Bernstein, Zhao, Azizzadenesheli, Anandkumar, signSGD-MV, ICLR 2019, arXiv 1810.05291 | Majority vote over gradient signs converges (large and mini-batch, unimodal symmetric noise). Tolerates up to 50% "blind" adversaries. (abstract only) | Sign votes are **exactly invariant to positive diagonal preconditioning**, and each client gets 1/K influence per coordinate. |
| Chen, Chen, Sun, Wu, Hong, arXiv 1906.01736 (2019) | signSGD-MV and medianSGD are non-convergent whenever E[median] ≠ mean of local gradients (heterogeneous data). Fix: noise injection to close the median–mean gap. (abs page read) | The bias of scale-invariant (vote) aggregation under heterogeneity. |
| Tang, Wang, Chang, z-SignFedAvg, arXiv 2302.02589 | Stochastic sign with symmetric noise of level z (a bias–variance knob), with multiple local steps. With uniform noise the rate matches uncompressed FedAvg. (abstract only) | Dithered signs are unbiased for a scaled mean. |
| Sun, Wang, Li, Wang, "Momentum Ensures Convergence of signSGD under Weaker Assumptions", ICML 2023 | Signum converges without bounded stochastic gradients or growing batch. Extended to majority vote and FL. Heterogeneity assumptions not visible on the abs page. (abstract only) | Momentum + sign theory. |
| Park, Poor, Lee, signSGD-FV, arXiv 2403.16372 | Weighted majority vote with weights learned online from device compute capability. Convergence under heterogeneous mini-batch sizes (not non-IID data). (abs page read) | Weighted votes as an influence knob. |
| Balles & Hennig, "Dissecting Adam", ICML 2018, arXiv 1705.07774 | Adam = sign(g) × variance adaptation, where the factor shrinks steps in coordinates with high relative variance (1/(1+σ²/μ²)-type). (abstract only) | Formal basis for "local Adam ≈ sign × SNR". The noise level is folded into the step, so Δ no longer reveals σ². |
| Daheim, Möllenhoff, Ponti, Gurevych, Khan, "Model Merging by Uncertainty-Based Gradient Matching", ICLR 2024, arXiv 2310.12808 | Merging error is tied to gradient mismatch. A Hessian/precision-weighted merge (cheap Hessian estimates) shows averaging, task arithmetic and Fisher merging as special cases. (abstract only) | Precision-weighted merging in parameter space. Whether it uses Adam's v is not checked. |
| "Fishers for Free?" (Squisher), arXiv 2507.18807 (authors not checked) | Adam's squared-gradient accumulator approximates the diagonal Fisher across 5 applications. (abstract only) | Supports using clients' Adam v as a free precision proxy. |
| Fatkhullin, Tyurin, Richtárik, EF21-SGDM, NeurIPS 2023, arXiv 2305.15155 | Polyak momentum fixes the large-batch requirement of error feedback. Better communication and sample complexity without bounded-dissimilarity assumptions. (abstract only; PP not checked) | Momentum as a noise-averaging device in compressed FL. |
| FedNAR (Li et al., NeurIPS 2023, arXiv 2310.03163) | Co-clips gradient + weight decay to bound update magnitude. Convergence with adaptive lr/wd. (abstract only) | Norm control of AdamW-style updates. |
| FedLion (Tang & Chang, arXiv 2402.09941); FedMRUR (NeurIPS 2023) | FedLion: sign-based local steps + averaged momentum, faster rate than FedAvg (abstract only). FedMRUR: global update magnitude = mean of client update norms (abstract only). | Sign / normalised aggregation variants. |
| DiLoCo (2311.08105), MuLoCo, SNOO | AdamW inner + Nesterov outer is empirically robust. SNOO argues outer Nesterov on the pseudo-gradient drives the gains. (abstract only) | Empirical support for "outer momentum works with inner Adam". |

## What is NOT done (gaps), with confidence
1. **Adam's preconditioner as an unconfigured dominance channel.** Combining Wang et al.'s fixed-point formula with Balles–Hennig gives a per-coordinate effective weight of client i ∝ p_i·τ_i·η_i/√v_ij. A low-noise client (large batch or data-rich) or a small-gradient client therefore gains influence, and FedNova's τ-normalisation does not remove it. None of the papers we opened state an influence ceiling, or its violation, under local adaptive solvers. **med** (the search for this was blocked by the budget).
2. **Identifiability / impossibility for precision weighting from Δ under Adam.** With sign-like local steps, client noise variance is not identifiable from Δ_i. We found no paper proving that an aggregator seeing only Δ_i cannot achieve precision-weighting gains, or that (Δ_i, diag N_i, per-coordinate gradient second moment) is a sufficient statistic that restores them. FedAdamW and FedGaLore transmit v but average it uniformly to *re-initialise* states. They do not *weight* clients by it. **med-high**.
3. **Server momentum as a temporal denoiser with heterogeneity.** Khaled et al. show heavy-ball momentum *adds* variance in the i.i.d. convex case. Cheng et al. use momentum as a drift anchor. GHBM says it is recency-biased under PP. FedEve (already in notes) is a Kalman fusion. We found no theorem giving a noise-optimal β (steady-state Kalman gain for a slowly drifting global gradient) under partial participation and heterogeneity, and none composing it with local Adam. **med** (FedEve's exact theory not re-checked here).
4. **Influence/heterogeneity-bias Pareto frontier for scale-invariant (sign/vote) aggregators.** Sign votes give 1/K influence and are invariant to any positive diagonal preconditioner, but they are biased by median≠mean (Chen et al.). The Byzantine literature probably has a related lower bound (Karimireddy–He–Jaggi 2022; Allouah et al. 2023), **not checked**, so this gap is only **low-med** confidence.
5. A FedNova-style normaliser for the *time-varying* Adam preconditioner (Wang et al. handle a general N_i = ηΣ_k P_i^(k), so this is largely covered). Not a gap. **high** that it is mostly done.

## Candidate ideas (1–3)

### 1. Un-precondition-then-pool (UPP): restore magnitudes so EB works again under local Adam
- **Core claim.** (a) Theorem: under local Adam/AdamW, the per-coordinate influence of client i under FedAvg/FedNova is ω_ij ∝ π_i·Σ_k[P_i^(k)]_jj. This is unbounded as client i's gradient noise falls relative to others (a "quiet" dominance channel via batch size or data size), so the CHORUS ceiling is violated. (b) Clients send the accumulated diagonal N_i = ηΣ_k P_i^(k): one extra vector per LoRA B-block, about 2× uplink, or a block-mean as in FedAdamW for ≈0 overhead. They also send the per-coordinate gradient second moment. The server forms g̃_i = N_i^{-1}Δ_i, which is in gradient units with magnitudes restored (= Wang et al.'s local correction). It runs DL/EB pooling on g̃_i, then any server optimizer. Prove the influence ceiling and floor hold *invariantly to the client optimizer*, and that the Δ-only family cannot achieve them (non-identifiability).
- **Why FedNova+momentum fails.** FedNova normalises by τ_i only, so the 1/√v_ij factor survives. Momentum averages over time, not over clients, so it cannot undo cross-client per-coordinate reweighting.
- **Closest prior work.** Wang et al. 2106.02305 (local/global correction), FedAdamW, FedGaLore, FedPAC, Mime.
- **Novelty risk.** **med**. The correction itself is Wang et al. 2021. What would be new is the influence/identifiability theorem plus EB pooling in gradient units.
- **Cost to test on a toy.** Low: numpy linear adapter with K clients, heterogeneous batch sizes, local Adam. Measure each client's influence and the error, over 10 seeds.

### 2. Noise-optimal server momentum as a Kalman gain under partial participation
- **Core claim.** Model the round pseudo-gradient as the true gradient (slow drift q) plus noise r_t = σ²/(S·K) + sampling term(N,S,ζ²). Prove heavy-ball/EMA with β*(q,r) (the steady-state local-level Kalman gain) minimises tracking MSE. Derive an online estimator of q and r from round statistics, with a bound showing fixed-β FedAvgM is suboptimal by a factor that grows with ζ²/S. Pair it with GHBM-style debiasing to remove recency bias.
- **Why FedNova+momentum fails.** A fixed β is mis-tuned when participation or noise changes (e.g. dropouts). Khaled et al. show fixed heavy-ball adds variance.
- **Closest prior work.** FedEve (in notes), Khaled et al. 2509.10439, GHBM, Cheng et al. ICLR'24, Aitchison 1807.07540.
- **Novelty risk.** **high** (FedEve plus classical exponential-smoothing theory).
- **Cost to test on a toy.** Low.

### 3. Dithered-vote random-effects estimator (preconditioner-invariant by construction)
- **Core claim.** Clients send dithered signs (z-SignFedAvg-style) of their *gradient-space* statistic. sign(P g) = sign(g) for any positive diagonal P, so the estimator is exactly invariant to local Adam/AdamW. The server fits a probit random-effects model P(+)=Φ(μ_j/√(σ²+τ²)) per coordinate to recover magnitude and heterogeneity τ². Each client's influence is ≤ 1/K by construction. A Pareto theorem trades the ceiling against median–mean bias as a function of dither width.
- **Why FedNova+momentum fails.** Its influence is unbounded in update norm and in v_ij.
- **Closest prior work.** Chen et al. 1906.01736, z-SignFedAvg, signSGD-FV, Bernstein ICLR'19, plus Byzantine heterogeneity lower bounds (not checked).
- **Novelty risk.** **med-high**.
- **Cost to test on a toy.** Low-med.
