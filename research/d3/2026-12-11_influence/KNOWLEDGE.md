# KNOWLEDGE: bounding and attributing one client's influence in FL
Compiled 2026-12-11 from raw_notes_a.md, raw_notes_b.md, raw_notes_c.md. No new searches. Formulas are from the raw notes; items tagged [UNVERIFIED] were not checked against full text.

## 1. Bounding one client's influence (clipping, caps, robust aggregators)
- Flat per-user clip: pi(D,S) = D * min(1, S/||D||). McMahan et al. 2018, arXiv 1710.06963 (ICLR 2018). Guarantee: user-level DP via moments accountant. Per-layer clip S/sqrt(m).
- Average over expected weight: Delta = sum_k w_k Delta'_k / (qW), noise N(0, z^2 S^2/(qW)^2 I) (same paper). Sensitivity of the weighted sum is S*w_max. [epsilon table UNVERIFIED]
- Adaptive clip to a DP-estimated median norm: Andrew et al. 2021, arXiv 1905.03871 (NeurIPS 2021). No clip hyperparameter. [update rule UNVERIFIED]
- Centred clipping: v <- v + mean_i clip(x_i - v, tau), reference = previous aggregate/momentum. Karimireddy, He, Jaggi, arXiv 2012.10333 (ICML 2021). Per-worker influence bounded by tau-type terms [exact constant UNVERIFIED].
- Krum: pick vector with smallest sum of squared distances to n-f-2 nearest neighbours. Blanchard et al. 2017 (NeurIPS). Cost O(n^2(d + log n)). No LOO bound.
- Coordinate median / trimmed mean: Yin et al. 2018, arXiv 1803.01498 (ICML). Rates O(alpha/sqrt(n) + 1/sqrt(nm)) (median adds 1/n) [from snippet, UNVERIFIED against theorem].
- Geometric median (RFA): z = argmin sum_k alpha_k ||z - w_k||, Weiszfeld. Pillutla et al., arXiv 1912.13445 (IEEE TSP 2022). Breakdown 1/2. Cost 1-3x comm [UNVERIFIED].
- Nearest-neighbour mixing then robust rule: Allouah et al., arXiv 2302.01772 (AISTATS 2023). (f,kappa)-robustness, kappa = O(f/n) with NNM, Theta(1) without. Holds for f < n/2.
- Resilient averaging with momentum (RESAM): Farhadkhani et al., arXiv 2205.12173 (ICML 2022). Resilience symbol UNVERIFIED (lambda vs kappa).
- Weight caps / bounded-contribution user-level DP: NOT FOUND. Gap.

## 2. Attribution and contribution
- Federated Shapley (FedSV): Wang et al. 2020, arXiv 2009.06192. Order-aware Shapley from per-round updates, Monte Carlo. Cost: Monte Carlo over coalitions. LOO agreement: not verified.
- GTG-Shapley: Liu et al., arXiv 2109.02053 (2021; journal DOI 10.1145/3501811). Reconstructs coalition models from gradients; guided MC with truncation. Cost lower than classic MC-SV [numbers UNVERIFIED]. Authors report close match to true SV, esp. non-iid. Needs plaintext gradients.
- CGSV: Xu et al., NeurIPS 2021 ("Gradient-Driven Rewards..."). Score = cosine of client gradient with aggregate; no validation set. Bounded-error approximation claimed. LOO agreement: not verified.
- In-Run Data Shapley / TracIn: Wang et al., arXiv 2406.11011 (ICLR 2025 oral). Per-iteration Shapley accumulated over one run; ghost dot-products (1 backward pass for first order). No FL application found [UNVERIFIED].
- Fed-Influence: Xue et al., arXiv 2012.10936 (AAAI 2021). Influence from two consecutive global models; linear overhead, no retraining. Agreement with exact Fed-Influence: small bias on synthetic and FEMNIST. Pearson 0.62 in hardest setting [snippet only, UNVERIFIED].
- LOO and its self-inclusion bias: arXiv 2602.21721 (Jaramillo Velez et al., Feb 2026). Scores "Everybody-Else" (marginal difference, no self-evaluation) and "Fair-Private"; "Include-One-In" named only in ERCIM news, not the abstract. Claims SecAgg compatibility; no formulas or LOO-retraining agreement in abstract. LOO called "crude" because it self-evaluates.
- Manipulation of LOO: arXiv 2509.19921 (Self Improvement attack maximises own score). Self-inclusion lets a client inflate its score.
- Sendros, arXiv 2611.16065: NOT VERIFIED. Two searches did not find it. Do not cite.

## 3. What works under SecAgg (per-client scalars revealable)
- RoFL (Burkhalter, Lycklama et al., arXiv 2107.03311): ZKP norm-bound checks (L-inf per coordinate, L2 via squared-coordinate range proofs, Bulletproofs). Reveals pass/fail only. Costly. Follow-up RiseFL arXiv 2311.15310 for cheaper L2.
- EIFFeL (Roy Chowdhury et al., arXiv 2112.12727, CCS 2022): SAVI with public predicate as arithmetic circuit (e.g. squared-norm threshold). Reveals accept/reject. Abstract: 2.4 s/iter, 100 clients, 10% poisoning, MNIST [poster figure].
- ELSA (Rathee et al., ePrint 2022/1695, S&P 2023): malicious-secure aggregation. Per-client scalar disclosure and cosine/Shapley use NOT verified.
- Cosine under secret sharing: SecureDL arXiv 2404.17970; RFLPA arXiv 2405.15182; ByzSFL arXiv 2501.06953 (ZKP); ByzSecAgg arXiv 2302.09913 (listed only).
- Summary: pass/fail and aggregate-level scalars are SecAgg-safe. Per-client scores (CGSV, GTG, Fed-Influence, FedSV) need plaintext per-client updates, so are not SecAgg-compatible as published. 2602.21721 is the one claiming both.

## 4. Direction-based defences and dominance/fairness
- FLTrust: Cao et al., arXiv 2012.13995 (NDSS 2021). TS_i = ReLU(cos(g_i, g0)); rescale to ||g0||; TS-weighted mean. Root data under ~100 examples. Negative cosine gets zero weight.
- FoolsGold: Fung et al., arXiv 1808.04866. Pairwise cosine of historical updates lowers rate for sybil-like clients. O(n^2). Sybil misfire with independent noise [UNVERIFIED].
- FLAME: Nguyen et al., arXiv 2101.02281 (USENIX Sec 2022). HDBSCAN on cosine distance, median norm clip, Gaussian noise. Backdoor-focused.
- IPM attack: Xie, Koyejo, Gupta, arXiv 1903.03936 (UAI 2020). Malicious = -eps * honest mean: aggregate inner product with true gradient turns negative within bounded distance. Breaks median and Krum; cosine defences are the counter.
- FedNova: Wang et al., arXiv 2007.07481 (NeurIPS 2020). Normalise each client's update by its step count, weight by tau_eff = sum_i p_i tau_i [formula from memory, UNVERIFIED].
- HetLoRA: arXiv 2401.06432. Zero-padding then sparsity-weighted aggregation; high-rank clients dominate. Bias critique in arXiv 2602.13486 (raFLoRA) [snippet].
- FLoRA: arXiv 2409.05976 (NeurIPS 2024). Stacking, no averaging; global rank grows with clients. (2402.14353 is NOT FLoRA.)
- q-FFL: arXiv 1905.10497 (ICLR 2020). Objective sum_k p_k F_k^(q+1)/(q+1); q=0 is FedAvg. Up-weights high-loss clients [formula from memory, UNVERIFIED].
- Agnostic FL: arXiv 1902.00146 (ICML 2019). Minimax over mixture weights in simplex; worst-case mixture protection.
- No paper found giving "no client worse than local" guarantee [NOT FOUND].

## 5. Gaps for an equal-weight FedNova-style aggregator with 2x-median norm clip
- Norm clip at 2x median bounds magnitude, not direction. A weak client sending a sign-flipped or IPM-style update with norm under the clip passes the clip. Under equal weights its pull is 1/n of the clipped norm per round (derived arithmetic, not from a paper; no Lean check).
- Cosine/direction defences (FLTrust, FoolsGold, FLAME) are the candidates, but FLTrust needs a root dataset and FoolsGold needs repeated directions. Neither is shown against a fixed-direction push from one client.
- FedNova normalises by step count, not by norm; a weak client with few steps gets normalised up, so normalisation can amplify its update. Not checked against the paper.
- No weight-cap or bounded-contribution result for this aggregator was found (gap, see section 1).
- No SecAgg-compatible direction test beyond pass/fail ZKP checks (RoFL, EIFFeL) was found that reveals a cosine scalar safely (gap).
- Next: read 2007.07481 and 1905.10497 formulas; search FedLin, FedShuffle, FlexLoRA, FedRA, and leave-one-out cosine filters (all NOT CHECKED).

## 6. Unverified items (kept from raw notes)
- Sendros arXiv 2611.16065: not found; do not cite.
- Fed-Influence Pearson 0.62: snippet only.
- All epsilon tables, numeric rates, and kappa constants: UNVERIFIED unless stated.
- FedNova, q-FFL, Krum cost, RFA communication factor, RESAM symbol, Agnostic FL theorems: [UNVERIFIED].
- FoolsGold 2026 sybil-noise misfire: [UNVERIFIED].
- FLoRA 2026 follow-up arXiv 2602.16936: not read.
