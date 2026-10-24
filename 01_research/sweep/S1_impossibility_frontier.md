# S1: Impossibility results and Pareto frontiers for influence, dropout stability and efficiency (sweep log, 2026-10-22)

Status: stopped early on the coordinator's instruction (usage budget). The session's WebSearch budget also ran out after
about 34 queries. Items marked "not checked" were never searched.

## Queries run
- lower bound FL partial participation + heterogeneous local steps + objective inconsistency → web → 2 (FedLin NeurIPS'21, FedNova)
- influence function of a client in FL / bounded-influence aggregation → web → 1 (gamma-mean, Entropy 2022; abstract only)
- Allouah "Fixing by mixing" + heterogeneity lower bound → web/arXiv → 2 (AISTATS'23, NeurIPS'23)
- Hampel optimal B-robust estimator + distributed gradient aggregation → web → 0 FL hits (classical theory only)
- impossibility of fairness + accuracy in FL → web → 2 (Hamman & Dutta ICLR'24; FedFB)
- meta-analysis weight cap / bounded weights in random effects → web → 1 (Röver et al., arXiv 2004.02525, weight bounds in shrinkage; not opened)
- Byzantine robustness vs statistical efficiency, minimax under heterogeneity → web → 4 (Yin'18, Zhu AISTATS'23, Karimireddy ICLR'22, Murata ICLR'24)
- arbitrary/unknown participation lower bound → web/arXiv → 2 (Wang & Ji NeurIPS'22; FedAU, already known)
- breakdown point, weighted by data size, weighted median → web → 0 direct hits
- collaborative learning "bounded influence" / weight cap + mean-estimation lower bound → web → 0 direct hits
- clipping bias-variance + optimal threshold lower bound → web → 2 (DP mean estimation; tangential)
- Pareto frontier of aggregation weights vs variance/heterogeneity → web → 2 (Zhao COLT'23 already known; FedEBA+)
- Cummings–Feldman–McMillan–Talwar, user-level DP with heterogeneous data → web/arXiv html → 1 (**key hit**)
- privacy–robustness–utility trilemma → web → 1 (Allouah ICML'23)
- clients misreporting data size / strategyproof weights → web → 2 (FedDua 2504.12577; secure weighted aggregation)
- Huber M-estimator federated aggregation → web → 3 (Zhao AAAI'24; Li et al. 2502.18740; 2607.10970)
- algorithmic stability, leave-one-client-out, partial participation → web → 2 (SAFARI NeurIPS'22; open-FL stability 2209.12307)
- Murata momentum screening → web → 1
- Amin et al. bounding user contributions (bias-variance) → web → 2 (ICML'19; Epasto NeurIPS'20)
- random-effects meta-analysis with one dominant study → web → 1 (Guyatt et al. POISE example; not opened)
- Donahue–Kleinberg models of fairness → web/arXiv → 1
- Byzantine + unbalanced sample sizes lower bound → web → 2 (Zhao AAAI'24; Cambus 2506.15264)
- client-level DP + heterogeneous dataset sizes → web → 1 (Robust-HDP ICML'24)
- permanent client departure / fixed-point shift → web → 2 (Chang 2410.05662; Su et al. silence attacks)
- local SGD lower bounds (Patel/Woodworth/Glasgow) → web → 2
- adversarial client unavailability (Su, Xiang, Xu, Yang) → web/arXiv → 2 (**key hit**)
- Duan & Wang adaptive and robust MTL → web → 2
- collaborative mean estimation among strategic agents → web/arXiv → 2
- influence function / gross-error sensitivity / B-robust + Byzantine → web → 0 direct hits
- heterogeneous participation probabilities, bias lower bound → web → 0 new
- user-level DP SCO with heterogeneous user sizes → web → 0 direct hits (Levy'21 and Bassily–Sun assume equal m)
- DP-FedAvg capped user weights → arXiv PDF (pdftotext) → 1 (verified)
- optimal client sampling (Chen–Horváth–Richtárik) → web → 1
- Byzantine-robust median-of-means efficiency → web → 1 (VRMOM)
- Tyurin–Richtárik time complexities with heterogeneous compute → web/arXiv html → 2 (**key hit**)
- FL partial participation, tight lower bound on the sampling-variance term → web → 0 direct hits
- minimax/water-filling weights with a maximum-weight constraint → web → 0 relevant
- Byzantine robustness vs fairness → web → 1 (IPCCC'25, empirical; abstract only)
- NOT run (search budget exhausted): robust random-effects M-estimators in meta-analysis; price of fairness in FL;
  sensitivity of the FL fixed point to one client with heterogeneous τ_k; federated unlearning / certified client
  removal; Hampel et al. (1986) Ch. 2 optimal weighted means with heteroscedastic variances.

## Closest prior work
| paper (authors, venue year, arXiv id/URL) | what it proves / does (1–2 lines, precise) | relevance to us |
|---|---|---|
| Cummings, Feldman, McMillan, Talwar, "Mean Estimation with User-level Privacy under Data Heterogeneity", NeurIPS 2022, arXiv 2307.15835 (html read, first half) | Model: user mean p_i ~ D (mean p, var σ_p²), user has k_i Bernoulli samples, so Var(p̂_i)=p(1−p)/k_i+(1−1/k_i)σ_p². Ideal weights are inverse-variance, with variance ≈(Σ min(k_i, σ_p⁻²))⁻¹. The private estimator clips each p̂_i to a k_i-dependent interval and uses **truncated inverse-variance weights w_i ∝ min{1/σ_i², T/σ_i}**. Thm 5.1: minimax-optimal up to logs among *unbiased* estimators (p∈[1/3,2/3], Fisher-info and concentration assumptions). Cor 5.6 gives an explicit lower bound in k_i, k*, ε. | **Closest result.** In a one-shot setting it is already the "influence (DP sensitivity) vs MSE" frontier under random effects, with capped EB weights matching a lower bound. CHORUS's influence ceiling plus EB weights is largely this result without DP. Not covered: iterative training, τ_k / q_k channels, dropout. |
| Su, Xiang, Xu, Yang, "Federated Learning in the Presence of Adversarial Client Unavailability", arXiv 2305.19971 v2 (2024); journal version "FL Under Adversarial Silence Attacks", INFORMS J. Computing (abstract only) | ε = adversary dropout fraction (adaptive, selective silencing). FedAvg/FedProx variants that do not know ε reach error O(ε(G²+σ²)) for nonconvex objectives and O(ε(G²+σ²)/μ²) for strongly convex ones. **Any algorithm** pays ≥ ε(G²+σ²)/8 (resp. /(8μ²)). | The minimax dropout-stability bound (R3). It assumes uniform client weights, so the effect of unequal p_k (a dominant client being silenced) is not in it. |
| Allouah, Guerraoui, Gupta, Pinot, Rizk, "Robust Distributed Learning: Tight Error Bounds and Breakdown Point under Data Heterogeneity", NeurIPS 2023, arXiv 2309.13591 (ar5iv read) | Under (G,B)-gradient dissimilarity (honest gradient variance ≤ G²+B²‖∇L_H‖²), strongly convex: any (f,ε)-resilient algorithm needs f/n<1/(2+B²) and ε ≥ (1/8μ)·f/(n−(2+B²)f)·G². Matched by robust D-GD with an (f,κ)-robust aggregator, κ=Θ(f/(n−2f)) via NNM. Breakdown point 1/(2+B²). | A tight robustness-vs-error frontier with clients weighted equally (no p_k, τ_k). It is the template for a lower bound with matching algorithm. |
| Karimireddy, He, Jaggi, "Byzantine-Robust Learning on Heterogeneous Datasets via Bucketing", ICLR 2022, arXiv 2006.09365 (PDF read) | Thm III: for any algorithm there exist n functions, ≥(1−δ)n of them good (1-smooth, μ-s.c., E‖∇f_i−∇f‖²≤ζ²), with E‖∇f(ALG)‖² ≥ Ω(δζ²). It states that the server cannot tell malicious updates from non-representative ones. Matched by bucketing plus centered clipping, O(δζ²+1/T). | The formal reason why "robustness vs heterogeneous-but-honest contribution" (R2 vs R4) is impossible to have fully. Weights are uniform. |
| Allouah, Farhadkhani, Guerraoui, Gupta, Pinot, Stephan, "Fixing by Mixing", AISTATS 2023, arXiv 2302.01772 (abstract) | NNM pre-aggregation makes standard robust aggregators reach the optimal breakdown point and the heterogeneity lower bound deterministically, not only in expectation. | Algorithmic matcher for the bounds above (equal weights). |
| Murata, Niwa, Fukami, Tyou, "Simple Minimax Optimal Byzantine Robust Algorithm for Nonconvex Objectives with Uniform Gradient Heterogeneity", ICLR 2024 (abstract and slides) | Momentum Screening reaches O(δ²ζ_max²) under *uniform* (max) heterogeneity, with an algorithm-independent lower bound that makes it minimax optimal for that class. | Shows that the minimax rate depends on the heterogeneity class (mean vs max). This bears on how a dominant client is modelled. |
| Allouah, Guerraoui, Gupta, Pinot, Stephan, "On the Privacy-Robustness-Utility Trilemma in Distributed Learning", ICML 2023, arXiv 2302.04787 (abstract only) | Tight lower and upper bound on error with f adversarial machines and DP for honest machines. The lower bound reduces DP+robust mean estimation to estimating one-way marginals. The costs are coupled. | A proven three-way frontier, but between privacy, robustness and utility, not influence, dropout and efficiency. Format to imitate. |
| Yin, Chen, Ramchandran, Bartlett, ICML 2018, arXiv 1803.01498 (known; not re-read) | Median and trimmed-mean GD reach Õ(α/√n+1/√(mn)) (+√d/n for trimmed mean). Lower bound Ω(α/√n+1/√(nm)) for strongly convex problems with α Byzantine fraction, m machines and n samples each (from memory). | iid and equal sizes: the classic robustness–efficiency rate. |
| Zhu, Li, Xu, Lin et al., "Byzantine-Robust FL with Optimal Statistical Rates", AISTATS 2023, arXiv 2205.11765 (abstract) | Nearly optimal rates via high-dimensional robust statistics, with a matching lower bound for strongly convex losses. | Same family (iid). |
| Tyurin & Richtárik, "Optimal Time Complexities of Parallel Stochastic Optimization Methods Under a Fixed Computation Model", NeurIPS 2023, arXiv 2305.12387 (html, Table 1) | Workers have fixed times τ_1≤…≤τ_n. With **heterogeneous data**, lower bound = Malenia SGD time = τ_n·LΔ/ε + (1/n Σ τ_i)·σ²LΔ/(nε²). The slowest worker sets the deterministic term. With homogeneous data, Rennala SGD may ignore slow workers. Extended to arbitrary or disconnecting dynamics in Tyurin, ICLR 2025, arXiv 2408.04929 (abstract). | **A lower bound for heterogeneous compute that FL-LoRA work ignores.** For the equal-weight target (Σf_i/n) you must wait for the slowest device. Down-weighting slow devices buys time but costs bias. Malenia assumes equal weights. |
| Patel, Glasgow, Zindari, Wang, Stich, Cheng, Joshi, Srebro, COLT 2024, arXiv 2405.11667 (abstract) | Under first-order heterogeneity assumptions, a lower bound shows local SGD cannot beat (accelerated) minibatch SGD, which is minimax optimal. There is a quadratic instance where local SGD does not reach the shared optimum with finite communication. | Optimisation lower bounds. Not about weights or influence. |
| McMahan, Ramage, Talwar, Zhang, "Learning Differentially Private Recurrent Language Models", ICLR 2018, arXiv 1710.06963 (PDF text read) | DP-FedAvg uses **capped user weights w_k = min(n_k/ŵ, 1)**, described as weights that capture "the desired influence of the row". Estimators f̃_f = Σw_kΔ_k/(qW) and f̃_c = Σw_kΔ_k/max(qW_min, Σw_k). Lemma 1: if ‖w_kΔ_k‖≤S, the sensitivity is ≤ S/(qW) (resp. 2S/(qW_min)). They leave "weight-aware clipping" to future work. | A per-client weight cap in FL is old practice, with no efficiency analysis in this paper. An influence ceiling alone is not novel. |
| Amin, Kulesza, Muñoz Medina, Vassilvitskii, "Bounding User Contributions: A Bias-Variance Trade-off in DP", ICML 2019 (abstract); Epasto et al., NeurIPS 2020 (smooth bounding) | Capping each user's contribution trades bias (data thrown away) against DP noise. The optimal cap depends on measurable dataset properties. Smooth weights beat a hard cap. | The same frontier for ERM (bias vs noise), not dropout or non-DP influence. |
| Donahue & Kleinberg, "Models of Fairness in Federated Learning", WWW 2023, arXiv 2112.00818 (abstract) | Tight multiplicative bound on the spread of error rates (egalitarian fairness) under uniform and fine-grained aggregation. Proportional-fairness upper bound for small players in any individually rational coalition. | Fairness side, already in our notes via Donahue–Kleinberg. |
| Hamman & Dutta, ICLR 2024, arXiv 2307.11333 (abstract) | Partial-information-decomposition limits on the local-vs-global *group* fairness trade-off. A convex program (AGLFOP) gives the accuracy–fairness frontier. | Group fairness, not client influence. Low relevance. |
| Clinton, Chen, Zhu, Kandasamy, "Collaborative Mean Estimation Among Heterogeneous Strategic Agents", ICML 2025, arXiv 2407.15881 (abstract) | Mechanism with an individually rational Nash equilibrium that is O(√m)-optimal for social penalty. **Impossibilities:** no nontrivial mechanism has a truthful dominant-strategy equilibrium, none is IR for every profile, and none avoids an Ω(√m) price of stability. | The strategic version of "quiet dominance" (fabricating or under-collecting data). The models are about effort and cost, not aggregation weights. |
| Zhao, Yu, Wan, "A Huber Loss Minimization Approach to Byzantine Robust FL", AAAI 2024, arXiv 2308.12581 (abstract; snippet for details) | Multi-dimensional Huber aggregation that allows unequal client sizes. Per a snippet: threshold T_i = T_0+M/√n_i, attacked fraction = max(client ratio, sample ratio). Claims optimal dependence on ε under iid. | The nearest "Huber/Hampel transferred to FL with unequal n_i". iid only, no random effects, no dropout. |
| Wang & Ji, NeurIPS 2022, arXiv 2205.13648 (abstract) | Unified *upper* bounds for arbitrary participation via update amplification over multiple rounds. Matches the SGD lower bound in special cases. No new lower bound. | Shows that a lower bound for heterogeneous participation is still missing. |
| Xiang, Ioannidis, Yeh, Joe-Wong, Su, "Resilience Beyond Stationary Client Unavailability" (FedSWE), JMLR 27 (2026) (abstract) | Converges to a stationary point under non-stationary heterogeneous availability, using compensation, diffusion and implicit gossip. No lower bound stated. | A dropout baseline for R3, upper bound only. |
| Malekmohammadi, Yu, Cao, "Noise-Aware Algorithm for Heterogeneous DP FL" (Robust-HDP), ICML 2024 (abstract) | Inverse-noise-variance weights under heterogeneous dataset and batch sizes plus partial participation, robust to falsified ε. Convergence only. | Heteroscedastic weighting in FL, without an influence frontier. |
| Li, Liang, Welsh, Zou, "On Robust Aggregation for Distributed Data", arXiv 2502.18740 (abstract) | Huber-type aggregation of local M-estimators with contaminated sites. Same rate as pooled data, asymptotic normality. Abstract says nothing about breakdown point, influence function or heterogeneous sizes. | A distributed-statistics analogue. Influence-function details not checked. |
| Optimal client sampling, Chen, Horváth, Richtárik, TMLR 2022, arXiv 2010.13723 (abstract) | Norm-based participation probabilities minimise ‖full update − sampled update‖ (exact formula not verified). | Efficiency under partial participation. Not about influence. |

## What is NOT done (gaps), with confidence
1. **No joint lower bound coupling (a) worst-case single-client influence, (b) worst-case dropout perturbation and
   (c) MSE/consistency in iterative FL with unequal p_k, τ_k, q_k.** Every tight bound I found covers one or two of
   these: Allouah'23, Karimireddy'22 and Su'23 assume equal weights, and Cummings'22 is one-shot and has no
   dropout. Confidence: med-high. The "sensitivity of the fixed point with heterogeneous τ_k" query was never run.
2. **Su et al.'s ε(G²+σ²) dropout bound has no weighted version.** If the target objective weights client k by p_k
   and the adversary silences the heaviest client, the error should grow like p_max²·G². I found no paper with a
   bound in p_max, or with the "consistency vs dropout-stability" frontier this implies. Confidence: med.
3. **Hampel's optimality problem (minimise variance subject to a gross-error-sensitivity bound) has not been posed
   for federated aggregation under random effects.** No FL hits. Confidence: med. The classical answer for a
   heteroscedastic weighted mean (capped inverse-variance weights) probably exists in Hampel et al. (1986) and is
   functionally Cummings' truncated weights, so the novelty would have to come from the dynamics, not the weights.
4. **No impossibility result for "unverifiable channels".** The server sees self-reported n_k and τ_k and
   unverifiable update norms. I found no theorem that a rule using these reports cannot both be consistent and keep
   bounded influence, beyond empirical work on data-size lying (FedDua) and the different strategic-agent
   impossibilities of Clinton'25. Confidence: med.
5. **The heterogeneous-compute time lower bound (Tyurin–Richtárik, Malenia SGD: τ_max factor) has not been combined
   with weighted or random-effects targets.** The trade-off "wait for slow devices or bias their weight" has no
   frontier, as far as I found. Confidence: low-med. Later Richtárik-group papers (Freya, MindFlayer, Ringmaster,
   ATA) were not checked.
6. **Weight caps in meta-analysis:** no optimality theory found for capping one study's weight (only Shuster's
   critique, Guyatt's dominant-trial example and Röver's shrinkage weight bounds, none opened). Confidence: low,
   because robust meta-analysis M-estimators were never searched.

## Candidate ideas
**Idea 1: Consistency–dropout–influence frontier for weighted FL (a "weighted Su–Xiang–Xu–Yang" theorem).**
- **Core claim:** take target weights p and an aggregation rule with effective weights w (fixed point of the
  aggregation). Then (i) bias ≥ c·‖p−w‖-type objective inconsistency × G, and (ii) the worst-case error after
  adaptive silencing of a δ-mass of clients is ≥ c·(max set-mass of w)²·(G²+σ²). Any algorithm sits on a frontier
  of the form bias² + dropout-sensitivity ≥ f(p,δ). The matching algorithm is water-filled capped weights
  (w = min(p, c) renormalised), with c chosen from τ² (EB), which is the CHORUS ceiling.
- **Why FedNova+momentum fails:** it fixes w = p (consistent), so its silencing error is ∝ p_max². A dominant client
  dropping out (or being silenced) moves the fixed point by ≈ p_max·‖x_k − x̄‖, and momentum carries the stale
  direction for about 1/(1−β) rounds. The paper's frontier would show this point is dominated whenever τ² > 0
  (random-effects estimand).
- **Closest prior work:** Su et al. 2305.19971 (equal weights); Cummings et al. 2307.15835 (one-shot, DP); Allouah
  2309.13591 (format).
- **Novelty risk:** medium. The algebra may look like a reweighted Su et al. bound, and the frontier is novel only
  if the random-effects estimand makes capping free.
- **Toy cost:** low. Quadratic clients, numpy, adversarial silencing of the top-p client, 10 seeds. About 1 day.

**Idea 2: Impossibility for unverifiable dominance channels.**
- **Core claim:** if the server's weight for client k depends on reported (n_k, τ_k) or raw update norm, then for
  every consistent rule there is a client that by misreporting (or by scaling τ_k) gets influence → 1 with no
  detectable change in its update distribution under heterogeneity ζ>0. This is a Karimireddy-style
  indistinguishability argument. The possibility side: only report-independent caps (influence ≤ c) together with
  τ²-aware shrinkage keep influence bounded, at efficiency loss ≥ Ω(c-dependent term), with a matching rule.
- **Why FedNova fails:** FedNova trusts the reported τ_k and p_k, and FedAvg's effective weight is ∝ p_k·τ_k·ρ_k.
  A device that runs more steps or reports more data dominates quietly.
- **Closest prior work:** Karimireddy 2006.09365 Thm III; Clinton 2407.15881 (strategic impossibilities); FedDua
  2504.12577 (empirical).
- **Novelty risk:** medium-high. The impossibility half may be "obvious", so the value is the matching
  efficiency-loss bound.
- **Toy cost:** low. Numpy, one misreporting client, measure influence and MSE.

**Idea 3: Compute-heterogeneity frontier (weak devices must count, or you pay bias).**
- **Core claim:** extend Tyurin–Richtárik's lower bound to a weighted or random-effects target. For any method
  reaching ε-accuracy on Σ_k π_k f_k in wall-clock T, the result would be a trade-off curve between T and the
  minimum weight given to slow devices. The aim is to show work-normalised, τ²-capped weights sit on the frontier,
  while equal-weight synchronous FedNova pays τ_max and fast-only (Rennala-like) pays bias ∝ mass of slow clients × G.
- **Why the baseline fails:** FedNova+momentum is synchronous, so it waits τ_max or drops stragglers (bias). Its
  operating point is not chosen on the curve.
- **Closest prior work:** 2305.12387; 2408.04929; Malenia SGD.
- **Novelty risk:** high. Not checked against Freya PAGE, MindFlayer, Ringmaster ASGD or ATA, any of which may
  already have weighted versions.
- **Toy cost:** medium. Needs a simulated clock.
