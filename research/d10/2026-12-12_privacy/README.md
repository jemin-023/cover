# Literature review: privacy of federated LoRA updates, secure aggregation compatible with clipping, sketches, evaluation protocols

Date: 2026-12-12 (session run 2026-12-12/13)
Scope: research questions (a)-(e) from the brief. Project: federated fine-tuning of GPT-2 small (124M) with FFA-LoRA (rank 8, A frozen at top-8 singular vectors of a pooled gradient sketch, only B trained and sent), K=5 clients, 100x compute spread, median-based clipping (2x median of report norms, incompatible with plain SecAgg), trust region, and a full-rank init gradient upload (8 sequences, 56.6M floats).

Method: WebSearch and WebFetch only. About 40 searches/fetches in total. Sources were fetched through WebFetch, which returns a small-model extraction of the page, not the raw text. Where a PDF returned binary bytes, I retried the ar5iv HTML version. Where only a search snippet was available, the entry says "snippet only". Several arXiv ids that I first guessed from memory were wrong; the wrong ids are listed in section 6 and were NOT used.

Counts: 34 sources listed in the table in section 7. 23 verified by fetch (abstract, HTML or ar5iv page actually opened). 11 snippet only (marked "no" in the table; their claims are not used as fact). The Bell et al. CCS 2020 (eprint returned 403) and Bonawitz et al. CCS 2017 (no fetched page with ePrint id) papers are snippet-only. Nothing is marked UNVERIFIED for a missing citation; all listed ids were found in search results or fetched pages.

Labelling: "[paper]" = what the source says (from the fetched text). "[interpretation]" = my reading for our project. Nothing here is a Lean-verified derivation. Halko et al. and Andrew et al. contain theorem statements; I have NOT verified those theorems in Lean and they are only cited.

---

## (a) What a federated-LoRA / LoRA-B update reveals

### a1. Sun, Li, Li, Ding, "Improving LoRA in Privacy-preserving Federated Learning" (FFA-LoRA)
- Venue: ICLR 2024. arXiv 2403.12313 (submitted 18 Mar 2024).
- URL: https://arxiv.org/abs/2403.12313 ; https://arxiv.org/html/2403.12313v1
- Verified by fetch: yes (abs page and HTML v1).
- Setting: RoBERTa-Large (355M) on GLUE (MNLI, SST-2, QNLI, QQP); LLaMA-7B on GSM-8K; ViT on Food-101 (appendix). Federation: 3 clients (cross-silo), batch 200, 1000 rounds, 10 local steps, rank r=8, alpha=8, delta=1e-5, eps in {6,3,1}, 20 runs mean +/- std.
- Method: FFA-LoRA sets A (the random Gaussian init) to fixed after init and trains B (zero init). Quote: "FFA-LoRA modifies the training process of LoRA by setting matrix A to fixed after initialization." Also "we consider B trainable and keep both W0 and A0 frozen."
- Theorems [paper]:
  - Theorem 1 (appendix): vanilla LoRA with alpha_LoRA -> infinity gives the same trajectory as FFA-LoRA under the same init. Derivation, not a bound.
  - Theorem 2 (appendix): if A is fixed with ||A|| <= C and the loss is L-smooth in W, the loss is smooth in B with factor L*C^2. With both trainable there is no such guarantee.
  - Corollary 2.1 (privacy, proof sketch): FFA-LoRA with local DP-SGD and FedAvg is (eps, delta)-DP with sigma = O(q * sqrt(T log(1/delta)) / eps). The fetched text dropped a square root; I cannot confirm the exact form from the extraction. Exact sigma computed numerically with Opacus.
  - The "noise amplification" argument (cross term xi_B * xi_A) is an algebraic expansion plus a synthetic plot (Figure 1), not a theorem.
- Headline table (accuracy %, LoRA vs FFA-LoRA, 3 clients):
  - MNLI-m: non-private 82.03 +/- 10.7 vs 85.05 +/- 1.1; eps=6 39.46 +/- 14.3 vs 78.81 +/- 0.8; eps=3 35.82 vs 77.42; eps=1 33.80 +/- 1.6 vs 75.05 +/- 1.3.
  - QNLI: non-private 88.95 vs 90.35; eps=6 84.99 vs 87.27; eps=3 83.94 vs 86.18; eps=1 78.93 vs 81.53.
  - SST-2 non-private: 94.32 vs 94.32 (tie).
  - GSM-8K (LLaMA-7B): 15.68 (LoRA) vs 17.12 (FFA-LoRA), authors' runs.
- Limitations [paper/interpretation]: the DP claim is a proof sketch plus empirics, with only 3 clients and no attack evaluation. No membership inference or inversion is measured.
- Applies to our case? [interpretation] Partly. It supports freezing A for DP utility, not for privacy against an inversion adversary. Their "DP" protects the sent B-noise, but our server is the adversary and sees the un-noised B-updates (we do not use DP noise in the baseline). Their paper gives no evidence that frozen A reduces inversion leakage.

### a2. Chen, Luo, Deng, Liu, Xu, Fu, Jia, "Reconstructing Training Data from Adapter-based Federated Large Language Models" (UTR attack)
- Venue: WWW 2026 (The ACM Web Conference 2026), per the arXiv page. arXiv 2601.17533 (submitted 24 Jan 2026).
- URL: https://arxiv.org/abs/2601.17533 ; https://arxiv.org/html/2601.17533v1
- Verified by fetch: yes (HTML v1; text truncated at 100k of 105k chars, tables read).
- Threat model [paper]: honest-but-curious server; knows pretrained model; observes the victim client's shared gradients each round; no collusion; no prior knowledge of the client data.
- Method [paper]: two stages. (1) Word-bag inference: for each vocabulary token, check whether its frozen embedding lies in the subspace spanned by the gradient-derived vectors of the embedding adapter. (2) Data inference: constrained beam search over candidate sentences, filtered by repetition, grammar (language_tool_python), SBERT cosine > 0.2, then checked against the layer-adapter gradient subspace.
- Scope [paper]: bottleneck adapters (down-projection / activation / up-projection, MAD-X style). The paper states that the attack "would not directly apply to other PEFT approaches." It makes NO explicit statement about LoRA-B-only updates or frozen A. LoRA appears only as an example in the introduction.
- Models/datasets: BERT-Base, GPT2-Large, Qwen2.5-7B; first two Transformer layers only; CoLA, SST-2, Rotten Tomatoes.
- Batch sizes: Table 1 B = 1, 2, 4, 8; Table 2 B = 16, 32, 64, 128 (GPT2-Large and Qwen only).
- Headline numbers [paper] (ROUGE-1/ROUGE-2):
  - Table 1 UTR: about 99-100 for B = 1..8 on all models (e.g. GPT2 CoLA R-1/R-2 = 99.83/99.83 at B = 2; GPT2 SST R-2 = 99.63 at B = 8). Baselines at B = 8: LAMP BERT CoLA 8.9/1.9; DAGER BERT CoLA 67.8/48.8, DAGER 0 on all Qwen entries.
  - Table 2 UTR: Qwen and GPT2-CoLA 100.0 at all B = 16..128; GPT2-SST-2 100.0/99.4 at B = 16, 100.0/99.7 at B = 32, 0.0 at B = 64, 128; GPT2-RT 100.0 at B = 16 and 32, 0.0 at B = 64, 128.
  - Table 3 defences: DP (Gaussian noise, clip 1.0): sigma = 0.01 keeps ~100%; sigma = 1.5 drops to ~0-17%; sigma = 2.0, 3.0 near 0%. Gradient pruning: r = 90% ~60-65%, r = 99% ~25%, r = 99.9% < 5%. The text mentions sigma = 1.0 in one place, which disagrees with the table.
- Caveats [paper]: DAGER reimplemented from its description. Hidden size of BERT-Base written as 786 (typo, probably 768).
- Applies to our case? [interpretation] Yes, as an upper-bound-style warning: for an adapter whose gradient is observed by the server, reconstruction of short sequences at small batch is near perfect. The backbone-frozen assumption matches ours. But the attack is designed for bottleneck adapters and the paper says it does not transfer directly. For FFA-LoRA the grad wrt B is (A x)^T delta per layer, so the server can compute a projection of the input activations; whether UTR-style inversion works for B-only LoRA is an open question, not answered by this paper. Note also that our client sends a full-rank base gradient at init, which is a stronger leak than B-only updates.

### a3. Boenisch, Dziedzic, Schuster, Shamsabadi, Shumailov, Papernot, "When the Curious Abandon Honesty: Federated Learning Is Not Private"
- arXiv 2112.02918 (submitted 6 Dec 2021, v2 12 Apr 2023). Venue not shown on the page.
- URL: https://arxiv.org/abs/2112.02918
- Verified by fetch: yes (abs page).
- Method [paper]: a dishonest server modifies the shared weights ("trap weights") before sending them, so that client gradients reveal inputs. "Requires no complex optimization objectives."
- Claims [paper]: recover user data "perfectly, i.e., with zero error", also within the same class. On ImageNet: "perfectly reconstruct more than 50% of the training data points from mini-batches as large as 100 data points."
- Secure aggregation: the page does not discuss SecAgg; it describes a server receiving individual gradients.
- Applies to our case? [interpretation] Yes, directly relevant to the threat model. Our server both chooses the init (A from SVD) and the trust region; a dishonest server can manipulate the initial weights we send. Under SecAgg the server does not see individual gradients, so the attack as described would need to be combined with a SecAgg-breaking step (see a4).

### a4. Pasquini, Francati, Ateniese, "Eluding Secure Aggregation in Federated Learning via Model Inconsistency"
- arXiv 2111.07380 (v5, 6 Sep 2022). Abridged version at ACM CCS 2022 (per the page).
- URL: https://arxiv.org/abs/2111.07380
- Verified by fetch: yes (abs page).
- Claims [paper]: "a malicious server can easily elude secure aggregation as if the latter were not in place", "independently of the number of users participating in the secure aggregation." The attacks are "generic and equally effective regardless of the secure aggregation protocol used." They exploit "incorrect usage of secure aggregation and lack of parameter validation." They target protocols of Bonawitz et al. (CCS 2017) and Bell et al. (CCS 2020) (search snippet).
- The page does not give the two attacks in detail, nor experiment settings.
- Applies to our case? [interpretation] Yes. This is the main reason "SecAgg solves it" cannot be claimed against a malicious server: the server must send the model, and model-inconsistency attacks let it see individual updates. Our protocol must add some form of model/parameter validation (for example, the server must commit to the broadcast model and clients check the broadcast agrees across clients).

### a5. Lam, Wei, Brooks, Reddi, Mitzenmacher, "Gradient Disaggregation: Breaking Privacy in Federated Learning by Reconstructing the User Participant Matrix"
- ICML 2021 (per page comments). arXiv 2106.06089 (submitted 10 Jun 2021).
- URL: https://arxiv.org/abs/2106.06089
- Verified by fetch: yes (abs page only).
- Claims [paper]: "a determined central server may undermine the secure aggregation protocol to break individual users' data privacy." It uses participation information from device analytics and repeated observations to recover individual updates, "parallelizable", "up to thousands of participants". Method, from the search snippet only: constrained binary matrix factorization of the user-participant matrix.
- Note: an earlier search result attributed a co-author "Suresh" to this paper; the fetched author list does not include him. Use the fetched list.
- Applies to our case? [interpretation] Yes, with K=5 and partial participation the participation matrix has very few rows, so a disaggregation attack is easy: with 5 clients and per-round subsets, two differing sums already isolate one client's update (differencing). This is the key small-cohort problem for SecAgg (see e5).

### a6. Zhu, Liu, Han, "Deep Leakage from Gradients" (DLG)
- arXiv 1906.08935 (submitted 21 Jun 2019, v2 19 Dec 2019). NeurIPS 2019 per the brief; venue not shown on the page.
- URL: https://arxiv.org/abs/1906.08935
- Verified by fetch: yes (abs page only).
- Claims [paper]: "pixel-wise accurate for images and token-wise matching for texts"; "The most effective defense method is gradient pruning." No experiment details on the abs page.
- Applies to our case? [interpretation] Background only. Gradient matching with small batches is the original attack that the later LM attacks (TAG, LAMP, DAGER, UTR) improve upon.

### a7. Balunovic, Dimitrov, Jovanovic, Vechev, "LAMP: Extracting Text from Gradients with Language Model Priors"
- NeurIPS 2022. arXiv 2202.08827.
- URL: https://arxiv.org/abs/2202.08827 ; https://github.com/eth-sri/lamp
- Verified by fetch: NO. Search snippet only.
- Snippet claims: alternates continuous and discrete optimization using a GPT-2 prior; "5x more bigrams and 23% longer subsequences on average than prior work"; code includes TAG baseline scripts.
- Applies to our case? [interpretation] Background. UTR's table shows LAMP at 8.9 R-1 for BERT B=8 (paper-reported in UTR, not LAMP's own claim).

### a8. Petrov, Dimitrov, Baader, Muller, Vechev, "DAGER: Exact Gradient Inversion for Large Language Models"
- NeurIPS 2024. arXiv 2405.15586 (May 2024, rev. Nov 2024).
- URL: https://arxiv.org/abs/2405.15586 ; code: https://github.com/insait-institute/dager-gradient-inversion
- Verified by fetch: NO. Search snippet only.
- Snippet claims: exact recovery of whole batches of text using low-rank structure of self-attention gradients; batches up to 128 on LLMs (snippet); ROUGE-1/2 > 0.99 in the NeurIPS abstract (snippet).
- Applies to our case? [interpretation] Requires the attacker to see the full gradients of attention blocks; for B-only LoRA the self-attention weight gradient is not observed directly, so applicability is unclear. Mark as "to verify".

### a9. Melis, Song, De Cristofaro, Shmatikov, "Exploiting Unintended Feature Leakage in Collaborative Learning"
- IEEE S&P 2019. arXiv 1805.04049 (submitted 10 May 2018, v3 1 Nov 2018).
- URL: https://arxiv.org/abs/1805.04049
- Verified by fetch: yes (abs page only).
- Claims [paper]: an adversarial participant can infer properties that hold for a subset of the training data and are unrelated to the task (example: when a specific person first appears in the photos). Covers membership inference of others' data, passive and active attacks.
- Datasets, participants and numbers: not on the abs page.
- Applies to our case? [interpretation] Yes: domain/attribute inference is the relevant leak for "which domain is this client" (news/wiki/dialog/legal/code), which is known to be inferable from LoRA-B updates in principle. No numbers available from my fetch; check the PDF before citing numbers.

### a10. Nasr, Shokri, Houmansadr, "Comprehensive Privacy Analysis of Deep Learning: Passive and Active White-box Inference Attacks against Centralized and Federated Learning"
- IEEE S&P 2019 (per page comment, DOI 10.1109/SP.2019.00065). arXiv 1812.00910 (3 Dec 2018, v2 6 Jun 2020).
- URL: https://arxiv.org/abs/1812.00910
- Verified by fetch: yes (abs page).
- Claims [paper]: white-box passive and active membership inference against federated learning participants; "adversarial participants, in the federated learning setting, can successfully run active membership inference attacks against other participants, even when the global model achieves high prediction accuracies."
- Applies to our case? [interpretation] Yes for the threat "a client attacks other clients via the global model": an active participant in FFA-LoRA can attack the shared B. Numbers not available from the abs page.

### a11. Duan, Suri, Mireshghallah, Min, Shi, Zettlemoyer, Tsvetkov, Choi, Evans, Hajishirzi, "Do Membership Inference Attacks Work on Large Language Models?"
- COLM 2024. arXiv 2402.07841 (v2, 16 Sep 2024).
- URL: https://arxiv.org/abs/2402.07841
- Verified by fetch: yes (abs page only).
- Claims [paper]: "MIAs barely outperform random guessing for most settings across varying LLM sizes and domains." Apparent successes are "attributed to a distribution shift, such as when members and non-members are drawn from the seemingly identical domain but with different temporal ranges." Models: Pile-trained LMs, 160M to 12B. Released a benchmark package.
- Numbers: none on the abs page.
- Applies to our case? [interpretation] Yes as a caveat: any MIA on our fine-tuned GPT-2 must use members and non-members drawn from the same distribution and time; in our design domains are one per client, so a "member vs non-member" test that differs by domain measures domain inference, not membership. Use same-domain held-out sequences.

### a12. Mireshghallah, Goyal, Uniyal, Berg-Kirkpatrick, Shokri, "Quantifying Privacy Risks of Masked Language Models Using Membership Inference Attacks"
- arXiv 2203.03929 (v1 8 Mar 2022, v2 4 Nov 2022). Venue (EMNLP 2022) from the brief, not on the page.
- URL: https://arxiv.org/abs/2203.03929
- Verified by fetch: yes (abs page).
- Method [paper]: likelihood-ratio test using an additional reference MLM (reference-model calibration). Claims AUC from 0.66 to "an alarmingly high 0.90 level"; "51 times more powerful" than prior work at 1% FPR (on medical notes).
- Applies to our case? [interpretation] Supports reference-model calibration for LM MIA; our reference models would be the base GPT-2 plus shadow fine-tunes.

### a13. Carlini, Chien, Nasr, Song, Terzis, Tramer, "Membership Inference Attacks From First Principles" (LiRA)
- IEEE S&P 2022. arXiv 2112.03570 (7 Dec 2021, v2 12 Apr 2022).
- URL: https://arxiv.org/abs/2112.03570 ; ar5iv HTML: https://ar5iv.labs.arxiv.org/html/2112.03570
- Verified by fetch: yes (abs page and ar5iv HTML, first 100k of 117k chars).
- Method [paper]: online variant trains N shadow models per target example (half IN, half OUT), fits Gaussians to logit-scaled confidences, outputs a likelihood ratio. Offline variant uses only OUT models (test is one-sided with a Gaussian fitted to OUT confidences). Global-variance option for fewer than 64 shadow models.
- Main shadow counts [paper]: N = 256 for CIFAR-10, CIFAR-100, WikiText-103; N = 64 for ImageNet; offline plots use 128 OUT models (32 for ImageNet).
- Table I [paper] (online, 256 shadows): CIFAR-10 TPR 2.2% at 0.001% FPR, 8.4% at 0.1% FPR, balanced acc 63.8%; CIFAR-100 11.2% / 27.6% / 82.6%; WikiText-103 0.09% / 1.4% / 65.6%.
- Offline on CIFAR-10 at 0.1% FPR: 7.1% (online 8.4%). LOSS baseline: 0.0% TPR at 0.1% FPR on CIFAR-10.
- Shadow count [paper]: "Training more than 64 shadow models provides diminishing benefits, but the attack deteriorates quickly with fewer models." With 1024 models the TPR at 0.1% FPR is 7.9% with a global variance (8.4% per-example at 256).
- The paper reports TPR at 0.001% and 0.1%, NOT at 1% FPR (the brief's "1%" convention is not in this table).
- Applies to our case? [interpretation] For K=5 clients with a few hundred sequences, 256 shadow fine-tunes per target is far beyond our budget (each run is a GPT-2 fine-tune). Low-FPR MIA claims are therefore not affordable; use the offline variant with a few shadow models plus a global variance, and report AUC with a CI (see d).

### a14. Watson, Guo, Cormode, Sablayrolles, "On the Importance of Difficulty Calibration in Membership Inference Attacks"
- ICLR 2022 (per search snippet, not on abs page). arXiv 2111.08440 (v2 11 Apr 2022).
- URL: https://arxiv.org/abs/2111.08440
- Verified by fetch: yes (abs page only).
- Claims [paper]: difficulty calibration can "significantly reduce the false positive rate of a variety of existing attacks without a loss in accuracy." Method: attack score adjusted to the difficulty of the target sample. No numbers on abs page.
- Applies to our case? [interpretation] Background for the calibration step; full text needed for the exact formula before we use it.

---

## (b) Secure aggregation compatible with clipping, robust aggregation and trust-region weighting

### b1. Bonawitz, Ivanov, Kreuter, Marcedone, McMahan, Patel, Ramage, Segal, Seth, "Practical Secure Aggregation for Privacy-Preserving Machine Learning"
- ACM CCS 2017. (IACR ePrint 2017/281 per the brief; I could not confirm the ePrint id from search results.)
- URL (found): https://research.google/pubs/practical-secure-aggregation-for-privacy-preserving-machine-learning/
- Verified by fetch: NO. Search snippet only. (My earlier guess arXiv 1610.05492 was wrong: that id is Konecny et al.)
- Snippet claims: server computes sum without seeing individual inputs; security against honest-but-curious and malicious servers; tolerates arbitrary dropouts; "1.73x communication expansion for 2^10 users and 2^20-dimensional vectors" and "1.98x ... 2^14 users and 2^24-dimensional vectors" for 16-bit inputs.
- Applies to our case? [interpretation] The protocol gives only a sum of integer-encoded vectors modulo a fixed range. Per-client norms are not revealed, so the median-of-norms clip cannot be computed under plain SecAgg. The clipping must become either (i) a data-independent bound (McMahan-style fixed S), (ii) an adaptive bit-based bound (Andrew et al., b2), or (iii) a range/norm proof (b4-b6).

### b2. Andrew, Thakkar, McMahan, Ramaswamy, "Differentially Private Learning with Adaptive Clipping"
- NeurIPS 2021. arXiv 1905.03871 (v4 Nov 2021; v5 May 2022 per search).
- URL: https://arxiv.org/abs/1905.03871 ; ar5iv: https://ar5iv.labs.arxiv.org/html/1905.03871
- Verified by fetch: yes (ar5iv HTML). The arXiv PDF returned binary bytes, not text.
- Exact method [paper, Sec 2, Algorithm 1]:
  - Each user's bit: b_i^t = I{ ||Delta_i^t||_2 <= C^t }.
  - Noisy average the server receives: b~^t = (1/m) ( sum_{i in Q^t} b_i^t + N(0, sigma_b^2) ).
  - Clip update: C^{t+1} = C^t * exp( - eta_C (b~^t - gamma) ), gamma = target quantile.
  - Constants: eta_C = 0.2, C^0 = 0.1 for all tasks; gamma = 0.5 (median) headline, experiments also gamma in {0.1, 0.3, 0.5, 0.7, 0.9}.
  - Noise recommendation: sigma_b = m/20 ("we recommend using a value of sigma_b = m/20"). With m = 100, bit-count error < 0.1 with ~95.4% probability.
- Privacy accounting (Theorem 1 [paper]): one round with noise sigma_b on the bit counts and z_Delta on the update sums has the same accounting as non-adaptive DP-FedAvg with noise multiplier z provided z_Delta = (z^-2 - (2 sigma_b)^-2)^(-1/2). For z = 1, m = 100, sigma_b = m/20 it gives z_Delta ~ 1.005 (about 0.5% more update noise).
- Secure aggregation [paper]: "compatible" and the bits are summed across users; the paper does NOT specify how the sum is computed under SecAgg (the summation is the only SecAgg-compatible operation needed).
- Applies to our case? [interpretation] Yes, this is the most useful SecAgg-compatible replacement for the median-of-norms clip. Each client sends one bit (plus Gaussian-distributed noise is added by the server or in the sum). Caveats: (1) the paper's tuning is for m ~ 100 clients; with m = 5 the sigma_b = m/20 = 0.25 on a count of 5 is a very large relative noise (bit-count error about 0.05 of the fraction per round); the rule must be recalibrated, and the exponential update with eta_C = 0.2 converges slowly, so C will lag the median for a few rounds. (2) The bit-based clip tracks a quantile over rounds, not a per-round median. (3) The bit I{||Delta|| <= C} is still one bit per client per round, which is a leak of "is my norm below C" (a norm-threshold leak); with K=5 this is nearly a per-client leak. Do not claim DP for K=5 without accounting for the bit leak.

### b3. McMahan, Ramage, Talwar, Zhang, "Learning Differentially Private Recurrent Language Models"
- ICLR 2018 (per page comment, camera-ready). arXiv 1710.06963 (v3 24 Feb 2018).
- URL: https://arxiv.org/abs/1710.06963
- Verified by fetch: yes (abs page only).
- Claims [paper]: user-level DP for federated averaging with "large step" updates; "negligible cost in predictive accuracy" for a large dataset.
- The fixed clip S and noise formula are NOT on the abs page; need PDF/HTML before quoting the noise formula.
- Applies to our case? [interpretation] Fixed-clip DP-FedAvg is the SecAgg-compatible fallback (no per-client norm needed; a clip bound is applied locally). It needs a bound S known in advance, which the median-of-norms rule replaces.

### b4. Kairouz, Liu, Steinke, "The Distributed Discrete Gaussian Mechanism for Federated Learning with Secure Aggregation" (DDGauss)
- ICML 2021. arXiv 2102.06387 (v4 Sep 2022 on page).
- URL: https://arxiv.org/abs/2102.06387
- Verified by fetch: yes (abs page only).
- Claims [paper]: "match the accuracy to central differential privacy with less than 16 bits of precision per value." Discrete Gaussian noise added locally; SecAgg reveals only the noisy sum; the paper analyses modular summation and quantization effects.
- Theorem statements, modular-clipping and conditional-rounding details: not in the abs page. Mark as "need full text".
- Applies to our case? [interpretation] Relevant if we need DP with SecAgg: the norm bound must hold locally before quantization, otherwise the modular sum overflows. The clipping step must therefore be done client-side with a fixed S (as in b3), or with a bit-based bound from b2 that is also computed before quantization.

### b5. Agarwal, Kairouz, Liu, "The Skellam Mechanism for Differentially Private Federated Learning"
- NeurIPS 2021. arXiv 2110.04995 (v1 11 Oct 2021, v2 29 Oct 2021).
- URL: https://arxiv.org/abs/2110.04995
- Verified by fetch: NO. Search snippet only.
- Snippet claims: differences of two Poisson variables; closed under summation; similar privacy-accuracy trade-off as continuous Gaussian even at low precision; code in google-research federated repo (distributed_dp).
- Applies to our case? [interpretation] Alternative to DDGauss when integer sums need to be exact; same norm-bound requirement as b4.

### b6. Lycklama, Burkhalter, et al. "RoFL: Robustness of Secure Federated Learning" (arXiv retitled "RoFL: Attestable Robustness for Secure Federated Learning")
- arXiv 2107.03311 (v1 title "RoFL: Robustness of Secure Federated Learning"; v2 retitled).
- URL: https://arxiv.org/abs/2107.03311 ; https://ar5iv.arxiv.org/html/2107.03311
- Verified by fetch: NO. Search snippet only.
- Snippet claims: adds zero-knowledge proofs to masking-based SecAgg; norm bounds via efficient range proofs on homomorphic commitments (Bulletproofs); separate proof for L2 bound because an L-infinity bound of B gives only the loose bound l*B^2; "norm bounds block many practical attacks, but ... not sufficient to prevent all attacks"; code at github pps-lab/rofl-project-code.
- Applies to our case? [interpretation] This is a route to enforce "||Delta_k||_2 <= S" under SecAgg without revealing norms, which is the honest route if we keep a norm check. It does NOT give a median (the median needs a comparison across clients, see b8). Full paper needed before use.

### b7. Roy Chowdhury, Guo, Jha, van der Maaten, "EIFFeL: Ensuring Integrity for Federated Learning"
- arXiv 2112.12727 (v2 12 Sep 2022). Venue CCS 2022 per the brief; not on abs page.
- URL: https://arxiv.org/abs/2112.12727
- Verified by fetch: yes (abs page only).
- Claims [paper]: "a general framework that can enforce arbitrary integrity checks and remove malformed updates from the aggregate, without violating privacy." Headline: 100 clients, 10% poisoning, MNIST to non-poisoned accuracy at about 2.4 s per iteration.
- The specific proof system (search snippet says secret-shared non-interactive proofs, SNIP, with random projection) is from a snippet of a 2023 survey, not EIFFeL's own page. Mark as snippet.
- Applies to our case? [interpretation] Relevant as a general "arbitrary check under SecAgg" framework; for a norm-bound check, RoFL (b6) or Prio-style SNIPs (b9) are more specific.

### b8. Secure median / quantile under aggregation (what exists)
- Pillutla, Kakade, Harchaoui, "Robust Aggregation for Federated Learning" (geometric median from a constant number of calls to a secure average oracle). arXiv 1912.13445. Verified by fetch: NO (search snippet only). Snippet: builds a privacy-preserving robust aggregation oracle from a constant number of secure-average calls.
- Giskard (arXiv 2606.19129, decentralized): snippet says coordinate-wise median is expressed as a series of secure counting queries inside a binary search, with DP. Verified by fetch: NO. Snippet only. (This is a 2026 preprint; treat as unverified.)
- zPROBE (arXiv 2206.12100): median-based robust bounds with zero-knowledge proofs; snippet only.
- HeteroSAg (arXiv 2009.14388): secure aggregation with coordinate-wise median; snippet only.
- Secure quantile via indicator sums: Andrew et al. (b2) is the one fetched example in which a bit-count (an indicator sum) is computed under aggregation and used to update a quantile. The search did NOT find a published secure median protocol built only from secure sums of indicator bits with a stated theorem. [interpretation] So: the exact statement "secure quantile = binary search over threshold bits, each a secure sum" is folklore-style and is what Giskard describes (snippet); I did not find a fetched theorem for it.

### b9. Corrigan-Gibbs, Boneh, "Prio: Private, Robust, and Scalable Computation of Aggregate Statistics"
- NSDI 2017, pp. 259-282 (USENIX). arXiv 1703.06255 (extended version).
- URL: https://arxiv.org/abs/1703.06255 ; https://www.usenix.org/conference/nsdi17/technical-sessions/presentation/corrigan-gibbs
- Verified by fetch: NO. Search snippet only.
- Snippet claims: secret-shared non-interactive proofs (SNIPs) for validity; privacy as long as one server is honest; about 5.7x slowdown with five servers on private sums of vectors.
- Applies to our case? [interpretation] Prio needs 2+ non-colluding servers. Our setting has one server and K=5 clients, so Prio would need a second aggregator (not in our deployment). Single-server alternatives: ACORN (b10), RoFL (b6), EIFFeL (b7).

### b10. Bell, Gascon, Lepoint, Li, Meiklejohn, Raykova, Yun, "ACORN: Input Validation for Secure Aggregation"
- USENIX Security 2023, pp. 4805-4822. ePrint 2022/1461.
- URL: https://www.usenix.org/conference/usenixsecurity23/presentation/bell ; https://eprint.iacr.org/2022/1461
- Verified by fetch: NO. Search snippet only.
- Snippet claims: input validation for L0, L2, L-infinity bounds under SecAgg; 2-8x speedups in client computation in practical cases.
- Applies to our case? [interpretation] The closest single-server, SecAgg-compatible option for an L2 norm bound. Full paper needed for proof-system specifics.

### b11. Bell, Bonawitz, Gascon, Lepoint, Raykova, "Secure Single-Server Aggregation with (Poly)Logarithmic Overhead" (SecAgg+)
- ACM CCS 2020. ePrint 2020/704 (not arXiv; my guessed arXiv 2009.11248 is FastSecAgg by Kadhe et al., see section 6).
- URL: https://ia.cr/2020/704 (redirects to https://eprint.iacr.org/2020/704, returned 403 to my fetch); https://research.google/pubs/pub49303
- Verified by fetch: NO. Search snippet only.
- Snippet claims: replaces complete communication graph by a regular graph of logarithmic degree; semi-honest and semi-malicious security with the server and a fraction of clients colluding; correctness under a fraction of dropouts.
- Applies to our case? [interpretation] For K=5 the graph degree is irrelevant (complete graph is the same), so SecAgg+ gives no benefit at our cohort size.

### b12. Kadhe, Rajaraman, Koyluoglu, Ramachandran, "FastSecAgg: Scalable Secure Aggregation for Privacy-Preserving Federated Learning"
- arXiv 2009.11248 (23 Sep 2020). Workshop versions at ICML 2020 FL workshop and CCS 2020 workshop (per comments).
- URL: https://arxiv.org/abs/2009.11248
- Verified by fetch: yes (abs page).
- Claims [paper]: "same (orderwise) communication cost" with significantly smaller computation; honest-but-curious security against server colluding with ~10% of clients; dropout tolerance ~10%; adaptive adversaries claimed.
- Applies to our case? [interpretation] Not necessary at K=5.

### b13. So, Guler, Avestimehr, "Byzantine-Resilient Secure Federated Learning" (BREA)
- Journal on Selected Areas in Communications (per page footnote). arXiv 2007.11115.
- URL: https://arxiv.org/abs/2007.11115 ; ar5iv: https://ar5iv.labs.arxiv.org/html/2007.11115
- Verified by fetch: yes (ar5iv HTML, first 100k of 116k chars).
- Method [paper]: stochastic quantization of updates into a finite field; Feldman verifiable secret sharing; each user sends pairwise squared distances computed on shares; the server decodes distances (Reed-Solomon) and runs multi-Krum; users sum their shares from the selected set.
- Threat model [paper]: up to A Byzantine users, T colluding users, D dropouts; N >= 2A + 1 + max{m+2, D+2T}.
- What the server learns [paper]: "the server learns no information about the local updates, beyond their aggregated value and the pairwise distances." Pairwise distances are a leak beyond the aggregate.
- Headline [paper]: MNIST iid, N=40, T=7, A=12 (30% Byzantine), m=13, q=1024: converges like FedAvg without attackers, FedAvg diverges. MNIST non-iid, N=100, T=20, A=20: comparable accuracy (empirical). Complexity O(N^3) basic, O(N^2) generalized.
- Applies to our case? [interpretation] Relevant as the existence proof that a median/Krum-style robust rule can be run with a single server, but it reveals pairwise distances, which is a leak we must account for. Quadratic in N, so it is cheap at K=5 but leaks more than a bit.

### b14. Kairouz, McMahan et al., "Advances and Open Problems in Federated Learning"
- arXiv 1912.04977 (v3 9 Mar 2021).
- URL: https://arxiv.org/abs/1912.04977
- Verified by fetch: yes (abs page; the privacy chapter was NOT in the fetched text).
- Applies to our case? [interpretation] Use the PDF privacy section for the user-level vs item-level definitions before citing them.

---

## (c) Sketching / low-dimensional summaries as a leakage surface

### c1. Halko, Martinsson, Tropp, "Finding Structure with Randomness: Probabilistic Algorithms for Constructing Approximate Matrix Decompositions"
- SIAM Review 53(2):217-288, 2011. arXiv 0909.4061 (the arXiv version cited in search is v2, 14 Dec 2010).
- URL: https://arxiv.org/abs/0909.4061 ; ar5iv: https://ar5iv.labs.arxiv.org/html/0909.4061
- Verified by fetch: yes, but the arXiv PDF returned binary bytes; the theorem statements below come from an ar5iv fetch, summarised by the fetch tool (text 278k chars, first 100k read). Re-check the equations against the paper before citing constants.
- Theorem 1.1 [paper, simplified form of Thm 10.6], Gaussian test matrix, target rank k >= 2, oversampling p >= 2, k + p <= min{m,n}:
  - E||A - QQ*A|| <= [ 1 + (4 sqrt(k+p) / (p-1)) * sqrt(min{m,n}) ] sigma_{k+1}   (Eq. 8)
  - Tail bound (Eq. 9, stated in text, "very mild assumptions on p"): with probability >= 1 - 6 p^{-p}, ||A - QQ*A|| <= [ 1 + 11 sqrt(k+p) sqrt(min{m,n}) ] sigma_{k+1}. The constants are 1, 11, 6.
  - No expected Frobenius bound in the fetched extraction.
- Theorem 1.2 [paper] (randomized SVD with power scheme, 2k Gaussian columns, exponent q, 2 <= k <= 0.5 min{m,n}):
  - E||A - U Sigma V*|| <= [ 1 + 4 sqrt( 2 min{m,n} / (k-1) ) ]^{1/(2q+1)} sigma_{k+1}   (Eq. 10). The paper notes this result is new.
- Recommended: p = 5 or 10 ("superb results"); q = 1 or 2.
- Where A is touched [paper, Alg 4.1 and power scheme]: the range finder multiplies A only by Omega (Y = A Omega); the power scheme alternates A and A*; stage B computes B = Q* A.
- Applies to our case? [interpretation] See implications section.

### c2. Rothchild, Panda, Ullah, Ivkin, Stoica, Braverman, Gonzalez, Arora, "FetchSGD: Communication-Efficient Federated Learning with Sketching"
- ICML 2020 (per search snippet; the arXiv abs page did not state a venue). arXiv 2007.07682 (v2, 8 Oct 2020). NOT 2007.14682 (my initial guess was wrong; that id is a video-captioning paper).
- URL: https://arxiv.org/abs/2007.07682
- Verified by fetch: yes (abs page only).
- Claims [paper]: count-sketch compression of updates; "because the Count Sketch is linear, momentum and error accumulation can both be carried out within the sketch", moved to the aggregator, which helps with sparse participation. Makes no privacy statement.
- Applies to our case? [interpretation] The linearity is the relevant property: a sketch of a sum is the sum of sketches, so it is SecAgg-compatible. The paper does not analyse what the sketch reveals.

### c3. Blocki, Blum, Datta, Sheffet, "The Johnson-Lindenstrauss Transform Itself Preserves Differential Privacy"
- FOCS 2012 (per search snippet; the arXiv page did not state a venue). arXiv 1204.2136 (v2 19 Aug 2012). NOT 1204.2606 (that id is Kenthapadi et al.).
- URL: https://arxiv.org/abs/1204.2136
- Verified by fetch: yes (abs page only; the main theorem was not in the fetched text).
- Main result [paper, abstract]: if D' - D is a rank-1 matrix of bounded norm and all singular values of D and D' are sufficiently large, then multiplying by an i.i.d. Gaussian vector gives statistically close distributions (DP). No epsilon/delta form on the page. Does not address the output dimension k.
- Kenthapadi, Korolova, Mironov, Mishra, "Privacy via the Johnson-Lindenstrauss Transform" (arXiv 1204.2606): search snippet only.
- Applies to our case? [interpretation] A projection of the gradient is only DP if the singular-value condition holds; a random projection of B-updates is not automatically private. Do not rely on JL projection as a privacy mechanism without this condition.

### c4. Lam et al. (a5) also bears on sketches: aggregated repeated observations.

---

## (d) Practical privacy evaluation protocols

### d1. Carlini et al. LiRA (see a13). Conventions: report TPR at low FPR (paper uses 0.001% and 0.1%); AUC alone is insufficient [paper abstract: "computing their true-positive rate at low (e.g., <0.1%) false-positive rates"]. LiRA "10x more powerful at low false-positive rates" [abstract].

### d2. Carlini, Liu, Erlingsson, Kos, Song, "The Secret Sharer: Evaluating and Testing Unintended Memorization in Neural Networks"
- arXiv 1802.08232 (22 Feb 2018, v3 16 Jul 2019). Venue USENIX Security 2019 per the brief (not on the abs page).
- URL: https://arxiv.org/abs/1802.08232
- Verified by fetch: yes (abs page only).
- Claims [paper]: testing methodology for unintended memorization of rare sequences (example: credit-card numbers) in generative sequence models, applied to Smart Compose.
- The canary insertion method and exposure definition are NOT on the abs page. The exposure formula (log2 of number of candidates minus log2 of rank) is from my memory, not from a fetched page: UNVERIFIED wording. Need the PDF before quoting.
- Applies to our case? [interpretation] Yes, canaries are the cheapest way to get a per-client leakage number on a fine-tuned GPT-2: insert a unique sequence in one client's data and measure exposure.

### d3. Nasr, Shokri, Houmansadr (see a10) for passive/active FL MIA protocol.

### d4. Duan et al. (see a11) for distribution-shift controls.

### d5. Mireshghallah et al. (see a12) for reference-model calibration on LMs.

### d6. Watson et al. (see a14) for difficulty calibration.

Sample sizes and confidence intervals [interpretation, not from a fetched protocol source]: LiRA's own numbers use 256 shadow models for low-FPR results; with fewer, the paper says the attack deteriorates. For AUC confidence intervals, I did not fetch a DeLong or bootstrap reference in this session (see section 7: not covered). Use a percentile bootstrap over target examples, which is standard, but cite a source before claiming it.

Seeds: the project's own rule (fresh seeds, preregistered) is not a literature issue. Not covered here.

---

## (e) What "data never leaves the device" can honestly claim

### e1. Threat models and what SecAgg protects
- Bonawitz 2017 (b1): SecAgg reveals only the sum (snippet).
- Pasquini et al. (a4): a malicious server can elude SecAgg by model inconsistency; the attack is generic and independent of the number of users (abstract).
- Boenisch et al. (a3): a dishonest server modifies weights ("trap weights") and extracts individual gradients (abstract).
- Lam et al. (a5): disaggregation from repeated sums with participation information.
- Kadhe et al. / Bell et al.: SecAgg variants (b11-b12) keep the same semi-honest guarantee with colluding fractions.
- So et al. (b13): with single-server robust aggregation, the server learns pairwise distances.

### e2. K = 5 small-cohort problem [interpretation]
- With K = 5 and partial participation, the sum over a round's subset is a sum of at most 5 vectors. If the same client set repeats across rounds, subtracting two consecutive sums reveals one client's update (differencing, the Lam et al. mechanism, which needs only participation info). Mitigations in the literature: enforce a minimum cohort size, add noise on the sum (distributed DP, b4/b5), or avoid per-round sums of few clients. None of these is free at K = 5.
- Our 100x compute spread means the per-client update norms differ by a large factor; this makes "which client sent this sum" easy to infer from magnitudes.

### e3. Kairouz et al. (b14): privacy definitions (user-level vs item-level) and the claim that FL "embodies the principles of focused data collection" (abstract only). Use the PDF before citing the definitions.

---

## 6. Wrong ids encountered (NOT used; recorded to prevent reuse)

| guessed id | what it actually is |
|---|---|
| arXiv 2207.00305 (LiRA guess) | Fele et al., receding-horizon control |
| arXiv 2105.11175 (Watson guess) | Miksch et al., hydrogenation astrochemistry |
| arXiv 1906.03502 (Melis guess) | Kurmi et al., domain adaptation |
| arXiv 1906.01749 (DLG guess) | Fabbri et al., Multi-News |
| arXiv 2009.11248 (SecAgg+ guess) | FastSecAgg (Kadhe et al.); the Bell SecAgg+ paper is ePrint 2020/704 |
| arXiv 1610.05492 (SecAgg guess) | Konecny et al., Federated Learning: Strategies for Improving Communication Efficiency |
| arXiv 2007.14682 (FetchSGD guess) | Rimle et al., video captioning; correct id is 2007.07682 |
| arXiv 1204.2606 (JL guess) | Kenthapadi et al., "Privacy via the JL transform"; Blocki et al. is 1204.2136 |
| arXiv 2110.07183 (guessed as a DP-related id; not Sendros et al.) | Puentes & Sorelli, photonic qudits |

Correct id for Melis et al. is arXiv 1805.04049 (checked by fetch); the 1906.03502 guess above was wrong.

Also: the search for "Lam ... Suresh" returned an author list without Suresh; fetched authors used.

---

## Implications for COVER federated LoRA

[interpretation throughout]

1. Which attacks are most relevant for LoRA-B updates with frozen A?
   - UTR (a2) is the closest published attack on adapter gradients and is near-perfect at B <= 8 for short sequences, but it is explicitly for bottleneck adapters and does not claim to transfer to LoRA. Our B-gradient is (A x)^T delta per layer, so an inverter gets a projection of input activations with the top-8 subspace of A; whether that is invertible is open. Treat UTR-style leakage as a plausible threat and test it (a canary or a reconstruction run on our B-gradients) rather than assume it is absent.
   - The full-rank base-gradient upload at init (8 sequences, 226 MB) is a much bigger leak than B-updates: the gradient of the whole base weight is what DLG/LAMP/DAGER-type attacks target. This upload is incompatible with any honest claim of "data never leaves the device" and should be removed or moved into SecAgg with a sum over clients.
   - Domain/property inference (Melis et al., a9) is directly relevant because each client has one domain.
   - MIA: use same-domain, same-time held-out sequences (Duan et al., a11) and reference calibration (Mireshghallah, a12; Watson, a14).

2. Does a secure quantile/median via secure sums of indicator bits exist in the literature?
   - Partially. Andrew et al. (b2, arXiv 1905.03871) uses a one-bit-per-user indicator summed across users to adapt a clip to a quantile, with an exact update rule and privacy accounting (Thm 1). The paper says the method is SecAgg-compatible but does not give a secure-median protocol.
   - Giskard (2026 snippet only, arXiv 2606.19129) describes a coordinate-wise median as a sequence of secure counting queries in a binary search. Not verified.
   - I found no fetched theorem for an exact secure median built from indicator sums. Do not cite one.

3. Can randomized-range-finder sketches be computed under SecAgg?
   - Yes in the linear part [interpretation from Halko et al. c1]: the range finder's only use of A is Y = A Omega, which is linear in A. So if each client computes Y_k = A_k Omega (with a shared Omega) and the protocol sums them, the server gets Y = (sum_k A_k) Omega, which is the sketch of the pooled gradient, exactly. The Gram/QR step then runs on the server on Y. The power scheme needs A* Y products, also linear, so it works too but needs one extra round per power iteration. Stage B (Q* A) is also linear.
   - Caveat: the Halko constants are for a single matrix A; for a sum of client matrices the relevant A is the sum, so the bound applies to the pooled sketch. The bound's factor sqrt(min{m,n}) with p=5 is loose: [1 + 4 sqrt(k+p) sqrt(n) / (p-1)] sigma_{k+1}. For n = 768 (GPT-2 hidden), k = 8, p = 5: 4 * sqrt(13) * sqrt(768) / 4 = sqrt(13 * 768) = about 100; so the bound allows a factor of about 100 times sigma_{k+1} in the worst case. Treat the bound as qualitative, not as an accuracy guarantee.
   - The sketch Y is a leak only if the individual Y_k are visible. Under SecAgg only the sum is visible, but a malicious server can exploit model inconsistency (a4) and the sum of 5 clients still reveals a lot.

4. What does small-cohort (K=5) SecAgg do and not protect?
   - Does not protect against: differencing across rounds with repeated cohorts (Lam et al.), a server that manipulates the broadcast model (Pasquini et al.; Boenisch et al.), or per-client magnitude inference from sums of five vectors.
   - Does protect (against an honest-but-curious server, in a single round, with a full cohort) the individual vector as long as the sum is over all participants and no dropouts reveal a single client. Dropout tolerance (SecAgg) requires that the sum of survivors is still at least threshold-sized; K=5 with dropouts can drop to 1-2 survivors, at which point the sum equals an individual update. This is the most immediate practical failure: a dropout pattern can reduce a secure sum to a single client's update.
   - The median/quantile clip replacements (b2, b6, b10) each expose one bit or one range check per client per round.

5. Clipping under SecAgg: the options with citations are (i) fixed clip S (McMahan et al. b3), (ii) adaptive clip with one bit per client (Andrew et al. b2), (iii) range/norm proof (RoFL b6, ACORN b10, EIFFeL b7). Our current "2x median of norms" rule needs per-client norms; the cheapest compatible replacement is (ii), with the recalibration issues noted in b2.

6. Honest claim the literature supports: "The server receives only aggregated (summed) updates under a SecAgg protocol with dropout tolerance, against an honest-but-curious server with a cohort of at least t participants" [Bonawitz 2017, snippet]. Not supported at K=5 with dropouts, and not against a malicious server (a4, a3). Do not write "data never leaves the device" without these qualifiers.

7. Reporting: MIA results must be shown with TPR at low FPR for the attack family used, with the number of shadow models stated (LiRA's own numbers need 256 shadows for low-FPR, see a13). With our shadow budget, report AUC with a bootstrap CI and say that low-FPR numbers were not estimated.

---

## 7. Flat table of ALL sources

Columns: # | citation | year | URL | topic (a-e) | verified by fetch? (yes/no) | what was fetched

| # | citation | year | URL | topic | verified by fetch? | what was fetched |
|---|---|---|---|---|---|---|
| 1 | Sun, Li, Li, Ding. Improving LoRA in Privacy-preserving Federated Learning (ICLR 2024), arXiv 2403.12313 | 2024 | https://arxiv.org/abs/2403.12313 ; https://arxiv.org/html/2403.12313v1 | a | yes | abs page; HTML v1 |
| 2 | Chen, Luo, Deng, Liu, Xu, Fu, Jia. Reconstructing Training Data from Adapter-based Federated LLMs (WWW 2026), arXiv 2601.17533 | 2026 | https://arxiv.org/html/2601.17533v1 | a | yes | HTML v1 |
| 3 | Boenisch et al. When the Curious Abandon Honesty, arXiv 2112.02918 | 2021 (rev. 2023) | https://arxiv.org/abs/2112.02918 | a, e | yes | abs |
| 4 | Pasquini, Francati, Ateniese. Eluding Secure Aggregation via Model Inconsistency (CCS 2022), arXiv 2111.07380 | 2021 (v5 2022) | https://arxiv.org/abs/2111.07380 | a, e | yes | abs |
| 5 | Lam, Wei, Brooks, Reddi, Mitzenmacher. Gradient Disaggregation (ICML 2021), arXiv 2106.06089 | 2021 | https://arxiv.org/abs/2106.06089 | a, e | yes | abs |
| 6 | Zhu, Liu, Han. Deep Leakage from Gradients, arXiv 1906.08935 | 2019 | https://arxiv.org/abs/1906.08935 | a | yes | abs |
| 7 | Balunovic, Dimitrov, Jovanovic, Vechev. LAMP (NeurIPS 2022), arXiv 2202.08827 | 2022 | https://arxiv.org/abs/2202.08827 | a | no | search snippet only |
| 8 | Petrov, Dimitrov, Baader, Muller, Vechev. DAGER (NeurIPS 2024), arXiv 2405.15586 | 2024 | https://arxiv.org/abs/2405.15586 | a | no | search snippet only |
| 9 | Melis, Song, De Cristofaro, Shmatikov. Exploiting Unintended Feature Leakage in Collaborative Learning (S&P 2019), arXiv 1805.04049 | 2018 (pub 2019) | https://arxiv.org/abs/1805.04049 | a | yes | abs |
| 10 | Nasr, Shokri, Houmansadr. Comprehensive Privacy Analysis of Deep Learning (S&P 2019), arXiv 1812.00910 | 2018 | https://arxiv.org/abs/1812.00910 | a, d | yes | abs |
| 11 | Duan et al. Do Membership Inference Attacks Work on LLMs? (COLM 2024), arXiv 2402.07841 | 2024 | https://arxiv.org/abs/2402.07841 | a, d | yes | abs |
| 12 | Mireshghallah, Goyal, Uniyal, Berg-Kirkpatrick, Shokri. Quantifying Privacy Risks of Masked LMs using MIAs, arXiv 2203.03929 | 2022 | https://arxiv.org/abs/2203.03929 | a, d | yes | abs |
| 13 | Carlini et al. Membership Inference Attacks From First Principles (S&P 2022), arXiv 2112.03570 | 2021 | https://arxiv.org/abs/2112.03570 ; https://ar5iv.labs.arxiv.org/html/2112.03570 | a, d | yes | abs; ar5iv HTML (first 100k chars) |
| 14 | Watson, Guo, Cormode, Sablayrolles. On the Importance of Difficulty Calibration in MIAs (ICLR 2022), arXiv 2111.08440 | 2021 | https://arxiv.org/abs/2111.08440 | a, d | yes | abs |
| 15 | Bonawitz et al. Practical Secure Aggregation for Privacy-Preserving ML (CCS 2017), ePrint 2017/281 | 2017 | https://research.google/pubs/practical-secure-aggregation-for-privacy-preserving-machine-learning/ | b, e | no | search snippet only (Google Research page); ePrint 2017/281 not confirmed |
| 16 | Andrew, Thakkar, McMahan, Ramaswamy. Differentially Private Learning with Adaptive Clipping (NeurIPS 2021), arXiv 1905.03871 | 2019 (v4 2021) | https://ar5iv.labs.arxiv.org/html/1905.03871 | b | yes | ar5iv HTML (arXiv PDF was binary) |
| 17 | McMahan, Ramage, Talwar, Zhang. Learning Differentially Private Recurrent LMs (ICLR 2018), arXiv 1710.06963 | 2017 | https://arxiv.org/abs/1710.06963 | b | yes | abs |
| 18 | Kairouz, Liu, Steinke. The Distributed Discrete Gaussian Mechanism for FL with SecAgg (ICML 2021), arXiv 2102.06387 | 2021 | https://arxiv.org/abs/2102.06387 | b | yes | abs |
| 19 | Agarwal, Kairouz, Liu. The Skellam Mechanism for DP Federated Learning (NeurIPS 2021), arXiv 2110.04995 | 2021 | https://arxiv.org/abs/2110.04995 | b | no | search snippet only |
| 20 | Lycklama et al. RoFL: Robustness of Secure Federated Learning, arXiv 2107.03311 | 2021 | https://arxiv.org/abs/2107.03311 | b | no | search snippet only |
| 21 | Roy Chowdhury, Guo, Jha, van der Maaten. EIFFeL: Ensuring Integrity for FL (CCS 2022), arXiv 2112.12727 | 2021 | https://arxiv.org/abs/2112.12727 | b | yes | abs |
| 22 | Corrigan-Gibbs, Boneh. Prio (NSDI 2017), arXiv 1703.06255 | 2017 | https://arxiv.org/abs/1703.06255 | b | no | search snippet only |
| 23 | Bell, Gascon, Lepoint, Li, Meiklejohn, Raykova, Yun. ACORN: Input Validation for Secure Aggregation (USENIX Sec 2023), ePrint 2022/1461 | 2022 | https://www.usenix.org/conference/usenixsecurity23/presentation/bell | b | no | search snippet only |
| 24 | Bell, Bonawitz, Gascon, Lepoint, Raykova. Secure Single-Server Aggregation with (Poly)Logarithmic Overhead (CCS 2020), ePrint 2020/704 | 2020 | https://eprint.iacr.org/2020/704 | b, e | no | eprint returned 403; search snippet only |
| 25 | Kadhe, Rajaraman, Koyluoglu, Ramachandran. FastSecAgg, arXiv 2009.11248 | 2020 | https://arxiv.org/abs/2009.11248 | b | yes | abs |
| 26 | So, Guler, Avestimehr. Byzantine-Resilient Secure Federated Learning (JSAC), arXiv 2007.11115 | 2020 | https://ar5iv.labs.arxiv.org/html/2007.11115 | b | yes | ar5iv HTML (first 100k chars) |
| 27 | Pillutla, Kakade, Harchaoui. Robust Aggregation for FL, arXiv 1912.13445 | 2019 | https://arxiv.org/abs/1912.13445 | b | no | search snippet only |
| 28 | Halko, Martinsson, Tropp. Finding Structure with Randomness (SIAM Review 2011), arXiv 0909.4061 | 2010 (SIAM 2011) | https://ar5iv.labs.arxiv.org/html/0909.4061 | c | yes (ar5iv, fetch tool summary; PDF binary) | ar5iv HTML (first 100k of 278k chars) |
| 29 | Rothchild et al. FetchSGD (ICML 2020), arXiv 2007.07682 | 2020 | https://arxiv.org/abs/2007.07682 | c | yes | abs |
| 30 | Blocki, Blum, Datta, Sheffet. The JL Transform Itself Preserves DP (FOCS 2012), arXiv 1204.2136 | 2012 | https://arxiv.org/abs/1204.2136 | c | yes | abs |
| 31 | Kenthapadi, Korolova, Mironov, Mishra. Privacy via the JL Transform, arXiv 1204.2606 | 2012 | https://arxiv.org/abs/1204.2606 | c | no | search snippet only |
| 32 | Carlini, Liu, Erlingsson, Kos, Song. The Secret Sharer, arXiv 1802.08232 | 2018 | https://arxiv.org/abs/1802.08232 | d | yes | abs (exposure definition not on abs page) |
| 33 | Kairouz, McMahan et al. Advances and Open Problems in FL, arXiv 1912.04977 | 2019 | https://arxiv.org/abs/1912.04977 | e | yes | abs (privacy chapter not in fetched text) |
| 34 | Giskard: Byzantine robust and private aggregation for decentralized learning, arXiv 2606.19129 | 2026 | https://arxiv.org/pdf/2606.19129 | b | no | search snippet only (treat as unverified) |

Verified by fetch: 23 of 34 (entries 1, 2, 3, 4, 5, 6, 9, 10, 11, 12, 13, 14, 16, 17, 18, 21, 25, 26, 28, 29, 30, 32, 33). Of these, 13, 16, 26 and 28 were read as ar5iv/HTML pages, and 28 was read through a fetch-tool summary of the first 100k characters. Many abstract-only fetches (e.g. 3, 4, 5, 6, 9, 10, 11, 12, 14, 17, 18, 21, 29, 30, 32, 33) do not contain the theorem or numerical details the brief asked for; those fields are marked "not on the page". Entries 7, 8, 15, 19, 20, 22, 23, 24, 27, 31, 34 are snippet only.

Not covered (time budget): Kerkouche et al. (search not done), FLAME (USENIX 2022), Sendros et al. (not included: the project flags it as not findable), TAG, Decepticons, APRIL, FILM, iDLG, data-extraction-from-LoRA papers beyond UTR, Bell et al. CCS 2020 full text, Bonawitz full text, FFA-LoRA PDF experimental tables beyond the HTML v1 extraction, DeLong / bootstrap references for AUC CIs, Ye et al. exact MIA test, Nasr 2019 numeric results, Prio full text, EIFFeL threat model.

---

## Five most important findings for us

1. Andrew et al. (NeurIPS 2021) gives an exact one-bit-per-client adaptive clip, C <- C exp(-0.2 (b~ - gamma)), sigma_b = m/20, Theorem 1 with z_Delta = (z^-2 - (2 sigma_b)^-2)^(-1/2). This is the most direct SecAgg-compatible replacement for our median-of-norms clip. Caveat: tuned for m ~ 100; at K = 5 the noise is huge relative to the count, and the one bit per client leaks a norm threshold.
2. Pasquini et al. (CCS 2022) and Boenisch et al. show that a malicious server can break SecAgg (model inconsistency; trap weights). Our server chooses the init (the full-rank base-gradient upload and the SVD-based A), so an honest claim requires a validated broadcast model, not just SecAgg.
3. Lam et al. (ICML 2021) show disaggregation from repeated sums with participation information; at K = 5 with partial participation and dropouts, a secure sum can reduce to one client's update. This makes SecAgg's privacy claim for our cohort size weak without a minimum-survivor rule.
4. Halko et al. (SIAM 2011): the range finder touches A only through Y = A Omega (linear). So a SecAgg sum of per-client sketches equals the sketch of the pooled gradient exactly. The error bound is loose (factor about sqrt(k+p) sqrt(n) for p = 5), so only the algebra, not the accuracy, is guaranteed.
5. UTR (WWW 2026, arXiv 2601.17533) reports near-perfect reconstruction of short sequences from adapter gradients at small batch and says its attack does not directly transfer to other PEFT methods. We have no published result on B-only LoRA inversion with frozen A; this is an open risk to test, and the base-gradient upload at init is a much larger leak than B-updates.

Honesty notes:
- No theorem, number or quote here was produced without a fetch, except where marked snippet only or [interpretation].
- Halko et al. and Andrew et al. theorem constants come from fetch-tool summaries of the HTML/ar5iv versions; re-check against the paper before any citation.
- Carlini et al. Table I numbers are as extracted from ar5iv; confirm against the PDF.
- The exposure definition in the Secret Sharer paper is NOT verified here.
- No Lean check was run: nothing here is labelled proved. Any derivation we write from these (for example the range-finder linearity argument in implication 3) is [derived, Lean pending] under agent.md.
