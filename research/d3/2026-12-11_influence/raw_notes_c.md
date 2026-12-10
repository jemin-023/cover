# Raw notes C: detecting dominant/malicious clients, heterogeneous steps and ranks (2026-12-11)

Method: WebSearch snippets + one WebFetch (FedNova abstract). Full PDFs NOT read, so no formulas or numbers are verified unless marked. Unverified items are tagged [UNVERIFIED].

## 1. Objective inconsistency (heterogeneous local steps)

**FedNova: Wang, Liu, Liang, Joshi, Poor, "Tackling the Objective Inconsistency Problem in Heterogeneous Federated Optimization", arXiv 2007.07481 (NeurIPS 2020)**
- URL: https://arxiv.org/abs/2007.07481
- Mechanism: average normalised client updates, not raw cumulative changes. Each client's change is rescaled by its own step count, then the server applies the weighted mean scaled by the effective step count tau_eff = sum_i p_i tau_i. [UNVERIFIED: exact formula from memory; the abstract page has no equations. Check PDF before citing.]
- Problem: with unequal local steps, FedAvg converges to a stationary point of a surrogate objective, not the true weighted objective (solution bias, slower convergence). FedAvg and FedProx are special cases of its framework.
- Prevents: objective inconsistency bias. Abstract says it keeps convergence speed.
- Assumptions/numbers: not read; no numbers recorded.
- Relevance to us: unnormalised FedAvg lets the client with more steps pull the aggregate toward its own objective. The fix is to divide by each client's step count before averaging.

**FedLin / FedShuffle**: not searched in this pass. [NOT CHECKED]

## 2. Heterogeneous-rank LoRA aggregation

**HetLoRA: Cho, Liu, Xu, Fahrezi, Joshi, "Heterogeneous LoRA for Federated Fine-tuning of On-Device Foundation Models", arXiv 2401.06432 (v2 Feb 2024)**
- URL: https://arxiv.org/abs/2401.06432 (PDF https://arxiv.org/pdf/2401.06432v2)
- Mechanism: each client has its own rank. Server truncates the global model to each client's rank. Clients self-prune. The server zero-pads lower-rank modules to the max rank, then aggregates with sparsity weighting. [weighting scheme details UNVERIFIED beyond the phrase "sparsity-weighted"]
- Problem: a single rank forces a tradeoff between overfitting and slow convergence.
- Dominance: the zero-padding step is where a high-rank client's larger factors dominate the aggregate. Critique in arXiv 2602.13486 (2026, "Preventing Rank Collapse in Federated Low-Rank Adaptation", raFLoRA): zero-padding aggregation introduces aggregation bias. Read only from snippet. https://arxiv.org/html/2602.13486
- Numbers: authors report faster convergence and better final accuracy than homogeneous LoRA. No figures recorded.

**FLoRA: Wang et al., "FLoRA: Federated Fine-Tuning Large Language Models with Heterogeneous Low-Rank Adaptations", arXiv 2409.05976 (NeurIPS 2024)**
- URL: https://arxiv.org/abs/2409.05976
- Note: the requested ID 2402.14353 did NOT match FLoRA. Correct ID is 2409.05976. [ID corrected]
- Mechanism: stack local A_k and B_k into global modules (concatenation, no averaging), so ranks need not match. This removes aggregation noise from averaging.
- Dominance: stacking makes the global rank grow with the number of clients. A 2026 follow-up (arXiv 2602.16936 per search results, not read) adds re-compression to a fixed rank budget. [UNVERIFIED]
- Numbers: "superior performance" in homogeneous and heterogeneous settings, no figures recorded.

**FlexLoRA and FedRA**: not searched. [NOT CHECKED]

## 3. Direction-based defences against sign-flip / targeted push / replacement

**FLTrust: Cao, Fang, Liu, Gong, "FLTrust: Byzantine-robust Federated Learning via Trust Bootstrapping", arXiv 2012.13995 (NDSS 2021)**
- URL: https://arxiv.org/abs/2012.13995
- Mechanism: server holds a small clean root dataset (reported under 100 examples) and computes its own update g0. Trust score TS_i = ReLU(cos(g_i, g0)). Each client update is rescaled to ||g0|| and the aggregate is the TS-weighted mean. Negative cosine gets zero weight. [ReLU-cosine and rescaling confirmed in snippet; exact normalisation text not re-read]
- Detects/prevents: sign-flip and direction-based attacks where the malicious update points against the honest direction; norm is neutralised by rescaling.
- Assumption: root data is representative. Critique (search snippet, unnamed paper): unrepresentative root data makes honest non-iid clients look untrustworthy.

**FoolsGold: Fung, Yoon, Beschastnikh, "Mitigating Sybils in Federated Learning Poisoning", arXiv 1808.04866 (later RAID 2020 "The Limitations of Federated Learning in Sybil Settings")**
- URL: https://arxiv.org/abs/1808.04866
- Mechanism: pairwise cosine similarity of aggregated historical updates. Clients whose updates are highly similar (sybils) get a reduced learning rate. No attacker count assumed.
- Limits (snippets): O(n^2) pairwise cost; sensitive to topology in decentralised settings. A 2026 paper reports a misfire when sybils add independent noise. [UNVERIFIED, snippet only]
- Relevance: a dominant high-compute client looks like a sybil only if it repeats the same direction. Not a norm test.

**FLAME: Nguyen et al., "FLAME: Taming Backdoors in Federated Learning", arXiv 2101.02281 (USENIX Security 2022)**
- URL: https://arxiv.org/abs/2101.02281
- Mechanism: HDBSCAN-style clustering on cosine distances between updates to drop outlier models, then adaptive norm clipping (median-based bound), then calibrated Gaussian noise (DP-style) to remove backdoors.
- Detects/prevents: backdoor / model replacement. Claims low benign accuracy loss vs noise-only defences.
- Numbers: authors say negligible benign impact on image, word, and IoT tasks. No figures recorded.

**Inner product manipulation (IPM): Xie, Koyejo, Gupta, "Fall of Empires: Breaking Byzantine-tolerant SGD by Inner Product Manipulation", arXiv 1903.03936 (UAI 2020, PMLR 115:261-270)**
- URL: https://arxiv.org/abs/1903.03936
- Mechanism: malicious gradients are set to -eps times the honest mean, so the aggregate's inner product with the true gradient turns negative while the vector stays within a bounded distance. Breaks coordinate-wise median and Krum.
- Detects/prevents: this attack is a direction attack that norm-based and distance-based defences miss. Cosine-based defences (FLTrust, FoolsGold) are the natural counter.
- Note: the search query named "fault-tolerant federated learning"; the title is the IPM paper. Matched on author and ID.

**Leave-one-out cosine filters**: not searched. [NOT CHECKED]

## 4. Fairness

**q-FFL: Li, Sanjabi, Beirami, Smith, "Fair Resource Allocation in Federated Learning", arXiv 1905.10497 (ICLR 2020)**
- URL: https://arxiv.org/abs/1905.10497 ; poster https://iclr.cc/virtual/2020/poster/2041
- Mechanism: minimise sum_k p_k F_k^(q+1) / (q+1) (reweighted losses; high-loss devices get more weight). q=0 recovers FedAvg. Solver q-FedAvg. [q-FFL formula from memory; the snippet confirms only "reweighted loss parameterised by q"]
- Relevance: q-FFL can protect the worst client, but it up-weights high-loss clients, which can also favour a slow or noisy client. It is not a dominance detector.
- Guarantee: no "no client worse than local" guarantee found in this pass. [NOT CHECKED]

**Agnostic FL: Mohri, Sivek, Suresh, "Agnostic Federated Learning", arXiv 1902.00146 (ICML 2019)**
- URL: https://arxiv.org/abs/1902.00146 ; PMLR v97 mohri19a
- Mechanism: minimax over mixture weights lambda in a set Lambda of the simplex: min_h max_{lambda in Lambda} sum_k lambda_k L_k(h). Targets an unknown mixture.
- Guarantees: Rademacher-complexity bounds and convergence of a stochastic optimiser, under convexity. [from ICML slide snippet; exact theorems and definition of Lambda NOT verified]
- Relevance: the max over client weights protects the worst-case client mixture, not a per-client local baseline.

## Not found
- No paper in these results gives a "no client gets worse than local or untrained" guarantee. [NOT FOUND in this pass]
- No numbers from the sign-flip papers were checked against tables.

## Next steps (not done)
- Read FedNova PDF (formula, tau_eff weights) and q-FFL PDF (the update rule).
- Search FedLin, FedShuffle, FlexLoRA, FedRA, leave-one-out cosine filters.
