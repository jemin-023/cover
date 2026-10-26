# Literature and novelty: independent revision assessment

The first audit’s bounded primary-source comparison is retained for unchanged mechanism claims. A theorem is not novel merely because no exact match was located. Classical Gaussian conditioning, Gaussian location minimax risk, OLS/Wishart risk and stationary heavy-ball algebra remain classical; novelty can lie in the federated observation formulation and controlled experiments. A finite search cannot certify priority.

| ID | Claim | Verdict | Primary evidence |
| --- | --- | --- | --- |
| L01 | EmbracingFL prior-work comparison | CORRECT-BUT-IMPRECISE | Primary source: https://arxiv.org/html/2406.15125 |
| L02 | LEFF prior-work comparison | CORRECT-BUT-IMPRECISE | Primary source: https://papers.nips.cc/paper_files/paper/2025/file/972ce3dca0f2d4a6f4bffbec859dae78-Paper-Conference.pdf |
| L03 | InCo prior-work comparison | CORRECT-BUT-IMPRECISE | Primary source: https://arxiv.org/abs/2308.11464 |
| L04 | TimelyFL prior-work comparison | CORRECT-BUT-IMPRECISE | Primary source: https://arxiv.org/pdf/2304.06947 |
| L05 | SA-FL prior-work comparison | CORRECT-BUT-IMPRECISE | Primary source: https://proceedings.mlr.press/v235/yang24r.html |
| L06 | Every Parameter Matters prior-work comparison | CORRECT | Primary source: https://proceedings.neurips.cc/paper_files/paper/2023/hash/526356453b7301c9b29aa0533f62bdef-Abstract-Conference.html |
| L07 | FedRevive prior-work comparison | CORRECT-BUT-IMPRECISE | Primary source: https://arxiv.org/abs/2511.00655 |
| L08 | DepthFL is an ICLR 2023 accepted paper using depthwise models and distillation. | CORRECT-BUT-IMPRECISE | https://iclr.cc/virtual/2023/poster/11878 ; prior accessible manuscript https://openreview.net/references/pdf?id=EpICgSoo2J |
| L09 | FedPLT prior-work comparison | CORRECT-BUT-IMPRECISE | Primary source: https://arxiv.org/html/2605.02337 |
| L10 | Belkin–Hsu–Xu prior-work comparison | CORRECT-BUT-IMPRECISE | Primary source: https://arxiv.org/pdf/1903.07571 |
| L11 | Donahue–Kleinberg prior-work comparison | CORRECT-BUT-IMPRECISE | Primary source: https://ojs.aaai.org/index.php/AAAI/article/download/16669/16476 |
| L12 | FedNova prior-work comparison | CORRECT-BUT-IMPRECISE | Primary source: https://arxiv.org/abs/2007.07481 |
| L13 | MIFA prior-work comparison | CORRECT-BUT-IMPRECISE | Primary source: https://arxiv.org/abs/2106.04159 |
| L14 | FedVARP prior-work comparison | CORRECT | Primary source: https://proceedings.mlr.press/v180/jhunjhunwala22a.html |
| L15 | FFA-LoRA prior-work comparison | CORRECT-BUT-IMPRECISE | Primary source: https://arxiv.org/abs/2403.12313 |

DepthFL venue uncertainty is resolved by the [official ICLR2023 accepted-poster page](https://iclr.cc/virtual/2023/poster/11878); the OpenReview forum still returns a challenge. TimelyFL’s scheduler already prioritizes full depth before cutting below one epoch; “no theory or test” must refer to the isolated equal-budget crossover claim, not the entire empirically evaluated method. LEFF does discuss an efficiency/error trade-off, so SUBMISSION§7 “no trade-off” remains too broad. SA-FL is a worst-case PAC limitation, not every missing client always unpredictable.

The repaired bibliography is not completely correct: the [IJCAI survey proceedings](https://ijcai.org/proceedings/2025/1196) include Chengqi Zhang as sixth author. The author’s bib_verification.md omits him too. Independent verification of ten other repaired/previously uncertain entries is recorded below. Metadata verification does not validate scientific theorem comparisons. Entries still marked UNVERIFIABLE were inventoried, not independently source-certified; the author’s “54 verified,11 fixed” cannot be substituted for this audit.

## Belkin–Hsu–Xu reduction

For independent standard Gaussian predictors and independent test response noise, expected minimum-norm prediction risk is residual variance×[1+p/(n−p−1)] when p≤n−2, infinite near interpolation if residual variance is positive, and omitted-signal projection bias plus residual variance×[1+n/(p−n−1)] when p≥n+2. In the repository reduction p=r and the scalar result is summed over response coordinates. A zero residual changes the interpolation branch. Empirical centering, ridge selection and noisy predictors are outside that exact formula. [Primary theorem](https://arxiv.org/pdf/1903.07571).

## Bibliography inventory

| Key | Verdict | Evidence | Source |
| --- | --- | --- | --- |
| zhang2024fedit | CORRECT | Primary PDF expressly identifies condensed ICASSP2024 publication. | https://arxiv.org/pdf/2305.05644 |
| sun2024ffalora | CORRECT | ICLR2024 title, authors, year confirmed | https://arxiv.org/abs/2403.12313 |
| wang2024flora | UNVERIFIABLE | The author verification note is not independent evidence. Exact metadata for this unchanged entry were not source-verified in this lower-priority pass; no assertion that the entry is false. |  |
| singhal2025fedex | CORRECT | Official ACL2025 title, authors and venue match repaired entry. | https://aclanthology.org/2025.acl-long.67/ |
| bian2025lorafair | UNVERIFIABLE | The author verification note is not independent evidence. Exact metadata for this unchanged entry were not source-verified in this lower-priority pass; no assertion that the entry is false. |  |
| guo2025fedsalora | UNVERIFIABLE | The author verification note is not independent evidence. Exact metadata for this unchanged entry were not source-verified in this lower-priority pass; no assertion that the entry is false. |  |
| chen2025rolora | UNVERIFIABLE | The author verification note is not independent evidence. Exact metadata for this unchanged entry were not source-verified in this lower-priority pass; no assertion that the entry is false. |  |
| singhal2025fedsb | UNVERIFIABLE | The author verification note is not independent evidence. Exact metadata for this unchanged entry were not source-verified in this lower-priority pass; no assertion that the entry is false. |  |
| huang2026sfedlora | UNVERIFIABLE | The author verification note is not independent evidence. Exact metadata for this unchanged entry were not source-verified in this lower-priority pass; no assertion that the entry is false. |  |
| jeon2026fedpalora | UNVERIFIABLE | The author verification note is not independent evidence. Exact metadata for this unchanged entry were not source-verified in this lower-priority pass; no assertion that the entry is false. |  |
| zhang2026fedplora | UNVERIFIABLE | The author verification note is not independent evidence. Exact metadata for this unchanged entry were not source-verified in this lower-priority pass; no assertion that the entry is false. |  |
| cho2024hetlora | CORRECT | Official EMNLP2024 record confirms title/first author/venue; others is explicit abbreviation. | https://aclanthology.org/2024.emnlp-main.717/ |
| bai2024flexlora | UNVERIFIABLE | The author verification note is not independent evidence. Exact metadata for this unchanged entry were not source-verified in this lower-priority pass; no assertion that the entry is false. |  |
| babakniya2023slora | UNVERIFIABLE | The author verification note is not independent evidence. Exact metadata for this unchanged entry were not source-verified in this lower-priority pass; no assertion that the entry is false. |  |
| fedlodrop2025 | CORRECT | All six authors, title and original2025 preprint year match; later JSAC acceptance does not invalidate preprint citation. | https://arxiv.org/abs/2510.12078 |
| survey2025fedft | CORRECT | All11 authors and title match original2025 preprint; latest record notes2026 TMLR acceptance. | https://arxiv.org/abs/2503.12016 |
| yang2025fedlorasurvey | WRONG | Official six-author conference list includes Chengqi Zhang, omitted by the repaired five-author entry. | https://ijcai.org/proceedings/2025/1196 |
| hu2022lora | UNVERIFIABLE | The author verification note is not independent evidence. Exact metadata for this unchanged entry were not source-verified in this lower-priority pass; no assertion that the entry is false. |  |
| kalajdzievski2023rslora | UNVERIFIABLE | The author verification note is not independent evidence. Exact metadata for this unchanged entry were not source-verified in this lower-priority pass; no assertion that the entry is false. |  |
| hayou2024loraplus | UNVERIFIABLE | The author verification note is not independent evidence. Exact metadata for this unchanged entry were not source-verified in this lower-priority pass; no assertion that the entry is false. |  |
| liu2024dora | UNVERIFIABLE | The author verification note is not independent evidence. Exact metadata for this unchanged entry were not source-verified in this lower-priority pass; no assertion that the entry is false. |  |
| zhang2023adalora | UNVERIFIABLE | The author verification note is not independent evidence. Exact metadata for this unchanged entry were not source-verified in this lower-priority pass; no assertion that the entry is false. |  |
| meng2024pissa | UNVERIFIABLE | The author verification note is not independent evidence. Exact metadata for this unchanged entry were not source-verified in this lower-priority pass; no assertion that the entry is false. |  |
| kopiczko2024vera | UNVERIFIABLE | The author verification note is not independent evidence. Exact metadata for this unchanged entry were not source-verified in this lower-priority pass; no assertion that the entry is false. |  |
| balazy2025loraxs | UNVERIFIABLE | The author verification note is not independent evidence. Exact metadata for this unchanged entry were not source-verified in this lower-priority pass; no assertion that the entry is false. |  |
| ponkshe2024lorasb | CORRECT | Corrected Extremely title and first author/original2024 year match. | https://arxiv.org/abs/2411.19557 |
| diao2021heterofl | UNVERIFIABLE | The author verification note is not independent evidence. Exact metadata for this unchanged entry were not source-verified in this lower-priority pass; no assertion that the entry is false. |  |
| horvath2021fjord | UNVERIFIABLE | The author verification note is not independent evidence. Exact metadata for this unchanged entry were not source-verified in this lower-priority pass; no assertion that the entry is false. |  |
| alam2022fedrolex | CORRECT | Title/first author/arXiv ID and NeurIPS2022 comment match. | https://arxiv.org/abs/2212.01548 |
| su2024fedra | UNVERIFIABLE | The author verification note is not independent evidence. Exact metadata for this unchanged entry were not source-verified in this lower-priority pass; no assertion that the entry is false. |  |
| fedpilot2024 | CORRECT | All four authors, title and original2024 year match. | https://arxiv.org/abs/2410.10200 |
| malladi2023mezo | UNVERIFIABLE | The author verification note is not independent evidence. Exact metadata for this unchanged entry were not source-verified in this lower-priority pass; no assertion that the entry is false. |  |
| qin2024fedkseed | UNVERIFIABLE | The author verification note is not independent evidence. Exact metadata for this unchanged entry were not source-verified in this lower-priority pass; no assertion that the entry is false. |  |
| xu2024fwdllm | UNVERIFIABLE | The author verification note is not independent evidence. Exact metadata for this unchanged entry were not source-verified in this lower-priority pass; no assertion that the entry is false. |  |
| panchal2024spry | UNVERIFIABLE | The author verification note is not independent evidence. Exact metadata for this unchanged entry were not source-verified in this lower-priority pass; no assertion that the entry is false. |  |
| zorba2026 | CORRECT | All three authors, title and2026 year match. | https://arxiv.org/abs/2603.04436 |
| mcmahan2017fedavg | UNVERIFIABLE | The author verification note is not independent evidence. Exact metadata for this unchanged entry were not source-verified in this lower-priority pass; no assertion that the entry is false. |  |
| li2020fedprox | UNVERIFIABLE | The author verification note is not independent evidence. Exact metadata for this unchanged entry were not source-verified in this lower-priority pass; no assertion that the entry is false. |  |
| karimireddy2020scaffold | UNVERIFIABLE | The author verification note is not independent evidence. Exact metadata for this unchanged entry were not source-verified in this lower-priority pass; no assertion that the entry is false. |  |
| wang2020fednova | CORRECT | Official NeurIPS2020 proceedings confirms title, authors and venue/year | https://proceedings.neurips.cc/paper/2020/hash/564127c03caab942e503ee6f810f54fd-Abstract.html |
| gu2021mifa | CORRECT | Official NeurIPS2021 proceedings confirms title, authors and venue/year | https://proceedings.neurips.cc/paper_files/paper/2021/hash/64be20f6dd1dd46adf110cf871e3ed35-Abstract.html |
| jhunjhunwala2022fedvarp | CORRECT | UAI2022, volume180 confirmed | https://proceedings.mlr.press/v180/jhunjhunwala22a.html |
| wang2024fedau | UNVERIFIABLE | The author verification note is not independent evidence. Exact metadata for this unchanged entry were not source-verified in this lower-priority pass; no assertion that the entry is false. |  |
| nguyen2022fedbuff | UNVERIFIABLE | The author verification note is not independent evidence. Exact metadata for this unchanged entry were not source-verified in this lower-priority pass; no assertion that the entry is false. |  |
| reddi2021adaptive | UNVERIFIABLE | The author verification note is not independent evidence. Exact metadata for this unchanged entry were not source-verified in this lower-priority pass; no assertion that the entry is false. |  |
| jhunjhunwala2023fedexp | UNVERIFIABLE | The author verification note is not independent evidence. Exact metadata for this unchanged entry were not source-verified in this lower-priority pass; no assertion that the entry is false. |  |
| shen2025fedeve | UNVERIFIABLE | The author verification note is not independent evidence. Exact metadata for this unchanged entry were not source-verified in this lower-priority pass; no assertion that the entry is false. |  |
| li2020qffl | UNVERIFIABLE | The author verification note is not independent evidence. Exact metadata for this unchanged entry were not source-verified in this lower-priority pass; no assertion that the entry is false. |  |
| mohri2019afl | UNVERIFIABLE | The author verification note is not independent evidence. Exact metadata for this unchanged entry were not source-verified in this lower-priority pass; no assertion that the entry is false. |  |
| li2021term | UNVERIFIABLE | The author verification note is not independent evidence. Exact metadata for this unchanged entry were not source-verified in this lower-priority pass; no assertion that the entry is false. |  |
| hu2022fedmgda | UNVERIFIABLE | The author verification note is not independent evidence. Exact metadata for this unchanged entry were not source-verified in this lower-priority pass; no assertion that the entry is false. |  |
| zhang2023propfair | UNVERIFIABLE | The author verification note is not independent evidence. Exact metadata for this unchanged entry were not source-verified in this lower-priority pass; no assertion that the entry is false. |  |
| zhao2023aggregation | UNVERIFIABLE | The author verification note is not independent evidence. Exact metadata for this unchanged entry were not source-verified in this lower-priority pass; no assertion that the entry is false. |  |
| donahue2021modelsharing | CORRECT | AAAI2021 title/authors confirmed | https://ojs.aaai.org/index.php/AAAI/article/download/16669/16476 |
| donahue2021optimality | UNVERIFIABLE | The author verification note is not independent evidence. Exact metadata for this unchanged entry were not source-verified in this lower-priority pass; no assertion that the entry is false. |  |
| yin2018byzantine | UNVERIFIABLE | The author verification note is not independent evidence. Exact metadata for this unchanged entry were not source-verified in this lower-priority pass; no assertion that the entry is false. |  |
| blanchard2017krum | UNVERIFIABLE | The author verification note is not independent evidence. Exact metadata for this unchanged entry were not source-verified in this lower-priority pass; no assertion that the entry is false. |  |
| pillutla2022rfa | UNVERIFIABLE | The author verification note is not independent evidence. Exact metadata for this unchanged entry were not source-verified in this lower-priority pass; no assertion that the entry is false. |  |
| karimireddy2021cclip | UNVERIFIABLE | The author verification note is not independent evidence. Exact metadata for this unchanged entry were not source-verified in this lower-priority pass; no assertion that the entry is false. |  |
| dersimonian1986 | UNVERIFIABLE | The author verification note is not independent evidence. Exact metadata for this unchanged entry were not source-verified in this lower-priority pass; no assertion that the entry is false. |  |
| james1961 | UNVERIFIABLE | The author verification note is not independent evidence. Exact metadata for this unchanged entry were not source-verified in this lower-priority pass; no assertion that the entry is false. |  |
| efron1973 | UNVERIFIABLE | The author verification note is not independent evidence. Exact metadata for this unchanged entry were not source-verified in this lower-priority pass; no assertion that the entry is false. |  |
| feldman2012mta | UNVERIFIABLE | The author verification note is not independent evidence. Exact metadata for this unchanged entry were not source-verified in this lower-priority pass; no assertion that the entry is false. |  |
| kalman1960 | UNVERIFIABLE | The author verification note is not independent evidence. Exact metadata for this unchanged entry were not source-verified in this lower-priority pass; no assertion that the entry is false. |  |
| mehra1970 | UNVERIFIABLE | The author verification note is not independent evidence. Exact metadata for this unchanged entry were not source-verified in this lower-priority pass; no assertion that the entry is false. |  |
| alshedivat2021fedpa | UNVERIFIABLE | The author verification note is not independent evidence. Exact metadata for this unchanged entry were not source-verified in this lower-priority pass; no assertion that the entry is false. |  |
| kim2025fedhb | UNVERIFIABLE | The author verification note is not independent evidence. Exact metadata for this unchanged entry were not source-verified in this lower-priority pass; no assertion that the entry is false. |  |
| fiva2025 | CORRECT | All three full author names, title and2025 year match. | https://arxiv.org/abs/2508.09196 |
| beutel2020flower | UNVERIFIABLE | The author verification note is not independent evidence. Exact metadata for this unchanged entry were not source-verified in this lower-priority pass; no assertion that the entry is false. |  |
| ye2024openfedllm | UNVERIFIABLE | The author verification note is not independent evidence. Exact metadata for this unchanged entry were not source-verified in this lower-priority pass; no assertion that the entry is false. |  |
| kuang2024fsllm | CORRECT-BUT-IMPRECISE | Full title/first author verified against primary preprint. ACM DOI10.1145/3637528.3671573 returned403; KDD venue not independently authenticated here from publisher. | https://arxiv.org/abs/2309.00363 |

Additional prose citations (multivariate meta-analysis, Breiman–Freedman, Hastie, FedHera, LOGIT and abandoned idea comparisons) remain leads where the first audit lacked full source access. The new author verification note is useful provenance, not independent scientific verification. No assertion that these papers already prove the revised sequential theorem was established. API references: [Flower MetricRecord](https://flower.ai/docs/framework/ref-api/flwr.app.MetricRecord.html) and [PEFT LoRA](https://huggingface.co/docs/peft/en/package_reference/lora). Exact installed-version compatibility remains untested.
