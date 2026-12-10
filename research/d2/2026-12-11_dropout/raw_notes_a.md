# Raw literature notes: FL client dropout / partial participation (agent a)

Date: 2026-12-11. Method: 14 WebSearch calls plus 1 WebFetch (arXiv abstract for MIFA). Mostly snippets and abstracts. Anything not seen on a page is marked [unverified]. No PDFs read in full.

## Topic 1: Partial participation and unknown or heterogeneous availability

### 1.1 MIFA: Fast Federated Learning in the Presence of Arbitrary Device Unavailability
- Authors: Xinran Gu, Kaixuan Huang, Jingzhao Zhang, Longbo Huang. Venue: NeurIPS 2021. arXiv 2106.04159 (submitted 8 Jun 2021). Code: github.com/hmgxr128/MIFA_code
- (a) Mechanism: the server keeps the latest update of each device in memory. Active devices send fresh updates, which overwrite their memory slots. Inactive devices contribute their stored update. Abstract says MIFA "corrects the gradient bias using the memorized latest updates". The exact aggregation formula was not visible on the page [unverified].
- (b) Guarantee: minimax-optimal rates on non-i.i.d. data for strongly convex and non-convex smooth objectives, claimed. Arbitrary, possibly non-stationary availability with no structural assumption on availability (per the abstract's framing). Exact assumption list not seen [unverified].
- (c) Empirical: real-world datasets reported in the abstract, plus a case study showing gains over baselines. Numbers not seen.
- Caveat: stores one update per device, so memory scales with the number of clients times the model size.

### 1.2 A Lightweight Method for Tackling Unknown Participation Statistics in FedAvg (FedAU)
- Authors: Shiqiang Wang (IBM), Mingyue Ji (Univ. of Utah). Venue: ICLR 2024. arXiv 2306.03401 (v1 and v2 found). Code: github.com/IBM/fedau
- (a) Mechanism: each client's aggregation weight is set online from that client's own participation history, estimating the optimal weights when participation statistics are unknown. Memory is close to FedAvg's (no per-client stored updates).
- (b) Guarantee: converges to an optimum of the original objective, with linear speedup. Assumptions not seen [unverified].
- (c) Empirical: independent, Markovian and cyclic participation patterns on several datasets, versus baselines. Claimed to outperform. Numbers not seen.
- Note: FedAvg with non-optimal weights can diverge under heterogeneous participation, per the paper's framing.

### 1.3 FedVARP: Tackling the Variance Due to Partial Client Participation in FL
- Authors: Divyansh Jhunjhunwala, Pranay Sharma, Aushim Nagarkatti, Gauri Joshi (CMU). Venue: UAI 2022 (PMLR v180). arXiv 2207.14130.
- (a) Mechanism: server-side variance reduction borrowed from SAGA. The server stores each client's latest update y_i and reuses it for absent clients. The correction is applied at the server, so clients do no extra compute or communication. ClusterFedVARP stores one update per cluster to save memory.
- (b) Claimed: partial-participation error is removed. Specific assumptions [unverified].
- (c) Empirical: ClusterFedVARP is claimed comparable to FedVARP at much lower storage. Numbers [unverified].

### 1.4 Federated Learning under Heterogeneous and Correlated Client Availability (CA-Fed)
- Authors: Angelo Rodio, Francescomaria Faticanti, Othmane Marfoq, Giovanni Neglia, Emilio Leonardi. Venue: IEEE INFOCOM 2023; journal version in IEEE/ACM ToN. arXiv 2301.04632.
- (a) Mechanism: availability modelled as an arbitrary finite-state Markov chain, correlated over time and across clients. CA-Fed adjusts per-client aggregation weights and can drop clients that are poorly available and highly correlated, trading convergence speed against bias.
- (b) Claimed: first convergence analysis of a FedAvg-like method under heterogeneous, correlated availability. Assumptions (Markov chain ergodicity etc.) [unverified].
- (c) Empirical: higher time-average accuracy and lower standard deviation than AdaFed and F3AST, on synthetic and real data (abstract).

### 1.5 Not searched in this run
- Ribero et al. availability work and "Anarchic FL" were not searched (budget). Not covered [gap].

## Topic 2: Memory-based update reuse

### 2.1 FedLaAvg (latest-gradient averaging under intermittent availability)
- Source found: "Distributed Non-Convex Optimization with Sublinear Speedup under Intermittent Client Availability", arXiv 2002.07399 (2020). I did not confirm the name "FedLaAvg" on the page [unverified naming].
- (a) Mechanism: the server keeps the latest gradient of every client and averages all of them each round. Each round it selects the available clients that have been absent longest. Stale gradients are kept on purpose.
- (b) Claimed: convergence rate O(E^{1/2}/(N^{1/4} T^{1/2})), a sublinear speedup in the number of clients. Assumptions [unverified].
- (c) Empirical: smoother training than FedAvg on MNIST and Sentiment140 (claimed). FedAvg can diverge on a simple quadratic under intermittent availability (claimed).

### 2.2 Ageing and debiasing of stale memories (related, from search snippets)
- arXiv 2111.01108 ("Resource-Efficient Federated Learning"): stale updates are boosted by a factor to offset drift (snippet only) [unverified].
- arXiv 2211.05739 (FedLesScan): older updates are scaled down and updates older than a cutoff tau are discarded (snippet only) [unverified].
- Neither was read in full. Debiasing or ageing rules are not established here.

### 2.3 FedHide: not searched. Gap.

## Topic 3: Stale-update correction in asynchronous FL

### 3.1 FedAsync: Asynchronous Federated Optimization
- Authors: Cong Xie, Sanmi Koyejo, Indranil Gupta. arXiv 1903.03934 (v1 10 Mar 2019, v5 Dec 2020).
- (a) Mechanism: the global model mixes in a locally trained model with mixing weight alpha_t = alpha * s(t - tau). Polynomial staleness function s(x) = (x+1)^(-a). Other variants: constant, hinge. Experiments used a = 0.5 (from a secondary source [unverified]).
- (b) Claimed: convergence for a restricted class of non-convex problems. Assumptions [unverified].
- (c) Claimed: adaptive (staleness-aware) mixing is more stable than constant mixing under high staleness. Numbers [unverified].

### 3.2 FedBuff: Federated Learning with Buffered Asynchronous Aggregation
- Authors: Kshitiz Malik et al. (Meta AI) [author list not verified on snippet]. Venue: AISTATS 2022. arXiv 2106.06639.
- (a) Mechanism: the server buffers K client updates before applying them. Staleness weighting is part of the design (exact rule not seen [unverified]).
- (b) Guarantee not verified on page.
- (c) Claimed: up to 3.3x more efficient than synchronous FL and up to 2.5x more than asynchronous FL.
- Follow-up: BASecAgg, arXiv 2110.02177 (So, Güler, Ali, Avestimehr, 2021). Secure aggregation across buffers whose updates come from different rounds. Claims near-FedBuff convergence without TEEs.

### 3.3 DC-ASGD: Asynchronous SGD with Delay Compensation
- Authors: Shuxin Zheng, Qi Meng, et al. Venue: ICML 2017 (PMLR 70). arXiv 1609.08326.
- (a) Mechanism: a delayed gradient g(w_stale) is corrected by a first-order Taylor term toward the current model, g(w_t) ≈ g(w_stale) + λ g ⊙ g ⊙ (w_t − w_stale), with a cheap diagonal Hessian approximation built from past gradients. Exact formula from the snippet, not from the PDF [unverified].
- (b) Claimed: convergence at the same order as sequential SGD for non-convex nets if the delay is bounded.
- (c) Claimed: beats SSGD and ASGD on CIFAR-10 and ImageNet, close to sequential SGD. Trade-off: the server stores each worker's last-sent parameters.

### 3.4 FedStaleWeight
- Not searched. No source. Gap.

## Topic 4: Normalized aggregation, few-step clients, server step scaling

### 4.1 FedNova: Tackling the Objective Inconsistency Problem in Heterogeneous Federated Optimization
- Authors: Jianyu Wang, Qinghua Liu, Hao Liang, Gauri Joshi, H. Vincent Poor [author list from memory, [unverified] on the page]. Venue: NeurIPS 2020. arXiv 2007.07481 (snippet confirmed title and venue).
- (a) Mechanism: each client's update is normalised by its effective step count tau_i. The server averages the normalised updates, then rescales by an effective global step count tau_eff = sum_i p_i tau_i. Abstract-level description; exact formula [unverified on the page].
- (b) Claimed: plain averaging with unequal tau_i converges to a stationary point of a surrogate objective (objective inconsistency). FedNova removes this inconsistency and keeps fast error convergence. Assumptions (smoothness, bounded heterogeneity) [unverified].
- (c) Empirical numbers not seen.
- Relevance: the direct baseline for "rescale each report to tau_eff steps". Normalising by a short tau_i amplifies that client's gradient noise by about tau_eff / tau_i. The paper is not known to analyse variance amplification for a crashed client [unverified].

### 4.2 FedExP: Speeding Up Federated Averaging via Extrapolation
- Authors: Divyansh Jhunjhunwala, Shiqiang Wang, Gauri Joshi. Venue: ICLR 2023. arXiv 2301.09604.
- (a) Mechanism: the server step is adaptive, an extrapolation of the averaged pseudo-gradient, POCS-inspired (snippet). The rule that sets it from the spread of client updates is [unverified]. The snippet did not confirm a dependence on the number of participating clients.
- (b) Claimed: no fixed server learning rate needed.
- (c) Claimed: faster convergence than FedAvg and baselines on realistic FL datasets.
- Note: "The Power of Extrapolation in FL" (arXiv 2405.13766) and FedProx extrapolation (arXiv 2410.01410) are follow-ups. Snippets only.

### 4.3 Variance and rescaling for heterogeneous local steps
- Woodworth et al., "Tighter Theory for Local SGD on Identical and Heterogeneous Data" (arXiv 1909.04746): tight analysis as a function of local step count H. Read only from the snippet.
- Wang et al. (IEEE TSP 2021) general framework for heterogeneous local progress (snippet).
- A 2026 preprint on heterogeneous-horizon local SGD (arXiv 2604.24463, HEW-Local SGD) sets server weights by minimising an endpoint mean-variance bound. The closest match to the rescaling question, but it is a recent preprint and unreviewed [unverified].
- No paper found that analyses variance amplification specifically when a few-step report is rescaled to tau_eff. Gap.

## Gaps
- Ribero et al., Anarchic FL, FedHide, FedStaleWeight: not searched or not found.
- Exact update formulas for MIFA, FedAU, FedVARP, FedNova, DC-ASGD: not read on a page. Verify from the PDFs before the notes are cited.

## Most relevant for: a server that rescales each report to tau_eff steps and gets few, short (crashed) reports
1. FedNova (4.1) is the direct precedent for rescaling by tau_i and tau_eff. It is also the source of the variance-amplification concern when tau_i is small. Read its normalisation formula and its variance term first.
2. MIFA and FedVARP (1.1, 1.3) reuse the last report from a client that is absent this round. For crashed short reports, that is one option: keep the last full-length report in memory instead of the short one. Check whether either paper distinguishes report length.
3. FedAU (1.2) reweights by participation history, not by report length. It could be combined with a tau_eff rescale, but that combination is not analysed in any source found.
4. FedAsync polynomial staleness (3.1) and DC-ASGD (3.3) are the closest precedent for discounting or correcting a stale report, which is the analogue of a short report arriving late.
5. FedExP (4.2) sets the server step adaptively from the client updates [rule unverified]. If short reports are noisier, that may inflate the step. This is a hypothesis, not a result found in the sources.
