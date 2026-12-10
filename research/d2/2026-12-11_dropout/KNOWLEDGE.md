# KNOWLEDGE: FL dropout, staleness, normalised aggregation (compiled 2026-12-11)

Sources: raw_notes_a.md (agent a) and raw_notes_b.md (agent b). Snippet or abstract level only. [unverified] = not checked on the page.

## 1. Mechanism families

### Memory reuse (absent client's last report stands in)
- MIFA, arXiv 2106.04159 (NeurIPS 2021): server keeps each device's latest update; absent devices contribute the stored one. Formula not seen [unverified]. Guarantee: minimax-optimal rates, non-i.i.d., strongly convex and non-convex smooth [assumptions unverified]. Memory is one update per device.
- FedVARP, arXiv 2207.14130 (UAI 2022): SAGA-style server correction reusing each client's latest update; no client compute. ClusterFedVARP trades memory for accuracy [numbers unverified].
- LatestGrad (arXiv 2002.07399, 2020; "FedLaAvg" name not confirmed): averages latest gradient of every client; picks longest-absent available clients. Rate O(E^{1/2}/(N^{1/4} T^{1/2})) [assumptions unverified].

### Importance reweighting by participation
- FedAU, arXiv 2306.03401 (ICLR 2024): per-client weight estimated online from own participation history. Converges to optimum, linear speedup (abstract). Estimator biased for finite cutoff, bias grows as cutoff shrinks (snippet). Needs per-client history.
- CA-Fed, arXiv 2301.04632 (INFOCOM 2023): Markov-correlated availability; reweights and drops poorly available, highly correlated clients. First convergence analysis for this setting (claim) [assumptions unverified].
- Fraboni et al., arXiv 2107.12211: general sampling theory, convergence bounds via sampling variance [details unverified]. Clustered sampling, arXiv 2105.05883: same guarantees as MD sampling, lower variance (snippet).
- F3AST (Ribero et al. 2022), par.nsf.gov/10402227: unbiased availability-aware selection [unverified].
- Agnostic FedAvg, arXiv 2507.10325 (2025): FedAvg under random variable-size availability, unknown probabilities [unverified].

### Staleness discount / correction (asynchronous)
- FedAsync, arXiv 1903.03934: mixing weight alpha * (t - tau + 1)^(-a); a = 0.5 in experiments [secondary source]. Convergence for a restricted non-convex class [unverified].
- FedBuff, arXiv 2106.06639 (AISTATS 2022): buffer of K updates before applying. Up to 3.3x vs sync, 2.5x vs async (claim). Staleness rule not seen [unverified].
- DC-ASGD, arXiv 1609.08326 (ICML 2017): Taylor delay correction with cheap Hessian approximation [formula unverified]. Same-order convergence as sequential SGD if delay bounded (claim). Server stores each worker's last-sent parameters.

### Normalised aggregation (few-step clients)
- FedNova, arXiv 2007.07481 (NeurIPS 2020): normalise each update by its step count tau_i; rescale by tau_eff = sum p_i tau_i. Removes objective inconsistency (claim) [exact formula and assumptions unverified].
- HEW-Local SGD, arXiv 2604.24463 (2026 preprint): server weights from endpoint mean-variance bounds [unreviewed].
- Woodworth et al., arXiv 1909.04746: tight local-SGD analysis as function of H [snippet only].

### Adaptive server step
- FedExP, arXiv 2301.09604 (ICLR 2023): extrapolated server step, POCS-inspired [update-spread rule unverified]. Dependence on number of participants not confirmed.

### Secure aggregation constraints
- Bonawitz et al. 2017 (CCS): pairwise masks plus secret-shared seeds; server recovers masks of dropped users; server learns only sum of survivors. Overhead 1.73x to 1.98x (snippet).
- LightSecAgg, arXiv 2109.14236 (MLSys 2022): one-shot aggregate-mask recovery via coded shares [threshold unverified].
- SecAgg+ (Bell et al.): sparse graph, O(N log N) recovery; probabilistic privacy [original not retrieved].
- Zhao and Sun, arXiv 2101.07750: information-theoretic, minimum responding-user count U is a parameter.

### LoRA heterogeneous rank (churn not addressed)
- HetLoRA, arXiv 2401.06432: self-pruned ranks, sparsity-weighted zero-padded averaging. Aggregation bias noted in arXiv 2602.13486 [unverified].
- FLoRA, arXiv 2409.05976: stacking-based aggregation [guarantee unverified].
- FlexLoRA, arXiv 2402.11505: average BA products, SVD re-truncate [authors from memory].

## 2. SecAgg-compatible quantities
- Sum of reporting updates (over survivors).
- Survivor count U (implicitly revealed; treat as visible aggregate [inference]).
- Sum of aggregation weights of survivors (a scalar aggregate [inference]).
- Not available under SecAgg: per-client identity, per-client norms, per-client participation history (FedAU's input) [inference].

## 3. Gaps no paper covers (from the searches)
- Variance amplification when a short report is rescaled to tau_eff. Only FedNova's normalisation is close; no analysis of the crashed-report case found.
- Step damping by reported weight mass or noise. Only Safe-FedLLM (arXiv 2601.07177) gates on a client statistic (security factor), not weight mass. No source found.
- Churn in LoRA FL: rank-heterogeneous methods do not address clients leaving for good.
- Survivor-count leakage under SecAgg: no paper found in one search.

## 4. Implications for a server that rescales reports to tau_eff and must stay stable with few short reports
1. Under SecAgg, stability rules may depend only on (sum of reports, U, sum of weights). Per-client norms are not available.
2. FedNova's tau_i normalisation is the direct precedent for rescaling; short reports are the case its variance term speaks to. Read its variance bound before relying on it [unverified].
3. Memory reuse (MIFA, FedVARP) substitutes the last full-length report for an absent client. This is one option for crashed reports, but it is not SecAgg-compatible as stored per client.
4. A weight-mass or U-based damping rule has no source. Any such rule is new and must be marked [derived, Lean pending] under agent.md until checked.
5. Asynchronous discounts (FedAsync polynomial, DC-ASGD correction) are the closest analogues for late, short reports; they use per-client staleness, so need checking for SecAgg compatibility.
