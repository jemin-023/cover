# Track 4 — Prior art, novelty and positioning (2026-12-03, web research)

Verification tags:
- **[abs]**: abstract page read.
- **[abs+text]**: full text checked for the mechanism.
- **[search]**: search snippets only, not verified.

Defensibility (Def.):
- **High**: no close prior was found.
- **Med**: the concept is known, but COVER's statement differs.
- **Low**: published as is.

Repo citation counts were checked with grep:
- FLAME, LoRA-GA, LEGEND, FedQuad, Fed-HeLLo, FedPart and 2007.00878 have **0 hits**.
- FedRA appears only as a searched title in `01_research/sweep/NOVELTY.md:17`.

## Main finding
Two of COVER's novelty claims are already published as concepts.

**"Depth as a dominance channel" (Round-1 abstract, novelty item ii) is not new.**
- FedRA (ECCV 2024) names the same problem "feature imbalance": higher layers are trained only on resource-rich clients.
- FedRA's fix ensures every layer learns from all clients.
- FedRolex (NeurIPS 2022) and Every Parameter Matters (NeurIPS 2023, "minimum coverage index") use the same coverage idea.

**COVER's client procedure is FedProx's "variable amount of work", made unbiased by FedNova.**

What survives and is defensible:
- the **controlled equal-FLOP test** of fewer full-depth steps against top-only. TimelyFL, EmbracingFL, LEGEND, FedQuad and Fed-HeLLo never run it;
- the **block-level lower bound**. Only upper bounds were found in other papers;
- the closed-form crossover;
- the preregistered GPT-2 test.

## Per idea

### 1. Fewer full-depth steps at equal compute vs top-only

| Work | Overlap | Def. |
|---|---|---|
| FedProx, MLSys 2020, 1812.06127 [abs] | Variable work on the full model: the same client procedure | procedure Low |
| FedNova, NeurIPS 2020, 2007.07481 [abs] | Normalising by local steps | Low |
| TimelyFL, CVPRW 2023, 2304.06947 [abs+text] | Slow clients train output-side layers; prefers depth and shrinks epochs, but runs no epochs-vs-depth ablation | test Med-High |
| EmbracingFL, IEEE TMC 2024, 2406.15125 [abs] | Weak clients train output-side layers; upper bound only | Med-High |
| LEGEND, 2412.20004 [abs+text] | LoRA depth counted from the output; per-layer averaging over holders; no steps ablation. **Not cited** | High (as comparison) |
| FedQuad, 2506.01001 [abs] | Activation quantisation lets weak devices go deeper; same goal as COVER's checkpointing variant. **Not cited** | Med |
| FedRA, ECCV 2024, 2311.11227 [abs+text] | Random layer allocation with LoRA; same coverage principle and same dominance diagnosis | concept **Low** |
| Fed-HeLLo, 2506.12213 [abs+text] | Heterogeneous LoRA layer allocation; no "all layers, fewer steps" arm. **Not cited** | High (as comparison) |
| DropPEFT, 2503.10217 [search] | Stochastic layer dropout gives coverage in expectation | Med |
| FedPart, NeurIPS 2024, 2410.11559 [abs] | Claims partial updates beat full ones; needs explaining | — |
| Partial Variable Training, 2110.05607 [abs] | Reports the opposite trade (more local steps); cite as a contrast | — |
| Every Parameter Matters, NeurIPS 2023, 2310.08670 [abs] | Closest theory; upper bounds | — |

### 2. FFA-LoRA with gradient-SVD A, FedNova-uniform aggregation, heavy-ball server
- **FFA-LoRA** (ICLR 2024, 2403.12313). Def. Low.
- **LoRA-GA** (2407.05000; venue unverified). Takes A from the gradient SVD, which is **COVER's sketch, centralised. Not cited.**
- **FedSVD** (NeurIPS 2025, 2505.12805). Trains B only and re-derives A by SVD. **Not cited.**
- **Other exact-aggregation routes:**
  - FeDeRA 2404.18848;
  - SLoRA 2308.06522;
  - FedSA-LoRA 2410.01463;
  - FedEx-LoRA 2410.09432;
  - LoRA-FAIR 2411.14961;
  - FLoRA.
- **Rank heterogeneity:** HetLoRA and FlexLoRA. Put the "rank saves no compute" argument on the deck.
- **FedOpt** (ICLR 2021, 2003.00295). Covers server momentum. Def. Low.

### 3. Median report clip and server trust region
- **FLAME** (USENIX Sec 2022, 2101.02281 [abs+text]).
  - Clipping bound = the median of the update norms.
  - It is valid only with > 50 % benign clients, which is exactly COVER's ≤ 2-reporter breakdown (`clip_two_vacuous` is the median's 50 % breakdown point).
- **Andrew, Thakkar, McMahan, Ramaswamy** (NeurIPS 2021, 1905.03871). Clipping to a quantile of the norms.
- **Li, Ngai, Voigt** (IEEE TBD, 2302.07173). Threshold = the median of the norm history, which is **the tr2 rule**.
- AutoClip 2007.14469 [search]; ZClip 2504.02507 [search].
- Centered clipping (ICML 2021, 2012.10333); FedExP (ICLR 2023).
- **What is new in rtr2:** the no-ratchet store rule, the redescending accept rule max((cρ)²/u, ρ) and the round-0 initialisation.

### 4. Tilt theorem T1
- It extends FedLin (NeurIPS 2021, 2102.07053) and FedShuffle (TMLR 2022, 2204.13169). Related: FedAU (ICLR 2024).
- **Missing citation:** Charles & Konečný, "On the Outsized Importance of Learning Rates in Local Update Methods", 2007.00878. It characterises the learning-rate-dependent surrogate on quadratics exactly.
- Def. Med for the combined closed form; Low for the existence of the tilt.

### 5. Influence audit
- **Influence metrics:** Fed-Influence (AAAI 2021, 2012.10936 [search]); Federated Shapley (2009.06192); GTG-Shapley (2109.02053).
- **Fairness objectives:** q-FFL (ICLR 2020); AFL.
- **Weight caps:** DP-FedAvg.
- Def. **Low** for the metric.

### 6. Polynomial iterate averaging (PP2)
- Known; Shamir–Zhang and Caldarola are already in the must-cite list.
- Def. Low; only the κ_p factor is possibly new, and it is elementary.

## Ranked findings
| ID | Sev | Finding | Fix |
|---|---|---|---|
| PA-1 | High | "Depth as a dominance channel" is not new (`ROUND1/ROUND1_ABSTRACT.md:6,45`; 2-page PDF §7; `SUBMISSION.md:102`; `03_design/algorithm_spec.md:167`) | Say "known (FedRA, FedRolex, EPM); we quantify it per block and lower-bound it" |
| PA-2 | High | The procedure is published (FedProx/FedNova/FFA-LoRA/FedOpt) | "Client procedure = FedProx/FedNova variable work. New: choosing it over partial depth at equal FLOPs, the bound, the preregistered test" |
| PA-3 | High | No coverage-in-expectation baseline (`code/lm/dc_arms.py:109` arms: FedNova, COVER, FedAvg-n, top-same, NoWeak, full-same) | Add a FLOP-matched random/rotating layer-block arm (FedRA-style), or argue on the deck that backprop to a low layer costs full depth anyway; change "every baseline" (`SUBMISSION.md:215`) to "the listed baselines" |
| PA-4 | Med | Equal-FLOP comparison confirmed absent from the literature, but must-cites are missing | Cite LEGEND and FedQuad as the top-only state of the art; explain FedPart and PVT |
| PA-5 | Med | "Tested against TimelyFL" in the 2-page and v4 PDFs; there is no TimelyFL arm | Reword: "tests the direction TimelyFL hard-codes, which TimelyFL never isolates" |
| PA-6 | Med | Clip and trust region have uncited prior art | Cite FLAME, Andrew et al., Li–Ngai–Voigt, AutoClip, ZClip; claim only the rtr2 specifics |
| PA-7 | Med | The gradient-SVD A is LoRA-GA's initialisation | Cite LoRA-GA, FedSVD, FeDeRA; claim only FFA exactness |
| PA-8 | Med | Charles & Konečný missing from T1 (`priorart_2026-11-21.md:137` says "could not verify") | Add to T1 must-cites |
| PA-9 | Med | Dominance audit lacks robust and fair baselines and prior metrics (`prereg_lm10.md:44-48`) | Cite Fed-Influence and the Shapley papers; add a capped-weight or trimmed-mean arm, or show the small-net A5-cap row |
| PA-10 | Low | The coverage floor holds as new | Keep "elementary missing-data bound"; note `ROUND1_ABSTRACT.md:11` says "proved", which breaks the Lean rule |
| PA-11 | Low | "No FedNova-for-LoRA paper" is too strong (`gap_analysis.md:14`) | Soften |
| PA-12 | Low | Patents: two queries found only width-submodel patents (US20220245459A1, US 12,450,489 B2 [search]); `sweep/NOVELTY.md:42` says "not checked" | Record the queries |
| PA-13 | Low | `PROOF_PACKAGE/NOVELTY.md` is an empty skeleton | Fill it from this report |

## Suggested deck novelty statement
> For frozen-backbone LoRA on weak devices, we test what the depth-partial methods (TimelyFL, EmbracingFL, LEGEND,
> FedQuad) never isolate. At equal FLOPs, a weak device should keep full depth and run fewer steps rather than train only
> the top layers. We give a block-level lower bound for aggregators restricted to the clients that train a block (derived,
> Lean pending) and a closed-form crossover (Lean-checked algebra). Both are tested in a preregistered GPT-2 comparison. We
> build on FFA-LoRA, FedProx/FedNova, FedOpt momentum and median-norm clipping (FLAME; Andrew et al.). The coverage idea
> is shared with FedRA, FedRolex and Every Parameter Matters; we quantify it and lower-bound it.

Avoid on stage: "new dominance channel", "our aggregation rule", "our clipping", "beats every baseline".

## Not verified
- Venues: LoRA-GA, MIFA and AFL.
- Snippet-only: DropPEFT, FedPMT, AutoClip, ZClip, FedLDF.
- Not read in full: FedRA's experiments, FedPart's compute matching.
