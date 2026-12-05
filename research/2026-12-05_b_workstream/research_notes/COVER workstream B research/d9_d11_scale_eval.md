# D9/D11 — Scaling federated LLM fine-tuning on T4s, and evaluation/figures for non-specialist judges

Notes compiled 2026-12-05. Tags: **[abs+text]** = the arXiv full-text HTML page was fetched and read; **[abs]** = only the arXiv abstract page was read; **[search]** = search-result snippets or non-arXiv pages (Hugging Face model cards, GitHub READMEs, forums, docs). Several numbers in the arXiv HTML for OpenFedLLM and FS-LLM came out with doubled characters (e.g. "2020" for 20, "500500" for 500). Where a number was read that way, the note says so and names the cross-check that confirms it.

---

## 1. Benchmarks and setups: base models, clients (total / per round), partitions, rounds, local steps, LoRA rank, metrics

### Takeaway
Every standard federated LLM benchmark uses 7B-class models on A100/3090 GPUs, partial participation of about 10–20 % of 10–750 clients, 10–30 local steps per round, LoRA rank 8–32, and 15–500 rounds. They report final-round task scores in tables, and almost none report per-client or worst-client results. FlowerTune (NeurIPS 2025 D&B) is the only one that tests sub-1B models (SmolLM2-135M, Qwen2-0.5B) and shows a training-loss-vs-round figure.

### Cited Findings

**OpenFedLLM (arXiv 2402.06954)**
- Base model is Llama2-7B. It has 7 FL algorithms, 8 training datasets and "30+ evaluation metrics". The headline claim is that FL-tuned Llama2-7B beats GPT-4 on a financial benchmark. [abs] — [arXiv abs](https://arxiv.org/abs/2402.06954)
- **Clients:**
  - General instruction tuning: 20 clients, 2 sampled per round.
  - Finance: 50 clients, 5 per round.
  - Medical: 20 clients, 2 per round.
  - Code: 10 clients, 2 per round.
  - A "diverse domains" setting with 4 clients, one domain each (5k samples per client).
  - Value alignment: 5 clients, 2 per round.
  - The totals were rendered garbled ("2020", "55") but match FlowerTune Table 1 exactly (20/50/20/10). The per-round counts rest on OpenFedLLM alone. [abs+text] — [arXiv HTML](https://arxiv.org/html/2402.06954v1)
- **Partition:** either one dataset randomly split across clients, or each client gets a different source dataset. Value alignment uses an "IID split". No Dirichlet partition is used. [abs+text] — [arXiv HTML](https://arxiv.org/html/2402.06954v1)
- **Schedule:**
  - Rounds: 200 for instruction tuning, 100 for value alignment.
  - Local training: 10 local steps per round with AdamW.
  - Batch size: 16 (instruction tuning), 32 (value alignment).
  - LoRA: r = 32, α = 64 for instruction tuning; r = 8, α = 16 for value alignment.
  - Learning rate: cosine over rounds, 5e-5 → 1e-6 for instruction tuning; 5e-4 → 1e-5 for value alignment.
  - Max sequence length 512, base model int8.
  - 4.194 M trainable parameters vs 6,738 M in the base (~0.06 %).
  - One RTX 3090 for instruction tuning, one A100 for value alignment. "About 1–2 h per client for 100 rounds" on one GPU.
  - [abs+text] — [arXiv HTML](https://arxiv.org/html/2402.06954v1)
- **Metrics:**
  - General: MMLU, BBH, DROP, HumanEval and CRASS (close-ended); Vicuna-Bench and MT-Bench (open-ended).
  - Finance: accuracy and F1 on FPB, FiQA-SA, TFNS and NWGI.
  - Medical: 9 metrics.
  - Code: Pass@1 and BLEU.
  - Alignment: HHH and AdvBench.
  - **All quantitative results are tables.** The figures are schematics plus one bar comparison against GPT-4/3.5. There is no loss-vs-round plot and no per-client plot. [abs+text] — [arXiv HTML](https://arxiv.org/html/2402.06954v1)

**FedLLM-Bench (arXiv 2406.04845)**
- **Models and training:**
  - Llama2-7B (instruction tuning) and Alpaca-7B (preference alignment).
  - Learning rate 2e-5 (instruction tuning) and 1e-4 (alignment).
  - Batch size 16 / 8.
  - LoRA r = 16 with an 8-bit base. [abs+text] — [arXiv HTML](https://arxiv.org/html/2406.04845)
- **Clients (total / per round / rounds / local steps):**

  | Dataset | Clients total | Per round | Rounds | Local steps |
  |---|---|---|---|---|
  | Fed-Aya | 38 | 4 | 200 | 10 |
  | Fed-ChatbotIT | 237 | 10 | 100 | 5 |
  | Fed-WildChat | 100 | 5 | 100 | 10 |
  | Fed-WildChat multi-turn | 50 | 3 | 50 | 10 |
  | Fed-ChatbotPA | 747 | 10 | 200 | dynamic |

  That is roughly 1–10 % participation. [abs+text] — [arXiv HTML](https://arxiv.org/html/2406.04845)
- **Partition:** natural, by annotator, user ID or IP address, with minimum-size filters (e.g. fewer than 100 annotations removed in Fed-Aya; fewer than 200 samples removed in WildChat). [abs+text] — [arXiv HTML](https://arxiv.org/html/2406.04845)
- **Metrics:** MT-Bench, Vicuna bench, AdvBench, Ref-GPT4 (GPT-4 rating against a reference), MMLU and HumanEval. [abs+text] — [arXiv HTML](https://arxiv.org/html/2406.04845)
- **Fairness and figures:**
  - No explicit fairness or per-client metric.
  - Table 2 reports results per language and notes that **FL does not improve every language**. Fairness across high- and low-resource languages is named as future work.
  - Figures are data-distribution plots, t-SNE, sunburst charts and performance vs DP ε. [abs+text] — [arXiv HTML](https://arxiv.org/html/2406.04845)

**FS-LLM / FederatedScope-LLM (arXiv 2309.00363)**
- **Model and clients:**
  - LLaMA-7B (main) and OPT-2.7B (comparison).
  - Fed-CodeAlpaca: 9 clients, split by programming language.
  - Fed-Dolly: 8 clients, split by task category.
  - Fed-GSM8K-3: 3 clients, IID. [abs+text] — [arXiv HTML](https://arxiv.org/html/2309.00363v1)
- **Heterogeneity study:** a Dirichlet splitter re-partitions Fed-CodeAlpaca into 9 clients, with four α values "from 0.05 to 50.0" (intermediate values not given). [abs+text] — [arXiv HTML](https://arxiv.org/html/2309.00363v1)
- **Schedule and tuning:**
  - FedAvg, 500 rounds, 30 local steps, batch size 1. These numbers were rendered "500500/3030/11"; FedBiOT, from the same group, states 500 rounds and 30 local updates in plain text.
  - Learning-rate grid {1e-4, 3e-4, 5e-4, 1e-3, 3e-3, 5e-3}.
  - Half precision, three seeds, results as mean ± SD.
  - [abs+text] — [arXiv HTML](https://arxiv.org/html/2309.00363v1); [FedBiOT HTML](https://arxiv.org/html/2406.17706v1)
- **Reports Global / Fed / Local side by side** (Table 2, LLaMA-7B LoRA):
  - Fed-CodeAlpaca: Global 13.54±0.24, Fed 13.29±0.10, Local 10.99±0.77.
  - Fed-Dolly: 46.25±0.44 / 46.57±0.24 / 43.98±1.38.
  - GSM8K-3: 14.81±1.04 / 14.25±1.37 / 11.88±1.35. [abs+text] — [arXiv HTML](https://arxiv.org/html/2309.00363v1)
- **Efficiency (LoRA):** 13,450 MB GPU memory, 21.40 MB message, 0.16 s/step on A100 and 0.33 s/step on V100. [abs+text] — [arXiv HTML](https://arxiv.org/html/2309.00363v1)
- **FedHPO finding:** rankings by validation loss and by evaluation score diverge, so "validation loss is an unreliable proxy for generalization". [abs+text] — [arXiv HTML](https://arxiv.org/html/2309.00363v1)

**FlowerTune LLM Leaderboard / benchmark (arXiv 2506.02961; NeurIPS 2025 Datasets & Benchmarks)**
- **Tasks:**

  | Task | Dataset | Samples | Clients |
  |---|---|---|---|
  | General NLP | alpaca-gpt4 | 52K | 20 |
  | Finance | fingpt-sentiment-train | 76.8K | 50 |
  | Medical | medical-flashcards | 34K | 20 |
  | Code | code-alpaca-20k | 20K | 10 |

  **20 % of clients per round** (4/20, 10/50, 4/20, 2/10) and **15 FL rounds** for all tasks. [abs+text] — [arXiv HTML](https://arxiv.org/html/2506.02961v2)
- **Models:**
  - 26 base models from 135M to 14B (plus Mistral-Small-24B variants).
  - Smallest are SmolLM2-135M/360M/1.7B and Qwen2-0.5B, plus Llama-3.2-1B/3B and Qwen2.5-1.5B/3B/7B.
  - No TinyLlama and no Qwen2.5-0.5B. [abs+text] — [arXiv HTML](https://arxiv.org/html/2506.02961v2)
- **Hyperparameters (Table 11):**
  - LoRA/DoRA r = 32, α = 64 (16/32 for the 24B models).
  - Batch size 16, max sequence length 512, **10 local steps**.
  - Learning rate cosine over rounds, 5e-5 → 1e-6, constant within a round.
  - 4-bit quantization, **bf16**, gradient clip 1.0.
  - A100-80GB with FlashAttention-2. [abs+text] — [arXiv HTML](https://arxiv.org/html/2506.02961v2)
- **Metrics (zero-shot):**
  - NLP: MMLU (STEM, Social Sciences, Humanities).
  - Finance: accuracy on FPB, FIQA and TFNS.
  - Medical: PubMedQA, MedMCQA, MedQA and CareQA.
  - Code: pass@1 on MBPP, HumanEval and MultiPL-E.
  - System metrics: VRAM per client and total communication (e.g. SmolLM2-135M-Instruct on NLP: 1.42 GB communication, 9.06 GB VRAM). [abs+text] — [arXiv HTML](https://arxiv.org/html/2506.02961v2)
- **Model size:** "larger models generally exhibit superior performance".
  - SmolLM2-135M-Instruct: 25.04 % medical average (near chance on 4-option multiple choice) and 37.97 % finance.
  - Llama3.2-1B-Instruct: 55.23 % finance.
  - Aggregation strategy (FedAvg, FedProx, FedAvgM, FlexLoRA) made only marginal differences compared with base-model choice.
  - Figure 3 shows **training loss over rounds** for 6 models. [abs+text] — [arXiv HTML](https://arxiv.org/html/2506.02961v2)
- The live leaderboard is at flower.ai/benchmarks/llm-leaderboard. Participants build their own federated method on a template. [search] — [leaderboard](https://flower.ai/benchmarks/llm-leaderboard/) (the page refused connection when fetched)

**FedIT / Shepherd (arXiv 2305.05644)**
- FedIT runs LLaMA-7B with LoRA and FedAvg on Databricks Dolly-15k. Diverse client instructions beat centralized training on limited local data. [search] — [arXiv abs](https://arxiv.org/abs/2305.05644v2); [survey 2404.15381](https://arxiv.org/pdf/2404.15381)
- **Shepherd README example:**
  - `--global_model chavinlo/alpaca-native`, `--num_clients 10`, `--client_selection_frac 0.1`.
  - `--num_communication_rounds 10`, `--local_num_epochs 2`, `--local_batch_size 64` (micro-batch 32).
  - `--local_learning_rate 0.0003`, `--lora_r 8` on q/k/v/o projections.
  - Each client gets a heterogeneous mix of the 8 Dolly categories, but the method is not stated (no Dirichlet mention).
  - Evaluation is only a Gradio generation demo. [search] — [GitHub](https://github.com/JayZhang42/FederatedGPT-Shepherd)

**FedBiOT (arXiv 2406.17706, KDD 2024)**
- **Data and clients:**
  - LLaMA-2-7B.
  - GSM-8K: 3 clients, IID.
  - Rosetta code: 9 clients, by programming language.
  - Dolly-15K: 8 clients, by question category.
  - Server-side Alpaca (52,002 samples) for emulator alignment. [abs+text] — [arXiv HTML](https://arxiv.org/html/2406.17706v1)
- **Schedule:**
  - 500 rounds, 30 local updates, batch size 10. Clients per round are not stated; Algorithm 2 loops over all clients.
  - AdamW, learning-rate grid {1e-5 … 1e-4}.
  - LoRA r = 8, α = 16.
  - Three seeds, averaged. [abs+text] — [arXiv HTML](https://arxiv.org/html/2406.17706v1)
- **Metrics and figures:** GSM-8K accuracy, Pass@1/@10 on HumanEvalX, HELM exact-match/F1. Results are final-round tables plus one bar chart across HELM tasks; there are **no accuracy-vs-round curves**. [abs+text] — [arXiv HTML](https://arxiv.org/html/2406.17706v1)

**FATE-LLM (arXiv 2310.10049)**
- Two clients fine-tune ChatGLM-6B with LoRA or P-Tuning-v2. ROUGE-1/2/L and BLEU-4 are reported as federated vs individual clients vs centralized. Federated beats each client alone but trails centralized. [search] — [arXiv PDF](https://arxiv.org/pdf/2310.10049); [HF papers](https://huggingface.co/papers/2310.10049)
- A separate FATE v1.11.1 document describes an IMDB experiment with 2 parties plus 1 server, each with 2× V100-32GB. [search] — [FATE doc](https://github.com/FederatedAI/FATE/blob/v1.11.1/doc/federatedml_component/fate_llm.md)

### Inferences
- **Client counts.** Our setup of 5 clients with full participation is at the small end. FS-LLM (3/8/9), FedBiOT (3/8/9) and FATE-LLM (2) also run small, full-participation, one-domain-per-client setups, so N = 5 has precedent for a "domain-split" design. Judges who know OpenFedLLM, FlowerTune or FedLLM-Bench will expect N ≥ 10–20 with 10–20 % sampling.
- **Comparison baseline.** The "Global / Fed / Local" triple in FS-LLM and FATE-LLM (centralized, federated, each client alone) is the standard comparison set. We should report a Local-only and a Centralized reference next to FedAvg and the COVER arms.
- **Learning rate.** The canonical LoRA rates for 7B FL are low: 5e-5 → 1e-6 cosine (OpenFedLLM, FlowerTune), 2e-5 (FedLLM-Bench), 3e-4 (Shepherd). Our TinyLlama learning rate of 2e-3 is inside FS-LLM's grid (up to 5e-3) but **about 7–100× above** the others (vs peak learning rates: ≈7× Shepherd's 3e-4, 40× the 5e-5 used by OpenFedLLM and FlowerTune, 100× FedLLM-Bench's 2e-5). For TinyLlama and Qwen rungs, a 3-point learning-rate sweep (e.g. 2e-4, 6e-4, 2e-3) on one seed is warranted before the confirmatory runs.

### Gaps
- No FedLLM-Bench or OpenFedLLM figure shows per-client curves, so there is no precedent there for a "worst-client vs round" figure.
- FS-LLM's intermediate Dirichlet α values were not readable.
- FedIT paper hyperparameters (as distinct from the README) were not read.
- FlowerTune leaderboard pages (current entries, 2026 updates, communication-budget rule) could not be fetched (connection refused). Whether a communication cap (e.g. a GB limit) applies is unverified.

---

## 2. Cost of TinyLlama-1.1B / Qwen2.5-0.5B LoRA on a T4; fp16 vs bf16; learning rates

### Takeaway
A T4 cannot do bf16, so the benchmark recipes (4-bit + bf16 on A100) do not port directly. The choice is fp16 autocast (LoRA weights in fp32) or fp32 (our current TinyLlama setting). No published T4 tokens/s figure for these two models was found, so per-run costs must come from our own 1.5 T4-h TinyLlama measurement.

### Cited Findings
- **T4 and bf16:**
  - An NVIDIA forum error message states that bf16 "is only supported on GPUs with compute capability of at least 8.0", and the T4 is compute capability 7.5. [search] — [NVIDIA forum](https://forums.developer.nvidia.com/t/how-to-set-dtype-for-nvidia-nim-3-8b/352121)
  - A Hugging Face forum thread suggests `torch.float16` / `fp16=True` on T4 instead. The search snippet did not show which of the two returned threads said it. [search] — [HF forum 1](https://discuss.huggingface.co/t/qlora-fine-tuning-is-too-slow-on-llama-based-model-despite-bitsandbytes-optimization/166964); [HF forum 2](https://discuss.huggingface.co/t/qlora-model-isnt-training/169337)
- Some models are unstable in fp16; a vLLM forum reports Gemma 3 needs bf16 or fp32. [search] — [vLLM forum](https://discuss.vllm.ai/t/gemma3-on-a-t4-gpu/643)
- **TinyLlama-1.1B:**
  - Architecture: 22 layers, hidden size 2048, 32 heads, 4 query groups (GQA), SwiGLU intermediate size 5632, context 2048, Llama-2 tokenizer. [search] — [GitHub](https://github.com/jzhang38/TinyLlama)
  - Pretraining throughput is 24k tokens/s per A100-40G at 56 % MFU. The 4-bit weights take 637 MB, and the repo points to QLoRA/bitsandbytes for under-4 GB fine-tuning. [search] — [GitHub](https://github.com/jzhang38/TinyLlama)
  - Weights are stored as F32 safetensors; the 3T-token checkpoint is "intermediate-step-1431k-3T". [search] — [HF card](https://huggingface.co/TinyLlama/TinyLlama-1.1B-intermediate-step-1431k-3T)
- **Qwen2.5-0.5B:**
  - 0.49B parameters (0.36B non-embedding), 24 layers, GQA with 14 query and 2 KV heads, context 32,768, tied embeddings.
  - Weights are stored as **BF16**. Requires transformers ≥ 4.37. [search] — [HF card](https://huggingface.co/Qwen/Qwen2.5-0.5B)
- **Learning-rate references:**
  - FS-LLM grid: 1e-4 … 5e-3 (LLaMA-7B, half precision). [abs+text] — [FS-LLM](https://arxiv.org/html/2309.00363v1)
  - FlowerTune: 5e-5 → 1e-6 cosine (all 26 models including 135M–0.5B). [abs+text] — [FlowerTune](https://arxiv.org/html/2506.02961v2)
  - Shepherd: 3e-4. [search] — [GitHub](https://github.com/JayZhang42/FederatedGPT-Shepherd)
- **Memory reference:** FlowerTune reports 9.06 GB VRAM per client for SmolLM2-135M-Instruct (A100, bf16, 4-bit, batch 16, seq 512). [abs+text] — [FlowerTune](https://arxiv.org/html/2506.02961v2)

### Inferences
- **Memory at small scale.** FlowerTune's 9.06 GB for a 135M model suggests that at this scale VRAM is dominated by activations and batch size, not by parameters.
- **Memory.** Fp32 weights for TinyLlama are ~4.4 GB and for Qwen2.5-0.5B ~2 GB. With LoRA, optimizer state is negligible, so a 16 GB T4 is activation-bound. Batch × sequence length and gradient checkpointing are the levers. FlowerTune's ~9 GB at 135M with batch 16 / seq 512 suggests using micro-batches of 4–8 with gradient accumulation on a T4.
- **Qwen in fp16.** Qwen2.5 ships in bf16, so converting to fp16 risks overflow. Run a one-round fp16 smoke test that checks for NaN/inf in loss and logits before committing; fall back to fp32 if it fails. TinyLlama ships in fp32, so fp16 autocast should be lower-risk, but it still needs the same check.
- **Speed.** Moving from fp32 to fp16 autocast should cut T4 time substantially, because the T4's tensor cores are fp16. **This is unverified, so measure it.** If confirmed, it would lower the 1.5 T4-h TinyLlama anchor.
- **Qwen cost.** Qwen2.5-0.5B has fewer non-embedding parameters than TinyLlama (0.36B vs ~1B). Its large vocabulary (size not confirmed) makes the LM head and the logits memory relatively costly. A rough per-run cost of ~0.6–1.0× TinyLlama is a guess to verify with a single timed round.

### Gaps
- No published T4 tokens/s, peak VRAM or gradient-checkpointing slowdown figure for TinyLlama or Qwen2.5-0.5B LoRA was found.
- No published T4 throughput ratio between fp16 and fp32 was found.
- The Qwen2.5 vocabulary size was not on the card page.
- No source on fp16 stability of Qwen2.5 specifically.

---

## 3. Scaling the number of clients cheaply: sampling, sequential simulation, partitions with more clients than domains

### Takeaway
Benchmarks scale clients by **sampling a small fixed K per round** (2–10 clients, i.e. 1–20 %). With LoRA, each client's message is only the adapter (~0.06 % of parameters), so a single process can simulate clients one after another on one frozen base model. Training compute then scales with K × local steps × rounds, not with total N. Partitions with N greater than the number of domains are made by randomly splitting a dataset across clients, by meta-information (language, category, user), or by a Dirichlet splitter with α from 0.05 to 50.

### Cited Findings
- **Sampling rates:**
  - FlowerTune: 20 % per round (4/20, 10/50, 4/20, 2/10), 15 rounds. [abs+text] — [FlowerTune](https://arxiv.org/html/2506.02961v2)
  - FedLLM-Bench: 4/38, 10/237, 5/100, 3/50, 10/747. [abs+text] — [FedLLM-Bench](https://arxiv.org/html/2406.04845)
  - OpenFedLLM: 2/20, 5/50, 2/10. [abs+text] — [OpenFedLLM](https://arxiv.org/html/2402.06954v1)
  - Shepherd example: client_selection_frac 0.1 of 10. [search] — [GitHub](https://github.com/JayZhang42/FederatedGPT-Shepherd)
- **Communication size:**
  - LoRA on LLaMA-7B: 4.194 M trainable parameters vs 6,738 M (~0.06 %). [abs+text] — [OpenFedLLM](https://arxiv.org/html/2402.06954v1)
  - LoRA message 21.40 MB vs 256.48 MB for P-tuning. [abs+text] — [FS-LLM](https://arxiv.org/html/2309.00363v1)
- **Partitioning methods:**
  - Random split of one dataset vs a different source dataset per client. [abs+text] — [OpenFedLLM](https://arxiv.org/html/2402.06954v1)
  - Meta-split by programming language or task category; Dirichlet splitter with α from 0.05 to 50 on 9 clients. [abs+text] — [FS-LLM](https://arxiv.org/html/2309.00363v1)
  - By category or language. [abs+text] — [FedBiOT](https://arxiv.org/html/2406.17706v1)
  - Natural split by user, annotator or IP, with minimum-size thresholds. [abs+text] — [FedLLM-Bench](https://arxiv.org/html/2406.04845)
- **Per-client training time:** "about 1–2 h per client for 100 rounds" on a single GPU (7B). [abs+text] — [OpenFedLLM](https://arxiv.org/html/2402.06954v1)

### Inferences
- **Recommended partition at N = 20 from 5 domains:**
  - (a) Equal split: each domain divided into 4 clients. This keeps the "domain = client type" interpretation, and the 4 clients of a weak domain form a natural "weak group".
  - (b) Dirichlet mixture: each client's domain mix is drawn from Dir(α·1₅) with α ∈ {0.1, 1.0}. This gives a graded heterogeneity axis in the same spirit as FS-LLM's α sweep.
  - (a) is primary because it keeps the per-domain table comparable with N = 5. (b) is a sensitivity run.
- **Sequential simulation design:**
  - Load the base model once.
  - For each sampled client: load the global LoRA state, train for its local steps, and store the delta on the CPU.
  - Aggregate, then evaluate at the existing marks.
  - Memory equals one model plus one adapter regardless of N.
  - Training time per round is ∝ K × local steps.
  - **Evaluation time scales with total N**, because every client's test split is scored at each mark. Keep per-client test sets small and fixed (e.g. a fixed token budget per client) so evaluation stays ≤ ~20 % of the run.
- **Participation coverage.** With K = 5 of N = 20 and T = 40, each client is sampled on average 10 times instead of 40. Expect slower per-client progress. Either keep T = 40 and report it as a harder setting, or match total client-updates by using T = 160 (4× cost). The first is the cheap default; the second is the fair-budget ablation.
- **Sampling seeds.** Use the same client-sampling sequence across arms within a seed (common random numbers), so the paired arm differences in section 4 are not inflated by sampling noise.

### Gaps
- No primary source found that describes "one shared base model, sequential client simulation" as a method. Flower's simulation engine docs were not fetched.
- No FL-LLM paper found that splits each of a few text domains into several clients for next-token prediction specifically.

---

## 4. Evaluation design: CE vs perplexity, per-client and fairness metrics, convergence curves, downstream evals for small models

### Takeaway
Report CE in nats and perplexity side by side. A change ΔCE is a perplexity ratio exp(ΔCE), so −0.39 nats means **perplexity × 0.677, i.e. ≈32 % lower**, whatever the baseline. Add the standard FL fairness quantities (variance across clients, worst-10 % and best-10 % client, as in q-FFL). Show convergence at the real evaluation marks with seed bands. At 124M–1.1B, held-out-domain CE and perplexity is the defensible primary metric: knowledge benchmarks sit near chance for models this small.

### Cited Findings
- **q-FFL (arXiv 1905.10497):**
  - Uniformity is measured mainly by the **variance of per-device test accuracy**.
  - Table 1 also reports the average of the **worst 10 % and best 10 %** of devices.
  - Entropy and cosine similarity to the all-ones vector are added in the appendix.
  - Headline: q-FFL "reduces the variance of accuracies across all devices by 45 % on average" at similar mean accuracy. [abs+text] — [ar5iv HTML](https://ar5iv.labs.arxiv.org/html/1905.10497); [arXiv abs](https://arxiv.org/abs/1905.10497)
- **Precedent for per-group non-improvement:** FedLLM-Bench Table 2 reports per-language results and notes that FL does not improve all languages. [abs+text] — [FedLLM-Bench](https://arxiv.org/html/2406.04845)
- **Caveat on loss as a metric:** FS-LLM finds validation-loss rankings diverge from downstream-score rankings. [abs+text] — [FS-LLM](https://arxiv.org/html/2309.00363v1)
- **Convergence figures:** FlowerTune includes a training-loss-vs-round figure (Fig. 3, 6 models). OpenFedLLM and FedBiOT show none. [abs+text] — [FlowerTune](https://arxiv.org/html/2506.02961v2); [OpenFedLLM](https://arxiv.org/html/2402.06954v1); [FedBiOT](https://arxiv.org/html/2406.17706v1)
- **Small-model downstream scores** (FlowerTune, zero-shot multiple choice):
  - SmolLM2-135M-Instruct: medical average 25.04 %, about chance on 4-option questions.
  - Finance: 37.97 % at 135M vs 55.23 % for Llama3.2-1B. [abs+text] — [FlowerTune](https://arxiv.org/html/2506.02961v2)
- **LLM-judge metrics** (MT-Bench, Vicuna-bench, GPT-4 reference rating) are standard for 7B instruction tuning. [abs+text] — [FedLLM-Bench](https://arxiv.org/html/2406.04845); [OpenFedLLM](https://arxiv.org/html/2402.06954v1)
- **Seeds and reporting:**
  - FS-LLM uses 3 seeds and reports mean ± SD. [abs+text] — [FS-LLM](https://arxiv.org/html/2309.00363v1)
  - FedBiOT uses 3 seeds, averaged. [abs+text] — [FedBiOT](https://arxiv.org/html/2406.17706v1)
- **Few-run statistics:** Agarwal et al. argue that with few runs one must report **interval estimates**, use **performance profiles** for run-to-run variability, and prefer robust aggregates such as the **interquartile mean (IQM)**. They released the `rliable` library. [abs] — [arXiv 2108.13264](https://arxiv.org/abs/2108.13264)

### Inferences
- **Converting CE to perplexity:**
  - ppl = exp(CE). A difference ΔCE between two arms is a ratio: ppl_arm / ppl_ref = exp(ΔCE).
  - Worked example: exp(−0.39) = 0.677, so **"32 % lower perplexity"**. This is the sentence the judges asked for.
  - Keep "nats" in the table header and add a "ppl change %" column computed as 1 − exp(ΔCE).
- **Averaging across clients:** "Mean perplexity across clients" should be exp(mean CE), the geometric mean of the per-client perplexities, so that it matches the mean-CE column. State this in the caption. The arithmetic mean of per-client perplexities is dominated by the worst domain.
- **Fairness set for N = 5 and N = 20:**
  - Variance (or SD) of per-client CE.
  - Worst-client CE.
  - Worst-10 % mean CE (at N = 20 this is the 2 worst clients; at N = 5, report the single worst client and say so).
  - Best-10 %.
  - The share of clients that improved over the base model.
  - **Jain's index** (Σx)²/(n·Σx²) needs non-negative "goodness" values. Apply it to per-client token accuracy or 1/ppl, **never to CE improvements**, which can be negative. Jain's index is standard in networking; no FL-LLM source was fetched, so cite it to its original source if it is used.
- **Responding to "the worst client does not improve":**
  - Report the worst client's CE trajectory honestly.
  - Separate "worst client relative to base" from "worst client relative to FedAvg". COVER may not improve the worst client in absolute terms while still being less bad than FedAvg; the paired-difference figure answers that.
  - FedLLM-Bench's per-language table is the precedent for admitting non-uniform gains.
- **Downstream evaluation at 124M–1.1B:**
  - Primary: per-domain held-out CE and perplexity, plus token accuracy.
  - Secondary, cheap and reader-friendly: a qualitative table of 3–5 greedy continuations per domain from the same prompt (base, FedAvg, COVER+DC+PA).
  - Optional for TinyLlama/Qwen only: a small LLM-judge pairwise win-rate on ~50 prompts per domain, with position swapping.
  - MMLU-style tasks would be at chance for these sizes; FlowerTune's 25 % at 135M on medical multiple choice shows this.
- **Rounds-to-target:** report the first evaluation mark at which mean CE ≤ FedAvg's final mean CE. With marks only at 9/19/24/29/34/39, state it as "by round ≤ X", not as an exact round.
- **Missing round 0:** round 0 (base-model CE) is not among our marks. It is a single cheap evaluation and should be added (or computed afterwards from the base checkpoint), so curves and bars have an anchor.

### Gaps
- Did not find small-LM (≤ 1B) FL papers that use LAMBADA or HellaSwag subsets. No source supports or rules out those as federated evals at this scale.
- The rliable paper's stratified-bootstrap and probability-of-improvement recommendations were not seen in the abstract read, so they are not cited.
- No FL-LLM benchmark reports Jain's index.

---

## 5. Presentation for non-specialist judges: figure types and uncertainty display

### Takeaway
Show individual units (clients, seeds) as dots, not as bars hiding them. Show the **paired difference** (arm − baseline per client per seed) with its confidence interval and a zero line, rather than two overlapping error bars. Always state what the band or bar means (SD, SE or 95 % CI).

### Cited Findings
- **Error-bar ambiguity:**
  - Error bars are used for SD, SE and CI, and conventions differ between fields. [search] — [data.europa.eu guide](https://data.europa.eu/apps/data-visualisation-guide/error-bars-and-the-cone-of-uncertainty)
  - SD describes spread, SE shrinks with n, and **paired or related samples need a different error bar**. [search] — [Nature Methods "Error bars"](https://www.nature.com/articles/nmeth.2659)
- **Misreading CIs:** showing CIs instead of prediction intervals led readers to overestimate a treatment's effect and over-pay for it. [search] — [Hofman, Goldstein & Hullman, CHI 2020](https://mucollective.northwestern.edu/files/2020-Visualizing-Inferential-Uncertainty.pdf)
- **Bars with error bars:** bar charts with error bars convey uncertainty inaccurately; gradient and violin plots are proposed instead. [search] — [Correll & Gleicher, "Error Bars Considered Harmful"](https://vis.mit.edu/classes/6.859/readings/pdfs/Corell-ErrorBarsConsideredHarmful.pdf)
- **Estimation plots:**
  - Estimation plots (Gardner–Altman; Ho et al., *Nature Methods* 16:565–566, 2019) show all data points plus the effect size with a 95 % bootstrap CI and its distribution. Bar charts "hide the individual data values".
  - The DABEST software exists in Python, R and Matlab. [search] — [manuscript PDF](https://typeset.io/pdf/moving-beyond-p-values-data-analysis-with-estimation-3w7ptbjh2a.pdf); [ACCLab](https://acclab.github.io/robust-statistical-visualization.html); [MathWorks gardnerAltmanPlot](https://www.mathworks.com/help/stats/gardneraltmanplot.html)
- **Within-subject (paired) intervals:** plot the mean paired difference with its own CI. One-SE bars are much narrower than a 95 % CI. [search] — [PolyU page](https://polyu.edu.hk/cbs/sjpolit/confidenceintervals.html)
- **Field practice:** FL-LLM benchmarks report final-score tables with ± SD (FS-LLM) and rarely show per-client plots. FlowerTune adds a loss-vs-round figure. [abs+text] — [FS-LLM](https://arxiv.org/html/2309.00363v1); [FlowerTune](https://arxiv.org/html/2506.02961v2)

### Inferences
- **The judges' "final-CE tables only; no loss-vs-round figure" comment** is a critique: the submission had only tables and lacked a curve. Answer it with a **convergence figure as a primary exhibit next to the final table**.
  - Plot it at the actual evaluation marks (plus round 0), with an uneven x-axis and visible markers, rather than as a smooth line implying per-round data.
- **Paired differences:** with 3–5 seeds, between-arm differences are better estimated **paired by seed** (same data order, same client sampling). Plotting the per-seed difference dots with mean and 95 % CI (t-interval or bootstrap) is both more honest and easier for non-specialists than two overlapping bands.
- **Caption rule:** every band or bar states "mean ± 95 % CI over n = X seeds" (or SD), per the Nature Methods guidance.

### Gaps
- Did not retrieve FL papers that use CDF plots of per-client improvement; the CDF recommendation below is an inference, not a cited field norm.

---

## 6. Recommended scale-up ladder and figure list

### Takeaway
Three rungs:
1. GPT-2 at N = 20, K = 5 (cheap: tests whether the effect survives more clients and partial participation).
2. Qwen2.5-0.5B at N = 10, K = 5 (second model family, still cheap).
3. TinyLlama-1.1B at N = 20, K = 5 (the "1B-class" headline).

All three fit in about 1.5–2 account-weeks of free T4 time if the arm and seed counts are disciplined. The 5 exhibits centre on two primary views: the final per-domain table with perplexity conversion, and the mean- and worst-client CE-vs-round curve (which answers the judges' missing-curve critique). Paired-difference and fairness views support them.

### Cited Findings
- **Precedents for the rung design:**
  - The N and K choices follow FlowerTune (20 clients, 20 % per round) and OpenFedLLM/FedLLM-Bench (2–10 sampled per round). [abs+text] — [FlowerTune](https://arxiv.org/html/2506.02961v2); [FedLLM-Bench](https://arxiv.org/html/2406.04845)
  - The Dirichlet sensitivity follows FS-LLM's α range of 0.05–50. [abs+text] — [FS-LLM](https://arxiv.org/html/2309.00363v1)
  - 3-seed reporting follows FS-LLM and FedBiOT. [abs+text] — [FS-LLM](https://arxiv.org/html/2309.00363v1); [FedBiOT](https://arxiv.org/html/2406.17706v1)

### Inferences

**(a) Scale-up ladder.** Assumptions:
- Per-run anchors from the task: GPT-2 at T = 40 and N = 5 costs ~0.1 T4-h; TinyLlama ~1.5 T4-h (fp32, full participation).
- With K = 5 sampled, training cost per round matches the current N = 5 runs. Only evaluation grows with N (≈ +20–30 % at N = 20; to be measured).
- Arms: FedAvg, COVER, COVER+DC, COVER+DC+PA, so 4 arms.
- Budget: ~30 T4-h per account per week.

| Rung | Model / setup | Per run (est.) | Main grid | Main cost | Extras | Total est. |
|---|---|---|---|---|---|---|
| 1 | GPT-2 124M, N = 20 (each domain split 4 ways), K = 5, T = 40 | ~0.13 T4-h | 4 arms × 5 fresh seeds | ≈ 2.6 T4-h | (i) Dirichlet α ∈ {0.1, 1}: 2 × 4 arms × 3 seeds ≈ 3.1 h; (ii) K = 20 full participation: training ~4× → ~0.45 h/run × 4 arms × 3 seeds ≈ 5.4 h; (iii) optional matched-updates T = 160 at K = 5: ~0.5 h × 2 arms × 3 seeds ≈ 3 h | **≈ 11–14 T4-h** |
| 2 | Qwen2.5-0.5B, N = 10 (each domain split 2 ways), K = 5, T = 40 | ~1.0 T4-h (rough: 0.6–1.0 × TinyLlama; verify with one timed round) | 4 arms × 3 seeds | ≈ 12 T4-h | Learning-rate sweep {2e-4, 6e-4, 2e-3}, 1 seed, FedAvg + COVER+DC+PA, can run at T = 20 ≈ 3 h; fp16 smoke test ≈ 0.2 h | **≈ 15 T4-h** (one account-week) |
| 3 | TinyLlama-1.1B, N = 20, K = 5, T = 40 | ~1.5 × 1.25 ≈ 1.9 T4-h fp32 (could fall if fp16 autocast passes the smoke test) | Option A: 4 arms × 3 seeds = 12 runs | ≈ 23 T4-h | Option B (cheaper, sharper): FedAvg vs COVER+DC+PA, 5 seeds = 10 runs ≈ 19 T4-h | **≈ 19–23 T4-h** (one account-week, or split across two accounts) |

- Ladder total ≈ 45–52 T4-h, which is about 1.5–2 account-weeks.
- Run rung 1 first: it decides whether rungs 2–3 are worth it.
- Pre-register each rung with fresh seeds, per agent.md.

**(b) Five figures and tables, with the exact quantity plotted:**

1. **Final per-domain table (main exhibit).**
   - Rows: the 5 domains (at N = 20, the per-domain mean over that domain's clients), then mean, worst client and weak client.
   - Columns: base (round 0) CE in nats; FedAvg CE; each COVER arm's CE, each as mean ± 95 % CI over seeds at round 39.
   - Next to each arm: ppl = exp(CE), and ΔCE vs FedAvg in nats with "ppl change" = 1 − exp(ΔCE) in %. Example: −0.39 nats → 32 % lower perplexity.
   - Plus final token accuracy.
2. **Convergence figure (primary; answers the judges' "no loss-vs-round figure" critique).** Two panels:
   - Mean-client CE vs round.
   - Worst-client CE vs round.
   - X = actual evaluation rounds {0, 9, 19, 24, 29, 34, 39} with markers. One line per arm, with a mean ± 95 % CI band over seeds (the band type named in the caption).
   - Mark "rounds-to-target" as the first mark at which arm mean CE ≤ FedAvg's round-39 mean CE.
3. **Paired estimation plot.** For each client (x-axis, grouped by domain) and each seed:
   - One dot = CE_arm(round 39) − CE_FedAvg(round 39), same seed and same client-sampling sequence.
   - Overlay the mean and its 95 % CI (t-interval, or bootstrap if n ≥ 5), with a horizontal zero line. Below zero means COVER is better.
   - A right-hand axis converts to % ppl change via 1 − exp(Δ).
4. **Per-client before/after bars or dot plot.**
   - Per client, sorted by base CE: base-model CE (round 0) vs final CE for FedAvg and COVER+DC+PA, as seed means with individual seed dots.
   - The weak client(s) highlighted in colour.
   - This shows directly whether the worst client improves over the base model and over FedAvg.
5. **Fairness table plus CDF (N = 20 rung).**
   - Table: across-client SD of final CE; worst-client CE; worst-10 % mean CE (2 clients); best-10 % mean CE; share of clients with CE below base; Jain's index on per-client token accuracy. Each per arm, mean ± 95 % CI over seeds.
   - Companion CDF: the empirical CDF over all clients × seeds of the per-client improvement over base, CE_base − CE_arm in nats (top axis: % ppl reduction). One curve per arm; a curve shifted right means better for more clients.

### Gaps
- All per-run T4 costs except the two anchors given in the task are estimates: Qwen's relative cost, the evaluation overhead at N = 20, and the fp16 speed-up. Each should be timed with a single round before booking the grid.
- Whether partial participation at K = 5 of 20 over T = 40 lets weak-domain clients converge is unknown. This is the main scientific risk of rung 1, and the reason for the K = 20 and T = 160 extras.
