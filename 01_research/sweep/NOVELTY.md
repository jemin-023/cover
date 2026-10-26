# Novelty record (updated 2026-10-24; sources S1–S11 in this folder)

> **Audit note (2026-10-25; `AUDIT (2)/AUDIT/06_literature_claims.md`, L01–L15).** The named works are related-work
> leads. Their exact metadata and how closely each mechanism matches ours are not all verified here. No exact match
> was found in the primary sources inspected, but this is not an exhaustive priority clearance. The contribution is
> stated within the corrected theory (`02_math/07`, revised 2026-10-25: the sequential floor now needs block-separable
> heterogeneity and exogenous allowed-oracle/initialization assumptions) and the demonstrated experiments. Corrections the audit makes to individual rows: SA-FL is a
> worst-case PAC limitation for never-participating clients, not "every absent client is unpredictable";
> TimelyFL's scheduler already prefers full depth while cutting local epochs, but we found no controlled test of
> our equal-budget s-versus-c·s comparison there; DepthFL is confirmed at ICLR 2023; cite FedPLT's 2026 preprint
> separately from its PIMRC 2025 predecessor.

**Search record.** S1–S7 (2026-10-22): 6 agents + 1 arXiv-API sweep, abstracts mostly. **S8–S11 (2026-10-24):**
four opencode workers (nemotron-3-ultra-free), read-only.
- S8: full texts of EmbracingFL, FedPLT, InCo, LEFF.
- S9: full or partial texts of InclusiveFL, DepthFL, FedRevive, Every Parameter Matters, FedRolex, HeteroFL, SALF,
  FedOLF, FeDepth, NeFL, FedRA, and Deng–Qiao–Mahdavi, plus 5 depth-/submodel-FL searches.
- S10: 32 OpenReview queries across NeurIPS/ICML/ICLR/TMLR; arXiv was rate-limited, and PMLR, COLT and AISTATS were
  not crawled separately.
- S11: classical sources for the theory.

All four returned **STOP FLAG: none**. The orchestrator spot-checked LEFF (NeurIPS 2025 page: title and authors match),
InCo (arXiv 2308.11464: intra-model, server-side mixing, as S8 says) and the Belkin–Hsu–Xu Thm 1 formulas (they match
check [5a]). FedHera (ICML 2026) and LOGIT (ICLR 2026 submission) could not be opened (OpenReview bot wall): **worker-
reported, unverified**. The workers rated every risk "low". The ratings below are the orchestrator's and deliberately
more adversarial: they count how classical the underlying mathematics is, not only whether the FL statement was found.

| our result | closest prior work | exact difference | risk |
|---|---|---|---|
| **Thm 7.1 / 7.1′ coverage floor** (Bayes-risk lower bound for the class 𝒞_cov, incl. FedNova + any per-block server optimizer; all-rules version tr Σ_{b\|t}) | EmbracingFL (2406.15125) Thm 1: *upper* bound with a 14/(3s)·σ̄_y² neighbourhood for its own method, and Remark 2 attributes it to input-side layers trained by strong clients only. LEFF (NeurIPS'25) Thm 1: upper-bound floor with Δ̄². Every Parameter Matters (NeurIPS'23): rate depends on min coverage Γ*. SA-FL (ICML'24): a worst-case PAC limitation under incomplete participation. | Ours is a lower bound for a whole class of rules, at block level, with the weak client partially observed, plus the all-rules refinement that isolates what cross-block information can buy. No lower bound of this form was found in S1–S11. | **medium**: the proof is elementary missing-data/Gaussian-conditioning; a reviewer can call it "expected". The value is the class statement and its corollary for the strongest baseline. |
| **Thm 7.2 cross-block borrowing** (1 − R², optimal among linear / measurable rules) | Multivariate meta-analysis "borrowing of strength": Riley 2009 (JRSS-A), Jackson–Riley–White 2011 (Stat Med), Jackson–White–Price–Copas–Riley 2017 (SMMR, BoS = 1 − var_mv/var_uv), Copas et al. 2018 (JRSS-C); co-kriging; Gaussian conditioning. In FL: InCo (intra-model shallow/deep gradient mixing, present clients), DepthFL (self-distillation across classifiers), LOGIT (generator for missing *clients'* gradients; unverified). | The statistics is classical. New is its use for a *missing parameter block of a participating client*, fitted across full-depth clients, with the identification argument (top-block offsets carry the lower-block offset only through Σ_{bt}) and the tightness statement (Thm 7.1′). | **medium** |
| **Prop 7.4 finite-n plug-in + guard** | Breiman–Freedman 1983 (JASA); Belkin–Hsu–Xu 2020 (SIAM J. Math. Data Sci., Thm 1, exact Gaussian formulas); Hastie–Montanari–Rosset–Tibshirani 2022 | The risk formula is theirs (we claim no novelty for it). Ours is the reduction (min-norm in the top-block space = OLS in the latent rank-r coordinates) and the consequence "borrow iff R² > r/(n−1)", which motivates, but does not prove validity of, the selected centered-ridge cross-validation guard. | **high** for the formula (known), **low-medium** for the guard rule |
| **Props 7.3 / 7.5 equal-compute crossover R\*** (heavy-ball horizon R_HB) | FedPLT (2605.02337; separate from its PIMRC 2025 predecessor) uses explicit cost parameters. LEFF discusses efficiency versus approximation error. Fed-pilot (2410.10200): depth-aware memory model, heuristic. ZorBA: coverage criterion. **TimelyFL (2304.06947), full text checked by the orchestrator:** its scheduler (Alg. 3) sets E_c = max(⌊(T_k − t_com)/t_cmp⌋, 1) and α_c = min(T_k/(t_com + t_cmp), 1). It cuts local epochs down to 1 *before* it cuts the trained (output-side) depth: a fixed priority for full depth over local work. There is no equal-compute comparison, no ablation of that priority and no theory of lower-layer bias. Heavy-ball stationary variance: standard AR(2) algebra; the ML papers checked in S11 give only approximations. | A closed-form crossover between "s top-only steps" and "s/2 full-depth steps", tied to the server's averaging horizon, with a floor theorem explaining *why* depth should be kept. The stationary heavy-ball formula is classical AR(2) algebra; at fixed effective step, momentum lengthens the horizon by less than one round. | **medium-high**: elementary bias–variance algebra, and TimelyFL already encodes the same *direction* as a scheduling heuristic |
| Equal-compute coverage as an empirical finding (F_π gain at equal FLOPs) | No paper found that runs the s vs s/2 comparison (S8, S9, S10 all "Q4: no"); TimelyFL evaluates its scheduler; we did not identify an isolated equal-budget test of this priority | — | **medium-high**: the recommendation is implicit in TimelyFL's scheduler |
| KILLED: OFS two-way fixed effects | CROWD (2610.04671), FedAR (2407.19103), FedVARP | same model / mechanism | high |
| KILLED: DR participation | FedVARP; Lee+ 1812.08997 (DR = control variate) | — | high |
| KILLED: capped/EB weights as a frontier | Cummings+ NeurIPS'22 (2307.15835); DP-FedAvg weight caps | — | high |
| KILLED: function-space departure memory | FedRevive NeurIPS'26 (2511.00655), FedEcho | — | high |
| KILLED: strategyproof weights | El-Mhamdi+ AISTATS'23; Chakarov+ 2412.00980 (payments) | our agreement-weight toy broke under Sybil twins | — |
| KILLED (WP6): optimizer-invariant pooling (I4) | Wang+ 2106.02305 (un-preconditioning), FedPAC 2602.19271 | toy K13: un-preconditioning restores SGD information, but no pooling beats FedNova + EMA | — |

**Not checked (honest gaps):** PMLR/COLT/AISTATS volume pages directly (S10 relied on OpenReview); FedPMT full text;
FedHera and LOGIT full texts; non-English venues; patents.

## Audited related-work scope (2026-10-26)

**L01** — The prior work has a method-specific upper error bound. Our distinct static lower-bound formulation requires the corrected Gaussian/posterior scope and does not establish a universal sequential impossibility.

**L02** — LEFF provides a method-specific upper bound and discusses efficiency versus approximation error. We did not identify our exact stationary s-versus-s/2 proxy comparison there.

**L03** — InCo mixes cross-layer gradients for heterogeneous-model federated learning. Our static missing-client-block prediction formulation differs, but no exhaustive novelty claim is made.

**L04** — TimelyFL already prioritizes full depth while reducing local epochs toward one. Its experiments evaluate the scheduler, but we did not identify a controlled test or theorem isolating our exact equal-budget s-versus-s/2 comparison.

**L05** — SA-FL establishes a worst-case PAC limitation under incomplete client participation and studies server assistance; it does not state that every absent client is unpredictable in every distribution.

**L07** — FedRevive is relevant prior work on data-free distillation of stale updates. Its mechanism overlaps with function-space memory, but exact equivalence to our departure experiment is not established.

**L08** — DepthFL (Kim, Yu, Kim and Moon, ICLR 2023) uses depthwise model scaling and self-distillation. This differs from the stated missing-offset regression; no exhaustive priority exclusion is implied.

**L09** — FedPLT models partial-layer computation with explicit forward/backward cost parameters. Its ratio is configuration dependent; cite the 2026 preprint separately from the PIMRC 2025 predecessor.

**L10** — The exact Gaussian minimum-norm risk formula is prior work. Our guard is its algebraic population consequence under matching assumptions; empirical ridge cross-validation is a separate heuristic.

**L11** — The matching personalized shrinkage weights are prior work; their pi-weighted average has our target-estimator identity. We do not inherit a coalition-stability theorem for one shared aggregate.

**L12** — FedNova supplies local-work normalization and the objective-inconsistency baseline. Partial-work recovery is an additional implementation assumption. The unconditional sequential floor was withdrawn; its new separable/linear-tilt replacements require the stated exogenous observation model.

**L13** — MIFA is the relevant memory-based unavailable-device baseline. Our stored experiments support only their specified configurations and do not establish universal superiority or a common sequential lower bound.

**L15** — FFA-LoRA is prior work that freezes A and trains B. Our shared gradient-SVD initialization is a variant; we claim matrix-aggregation exactness, not a universal no-accuracy-loss theorem.
