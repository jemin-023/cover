# D7: Stronger aggregation baselines for federated LoRA with very uneven client compute (FedProx, FedOpt, MIFA, trimmed mean and median, tuned FedAvg, 2025-26 LoRA comparators)

Evidence tags: [abs] = abstract read; [abs+text] = full text checked (PDF extracted to text and read or grepped this session); [search] = search snippet or summary only. Everything under "Inferences" is reasoning for this harness (GPT-2 124M, LoRA r=8 with A frozen, 5 domain clients, T=40, local SGD, K from 1-30 to hundreds, 2-5 reporters per round). None of it is a measured result. Closed-form statements in Inferences are **[derived, Lean pending]** under agent.md and must not be cited as proved.

**Transfer caveat, applies throughout.** The two LLM-FL benchmarks that report baseline HPs, OpenFedLLM and FedLLM-Bench, used about 10 (FedLLM-Bench: 5-10) fixed local steps of AdamW, uniform compute, 7B Llama-2 with int8 and LoRA r=16-32. Their values (FedProx μ=0.01; FedAdam/FedYogi η_g=1e-3, τ=1e-3; FedAvgM momentum 0.5) are what those papers *reported*. They are not tuned recommendations for local SGD with K spanning 1 to hundreds. In those papers FedProx ≈ FedAvg, which fits a proximal term that is nearly inert at 10 steps.

## Q1. FedProx: μ grids, LoRA/LLM results, interaction with very different local step counts

### Takeaway
The original μ grid is {0.001, 0.01, 0.1, 1}. LLM-FL benchmarks report μ=0.01 and find FedProx ties or slightly loses to FedAvg with LoRA. Part of FedProx's original "systems heterogeneity" gain came from keeping stragglers' partial work, which our naive FedAvg already does. So in this setting FedProx is best seen as a soft cap on the strong clients' drift. Its μ should be scaled to η·K_strong, not copied.

### Cited Findings
- **Original grid and best values:** "we tune the best μ from the limited candidate set {0.001, 0.01, 0.1, 1}". On the five federated datasets of Fig. 1 the best μ were "1, 1, 1, 0.001, and 0.01". Learning rates were tuned on FedAvg (E=1, no systems heterogeneity) and reused for FedProx: synthetic 0.01, MNIST 0.03, FEMNIST 0.003, Shakespeare 0.8, Sent140 0.3. Batch size 10, 10 devices per round, no LR decay. [abs+text] — [FedProx, Li et al. 2018/MLSys 2020](https://arxiv.org/abs/1812.06127)
- **Adaptive-μ heuristic:** "increase μ by 0.1 whenever the loss increases and decrease it by 0.1 whenever the loss decreases for 5 consecutive rounds". μ was initialised to 1 (Synthetic IID) or 0 (Synthetic (1,1)). [abs+text] — [FedProx](https://arxiv.org/abs/1812.06127)
- **What the systems-heterogeneity comparison actually compared:** E=20, with stragglers given x∈U[1,E] epochs for 0/50/90% of devices. "FedAvg will simply drop these … stragglers … and FedProx will incorporate the partial updates". The paper states that "incorporating variable amounts of work (FedProx, μ = 0) is beneficial", and that μ>0 "can further improve convergence". So much of the headline gain is μ=0 partial-work inclusion versus a FedAvg that drops stragglers. [abs+text] — [FedProx](https://arxiv.org/abs/1812.06127)
- **On IID data:** "FedAvg is rather robust under device failure", and μ>0 "may slow convergence for IID data". [abs+text] — [FedProx](https://arxiv.org/abs/1812.06127)
- **OpenFedLLM HPs (Table 10):** FedProx μ = 0.01 in all six settings (General Alpaca-GPT4 2/20 clients, LoRA r=32; Finance 5/50, r=32; Medical 2/20, r=16; Code 2/10, r=32; UltraFeedback and HH-RLHF 2/5, r=8). FedAvgM momentum = 0.5. The paper says "We tune hyper-parameters for each FL method and report the chosen hyper-parameters in Table 10", but the searched grid is not given. Local work: "each available client trains for 10 steps using AdamW", cosine LR 5e-5→1e-6, 200 rounds, batch 16, Llama2-7B int8. [abs+text] — [OpenFedLLM, Ye et al. 2024](https://arxiv.org/abs/2402.06954)
- **OpenFedLLM results with LoRA:** General instruction tuning (Table 4), MT-Bench average: FedAvg 3.346, FedProx 3.201, SCAFFOLD 3.488, FedAvgM 3.456, FedAdagrad 3.350, FedYogi 3.244, FedAdam 3.413. MMLU: FedAvg 45.13, FedProx 44.97. On medical, "FedAvg, FedProx, and FedAdagrad perform the best on average". In value alignment, FedProx had higher helpfulness. [abs+text] — [OpenFedLLM](https://arxiv.org/abs/2402.06954)
- **FedLLM-Bench (NeurIPS 2024 D&B) results:** Llama2-7B, 8-bit, LoRA r=16, lr 2e-5 (IT) or 1e-4 (PA), 5-10 local steps, 50-200 rounds (Table 7: Fed-Aya 4/38 clients, 10 steps, 200 rounds; Fed-ChatbotIT 10/237, 5 steps, 100 rounds; Fed-WildChat 5/100, 10 steps, 100 rounds).
  - Fed-Aya average: FedAvg 4.90, FedProx 4.92, SCAFFOLD 4.97, FedAdam 4.71. Text: "FedAvg and FedProx are the two most effective algorithms here".
  - Fed-ChatbotIT open-ended average: FedAvg 5.51, FedProx 5.49.
  - Fed-ChatbotPA: FedAvg 5.75, FedProx 5.78.
  - Multi-turn WildChat: "FedAvg … consistently outperforms the best across metrics".
  - The authors explain the weak gains of drift-correction methods by pre-training and "a small number of local steps (e.g., 10), reducing the risk of overfitting on local datasets".
  - **No FedProx μ value appears** in the extracted text (see Gaps). [abs+text] — [FedLLM-Bench, Ye et al. 2024](https://arxiv.org/abs/2406.04845)
- **FedNova paper on FedProx:** It reports that FedNova with proximal local updates beats the original FedProx (CIFAR-10, non-LoRA). FedProx under heterogeneous local steps still has an objective inconsistency that FedNova's normalisation removes. [search] — [FedNova, Wang et al. 2020](https://arxiv.org/abs/2007.07481)
- **2025-26 federated-LoRA papers** list FedProx only as a generic drift baseline. I found no study varying local step counts across clients for LoRA-LLM with FedProx (see Gaps). [search] — [SDFLoRA](https://arxiv.org/abs/2601.11219)

### Inferences
- **Our naive FedAvg already aggregates partial work** (sample-size weights, no dropping). So the part of FedProx's original advantage that came from μ=0 is already in our baseline. Only the μ>0 drift-damping can add anything.
- **Scale of the proximal term [Lean-checked: `Audit.Dec09.proxIter_closed`, `prox_saturation` (ημ ≤ 1, constant gradient: deviation ≤ ‖g‖/μ), `prox_contraction` (1 − ημK ≤ (1−ημ)^K ≤ exp(−ημK)), `prox_cap`].** With local SGD at step size η on f_i + (μ/2)‖θ−θ_g‖², the prox part multiplies the deviation from θ_g by (1−ημ) each step. Over K steps the pull is ≈ exp(−ημK), and the deviation saturates near ‖∇f_i‖/μ.
  - Weak clients (K ≤ 30) have ημK ≪ 1 for any μ ≤ 1 at typical LoRA SGD learning rates, so FedProx leaves them untouched.
  - Strong clients (K in the hundreds) are capped at roughly 1/(ημ) "effective steps".
  - So FedProx acts here as a **soft local-step cap on strong clients**. That is a different mechanism from FedNova's exact normalisation, and a cruder one.
  - μ=0.01 copied from OpenFedLLM would be inert unless η·K_strong ≳ 100.
- **Recommended μ grid (≤ 6 configs).** μ ∈ {0, 0.01} ∪ {c/(η·K_strong) : c ∈ {0.1, 0.5, 1, 2}}, with η the tuned FedAvg client lr and K_strong the median strong-client step count. Hold client lr, server lr and momentum at the tuned FedAvg values. The prox term applies to the trainable B only, since A is frozen.
- **Expected outcome.** FedProx sits between untuned and tuned FedAvg, and below FedNova+momentum. Large μ will throttle the strong clients' useful progress (FedProx's own "may slow convergence" warning). The 5-domain data is strongly non-IID, which is the regime where the original paper found μ>0 most useful. That is the one place FedProx could beat FedAvg.

### Gaps
- FedLLM-Bench's FedProx μ and FedOpt server HPs were not in the extracted PDF text. They may be in the repo configs (github.com/rui-ye/FedLLM-Bench), which I did not read.
- FS-LLM (FederatedScope-LLM, [arXiv 2309.00363](https://arxiv.org/abs/2309.00363)): a text search of the v1 PDF found no FedProx or FedOpt HP values. Its benchmarks focus on PEFT algorithms (LoRA, prefix, P-tuning, prompt) under FedAvg. [abs+text, grep only]
- FedIT (Zhang et al., "Towards building the federated GPT") was not fetched this session, so I give no ID or HPs. Newer papers use "FedIT" as the name for naive LoRA-factor FedAvg.
- Flower baseline pages were not fetched, so I have no Flower FedProx/FedOpt reproduction HPs.
- No paper found that tests FedProx in LoRA-LLM FL with per-client local step counts ranging from 1 to hundreds.

## Q2. FedAdam / FedYogi / FedAdagrad (FedOpt): grids, defaults, τ sensitivity, evidence for LoRA/LLM FL

### Takeaway
Reddi et al. tuned client and server LR on half-decade log grids and τ over {1e-5,…,1e-1}, with β1=0.9 and β2=0.99. They found τ=1e-3 "almost as well" as any other value, and adaptive methods easier to tune than FedAvgM. In LLM-LoRA benchmarks, server-adaptive methods give no consistent gain over FedAvg (mixed, within about ±0.1 MT-Bench). With T=40 rounds and a frozen-A LoRA, the regime-setting parameters are τ relative to the update magnitude and β2's window.

### Cited Findings
- **Reddi et al., ICLR 2021: setup and defaults.**
  - "For FEDADAM and FEDYOGI, we fix a momentum parameter β1 = 0.9 and a second moment parameter β2 = 0.99". FedAdagrad uses β1=0. FedAvgM uses server momentum 0.9.
  - E = 1 local epoch. Clients per round: 10, or 50 for Stack Overflow NWP.
  - Selection by "average training loss over the last 100 rounds".
  - Rounds: 1500 for EMNIST CR, Shakespeare and SO; 3000 for EMNIST AE; 4000 for CIFAR. [abs+text] — [Adaptive Federated Optimization, Reddi et al.](https://arxiv.org/abs/2003.00295)
- **Grids (App. D.2).**
  - Base grid: client lr η_l ∈ {10^-3, 10^-2.5, …, 10^0.5}; server lr η ∈ {10^-3, 10^-2.5, …, 10^1}. These were refined for SO LR (η_l ∈ {10^-1,…,10^3}, η ∈ {10^-2,…,10^1.5}) and EMNIST AE.
  - "For all tasks, we tune τ over the grid: {10^-5, …, 10^-1}". [abs+text] — [Reddi et al.](https://arxiv.org/abs/2003.00295)
- **Best HPs (Tables 8-9).**
  - SO NWP: FedAdam/FedYogi log10(η_l, η) = (−1/2, −2), τ=10^-5; FedAvg (−1/2, 0); FedAvgM (−1/2, 0).
  - Shakespeare: FedAdam/FedYogi (0, −2), τ=10^-3; FedAvg (0, 0).
  - Best τ across tasks for Adam/Yogi ranged 10^-5 to 10^-1. [abs+text] — [Reddi et al.](https://arxiv.org/abs/2003.00295)
- **τ sensitivity:** "our results are relatively robust to τ … For nearly all tasks and optimizers, τ = 10^-3 works almost as well all other values". The exception is SO LR, where FedAdagrad is best and robust to τ. [abs+text] — [Reddi et al.](https://arxiv.org/abs/2003.00295)
- **Ease of tuning and LR coupling.**
  - For FedAvgM "there are only a few good values of η_l for each η", while FedAdam/FedYogi have "many good values". Hence they are "arguably easier to tune".
  - App. E.4: "a clear inverse relationship between client learning rate η_l and server learning rate η for FEDAVG and FEDAVGM". For adaptive optimizers the best η is more stable, so "tuning the client learning rate is more important". [abs+text] — [Reddi et al.](https://arxiv.org/abs/2003.00295)
- **Reddi Table 1 (last-100-round validation):**

  | Task | FedAdagrad | FedAdam | FedYogi | FedAvgM | FedAvg |
  |---|---|---|---|---|---|
  | SO NWP accuracy (%) | 23.8 | 25.2 | 25.2 | 23.8 | 19.5 |
  | Shakespeare | 57.5 | 57.0 | 57.2 | 57.3 | 56.9 |
  | CIFAR-100 | 47.9 | 52.5 | 52.4 | 52.4 | 44.7 |

  [abs+text] — [Reddi et al.](https://arxiv.org/abs/2003.00295)
- **Reddi's Algorithm 2 has no bias correction.** It initialises "v_{-1} ≥ τ²", updates m and v with β1 and β2, and steps x ← x + η m_t/(√v_t + τ). [abs+text] — [Reddi et al.](https://arxiv.org/abs/2003.00295)
- **LLM-LoRA HPs, OpenFedLLM Table 10.**
  - FedAdam η_g = 1e-3 and τ = 1e-3 (1e-4 for Medical).
  - FedYogi η_g = 1e-3, τ = 1e-3.
  - FedAdagrad η_g = 1e-2 (General, Finance) or 1e-3 (Medical, Code), τ = 1e-3. [abs+text] — [OpenFedLLM](https://arxiv.org/abs/2402.06954)
- **LLM-LoRA outcomes, OpenFedLLM.**
  - General MT-Avg: FedAdam 3.413, FedAdagrad 3.350, FedYogi 3.244 vs FedAvg 3.346. FedYogi has the best MMLU (45.79 vs 45.13).
  - Medical: "FedAdam achieves the best on 4 out of 9 metrics".
  - Conflict to note: the Table 4 caption calls FedYogi and SCAFFOLD "two better algorithms", yet FedYogi's MT-Avg (3.244) is below FedAvg (3.346). [abs+text] — [OpenFedLLM](https://arxiv.org/abs/2402.06954)
- **LLM-LoRA outcomes, FedLLM-Bench.**
  - Fed-Aya average: FedAdam 4.71, FedYogi 4.73, FedAdagrad 4.75 vs FedAvg 4.90.
  - Fed-ChatbotPA: FedAdam 5.52, FedYogi 5.48 vs FedAvg 5.75.
  - Fed-ChatbotIT: the text says "On average, FedAdagrad achieves the best performance", but the Average column shows FedAvg 5.51 vs FedAdagrad 5.48. FedAdagrad wins on HumanEval (15.85) and MMLU (46.48), so the claim holds only when averaging across differently scaled metrics. This is an internal inconsistency in the paper. [abs+text] — [FedLLM-Bench](https://arxiv.org/abs/2406.04845)
- **Field Guide:** "a server learning rate of 1.0 is not always optimal, even for FedAvg". It describes FedAdam/FedYogi as "more robust to hyperparameter changes". [abs+text] — [A Field Guide to Federated Optimization, Wang et al. 2021](https://arxiv.org/abs/2107.06917)

### Inferences
- **τ sets the regime [Lean-checked for the single bias-corrected step m = Δ, v = Δ²: `Audit.Dec09.adam_bounds`, `adam_sgd_regime`, `adam_sign_regime`; the multi-round β2 discussion below is not formalised].** For a coordinate whose aggregated pseudo-gradient |Δ| ≪ τ, the FedAdam step ≈ (η_g/τ)·m, i.e. SGD with momentum at lr η_g/τ. When |Δ| ≫ τ the step is sign-like with magnitude ≈ η_g. LoRA-B starts at zero and per-round B updates for GPT-2 at SGD learning rates may be ≲1e-3 per coordinate. So **measure the median |coordinate| of the aggregated ΔB in round 1-2 (call it τ_meas)** and compare it with 1e-3 before trusting Reddi's τ default.
- **β2=0.99 versus T=40.** The second-moment EMA window (~1/(1−β2) = 100 rounds) exceeds T. With Reddi's non-bias-corrected v (init ≈ τ²), v stays small for most of the run and FedAdam behaves like large-lr sign descent early. Check whether the implementation you plug in (e.g. Flower's FedAdam, torch Adam on the server) bias-corrects. If it does not, add β2=0.9 to the grid.
- **With 2-5 reporters**, Δ is high-variance round to round. Adaptive normalisation then amplifies noise in coordinates where the true signal is small. Expect FedAdam to be at best on par with COVER's heavy-ball momentum plus clipping, as in the LLM benchmarks where server adaptivity ≈ FedAvg ± 0.1 MT-Bench. FedYogi's additive v update is the more conservative variant under noisy Δ.
- **Grid (≤ 6 configs).** FedAdam with β1=0.9, β2=0.99 and client lr fixed at the tuned FedAvg value:
  - η_g ∈ {10^-3, 10^-2.5, 10^-2} × τ ∈ {10^-3, τ_meas} = 6 configs.
  - If budget allows, run FedYogi at the best (η_g, τ) as a single extra cross-check.
  - Following Reddi E.4, if one more knob is affordable it should be client lr, not server lr.
- FedAvgM (server SGD with momentum) is the non-adaptive cousin. COVER's server heavy-ball momentum makes "FedAvg + server momentum, tuned" the closest ablation, and it should be reported alongside FedAdam.

### Gaps
- No LLM-FL paper found that reports FedOpt with local *SGD* and heterogeneous K. Both benchmarks use AdamW clients with ~10 steps.
- I did not verify whether Flower's FedAdam strategy applies bias correction (Flower docs not fetched).
- The full search grids behind OpenFedLLM's reported η_g and τ are not given in the paper.

## Q3. MIFA: handling unavailability, departure and rejoin, memory, LoRA/LLM use, and comparison with FedAU and FedVARP

### Takeaway
MIFA keeps each client's latest update (normalised by the lr) and averages all N stored updates every round. Absent clients are represented by their last update. It needs an initial round in which everyone reports, and it never forgets a departed client. With N=5 and a B-only LoRA, memory is trivial (5×|B|). In FedAU's ICLR 2024 benchmark, MIFA and FedVARP were roughly level with or below FedAU, and the authors blame stale stored updates. No LoRA or LLM application of MIFA was found.

### Cited Findings
- **Mechanism.** MIFA "maintains an update-array {G_i} … that stores the latest updates for all devices". It is "impatient" (no waiting) and "augments the received updates of the active devices with the stored updates of the inactive devices".
  - Stored update: G_i = (1/η_t)(w_t − w^t_{i,K}). Inactive clients keep G_i^{t−1}.
  - Server step: w_{t+1} = w_t − η_t·(1/N)Σ_{i=1}^N G_i, uniform 1/N over all clients, not only reporters.
  - Its stated differentiator from asynchronous SGD: "we utilize the noisy updates of inactive devices more than once to avoid biasing against stragglers". [abs+text] — [MIFA, Gu et al. NeurIPS 2021](https://arxiv.org/abs/2106.04159)
- **Initialisation.** Algorithm 1 initialises G_i ← 0. The theory assumes τ(1,i)=0 for all i (everyone participates at round 1). In experiments "we deliberately include the first few rounds that MIFA needs to wait to receive responses from all devices for initializing the update-array". [abs+text] — [MIFA](https://arxiv.org/abs/2106.04159)
- **Memory.** The server needs "a huge array to store the latest update for each device, which scales with the model size and the total number of devices".
  - Alternative: each device stores its own previous update and sends the difference G_i^t − G_i^{t_i}. The server then keeps only the running average Ḡ, updated as Ḡ_t = Ḡ_{t−1} + (1/N)Σ_{i∈A(t)}(G_i^t − G_i^{t_i}). [abs+text] — [MIFA](https://arxiv.org/abs/2106.04159)
- **Experimental regime.** N=100 devices, two classes each, equal sample counts. Bernoulli availability with p_i = p_min·min(j,k)/9 + (1−p_min), p_min ∈ {0.1, 0.2}. η_0 = 0.1 decayed as η_0/t, weight decay 0.001, batch 100, local work = 2 epochs ("the actual number of local steps K depends on the size of the dataset"). Since sample counts are equal, K was the same across devices. 5 seeds. MIFA "is competitive with FedAvg with importance sampling, which requires knowledge of the participation probabilities". [abs+text] — [MIFA](https://arxiv.org/abs/2106.04159)
- **FedAU vs MIFA vs FedVARP (Table 1, test accuracy %).** N=250 clients, Dirichlet α_d=0.1, min p_n = 0.02, 5 seeds; "MIFA (250× memory)", "FedVarp (250× memory)".

  | Participation | Dataset | FedAU (K=50) | FedVarp | MIFA | Average participating | Known participation stats |
  |---|---|---|---|---|---|---|
  | Bernoulli | CIFAR-10 | 77.3 | 77.9 | 77.5 | 74.1 | 77.0 |
  | Bernoulli | CIFAR-100 | 52.1 | 49.2 | 48.4 | 48.8 | 50.6 |
  | Markovian | CIFAR-100 | 51.7 | 48.8 | 48.1 | 48.6 | 50.3 |

  [abs+text] — [FedAU, Wang & Ji, ICLR 2024](https://arxiv.org/abs/2306.03401)
- **FedAU's explanation.** "these baselines keep historical local updates, which may be outdated when some clients participate infrequently. Updating the global model parameter with outdated local updates can lead to slow convergence". FedAU itself has "virtually the same memory requirement as the standard FedAvg". MIFA and FedVARP need "additional memory in the order of N·d". [abs+text] — [FedAU](https://arxiv.org/abs/2306.03401)
- **LoRA/LLM use.** Searches found no paper applying MIFA to LoRA or LLM fine-tuning. Related stale-update work: [FedStale](https://arxiv.org/abs/2405.04171) and [FedAR](https://arxiv.org/abs/2407.19103), which approximates missing updates. [search]

### Inferences
- **Memory here is negligible [Lean-checked arithmetic: `Audit.Dec09.lora_b_memory`; the K_strong/K_weak ratio: `mifa_normalised`].** |B| = r·Σ_layers d_out over the adapted modules. For r=8 on GPT-2's fused c_attn (d_out=2304) in 12 layers, |B| = 8·2304·12 ≈ 221k params ≈ 0.9 MB fp32, so 5 clients need ≈ 4.4 MB. Scale linearly if MLP and c_proj are also adapted. MIFA's main cost objection (N·d) does not bite at N=5.
- **Heterogeneous K is the real issue.** G_i = (w_t − w_{i,K})/η is a *sum* of K gradients, so a strong client's stored update is ~K_strong/K_weak times larger and dominates the uniform 1/N average. MIFA was validated only with equal K. Two variants must be named:
  - (a) raw MIFA (strong clients dominate);
  - (b) MIFA with per-client step normalisation G_i/K_i, i.e. MIFA+FedNova. This is the fair variant, but it overlaps COVER's normalisation, so report it as such.
- **Departure and rejoin.** A permanently departed client's frozen G_i is reapplied every round for the rest of training. Each reuse moves the model along a direction computed at an increasingly stale w. On rejoin, its entry is simply overwritten. Add a staleness cap s_max (drop G_i, or decay it by γ^{age}, when age > s_max) as one HP, and report it.
- **Round-1 requirement.** Our rounds often have only 2-5 reporters, so the requirement conflicts with our availability pattern. Choices:
  - wait until all 5 have reported once, which costs rounds, so charge them;
  - use G_i=0 for not-yet-seen clients, which biases toward early reporters (FedAU's "average all" analogue).
- **Prediction.** MIFA helps most when a domain is absent for a few rounds and then returns. It hurts when the weak/strong pattern correlates with availability and stored strong updates are long stale. FedAU's CIFAR-100 result (MIFA ≈ "average participating") suggests no large gain should be expected.
- **Grid (≤ 6).** {raw, step-normalised} × s_max ∈ {∞, 5, 10 rounds}. Server lr and momentum come from tuned FedAvg. Init: wait-for-all, documented.

### Gaps
- No LoRA/LLM MIFA results found. No study of MIFA under permanent departure: the theory needs bounded staleness, but the exact assumption wording was not extracted.
- FedVARP's own paper was not re-read (it is in the team map); its numbers here are only those from FedAU's Table 1.

## Q4. Coordinate-wise trimmed mean and median: very few reporters, and the cost under benign non-IID heterogeneity

### Takeaway
With 2-5 reporters, trimming is degenerate or discards 40% of the information. Under benign but strongly non-IID data, median-type rules collapse onto majority directions and ignore minority clients. Karimireddy et al. measured CM at 80.4% vs 98.8% for averaging with zero attackers. The theory says heterogeneity lowers the breakdown point below 1/2 and forces an irreducible error. Here the baseline mainly tests whether COVER's gain is "just robustness".

### Cited Findings
- **No attackers, imbalanced non-IID MNIST (n=20), Table 1:** AVG 98.75, Krum 89.90, coordinate-wise median (CM) 80.36, RFA 82.60, centered clipping 98.78. In the IID case all are ≈98-98.8. This "corresponds to learning only the top 2-3 classes and ignoring the rest". [abs+text] — [Karimireddy, He & Jaggi, ICLR 2022 (bucketing)](https://arxiv.org/abs/2006.09365)
- **Mimic attack (Byzantine fraction 0.2, non-IID), Table 2:** AVG 92.73, Krum 37.33, CM 64.27, RFA 78.93, CClip 91.53. [abs+text] — [Karimireddy et al.](https://arxiv.org/abs/2006.09365)
- **Indistinguishability.** A weird update "may be because worker j might be malicious … It may also be because worker j has highly non-representative data … it is impossible for the server to distinguish". The lower bound says exact convergence is impossible under heterogeneity plus Byzantine workers (error floor ∝ δζ²). [abs+text] — [Karimireddy et al.](https://arxiv.org/abs/2006.09365)
- **Breakdown point under heterogeneity.** Robust learning requires f/n < 1/(2+B²), below the classical 1/2, where B is the gradient-dissimilarity growth parameter. Error is lower-bounded by order f/(n−(2+B²)f)·G², with a matching upper bound. [search] — [Allouah et al., NeurIPS 2023](https://arxiv.org/abs/2309.13591)
- **Survey-level tension.** Under non-IID data, robust aggregators may "trim off too many non-IID data points or model updates", and fairness and robustness conflict. [search; the snippet's exact attribution was unclear, and the hits included [arXiv 2210.08287](https://arxiv.org/abs/2210.08287) and [arXiv 2302.06079](https://arxiv.org/abs/2302.06079). Cite Karimireddy et al. above instead.]
- **The FedLLM-Bench Fed-Aya per-language results** show the minority-domain issue even without trimming: no FL method wins every language. [abs+text] — [FedLLM-Bench](https://arxiv.org/abs/2406.04845)
- Yin et al. 2018 β-trimmed mean and median are in the team map. Their ID was not re-fetched here.

### Inferences
- **Small-n arithmetic.** These follow from the definition: trim ⌊βn⌋ per side per coordinate.
  - n=2: the median equals the mean, and trimming 1 per side leaves nothing (undefined).
  - n=3: trimming 1 per side equals the median.
  - n=4: trimming 1 per side averages the middle 2.
  - n=5 with β=0.2: drop 1 per side, so 2 of 5 values are discarded per coordinate. This is equivalent to the median of n=5 only for β=0.4.
  - Implementation rule: use trimmed mean only when n ≥ 3, with k = min(⌊βn⌋, ⌊(n−1)/2⌋), and fall back to the mean for n ≤ 2. Document this fallback, because otherwise the baseline is undefined in many rounds.
- **Interaction with compute heterogeneity.** Without step normalisation, the strong clients' large-norm coordinates sit at the extremes and are trimmed first. The trimmed mean then de facto down-weights the most-trained domains, and the median follows the majority of weak/similar domains. With one-domain-per-client, every client is a "minority" of size 1. Trimming therefore systematically removes the most distinctive domain per coordinate, so expect higher worst-domain perplexity than FedAvg.
- **With f=0 attackers in our harness,** any gain over mean aggregation can only come from variance and outlier reduction, which COVER's 2×-median clipping and trust region already target. A trimmed-mean-on-normalised-updates baseline isolates whether COVER's gain is just robustness.
- **Grid (≤ 6).** {CM, TM k=1} × {raw, step-normalised updates} = 4 configs, plus 2 server-lr values for the best variant. Report per-domain metrics, not just the mean, because the failure mode is worst-domain degradation.

### Gaps
- No paper found that measures the fairness cost of trimmed mean or median in LLM/LoRA FL, or with n ≤ 5.
- The Allouah et al. bound is from a search summary only.

## Q5. How to tune naive FedAvg fairly (client lr, server lr, local steps): protocols and budgets

### Takeaway
Tune client and server LR **jointly**: the optimum lies on an inverse-proportional "staircase", and server lr = 1 is not always optimal. Select on validation or train loss with tuning seeds separate from evaluation seeds. Give every arm, COVER included, the same configuration budget. Under noisy federated evaluation, simple random or grid search is as good as fancy tuners. An untuned FedAvg is the first thing a reviewer will attack.

### Cited Findings
- **Field Guide on learning rates.** "a server learning rate of 1.0 is not always optimal, even for FedAvg … we strongly recommend tuning both learning rates". Because client and server LR "can be interdependent … these should generally be tuned simultaneously". Serial tuning "can potentially (but not always) lead to sub-optimal operating points". [abs+text] — [Field Guide, Wang et al. 2021](https://arxiv.org/abs/2107.06917)
- **Staircase vs rectangle.** For some algorithms the good (η_l, η_s) region is a staircase ("must be set inversely proportional"). For others it is rectangular, which lets you "first tune the server learning rate, then the client learning rate … avoids a quadratic blow-up". [abs+text] — [Field Guide](https://arxiv.org/abs/2107.06917)
- **Local steps.** More local steps reduce rounds but "can also reduce the quality of the learned model … it is beneficial to rigorously tune this hyperparameter". The guide prefers E epochs over fixed steps because of unequal client sizes. [abs+text] — [Field Guide](https://arxiv.org/abs/2107.06917)
- **Selection and seeds.**
  - Test-set tuning "is not usually a practical method". Use held-out validation clients or data.
  - Report best and second-best configurations to show sensitivity to grid resolution.
  - "use pseudo-random client sampling … to see how algorithms behave with the same sequence of sampled clients … varying the random seed … and plotting the mean and variance of results across trials". [abs+text] — [Field Guide](https://arxiv.org/abs/2107.06917)
- **Reddi et al.** select by train loss averaged over the last 100 rounds, because per-round loss is noisy with few clients. Their FedAvg grid was η_l ∈ 10^{−3…0.5} × η_s ∈ 10^{−3…1} in half-decade steps. The best FedAvg η_s was 10^0 on most tasks but 10^0.5 on CIFAR-100 and 10^1 on EMNIST AE (Table 8). [abs+text] — [Reddi et al.](https://arxiv.org/abs/2003.00295)
- **FedProx** tuned the lr once on FedAvg and shared it with FedProx. This favours neither method, but it does not re-tune lr per μ. [abs+text] — [FedProx](https://arxiv.org/abs/1812.06127)
- **Noisy evaluation (Kuo et al., MLSys 2023).** Even small evaluation noise (client subsampling, heterogeneity, privacy) can make state-of-the-art tuners no better than naive baselines. Random search on public proxy data is a strong, noise-robust alternative. [search] — [On Noisy Evaluation in Federated Hyperparameter Tuning](https://arxiv.org/abs/2212.08930)
- **Khodak et al.** frame FL tuning as hard because evaluation is on heterogeneous devices. They adapt standard tuners into baselines and propose FedEx (weight-sharing), which beats natural baselines by "several percentage points" on Shakespeare, FEMNIST and CIFAR-10 at equal budget. [abs] — [Federated Hyperparameter Tuning: Challenges, Baselines, and Connections to Weight-Sharing](https://arxiv.org/abs/2106.04502)
- **Charles et al.** Larger cohorts bring diminishing returns and generalisation issues, plus "training failures and fairness concerns" unique to FL. With our 2-5 reporters the opposite regime applies (high variance), which argues for averaging selection metrics over a window of rounds. [abs] — [On Large-Cohort Training for FL](https://arxiv.org/abs/2106.07820)
- **OpenFedLLM** states it tuned "hyper-parameters for each FL method", but reports only the chosen values, not budgets. [abs+text] — [OpenFedLLM](https://arxiv.org/abs/2402.06954)

### Inferences
- **Protocol for this harness, equal budget across arms, about 6 configs each.**
  - FedAvg: η_l ∈ {η_0·10^-0.5, η_0, η_0·10^0.5} × η_s ∈ {1, 10^0.5}, with η_0 the current default. Optionally add server momentum 0.9 as a 7th "FedAvgM" config, or count it under the FedOpt arm.
  - Selection metric: mean held-out validation loss (all 5 domains, equal-weighted) over the last 5-10 of 40 rounds.
  - Tuning seeds: 2, disjoint from the evaluation seeds. Evaluation: ≥3 fresh seeds from NEXT_STEPS.md, preregistered, with the same availability trace per seed across arms (the Field Guide's pseudo-random sampling).
  - Report best and second-best configurations.
- **Legitimate FedAvg knobs.** A cap on strong-client local steps (e.g. K_max ∈ {∞, 4·median K}) is a fair FedAvg knob, since FedAvg papers tune E. Per-client step normalisation is not, because that is FedNova.
- **Equal budget for COVER.** If COVER's own HPs (momentum, clip multiplier, trust-region radius) were tuned on more configs or seeds than a baseline, either cut COVER's budget or raise the baseline's. State the counts in the paper.

### Gaps
- No source gives an LLM-FL-specific tuning budget (number of configurations or seeds). The numbers above are a proposal.
- The Kuo et al. full text was not read; the summary comes from the abstract and search.

## Q6. Newer (2024-2026) federated LoRA aggregation baselines a judge would now expect

### Takeaway
The current standard comparator set is: FedIT (naive LoRA-factor FedAvg), FFA-LoRA, FedEx-LoRA, FLoRA, FlexLoRA, RoLoRA, and increasingly FedSVD, Fed-SB and LoRA-FAIR. FedSA-LoRA is a personalisation method. None of the papers below vary per-client compute or local steps; they vary ranks, client count and data heterogeneity. Since COVER freezes A, averaging B is already exact, so the "exact aggregation" methods test whether freezing A costs accuracy rather than whether COVER aggregates correctly.

### Cited Findings
- **FedEx-LoRA** (exact aggregation): adds the residual error to the frozen weights, sent server→client. The residual is a full d×d matrix, so communication is high. [search] — [arXiv 2410.09432](https://arxiv.org/abs/2410.09432); comm. note from [FedRot-LoRA](https://arxiv.org/abs/2602.23638)
- **FLoRA** (stacking): stacks client A and B, so aggregation is noise-free and handles heterogeneous ranks. Communication grows with the number of clients. [search] — [arXiv 2409.05976](https://arxiv.org/abs/2409.05976)
- **FedSA-LoRA** (ICLR 2025): shares only A; B stays local ("A learns general, B client-specific knowledge"). It targets personalisation and does not yield one global model. [search] — [arXiv 2410.01463](https://arxiv.org/abs/2410.01463); critique in [FLoRA-NA](https://arxiv.org/abs/2509.26399)
- **LoRA-FAIR:** server-side correction term plus initialisation refinement. Evaluated on ViT and MLP-Mixer. [search] — [arXiv 2411.14961](https://arxiv.org/abs/2411.14961)
- **FedSVD** (NeurIPS 2025): clients train only B, as in FFA-LoRA. The server multiplies the aggregated B by the previous A and refactorises by SVD, so A adapts over rounds. Gains are reported in private and non-private settings on GLUE tasks and HellaSwag. [search] — [arXiv 2505.12805](https://arxiv.org/abs/2505.12805)
- **Fed-SB:** an r×r trainable matrix between frozen factors, giving exact averaging and extreme communication savings. Compared against FedIT, FedEx-LoRA, FLoRA and FFA-LoRA, private and non-private. [search] — [arXiv 2502.15436](https://arxiv.org/abs/2502.15436)
- **RoLoRA:** alternating A/B updates across rounds, robust to data heterogeneity and few trainable params. [search] — [arXiv 2502.01755](https://arxiv.org/abs/2502.01755) (earlier version [2409.02346](https://arxiv.org/abs/2409.02346))
- **FedRot-LoRA (2026):** rotational alignment. Baselines in its tables are FedIT, FlexLoRA, FFA-LoRA and RoLoRA.
  - GLUE average (RoBERTa-L, r=4, Dirichlet 0.5), N=3: FedIT 0.871, FFA-LoRA 0.845, RoLoRA 0.886. N=50: FedIT 0.768, FFA-LoRA 0.772, RoLoRA 0.824.
  - Llama-3-8B: FFA-LoRA beats FedIT on HumanEval (0.385 vs 0.288) and GSM8K (0.436 vs 0.429).
  - Fixed local epochs (20 or 30); compute heterogeneity is not varied. [abs+text, partial page] — [arXiv 2602.23638](https://arxiv.org/abs/2602.23638)
- **Other 2025-26 entries** seen in searches but not read: [FLoRA-NA 2509.26399](https://arxiv.org/abs/2509.26399) (surrogate aggregated matrices; uses FedSA-LoRA and FFA-LoRA as baselines), [FedPA-LoRA 2608.15381](https://arxiv.org/abs/2608.15381), [FedAS-LoRA 2608.09742](https://arxiv.org/abs/2608.09742), [Fed-PLoRA 2602.16936](https://arxiv.org/abs/2602.16936) (heterogeneous one-rank adaptation), [SDFLoRA 2601.11219](https://arxiv.org/abs/2601.11219). [search]

### Inferences
- **Must-have for a judge:** FedIT (our naive FedAvg on LoRA, but with A trained too) and FFA-LoRA without COVER's server machinery, which is the clean ablation. FedSVD is the closest like-for-like 2025 comparator because it keeps B-only client training.
- **Nice-to-have:** FedEx-LoRA or Fed-SB as "exact aggregation" references, and FLoRA only if heterogeneous ranks are in scope.
- **Skip:** FedSA-LoRA, which is a different objective (personalised).
- **Framing:** none of these address compute heterogeneity. COVER can be positioned as orthogonal and stackable, for example COVER aggregation on top of FedSVD's refactorisation.

### Gaps
- Whether FedSVD, Fed-SB or LoRA-FAIR have been run with heterogeneous local step counts: none found.
- The exact baseline lists of FedSVD and LoRA-FAIR were not extracted.

## Q7. Compute estimate per baseline, and the implementation and decision table

### Takeaway
All baselines are cheap at this scale. Proximal and server-optimizer costs are O(|B|) per step or round, against a forward and backward pass of 124M parameters. MIFA memory is 5×|B|. The binding cost is the **tuning budget** (≤ 6 configs × 2 tuning seeds per arm), not per-round overhead.

### Cited Findings
- MIFA and FedVARP need "additional memory in the order of N·d". FedAU needs "virtually the same memory requirement as the standard FedAvg". [abs+text] — [FedAU](https://arxiv.org/abs/2306.03401)
- MIFA's per-device-difference variant moves the memory to clients; the server keeps only Ḡ. [abs+text] — [MIFA](https://arxiv.org/abs/2106.04159)
- Bucketing adds "negligible computational cost" to robust aggregators. [abs+text] — [Karimireddy et al.](https://arxiv.org/abs/2006.09365)
- FedAdam/Yogi/Adagrad keep server state m and v (Algorithm 2). [abs+text] — [Reddi et al.](https://arxiv.org/abs/2003.00295)

### Inferences
- **Cost estimates [|B| and the FedProx axpy fraction Lean-checked: `Audit.Dec09.lora_b_memory`, `prox_cost_fraction`; the FedAdam/FedYogi state counts are bookkeeping, not derivations]** (|B| ≈ 0.22M params if only c_attn is adapted; scale linearly otherwise):
  - FedProx: +1 axpy of size |B| per local step and +|B| memory per client for θ_g. Under 0.1% of step FLOPs.
  - FedAdam/FedYogi/FedAdagrad: +2|B| server state and O(|B|) per round.
  - MIFA: +N·|B| server memory (≈ 4.4 MB fp32 for N=5), O(N|B|) per round. Possibly extra wall-clock rounds if it waits for all clients initially.
  - Trimmed mean / median: an O(n log n·|B|) per-coordinate sort with n ≤ 5, so trivial.
  - Tuned FedAvg: zero per-round overhead, 6× runs for tuning.

**Table: implementation, grid, failure mode, cost**

| Baseline | How it plugs into `server_round(reports)` | HP grid (≤ 6 configs) | Expected failure mode here | Extra cost vs FedAvg |
|---|---|---|---|---|
| **FedAvg (tuned)** | Δ = Σ n_i Δ_i / Σ n_i over reporters; θ ← θ + η_s·Δ | η_l ∈ {η_0·10^-0.5, η_0, η_0·10^0.5} × η_s ∈ {1, 10^0.5}. Optional K_max cap on strong clients as an extra knob | Strong clients (hundreds of steps) dominate. Objective inconsistency toward their domains. Weak domains under-fit. High variance with 2 reporters | None per round; 6 tuning runs |
| **FedProx** | Client-side change: local loss + (μ/2)‖B − B_g‖². Server identical to tuned FedAvg | μ ∈ {0, 0.01} ∪ {c/(η_l·K_strong): c ∈ {0.1, 0.5, 1, 2}}, lr and server settings from tuned FedAvg | Literal μ=0.01 is inert (≈ FedAvg, as in OpenFedLLM and FedLLM-Bench). Large μ throttles strong clients' useful progress. Weak clients unaffected. Does not remove objective inconsistency (FedNova) | +|B| memory per client; +1 vector op per local step (<0.1%) |
| **FedAdam (+ FedYogi check)** | Δ = weighted mean of reporters' Δ_i; m ← β1 m + (1−β1)Δ; v ← β2 v + (1−β2)Δ²; θ ← θ + η_g m/(√v + τ). Check bias correction | Client lr = tuned FedAvg η_l; β1=0.9, β2=0.99 (0.9 if no bias correction); η_g ∈ {10^-3, 10^-2.5, 10^-2} × τ ∈ {10^-3, τ_meas = median abs(ΔB) in round 1} | Noisy Δ with 2-5 reporters gets amplified per coordinate. With β2 window > T=40 and v≈τ² init, early steps are sign-like and too large. LLM benchmarks show ≈ FedAvg ± small. Heterogeneous K is not addressed | +2|B| server state; O(|B|)/round |
| **MIFA** | Keep dict G[i] = Δ_i/η_l (optionally /K_i). Overwrite G[i] for reporters, keep others. Δ = (1/N)Σ_{i=1..N} G[i]; θ ← θ + η_s·η_l·Δ. Entries older than s_max are dropped or decayed | {raw, step-normalised G_i/K_i} × s_max ∈ {∞, 5, 10}. Server lr and momentum from tuned FedAvg. Init: wait until all 5 have reported, and charge those rounds | Raw: strong clients' large stored sums dominate. Departed clients' stale updates are reapplied for the rest of training. Needs everyone once at start. Its paper validated only equal K. FedAU shows MIFA ≤ FedAU / ≈ naive on CIFAR-100 | +N·|B| memory (≈ 4.4 MB at N=5, c_attn only); O(N|B|)/round |
| **Coordinate-wise trimmed mean / median** | Stack reporters' Δ_i; per coordinate drop k = min(⌊βn⌋, ⌊(n−1)/2⌋) from each end and average (median: middle value). Fall back to mean when n ≤ 2. θ ← θ + η_s·Δ | {CM, TM with k=1} × {raw, step-normalised Δ_i} plus 2 η_s values for the best variant | Undefined or degenerate at n ≤ 2. At n=5 it discards 2/5 per coordinate. With one domain per client it removes the most distinctive domain per coordinate, so worst-domain metrics drop (CM 80.4% vs avg 98.8% with zero attackers, non-IID MNIST). Strong clients' large-norm coordinates are trimmed first | O(n log n·|B|) sort, n ≤ 5, so negligible |
