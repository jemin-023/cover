# Work order: prior-art candidate list for a federated aggregation rule (read-only research, one output file)

Objective: list published papers that may already contain the aggregation rule described below, so a human can
check them against the primary sources. Do the work yourself; do not call other agent CLIs or subagents.
No shell: file tools (and web search if you have it) only; skip verify.

Workspace: /home/Jemin/Projects/iitb. Touch exactly one file: create `swarm/priorart/pw_candidates.md`.
Do not modify any other file.

The rule to look for (federated learning, clients run different numbers of local SGD steps, partial participation,
clients may train only some layer blocks):
1. Each client k reports its step-normalised update y_k (FedNova-style: local change divided by lr × steps run n_k).
2. The server aggregates each layer block separately with weights
   w_k ∝ 1 / (τ² + σ²/n_k), where τ² is between-client gradient heterogeneity for that block and σ² the per-step
   gradient noise variance — i.e. inverse-variance (precision / random-effects / shrinkage / BLUE) weighting of
   client updates by number of local steps; with τ² → 0 it becomes step-proportional weights, with σ² → 0 uniform.
3. Plus a correction so that the expected weights under random client availability equal the target weights π
   (participation debiasing; Horvitz–Thompson / inverse-probability style).
4. The weights are derived as the exact minimiser of stationary error for a heavy-ball (momentum) server, and a gate
   chooses between this rule, plain FedNova on top layers only, and uniform full-depth coverage.

Search topics (cover each): FedNova (Wang et al. 2020) and its follow-ups on optimal aggregation weights;
inverse-variance / precision-weighted / uncertainty-weighted / Bayesian federated aggregation (e.g. FedBE, pFedBayes,
FedPA, precision-weighted federated learning); random-effects / meta-analysis weighting in FL; optimal client
weighting with heterogeneous local steps (e.g. "optimal aggregation weights", FedLAW, auto-weighted FL, FedAdp,
"generalized federated averaging"); partial-participation debiasing (MIFA, FedVARP, FedAU, "unbiased client
sampling", Horvitz–Thompson in FL, "FedAvg with arbitrary client participation"); layer-wise / block-wise
aggregation with partial model training (HeteroFL, FedRolex, DepthFL, FjORD, PVT/partial variable training,
layer-wise federated LoRA: HetLoRA, FlexLoRA, FFA-LoRA, FLoRA); variance-optimal weighting of stochastic gradients
from workers with different batch sizes / steps (heterogeneous-batch SGD, "inverse variance weighting" in
distributed SGD).

Output format of `swarm/priorart/pw_candidates.md`: a table, at least 20 and at most 40 rows, most relevant first:
| # | Title | Authors (first + et al.) | Year / venue | arXiv id or URL | Which of points 1–4 it may contain | One-sentence reason | Checked via web search? (yes/no) |
Rules: never invent a paper, id or URL. If you are not certain a paper exists with that exact title, put "UNSURE" in
the arXiv column. Put "no" in the last column for anything recalled from memory only.
After the table add 5 lines: the three papers most likely to already contain point 2, and the two most likely to
contain points 2+3 together.

Report contract (your final answer): at most 10 lines — file written, number of rows, how many were web-checked,
anything left undone. No file contents.
