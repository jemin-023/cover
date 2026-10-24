# Work order s9_fulltext_b (read-only literature check, FULL TEXTS: depth-heterogeneous and submodel FL)
Objective: adversarial novelty check. Try hard to find that our results are ALREADY KNOWN, in the depth-heterogeneous /
submodel / partial-training FL literature.
Workspace: /home/Jemin/Projects/iitb. Write ONLY `01_research/sweep/S9_fulltext_depth_submodel.md`. Change nothing else.
Tools: your web fetch tool. Full text: `https://arxiv.org/html/<id>` (or `v1`/`v2`), fallback `https://arxiv.org/pdf/<id>`;
OpenReview: `https://openreview.net/forum?id=...` / `https://openreview.net/pdf?id=...`; search:
`http://export.arxiv.org/api/query?search_query=...&max_results=15`. About 30 fetches.

## Our claims (setting: federated LoRA/adapters; weak devices can only backprop through the TOP layers, so they train only the top adapter blocks; strong devices train all blocks)
- C1 coverage floor (LOWER bound): any aggregation rule whose block-b update depends only on block-b reports of the clients that train
  block b (FedAvg, FedNova, MIFA, FedVARP, per-block server momentum/Adam) has an irreducible error floor in the lower blocks,
  D_b tau_b^2 (sum_{k not training b} pi_k^2 + Pi_out^2/n_b), under a random-effects model of client gradient offsets.
- C2 cross-block borrowing: predict a weak client's missing lower-block gradient offset from its own top-block offset by a regression
  fitted across full-depth clients; error factor (1 - R^2).
- C3 equal-compute coverage: weak client trades s top-only steps for s/2 full-depth steps; better iff averaging horizon R > R*.

## Papers (theory + method sections at least)
1. InclusiveFL, arXiv 2202.08036 (KDD 2022). 2. DepthFL (Kim et al., ICLR 2023; find on OpenReview or arXiv).
3. FedRevive, arXiv 2511.00655 (any theorem about stale/absent clients?). 4. Every Parameter Matters, arXiv 2310.08670 (NeurIPS 2023).
5. FedRolex 2212.01548. 6. HeteroFL (arXiv 2010.01264). 7. SALF 2403.18375. 8. FedOLF 2512.23200. 9. FeDepth 2303.04887.
10. NeFL 2308.07761. 11. FedRA 2311.11227. 12. Deng, Qiao, Mahdavi "Convergence and Stability of Distributed Sub-model Training" 2511.06132.
Then 5+ searches for: "layer-wise heterogeneous federated lower bound", "submodel federated learning impossibility", "partial
training federated lower bound", "split-depth federated", "depth-wise federated weak clients theorem".

## For EACH paper, answer with short quotes
- Q1: LOWER bound for a class of aggregation rules on error in blocks some clients never train, or only an UPPER bound for its own
  method (with a coverage/neighbourhood term)? Quote it.
- Q2: Does it predict/impute a client's missing block update (regression, deep-to-shallow distillation, self-distillation)? How does
  it differ from C2 (cross-client regression predicting the gradient offset of a missing lower block from the same client's top block)?
- Q3: Trade more top-only steps for fewer full-depth steps at equal compute, or a bias-variance crossover?
- Q4: Experiments where full depth with fewer steps beats top-only at equal compute?
- Q5: Assumptions.

## Output format (markdown)
- Line 1: `STOP FLAG: <paper> already proves/demonstrates <C1/C2>: <exact statement>` or `STOP FLAG: none`.
- `## Fetches run` (each URL/query and what it returned, including failures).
- `## Paper-by-paper` (citation, id, venue, read level, Q1-Q5 with quotes).
- `## Verdict per contribution` (C1, C2, C3: closest prior here, exact difference, risk low/medium/high).
Never invent papers, theorem numbers or quotes; mark anything not opened as "not read".
Do the work yourself; do not call other agent CLIs or subagents.
Report (max 10 lines): file written, number of fetches, STOP FLAG line, one-line verdict per C1/C2/C3.
