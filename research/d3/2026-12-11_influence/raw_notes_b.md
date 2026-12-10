# Raw notes B: client attribution in FL, and under secure aggregation
Date: 2026-12-11. Source: WebSearch snippets plus one abstract fetch. Full PDFs were NOT read unless marked. Items marked UNVERIFIED were not checked against the paper.

## 1. Federated Shapley / gradient-based Shapley

### 1a. Wang, Rausch, Zhang, Jia, Song (2020), "A Principled Approach to Data Valuation for Federated Learning"
- arXiv 2009.06192 (search also showed a mistyped 2309.06192 in one source; the content is 2009.06192)
- Mechanism: federated Shapley value. A Shapley variant that accounts for participation order across FL rounds. Computed from local updates each iteration. Monte Carlo approximation.
- Cost: no extra communication claimed; Monte Carlo over subsets/permutations (exact counts not checked).
- Guarantees: keeps canonical Shapley properties (per the abstract summary).
- LOO agreement: not verified (PDF not read).
- Limitations: Shapley computation still needs many evaluations; plaintext updates visible to server, so no secure-aggregation compatibility claimed.

### 1b. GTG-Shapley, Liu, Chen, Yu, Liu, Cui
- arXiv 2109.02053 (Sep 2021); journal version ACM TIST-style DOI 10.1145/3501811 (2022)
- Mechanism: reconstructs models from gradient updates instead of retraining on each coalition. Guided Monte Carlo with within-round and between-round truncation.
- Cost: reduced vs. classic MC-SV. Exact numbers not checked.
- Guarantees: none formal in the snippet.
- LOO agreement: authors report close approximation to actual SV, especially under non-i.i.d. (no numbers read).
- Limitations: needs server-side visibility of per-client gradients, so incompatible with plain SecAgg. Used as server-side estimator in GreedyFed (arXiv 2312.09108).

### 1c. CGSV, Xu, Lyu, Ma, Miao, Foo, Low (NeurIPS 2021), "Gradient-Driven Rewards to Guarantee Fairness in Collaborative Machine Learning"
- NeurIPS 2021 proceedings (papers.nips.cc, paper_files/2021/...8682cc30...). No arXiv id checked.
- Mechanism: per-agent score = cosine alignment of its uploaded gradient with the aggregated gradient. No validation set needed. Used to design a reward that sparsifies the downloaded update.
- Cost: cheap (one inner product per agent per round, on plaintext gradients).
- Guarantees: authors claim efficient approximation with bounded error; fairness guarantee for the reward (details not read).
- LOO agreement: not verified.
- Limitations: needs plaintext per-client gradients; the cosine score is not a marginal contribution, so it is not a LOO estimate.

### 1d. In-Run Data Shapley / TracIn, Wang, Mittal, Song, Jia, arXiv 2406.11011 (ICLR 2025 oral)
- Mechanism: per-iteration Shapley of each gradient update, accumulated over training. First-order form equals TracIn-Ideal. Ghost dot-product trick: one backward pass for dot products, two for gradient-Hessian-gradient terms.
- Cost: one training run, no retraining. Exact overhead not checked.
- Guarantees: exact first-order TracIn-Ideal (no extra approximation per the appendix summary).
- LOO agreement: not verified.
- FL: NONE found in search results. Federated application is UNVERIFIED and would need a new design, since it needs per-sample gradients at the server.
- Follow-up 2602.00329: SGD-based proxies diverge under Adam; Adam-aware variant proposed (snippet only).

### 1e. Fed-Influence, Xue et al., arXiv 2012.10936 (AAAI 2021), "Toward Understanding the Influence of Individual Clients in Federated Learning"
- Mechanism: client influence estimated from the relation between global models in two consecutive rounds. Extended to convex and non-convex losses.
- Cost: no retraining or retracing; linear overhead (per snippet).
- Guarantees: no private-data leakage claimed (claim as stated in summary, not formally checked).
- Agreement: on synthetic and FEMNIST, estimate approximates Fed-Influence with small bias. A Pearson coefficient of 0.62 was mentioned in a snippet for the hardest setting. UNVERIFIED: check the PDF before citing.
- Limitations: needs plaintext per-round global models (server-side view); not designed for SecAgg.

## 2. Leave-one-out, self-inclusion bias

### 2a. Sendros, arXiv 2611.16065
- NOT FOUND. Two searches with the ID and the author name returned nothing matching. Treat as UNVERIFIED; do not cite until the title is confirmed.

### 2b. Jaramillo Velez, Biczok, Graell i Amat, Ostman, Pejo, "Private and Robust Contribution Evaluation in Federated Learning" (also titled "Beyond Leave-One-Out" in listings), arXiv 2602.21721 (cs.CR, 25 Feb 2026)
- Fetched abstract only.
- Mechanism: two scores compatible with secure aggregation. "Everybody-Else" is a marginal-difference score that removes self-evaluation. "Include-One-In" appears in the ERCIM news piece, not in the abstract. Also "Fair-Private", claimed to satisfy standard fairness axioms. No formulas in the abstract.
- Cost: "computational efficiency" claimed; no bounds or runtimes in the abstract.
- Guarantees: theoretical claims asserted; specifics not read.
- LOO agreement: abstract says the scores "better approximate Shapley-induced client rankings"; no LOO retraining agreement reported in the abstract.
- Limitations: self-inclusion point is the core motivation; LOO called "crude." Full paper not read.

### 2c. Fragility paper, arXiv 2509.19921, "On the Fragility of Contribution Evaluation in Federated Learning"
- Shows manipulation of LOO and related scores. "Self Improvement" attack crafts an update to maximize its own contribution score (snippet).
- Relevant to self-inclusion: a client that scores itself against an aggregate containing it can inflate the score.

## 3. Contribution / anomaly checks compatible with secure aggregation

### 3a. RoFL, Burkhalter, Lycklama, et al. (ETH Zurich), arXiv 2107.03311 (v2 retitled "RoFL: Attestable Robustness for Secure Federated Learning")
- Mechanism: zero-knowledge proofs added to secure aggregation so the server can check constraints on encrypted updates. L-infinity bound per coordinate. L2 bound by committing to squared coordinates and range-proving them. Bulletproofs over Pedersen commitments.
- Scalar revealed per client: none; only a pass/fail constraint check is revealed. Norm bound comes from public data or the median method (per snippet).
- Cost: higher than plain SecAgg because of ZK proofs; authors say Bulletproofs beat Groth16 here. Numbers not read.
- Guarantees: malicious-client robustness to norm constraints under the stated threat model.
- Code: github.com/pps-lab/rofl-project-code (academic prototype).
- Limitations: norm-only check, not a contribution score. Expensive. Follow-up RiseFL (arXiv 2311.15310) aims at lower-cost L2 check.

### 3b. ELSA, Rathee, Shen, Wagh, Popa, ePrint 2022/1695 (IEEE S&P 2023)
- Secure aggregation with malicious-client security; clients act as untrusted dealers of correlations; two-server distributed trust in a later snippet.
- Per-client scalar: NOT verified. Snippet says it filters boosted gradients; defence mechanism details not read. Cosine/Shapley use not confirmed.

### 3c. EIFFeL, Roy Chowdhury, Guo, Jha, van der Maaten, arXiv 2112.12727 (ACM CCS 2022)
- Mechanism: SAVI (secure aggregation of verified inputs). Public validation predicate, expressed as an arithmetic circuit; example L2-norm-style squared-norm threshold. Clients verify each other under one server.
- Performance (abstract, via poster): 100 clients, 10% poisoning, MNIST, 2.4 s per iteration.
- Revealed: only accept/reject of each update, not a scalar score.
- Limitations: the predicate is a pass/fail test, not a marginal contribution. Full protocol not read.

### 3d. Cosine-similarity robust aggregation under secret sharing
- SecureDL, arXiv 2404.17970: cosine between received update and receiver's global model, computed over secret-shared vectors. Reveals the aggregate of the test, not per-client values, per the snippet (UNVERIFIED in detail).
- RFLPA, arXiv 2405.15182: cosine between local updates and server updates for robust aggregation.
- ByzSFL, arXiv 2501.06953: uses ZK proofs for Byzantine robustness; notes cosine needs heavier operations.
- ByzSecAgg, arXiv 2302.09913: Byzantine-resistant SecAgg with coded computing and vector commitments (listed, not read).

## 4. Summary of what can be revealed per client under SecAgg
- Pass/fail checks (RoFL, EIFFeL): safe with SecAgg; no contribution score.
- Scalar score per client (CGSV, GTG, Fed-Influence, Wang FedSV): need plaintext updates or model snapshots. Not SecAgg-compatible as published.
- Marginal-difference scores (2602.21721): claimed SecAgg-compatible; this is the only candidate in the set that claims both LOO-style scoring and SecAgg compatibility. Needs the full paper to check the leakage model.

## 5. Gaps and next steps
- Read full PDFs of 2602.21721 (formulas, cost, leakage model) and CGSV (bounded-error claim).
- Confirm or drop Sendros 2611.16065.
- Verify the 0.62 Pearson figure in Fed-Influence.
- Search for any FL paper applying TracIn or In-Run Data Shapley (none found so far).
- Search for ELSA's defence details (cosine or Shapley?).
- No Lean or numeric claims in this file; nothing here is a derivation.
