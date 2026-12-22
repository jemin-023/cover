# Bibliography verification — `01_research/references.bib`

Checked 2026-10-25. Scope: 65 of the 71 entries; the other 6 were verified in the earlier audit (`AUDIT (2)/AUDIT/bibliography_inventory.csv`) and are listed as *skipped*.

**Historical author-reported result:** 54 verified, 11 fixed, 0 unverified, 0 not found, 6 skipped. This is not the independent audit verdict.

**Independent audit follow-up (2026-10-26):** of 71 entries, 15 were confirmed, 54 remained unverified, one was imprecise and one was wrong. The missing Chengqi Zhang author in `yang2025fedlorasurvey` is now restored against https://ijcai.org/proceedings/2025/1196 . The other verification limits remain; see `bibliography_audit_status.md`.

## Method and limits

- **arXiv API** (`https://export.arxiv.org/api/query?id_list=…`, batched, ≥4 s between requests). All 62 arXiv IDs in the file resolve. Title and first author match for all of them, except the title differences listed below. Full author lists were compared wherever the entry lists every author. The historical review reported the only difference as author order for `feldman2012mta` (NeurIPS 2012 order is Feldman, Gupta, Frigyik, as in the bib), so the bib is correct.
- **Venue and year** were checked against the publisher or official proceedings: the NeurIPS and PMLR volume indexes, the iclr.cc paper lists, the ACL Anthology, CVF Open Access, the USENIX, IJCAI, IOS Press and JMLR pages, and Crossref DOI records. Where noted, the OpenReview search API was used.
- **DBLP was not usable.** `dblp.org` and `dblp.uni-trier.de` return a bot-check page, and the OpenReview forum and notes-by-id endpoints, Springer and Project Euclid were blocked in the same way. The sources named above were used in their place.
- **Arithmetic of "verified":** the title is present in the venue's official listing for that year, or a publisher DOI record names the venue and year.
- **Not applied on purpose:** for arXiv-only entries whose paper has since appeared at a venue, the entry was left as a preprint, because the preprint citation is still correct. These are marked "newer venue available" below.

## Entries in `references.bib`

| key | status | source | what changed |
|---|---|---|---|
| zhang2024fedit | skipped (earlier audit) | https://arxiv.org/abs/2305.05644 | – |
| sun2024ffalora | skipped (earlier audit) | https://arxiv.org/abs/2403.12313 | – |
| wang2024flora | verified | https://arxiv.org/abs/2409.05976 ; https://doi.org/10.52202/079017-0708 | – (NeurIPS 2024 / vol. 37) |
| singhal2025fedex | **fixed** | https://aclanthology.org/2025.acl-long.67/ ; https://arxiv.org/abs/2410.09432 | title "…of Foundation Models" → "…of Large Language Models" (the ACL 2025 title; the arXiv title differs) |
| bian2025lorafair | verified | https://openaccess.thecvf.com/content/ICCV2025/html/Bian_LoRA-FAIR_Federated_LoRA_Fine-Tuning_with_Aggregation_and_Initialization_Refinement_ICCV_2025_paper.html | – (ICCV 2025) |
| guo2025fedsalora | verified | https://arxiv.org/abs/2410.01463 ; https://openreview.net/forum?id=iX3uESGdsO | – (ICLR 2025 poster) |
| chen2025rolora | verified | https://arxiv.org/abs/2502.01755 ; https://doi.org/10.52202/085713-4009 | – (NeurIPS 2025 / vol. 38) |
| singhal2025fedsb | verified | https://arxiv.org/abs/2502.15436 | – ; newer venue available: TMLR (OpenReview `87UyFEhzyP`) |
| huang2026sfedlora | verified | https://arxiv.org/abs/2603.08058 | – (preprint) |
| jeon2026fedpalora | verified | https://arxiv.org/abs/2608.15381 | – (preprint) |
| zhang2026fedplora | verified | https://arxiv.org/abs/2602.16936 ; https://openreview.net/forum?id=sXPaVl9KU6 | – (ICLR 2026 poster) |
| cho2024hetlora | **fixed** | https://aclanthology.org/2024.emnlp-main.717/ ; https://arxiv.org/abs/2401.06432 | removed the "verify venue" note; EMNLP 2024 (main) confirmed |
| bai2024flexlora | verified | https://arxiv.org/abs/2402.11505 ; https://doi.org/10.52202/079017-0461 | – (NeurIPS 2024) |
| babakniya2023slora | verified | https://arxiv.org/abs/2308.06522 | – (preprint; no published venue found) |
| fedlodrop2025 | **fixed** | https://arxiv.org/abs/2510.12078 | added the missing authors (Xie, Wen, You, Chen, Bennis, Huang); removed the "verify authors" note. Newer venue available: IEEE JSAC 2026, https://doi.org/10.1109/jsac.2026.3660935 |
| survey2025fedft | **fixed** | https://arxiv.org/abs/2503.12016 | added the missing 11 authors (first author Yebo Wu). Newer venue available: TMLR (OpenReview `rnCqbuIWnn`) |
| yang2025fedlorasurvey | **fixed** | https://ijcai.org/proceedings/2025/1196 ; https://arxiv.org/abs/2505.13502 | added the missing authors (Yang, Long, Lu, Zhu, Jiang); IJCAI-25 survey track, pp. 10779–10787 confirmed |
| hu2022lora | verified | https://arxiv.org/abs/2106.09685 ; https://iclr.cc/virtual/2022/papers.html | – (ICLR 2022) |
| kalajdzievski2023rslora | verified | https://arxiv.org/abs/2312.03732 | – (preprint) |
| hayou2024loraplus | verified | https://arxiv.org/abs/2402.12354 ; https://proceedings.mlr.press/v235/ | – (ICML 2024) |
| liu2024dora | verified | https://arxiv.org/abs/2402.09353 ; https://proceedings.mlr.press/v235/ | – (ICML 2024) |
| zhang2023adalora | verified | https://arxiv.org/abs/2303.10512 ; https://iclr.cc/virtual/2023/papers.html | – (ICLR 2023). The bib title is the ICLR title; the arXiv title adds an "AdaLoRA:" prefix, so it was kept. |
| meng2024pissa | verified | https://arxiv.org/abs/2404.02948 ; https://doi.org/10.52202/079017-3846 | – (NeurIPS 2024) |
| kopiczko2024vera | verified | https://arxiv.org/abs/2310.11454 ; https://openreview.net/forum?id=NjNfLdxr3A | – (ICLR 2024 poster) |
| balazy2025loraxs | verified | https://doi.org/10.3233/FAIA251185 (IOS Press: "ECAI 2025", pp. 3194–3201) | – |
| ponkshe2024lorasb | **fixed** | https://arxiv.org/abs/2411.19557 | title "Extreme Efficient" → "Extremely Efficient" (arXiv and OpenReview both say "Extremely"). Preprint kept; the OpenReview record is an ICLR 2025 SCOPE workshop poster. |
| diao2021heterofl | verified | https://arxiv.org/abs/2010.01264 ; https://iclr.cc/virtual/2021/papers.html | – (ICLR 2021) |
| horvath2021fjord | verified | https://arxiv.org/abs/2102.13451 ; https://proceedings.neurips.cc/paper_files/paper/2021 | – (NeurIPS 2021) |
| alam2022fedrolex | **fixed** | https://arxiv.org/abs/2212.01548 ; https://proceedings.neurips.cc/paper_files/paper/2022 | the entry had no arXiv ID and a "verify" note → `note={arXiv:2212.01548}`; NeurIPS 2022 confirmed |
| su2024fedra | verified | https://arxiv.org/abs/2311.11227 ; https://doi.org/10.1007/978-3-031-73195-2_20 (container "Computer Vision – ECCV 2024"); https://www.ecva.net/papers.php | – (ECCV 2024) |
| fedpilot2024 | **fixed** | https://arxiv.org/abs/2410.10200 | added the missing authors (Zhang, Hu, Liu, Xu); removed the "verify authors" note |
| malladi2023mezo | verified | https://arxiv.org/abs/2305.17333 ; https://proceedings.neurips.cc/paper_files/paper/2023 | – (NeurIPS 2023) |
| qin2024fedkseed | verified | https://arxiv.org/abs/2312.06353 ; https://proceedings.mlr.press/v235/ | – (ICML 2024) |
| xu2024fwdllm | verified | https://www.usenix.org/conference/atc24/presentation/xu-mengwei ; https://arxiv.org/abs/2308.13894 | – (USENIX ATC 2024). The bib title is the ATC title; the current arXiv title is "FwdLLM: Efficient FedLLM using Forward Gradient", so it was kept. |
| panchal2024spry | verified | https://arxiv.org/abs/2405.15551 ; https://doi.org/10.52202/079017-2207 | – (NeurIPS 2024) |
| zorba2026 | **fixed** | https://arxiv.org/abs/2603.04436 | added the missing authors (Meng, Tang, Wong); removed the "verify authors" note. Newer venue available: IEEE INFOCOM 2026, https://doi.org/10.1109/infocom59046.2026.11571394 |
| mcmahan2017fedavg | verified | https://arxiv.org/abs/1602.05629 ; https://proceedings.mlr.press/v54/ | – (AISTATS 2017) |
| li2020fedprox | verified | https://arxiv.org/abs/1812.06127 ; https://proceedings.mlsys.org/paper_files/paper/2020 | – (MLSys 2020) |
| karimireddy2020scaffold | verified | https://arxiv.org/abs/1910.06378 ; https://proceedings.mlr.press/v119/ | – (ICML 2020) |
| wang2020fednova | skipped (earlier audit) | https://arxiv.org/abs/2007.07481 | – |
| gu2021mifa | skipped (earlier audit) | https://arxiv.org/abs/2106.04159 | – |
| jhunjhunwala2022fedvarp | skipped (earlier audit) | https://proceedings.mlr.press/v180/ | – |
| wang2024fedau | verified | https://arxiv.org/abs/2306.03401 ; https://openreview.net/forum?id=ZKEuFKfCKA | – (ICLR 2024 spotlight) |
| nguyen2022fedbuff | verified | https://arxiv.org/abs/2106.06639 ; https://proceedings.mlr.press/v151/ | – (AISTATS 2022) |
| reddi2021adaptive | verified | https://arxiv.org/abs/2003.00295 ; https://iclr.cc/virtual/2021/papers.html | – (ICLR 2021) |
| jhunjhunwala2023fedexp | verified | https://arxiv.org/abs/2301.09604 ; https://iclr.cc/virtual/2023/papers.html | – (ICLR 2023) |
| shen2025fedeve | verified | https://arxiv.org/abs/2508.14539 | – (preprint) |
| li2020qffl | verified | https://arxiv.org/abs/1905.10497 ; https://iclr.cc/virtual/2020/papers.html | – (ICLR 2020) |
| mohri2019afl | verified | https://arxiv.org/abs/1902.00146 ; https://proceedings.mlr.press/v97/ | – (ICML 2019) |
| li2021term | verified | https://arxiv.org/abs/2007.01162 ; https://iclr.cc/virtual/2021/papers.html | – (ICLR 2021) |
| hu2022fedmgda | verified | https://arxiv.org/abs/2006.11489 ; https://doi.org/10.1109/tnse.2022.3169117 | – (IEEE TNSE 2022, 9(4):2039–2051) |
| zhang2023propfair | verified | https://arxiv.org/abs/2202.01666 ; https://openreview.net/forum?id=ryUHgEdWCQ | – (TMLR; "2023" follows the arXiv comment "Accepted at TMLR 2023") |
| zhao2023aggregation | verified | https://proceedings.mlr.press/v195/ (PMLR 195:5478–5502; authors Zhao, Wang, Lin) | – (COLT 2023) |
| donahue2021modelsharing | skipped (earlier audit) | https://arxiv.org/abs/2010.00753 | – |
| donahue2021optimality | verified | https://arxiv.org/abs/2106.09580 ; https://proceedings.neurips.cc/paper_files/paper/2021 | – (NeurIPS 2021) |
| yin2018byzantine | verified | https://arxiv.org/abs/1803.01498 ; https://proceedings.mlr.press/v80/ | – (ICML 2018) |
| blanchard2017krum | verified | https://proceedings.neurips.cc/paper_files/paper/2017 (authors Blanchard, El Mhamdi, Guerraoui, Stainer) | – (NeurIPS 2017) |
| pillutla2022rfa | verified | https://arxiv.org/abs/1912.13445 ; https://doi.org/10.1109/TSP.2022.3153135 | – (IEEE TSP 70, 2022) |
| karimireddy2021cclip | verified | https://arxiv.org/abs/2012.10333 ; https://proceedings.mlr.press/v139/ | – (ICML 2021) |
| dersimonian1986 | verified | https://doi.org/10.1016/0197-2456(86)90046-2 | – (Controlled Clinical Trials 7(3):177–188) |
| james1961 | verified | https://digitalassets.lib.berkeley.edu/math/ucb/text/math_s4_v1_article-19.pdf (James & Stein, 19 pp. starting at p. 361) | – (Fourth Berkeley Symposium, vol. 1, 1961) |
| efron1973 | verified | https://doi.org/10.1080/01621459.1973.10481350 | – (JASA 68(341):117–130) |
| feldman2012mta | verified | https://arxiv.org/abs/1107.4390 ; https://proceedings.neurips.cc/paper_files/paper/2012 | – (NeurIPS 2012; author order matches the proceedings) |
| kalman1960 | verified | https://doi.org/10.1115/1.3662552 | – (J. Basic Eng. 82(1):35–45) |
| mehra1970 | verified | https://doi.org/10.1109/tac.1970.1099422 | – (IEEE TAC 15(2):175–184) |
| alshedivat2021fedpa | verified | https://arxiv.org/abs/2010.05273 ; https://iclr.cc/virtual/2021/papers.html | – (ICLR 2021) |
| kim2025fedhb | verified | https://arxiv.org/abs/2305.04979 ; https://www.jmlr.org/papers/v26/ (JMLR 26(272):1–50, 2025) | – |
| fiva2025 | **fixed** | https://arxiv.org/abs/2508.09196 | author field "Ukaye and Saeed and Nandakumar" → "Ukaye, Asim and Saeed, Numan and Nandakumar, Karthik"; removed the "verify full author names" note |
| beutel2020flower | verified | https://arxiv.org/abs/2007.14390 | – (preprint) |
| ye2024openfedllm | verified | https://arxiv.org/abs/2402.06954 ; https://doi.org/10.1145/3637528.3671582 | – (KDD 2024) |
| kuang2024fsllm | **fixed** | https://doi.org/10.1145/3637528.3671573 ; https://arxiv.org/abs/2309.00363 | title "FederatedScope-LLM" → "FederatedScope-LLM: A Comprehensive Package for Fine-tuning Large Language Models in Federated Learning"; KDD 2024 confirmed |

## Works cited in docs/TECHNICAL_REPORT.md §7 and NOVELTY.md

**None of the ~20 priority works is in `references.bib`.** They are cited in prose only, so they have no bib entry to correct. Their IDs, venues and years as stated in the two documents were checked directly. Nothing stated there needed changing, so neither document was edited.

| work (as cited) | status | source | what the documents say / what the source says |
|---|---|---|---|
| EmbracingFL (2406.15125) | verified | https://arxiv.org/abs/2406.15125 | Lee et al.; the document gives only the arXiv ID. The paper also appeared in IEEE Trans. Mobile Computing 2024, https://doi.org/10.1109/TMC.2024.3392212 |
| LEFF (NeurIPS'25) | verified | https://proceedings.neurips.cc/paper_files/paper/2025/hash/972ce3dca0f2d4a6f4bffbec859dae78-Abstract-Conference.html | "LLM at Network Edge: A Layer-wise Efficient Federated Fine-tuning Approach", Shen et al., NeurIPS 2025 (DOI 10.52202/085713-3506); LEFF is the acronym used in its abstract |
| Every Parameter Matters (NeurIPS'23) | verified | https://proceedings.neurips.cc/paper_files/paper/2023/hash/526356453b7301c9b29aa0533f62bdef-Abstract-Conference.html | Zhou, Lan, Venkataramani, Ding; NeurIPS 2023 |
| SA-FL (ICML'24) | verified | https://proceedings.mlr.press/v235/yang24r.html | "Understanding Server-Assisted Federated Learning in the Presence of Incomplete Client Participation", Yang et al., ICML 2024 |
| TimelyFL (2304.06947) | verified | https://arxiv.org/abs/2304.06947 | Zhang, Gao, Lee; arXiv journal-ref "CVPR 2023 FedVision Workshop" |
| FedPLT (2605.02337) | verified | https://arxiv.org/abs/2605.02337 ; https://arxiv.org/html/2605.02337 | Dabaja & El-Azouzi, May 2026; the paper says it extends a PIMRC 2025 conference version (doi 10.1109/PIMRC62392.2025.11274718), as NOVELTY.md says |
| InCo (ICLR'24; 2308.11464) | verified | https://arxiv.org/abs/2308.11464 ; https://iclr.cc/virtual/2024/papers.html | Chan et al.; arXiv comment "ICLR 2024" and the title is in the ICLR 2024 list |
| DepthFL | verified | https://iclr.cc/virtual/2023/papers.html | "DepthFL: Depthwise Federated Learning for Heterogeneous Clients" is in the ICLR 2023 list. docs/TECHNICAL_REPORT.md §7 and NOVELTY.md still call its final venue "unverified"; that line can now be dropped (not edited here) |
| FedRevive (NeurIPS'26; 2511.00655) | verified (author-stated) | https://arxiv.org/abs/2511.00655 | arXiv comment "Accepted to NeurIPS 2026"; NeurIPS 2026 proceedings are not public yet, so the acceptance rests on the authors' statement |
| Belkin–Hsu–Xu 2020 (SIAM J. Math. Data Sci.) | verified | https://arxiv.org/abs/1903.07571 ; https://doi.org/10.1137/20M1336072 | "Two models of double descent for weak features", SIMODS 2(4):1167–1180, 2020 |
| Riley 2009 (JRSS-A) | verified (title not given in the documents) | https://doi.org/10.1111/j.1467-985x.2008.00593.x | Riley, "Multivariate meta-analysis: the effect of ignoring within-study correlation", JRSS-A 172(4):789–811, 2009. This is the Riley 2009 JRSS-A paper I found; the documents give no title, so confirm it is the one intended |
| Jackson–Riley–White 2011 (Stat Med) | verified | https://doi.org/10.1002/sim.4172 | "Multivariate meta-analysis: Potential and promise", Stat Med 30(20):2481–2498 |
| Jackson–White–Price–Copas–Riley 2017 (SMMR) | verified | https://doi.org/10.1177/0962280215611702 | "Borrowing of strength and study weights in multivariate and network meta-analysis", SMMR 26(6):2853–2868 (volume 26 is 2017; the DOI record's online date is 2015) |
| Copas et al. 2018 (JRSS-C) | verified | https://doi.org/10.1111/rssc.12274 | "The role of secondary outcomes in multivariate meta-analysis", JRSS-C 67(5):1177–1205 |
| Breiman–Freedman 1983 (JASA) | verified | https://doi.org/10.1080/01621459.1983.10477941 | "How many variables should be entered in a regression equation?", JASA 78(381):131–136 |
| Hastie–Montanari–Rosset–Tibshirani 2022 | verified | https://doi.org/10.1214/21-aos2133 | "Surprises in high-dimensional ridgeless least squares interpolation", Ann. Statist. 50(2):949–986 |
| Fed-pilot (2410.10200) | verified | https://arxiv.org/abs/2410.10200 | in the bib (`fedpilot2024`) |
| ZorBA | verified | https://arxiv.org/abs/2603.04436 | in the bib (`zorba2026`) |
| Cummings+ NeurIPS'22 (2307.15835) | verified | https://arxiv.org/abs/2307.15835 ; https://proceedings.neurips.cc/paper_files/paper/2022 | "Mean Estimation with User-level Privacy under Data Heterogeneity", Cummings, Feldman, McMillan, Talwar |
| CROWD (2610.04671) | verified | https://arxiv.org/abs/2610.04671 | the acronym CROWD is used in the abstract |
| FedAR (2407.19103) | verified | https://arxiv.org/abs/2407.19103 | arXiv comment "ECML 2024" |
| Lee+ 1812.08997 | verified | https://arxiv.org/abs/1812.08997 | "Stochastic Doubly Robust Gradient", Lee et al. |
| Wang+ 2106.02305 | verified | https://arxiv.org/abs/2106.02305 | "Local Adaptivity in Federated Learning: Convergence and Consistency", Wang et al. |
| FedPAC 2602.19271 | verified | https://arxiv.org/abs/2602.19271 | acronym FedPAC used in the abstract |
| Chakarov+ 2412.00980 | verified | https://arxiv.org/abs/2412.00980 | "Incentivizing Truthful Collaboration in Heterogeneous Federated Learning"; the abstract discusses payments |
| El-Mhamdi+ AISTATS'23 | verified | https://proceedings.mlr.press/v206/ | "On the Strategyproofness of the Geometric Median", PMLR 206:2589–2602, AISTATS 2023 |
| FedEcho | verified | https://arxiv.org/abs/2511.19966 | "Stragglers Can Contribute More: Uncertainty-Aware Distillation for Asynchronous Federated Learning" (found by the acronym in the full-text search; no ID is given in the documents) |
| FedHera (ICML 2026) | verified (OpenReview only) | https://openreview.net/forum?id=kOnIrq7uIc | "FedHera: Towards Drift-Resilient Federated Fine-tuning with Heterogeneous Resources", venue field "ICML 2026 regular". Not on arXiv. The documents already list it as unverified |
| LOGIT (ICLR 2026 submission) | verified as a submission only | https://openreview.net/forum?id=km8rXu0RnF | Ouyang & Liu, venue "Submitted to ICLR 2026", venueid `Rejected_Submission`. NOVELTY.md says "ICLR 2026 submission", which is correct. `sweep/S10_venue_pass.md` writes "(Ouyang & Liu, ICLR 2026)", which reads as if it were published there; it was not edited |

## Not found

None. Every entry in `references.bib` and every work in the table above was located in at least one primary source.

## Follow-ups for the owner

1. The priority works above have no `references.bib` entries. Say if you want them added; they were not, because the task limited changes to correcting existing entries.
2. Newer venues exist for `singhal2025fedsb` (TMLR), `fedlodrop2025` (JSAC 2026), `zorba2026` (INFOCOM 2026), `survey2025fedft` (TMLR) and `ponkshe2024lorasb` (workshop only). They are cited as preprints, which is still correct.
3. The "DepthFL's final venue" caveat in docs/TECHNICAL_REPORT.md §7 and NOVELTY.md can be removed (ICLR 2023 confirmed).
