# Topic 6: the 2025–2026 frontier and "something else entirely" (sweep log, 2026-10-22)

Scope: (a) the newest federated LoRA/PEFT work on weak devices, dropout/churn, dominance/fairness and
aggregation weights with guarantees; (b) under-used ideas that could beat "FedNova + server momentum".
Status: **cut short.** The shared web-search budget ran out after about 33 queries, and the coordinator
then asked me to stop. Most entries come from arXiv/PMLR/NeurIPS abstract pages ("abstract only"). A few
were checked against the full text (marked "full text, partial").

## Queries run
- federated LoRA client dropout churn robustness 2025 arXiv → web (extended) → 2 (FeLiX, FedLoDrop)
- federated fine-tuning LoRA resource-constrained, top layers only, 2025–2026 → web → 3 (FedQuad, Fed-HeLLo, FeDiSyn)
- federated LoRA fairness, data-rich client dominance, aggregation weights 2025–2026 → web → 3 (2605.08992, AlignFed, SeFoRA)
- openreview ICLR 2026 federated LoRA heterogeneous convergence → web → 2 (Fed-PLoRA, raFLoRA)
- federated PEFT partial participation straggler unbiased aggregation theorem 2026 → web → 1 (FedReFT)
- federated learning: predict missing layer gradients from other layers → web → 0 direct (FedPart, FedVG adjacent)
- SUR / co-kriging / multi-output GP in federated aggregation with missing updates → web → 0 direct
- Donahue–Kleinberg follow-ups, core stability, Shapley → web → 3 (WWW'23 fairness in model-sharing games, CoreFed, PVC)
- core-stable FL, CoreFed theorem → web → 2
- ensemble distillation FL theory, FedDF, departed clients → web → 3 (Park ICML'23, FedGO ICML'25, FedDF)
- worst-client minimax, partial submodel coverage → web → 3 (Every Parameter Matters, 2603.05774, 2610.21295)
- influence functions FL auditing client contribution 2025 → web → 2 (Fed-Influence 2020, 2410.03315)
- synthetic gradients / DNI in federated learning → web → 0
- layer freezing for weak devices, convergence bias 2025 → web → 2 (FedOLF 2512.23200, AFedLF)
- data-free KD, client dropout, departed clients → web → 2 (MFCL, DFRD)
- AISTATS 2025/2026, unknown participation, aggregation weights → web → 1 (FedAU, already known)
- federated LoRA asynchronous stragglers staleness 2026 → web → 2 (FedRevive, FedEcho)
- optimal aggregation weights, generalization bound, 2025 → web → 2 (FedLAW, FedHL)
- personalised vs global consistency theorem 2025 → web → 0 (FedLWS only)
- federated LLM weak clients, mixed ZO/FO clients 2025–2026 → web → 1 (ZorBA, known)
- control variate from cross-layer correlation → web → 0 direct
- client-level influence without retraining 2025 → web → 1 (2608.27715, not opened)
- Shapley-fair weights, incentives, data-rich agents 2025 → web → 2 (2403.04753, 2509.19921)
- federated LoRA partial layers / layer-wise participation, unbiased → web → 2 (EmbracingFL, FedPA-LoRA)
- fair federated LLM fine-tuning, worst-client, 2025–2026 → web → 1 (FedPSF-LLM, prompt-based)
- Kate Donahue collaborative learning 2024–2025 → web → 2 (Procaccia–Shao–Shapira ICLR'26, 2412.00980)
- missing-block gradient imputation, hierarchical Bayes, cross-covariance → web → 2 (2602.02083, 2605.16099)
- partial model training convergence for output layers → web → 2 (EmbracingFL, FedPLT)
- permanent departure + function-space regularisation + server distillation → web → 0 direct
- federated LoRA server momentum / VR / memory 2026 → web → 1 (FedAdaVR)
- multi-fidelity control variate in FL → web → 0 in FL (MFPG in RL, TMLR 2026)
- AISTATS 2026 FL heterogeneity aggregation → web → 2 (FedDuA AISTATS'26, FedAWARE AISTATS'25)
- data attribution in federated LoRA (TracIn) → web → 3 (FedAttr, ProToken, WinFLoRA)
- FedDuA details → web → 1
- multivariate meta-analysis, "borrowing of strength" → web → 2 (Copas et al. JRSS-C 2018; Jackson et al. 2017)
- NOT RUN (budget exhausted): multivariate DerSimonian–Laird (Jackson–White–Riley 2010); depth-heterogeneous
  FL with gradient transfer (InclusiveFL / DepthFL / NeFL); TracIn-for-FL; a direct OpenReview listing pass.

## Closest prior work
| paper (authors, venue year, arXiv id/URL) | what it proves / does (precise) | relevance to us |
|---|---|---|
| EmbracingFL: Lee, Zhang, Prakash, Niu, Avestimehr, IEEE TMC 2024, arXiv 2406.15125 (full text, partial) | Weak clients train only **consecutive output-side layers z**. Input-side y is averaged over the s strong clients only (1/s), and z over all m clients (1/m). Thm 1 assumes L-smooth blocks, unbiased stochastic gradients, bounded σ_k² and σ̄_k². It bounds the average ‖∇F‖², but the y-terms scale like (14/3s)σ̄_y², so the iterates converge to a **neighbourhood whose size depends on the strong-client count** (Remark 2). | Exactly our R2 setting. **Its theorem admits the lower-block bias that weak clients cause; it does not remove it.** This is the bias candidate idea 1 targets. |
| Every Parameter Matters: Zhou, Lan, Venkataramani, Ding, NeurIPS 2023 (abstract only) | Covers HeteroFL-type submodel FL in general. Convergence to a stationary point "under sufficient conditions", governed by a **minimum coverage index** and model-reduction noise. | The partial-coverage theory baseline. It needs coverage; it does not fix objective mismatch on blocks that only some clients train. |
| FedPLT: Dabaja, El-Azouzi, arXiv 2605.02337, May 2026 (abstract; theory via snippet) | Partial-layer training with fixed per-client masks; appendix analysis for smooth, strongly convex losses. Claims optimal client sampling reduces sampling variance. | Newest partial-layer FL. Convex only; no cross-block information sharing. |
| FedDuA: Takakura, Liew, Hasegawa, AISTATS 2026 (PMLR 300), arXiv 2505.11126 (full text, partial) | Server step is mirror descent. The global LR is set from inter-client spread m_t = (1/2|S|)Σ‖Δ_i‖² and coordinate-wise Adagrad. Thm 4.1: the per-round minimiser of a worst case over w* in the approximate-projection set equals the FedDuA iterate. Thm 4.3 assumes convex, L-smooth, full batch, **full participation** and uniform weights. No dominance treatment. | **A stronger "adaptive server" baseline than FedNova+momentum.** It is close in spirit to EB shrinkage of the step size. Our idea must beat or subsume it. |
| FedHL: Peng et al., arXiv 2505.18494, 2025 (abstract only) | Heterogeneous-rank LoRA with a full-rank aggregation basis. "Optimal" weights come from minimising the gradient-drift term of an O(1/√T) bound. | Weights with a "guarantee", but only as a bound minimiser. No dropout, weak-client or dominance treatment. |
| AlignFed: Wang, Gao, Wang, arXiv 2606.08197, Jun 2026 (full text, partial) | Asynchronous LoRA. Weights α_i ∝ e^{−γτ_i}·(uploads_i+1)^{−1/2}/(‖Δ_i‖+ε). Lemma IV.3 gives a weight **ratio** bound that still depends on update norms (no hard cap). Thm IV.1 (A1–A7, including ρ-contractive alignment) is an ergodic bound with **non-vanishing** staleness and linearisation terms. Note: A6 (ξ ≥ ξ_min) conflicts with ξ → 0. | The only 2026 federated LoRA paper found with an explicit anti-dominance weight and a bound. Its bound is weaker than our influence ceiling, and its 1/‖Δ‖ term is gameable. |
| When More Parameters Hurt: Naseer, Shoaib, FL@FM-IJCAI'26 workshop, arXiv 2605.08992 (abstract only) | Empirical. At label-skew α = 0.1, DistilBERT+LoRA has a 50.1% worst-client gap vs 32.2% for TextCNN. Inverse-size LoRA weighting (FedAvgW) **does not fix it**. A 295× weight ratio between majority and minority clients is quoted. | Evidence that reweighting alone fails at dominance and worst-client performance. That argues for a mechanism other than weights. |
| FedRevive: Askin, Roth, Sun, Joe-Wong, Joshi, Xu, NeurIPS 2026, arXiv 2511.00655 (abstract only) | Async FL. Stale updates are "revived" by server-side data-free KD (meta-learned generator, multi-teacher), mixed with parameter averaging. Gains: up to 29.7% faster, +11.4 pp. **No theorem in the abstract.** | Closest to "function-space memory of absent clients". Empirical only, so the theory is open. |
| FedEcho (Stragglers Can Contribute More): Wang, Ma, Chen, arXiv 2511.19966 (abstract only) | Uncertainty-aware distillation from stragglers in async FL, aimed at both staleness and fast-client bias. Empirical. | Same niche as above. No guarantees. |
| FedGO: Jang, Park, Lee, ICML 2025, arXiv 2502.06349 (abstract only) | Weighted ensemble distillation, with weights from client discriminators (GAN theory). Described as "provably near-optimal"; needs an unlabeled server set, which may be generated. | Theory for function-space aggregation weights. Does not address departure, dominance or blocks. |
| Park, Hong, Hwang, ICML 2023 (PMLR 202) (abstract only) | KRR: with a large enough public unlabeled set, KD-based FL matches the centralised KRR generalisation rate. | The only clean theory for KD-FL. It could anchor a "function-space memory" theorem in the linear/kernel case. |
| FedAdaVR: Howlader et al., arXiv 2601.22204, 2026 (abstract only) | Adaptive optimiser plus stored latest updates of absent clients. Claims to "eliminate partial-participation error" (nonconvex). | Another MIFA/FedVARP-style memory with an adaptive server. A competitor to CHORUS memory. |
| FeLiX: Garg et al., arXiv 2607.06979, Jul 2026 (abstract only) | Systems paper on churn: availability tiers, fresh-utility selection, delay-robust aggregation. Up to 2.37× time-to-accuracy. No LoRA, no theorem shown. | Real-churn traces could be useful for evaluation. Not a theory competitor. |
| Fed-HeLLo (TNNLS 2025, 2506.12213); FedQuad (2506.01001); FeDiSyn (ICPP 2026, 2607.12583) (abstract only) | Layer-wise LoRA allocation to weak clients (Fisher score / geometric patterns / depth plus activation quantisation / "contribution-aware" config). All empirical. | Weak clients train a **subset of layers**, so the R2 block-missingness is common practice. Nobody corrects the resulting objective mismatch. |
| Fed-PLoRA (ICLR 2026, 2602.16936), raFLoRA (2602.13486), SeFoRA (2608.10144), ILoRA (2511.16069), HyperLoRA (IJCAI-W 2026, 2606.06154), CLAIR (2605.21217) (abstract only) | Heterogeneous-rank or product-space aggregation fixes. CLAIR adds low-rank + block-sparse contamination detection with exact subspace-recovery claims. | Geometry of aggregation only. No dropout, dominance or weak-contribution guarantees. Low threat. |
| Copas, Jackson, White, Riley, JRSS-C 2018 ("role of secondary outcomes in multivariate meta-analysis"); Jackson et al. 2017 "Borrowing of strength and study weights…" (search snippets only; PDF 403) | Multivariate RE meta-analysis can include studies that **lack the primary outcome** through correlated secondary outcomes. Efficiency E is the multivariate/univariate variance ratio. The gain is largest when outcomes are highly correlated and many studies miss the primary outcome. | The **statistical engine for idea 1** (co-kriging / SUR). It extends our DerSimonian–Laird machinery to several outputs. No FL use found. |
| Ayme, Khellaf, arXiv 2602.02083, 2026 (abstract only) | Collaborative linear prediction when centres observe different feature blocks (MCAR). Aggregates covariance and cross-moments component-wise, or imputes then regresses. Finite-sample rates. | Nearest "block-missing + federated + rates" paper. It handles missing **covariates**, not missing **gradient blocks**. |
| Chaudhury, Li, Kang, Li, Mehta, NeurIPS 2022, arXiv 2211.02091; Ray Chaudhury et al., ICML 2024 (PVC) (abstract only) | Core-stable predictors exist (Kakutani). They are proportional and Pareto-optimal. CoreFed finds them exactly for convex losses, approximately for smooth NNs. The PVC version is ordinal; existence holds for non-convex losses. | A principled way to choose π (objective weights). It does not address weak, partial or absent clients. |
| Procaccia, Shao, Shapira, ICLR 2026, arXiv 2509.21612 (abstract only) | Heterogeneous-agent FL game: no pure equilibrium may exist; the cost-minimising contribution vector is NP-hard; an LP gives a log-approximation; pay-what-you-contribute is strategy-proof and unique. | The Donahue–Kleinberg successor line. It is about sample contributions, not aggregation weights. |
| Qi, Zhu, arXiv 2403.04753 v2 2026 (abstract only) | A Shapley mechanism incentivises splitting data into **fake identities**, which slows convergence. A marginal-contribution mechanism is robust to this. | A warning: any per-client fairness weight (including our π_k caps) invites Sybil splitting. A real risk for R4. |
| Chakarov et al., arXiv 2412.00980 (abstract only) | Heterogeneous clients have an incentive to manipulate updates. A payment rule provably disincentivises this under FedSGD. | Dominance through the update-norm channel, from an incentive angle. |
| FedAttr: Zhang, Guo, Huang, arXiv 2605.06596 (abstract only) | Client-level attribution under secure aggregation by differencing paired subset queries. "Unbiased estimator" of each client's update; MI leakage O(d*/N) per round. | The only influence/auditing work found for federated LoRA. Attribution, not influence-bounded training. |
| 2603.05774: Luo et al., UAI 2026 (abstract only) | Softmax-weighted switching method for distributed minimax with stochastic constraints. Õ(ε⁻⁴) complexity; partial participation handled through a "stochastic superiority" assumption. | Worst-client optimisation. No block coverage. |

## What is NOT done (gaps), with confidence
1. **Removing the lower-block bias when weak clients train only top layers.** EmbracingFL, Every Parameter
   Matters, FedPLT, Fed-HeLLo and FedOLF accept a bias or neighbourhood on blocks that only strong clients
   train. None predicts a weak client's missing lower-block gradient from its observed top-block gradient
   through cross-client, cross-block covariance (co-kriging / SUR / multivariate meta-analysis).
   **High** that no FL paper does this explicitly. **Med** overall, because depth-heterogeneous KD work
   (InclusiveFL KDD'22, DepthFL ICLR'23) was not re-checked in this sweep.
2. **Theory for function-space memory of departed or stale clients.** FedRevive (NeurIPS'26) and FedEcho
   are empirical. Park et al. (ICML'23) is KRR with all clients present. Nothing found shows the memory error
   does *not* grow with drift since departure, whereas stale-update memory (MIFA, FedVARP, FedAdaVR) has
   error ∝ L‖θ−θ_snap‖. **Med.**
3. **An adaptive server rule under partial participation, unequal τ_k and dominance.** FedDuA's minimax
   step is proven only for full participation, uniform weights and convex losses, and does not treat
   dominance. **High.**
4. **A hard influence cap in federated LoRA.** The best 2026 attempt (AlignFed) gives a norm-dependent ratio
   bound, and an inverse-size LoRA weighting fails empirically (2605.08992). **High.**
5. **Sybil-proof objective weights π (core-stable or Shapley) together with partial or absent clients.**
   The core, PVC and Shapley-pitfall papers ignore weak, partial or absent clients. **Med-low**: not deeply
   searched.
6. **Not checked:** an OpenReview pass over ICML 2026, NeurIPS 2025 and ICLR 2026; TracIn-style
   influence for FL; the multivariate DerSimonian–Laird FL literature.

## Candidate ideas
**1. Cross-block co-kriging (multivariate RE / SUR) for weak clients that train top layers only.**
- *Core claim.* Model each client's block deviations jointly, (b_k^low, b_k^top) ~ (0, Σ_B), and estimate
  Σ_B by multivariate DerSimonian–Laird from strong clients, which report both blocks. Use the BLUP
  E[g_k^low | ĝ_k^top] as a weak client's lower-block contribution.
- *Theorem pair.*
  - (i) Lower bound: any rule that aggregates block-wise over the clients that trained that block has
    worst-case F_π-stationarity bias ≥ π_weak·τ_low. This covers FedNova, HeteroFL, EmbracingFL, and
    FedNova + momentum.
  - (ii) Achievability: the co-kriging rule has bias ≤ π_weak·τ_low·√(1−ρ²) + O(√(d/s)), where ρ is the
    canonical cross-block correlation. Under linear-Gaussian assumptions it is Gauss–Markov optimal among
    linear rules.
  - (iii) It is consistent with CHORUS when ρ = 0.
- *Why FedNova + momentum fails.* It has no information about a weak client's lower-block gradient, so its
  lower-block fixed point optimises F_strong. Momentum only smooths that bias. This is exactly the
  EmbracingFL bias term.
- *Closest prior work.* EmbracingFL; Every Parameter Matters; Copas/Jackson/Riley; Ayme–Khellaf 2602.02083;
  FedHB.
- *Novelty risk.* **Med** (InclusiveFL and DepthFL not re-checked).
- *Cost.* Low: a 2-block linear or MLP toy with label-skew so ρ > 0; server overhead is O(d_top·d_low)
  per block pair, or a low-rank Σ_B.

**2. Two-phase (multi-fidelity) regression estimator for noisy weak updates.**
- *Core claim.* Strong clients compute both a cheap estimate (1-step, ZO, top-only) and a full estimate on
  the same minibatch. Weak clients send only the cheap one. The server uses the survey-sampling regression
  estimator. It is unbiased under MAR-given-cheap-update, with variance factor (1−ρ²).
- *Why FedNova + momentum fails.* It either drops weak updates or treats them as unbiased full updates.
  The first introduces bias; the second inflates variance.
- *Closest prior work.* MFPG (TMLR 2026, RL only) and FedNCV. No FL use found.
- *Novelty risk.* **Med.** It is idea 1 seen from another side, so the two should be merged into one
  theorem.
- *Cost.* Low.

**3. Drift-free function-space memory of departed clients.**
- *Core claim.* The server already holds each client's last adapter, θ_snap + Δ_k. Re-evaluating a
  distillation gradient on a public or anchor set at the current θ gives memory error bounded by
  covariate mismatch ‖Σ_pub − Σ_k‖, independent of time since departure. The stale-update error in
  MIFA/FedVARP/FedAdaVR grows ∝ L‖θ−θ_snap‖.
- *Why FedNova + momentum fails.* Momentum forgets a departed client geometrically, so the objective
  silently shifts to F_{π∖k}.
- *Closest prior work.* FedRevive (NeurIPS'26, empirical), FedDF, FedGO, Park ICML'23.
- *Novelty risk.* **High.** It is close to CHORUS's secant-curvature memory in the linear case, and the
  KD-FL literature is crowded.
- *Cost.* Medium: needs an anchor set.
