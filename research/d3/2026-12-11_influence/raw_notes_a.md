# Raw notes: bounding one client's influence on a federated aggregate
Date: 2026-12-11. Sources: WebSearch snippets plus two WebFetch reads (ar5iv 1710.06963; arxiv abs 1710.06963 failed to give body). Items marked UNVERIFIED were not read in full text.

## 1. McMahan et al. 2018, "Learning Differentially Private Recurrent Language Models"
- arXiv 1710.06963 (ICLR 2018). URL: https://arxiv.org/abs/1710.06963 , body: https://ar5iv.labs.arxiv.org/html/1710.06963
- Mechanism (read from ar5iv): flat per-user clipping, pi(D, S) = D * min(1, S/||D||). Per-layer variant: S_j = S/sqrt(m).
- Averaging: Delta^{t+1} = sum_k w_k Delta'_k / (qW), i.e. divided by the EXPECTED total weight qW, not by the realised sample. Called unbiased.
- Noise: per-coordinate N(0, sigma^2 I) on the average, sigma = z S / (qW).
- Sampling: Poisson (each user independently with prob q), not fixed-size.
- Sensitivity implied: one user changes the sum by at most S * w_k (weight-scaled), so with weights w_k <= W_max the per-user sensitivity of the weighted sum is S * w_max; the paper's normalisation by qW is what makes the noise scale z S/(qW).
- Guarantee: user-level DP via moments accountant. Headline: negligible accuracy cost for LSTM LM.
- Assumption: per-user update norm clipped to S; weights non-negative.
- Numbers: not extracted in this pass (UNVERIFIED for any specific epsilon table).

## 2. Andrew, Thakkar, McMahan, Ramaswamy 2021, "Differentially Private Learning with Adaptive Clipping"
- arXiv 1905.03871 (NeurIPS 2021). URL: https://arxiv.org/abs/1905.03871 , ar5iv: https://ar5iv.labs.arxiv.org/html/1905.03871
- Mechanism: clip to an estimated quantile (median) of update norms; the quantile is tracked online with a DP estimate (noisy bit counts, UNVERIFIED exact update rule).
- Guarantee: no clip hyperparameter; sometimes beats best fixed clip in hindsight (per abstract).
- Number reported: not extracted (UNVERIFIED).

## 3. Karimireddy, He, Jaggi 2021, "Learning from History for Byzantine Robust Optimization"
- arXiv 2012.10333 (ICML 2021, PMLR 139). URL: https://arxiv.org/abs/2012.10333 , https://proceedings.mlr.press/v139/karimireddy21a.html
- Mechanism: centered clipping, iterative clip of worker vectors around a reference (previous aggregate / momentum): v <- v + mean_i clip(x_i - v, tau). Clip radius tau is the knob.
- Guarantee: influence of any single worker per iteration is bounded by tau/n-type terms (UNVERIFIED exact constant); time-coupled attacks are handled by aggregating momentum, not raw gradients.
- Assumption: per-iteration bounded-variance; history/momentum used. v3 corrects proof errors per snippet.
- Clipping relative to a reference: this is the reference-centred variant; the reference is the previous iterate.

## 4. Blanchard, El Mhamdi, Guerraoui, Stainer 2017, "Machine Learning with Adversaries: Byzantine Tolerant Gradient Descent" (Krum)
- NeurIPS 2017 (NIPS 30). PDF: https://papers.nips.cc/paper/2017/hash/f4b9ec30ad9f68f89b29639786cb62ef-Abstract.html ; arXiv preprint 1703.02757 (earlier title "Byzantine-Tolerant Machine Learning").
- Mechanism: select the vector with smallest sum of squared distances to its n - f - 2 nearest neighbours.
- Guarantee: (alpha, f)-Byzantine resilience; plain averaging cannot tolerate one Byzantine worker (per paper).
- Cost: O(n^2 (d + log n)) per snippet. Slower than averaging with no attackers.
- Influence: a single worker's output is never chosen unless it is among the neighbourhood-consistent set; no explicit leave-one-out bound on the aggregate.

## 5. Yin, Chen, Ramchandran, Bartlett 2018, "Byzantine-Robust Distributed Learning: Towards Optimal Statistical Rates"
- arXiv 1803.01498 (ICML 2018). URL: https://arxiv.org/abs/1803.01498 (v2 Feb 2021).
- Mechanism: coordinate-wise median; coordinate-wise trimmed mean (trim beta per side).
- Rates (from snippet, not checked against the theorem): median GD ~ O(alpha/sqrt(n) + 1/sqrt(nm) + 1/n); trimmed-mean GD ~ O(alpha/sqrt(n) + 1/sqrt(nm)); alpha = Byzantine fraction, n samples per worker, m workers. Order-optimal for strongly convex loss (trimmed mean).
- Assumption: bounded/sub-exponential gradient coordinates; alpha below a threshold.
- No leave-one-out sensitivity statement; robustness is a statistical-error statement.

## 6. Pillutla, Kakade, Harchaoui 2019/2022, "Robust Aggregation for Federated Learning" (RFA)
- arXiv 1912.13445 (IEEE TSP 70, 2022). URL: https://arxiv.org/abs/1912.13445 , ar5iv https://ar5iv.labs.arxiv.org/html/1912.13445
- Mechanism: geometric median of client updates, z = argmin_z sum_k alpha_k ||z - w_k||, computed by smoothed Weiszfeld; alpha_k are the client weights, so the GM is a weighted robust mean.
- Guarantee: robust to corruption on up to half the devices with bounded heterogeneity (per snippet). Breakdown point 1/2 for the GM.
- Cost: 1-3x communication (per snippet, check v2).
- Relevance: influence of one client is bounded by its distance pull; GM has bounded influence function (not verified formula here).

## 7. Allouah, Farhadkhani, Guerraoui, Gupta, Pinot, Stephan 2023, "Fixing by Mixing: A Recipe for Optimal Byzantine ML under Heterogeneity"
- arXiv 2302.01772 (AISTATS 2023, PMLR 206). URL: https://arxiv.org/abs/2302.01772 , https://proceedings.mlr.press/v206/allouah23a.html
- Mechanism: nearest-neighbour mixing (NNM): replace each input by the average of its n - f nearest neighbours (including itself), then apply a standard robust rule (GM, CWMed, Krum).
- Guarantee: (f, kappa)-robustness. NNM + robust rule gives kappa = O(f/n) (optimal), while GM, CWMed, Krum alone have kappa = Theta(1) per snippet. Holds for f < n/2.
- Relevance: directly bounds the influence of the f worst clients on the aggregate through kappa; the "(f,kappa)" label is the paper's term.

## 8. Farhadkhani, Guerraoui, Gupta, Pinot, Stephan 2022, "Byzantine Machine Learning Made Easy by Resilient Averaging of Momentums" (RESAM)
- arXiv 2205.12173 (ICML 2022, PMLR 162). URL: https://arxiv.org/abs/2205.12173 , https://proceedings.mlr.press/v162/farhadkhani22a.html
- Mechanism: resilient averaging at the server + worker momentum. Resilience coefficient is named lambda in the search snippet (the snippet gave "(f, lambda)-resilient averaging"); the earlier "(f,kappa)" name was a mix-up in my query, not a claim of the paper. Confirm the exact symbol in the full text before citing.
- Guarantee: convergence of distributed SGD under RESAM (general theorem; constants UNVERIFIED).

## 9. Mohri, Sivek, Suresh 2019, "Agnostic Federated Learning"
- arXiv 1902.00146 (ICML 2019 oral). URL: https://arxiv.org/abs/1902.00146
- Mechanism: minimax over mixtures of client distributions; client weights are chosen adversarially (per-client weight is a mixture coordinate).
- Guarantee: data-dependent Rademacher bounds for the mixture objective; fairness = no client's loss far from the worst mixture.
- Relevance: a weight-capping / mixture-simplex view; not a sensitivity bound.
- Follow-up: Ro et al. 2021, arXiv 2104.02748 (AgnosticFedAvg), per snippet.

## 10. q-FFL (Li et al. 2019, arXiv 1905.10497) and weight caps
- q-FFL: NOT verified. Search did not return it. UNVERIFIED.
- Weight caps / user-level DP with bounded contribution: NOT searched in this pass. Gap.

## Gaps and next steps
- Read 1710.06963 Algorithm 1 directly if exact sensitivity constant matters (done only via ar5iv summary, which is a model summary, not a quote).
- Read Karimireddy 2012.10333 Sec. 3 for the exact centred-clip bound.
- Search for q-FFL 1905.10497 and "user-level DP bounded contribution weight cap" separately.
- Numbers: no verified numeric results extracted beyond the Yin rate exponents and Allouah kappa orders from snippets.
