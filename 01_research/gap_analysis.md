# Gap analysis: what the literature does not do (and what CHORUS does)

Searches run on 2026-10-21 (standard + extended web search). "No hit" means none of the searches
returned such work; it is not proof that none exists. Re-check before claiming novelty in a write-up.

| Question searched | Closest prior work found | Gap |
|---|---|---|
| RE / DerSimonian–Laird weighting for FL aggregation | DWFed (heterogeneity-index weights), Zhao et al. COLT'23 (theory) | **No online RE weighting of client updates with τ² estimated per round** |
| James–Stein / empirical-Bayes aggregation of a *global* model | Multi-Task Averaging (not FL), Donahue–Kleinberg (one-shot mean estimation, personalised) | **No EB aggregation rule for iterative global-model training** |
| Inverse-variance aggregation | FIVA (precision × sample share), FedPA (product of posteriors) | Both fixed-effects ⇒ amplify dominance; no τ² cap |
| Kalman filtering at the server | FedEve (scalar gain on the average) | **No per-client state, no heteroscedastic noise from compute, no staleness model** |
| Bound on a data-rich client's influence | — (search "influence bound / aggregation weight cap") | **No formal ceiling as a function of data size** |
| Dropout mid-round with partial-work salvage for LoRA | FedProx (partial work, not LoRA), MIFA/FedVARP (memory) | **No unified treatment with work normalisation + memory + staleness variance** |
| FedNova-style work normalisation for federated LoRA | FedNova (not LoRA) | Not applied to LoRA in anything we found |
| Hybrid ZO + FO clients with exact LoRA aggregation | HERON-SFL (split FL), ZorBA (ZO only) | Open; CHORUS covers it by treating ZO updates as high-variance measurements |

## Synthesis: the missing piece
Federated-LoRA papers fix the **geometry** of aggregation (exactness, ranks). Federated-optimisation
papers fix **one bias at a time** (steps: FedNova; availability: FedAU/MIFA; partial work: FedProx).
Fairness papers change the **objective**. Nothing treats the server's job as **estimation**: each round,
estimate the descent direction of an explicitly chosen objective F_π from measurements that are noisy
(few steps, small batch, ZO), partial (crashed mid-round, some layers only), stale (absent) and
heterogeneous (non-IID), with the influence of any single client provably bounded.

## CHORUS in one paragraph
Use an exactly-linear LoRA core so that aggregation is a linear estimation problem. Each device
reports a work-normalised update with a variance (split-batch) and a curvature (secant on a common
minibatch). The server models client gradients hierarchically: `y_k = g_k + noise(σ_k²)` and
`g_k = μ + b_k, b_k ~ (0, τ²)`. It keeps a staleness-aware memory per client, whose variance grows with
`q_k‖θ − θ_snap‖²`, estimates τ² by DerSimonian–Laird, and returns the posterior mean of `Σ π_k g_k`.
Every kind of heterogeneity becomes "missing or imprecise measurement". The data-rich device's
weight is capped by τ². The weak device keeps its constitutional weight. A dropout changes the
aggregate by an amount proportional to how stale the memory is, not to how heterogeneous the client is.

## Novelty claims to be careful with
1. The EB/RE aggregation rule for iterative FL (novel as far as our searches show).
2. Its exact equivalence to Donahue–Kleinberg fine-grained weights (verified identity; novel connection).
3. The quiet-dominance decomposition `p_k τ_k ρ_k` (it combines known pieces: FedNova Lemma 1, FedAU
   Thm 1. The *combination*, the renormalised-participation form and the LoRA covariance term are ours).
4. Staleness-aware memory using secant curvature (a principled replacement for MIFA's equal-weight memory).
5. Optimizer-aware shrinkage (`c = ημ/2`): theoretically motivated, **empirically unproven so far** (WORKLOG C10).
