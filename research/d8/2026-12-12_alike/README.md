# Literature research: a round-0 heterogeneity gate for COVER (federated LoRA)

Date: 2026-12-12. Scope: literature (2019-2026) for a "no-regret" gate or shrinkage that falls back from COVER (FedNova-style per-layer normalised aggregation, full-depth steps on weak clients) to the plain baseline (FedNova / FedAvg / top-only) when clients are alike, decided from quantities the server already has, ideally from a one-shot round-0 test on per-client gradients. Target setting: federated LoRA, GPT-2 small, 5 clients, about 20x-100x compute spread. Covers research questions (a)-(f) of the brief.

No new theorem is proved in this file. Any gate guarantee later written in the repo is a new derivation and must be labelled [derived, Lean pending] until its Lean proof builds (agent.md).

**Verification convention.** VERIFIED = the arXiv abstract, HTML or PDF page was opened with WebFetch in this session and the quoted content was seen. Where only the abstract was seen, the entry says so, and the formula is marked as not seen. UNVERIFIED = seen only in a search snippet, or recalled from memory, or the link was not opened. Rejected IDs are listed at the end because they were returned as wrong papers by fetch.

**Correction to the brief.** The brief writes FedNova's client quantity as d_i = (x_i,0 - x_i,tau_i)/a_i. The FedNova paper (verified, Eq. 12 in the HTML) defines d_i = G_i a_i / ||a_i||_1, where G_i stacks the stochastic gradients of the round, and the server update is x <- x - tau_eff * sum_i p_i * eta * d_i. Use the paper's form.

---

## (a) No-regret / safe / adaptive aggregation

### a1. Adaptive Personalized Federated Learning (APFL)
- Authors: Yuyang Deng, Mohammad Mahdi Kamani, Mehrdad Mahdavi. arXiv:2003.13461 (cs.LG), v3 Nov 2020. Venue: arXiv only (as listed on the page).
- URL: https://arxiv.org/abs/2003.13461
- Verified by fetch: yes (abstract page only; no equations seen).
- Setting: each client trains a local model while contributing to a global model; personalised model is a mixture of local and global.
- Method (as far as the abstract says): derives a generalisation bound for the local-global mixture and claims an optimal mixing parameter; reports convergence for smooth strongly convex and non-convex losses. The adaptive update rule for alpha_i was NOT seen on the page. The brief's formula v_i = alpha_i w_i + (1-alpha_i) v_i^local is UNVERIFIED as a statement of APFL.
- Theorem statements: not seen.
- Limitations: adaptive alpha rule not verified; the link to FedAvg at alpha = 1 not verified.
- Applies to federated LoRA with 5 clients and ~100x compute spread? (med) because the mixing idea is a personalisation gate, not a heterogeneity-switch; it needs per-client local models, which COVER does not keep.

### a2. Ditto: Fair and Robust Federated Learning Through Personalization
- Authors: Tian Li, Shengyuan Hu, Ahmad Beirami, Virginia Smith. ICML 2021. arXiv:2012.04221 (first submitted 8 Dec 2020).
- URL: https://arxiv.org/abs/2012.04221
- Verified by fetch: yes (abstract page only).
- Setting: personalised FL with a regulariser pulling each personal model toward the global model.
- Method (from brief, UNVERIFIED on this page): personal v_k minimises F_k(v_k) + (lambda/2)||v_k - w||^2; lambda interpolates between local training and FedAvg. The page only says Ditto is "a simple, general framework for personalized federated learning" and that it is analysed on linear problems.
- Limitations: formula not seen.
- Applies to federated LoRA with 5 clients and ~100x compute spread? (med) because lambda -> infinity recovers the global model, a natural "fall back to baseline" limit; but it is a personalisation method, not an aggregation gate.

### a3. Safe Policy Improvement with Baseline Bootstrapping (SPIBB)
- Authors: Romain Laroche, Paul Trichelair, Remi Tachet des Combes. ICML 2019. arXiv:1712.06924 (first submitted Dec 2017; v5 June 2019).
- URL: https://arxiv.org/abs/1712.06924
- Verified by fetch: yes (abstract page only; the probabilistic bound was NOT seen).
- Setting: batch RL; learn a policy guaranteed (with high probability) to be at least as good as the baseline that generated the data.
- Method: change the learned policy only on state-action pairs with insufficient data counts (N_min threshold); keep baseline behaviour elsewhere. Pi_b-SPIBB "comes with SPI theoretical guarantees" (abstract).
- Theorem: not seen. The exact bound, the role of epsilon/N_min and the assumptions are UNVERIFIED.
- Follow-up: Simao, Laroche, Tachet des Combes, AAMAS 2020, arXiv:1909.05236 (search snippet only, UNVERIFIED) handles an unknown baseline.
- Applies to federated LoRA with 5 clients and ~100x compute spread? (low) because the analogy (fall back to baseline where data are uncertain) is good, but the uncertainty measure is count-based over state-action pairs, not heterogeneity between clients.

### a4. Conservative Bandits
- Authors: Yifan Wu, Roshan Shariff, Tor Lattimore, Csaba Szepesvari. ICML 2016, PMLR 48:1254-1262 (venue from search snippet, UNVERIFIED for pages). arXiv:1602.04282 (stat.ML, Feb 2016).
- URL: https://arxiv.org/abs/1602.04282 (HTML fetched: https://arxiv.org/html/1602.04282)
- Verified by fetch: yes (HTML).
- Setting: multi-armed bandit where the learner must earn at least a (1-alpha) fraction of the reward of a known default arm 0.
- Constraint (Sec. 2.1, stochastic form): sum_{s=1}^t mu_{I_s} >= (1-alpha) mu_0 t for all t in {1..n}, with probability >= 1-delta and for every horizon n.
- Theorem 2 (stochastic Conservative UCB): regret of order R_n = O~( sqrt(nKL) + KL/(alpha mu_0) ), L = psi^delta(n), with a log-type factor; the constraint penalty is additive.
- Theorem 9 (lower bound): there exists mu in [0,1]^K with expected regret at least a constant times B = max{ K/((16e+8) alpha mu_0), sqrt(Kn)/sqrt(16e+8) }, valid when min{mu_0, 1-mu_0} >= max{ 1/(2 sqrt(alpha)), sqrt(e+1/2) } sqrt(K/n).
- Assumptions: known mu_0 (relaxed in Sec. 3.5); 1-sub-Gaussian noise; mu_i in [0,1]; the lower bound uses unit-variance normal rewards.
- Limitations: bandit, not FL; known baseline assumption.
- Applies to federated LoRA with 5 clients and ~100x compute spread? (med) because the "never drop below (1-alpha) of the baseline, at every time" constraint is the right shape of a fall-back guarantee, and the additive penalty KL/(alpha mu_0) is the kind of price a gate pays; but the rounds here are not a bandit with rewards.

### a5. Conservative exploration (Kazerouni et al.)
- NOT VERIFIED. The arXiv ID 1611.08284 returned a different paper (multilinear Marcinkiewicz-Zygmund inequalities) and is rejected. The result should be located by title before citation.

### a6. Model-selection / switch estimators (no free lunch background)
- arXiv:2006.11170 (search snippet, UNVERIFIED for pages): a review of model selection notes that Yang (2005) showed a consistent selection followed by estimation cannot in some settings reach the minimax rate. Cited only as a pointer; not fetched.
- arXiv:1612.01205 (search snippet, UNVERIFIED): "switch" estimators in off-policy evaluation that move between two estimators adaptively.

---

## (b) Heterogeneity-estimating statistics

### b1. Gradient Diversity: a Key Ingredient for Scalable Distributed Learning
- Authors: Dong Yin, Ashwin Pananjady, Max Lam, Dimitris Papailiopoulos, Kannan Ramchandran, Peter Bartlett. arXiv:1706.05699 (June 2017; v3 Jan 2018). Venue: not stated on the page (published at AISTATS 2018 per common knowledge, UNVERIFIED).
- URL: https://arxiv.org/abs/1706.05699 ; HTML v3 https://arxiv.org/html/1706.05699v3
- Verified by fetch: yes (HTML v3 for formula and theorem; abstract page).
- Setting: distributed mini-batch SGD; per-worker (or per-example) gradients.
- Definition 4 (verified, HTML v3): Delta_S(w) := sum_{i=1}^n ||grad f_i(w)||_2^2 / || sum_{i=1}^n grad f_i(w) ||_2^2. Expanded form includes cross terms sum_{i != j} <grad f_i, grad f_j> in the denominator.
- Definition 5 (verified): B_S(w) := n * Delta_S(w).
- Theorem 3 (informal, verified): if the mini-batch size B satisfies B <= delta * B_S(w) + 1 for all w in the trajectory set W_T, then mini-batch SGD with the same step size reaches a (1 + delta/2) epsilon-suboptimal point in the same number of iterations as serial SGD, so the mini-batch run is B times cheaper in iterations.
- Limitations: the theorem is for a convex, smooth setting with a trajectory-set condition; the statistic is an in-sample ratio and its estimation from few workers is not discussed in the parts seen.
- Applies to federated LoRA with 5 clients and ~100x compute spread? (high) because it is a ready-made ratio of squared individual gradient norms to the squared norm of the sum, computable at round 0 from the 5 client gradients; with n = 5 it is a very coarse statistic, though, and its noise is not characterised.

### b2. FedExP: Speeding Up Federated Averaging via Extrapolation
- Authors: Divyansh Jhunjhunwala, Shiqiang Wang, Gauri Joshi. ICLR 2023 (oral). arXiv:2301.09604 (Jan 2023; revised Mar 2023).
- URL: https://arxiv.org/abs/2301.09604 ; HTML https://arxiv.org/html/2301.09604
- Verified by fetch: yes (HTML, Eq. 9 and Algorithm 1 step 11).
- Setting: FedAvg with an adaptive server step size from client-update dispersion.
- Server step (verified, Eq. 9): eta_g^(t) = max{ 1 , sum_{i=1}^M ||Delta_i^(t)||^2 / ( 2M ( ||Delta_bar^(t)||^2 + epsilon ) ) }, where Delta_bar = (1/M) sum_i Delta_i. Epsilon is a small positive constant added to the denominator; the page says that for large enough epsilon the algorithm reduces to FedAvg.
- Reduction (my inference, verified arithmetic): if all client updates are identical, the ratio is (M ||Delta||^2)/(2M ||Delta||^2) = 1/2, so the max returns 1 (FedAvg). The page says the numerator/denominator ratio is a "gradient-diversity" type quantity and that larger step sizes follow larger diversity.
- Assumptions: the convergence theorems assume full-batch gradients, full participation, eta_l <= 1/(6 tau L), and Assumptions 1-3 (not all seen). The approximate projection condition "may not hold in general" in stochastic or underparameterised settings.
- Limitations: the epsilon-blow-up when Delta_bar is near zero but individual updates are not.
- Applies to federated LoRA with 5 clients and ~100x compute spread? (high) because the statistic is exactly the dispersion ratio the gate needs, computable at round 0 and at every round from reports the server already holds; its identical-update limit gives the FedAvg fallback for free; with 5 clients the ratio is noisy, so epsilon and a shrinkage on top are needed.

### b3. A Field Guide to Federated Optimization
- Authors: Jianyu Wang, Zachary Charles, and 51 others. arXiv:2107.06917 (July 2021).
- URL: https://arxiv.org/abs/2107.06917
- Verified by fetch: yes (abstract page only).
- Scope: practical guide to designing and evaluating federated optimizers, including heterogeneity and communication. The abstract does not define a heterogeneity statistic, and no formula was seen. The brief's "(B,G)-dissimilarity" is not on this page.
- Applies to federated LoRA with 5 clients and ~100x compute spread? (med) because it is a useful checklist for simulation design but gives no gate.

### b4. Federated Optimization in Heterogeneous Networks (FedProx)
- Authors: Tian Li, Anit Kumar Sahu, Manzil Zaheer, Maziar Sanjabi, Ameet Talwalkar, Virginia Smith. MLSys 2020 (from the page's comment field). arXiv:1812.06127 (Dec 2018; v5 Apr 2020).
- URL: https://arxiv.org/abs/1812.06127
- Verified by fetch: yes (abstract page only).
- Setting: heterogeneous devices with different local work; proximal term.
- Bounded dissimilarity assumption: not stated in the abstract. The FedProx term mu/2 ||w - w_t||^2 was not seen on this page.
- Applies to federated LoRA with 5 clients and ~100x compute spread? (med) because it is the standard reference for varied local work under heterogeneity; the proximal term is an alternative to a gate.

### b5. Bounded gradient dissimilarity (FedNova's B, kappa form; SCAFFOLD's zeta)
- SCAFFOLD: Karimireddy, Kale, Mohri, Reddi, Stich, Suresh, arXiv:1910.06378 (Oct 2019; ICML 2020 per the brief, UNVERIFIED venue). Verified by fetch: yes (abstract and HTML). The page does not state a zeta^2 bounded-dissimilarity assumption in the parts read; the abstract says FedAvg suffers "client-drift" when data are non-iid and that SCAFFOLD "is not affected by data heterogeneity or client sampling." URL: https://arxiv.org/abs/1910.06378 .
- FedNova's dissimilarity assumption (verified in Sec. on Assumption 3 of arXiv:2007.07481): for weights w_i >= 0 summing to 1, sum_i w_i ||grad F_i(x)||^2 <= beta^2 || sum_i w_i grad F_i(x) ||^2 + kappa^2, with beta^2 >= 1, kappa^2 >= 0. A round-0 estimate of (beta^2, kappa^2) from the per-client gradients would be a direct fit for this inequality; that estimator is NOT in the literature found (see section (d)).
- Applies to federated LoRA with 5 clients and ~100x compute spread? (med) because the (beta, kappa) form is the most usable heterogeneity statement for FedNova-type aggregation; the estimation step is the open part.

### b6. Layer-wise discrepancy-based aggregation (FedLAMA)
- Authors: Sunwoo Lee, Tuo Zhang, Chaoyang He, Salman Avestimehr. arXiv:2110.10302 (Oct 2021; v3 Jan 2022).
- URL: https://arxiv.org/abs/2110.10302
- Verified by fetch: yes (abstract page; no weight formula seen).
- Method: sets a per-layer aggregation interval that balances cross-client parameter divergence against communication cost; layers with low divergence are averaged less often.
- Applies to federated LoRA with 5 clients and ~100x compute spread? (med) because a per-layer divergence statistic is the natural per-layer version of the COVER gate; the page gives no formula.

---

## (c) Normalised averaging and variance-aware weighting

### c1. FedNova: Tackling the Objective Inconsistency Problem in Heterogeneous Federated Optimization
- Authors: Jianyu Wang, Qinghua Liu, Hao Liang, Gauri Joshi, H. Vincent Poor. NeurIPS 2020 (venue from brief, the arXiv abstract says "arXiv preprint"). arXiv:2007.07481 (July 2020).
- URL: https://arxiv.org/abs/2007.07481 ; HTML https://arxiv.org/html/2007.07481 (the page is ~205k characters; only the first ~100k were read).
- Verified by fetch: yes (abstract and HTML for Eq. 12, assumptions, the FedAvg-equivalence statement).
- Setting: heterogeneous local steps tau_i; normalises each client's accumulated gradient by its effective step count.
- Update (verified, Eq. 12): d_i^(t) = G_i^(t) a_i^(t) / ||a_i^(t)||_1 ; global update x^(t+1) - x^(t) = - tau_eff^(t) sum_i p_i eta d_i^(t). For FedAvg consistency: tau_eff = sum_i p_i tau_i. For vanilla SGD a_i = (1,...,1), so ||a_i||_1 = tau_i.
- FedAvg reduction (verified): with vanilla SGD and equal local steps (tau_i = tau for all i), FedNova is equivalent to FedAvg; the paper's Figure 2 states this for tau_i = 30. More generally, aggregation weights reduce to p_i when every client takes the same number of steps.
- Assumptions (verified): (1) each F_i is L-smooth; (2) unbiased stochastic gradients with E||g_i - grad F_i||^2 <= sigma^2; (3) bounded dissimilarity: sum_i w_i ||grad F_i(x)||^2 <= beta^2 || sum_i w_i grad F_i(x)||^2 + kappa^2, beta^2 >= 1, kappa^2 >= 0.
- Rate (verified, summary): with eta = sqrt(m/(tau_bar T)), the surrogate gradient norm is O(1/sqrt(m tau_bar T)) plus sigma^2 and kappa^2 terms that decay as O(1/(tau_bar T)).
- Limitations: convergence results only; the paper's dissimilarity term is in the expression, not separately estimated.
- Applies to federated LoRA with 5 clients and ~100x compute spread? (high) because it is the aggregator COVER uses; its exact FedAvg reduction (equal tau_i) is the condition a gate would test for, and the beta/kappa form is the heterogeneity quantity.

### c2. Adaptive Federated Optimization (FedAdam / FedAdagrad / FedYogi)
- Authors: Sashank Reddi, Zachary Charles, Manzil Zaheer, Zachary Garrett, Keith Rush, Jakub Konecny, Sanjiv Kumar, H. Brendan McMahan. ICLR 2021. arXiv:2003.00295 (Feb 2020; revised Sept 2021).
- URL: https://arxiv.org/abs/2003.00295 ; HTML https://arxiv.org/html/2003.00295
- Verified by fetch: yes (HTML for the server update and assumptions).
- Client step: K local SGD steps, Delta_i^t = x_{i,K}^t - x_t; server pseudo-gradient Delta_t = average over S of Delta_i^t.
- Server update (verified): m_t = beta1 m_{t-1} + (1-beta1) Delta_t; FedAdagrad v_t = v_{t-1} + Delta_t^2; FedYogi v_t = v_{t-1} - (1-beta2) Delta_t^2 sign(v_{t-1} - Delta_t^2); FedAdam v_t = beta2 v_{t-1} + (1-beta2) Delta_t^2; x_{t+1} = x_t + eta m_t / (sqrt(v_t) + tau). v_{-1} >= tau^2 is assumed; beta1 = 0 is assumed "for expository purposes".
- FedAvg reduction (verified): "FedAvg is the special case where Sgd is used as both client and server optimizer and server learning rate is 1" (server momentum 0). The adaptive variants are not stated to reduce to FedAvg; beta1 = 0 removes momentum but the per-coordinate scaling by (sqrt(v_t)+tau) still changes the step.
- Assumptions (verified): L-smooth F_i; bounded local variance sigma_l; global variance (1/m) sum_i ||grad [F_i]_j - grad f_j||^2 <= sigma_{g,j}^2, with sigma_g = 0 corresponding to the i.i.d. case; bounded gradients |[grad f_i(x,z)]_j| <= G. Theorem 1 uses sigma^2 = sigma_l^2 + 6 K sigma_g^2.
- Applies to federated LoRA with 5 clients and ~100x compute spread? (med) because the server-side variant is not what COVER needs, but the statement "sigma_g = 0 is iid" and the pseudo-gradient average are directly usable in the round-0 test.

### c3. FedShuffle: Recipes for Better Use of Local Work in Federated Learning
- Authors: Samuel Horvath, Maziar Sanjabi, Lin Xiao, Peter Richtarik, Michael Rabbat. TMLR 2022 (from the page). arXiv:2204.13169 (Apr 2022; v3 Sept 2022).
- URL: https://arxiv.org/abs/2204.13169
- Verified by fetch: yes (abstract only).
- Setting: different data sizes implying different local update counts; random reshuffling; client sampling.
- Claim: first local-update method with convergence guarantees combining random reshuffling, data imbalance and client sampling; claims to remove the objective mismatch that FedNova targets. The normalisation and the FedAvg reduction were NOT seen.
- Applies to federated LoRA with 5 clients and ~100x compute spread? (med) because the unequal-step regime is COVER's regime; the reduction condition is UNVERIFIED here.

### c4. FedLAMA (layer-wise aggregation interval) — see b6.

---

## (d) Round-0 switching, shrinkage and pretest estimators

### d1. Game-theoretic statistics and safe anytime-valid inference (SAVI)
- Authors: Aaditya Ramdas, Peter Grunwald, Vladimir Vovk, Glenn Shafer. arXiv:2210.01948 (math.ST; v2 June 2023).
- URL: https://arxiv.org/abs/2210.01948
- Verified by fetch: yes (page only; e-value definition NOT seen on the page).
- Content seen: e-processes and confidence sequences valid at any stopping time, built from test martingales (nonnegative martingales starting at 1), interpreted as the wealth of a betting player.
- E-value definition (from the standard literature, UNVERIFIED here): a nonnegative random variable E with E[E] <= 1 under the null; reject when E >= 1/alpha (Markov).
- Applies to federated LoRA with 5 clients and ~100x compute spread? (med) because a sequential, anytime-valid test lets the server stop testing and keep the baseline if the evidence is thin; with n = 5 the power of an e-value test is low, so this helps the error control more than the power.

### d2. E-values and FDR control (Wang and Ramdas)
- Authors: Ruodu Wang, Aaditya Ramdas. arXiv:2009.02824 (Sept 2020; v5 Dec 2021).
- URL: https://arxiv.org/abs/2009.02824
- Verified by fetch: yes (abstract page). The abstract states: "e-values are realized by random variables with expectation at most one under the null." Nonnegativity and the rejection rule were not seen on the page.
- Applies to federated LoRA with 5 clients and ~100x compute spread? (low) because it is about multiple testing; useful only as a definition reference.

### d3. Cluster-Seeking James-Stein Estimators
- Authors: K. Pavan Srinath, Ramji Venkataramanan. IEEE Trans. Information Theory 64(2), 2018 (journal version); arXiv 2016 (v1 Feb 2016); arXiv:1602.00542.
- URL: https://arxiv.org/abs/1602.00542
- Verified by fetch: yes (abstract).
- Method (abstract): components of the observed vector are clustered and the elements of each cluster are shrunk toward a common attractor; the number of clusters and attractors are data-driven. Claims concentration results and "significant risk reduction over the ML-estimator" for large n. The classical James-Stein dominance over ML in dimension > 2 is cited.
- Explicit risk bound: not seen in the abstract.
- Applies to federated LoRA with 5 clients and ~100x compute spread? (med) because client-level estimates shrunk toward a pooled centre is the structure of the gate; with 5 clients the dimension is too small for the James-Stein gain to be large (JS dominance over ML needs dimension >= 3 per the classical result, and the gain is small).

### d4. Personalized Federated Learning with Multiple Known Clusters
- Authors: Boxiang Lyu, Filip Hanzely, Mladen Kolar. arXiv:2204.13619 (Apr 2022).
- URL: https://arxiv.org/abs/2204.13619
- Verified by fetch: yes (abstract page).
- Setting: known cluster structure; regularise parameters so that users in the same cluster share weights; hierarchical linear model.
- CORRECTION: the search snippet said this paper names a James-Stein open problem. The fetched abstract does NOT say that; the James-Stein claim is UNVERIFIED and should not be cited from this paper.
- Applies to federated LoRA with 5 clients and ~100x compute spread? (low) because it needs known clusters.

### d5. FedStein: James-Stein estimator for batch-norm statistics
- Authors: Sunny Gupta, Nikita Jangid, Amit Sethi. FL@FM-NeurIPS 2024 workshop. arXiv:2410.03499.
- URL: https://arxiv.org/abs/2410.03499 (HTML https://arxiv.org/html/2410.03499v1)
- Verified by fetch: yes (abstract).
- Method: clients share James-Stein estimates of batch-norm statistics, keep BN parameters local; reports gains "exceeding 14% in certain domains" over FedAvg and FedBN.
- Applies to federated LoRA with 5 clients and ~100x compute spread? (low) because GPT-2 uses LayerNorm, not batch-norm, and the paper is a multi-domain vision setting.

### d6. Pretest and Stein-type estimators (classical literature)
- Judge and Bock (1978, book; UNVERIFIED, cited via a Stern working paper snippet). Positive-part Stein-type estimator dominates the plain Stein estimator; pretest estimators have bounded but non-zero maximum risk excess relative to the better of the two arms.
- Baranchick (positive-part result), UNVERIFIED.
- Giles (pretest estimator papers): NOT located on arXiv in this session; not cited.
- Shao and Strawderman (Annals 1994), UNVERIFIED snippet: an estimator dominating the positive-part James-Stein rule; Bock (1988) and Brown (1988) imply no estimator dominating the positive-part estimator has uniformly smaller unbiased risk estimate.
- Hansen, "minimax shrinkage efficiency bounds" (University of Wisconsin working paper, users.ssc.wisc.edu/~bhansen/papers/et_15b.pdf; not on arXiv): seen only as a search snippet, UNVERIFIED. Snippet claims the efficiency bound is the lowest achievable risk in a class of minimax orthogonally invariant estimators, defines regret as risk minus that bound, and MaxRegret as its supremum over the parameter space.
- Quantile-regression pretest vs shrinkage (arXiv:1707.03820, snippet only, UNVERIFIED): pretest is better for small departures, shrinkage for large.
- Positive-shrinkage and pretest Monte Carlo (arXiv:1109.2527, snippet only, UNVERIFIED).
- Applies to federated LoRA with 5 clients and ~100x compute spread? (med) because the hard pretest (switch if a test rejects) has a bounded but non-zero maximum regret, and a positive-part shrinkage weight is the smooth version; the risk formulas are for Gaussian normal means, not for gradient reports.

### d7. Unbiased / cross-fitted heterogeneity estimators; DerSimonian-Laird tau^2
- DerSimonian and Laird (1986), Controlled Clinical Trials 7, random-effects tau^2 estimator. UNVERIFIED (recalled; not on arXiv).
- Bias comparisons: Bakbergenuly, Hoaglin, Kulinskaya simulation studies on arXiv (arXiv:1904.01948, 1903.01362, 2010.11009; search snippets only, UNVERIFIED). They compare DL, REML, Mandel-Paule, Jackson and corrected DL for tau^2 in meta-analysis of mean differences, standardised mean differences and odds ratios; they report that inverse-variance weighted estimators have unacceptable bias for SMD in some regimes.
- Cochran's Q and I^2: classical, UNVERIFIED on this page.
- GAP: no arXiv paper found giving an unbiased or cross-fitted (split-sample) estimator of between-client variance under minibatch noise with its variance formula. Searches with "cross-fitting" and "sampling error" returned only simulation studies. This is the main gap for the round-0 gate.

### d8. Round-0 heterogeneity test from initial client gradients
- arXiv:2602.21399 (search snippet only, UNVERIFIED, not fetched): a multi-edge FL paper estimating heterogeneity constants zeta_1, zeta_2 once before training, from client gradients at a sampled initial model. Matches the "round-0" idea but the snippet did not mention switching aggregation.
- Layer-wise divergence (FedLAMA, b6) and gradient dissimilarity (FedImpro, snippet only) are related.
- No paper was found that switches FedNova/FedAvg at round 0 based on such an estimate. Gap confirmed by one search; a second, more specific search is advisable.

---

## (e) LoRA-specific and partial-depth / partial-model training

### e1. FedRA: A Random Allocation Strategy for Federated Tuning to Unleash the Power of Heterogeneous Clients
- Authors: Shangchao Su, Bin Li, Xiangyang Xue. arXiv:2311.11227 (Nov 2023; v2 Mar 2024). Venue: arXiv preprint.
- URL: https://arxiv.org/abs/2311.11227 ; HTML https://arxiv.org/html/2311.11227
- Verified by fetch: yes (HTML tables).
- Method (verified): each round, a binary allocation matrix M in {0,1}^{N x L}; client i gets L_i layers; each layer is picked with probability L_i/L; server dispatches the pre-trained layers plus the adapters; aggregation is data-size weighted over clients holding layer j: r_j = sum_{i: M_ij=1} r_j^i |D_i| / sum_i M_ij |D_i|; if no client holds a layer, reuse the previous r_j or constrain the matrix to cover all layers (Table 5: similar).
- Numbers (verified, Table 1, feature-skew, Dirichlet 0.5): DomainNet ViT: AllLarge 77.17, InclusiveFL 55.97, DepthFL 55.00, FedRA 63.90; DomainNet MLP-Mixer: 67.57 / 43.85 / 45.53 / 53.37; NICO++ ViT: 91.39 / 80.64 / 79.79 / 86.48; NICO++ MLP-Mixer: 84.19 / 69.38 / 72.28 / 77.57.
- Table 3 (all client models with 4, 6 or 10 layers, NICO++ averages): ViT with 4 layers FedRA 13.54 vs InclusiveFL 8.00; ViT with 10 layers 90.53 vs 77.89.
- Heterogeneity statement (verified): depth-based methods leave high layers trained only by resource-rich clients ("feature imbalance").
- IID result: none in the content read. The experiments are feature-skew and feature&label-skew only.
- Applies to federated LoRA with 5 clients and ~100x compute spread? (high) because it addresses the same weak-device problem (random layer coverage for constrained clients) and its per-layer aggregation is the COVER mechanism in another form; the IID cost of random allocation is NOT measured in the parts read, which is exactly the cost the gate has to guard against.

### e2. Improving LoRA in Privacy-preserving Federated Learning (FFA-LoRA)
- Authors: Youbang Sun, Zitao Li, Yaliang Li, Bolin Ding. ICLR 2024. arXiv:2403.12313 (Mar 2024).
- URL: https://arxiv.org/abs/2403.12313
- Verified by fetch: yes (abstract).
- Method: freeze the randomly initialised A, train only zero-initialised B; halves communication; attributes LoRA's federated instability to "the discordance between jointly optimizing the two low-rank matrices by local clients and separately aggregating them". The ideal-versus-aggregated mismatch analysis was not seen in the abstract.
- Applies to federated LoRA with 5 clients and ~100x compute spread? (high) because it is a LoRA aggregation mismatch result; with COVER's per-layer normalisation, the A/B discordance is a direct threat that the gate's baseline must account for.

### e3. Heterogeneous LoRA for Federated Fine-tuning of On-Device Foundation Models (HetLoRA)
- Authors: Yae Jee Cho, Luyang Liu, Zheng Xu, Aldi Fahrezi, Gauri Joshi. arXiv:2401.06432 (Jan 2024).
- URL: https://arxiv.org/abs/2401.06432
- Verified by fetch: yes (abstract).
- Method: per-client ranks; rank self-pruning; sparsity-weighted aggregation. No numbers on weak clients vs full rank seen.
- Applies to federated LoRA with 5 clients and ~100x compute spread? (med) because it is rank heterogeneity, not depth; the rank-vs-depth trade-off on weak devices is not addressed.

### e4. Federated Fine-tuning of LLMs under Heterogeneous Tasks and Client Resources (FlexLoRA)
- Authors: Jiamu Bai, Daoyuan Chen, Bingchen Qian, Liuyi Yao, Yaliang Li. arXiv:2402.11505 (Feb 2024; v2 May 2024).
- URL: https://arxiv.org/abs/2402.11505
- Verified by fetch: yes (abstract).
- Method: aggregate full-size LoRA by synthesis, then SVD-redistribute to each client's rank; avoids the "bucket effect".
- Claims: improves over SOTA "across various heterogeneous distributions"; no IID comparison and no cost-of-smaller-rank numbers in the content read.
- Applies to federated LoRA with 5 clients and ~100x compute spread? (med) because the SVD redistribution is a possible aggregator for weak clients; the IID cost is not measured.

### e5. FLoRA: Federated Fine-Tuning Large Language Models with Heterogeneous Low-Rank Adaptations
- Authors: Ziyao Wang, Zheyu Shen, Yexiao He, Guoheng Sun, Hongyi Wang, Lingjuan Lyu, Ang Li. arXiv:2409.05976 (Sept 2024).
- URL: https://arxiv.org/abs/2409.05976
- Verified by fetch: yes (abstract).
- Method: stacking-based aggregation of heterogeneous-rank LoRA modules, which the authors call noise-free (contrasted with averaging the product). Claims surpassing SOTA in homogeneous and heterogeneous settings; no numbers in the abstract.
- NOTE: the brief's arXiv:2402.14353 is a 5G security paper and is REJECTED as a FLoRA citation.
- Applies to federated LoRA with 5 clients and ~100x compute spread? (med) because stacking avoids the product-averaging mismatch that the gate would otherwise have to correct.

### e6. DepthFL: Depthwise Federated Learning for Heterogeneous Clients
- Authors: Minjae Kim, Sangyoon Yu, Suhyun Kim, Soo-Mook Moon. ICLR 2023. NO arXiv id found. Source: OpenReview pf8RIZTMU58 and search snippet (UNVERIFIED). arXiv:2303.17160 is a solar-physics paper and is REJECTED. arXiv:2303.04887 (Zhang et al., memory-adaptive depth-wise heterogeneous FL) is a different paper, not fetched.
- Method (snippet, UNVERIFIED): depth-scaled local models by removing deepest layers; mutual self-distillation among classifiers at different depths; depth-scaled models built a better global model than width-scaled ones in their experiments.
- Applies to federated LoRA with 5 clients and ~100x compute spread? (med) because depth dropout is exactly the top-only regime COVER replaces; the accuracy cost under IID is UNVERIFIED.

### e7. HeteroFL: Computation and Communication Efficient Federated Learning for Heterogeneous Clients
- Authors: Enmao Diao, Jie Ding, Vahid Tarokh. ICLR 2021. arXiv:2010.01264 (Oct 2020).
- URL: https://arxiv.org/abs/2010.01264
- Verified by fetch: yes (abstract).
- Method: width-reduced (not necessarily; the page does not say) sub-models per client capability; one global model.
- Cost of smaller models or IID vs non-IID: not stated on the page.
- Applies to federated LoRA with 5 clients and ~100x compute spread? (med) because the same compute-proportional allocation idea; no IID cost evidence.

### e8. FjORD: Fair and Accurate Federated Learning under heterogeneous targets with Ordered Dropout
- Authors: Samuel Horvath, Stefanos Laskaridis, Mario Almeida, Ilias Leontiadis, Stylianos I. Venieris, Nicholas D. Lane. NeurIPS 2021. arXiv:2102.13451.
- URL: https://arxiv.org/abs/2102.13451
- Verified by fetch: yes (abstract).
- Method: ordered dropout (nested sub-models) with self-distillation; the page reports gains over baselines and no accuracy loss figures.
- Applies to federated LoRA with 5 clients and ~100x compute spread? (med) because nested depth/width dropout is an alternative to COVER's full-depth steps; the cost of partial training under IID is not reported in the abstract.

### e9. Woodworth et al.: Is Local SGD Better than Minibatch SGD?
- Authors: Blake Woodworth, Kumar Kshitij Patel, Sebastian U. Stich, Zhen Dai, Brian Bullins, H. Brendan McMahan, Ohad Shamir, Nathan Srebro. arXiv:2002.07839 (Feb 2020; v2 July 2020).
- URL: https://arxiv.org/abs/2002.07839
- Verified by fetch: yes (abstract).
- Content: for quadratic objectives local SGD strictly dominates minibatch SGD; for general convex objectives local SGD does not dominate, a lower bound on local SGD performance is given; "all existing error guarantees in the convex setting are dominated by a simple baseline, minibatch SGD."
- Applies to federated LoRA with 5 clients and ~100x compute spread? (med) because it is the homogeneous-data comparison of "many cheap steps vs fewer full steps" that decides the IID cost of COVER-style compute reallocation; the abstract does not state the IID case directly.

---

## (f) Lower bounds and impossibility results

### f1. Conservative bandits lower bound (Wu et al. 2016) — see a4, Theorem 9 (verified).
A lower bound of order max{ K/((16e+8) alpha mu_0), sqrt(Kn)/sqrt(16e+8) } for any algorithm meeting the conservative constraint, under the stated range condition. This is the closest verified statement to a "no free lunch" price for a conservative fallback.

### f2. Local SGD vs minibatch SGD (Woodworth et al. 2020) — see e9 (verified). Local SGD does not dominate minibatch SGD for general convex objectives (lower bound).

### f3. Model selection rate barrier (background only)
- arXiv:2006.05491 (search snippet only, UNVERIFIED): model selection in bandits; the snippet cites a sqrt(T) model-selection lower bound and says a fast-rate base algorithm cannot in general keep its rate under selection.
- arXiv:2006.11170 (search snippet only, UNVERIFIED): Yang (2005) showed that a consistent selection followed by estimation cannot in some settings reach the minimax rate.
- A minimax regret lower bound for choosing between two named rules (FedNova vs FedAvg) with no knowledge of which is better was NOT found on arXiv. This gap should be stated as such in the paper.

### f4. Pretest minimax regret
- Classical pretest/Stein results (section d6) give bounded but non-zero maximum risk excess for the hard pretest; the precise constants were not verified.

---

## Most useful for a round-0 heterogeneity gate

1. FedExP dispersion ratio (arXiv:2301.09604, Eq. 9, verified). eta_g = max{1, sum_i ||Delta_i||^2 / (2M(||Delta_bar||^2 + epsilon))}. Identical updates give 1/2, so the max returns 1 (FedAvg). This is the closest verified statistic to a gate that equals the baseline when updates agree. Caveat: M = 5 makes it noisy; epsilon must be chosen and the statistic needs a cross-fitted or random-split estimate.
2. Gradient diversity (arXiv:1706.05699, Def. 4, verified). Delta_S(w) = sum_i ||grad f_i(w)||^2 / ||sum_i grad f_i(w)||^2 and B_S = n Delta_S. Theorem 3: if B <= delta B_S + 1 along the trajectory, mini-batch SGD matches serial SGD up to (1 + delta/2). Usable as a round-0 statistic from the 5 client gradients; the estimator's variance is not characterised in the source.
3. FedNova FedAvg-reduction and heterogeneity inequality (arXiv:2007.07481, Eq. 12 and Assumption 3, verified). d_i = G_i a_i / ||a_i||_1 ; with SGD ||a_i||_1 = tau_i; FedNova = FedAvg when tau_i equal. Dissimilarity: sum_i w_i ||grad F_i(x)||^2 <= beta^2 ||sum_i w_i grad F_i(x)||^2 + kappa^2. A gate can test beta^2 near 1 and kappa^2 near 0 at round 0, which is the IID-like regime in which FedNova = FedAvg.
4. FedOpt's IID statement (arXiv:2003.00295, verified). Global variance sigma_g = 0 is the i.i.d. case; FedAvg = SGD server with eta = 1 and momentum 0. This gives a second IID-reduction condition that a round-0 gate can test, using the (1/m) sum_i ||grad [F_i]_j - grad f_j||^2 statistic per layer j.
5. Conservative bandit constraint and lower bound (arXiv:1602.04282, verified). Constraint sum_{s<=t} mu_{I_s} >= (1-alpha) mu_0 t for all t; additive regret penalty O(KL/(alpha mu_0)); lower bound with B = max{K/((16e+8) alpha mu_0), sqrt(Kn)/sqrt(16e+8)}. This is the right template for a "never below (1-alpha) of the baseline" guarantee and for the price of conservatism.
6. Hard-switch vs shrinkage with a risk bound (classical literature, UNVERIFIED on arXiv). Pretest estimators have bounded, non-zero maximum regret; positive-part shrinkage dominates the plain estimator. Use this shape: w = max(0, 1 - c/T) with T a round-0 test statistic, giving the baseline exactly when T is below c. Exact constants must be derived and Lean-checked before use.
7. Woodworth et al. (arXiv:2002.07839, verified). Local SGD dominates minibatch for quadratics but not for general convex objectives; relevant to the IID cost of COVER's many-step weak-device updates.

---

## Flat source table

| # | citation | arXiv/DOI | URL | topic | verified by fetch? | applicability h/m/l |
|---|---|---|---|---|---|---|
| 1 | Wang, Liu, Liang, Joshi, Poor. Tackling the Objective Inconsistency Problem (FedNova). NeurIPS 2020 | arXiv:2007.07481 | https://arxiv.org/abs/2007.07481 , https://arxiv.org/html/2007.07481 | (c) normalised averaging, (b) dissimilarity | yes | h |
| 2 | Reddi et al. Adaptive Federated Optimization. ICLR 2021 | arXiv:2003.00295 | https://arxiv.org/abs/2003.00295 , https://arxiv.org/html/2003.00295 | (c) FedOpt, sigma_g | yes | m |
| 3 | Karimireddy et al. SCAFFOLD. ICML 2020 (venue UNVERIFIED) | arXiv:1910.06378 | https://arxiv.org/abs/1910.06378 | (b) drift, (c) | yes | m |
| 4 | Wang et al. A Field Guide to Federated Optimization | arXiv:2107.06917 | https://arxiv.org/abs/2107.06917 | (b) guide | yes (abstract) | m |
| 5 | Su, Li, Xue. FedRA | arXiv:2311.11227 | https://arxiv.org/abs/2311.11227 | (e) partial layers | yes | h |
| 6 | Sun et al. Improving LoRA in Privacy-preserving FL (FFA-LoRA). ICLR 2024 | arXiv:2403.12313 | https://arxiv.org/abs/2403.12313 | (e) LoRA aggregation | yes (abstract) | h |
| 7 | Yin et al. Gradient Diversity. (AISTATS 2018, UNVERIFIED) | arXiv:1706.05699 | https://arxiv.org/abs/1706.05699 , https://arxiv.org/html/1706.05699v3 | (b) statistic | yes (HTML v3) | h |
| 8 | Jhunjhunwala, Wang, Joshi. FedExP. ICLR 2023 | arXiv:2301.09604 | https://arxiv.org/abs/2301.09604 , https://arxiv.org/html/2301.09604 | (b) dispersion, (a) | yes (HTML) | h |
| 9 | Wu, Shariff, Lattimore, Szepesvari. Conservative Bandits. ICML 2016 | arXiv:1602.04282 | https://arxiv.org/abs/1602.04282 , https://arxiv.org/html/1602.04282 | (a) conservative, (f) lower bound | yes (HTML) | m |
| 10 | Deng, Kamani, Mahdavi. Adaptive Personalized FL (APFL) | arXiv:2003.13461 | https://arxiv.org/abs/2003.13461 | (a) mixing | yes (abstract) | m |
| 11 | Li, Hu, Beirami, Smith. Ditto. ICML 2021 | arXiv:2012.04221 | https://arxiv.org/abs/2012.04221 | (a) personalisation interpolation | yes (abstract) | m |
| 12 | Horvath et al. FedShuffle. TMLR 2022 | arXiv:2204.13169 | https://arxiv.org/abs/2204.13169 | (c) local steps | yes (abstract) | m |
| 13 | Diao, Ding, Tarokh. HeteroFL. ICLR 2021 | arXiv:2010.01264 | https://arxiv.org/abs/2010.01264 | (e) width heterogeneity | yes (abstract) | m |
| 14 | Horvath et al. FjORD. NeurIPS 2021 | arXiv:2102.13451 | https://arxiv.org/abs/2102.13451 | (e) ordered dropout | yes (abstract) | m |
| 15 | Cho et al. HetLoRA | arXiv:2401.06432 | https://arxiv.org/abs/2401.06432 | (e) rank heterogeneity | yes (abstract) | m |
| 16 | Bai et al. FlexLoRA | arXiv:2402.11505 | https://arxiv.org/abs/2402.11505 | (e) rank heterogeneity | yes (abstract) | m |
| 17 | Wang et al. FLoRA (stacking) | arXiv:2409.05976 | https://arxiv.org/abs/2409.05976 | (e) LoRA aggregation | yes (abstract) | m |
| 18 | Ramdas, Grunwald, Vovk, Shafer. Game-theoretic statistics and safe anytime-valid inference | arXiv:2210.01948 | https://arxiv.org/abs/2210.01948 | (d) e-values | yes (no definitions seen) | m |
| 19 | Wang, Ramdas. False discovery rate control with e-values | arXiv:2009.02824 | https://arxiv.org/abs/2009.02824 | (d) e-values | yes (abstract) | l |
| 20 | Laroche, Trichelair, Tachet des Combes. SPIBB. ICML 2019 | arXiv:1712.06924 | https://arxiv.org/abs/1712.06924 | (a) safe improvement | yes (abstract) | l |
| 21 | Srinath, Venkataramanan. Cluster-Seeking James-Stein Estimators. IEEE TIT 2018 | arXiv:1602.00542 | https://arxiv.org/abs/1602.00542 | (d) James-Stein | yes (abstract) | m |
| 22 | Lyu, Hanzely, Kolar. Personalized FL with Multiple Known Clusters | arXiv:2204.13619 | https://arxiv.org/abs/2204.13619 | (a) clusters (JS claim NOT found) | yes (abstract) | l |
| 23 | Gupta, Jangid, Sethi. FedStein. FL@FM-NeurIPS 2024 | arXiv:2410.03499 | https://arxiv.org/abs/2410.03499 | (d) James-Stein in FL | yes (abstract) | l |
| 24 | Li et al. FedProx. MLSys 2020 | arXiv:1812.06127 | https://arxiv.org/abs/1812.06127 | (b) heterogeneity | yes (abstract) | m |
| 25 | Woodworth et al. Is Local SGD Better than Minibatch SGD? | arXiv:2002.07839 | https://arxiv.org/abs/2002.07839 | (f) lower bound, (e) IID cost | yes (abstract) | m |
| 26 | Lee, Zhang, He, Avestimehr. FedLAMA | arXiv:2110.10302 | https://arxiv.org/abs/2110.10302 | (b) layer-wise divergence | yes (abstract) | m |
| 27 | Kim, Yu, Kim, Moon. DepthFL. ICLR 2023 | no arXiv id found; OpenReview pf8RIZTMU58 | https://openreview.net/forum?id=pf8RIZTMU58 | (e) depth dropout | no (search snippet) | m |
| 28 | Hansen. Minimax shrinkage efficiency bounds (working paper) | none | https://users.ssc.wisc.edu/~bhansen/papers/et_15b.pdf | (d) minimax shrinkage regret | no (snippet) | m |
| 29 | Judge and Bock. Statistical Implications of Pre-Test and Stein-Rule Estimators (1978, book) | none | none | (d) pretest | no (recalled) | m |
| 30 | Shao and Strawderman. Annals of Statistics 1994 (positive-part dominance) | DOI not verified | none | (d) shrinkage | no (snippet) | l |
| 31 | DerSimonian and Laird. Meta-analysis in clinical trials. Controlled Clinical Trials 1986 | none | none | (b) tau^2 | no (recalled) | m |
| 32 | Bakbergenuly, Hoaglin, Kulinskaya. Simulation studies of tau^2 estimators | arXiv:1904.01948, 1903.01362, 2010.11009 | https://arxiv.org/abs/1904.01948 | (b) tau^2 bias | no (snippet) | l |
| 33 | Simao, Laroche, Tachet des Combes. Safe policy improvement with unknown baseline. AAMAS 2020 | arXiv:1909.05236 | https://arxiv.org/abs/1909.05236 | (a) SPI | no (snippet) | l |
| 34 | Thomas, Theocharous, Ghavamzadeh. High-confidence off-policy evaluation. AAAI 2015 | none | none | (a) high-confidence improvement | no (recalled) | l |
| 35 | Yang. Can the strengths of AIC and BIC be shared? (2005) | none | none | (f) selection vs minimax | no (cited in snippet 2006.11170) | l |
| 36 | Anyszka et al. follow-up on adaptive extrapolation and gradient diversity (search snippet; authors/title not checked) | arXiv:2410.15368 | https://arxiv.org/abs/2410.15368 | (b) FedExP follow-up | no (snippet) | m |
| 37 | Zhang et al. Memory-adaptive depth-wise heterogeneous FL | arXiv:2303.04887 | https://arxiv.org/abs/2303.04887 | (e) depth | no (snippet) | l |

Count: 37 rows. Verified by fetch: 26 (rows 1-26). Rows 27-37 are UNVERIFIED (snippet or recalled).

### Rejected IDs (returned as wrong papers by fetch; do not cite)
- arXiv:2303.17160 (returned a solar-physics paper; the brief's DepthFL reference is wrong).
- arXiv:2402.14353 (returned a 5G security paper; the brief's FLoRA reference is wrong).
- arXiv:1611.08284 (returned a multilinear inequalities paper; the brief's conservative-exploration reference is wrong).
- arXiv:2212.? (placeholder, malformed, not a source).
- Sendros et al., arXiv:2611.16065: not checked here; the brief says it does not exist and it was not used.

### Gaps (for the paper's related-work section)
- No verified unbiased or cross-fitted estimator of between-client variance under minibatch noise with a variance formula (section d7). Needs a derivation, which must be [derived, Lean pending].
- No paper found that tests round-0 gradients to switch FedNova/FedAvg (section d8).
- No minimax lower bound for choosing between two aggregation rules without knowing which is better (section f3).
- Giles pretest paper and Kazerouni conservative exploration could not be located by ID; locate by title.
- The IID cost of depth-dropout / partial-depth training for LoRA is not measured in any verified source (section e); the FedRA IID experiment was absent from the parts read.
