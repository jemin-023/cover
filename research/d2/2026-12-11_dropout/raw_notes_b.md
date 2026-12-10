# Raw notes B: FL client churn, availability weighting, secure aggregation dropouts, round skipping
Date: 2026-12-11. Method: ~11 WebSearch calls + 1 WebFetch (FedAU abstract). Snippets only; full texts not read unless marked.
Tags: [unverified] = not checked on the page itself (search snippet or memory only).

## 1. Client churn / heterogeneous-rank LoRA

### HetLoRA: Heterogeneous Low-Rank Approximation for Federated Fine-tuning of On-Device Foundation Models
- Authors: Yae Jee Cho, Luyang Liu, Zheng Xu, Aldi Fahrezi, Gauri Joshi. Year 2024 (arXiv Jan 2024; EMNLP 2024 per search). arXiv 2401.06432.
- (a) Mechanism: each client picks its own LoRA rank and self-prunes it; server aggregates rank-heterogeneous modules with sparsity-weighted averaging (zero-padding to max rank). [exact weight formula not verified]
- (b) Guarantee: none stated in abstract. Follow-up (arXiv 2602.13486, "Preventing Rank Collapse") says zero-padding aggregation introduces aggregation bias. Assumptions: none verified.
- (c) Empirical: claims faster convergence, lower comm/compute, and performance near full fine-tuning with far fewer trained params (abstract).
- Churn: paper does not discuss clients leaving for good [unverified].

### FLoRA: Federated Fine-Tuning LLMs with Heterogeneous Low-Rank Adaptations
- Authors: Wang et al. Year 2024. arXiv 2409.05976.
- (a) Mechanism: stacking-based aggregation (concatenate client factors instead of averaging products), avoids averaging noise; works across different ranks without shape matching.
- (b) Guarantee: [unverified] none seen in snippet.
- (c) Gains over prior methods in homogeneous and heterogeneous settings (snippet claim). Higher comm overhead than FlexLoRA per arXiv 2602.13486 comparison table.
- Churn: no dropout discussion seen.

### FlexLoRA: Federated Fine-tuning of LLMs under Heterogeneous Tasks and Client Resources
- Authors: Jiamu Bai et al. (name from memory) [unverified]. Year 2024. arXiv 2402.11505.
- (a) Mechanism: aggregate full-size product BA from differing-rank clients, then SVD re-truncates to each client's rank.
- (b) Guarantee: none seen.
- (c) Experiments with >1,600 simulated clients (snippet).
- Churn: not discussed in snippet.

### Preventing Rank Collapse in Federated Low-Rank Adaptation
- arXiv 2602.13486 (2026). Comparison table of FLoRA/FlexLoRA/HetLoRA on heterogeneous ranks and unbiased aggregation. Read via snippet only.

## 2. Availability-aware aggregation

### A Lightweight Method for Tackling Unknown Participation Statistics in Federated Averaging (FedAU)
- Authors: Shiqiang Wang, Mingyue Ji. Year 2023 (v1 June 2023; v3 Apr 2024; ICLR 2024 poster). arXiv 2306.03401. Earlier title: "...Unknown Participation Probabilities in Federated Averaging".
- (a) Mechanism: online estimate of per-client aggregation weights from each client's participation history (no prior participation stats needed). Exact formula NOT on abstract page [unverified: check Sec. 3 for the cutoff-based estimator].
- (b) Guarantee: convergence to an optimum of the original objective, linear speedup (abstract). Estimator is biased for finite cutoff; bias grows as cutoff shrinks (snippet). Assumptions not on abstract [unverified].
- (c) Outperforms baselines under independent, Markovian, cyclic participation (abstract, no figures given).
- Churn relevance: estimator needs each client's participation history, so a permanently-leaving client's weight is not handled by this method directly [inference]. Server knows who reported, which is SecAgg-compatible only if per-client identity is revealed; under SecAgg it is not [inference].

### A General Theory for Client Sampling in Federated Learning (Fraboni, Vidal, Kameni, Lorenzi)
- arXiv 2107.12211 (first posted July 2021 as "On The Impact of Client Sampling on FL Convergence"; v4 June 2022). IJCAI 2022 TFL workshop.
- (a) Framework for sampling schemes; MD sampling favored as default; uniform sampling also covered. Exact unbiased weight rule not checked [unverified].
- (b) Convergence bounds in terms of sampling variance [unverified details].
- (c) not extracted.

### Clustered Sampling: Low-Variance and Improved Representativity (Fraboni et al.)
- arXiv 2105.05883. Draws m clients from m distributions favoring different client subsets. Same convergence guarantees as MD sampling, lower variance in experiments (snippet).

### F3AST (Ribero et al., 2022)
- Unbiased availability-aware selection, learned availability-dependent strategy. Source: par.nsf.gov/10402227 (snippet only) [unverified details].

### Agnostic FedAvg (Rahimi and Kalogerias)
- arXiv 2507.10325 (July 2025). Analyzes FedAvg under random variable-size client availability with unknown participation probabilities; reports it beats common weighted variants (snippet). Follow-up FedeRage arXiv 2609.21057 (CVaR risk-averse extension) [unverified].

### Federated Learning under Heterogeneous and Correlated Client Availability
- arXiv 2301.04632. Aggregation weights q_k; server tracks availability (snippet).

## 3. Secure aggregation with dropouts

### Practical Secure Aggregation for Privacy-Preserving Machine Learning (Bonawitz et al.)
- Authors: Bonawitz, Ivanov, Kreuter, Marcedone, McMahan (order from snippet: Marcedone, Kreuter listed; Bonawitz third) [unverified full author list]. Year 2017, ACM CCS 2017. No arXiv id seen.
- (a) Pairwise masking + secret sharing of seeds; server reconstructs masks of dropped users (dropout recovery via threshold t-of-n shares). Protocol details not read.
- (b) Security holds for any subset of users dropping at any point; honest-but-curious and malicious server settings (abstract snippet). Server learns only the sum of surviving inputs.
- (c) Communication expansion 1.73x (2^10 users, 2^20-dim, 16-bit) and 1.98x (2^14 users, 2^24-dim) (snippet).

### LightSecAgg (So et al.)
- Authors: Jinhyun So, Chaoyang He, Chien-Sheng Yang, Songze Li, Qian Yu, Ramy E. Ali, Basak Guler, Salman Avestimehr (author list from memory) [unverified]. Year 2022 (MLSys 2022; arXiv 2109.14236 from Sept 2021).
- (a) Each user encodes one random mask and secret-shares it (MDS-style coding), so server reconstructs the aggregate mask of active users in one shot instead of per-dropout seed recovery.
- (b) Matches privacy and dropout-resiliency of SOTA (abstract). Threshold condition on survivors [unverified].
- (c) Lower dropout-recovery overhead vs. seed-reconstruction protocols (abstract claim).

### SecAgg+ (Bell et al., 2020)
- Original paper NOT retrieved by search. Secondary descriptions: replaces complete pairwise graph with sparse random graph of degree O(log N); mask reconstruction O(N log N) instead of O(N^2) (snippet from a later paper). Gives probabilistic (not worst-case) privacy guarantee (snippet).
- Bell et al. CCS 2020 "Secure Single-Server Aggregation with (Poly)Logarithmic Overhead": arXiv id 2010.06923 from memory [unverified].

### Information-Theoretic Secure Aggregation with User Dropouts (Zhao and Sun)
- arXiv 2101.07750. Server learns only the sum of surviving users' inputs; minimum number of responding users U is a parameter; characterizes optimal comm cost (snippet). Survivor count treated as design parameter, not a leakage analysis.

### Survivor-count leakage
- No paper found in ~1 search on leakage from survivor count under SecAgg. Treat as open. Known pattern: under SecAgg the server learns the set of survivors and the sum over them, so the count U and the weight-sum are visible aggregates [inference, standard in these protocols].

### Other secure-aggregation-with-dropouts pointers (snippets only)
- One-shot Private Aggregation, arXiv 2410.22303 (single-round, no multi-round dropout handling) [unverified].
- Hierarchical secure aggregation, arXiv 2603.19705 (2026); feasibility requires survivors > collusion threshold (snippet).

## 4. Round skipping / quorum / step damping

- No paper found that matches "skip the round or damp server step when reported weight mass is low". Searches returned only adjacent work:
  - Safe-FedLLM, arXiv 2601.07177: skips aggregation when average security factor of sampled clients < threshold; keeps previous global params. Gate on client quality, not count or weight mass.
  - Flow-FL, arXiv 2010.08595: quorum/quota scheduling for when rounds start; no skip/damp rule.
  - FedSUM, arXiv 2512.18275, and FedAdaVR, arXiv 2601.22204: partial participation via stored updates or variance reduction; not skip/damp.
  - Robust and communication-efficient FL from non-IID data, arXiv 1903.02891: caches past server updates so skipping clients can resync.
- Gap: no source found for damping by reported weight mass. This is an open item for a theory note, not a cited result.

## Summary (5 lines, for a server that stays stable when strong devices leave and only 1-2 weak devices with few local steps report, using SecAgg-compatible aggregates only)
1. Under SecAgg the server observes only the sum of reporting updates and (implicitly) the survivor count U; design any stability rule as a function of (sum, U, sum of weights) only. Per-client identity and per-client norms are not available.
2. FedAU (arXiv 2306.03401) is the closest rule for weight correction, but it needs per-client participation history, so it is not directly SecAgg-compatible; use it as a reference for the convergence/bias trade-off (biased for finite cutoff), not as a drop-in.
3. Fraboni et al. (arXiv 2107.12211) and F3AST give unbiased sampling theory; they assume the server knows selection probabilities, which the server knows as a policy choice, so they are compatible if weights are fixed per round, not learned from who reported.
4. Best-matching damping idea in the literature is the adaptive/skip-by-gate line (Safe-FedLLM 2601.07177), which gates on a client statistic and so is NOT SecAgg-compatible unless the statistic is aggregated; no source found for weight-mass damping, so that rule would be original and needs Lean/numerics.
5. LoRA rank-heterogeneous aggregation (FLoRA 2409.05976, FlexLoRA 2402.11505, HetLoRA 2401.06432) does not address churn; any churn-robust LoRA rule would be new, so it must be marked [derived, Lean pending] under agent.md until verified.
