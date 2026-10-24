# Work order s11_theory (read-only literature check: classical sources for the theory)
Objective: find the exact classical sources for four results we use, check our formulas against them, and try to find that each
is already known (in FL, statistics or optimization).
Workspace: /home/Jemin/Projects/iitb. Write ONLY `01_research/sweep/S11_theory_citations.md`. Change nothing else.
Tools: your web fetch tool (arXiv `https://arxiv.org/abs/<id>`, `https://arxiv.org/html/<id>`, arXiv API
`http://export.arxiv.org/api/query?search_query=...`, publisher pages, PubMed Central for meta-analysis papers). About 30 fetches.

## Results to check
- T1 (borrowing). Offsets (beta_b, beta_t) iid with joint covariance Sigma. Predicting beta_b from beta_t with A = Sigma_bt Sigma_tt^+
  lowers the MSE from tr Sigma_bb to tr(Sigma_bb - Sigma_bt Sigma_tt^+ Sigma_tb) = (1 - R^2) tr Sigma_bb. Is this exactly the
  "borrowing of strength" in multivariate random-effects meta-analysis (Riley 2009 "Multivariate meta-analysis: the effect of ignoring
  within-study correlation"; Jackson, Riley, White 2011 "Multivariate meta-analysis: potential and promise", Stat Med; Jackson, White,
  Price, Copas, Riley 2017 "Borrowing of strength and study weights in multivariate and network meta-analysis", SMMR; Copas, Jackson,
  White, Riley 2018 JRSS-C) or co-kriging / seemingly unrelated regression? Quote the statements. Has anyone applied it to missing
  parameter blocks in federated or distributed training?
- T2 (finite-sample plug-in). Least-squares (minimum-norm) regression with n Gaussian-design samples and r features: out-of-sample
  risk sigma^2 (n-1)/(n-r-1) for n >= r+2, and ||A||^2 (1 - n/r) + sigma^2 n/(r-n-1) (isotropic design) for n <= r-2. Find the exact
  sources and formulas: Breiman & Freedman 1983 JASA "How many variables should be entered in a regression equation?"; Belkin, Hsu, Xu
  "Two models of double descent for weak features" (arXiv 1903.07571); Hastie, Montanari, Rosset, Tibshirani "Surprises in
  high-dimensional ridgeless least squares interpolation" (arXiv 1903.08560). Confirm the constants (n-1 vs n in the numerator;
  with or without intercept).
- T3 (heavy ball). x_{t+1} = x_t - alpha g_t + beta (x_t - x_{t-1}), 1-D quadratic, g_t = h (x_t - x*) + b + xi_t (constant bias b,
  iid noise variance sigma^2). Stationary mean x* - b/h; stationary variance alpha sigma^2 (1+beta) / (h (1-beta) (2(1+beta) - alpha h)).
  Find a source stating this variance (candidates: Mandt, Hoffman, Blei 2017 "Stochastic gradient descent as approximate Bayesian
  inference" arXiv 1704.04289; Kidambi et al. 2018 arXiv 1803.05591; Gitman et al. 2019 NeurIPS "Understanding the role of momentum in
  stochastic gradient methods" arXiv 1910.13962). Also a source that momentum does not remove gradient bias (Ajalloeian & Stich 2020
  "On the convergence of SGD with biased gradients", arXiv 2008.00051).
- T4 (equal-compute reallocation). Adversarial: any FL or on-device-training paper that trades "freeze lower layers, more steps" for
  "train all layers, fewer steps" at equal compute, or has a depth-aware backprop cost model (layer freezing FL: FedOLF 2512.23200,
  SmartFreeze, FedFreeze; TinyTL 2007.11622; "sparse update" on-device training 2206.15472; Fed-pilot 2410.10200; ZorBA 2603.04436).

## Output format (markdown)
- Line 1: `STOP FLAG: <paper> already applies borrowing (T1) to missing blocks in FL: <exact statement>` or `STOP FLAG: none`.
- `## Fetches run` (each, with result).
- One section per T1-T4: prior statements with full citation (authors, title, venue, year, id/DOI/URL), whether our formula matches
  (write any correction explicitly), and a novelty verdict (low/medium/high risk) with the exact difference.
Never invent papers, equation numbers or formulas you did not see; mark anything not opened as "not read".
Do the work yourself; do not call other agent CLIs or subagents.
Report (max 10 lines): file written, number of fetches, STOP FLAG line, formula corrections, one-line verdict per T1-T4.
