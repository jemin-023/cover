# D3: Measuring and auditing per-client influence on the global model in FL ("who moves the model and how much")

Tag legend: [abs] = read abstract/listing page only; [abs+text] = read full text (HTML or extracted PDF); [search] = from search-result snippets only, not opened. "Inference" bullets are this researcher's reasoning, not sourced claims. Algebraic statements marked **[derived, Lean pending]** are new derivations under agent.md and must not be cited as proved until a Lean proof exists.

Notation used below: round t, participating set N_t (n_t clients), client update u_k (LoRA delta), aggregation weight w_k (FedAvg: proportional to data size, sum 1), aggregate Delta = sum_k w_k u_k, validation-loss gradient g_val = grad L_val(w_t). In-house share s_k = <w_k u_k, Delta>/||Delta||^2; squared-norm share q_k = w_k^2 ||u_k||^2 / sum_j w_j^2 ||u_j||^2.

## 1. Contribution/influence measures in FL: definition, cost, what they measure, known biases

### Takeaway
The FL literature has two families. (a) Utility-based measures (LOO, the federated/per-round Shapley value, GTG-Shapley, TMC-Shapley, Fed-Influence, In-Run/TracIn first-order scores) measure an effect on validation loss or accuracy. (b) Geometry-based measures (CGSV cosine, cosine-to-aggregate, projection shares like the in-house s_k, FRECA) need no validation set and measure only how updates line up in parameter space. Only family (a) can support a claim about effect on the model's loss. Family (b) scores are known to depend on update norm unless the updates are normalized first.

### Cited Findings
**Leave-one-out (LOO)**
- In FL, LOO is commonly computed per round: the change in model performance when a client is removed from that round's participants. It is the usual cheap alternative to Shapley — search summary, attribution to [arXiv 2508.21261](https://arxiv.org/pdf/2508.21261) / [arXiv 2410.15093](https://arxiv.org/pdf/2410.15093) unconfirmed [search]. Wang et al. benchmark a federated LOO baseline against the federated SV — [arXiv 2009.06192](https://ar5iv.labs.arxiv.org/html/2009.06192) [abs+text]
- Exact client-level influence (the parameter change from removing client c) "can only be obtained" by retraining without the client, i.e. one rerun per client, which Xue et al. call prohibitively inefficient — [Xue et al., AAAI 2021, arXiv 2012.10936](https://arxiv.org/abs/2012.10936) [abs+text]
- A 2026 paper calls LOO "crude" and says it relies on "self-evaluation". It proposes an "Everybody-Else" score to remove the self-evaluation, claims the score resists manipulation, and says Shapley is incompatible with secure aggregation, which is why practitioners use LOO — [Jaramillo Velez et al., arXiv 2602.21721](https://arxiv.org/abs/2602.21721) [abs]

**Federated Shapley value (Wang et al.)**
- Computed per round: for round t, client i's value is the canonical Shapley value over that round's selected participants. The utility is the performance of the model built from earlier rounds plus the subset. Per-round values are summed over rounds. A client not selected in a round gets **0** for that round. Symmetry holds only within a round, because participation order matters across rounds — [Wang, Rausch, Zhang, Jia, Song, arXiv 2009.06192](https://ar5iv.labs.arxiv.org/html/2009.06192) [abs+text]
- Exact cost is about T·2^m utility evaluations (m = participants per round), with no extra communication. Approximations: permutation sampling, about T·m·(2r²/ε²)·log(2m/δ) evaluations, and group testing, about (log m)² scaling — same source [abs+text]
- Limitations stated by the paper: normalized variants detect noisy clients better but lose group rationality and additivity, and rarely sampled clients can get negative values — same source [abs+text]

**GTG-Shapley (Liu, Chen, Yu, Liu, Cui)**
- Rebuilds sub-models from the stored round gradients instead of retraining. It uses guided Monte Carlo permutations, between-round truncation (skip a round whose marginal gain is ≤ ε_b) and within-round truncation. The utility is test-set accuracy. Cost ranges from O(T log N) to O(T N log N) evaluations — [arXiv 2109.02053](https://ar5iv.labs.arxiv.org/html/2109.02053) [abs+text]
- It stays within about 1e-2 of exact Shapley values in all scenarios except "different distributions, same size". It is about 7.4× faster than the best baseline (TMR) in one setting. Baselines compared: exact SV, TMC-Shapley (dataset-based truncated Monte Carlo), group testing, MR (multi-round gradient), Fed-SV, TMR. The one-round (OR) scheme of Song et al. is discussed but not benchmarked — same source [abs+text]

**TMC-Shapley / Data Shapley**
- TMC-Shapley is dataset-based truncated Monte Carlo that retrains per sampled coalition; GTG-Shapley uses it as a baseline — [GTG-Shapley, arXiv 2109.02053](https://ar5iv.labs.arxiv.org/html/2109.02053) [abs+text]. (The original Data Shapley paper by Ghorbani & Zou was not opened in this session; no ID is given here.)

**ShapleyFL**
- "ShapleyFL: Robust Federated Learning Based on Shapley Value" (Sun et al., KDD 2023). Search snippets describe it as using Shapley values as aggregation weights for local updates — [NSF PAR copy](https://par.nsf.gov/servlets/purl/10448787) [search]. Not opened; definition details unverified.

**FedCE (Jiang et al., CVPR 2023)**
- Estimates each client's contribution in gradient space (direction differences from the other clients) and in data space (prediction error on the client's data from an auxiliary model aggregated *without* that client). It uses the estimates as aggregation weights for collaboration and performance fairness. Code is in NVFlare's research section — [CVPR 2023 paper](https://openaccess.thecvf.com/content/CVPR2023/html/Jiang_Fair_Federated_Medical_Image_Segmentation_via_Client_Contribution_Estimation_CVPR_2023_paper.html); [arXiv 2303.16520](https://arxiv.org/pdf/2303.16520) [search]

**CGSV (Xu, Lyu, Ma, Miao, Foo, Low, NeurIPS 2021)**
- The server first **normalizes every update to a fixed norm Γ**: u_i = Γ·Δw_i/||Δw_i||, and u_N = Σ_i r_{i,t-1} u_i. The coalition value is ν(S) = cos(u_S, u_N), and CGSV is the Shapley value of ν. The exact cost is O(2^N D). The approximation ψ_i ≈ cos(u_i, u_N) has bounded error (Theorem 1), assuming ||u_i|| = Γ and |<u_i,u_N>| ≥ 1/I. Reputation is updated as r_{i,t} = α r_{i,t-1} + (1−α) ψ_{i,t}, normalized, with α = 0.95. No validation set is needed — [NeurIPS 2021 paper](https://papers.nips.cc/paper_files/paper/2021/file/8682cc30db9c025ecd3fee433f8ab54c-Paper.pdf) [abs+text]
- Fairness is validated as the Pearson correlation (×100) between standalone and collaborative test accuracies — same source [abs+text]
- Honest agents can get negative ψ because of SGD noise — same source [abs+text]

**Fed-Influence (Xue et al., AAAI 2021)**
- FIP: the change in round-t global parameters from removing client c from the whole run. FIL/FIA: the change in test loss or accuracy evaluated at the perturbed parameters — [arXiv 2012.10936](https://ar5iv.labs.arxiv.org/html/2012.10936) [abs+text]
- Estimator: the recursion ε_t = M_t ε_{t−1} + (w_t(C_t∖{c}) − w_t), where M_t is a weighted sum of products of (I − ηH) over local steps. The Hessian is approximated by the empirical Fisher, with layer-wise truncation where error grows. Server cost is K²·m·N_s·p, client compute is zero extra, and communication is m·N_s·p per client — same source [abs+text]
- Assumptions: λI ≼ ∇²L ≼ ΛI and η < 2/Λ. The error stays bounded if γ = α^m < 1, grows linearly if γ = 1 and grows exponentially if γ > 1 — same source [abs+text]

**TracIn / In-Run Data Shapley (first-order gradient tracing)**
- In-Run Data Shapley defines a per-step utility as the validation-loss change from a subset's update. The first-order Shapley value of a training point at step t is −η_t ∇ℓ(w_t, z_val)·∇ℓ(w_t, z), summed over the steps where the point is used. The authors identify this with the "TracIN-Ideal" score of Pruthi et al. (2020). A second-order term (η²/2)·gᵀH_t(Σ batch gradients) captures within-batch interactions, so near-duplicates share value. The paper does **not** claim the first-order score equals LOO — [Wang, Mittal, Song, Jia, arXiv 2406.11011, ICLR 2025](https://arxiv.org/html/2406.11011v3) [abs+text]
- On GPT-2 small (one A100), throughput is 76.2 points/s for plain training, 70.5 for first-order "ghost" scoring and 34.4 for second-order. Against a 1000-permutation Monte Carlo reference, first-order RMSE is about 3e-4. Values are specific to one run and need the validation data ahead of time. The formulation covers SGD; Adam is future work — same source [abs+text]
- TracIn sums gradient dot products over checkpoints and replaces the inverse Hessian with the identity — search summary, attribution to [arXiv 2405.17490](https://arxiv.org/html/2405.17490v1) unconfirmed [search]. (TracIn's own arXiv ID was not verified in this session; one remembered ID turned out to be wrong.)

**Influence-function reliability**
- Influence functions are reasonably accurate in shallow networks but often wrong in deep or wide networks such as ResNet-50, because the convexity assumption fails — [Basu, Pope, Feizi, ICLR 2021, arXiv 2006.14651](https://arxiv.org/abs/2006.14651) [search]

**FRECA**
- Uses only local updates, with no validation set. FedTruth estimates a "ground-truth" global update and filters Byzantine clients. The abstract gives no comparison with Shapley — [Zhang, Zhao, Ebron, Yang, arXiv 2402.04409](https://arxiv.org/abs/2402.04409) [abs]

### Inferences
- The in-house s_k is a family-(b) measure: a projection of each update onto the realized aggregate, using no validation signal. It answers "what fraction of the parameter displacement Delta is along w_k u_k". It does not answer "how much of the loss change did client k cause".
- Among the methods surveyed, CGSV is the only geometry score designed to be norm-free, and only because it normalizes *before* aggregating. A cosine or projection against an unnormalized FedAvg Delta does not inherit that property.
- Fed-Influence's guarantees assume SGD with η < 2/Λ and an empirical-Fisher Hessian. Nothing checked here shows they carry over to LoRA with AdamW on GPT-2. Treat it as unvalidated in our setting.

### Gaps
- ShapleyFL's exact definition was not read. Its arXiv ID was not verified.
- No paper was found that applies Fed-Influence or In-Run Shapley to *client-level* federated LoRA on language models.
- The arXiv ID for the original TracIn paper was not verified.

## 2. Critiques: gradient/cosine/projection scores confounded by update magnitude; norm weighting as a "quiet" dominance channel

### Takeaway
There is direct, recent evidence of a "self-inclusion bias". When a client is scored against an aggregate that contains its own update, the score grows with that update's norm relative to the aggregate. The proposed fix is to score each client against the aggregate of everyone *else*. This matches the internal audit finding (r ≈ 0.97 between s_k and the squared-norm share).

### Cited Findings
- Sendros et al. score q_i = ⌊100·max(0, cos(δ_i, δ̄))⌋, where δ̄ is the FedAvg aggregate that includes δ_i with weight 1/K. They give the approximation cos(δ_i, δ̄) ≈ ||δ_i||/(K·||δ̄||) (their Eq. 7). The argument is that the self-term dominates the dot product and cross-terms vanish in expectation in high dimensions. This is an informal approximation, not a theorem. Predicted and measured cosines agree within 3% (for example 0.649 vs 0.640 at round 20) — [Sendros, Pavlidis, Perifanis, Efraimidis, arXiv 2611.16065, BCI 2026](https://arxiv.org/html/2611.16065v1) [abs+text]
- In the same experiments, a pure-noise adversary's mean score rose from 6.1 to 48.8 and overtook honest clients (whose mean fell from 72.1 to 28.0) by round 16. The cause: honest updates shrink as training converges while the noise norm stays near 2.1 — same source [abs+text]
- Their recommended fix is a leave-one-out reference: score δ_i against δ̄_{−i}. Other mitigations: convergence-aware thresholds and EMA-based history — same source [abs+text]
- A 2026 trajectory-Shapley paper says adversarial clients tend to submit disproportionately large-norm updates, which distorts their scores. It says cosine-gradient Shapley can over-weight large-magnitude updates and be scale-sensitive, and suggests clipping or norm regularization — [arXiv 2605.30336](https://arxiv.org/html/2605.30336v1) [search]
- Pejo et al. report that contribution scores shift significantly with the choice of aggregation rule, and that poisoning attackers can tune updates to raise their own scores or lower others' (experiments in Flower) — [arXiv 2509.19921](https://arxiv.org/abs/2509.19921) [abs]
- The "Everybody-Else" score removes self-evaluation from LOO-style scoring — [arXiv 2602.21721](https://arxiv.org/abs/2602.21721) [abs]

### Inferences
- **Why s_k tracks the squared-norm share [Lean-checked: `Audit.Dec09.share_sum_one`, `share_decomp`, and `share_orthogonal` for exactly orthogonal updates; the near-orthogonal approximation is numeric].** Because Delta = Σ_j w_j u_j, Σ_k s_k = Σ_k <w_k u_k, Delta>/||Delta||² = 1 exactly. Each s_k = (w_k²||u_k||² + Σ_{j≠k} w_k w_j <u_k,u_j>)/||Delta||². If the cross-terms <u_k,u_j> are small, as for updates from different text domains, which are close to orthogonal, then ||Delta||² ≈ Σ_j w_j²||u_j||² and s_k ≈ q_k, the squared-norm share. This is the same self-inclusion mechanism as Sendros et al.'s Eq. 7, applied to a projection instead of a cosine. It explains the audit's r ≈ 0.97.
- **Consequence for ρ_0.** Under the same near-orthogonality, ρ_0 = n_t·s_0 ≈ n_t·q_0. Since q_0 ∝ w_0²||u_0||², a data-rich client's FedAvg weight enters *squared* [Lean-checked for exactly orthogonal updates: `Audit.Dec09.share_orthogonal`; approximate otherwise]. So ρ_0 mostly reports weight and norm. It can be large without any loss effect, and small while the client steers the loss through a low-norm, well-aligned update. A "dominance" claim built on ρ_0 therefore cannot rule out quiet dominance. It is an accounting of the parameter step, not of the loss.
- **The "quiet channel".** A client can raise its displacement share with no utility gain by inflating its norm (more local steps, a larger learning rate, or noise). It can also gain loss influence without a large share. Only a utility-referenced score separates the two.
- **Cheap diagnostics to show next to s_k.** (i) The leave-self-out alignment cos(u_k, Delta_{−k}), following Sendros et al.'s fix. (ii) The partial correlation of s_k with the loss-based score after controlling for q_k. (iii) A rescaling test: multiply u_k by c on a replay and check whether the score moves (it should not for a pure-direction score).

### Gaps
- No peer-reviewed paper was found that analyzes the *projection* share <w_k u_k,Delta>/||Delta||² specifically. The closest analysis is for cosine (2611.16065, a regional conference paper (BCI 2026), informal approximation).
- 2605.30336 and 2509.19921 were not read in full, so their quantitative claims about norm are not verified.

## 3. Validity checks: how papers validate contribution measures

### Takeaway
Papers use five kinds of check: (1) correlation with true retrained LOO or exact Shapley; (2) client-removal curves, used when ground truth is unavailable; (3) adverse-behaviour injection (replication, random data, label flips or noisy labels) to check that scores move the right way; (4) stability across seeds and aggregation rules; (5) agreement with a proxy ground truth such as dataset size. LOO is notably fragile under replication. Shapley-family methods are more robust but unstable across aggregation strategies.

### Cited Findings
- **Correlation with true LOO.** Xue et al. compare estimated and exact (retrained) FIL by Pearson correlation: 0.9857 (logistic regression, synthetic), 0.7957 (CNN on FEMNIST with a large learning rate) and 0.6200 (non-convex CNN, non-IID FEMNIST) — [arXiv 2012.10936](https://ar5iv.labs.arxiv.org/html/2012.10936) [abs+text]
- **Removal application.** Removing the lowest-valued clients mid-training raised accuracy from 53.86% to 55.66% (30% removed at round 700) and from 76.10% to 76.50% (5% removed at round 1500) — same source [abs+text]
- **Removal curves as the standard effectiveness check.** The VLDB 2024 benchmark uses client-removal line plots because ground-truth contributions are unavailable — [Chen & Li, PVLDB 17, "Contributions Estimation in FL: A Comprehensive Experimental Evaluation"](https://vldb.org/pvldb/vol17/p2077-li.pdf) [abs+text]
- **Adverse-behaviour injection (same benchmark).** Four behaviours: data replication, random data generation, low-quality (shuffled-label) data and label flipping. For replication and random generation, a smaller relative score increase is better. Shapley and structured-MC Shapley stay near 0 change for replication and random generation and go negative for bad data. **LOO changes "exhibit high dispersion and many of the changes are positive"**, i.e. LOO is not robust. The benchmark notes that cosine-gradient utility catches most label flipping but not random generation — same source [abs+text]
- Finding 1 of the same benchmark: under quantity skew, most methods work because contribution is roughly data volume. Under label skew, full-coalition Shapley matters — same source [abs+text]
- **Noisy-label and backdoor detection.** Wang et al. validate the federated SV by detecting noisy-label and backdoored participants on MNIST and CIFAR-10. The federated SV beats federated LOO, especially for non-IID noisy-label detection — [arXiv 2009.06192](https://ar5iv.labs.arxiv.org/html/2009.06192) [abs+text]
- **Agreement with exact SV.** GTG-Shapley reports cosine distance, Euclidean distance and maximum difference to exact SVs — [arXiv 2109.02053](https://ar5iv.labs.arxiv.org/html/2109.02053) [abs+text]
- **Stability across aggregation rules.** Using per-round gradient-reconstructed Shapley over eight aggregation strategies (70 seeds, more than 20k runs, 3–5 clients), client rewards differed by up to about 50% of the total between strategies. Worst-client deviation from the dataset-size ground truth was about 10–13 points even for the best strategies. No strategy won consistently. The authors recommend a contribution-stability study before changing aggregators — [Geimer, Fiz, State, arXiv 2405.08044](https://arxiv.org/html/2405.08044v4) [abs+text]
- **Disagreement across utility dimensions.** Rankings by performance, fairness, reliability and resilience barely correlate (GTG Spearman mostly |Φ| < 0.1, up to −0.386; LOO from about −0.55 to 0.25) — [Pejo, arXiv 2602.22470](https://arxiv.org/html/2602.22470v1) [abs+text]
- **Replication robustness theory.** Shapley-like semivalues are not automatically replication-robust; work on replication-robust variants exists — [Han et al., Replication Robust Payoff Allocation in Submodular Cooperative Games, arXiv 2006.14583](https://ar5iv.labs.arxiv.org/html/2006.14583) [search]; [Falconer, Kazempour, Pinson, arXiv 2310.06000](https://arxiv.org/html/2310.06000v3) [search]

### Inferences
- **Contradiction to record.** Wang et al. and the VLDB benchmark find Shapley better than or more robust than LOO. 2602.22470 shows LOO and GTG rankings can disagree, and 2405.08044 shows Shapley itself is unstable across aggregators and seeds. With 5 clients, no single estimator should be treated as ground truth. Report seed variance.
- **Proposed validation battery for our measures.** (a) Pearson and Spearman correlation of each live score with retrained LOO per client, following Xue's protocol. (b) A client-removal curve. (c) A duplication test: client k uploads 2× the same data, or splits into two Sybils; check the total score does not rise. (d) A noisy or shuffled-label client: the score should fall. (e) A norm-rescaling test: multiply u_k by c with the direction unchanged. (f) The partial correlation with q_k (directly addresses the r ≈ 0.97 audit).

### Gaps
- No study was found that validates contribution scores for federated LLM or LoRA fine-tuning specifically. All benchmarks seen are on tabular or image data (VLDB: binary tabular; volatility study: image classification only).

## 4. Linear-response (first-order) estimates g_val·Δ_k and their relation to LOO

### Takeaway
The per-round first-order attribution φ_{k,t} = −<g_val(w_t), w_k u_k> is the client-level analogue of TracIn and first-order In-Run Shapley. It is additive across clients, sums to the first-order loss change of the round, and costs one validation backward pass per round. It is still linear in update norm, but that is legitimate: a large update that really lowers validation loss should score high. Its weaknesses are second-order interactions and trajectory effects. Fed-Influence is the version that carries a client's effect forward through later rounds.

### Cited Findings
- The first-order In-Run Shapley value of a point at step t is −η_t ∇ℓ(w_t,z_val)·∇ℓ(w_t,z) ("TracIN-Ideal"). The second-order term adds interactions through the validation Hessian. A first-order Taylor approximation gives Spearman correlation above 0.94 with the utility (appendix). Values are specific to one run, can be negative (about 16% of Pile corpora had negative second-order values), and add over steps — [arXiv 2406.11011](https://arxiv.org/html/2406.11011v3) [abs+text]
- Fed-Influence propagates removal effects through later rounds via M_t (products of (I − ηH)). Its correlation with true retrained LOO falls from 0.99 to 0.62 as problems become non-convex or learning rates grow — [arXiv 2012.10936](https://ar5iv.labs.arxiv.org/html/2012.10936) [abs+text]

### Inferences
- **Additivity [Lean-checked for an exactly quadratic loss: `Audit.Dec09.utilL_eq_qgame`, `qgame_loo`, `qgame_shapley`, `qgame_shapley_sum`, `qgame_loo_sum`, `first_order_coincide`; the o(‖Δ‖²) Taylor remainder is not formalised; "any semivalue" is proved only for Shapley and LOO].** With server step w_{t+1} = w_t + Delta, L_val(w_{t+1}) − L_val(w_t) = <g_val, Delta> + ½ DeltaᵀH Delta + o(||Delta||²). Define a_k = −<g_val, w_k u_k> and b_{kj} = −w_k w_j u_kᵀ H u_j. Then the coalition utility U(S) = −[L(w_t + Σ_{k∈S} w_k u_k) − L(w_t)] is quadratic: U(S) = Σ_{k∈S} a_k + ½ Σ_{k,j∈S} b_{kj}. For this game, Shapley_k = a_k + ½b_kk + ½Σ_{j≠k} b_kj, while round-LOO_k = U(N) − U(N∖k) = a_k + ½b_kk + Σ_{j≠k} b_kj. So LOO and Shapley **coincide at first order**; any semivalue equals a_k for an additive game. At second order LOO double-counts pairwise interactions, which is why per-round LOO values do not sum to the round's loss change and Shapley values do. Shapley = LOO at first order is this researcher's inference, not a claim made by 2406.11011.
- **Coalition-weight convention changes the result [Lean-checked: `Audit.Dec09.renorm_loo` (needs Σw = 1, w_k < 1), `renorm_loo_flip`, `renorm_factor_08`].** The quadratic game above uses **fixed weights**: a sub-coalition S keeps the full-round weights w_k, so they do not sum to 1 on S. Real FedAvg sub-coalitions, and every retrained LOO run, **renormalize** to w_k/W_S with W_S = Σ_{j∈S} w_j. Under renormalization the first-order utility is Σ_{k∈S} a_k / W_S, which is *not* additive. First-order round-LOO then becomes LOO_k = a_k − (w_k/(1−w_k))·Σ_{j≠k} a_j: removing k also scales everyone else up by 1/(1−w_k). For the data-rich client with, say, w_0 = 0.8, the factor is 4. Renormalized LOO_0 can then differ sharply from φ_0 and can flip sign even when φ_0 > 0. So "LOO = Shapley = φ at first order" holds **only in the fixed-weight game**. A fixed-weight per-round Shapley sums to the realized round step and agrees with φ at first order. A renormalized one measures what retrained LOO measures (remove the client and reweight the rest). The dashboard must say which convention it uses.
- **Per-round vs end-to-end LOO.** Summing φ_{k,t} over rounds is a "this run" attribution. Retrained LOO is a counterfactual: without client 0 the whole trajectory changes, including later clients' updates. They agree only to the extent that the dynamics are approximately linear around the realized trajectory. Xue's M_t recursion is the correction. Validate Σ_t φ_{0,t} against the existing LOO-without-client-0 rerun before calling it "effect on final loss". Part of any gap is *expected* from reweighting: the rerun renormalizes the remaining clients' weights, while φ uses fixed weights (see the convention bullet above). That part is not estimator error. Compare against the renormalized first-order prediction as well as against φ_0.
- **Built-in honesty check.** Each round, compare Σ_k φ_{k,t} with the realized L_val(w_{t+1}) − L_val(w_t) and show the residual (the second-order part) on the dashboard. A large residual flags rounds where the first-order split is untrustworthy.
- **Per-domain validation sets.** Using one validation set per client domain gives a 5×5 matrix Φ_t[k, d] = −<g_val^d, w_k u_k>. "Dominance" then has an operational meaning: client 0's update lowers its own domain's loss while raising the others' (negative off-diagonal entries). The scalar share s_k cannot show this.
- **AdamW / LoRA caveat.** φ is defined on the *server* update Delta, so client-side Adam does not break it. But if the server averages LoRA A and B separately, the effective weight change is not linear in the client updates. Compute g_val with respect to the aggregated LoRA parameters actually used, and treat the result as first-order in those parameters.

### Gaps
- No FL paper was found that reports the correlation between summed per-round g_val·Δ_k and retrained client-level LOO for LLM fine-tuning. This needs to be measured in-house.

## 5. Fairness and dominance definitions in the FL fairness literature (one-line pointers)

### Takeaway
"Fairness" in FL contribution work usually means either collaboration fairness (reward proportional to contribution: CGSV, FedCE) or stability and welfare of coalitions (Donahue & Kleinberg). None of the sources read gives a formal "dominance" definition that can be used directly for the "no quiet dominance" claim.

### Cited Findings
- Donahue & Kleinberg model FL as a hedonic game. Pooling trades a lower variance against a higher bias from heterogeneity. They study when stable coalitions exist under uniform, coarse-grained and fine-grained federation — [Model-sharing Games, AAAI 2021, arXiv 2010.00753](https://arxiv.org/abs/2010.00753v3) [search]; follow-up [Fairness in Model-Sharing Games, arXiv 2112.00818](https://arxiv.org/pdf/2112.00818.pdf) [search]
- Collaboration fairness, operationalized as the Pearson correlation between standalone and federated accuracy — [CGSV, NeurIPS 2021](https://papers.nips.cc/paper_files/paper/2021/file/8682cc30db9c025ecd3fee433f8ab54c-Paper.pdf) [abs+text]
- Collaboration plus performance fairness via contribution-weighted aggregation — [FedCE, CVPR 2023](https://openaccess.thecvf.com/content/CVPR2023/html/Jiang_Fair_Federated_Medical_Image_Segmentation_via_Client_Contribution_Estimation_CVPR_2023_paper.html) [search]
- Contribution can be scored along performance, fairness (demographic parity), reliability and resilience, and these rankings barely correlate — [arXiv 2602.22470](https://arxiv.org/html/2602.22470v1) [abs+text]

### Inferences
- A defensible operational definition for the paper is utility-based: client k dominates if its loss attribution (Σ_t φ_k, or retrained LOO / Shapley on mean cross-domain validation loss) exceeds a stated multiple of the equal share, **or** if it causes net harm to other domains (negative off-diagonal Φ). This is a proposal, not something taken from the literature.

### Gaps
- The "Zhao et al. COLT 2023" dominance reference named in the brief was not found or verified. Do not cite it until located.

## 6. Dashboards and audit tooling in FL frameworks

### Takeaway
No evidence was found that Flower, FATE (FATE-Board), FedML, NVIDIA FLARE or IBM FL show per-client contribution or influence in a UI. What exists is research code built on these frameworks (FedCE in NVFlare's research directory; contribution-fragility experiments in Flower). A live "who moves the model" panel would therefore be custom work.

### Cited Findings
- FedCE code is published under NVFlare's research section (fed-ce) — [FedCE, arXiv 2303.16520](https://arxiv.org/pdf/2303.16520.pdf); [NVIDIA/NVFlare repo](https://github.com/NVIDIA/NVFlare) [search]
- The contribution-score fragility experiments were implemented in the Flower framework — [arXiv 2509.19921](https://arxiv.org/abs/2509.19921) [abs]
- The VLDB 2024 benchmark releases an "adaptable testing framework" for FL contribution estimation (research code, not a dashboard) — [PVLDB 17 p2077](https://vldb.org/pvldb/vol17/p2077-li.pdf) [abs+text]; code pointer [veevang/flce via author page](https://veevang.github.io/publications) [search]
- DPVS-Shapley presents itself as a "universal contribution evaluation component" for FL, but no framework integration was confirmed — [arXiv 2410.15093](https://arxiv.org/pdf/2410.15093) [search]

### Inferences
- Since no framework precedent was found, the dashboard should show its definitions (formula plus "measures parameter displacement" vs "measures loss effect") on the panel itself. Reviewers cannot fall back on a framework default.

### Gaps
- Documentation for each framework (Flower, FATE-Board, FedML, IBM FL, NVFlare dashboard) was not searched one by one. The absence finding rests on two general searches and should be called "no evidence found", not "none exist".

## 7. Recommendation for 5 clients, T = 40: what to compute live vs offline, with cost

### Takeaway
Live, at about zero to low cost: (1) keep s_k but **relabel it "parameter-displacement share"** and show it next to q_k and cos(u_k, Delta_{−k}); (2) the first-order loss attribution φ_{k,t} on per-domain validation sets, with the second-order residual; (3) per-round exact Shapley over reconstructed models. With n = 5, exact per-round Shapley costs only 32 validation evaluations per round and needs no retraining. Offline: retrained LOO (n+1 = 6 runs per seed) as ground truth, and optionally retrained exact Shapley (2^5 = 32 coalitions, 31 trainings per seed). Only utility-based measures (2 and 3, checked against the offline ones) can support "no single client can quietly dominate". s_k alone cannot.

### Cited Findings
- Per-round exact federated SV costs about T·2^m utility evaluations on models rebuilt from the round's updates, with no retraining and no extra communication — [Wang et al., arXiv 2009.06192](https://ar5iv.labs.arxiv.org/html/2009.06192) [abs+text]
- Gradient-reconstructed per-round Shapley (GTG-style) stays close to exact SVs, but such values vary substantially across aggregation strategies and seeds — [arXiv 2109.02053](https://ar5iv.labs.arxiv.org/html/2109.02053) [abs+text]; [arXiv 2405.08044](https://arxiv.org/html/2405.08044v4) [abs+text]
- First-order gradient-dot-product scoring adds little overhead on GPT-2 small (70.5 vs 76.2 points/s for per-sample ghost scoring). Client-level scoring needs only one validation gradient per round — [arXiv 2406.11011](https://arxiv.org/html/2406.11011v3) [abs+text]
- Retrained LOO is fragile under replication-type behaviour (high dispersion); Shapley over all coalitions is more robust — [PVLDB 17 p2077](https://vldb.org/pvldb/vol17/p2077-li.pdf) [abs+text]
- Cosine or projection scores against an aggregate that includes the client inherit self-inclusion and norm bias. Use a leave-self-out reference — [arXiv 2611.16065](https://arxiv.org/html/2611.16065v1) [abs+text]

### Inferences

Cost table for n = 5 clients, T = 40 rounds. Validation evaluations use a held-out set. "Runs" means full FL trainings, multiplied by the number of seeds.

| Measure | Measures | When | Cost |
|---|---|---|---|
| s_k projection share (+ q_k, ρ_0) | Parameter-displacement geometry; ≈ squared-norm share | Live | O(n·p) per round; free |
| cos(u_k, Delta_{−k}) leave-self-out alignment | Direction agreement with the other clients | Live | O(n·p) per round; free |
| φ_{k,t} = −<g_val, w_k u_k> (per-domain: 5×5) | First-order effect on validation loss; additive; = per-round LOO = Shapley at first order **only under fixed weights** (renormalized LOO differs by −(w_k/(1−w_k))Σ_{j≠k}a_j) | Live | 1 validation backward pass per round per validation set (5 if per-domain), plus n dot products; about 40–200 validation backward passes in total |
| Per-round exact Shapley on reconstructed models (Wang-style) | Interaction-aware effect on loss within the round. State the convention: fixed weights (sums to the round step, matches φ at first order) or renormalized w_k/W_S (matches what retrained LOO measures) | Live or near-live | 2^5 = 32 coalitions; the empty one is w_t (already evaluated), so 31 validation forward passes per round; 1,240 forward passes over T = 40 |
| Per-round LOO on reconstructed models | Marginal effect of removing k from the round | Live | n = 5 extra validation forward passes per round; 200 over T |
| Fed-Influence recursion (Xue) | Trajectory-propagated LOO estimate | Offline or experimental | Server about K²·m·N_s·p; assumes SGD and η < 2/Λ; unvalidated for AdamW + LoRA |
| Retrained LOO | True counterfactual effect on final loss | Offline | n + 1 = 6 runs per seed (5 if the full run already exists) |
| Retrained exact Shapley | Full-coalition counterfactual Shapley | Offline | 2^5 = 32 coalitions = 31 trainings per seed (these include the full run and the 5 LOO runs) |

- **"Pull" definitions.** Wang et al.'s federated SV assigns **0** in rounds where a client is absent and sums over rounds. That is citable precedent for the "absent = 0" convention. Its run total satisfies efficiency (it sums to the total utility gain). The "ignore absent" variant is a per-participation rate. These are two different quantities, not competing estimates: total = mean-per-participation × number of rounds participated. Show both, labelled. Use the absent-as-0 total for "how much did k move the model overall" and the conditional rate for "how hard does k pull when present". This is a convention choice. The literature does not settle which one "pull" should mean.
- **Paper claim.** Replace "update share s_k shows no client dominates" with a utility-based statement: client 0's attributed share of the validation-loss reduction, by first-order and by per-round exact Shapley, checked against retrained LOO (and optionally retrained Shapley) over multiple fresh seeds, with confidence intervals. Keep s_k as a descriptive geometry panel. Report its r ≈ 0.97 with q_k openly as a limitation.
- **Dashboard honesty rules.** (1) Name each panel by what it measures ("parameter displacement" vs "loss effect"). (2) Show the first-order residual. (3) Show seed or bootstrap bands. (4) Display the norm-rescaling and duplication sanity tests once, offline, as a badge of validity.
- **Lean obligations (agent.md).** Done 2026-12-09 in `lean/Audit/Dec09.lean`: Σ_k s_k = 1 with the self-term/cross-term decomposition (`share_sum_one`, `share_decomp`); the quadratic-game Shapley vs LOO formulas (`qgame_loo`, `qgame_shapley`); first-order additivity (`first_order_coincide`); and the renormalized first-order LOO formula LOO_k = a_k − (w_k/(1−w_k))Σ_{j≠k}a_j (`renorm_loo`). The near-orthogonality approximation s_k ≈ q_k is an approximation and needs a numerical check, not a Lean proof.

### Gaps
- Wall-clock costs for per-round reconstructed Shapley on GPT-2 + LoRA were not found in the literature. 31 forward passes over the validation set per round must be timed in-house; it depends on validation-set size.
- No source was found that gives seed-to-seed variance of retrained LOO or Shapley for 5-client LLM fine-tuning, which is needed to size the number of offline seeds.
