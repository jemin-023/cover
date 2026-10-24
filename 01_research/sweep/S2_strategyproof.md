# Topic 2: strategyproof / incentive-compatible FL aggregation weights. Sweep log (2026-10-22)

Status: stopped early. The session's WebSearch budget ran out after about 37 queries (the last 4 failed), and the coordinator
then asked me to wrap up. The final novelty checks listed under "Not checked" were NOT run.

## Queries run
- strategyproofness of the geometric median El-Mhamdi Farhadkhani Guerraoui Hoang → WebSearch → 1 (paper; full PDF text read)
- strategyproof federated learning aggregation truthful clients → WebSearch → 3 (2412.00980, 2407.15402, SCOPE-FL 2606.18384)
- Mechanisms that incentivize data sharing in FL Karimireddy Guo Jordan → WebSearch → 1 (+2309.11722); ar5iv full text read
- strategyproof linear regression Chen Podimata Procaccia Shah → WebSearch → 1
- FL clients misreport data size, incentive-compatible weights → WebSearch → 3 (2412.00980, FedDua 2504.12577, secure weighted agg.)
- collaborative learning, strategic agents, IC mean estimation → WebSearch → 3 (2306.06351, 2407.15881, Makhdoumi et al. NeurIPS'25)
- truthful mean estimation, Clinton Chen Zhu Kandasamy → WebSearch → 2
- Dorner Konstantinov Pashaliev Vechev, honesty among competitors → WebSearch → 1 (HTML full text read)
- moving phantom / budget aggregation, Freeman et al. → WebSearch → 2
- inverse-variance weighting manipulation in meta-analysis → WebSearch → 1 (spurious precision / MAIVE)
- peer prediction FL gradient reports → WebSearch → 3 (2007.10596, 2603.28434, Feng-Yu-Chen NeurIPS'22)
- strategic clients in federated fine-tuning LLM LoRA → WebSearch → 3 (WinFLoRA 2602.01126, KFCA 2605.04747, HermesHFL 2607.11528)
- Shapley contribution manipulation FL → WebSearch → 2 (2602.21721, 2505.23246)
- truthful univariate estimators Caragiannis Procaccia Shah → WebSearch → 1 (+Kahng et al. ICML'20)
- Licchavi, strategyproof learning (Farhadkhani-Guerraoui-Hoang) → WebSearch → 1
- strategic number of local steps / effort in FL → WebSearch → 0 on τ-manipulation (only Multiplayer FL / PEARL-SGD)
- sybil-proof FL weights → WebSearch → 2 (SybilWall 2306.15044, Fung et al. RAID'20)
- Murhekar et al. NeurIPS'23, incentives in FL → WebSearch → 2 (+Blum et al. ICML'21 title)
- geometric-median SP follow-ups 2024–25 → WebSearch → 0 SP follow-ups found (only 2504.01504, a robustness paper)
- free-rider attacks, Fraboni Vidal Lorenzi → WebSearch → 1
- IC estimation with self-reported noise / strategic sensors → WebSearch → 3 (1908.04780, 2004.00582, Dobakhshari CDC'16)
- truthful mechanism for declared data quantity in FL → WebSearch → 3 (2505.12010, 2502.00494, 2309.11722)
- Tsoy-Konstantinov strategic data sharing → WebSearch → 1
- strategic FL at ICLR/ICML/NeurIPS 2025 → WebSearch → 2 (strategic-fl-sim workshop, 2507.12439)
- Cai-Daskalakis-Papadimitriou COLT'15 → WebSearch → 1
- false-name-proof weighted aggregation (Todo-Iwasaki-Yokoo) → WebSearch → 1
- FedNova misreported local steps → WebSearch → 0 (junk results)
- dishonest clients report local iterations → WebSearch → 1 (FedDua; verifiable-FL survey 2202.08310)
- approx. SP mean estimation / clipping / bounded influence → WebSearch → 1 (Zampetakis-Zhang AISTATS'23)
- Robust Sparse Voting (Allouah et al.) → WebSearch → 1
- incentive-FL surveys → WebSearch → 2 (2106.15406, 2510.14208)
- strategyproof meta-analysis / IC pooled estimators → WebSearch → 2 (Eliaz-Spiegler IC estimators; Perote-Peña)
- "unit force" bounded-influence voting → WebSearch → 0 new
- Border-Jordan multidimensional SP → WebSearch → 1 (Barberà-Massó-Serizawa; Kim-Roush cited in GM paper)
- mechanism design for LLM fine-tuning with multiple reward models → WebSearch → 1
- strategyproof RLHF → WebSearch → 1
- WebFetch (primary pages): 2412.00980 (HTML), 2305.16272 (HTML), 2207.04557 (ar5iv), 2106.02394 (PDF via pdftotext),
  2602.01126 (HTML), plus abstract pages of 2504.12577, 2407.15402, 2502.00494, 2505.12010, 2306.06351, 2503.09561,
  2605.04747, 2407.15881.

## Closest prior work
| paper | what it proves / does | relevance to us |
|---|---|---|
| El-Mhamdi, Farhadkhani, Guerraoui, Hoang, AISTATS 2023, arXiv 2106.02394 (full text read) | Def. α-SP: ‖GM(t,θ)−t‖ ≤ (1+α)‖GM(s,θ)−t‖ for all t,s,θ. Thm 1: for d≥2 the geometric median is not α-SP for any α. Thm 2: with V iid voters it is *asymptotically* SKEW(H∞)-SP, where H∞ is the Hessian of the limit loss. Thm 3: a Σ-skewed GM improves α for S-skewed preferences. Unweighted voters only. | Best "content-channel" SP result. Each voter has unit pull, so scaling an update or claiming more data cannot raise pull magnitude. It has no data-size / τ / variance weights. |
| Chakarov, Tsoy, Minchev, Konstantinov, arXiv 2412.00980 (v2 2025; HTML read) | FedSGD. The client sends a·g + b·ξ with \|a\|≥1. Budget-balanced payment p_t^i = C_t(‖m_i‖² − mean_{j≠i}‖m_j‖²). Thm 5.1: (√2LGε/N)-Bayesian IC, and the best response is ε-close to truthful. Thm 5.2: payment bound. Thm 5.3: O(1/(NT)) rate. Assumes strong convexity and bounded heterogeneity ζ,ρ. | The only work that penalises the **update-norm / scaling** channel, and it needs **money**. It does not cover n_k, τ_k, or variance reports. |
| Dorner, Konstantinov, Pashaliev, Vechev, NeurIPS 2023, arXiv 2305.16272 (HTML read) | Competing clients add noise and bias to their messages. Cor 4.2: no Nash equilibrium with finite attacks. Thm 5.1/5.2: a deviation-from-mean penalty C‖m_i − m̄‖² (with payments), or extra noise in the returned model (without payments), makes honesty a NE. Thm 6.1 covers SGD. Equal n, one update per round, not collusion-proof. | Gives the "penalise deviation from peers" template. Weights, data size, and local steps are explicitly not modelled. |
| Karimireddy, Guo, Jordan, arXiv 2207.04557 (NeurIPS'22 workshop; ar5iv read) | Thm 3.4: naive FL has an equilibrium where only the lowest-cost agent contributes (free-riding). Thm 4.2: "accuracy shaping" has a unique data-maximising NE with no payments. The server **observes** contributed data, and costs are verifiable. | Covers the data-quantity *effort* problem, not *misreporting* n_k. |
| Doshi, Ghosh, Nath, arXiv 2505.12010 (abstract only) | UPBReD / 2P-UPBReD (full contribution is dominant with budget-balanced transfers) and T-2P-UPBReD (approximately truthful gradients). **Impossibility:** no payment rule can reward unverifiable contributions unless something the centre observes depends on the data actually used. | Supports building weights on *observables* rather than reports. |
| Chen, Zhu, Kandasamy, NeurIPS 2023, arXiv 2306.06351 (abstract) | Normal mean estimation with costly sampling. Others' data is corrupted in proportion to how far an agent's report deviates. NIC, IR, social penalty ≤ 2×OPT. | Collaborative-estimation mechanism, not FL weights. |
| Clinton, Chen, Zhu, Kandasamy, ICML 2025, arXiv 2407.15881 (abstract) | Heterogeneous costs: an IR NE with an O(√m)-approximate social penalty, and Ω(√m) is unavoidable for any NIC mechanism. | Gives a lower-bound template (a price of truthfulness). |
| Chen, Podimata, Procaccia, Shah, EC 2018, arXiv 1805.10693 (abstract/snippet) | Group-strategyproof "generalized resistant hyperplane" regression in any dimension, via a discrete ham-sandwich theorem. Agents misreport only the response y. | Classical SP-estimation baseline. |
| Caragiannis, Procaccia, Shah, ICML 2016 (snippet) | The mean is manipulable and the median is SP. Characterises worst-case-optimal truthful 1-D estimators, which beat the median. | 1-D only. |
| Zampetakis & Zhang, AISTATS 2023 (abstract) | Reduction from robust estimation to *Bayesian approximately* SP facility location (Lugosi–Mendelson median). | Links robustness and approximate SP. |
| Allouah, Guerraoui, Hoang, Villemaud, AISTATS 2024 (abstract) | L-Lipschitz resilience: each voter moves the output by at most L. QrMed / Lipschitz-robustified mean / Mehestan. | A bounded-influence analogue of our influence ceiling, but not about incentives. |
| Kleine Buening, Gan, Mandal, Kwiatkowska, NeurIPS 2025, arXiv 2503.09561 (abstract) | Any SP RLHF algorithm is k× worse than optimal in the worst case. Pessimistic Median of MLEs is approximately SP and asymptotically optimal. | Price of SP in fine-tuning. |
| Sun et al., NeurIPS 2025, arXiv 2405.16276 (snippet) | LLM fine-tuning with reported reward models: truthful reporting fails without payments, and VCG-style payments with SW-Max training rules give DSIC. | Uses money, and is about reward models. |
| WinFLoRA, Kou et al., WWW 2026, arXiv 2602.01126 (HTML read) | Federated LoRA with DP noise. The server estimates σ̂_i from the residual off a leave-one-out PCA subspace of the others' B matrices, then sets w_i ∝ 1/(σ̂_i+τ). Thm 2 shows only that a stationary Markov equilibrium *exists*. No IC proof and no adversarial manipulation tested. | Closest *federated LoRA* weighting from observables. **Manipulable:** a client aligned with the subspace, or one copying the consensus, gets σ̂→0. |
| FedDua, Wu, Jin, Hao, Yu, ICME 2025, arXiv 2504.12577 (abstract) | Estimates n_k from uploaded gradients instead of trusting the declared size. Empirical only (+3.17%). | Targets the n_k channel with no guarantee. |
| Fraboni, Vidal, Lorenzi, AISTATS 2021, arXiv 2006.11901 (snippet) | Free-riders (and disguised free-riders adding noise) converge to the fair clients' aggregate under FedAvg/FedProx. Formal convergence results. | Attack class our weights must assign zero weight to. |
| KFCA, Witt et al., arXiv 2605.04747 (abstract) | Knowledge-free correlated agreement for **rewards** in federated LLM-adapter tuning. "Strictly truthful" under an honest majority with categorical reports. | Peer prediction applied to LoRA, but for rewards rather than weights. |
| Irsová, Bom, Havránek, Rachinger, "Spurious precision", CEPR DP17927 (snippet) | Reported SEs can be p-hacked. Inverse-variance weighting and funnel corrections break, and MAIVE uses sample size as an instrument. | The only variance-manipulation evidence found. It is econometric and gives no mechanism. |
| Others seen (abstract/snippet only) | Murhekar et al. NeurIPS'23 (NE plus budget-balanced payments for p-mean welfare); Freeman et al. (moving phantoms, SP under ℓ1); Licchavi 2106.02398; Truth-Shapley 2502.00494; Cai-Daskalakis-Papadimitriou COLT'15; strategic sensors 1908.04780; SybilWall 2306.15044; Tsoy-Konstantinov NeurIPS'23; SCOPE-FL 2606.18384 (client selection). | Background. |

## What is NOT done (gaps), with confidence
1. **No FL aggregation rule is proven non-manipulable in the metadata channels** (reported n_k, τ_k, σ_k²) **without payments.** Existing guarantees use money (Chakarov, Dorner, Sun, Murhekar) or assume observed data (Karimireddy). FedDua and WinFLoRA are empirical. *Confidence: medium-high.*
2. **FedNova's τ-report channel.** The normalised update Δ_k/τ'_k makes influence scale as τ_k/τ'_k, which is unbounded under misreporting. No paper analysing this was found. *Confidence: medium; only one query was run and it returned junk.*
3. **Strategic analysis of inverse-variance / random-effects (DerSimonian–Laird) weights.** Clients can fake low variance by reporting it or by sending smoothed or constant updates. Nothing was found beyond "spurious precision". This also applies to **CHORUS itself**: its EB weights trust within-client variance and π_k. *Confidence: medium-high.*
4. **Peer prediction / correlated agreement used as aggregation *weights*** with a "free-riders get zero weight" theorem. Found only for rewards (KFCA, MTPP 2603.28434, 2007.10596). *Confidence: medium-low; the final novelty search was not run.*
5. **Behavioural SP in τ** (a client choosing more local steps to pull harder) has no game-theoretic treatment. *Confidence: medium.*
6. **No 2024–26 follow-up on geometric-median SP** for weighted or federated settings. *Confidence: medium.*
- Not checked (budget): crowdsourcing "reliability-weighted aggregation + peer prediction" (Dasgupta–Ghosh, Shnayder et al. EC'16, Kong SODA'20, none verified here); IEEE TMC/TPDS incentive-FL on misreported local iterations; Lin et al. free-rider detection; Blum et al. ICML'21 details.

## Candidate ideas
**1. Information-capped influence via fresh-innovation agreement weights (IA-weights).**
- Core claim. The server residualises each update against the public history: the span of the last L global updates and the client's own last L updates. It then computes pairwise cosines c_kj of these residuals over a window. The reliability is λ_k = median over pairs of c_kj·c_kl/c_jl (Spearman triad), and the weight is w_k ∝ λ_k/(1−λ_k). Applied to scale-normalised updates, this gives four properties:
  - (i) exact invariance to update scaling and to any report of n, τ, σ²;
  - (ii) zero expected weight for every history-measurable strategy: copying the global update, disguised free-riding, or replaying own past updates (assumes peers' innovations form a martingale difference);
  - (iii) w ∝ 1/σ_k² (that is, IVW) for honest Gaussian clients;
  - (iv) robustness to a colluding minority through the median.
- Why FedNova+momentum fails. Its influence ∝ p'_k·τ_k/τ'_k·‖Δ_k‖ is unbounded under misreporting, and a free-rider keeps the full weight p_k.
- Closest prior work. WinFLoRA (manipulable by copying), KFCA (rewards, not weights), Dorner (payments), Fraboni (attack).
- **Toy check run** (numpy, 5 seeds, K=10, d=400; scratchpad only, not WORKLOG):
  - the weights matched IVW (0.568/0.182/0.087 vs 0.571/0.181/0.087);
  - ×10 scaling left the weights unchanged;
  - a copier got weight 0.000;
  - **but a Sybil twin was NOT stopped:** the pair took 0.83 of the weight versus the 0.57 owed to it;
  - **and the scale-normalised aggregate had worse MSE than uniform** (0.66 vs 0.46).
  So the weighting part works, but both aggregation and collusion need fixing before any claim.
- Novelty risk: medium. Cost: low (numpy plus a Flower strategy). The server needs individual updates, so it is not compatible with secure aggregation.

**2. Price of metadata-strategyproofness (supporting theorem).**
- Core claim. With unverifiable reports, no transfers, and utility increasing in own weight, SP implies report-independent weights (taxation-principle argument). The efficiency loss against IVW is then exactly K⁻²(Σσ_k²)(Σσ_k⁻²) (AM–HM). With observable-based weights (idea 1), the loss is 1+O(1/K). This gives a 3-point frontier: FedNova/IVW are manipulable, uniform is SP but inefficient, IA is in between.
- Why FedNova+momentum fails. It sits at the "efficient but manipulable" corner.
- Closest prior work. Moulin 1980 / Border–Jordan (not re-verified), Clinton et al. Ω(√m), Buening et al. k×.
- Novelty risk: high as a standalone result (folk), medium as a lemma for idea 1. Cost: trivial.

**3. Weighted / skewed geometric median of work-normalised LoRA directions, with weights from idea 1.**
- Core claim. Extend El-Mhamdi et al. Thm 2 to the weighted case: asymptotic α-SP in update content plus exact invariance to n, τ, scale. Conjecture: a client that aligns its direction with peers to gain weight loses pull toward its own target, which bounds the net gain.
- Why FedNova+momentum fails. Any weighted mean is arbitrarily manipulable by content.
- Closest prior work. 2106.02394, Licchavi.
- Novelty risk: medium (no follow-ups were found, but the proof is hard). Cost: medium to high.
