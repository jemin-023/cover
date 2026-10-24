# Work order s8_fulltext_a (read-only literature check, FULL TEXTS)
Objective: adversarial novelty check. Try hard to find that our three results are ALREADY KNOWN, by reading the FULL TEXT
(theorem statements, method section) of four papers.
Workspace: /home/Jemin/Projects/iitb. Write ONLY `01_research/sweep/S8_fulltext_embracing_fedplt_inco_leff.md`. Change nothing else.
Tools: your web fetch tool. Full text: `https://arxiv.org/html/<id>` (or `https://arxiv.org/html/<id>v1`, `v2`),
fallback `https://arxiv.org/pdf/<id>`; abstract/search: `http://export.arxiv.org/api/query?search_query=...`. About 30 fetches.

## Our claims (setting: federated LoRA/adapters; weak devices can only backprop through the TOP layers, so they train only the top adapter blocks; strong devices train all blocks)
- C1 coverage floor (a LOWER bound): any aggregation rule whose block-b update depends only on block-b reports of the clients that
  train block b (FedAvg, FedNova, MIFA, FedVARP, any per-block server momentum/Adam) has an irreducible error floor in the lower
  blocks, D_b tau_b^2 (sum_{k not training b} pi_k^2 + Pi_out^2/n_b), under a random-effects model of client gradient offsets; it does
  not shrink with rounds, local steps or server optimizer.
- C2 cross-block borrowing: the server predicts a weak client's missing lower-block gradient offset from its own observed top-block
  offset, by a regression fitted across the full-depth clients; error factor (1 - R^2); optimal among linear predictors.
- C3 equal-compute coverage: a weak client trades s top-only steps for s/2 full-depth steps (full-depth LoRA backprop costs about 2x a
  top-only step); better iff the server's averaging horizon R exceeds a closed-form R*.

## Papers (read in full)
1. EmbracingFL, arXiv 2406.15125 (Lee, Zhang, Prakash, Niu, Avestimehr). Read Theorem 1 and its remarks closely.
2. FedPLT, arXiv 2605.02337 (Dabaja, El-Azouzi), partial layer training.
3. InCo, arXiv 2308.11464, "Internal Cross-layer Gradients for Extending Homogeneity to Heterogeneity in Federated Learning".
4. LEFF, "LLM at Network Edge: Layer-wise Efficient Federated Fine-tuning" (Shen et al., NeurIPS 2025): find it via the arXiv API
   (search ti:"Layer-wise Efficient Federated" or all:LEFF AND all:federated), then read it.
If fetches remain: follow citations of these four that look like they could contain C1, C2 or C3.

## For EACH paper, answer with short quotes (theorem number + the inequality)
- Q1: Does it prove a LOWER bound (impossibility for a class of rules) on lower-block error when some clients skip some blocks, or only
  an UPPER bound for its own method? Quote the bound.
- Q2: Does it predict or impute a client's missing block update from its other blocks or from other clients (regression,
  distillation, cross-layer mixing)? Exactly how does it differ from C2?
- Q3: Does it trade top-only steps for fewer full-depth steps at equal compute, or give a bias-variance crossover? Does its cost
  model know that the lowest trained layer sets the backprop cost?
- Q4: Is there an experiment where weak clients training full depth with fewer steps beat top-only at equal compute?
- Q5: Theory assumptions (convexity, full participation, bounded per-layer heterogeneity).

## Output format (markdown)
- Line 1: `STOP FLAG: <paper> already proves/demonstrates <C1/C2>: <exact statement>` or `STOP FLAG: none`.
- `## Fetches run` (each URL and what it returned, including failures).
- `## Paper-by-paper` (citation, id, venue, read level full/partial/abstract, Q1-Q5 with quotes).
- `## Verdict per contribution` (C1, C2, C3: closest prior here, exact difference, risk low/medium/high).
Never invent papers, theorem numbers or quotes; mark anything you could not open as "not read".
Do the work yourself; do not call other agent CLIs or subagents.
Report (max 10 lines): file written, number of fetches, STOP FLAG line, one-line verdict per C1/C2/C3.
