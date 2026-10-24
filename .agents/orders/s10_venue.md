# Work order s10_venue (read-only literature check: venue pass 2019-2026)
Objective: adversarial novelty check, venue by venue (the previous sweep skipped this). Try hard to find that our results are
ALREADY KNOWN.
Workspace: /home/Jemin/Projects/iitb. Write ONLY `01_research/sweep/S10_venue_pass.md`. Change nothing else.
Tools: your web fetch tool. OpenReview search API: `https://api2.openreview.net/notes/search?term=<url-encoded>&limit=25`
(JSON; also try `https://openreview.net/search?term=...`); PMLR: `https://proceedings.mlr.press/` volume pages; NeurIPS:
`https://papers.nips.cc/` / `https://proceedings.neurips.cc/`; arXiv API `http://export.arxiv.org/api/query?search_query=...&max_results=20`
(wait 3 s between arXiv calls). About 40 fetches.

## Our claims (setting: federated LoRA/adapters; weak devices can only backprop through the TOP layers, so they train only the top adapter blocks; strong devices train all blocks)
- C1 coverage floor (LOWER bound): any aggregation rule whose block-b update depends only on block-b reports of the clients that train
  block b (FedAvg, FedNova, MIFA, FedVARP, per-block server momentum/Adam) has an irreducible error floor in the lower blocks under a
  random-effects model of client gradient offsets; it does not shrink with rounds, local steps or server optimizer.
- C2 cross-block borrowing: predict a weak client's missing lower-block gradient offset from its own top-block offset, by a
  regression fitted across the full-depth clients; error factor (1 - R^2), optimal among linear predictors.
- C3 equal-compute coverage: weak client trades s top-only steps for s/2 full-depth steps (equal FLOPs in LoRA); better iff the
  server averaging horizon R > closed-form R*.

## Query themes (venues NeurIPS, ICML, ICLR, AISTATS, COLT; also UAI, TMLR, MLSys; years 2019-2026). Record every query.
1. lower bound / impossibility / minimax for partial model training, submodel FL, heterogeneous-model FL, layer-wise partial
   participation, "partial participation of parameters", "coordinate-wise" or "block-wise" participation.
2. "missing layers" / "missing gradient" / "gradient imputation" / "gradient prediction" / "synthetic gradients" in federated or
   distributed training; "cross-layer gradient" federated.
3. multivariate random effects / "borrowing of strength" / co-kriging / seemingly unrelated regression in FL aggregation.
4. "weak clients" or "resource-constrained clients" with full model vs partial model at the same compute.
5. federated LoRA layer selection / allocation with convergence theory (Fed-HeLLo 2506.12213, HetLoRA, FlexLoRA, FedQuad 2506.01001,
   "Exploring Selective Layer Fine-Tuning in Federated Learning" 2408.15600, LEFF NeurIPS 2025).
6. distributed block-coordinate lower bounds where some workers see only some coordinates ("heterogeneous coordinate access",
   "parameter-partitioned").
For each relevant hit, open at least the abstract and the theorem statements (full text if it looks close).

## Output format (markdown)
- Line 1: `STOP FLAG: <paper> already proves/demonstrates <C1/C2>: <exact statement>` or `STOP FLAG: none`.
- `## Queries run` table: query | where | hits | useful.
- `## Closest prior work` table: title | authors | venue/year | id/URL | what it proves (precise) | relation to C1/C2/C3 | read level.
- `## Verdict per contribution` (C1, C2, C3): closest prior, exact difference, risk low/medium/high, confidence.
- `## Not checked`.
Never invent papers, venues or theorem numbers; mark what you could not open.
Do the work yourself; do not call other agent CLIs or subagents.
Report (max 10 lines): file written, number of queries, STOP FLAG line, one-line verdict per C1/C2/C3.
