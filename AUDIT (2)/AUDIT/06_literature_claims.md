# Literature and novelty audit

Primary sources checked on 2026-10-25. No inspected source was found to state the repository’s exact corrected static observation theorem as an FL theorem. That is a bounded search result, not certification of priority. The proposed sequential/all-rules theorem is invalid as written, so it cannot support the claimed novelty difference. Overall novelty risk is **high** for the mathematical formulas and at least **medium-high** for the scheduling recommendation.

| Paper | Verdict | Primary source and finding |
|---|---|---|
| EmbracingFL | CORRECT-BUT-IMPRECISE | [EmbracingFL](https://arxiv.org/html/2406.15125). The paper exists (2024 arXiv). Theorem 1 is an upper stationarity bound with the quoted 14/(3s) variance term. This is not an all-estimator lower bound. The separate journal/DOI metadata in research notes were not independently authenticated. |
| LEFF | CORRECT-BUT-IMPRECISE | [LEFF](https://papers.nips.cc/paper_files/paper/2025/file/972ce3dca0f2d4a6f4bffbec859dae78-Paper-Conference.pdf). Official NeurIPS 2025 paper exists. Theorem 1/Corollary 1 contain an upper stationarity floor with average model-approximation error, heterogeneity and stochastic noise. It explicitly discusses efficiency/error trade-offs; calling it no trade-off is too broad. |
| InCo | CORRECT-BUT-IMPRECISE | [InCo](https://arxiv.org/abs/2308.11464). Primary record confirms ICLR 2024 and intra-model cross-layer gradient mixing. This supports a mechanism distinction, not an exhaustive priority claim for missing-block prediction. |
| TimelyFL | CORRECT-BUT-IMPRECISE | [TimelyFL](https://arxiv.org/pdf/2304.06947). The CVPR2023 FedVision workshop paper exists. Algorithm3 sets epochs=max(floor((T-tcom)/tcmp),1) and depth ratio=min(T/(tcom+tcmp),1), confirming preference for full depth before reducing below one epoch. The method is experimentally tested; no theory or test should refer only to the isolated priority/crossover, not to the entire paper. |
| SA-FL | CORRECT-BUT-IMPRECISE | [SA-FL](https://proceedings.mlr.press/v235/yang24r.html). Official ICML 2024/PMLR235 record confirms title, authors and worst-case PAC unlearnability under incomplete client participation, with server assistance. Never-participating clients unlearnable needs the worst-case learning setting. |
| Every Parameter Matters | CORRECT | [Every Parameter Matters](https://proceedings.neurips.cc/paper_files/paper/2023/hash/526356453b7301c9b29aa0533f62bdef-Abstract-Conference.html). Official NeurIPS 2023 record describes convergence dependence on a minimum coverage index and model-reduction noise, consistent with the cited contrast. |
| FedRevive | CORRECT-BUT-IMPRECISE | [FedRevive](https://arxiv.org/abs/2511.00655). Primary record revised October2026 reports NeurIPS 2026 acceptance. It uses a meta-learned data-free generator and knowledge distillation to exploit stale asynchronous updates. That is related to function-space memory, but is not an identity with the repository permanent-departure/public-anchor mechanism. |
| DepthFL | UNVERIFIABLE | [DepthFL](https://openreview.net/references/pdf?id=EpICgSoo2J). An accessible primary manuscript describes depth-scaled models with knowledge distillation. The accepted-forum page returned a browser challenge; its final ICLR 2023 metadata and exact accepted version were not independently authenticated in this audit. |
| FedPLT | CORRECT-BUT-IMPRECISE | [FedPLT](https://arxiv.org/html/2605.02337). The May2026 primary manuscript exists and describes an extension of a PIMRC 2025 paper. Its cost model is full=(alpha+beta)tau P and partial=(alpha+beta r)tau P. This does not imply a universal two-to-one cost ratio; the full journal version is described as submitted. |
| Belkin–Hsu–Xu | CORRECT-BUT-IMPRECISE | [Belkin–Hsu–Xu](https://arxiv.org/pdf/1903.07571). The primary paper and SIAM2020 publication exist. Theorem 1 studies independent standard Gaussian features, independent positive-variance Gaussian response noise and minimum-norm least squares on a fixed subset of p features. The precise regime formulas are restated below. The repository ridge/centered-gradient implementation is outside a literal application. |
| Donahue–Kleinberg | CORRECT-BUT-IMPRECISE | [Donahue–Kleinberg](https://ojs.aaai.org/index.php/AAAI/article/download/16669/16476). The AAAI 2021 model-sharing paper exists and treats optimal personalized fine-grained sharing and coalition stability. Personalized utility conclusions do not transfer merely by voting the optimal models into one shared model. The separate NeurIPS 2021 optimality paper must not be conflated with it. |
| FedNova | CORRECT-BUT-IMPRECISE | [FedNova](https://arxiv.org/abs/2007.07481). Primary title/authors and objective-inconsistency/normalization mechanism agree; NeurIPS 2020 is supported by its proceedings context. Its normalization analysis does not by itself establish universal dropout robustness or a coverage-history floor. |
| MIFA | CORRECT-BUT-IMPRECISE | [MIFA](https://arxiv.org/abs/2106.04159). Primary paper exists and studies memory-based federated learning with device unavailability. This is relevant to stale-report reuse. It is not proof that CHORUS dominates it under nonlinear training or that all memory policies keep the claimed sequential floor. |
| FedVARP | CORRECT | [FedVARP](https://proceedings.mlr.press/v180/jhunjhunwala22a.html). Official UAI 2022/PMLR180 record confirms title/authors and server-side variance reduction for partial client participation. This supports the cited control-variate relationship. |
| FFA-LoRA | CORRECT-BUT-IMPRECISE | [FFA-LoRA](https://arxiv.org/abs/2403.12313). Primary record confirms ICLR 2024, Youbang Sun et al., freezing initially nonzero A and training zero-initialized B. Shared gradient-SVD initialization is a repository variant; exact aggregation does not guarantee equal accuracy. |

## Belkin–Hsu–Xu Theorem 1: mathematical statement in audit notation

For n independent samples, x~N(0,I_D), y=x^T beta+sigma epsilon with epsilon~N(0,1) independent and sigma>0, retain a fixed p-coordinate subset T and fit the minimum-norm least-squares predictor. Set q=||beta_(T complement)||²+sigma². The independent-test prediction risk is q[1+p/(n-p-1)] when p<=n-2; it is infinite for n-1<=p<=n+1; and is ||beta_T||²(1-n/p)+q[1+n/(p-n-1)] when p>=n+2. This is a mathematical restatement, not a verbatim quotation. [Primary theorem](https://arxiv.org/pdf/1903.07571).

The repository reduction takes all r whitened predictor coordinates and sums this scalar-response result over response coordinates. The independent Wishart derivation and numerical checks are in A07-P7.4. Estimating centering, adding ridge, using correlated fitting clients or reusing noisy offsets changes the problem. A positive residual variance is needed for the divergent expected risk. The population inequality R²>r/(n-1) is an immediate rearrangement; low-medium novelty risk for that rearrangement is too optimistic.

## API sources

[Flower Strategy](https://flower.ai/docs/framework/1.27/en/ref-api/flwr.serverapp.strategy.Strategy.html) documents the Message-API strategy/start structure and 3600-second default timeout. [MetricRecord](https://flower.ai/docs/framework/ref-api/flwr.app.MetricRecord.html) accepts int/float values or their lists; string block names belong in configuration metadata. The latest opened page displayed v1.40.x, so the repository’s historical v1.41.x check is unverified. [PEFT LoraConfig](https://huggingface.co/docs/peft/en/package_reference/lora) documents module suffix matching and Conv1D orientation. No installed Flower deployment or pinned-version integration test was executed.

## Additional NOVELTY rows

| Claim group | Verdict | Scope/replacement |
|---|---|---|
| Multivariate meta-analysis: Riley2009, Jackson2011/2017, Copas2018; co-kriging | UNVERIFIABLE | The exact bibliographic entries and specific passages were not independently opened. Gaussian conditioning itself is derived in the ledger. Replacement: “Borrowing uses classical conditional prediction; these additional citations require source-level verification.” |
| Breiman–Freedman1983; Hastie et al.2022 | UNVERIFIABLE | The exact formula attribution to these additional sources was not checked; Belkin–Hsu–Xu was checked. Replacement: “The verified exact risk source here is Belkin–Hsu–Xu Theorem 1.” |
| FedHera; LOGIT | UNVERIFIABLE | Repository itself marks inaccessible sources; no reliable full-text check established. Replacement: “These are unverified leads and cannot support a novelty clearance.” |
| CROWD; FedAR; FedEcho; FedPAC; Fed-pilot; ZorBA; Cummings caps; payments/strategyproof and un-preconditioning citations | UNVERIFIABLE | Exact equivalence claims and metadata for these lower-priority killed ideas were not independently established. Replacement: “These are related-work leads for abandoned ideas, not verified equivalence or priority conclusions.” |
| No prior equal-compute test or coverage floor exists | UNVERIFIABLE | A finite search cannot establish absence. Replacement: “No exact match was identified among the sources inspected in this audit; classical formulas and TimelyFL’s depth priority materially constrain novelty.” |

## Bibliography metadata inventory

Each .bib entry has a verdict in bibliography_inventory.csv/json. CORRECT entries below mean checked title/year/venue at the indicated primary source; unverified entries are not alleged to be false. Titles and author lists containing “others” are intentionally incomplete. The key mathematical recent papers (including Belkin–Hsu–Xu and the coverage-prior comparisons) are discussed outside references.bib and should be added before submission.

| Key | Verdict | Evidence |
|---|---|---|
| zhang2024fedit | CORRECT-BUT-IMPRECISE | Primary title/Jianyi Zhang/year of revision confirmed; ICASSP venue not independently authenticated |
| sun2024ffalora | CORRECT | ICLR 2024 title, authors, year confirmed |
| wang2024flora | UNVERIFIABLE | This entry was inventoried but its exact title/authors/year/venue were not independently source-checked within the lower-priority literature pass. |
| singhal2025fedex | UNVERIFIABLE | This entry was inventoried but its exact title/authors/year/venue were not independently source-checked within the lower-priority literature pass. |
| bian2025lorafair | UNVERIFIABLE | This entry was inventoried but its exact title/authors/year/venue were not independently source-checked within the lower-priority literature pass. |
| guo2025fedsalora | UNVERIFIABLE | This entry was inventoried but its exact title/authors/year/venue were not independently source-checked within the lower-priority literature pass. |
| chen2025rolora | UNVERIFIABLE | This entry was inventoried but its exact title/authors/year/venue were not independently source-checked within the lower-priority literature pass. |
| singhal2025fedsb | UNVERIFIABLE | This entry was inventoried but its exact title/authors/year/venue were not independently source-checked within the lower-priority literature pass. |
| huang2026sfedlora | UNVERIFIABLE | This entry was inventoried but its exact title/authors/year/venue were not independently source-checked within the lower-priority literature pass. |
| jeon2026fedpalora | UNVERIFIABLE | This entry was inventoried but its exact title/authors/year/venue were not independently source-checked within the lower-priority literature pass. |
| zhang2026fedplora | UNVERIFIABLE | This entry was inventoried but its exact title/authors/year/venue were not independently source-checked within the lower-priority literature pass. |
| cho2024hetlora | UNVERIFIABLE | This entry was inventoried but its exact title/authors/year/venue were not independently source-checked within the lower-priority literature pass. |
| bai2024flexlora | UNVERIFIABLE | This entry was inventoried but its exact title/authors/year/venue were not independently source-checked within the lower-priority literature pass. |
| babakniya2023slora | UNVERIFIABLE | This entry was inventoried but its exact title/authors/year/venue were not independently source-checked within the lower-priority literature pass. |
| fedlodrop2025 | UNVERIFIABLE | This entry was inventoried but its exact title/authors/year/venue were not independently source-checked within the lower-priority literature pass. |
| survey2025fedft | UNVERIFIABLE | This entry was inventoried but its exact title/authors/year/venue were not independently source-checked within the lower-priority literature pass. |
| yang2025fedlorasurvey | UNVERIFIABLE | This entry was inventoried but its exact title/authors/year/venue were not independently source-checked within the lower-priority literature pass. |
| hu2022lora | UNVERIFIABLE | This entry was inventoried but its exact title/authors/year/venue were not independently source-checked within the lower-priority literature pass. |
| kalajdzievski2023rslora | UNVERIFIABLE | This entry was inventoried but its exact title/authors/year/venue were not independently source-checked within the lower-priority literature pass. |
| hayou2024loraplus | UNVERIFIABLE | This entry was inventoried but its exact title/authors/year/venue were not independently source-checked within the lower-priority literature pass. |
| liu2024dora | UNVERIFIABLE | This entry was inventoried but its exact title/authors/year/venue were not independently source-checked within the lower-priority literature pass. |
| zhang2023adalora | UNVERIFIABLE | This entry was inventoried but its exact title/authors/year/venue were not independently source-checked within the lower-priority literature pass. |
| meng2024pissa | UNVERIFIABLE | This entry was inventoried but its exact title/authors/year/venue were not independently source-checked within the lower-priority literature pass. |
| kopiczko2024vera | UNVERIFIABLE | This entry was inventoried but its exact title/authors/year/venue were not independently source-checked within the lower-priority literature pass. |
| balazy2025loraxs | UNVERIFIABLE | This entry was inventoried but its exact title/authors/year/venue were not independently source-checked within the lower-priority literature pass. |
| ponkshe2024lorasb | UNVERIFIABLE | This entry was inventoried but its exact title/authors/year/venue were not independently source-checked within the lower-priority literature pass. |
| diao2021heterofl | UNVERIFIABLE | This entry was inventoried but its exact title/authors/year/venue were not independently source-checked within the lower-priority literature pass. |
| horvath2021fjord | UNVERIFIABLE | This entry was inventoried but its exact title/authors/year/venue were not independently source-checked within the lower-priority literature pass. |
| alam2022fedrolex | UNVERIFIABLE | This entry was inventoried but its exact title/authors/year/venue were not independently source-checked within the lower-priority literature pass. |
| su2024fedra | UNVERIFIABLE | This entry was inventoried but its exact title/authors/year/venue were not independently source-checked within the lower-priority literature pass. |
| fedpilot2024 | UNVERIFIABLE | This entry was inventoried but its exact title/authors/year/venue were not independently source-checked within the lower-priority literature pass. |
| malladi2023mezo | UNVERIFIABLE | This entry was inventoried but its exact title/authors/year/venue were not independently source-checked within the lower-priority literature pass. |
| qin2024fedkseed | UNVERIFIABLE | This entry was inventoried but its exact title/authors/year/venue were not independently source-checked within the lower-priority literature pass. |
| xu2024fwdllm | UNVERIFIABLE | This entry was inventoried but its exact title/authors/year/venue were not independently source-checked within the lower-priority literature pass. |
| panchal2024spry | UNVERIFIABLE | This entry was inventoried but its exact title/authors/year/venue were not independently source-checked within the lower-priority literature pass. |
| zorba2026 | UNVERIFIABLE | This entry was inventoried but its exact title/authors/year/venue were not independently source-checked within the lower-priority literature pass. |
| mcmahan2017fedavg | UNVERIFIABLE | This entry was inventoried but its exact title/authors/year/venue were not independently source-checked within the lower-priority literature pass. |
| li2020fedprox | UNVERIFIABLE | This entry was inventoried but its exact title/authors/year/venue were not independently source-checked within the lower-priority literature pass. |
| karimireddy2020scaffold | UNVERIFIABLE | This entry was inventoried but its exact title/authors/year/venue were not independently source-checked within the lower-priority literature pass. |
| wang2020fednova | CORRECT | Official NeurIPS 2020 proceedings confirms title, authors and venue/year |
| gu2021mifa | CORRECT | Official NeurIPS 2021 proceedings confirms title, authors and venue/year |
| jhunjhunwala2022fedvarp | CORRECT | UAI 2022, volume180 confirmed |
| wang2024fedau | UNVERIFIABLE | This entry was inventoried but its exact title/authors/year/venue were not independently source-checked within the lower-priority literature pass. |
| nguyen2022fedbuff | UNVERIFIABLE | This entry was inventoried but its exact title/authors/year/venue were not independently source-checked within the lower-priority literature pass. |
| reddi2021adaptive | UNVERIFIABLE | This entry was inventoried but its exact title/authors/year/venue were not independently source-checked within the lower-priority literature pass. |
| jhunjhunwala2023fedexp | UNVERIFIABLE | This entry was inventoried but its exact title/authors/year/venue were not independently source-checked within the lower-priority literature pass. |
| shen2025fedeve | UNVERIFIABLE | This entry was inventoried but its exact title/authors/year/venue were not independently source-checked within the lower-priority literature pass. |
| li2020qffl | UNVERIFIABLE | This entry was inventoried but its exact title/authors/year/venue were not independently source-checked within the lower-priority literature pass. |
| mohri2019afl | UNVERIFIABLE | This entry was inventoried but its exact title/authors/year/venue were not independently source-checked within the lower-priority literature pass. |
| li2021term | UNVERIFIABLE | This entry was inventoried but its exact title/authors/year/venue were not independently source-checked within the lower-priority literature pass. |
| hu2022fedmgda | UNVERIFIABLE | This entry was inventoried but its exact title/authors/year/venue were not independently source-checked within the lower-priority literature pass. |
| zhang2023propfair | UNVERIFIABLE | This entry was inventoried but its exact title/authors/year/venue were not independently source-checked within the lower-priority literature pass. |
| zhao2023aggregation | UNVERIFIABLE | This entry was inventoried but its exact title/authors/year/venue were not independently source-checked within the lower-priority literature pass. |
| donahue2021modelsharing | CORRECT | AAAI 2021 title/authors confirmed |
| donahue2021optimality | UNVERIFIABLE | This entry was inventoried but its exact title/authors/year/venue were not independently source-checked within the lower-priority literature pass. |
| yin2018byzantine | UNVERIFIABLE | This entry was inventoried but its exact title/authors/year/venue were not independently source-checked within the lower-priority literature pass. |
| blanchard2017krum | UNVERIFIABLE | This entry was inventoried but its exact title/authors/year/venue were not independently source-checked within the lower-priority literature pass. |
| pillutla2022rfa | UNVERIFIABLE | This entry was inventoried but its exact title/authors/year/venue were not independently source-checked within the lower-priority literature pass. |
| karimireddy2021cclip | UNVERIFIABLE | This entry was inventoried but its exact title/authors/year/venue were not independently source-checked within the lower-priority literature pass. |
| dersimonian1986 | UNVERIFIABLE | This entry was inventoried but its exact title/authors/year/venue were not independently source-checked within the lower-priority literature pass. |
| james1961 | UNVERIFIABLE | This entry was inventoried but its exact title/authors/year/venue were not independently source-checked within the lower-priority literature pass. |
| efron1973 | UNVERIFIABLE | This entry was inventoried but its exact title/authors/year/venue were not independently source-checked within the lower-priority literature pass. |
| feldman2012mta | UNVERIFIABLE | This entry was inventoried but its exact title/authors/year/venue were not independently source-checked within the lower-priority literature pass. |
| kalman1960 | UNVERIFIABLE | This entry was inventoried but its exact title/authors/year/venue were not independently source-checked within the lower-priority literature pass. |
| mehra1970 | UNVERIFIABLE | This entry was inventoried but its exact title/authors/year/venue were not independently source-checked within the lower-priority literature pass. |
| alshedivat2021fedpa | UNVERIFIABLE | This entry was inventoried but its exact title/authors/year/venue were not independently source-checked within the lower-priority literature pass. |
| kim2025fedhb | UNVERIFIABLE | This entry was inventoried but its exact title/authors/year/venue were not independently source-checked within the lower-priority literature pass. |
| fiva2025 | UNVERIFIABLE | This entry was inventoried but its exact title/authors/year/venue were not independently source-checked within the lower-priority literature pass. |
| beutel2020flower | UNVERIFIABLE | This entry was inventoried but its exact title/authors/year/venue were not independently source-checked within the lower-priority literature pass. |
| ye2024openfedllm | UNVERIFIABLE | This entry was inventoried but its exact title/authors/year/venue were not independently source-checked within the lower-priority literature pass. |
| kuang2024fsllm | UNVERIFIABLE | This entry was inventoried but its exact title/authors/year/venue were not independently source-checked within the lower-priority literature pass. |
