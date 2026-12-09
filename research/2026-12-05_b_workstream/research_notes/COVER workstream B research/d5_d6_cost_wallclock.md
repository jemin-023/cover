# D5/D6: Cost reporting, device-speed distributions and straggler policies for federated (LoRA) fine-tuning

Tag legend: **[abs+text]** = read in the paper's own text (arXiv PDF extracted with pdftotext on 2026-12-05); **[abs]** = abstract only; **[search]** = from a search-result summary or a docs page read through a summarising fetcher (not checked against primary text). Every arXiv ID below was checked against the title of the downloaded PDF. Numbers flagged "layout-ambiguous" come from PDF tables whose column order did not survive text extraction.

---

## Q1. Which cost metrics do reviewers expect, and how should they be reported?

### Takeaway
LLM-FL papers report **peak GPU memory, message size per round (bytes) and wall-clock / time-to-accuracy (TTA)**. They rarely report FLOPs. FL-systems papers (FedScale, Oort, REFL, PAPAYA, FedBuff) use TTA in simulated wall-clock time, or "client trips to target accuracy", as the headline metric. Kaplan's 6N-per-token rule must be adapted for LoRA. With frozen base weights the weight-gradient third of the backward pass disappears, but the activation-gradient pass does not, so a LoRA step costs about 4N per token, not 6N. The team's T4 measurements match this adapted count to within about 2%.

### Cited Findings
**FLOP accounting**
- Kaplan et al. define total non-embedding training compute as C ≈ 6NBS, and forward-pass cost per token as C_forward ≈ 2N + 2·n_layer·n_ctx·d_model, with N ≈ 12·n_layer·d_model² for standard dims. 6N = 2N forward + 4N backward, so the backward pass is about 2× forward. Embedding and unembedding parameters are excluded from N. [abs+text] — [Kaplan et al. 2020, arXiv:2001.08361](https://arxiv.org/abs/2001.08361)
- LoRA's own claims: about 10,000× fewer trainable parameters. On GPT-3 175B, training VRAM drops from 1.2 TB to 350 GB, the checkpoint shrinks from 350 GB to 35 MB (r = 4, q and v only), and training runs about 25% faster "as we do not need to calculate the gradient for the vast majority of the parameters". Throughput goes from 32.5 tokens/s per V100 (full fine-tuning) to 43.1 tokens/s per V100 (LoRA). [abs+text] — [Hu et al., arXiv:2106.09685](https://arxiv.org/abs/2106.09685)
  - What LoRA saves: weight gradients and optimizer state for frozen W.
  - What it does not save: the full forward pass, activation-gradient backprop through every layer below the topmost adapted layer, and stored activations. This is why the measured speedup is about 25%, not about 3×.

**Cost metrics in specific LLM-FL papers**
- **FS-LLM (FederatedScope-LLM)** benchmarks "model performance, communication cost, and computation overhead". It reports GPU memory consumption (model only), message size and computation time on A100-80GB hosts. Its worked example: full-parameter LLaMA-7B needs about 28 GB of message transfer per round client→server, about 28 GB of GPU memory for the model, plus about 92 GB for SGD optimizer and gradients ("at least 112GB"). PEFT reduces transmission time "to tens of seconds or even seconds". [abs+text] — [Kuang et al., arXiv:2309.00363](https://arxiv.org/abs/2309.00363)
  - The "at least 112GB" figure is quoted as printed. 28 + 92 = 120, so the paper's arithmetic is unclear.
- **FedKSeed** compares methods on four axes: accuracy, communication, memory and computation. It defines peak-memory quantities M_infer, M_peft and M_full. Its headline is communication "under 18 kilobytes" per round, a reduction of about 1000× in communication cost. [abs+text] — [Qin et al., arXiv:2312.06353](https://arxiv.org/abs/2312.06353)
- **OpenFedLLM** reports hardware and wall-clock: training runs on "one single consumer GPU (e.g., NVIDIA 3090)", about 1–2 hours per client for 100 communication rounds (as stated in its contribution list). [abs+text] — [Ye et al., arXiv:2402.06954](https://arxiv.org/abs/2402.06954)
- **FwdLLM** reports memory footprint and convergence time: "up to three orders of magnitude faster convergence and a 14.6× reduction in memory footprint". It cites 3.9 GB for on-device BP fine-tuning activations as an example of a mobile memory-killer risk. [abs+text] — [Xu et al., arXiv:2308.13894](https://arxiv.org/abs/2308.13894)
- **Spry** reports peak memory and convergence time: memory is 1.4–7.1× lower than backprop, and convergence time is 1.2–20.3× shorter. For Llama2-7B with LoRA, peak memory is 33.9 GB with backprop and 6.2 GB with Spry. [abs+text] — [Panchal et al., arXiv:2405.15551](https://arxiv.org/abs/2405.15551)
- **EmbracingFL** defines device classes by memory: strong, moderate (about 40% memory) and weak (about 15% memory). Weak clients train a partial model, and EmbracingFL reports accuracy close to the all-strong setting. This is the nearest published analogue to "weak devices train only part of the model". [abs+text] — [arXiv:2406.15125](https://arxiv.org/abs/2406.15125)

**Time-to-accuracy and other metrics in FL-systems papers**
- **Time-to-accuracy is the FL-systems standard.**
  - Oort reports TTA in simulated clock time. Its target accuracy is set to "the highest achievable accuracy by all" strategies. [abs+text] — [Lai et al., Oort, arXiv:2010.06081](https://arxiv.org/abs/2010.06081)
  - REFL calls TTA "a crucial performance metric" and adds resource usage, meaning device-time spent including wasted work. [abs+text] — [Abdelmoniem et al., REFL, arXiv:2111.01108](https://arxiv.org/abs/2111.01108)
  - PAPAYA defines convergence time as "the wall-clock training time to reach a target loss". [abs+text] — [Huba et al., PAPAYA, arXiv:2111.04877](https://arxiv.org/abs/2111.04877)
- **FedBuff** argues that rounds are not comparable between sync and async methods. It reports the "number of client trips needed to reach a target accuracy" (in units of 1000 updates) and gives wall-clock simulation in an appendix. [abs+text] — [Nguyen et al., FedBuff, arXiv:2106.06639](https://arxiv.org/abs/2106.06639)
- **FedScale's runtime** records the size of every network message and converts it to wall-clock time as traffic_size / client_bandwidth. Computation latency is #processed_samples × latency_per_sample. FedScale lists "computation/communication cost, latency and wall clock time" as the practical metrics to benchmark. [abs+text] — [Lai et al., FedScale, arXiv:2105.11367](https://arxiv.org/abs/2105.11367)
- **MLPerf Training** defines the result as the wall-clock time of a run from initialization to a fixed quality target. System and model initialization are excluded from the timed portion. The official rules are in `training_rules.adoc`. [search] — [MLPerf training rules](https://github.com/mlperf/training_policies/blob/master/training_rules.adoc); [Mattson et al., arXiv:1910.01500](https://arxiv.org/abs/1910.01500)

**Energy**
- Qiu et al. give an analytical CO2e model for FL. The search summary says it covers hardware training and server–client communication and that FL can emit up to two orders of magnitude more carbon than centralized training in some configurations. The same summary also says the estimates omit networking energy. The two statements conflict and this note does not resolve them. A 2026 standardisation paper describes the Qiu et al. method as estimating client energy from nvidia-smi GPU utilisation, with a CPU analogue, then mapping to carbon by client location. [search] — [Qiu et al., arXiv:2102.07627](https://arxiv.org/abs/2102.07627); [Standardized Methods and Recommendations for Green FL, arXiv:2602.00343](https://arxiv.org/abs/2602.00343)
- FedScale's mobile backend measures per-mini-batch training time and power. ResNet34 runs at higher instantaneous power than ShuffleNet but uses less total energy per mini-batch because its latency is shorter. Energy is therefore power × time, and the two must not be confused. [abs+text] — [FedScale, arXiv:2105.11367](https://arxiv.org/abs/2105.11367)

### Inferences
- **FLOP check of the team's T4 numbers.** This is a numerical/arithmetic check. Its arithmetic (every number below, from the stated dimensions) is Lean-checked as exact rational arithmetic (`Audit.Dec09.gpt2_flops`, `kaplan_cancellation`, `lm_head_fraction`, 2026-12-09); the model (which FLOPs a LoRA step counts) and the comparison with the measured T4 numbers (`gpt2_flops_vs_measured`: within 0.7 %) are not derivations.
  - GPT-2 small dimensions: 12 blocks; 12·d² = 7.078 M weights per block, so N_nonemb = 84.93 M; tied LM head 50257 × 768 = 38.60 M; T = 8 × 128 = 1024 tokens.
  - **Forward:** 2·(84.93 + 38.60) M·1024 = 253.0 GFLOP of matmuls, plus 4.8 GFLOP of attention scores (QKᵀ and AV at ctx 128) ≈ **257.8 GFLOP**.
  - **Full-depth LoRA step:** forward + activation-gradient backward (253.0 + 9.7 for attention) ≈ **520.5 GFLOP**, against **523** measured (−0.5%).
  - **Top-2-only step:** forward + LM-head backward (79.0) + 2-block backward (29.0) + attention backward (1.6) ≈ **367.5 GFLOP**, against **366** measured.
  - **Activation checkpointing:** full-depth + one recomputed forward through all 12 blocks (173.9 matmul + 4.8 attention; corrected 2026-12-09, the earlier wording "one recomputed block" would be 14.5) ≈ **699 GFLOP**, against **704** measured.
  - **Trap:** the naive Kaplan figure 6·N_nonemb·T = 521.8 GFLOP lands on the full-depth measurement only by coincidence. Kaplan counts 4N of backward on non-embedding weights. LoRA instead skips the weight-gradient 2N and pays for the LM head (≈31% of forward FLOPs at this size), which Kaplan excludes. Report the decomposition (forward / activation-backward / recompute), not "6N".
  - Measured time ratios track the FLOP ratios: 137/215 = 0.64 vs 366/523 = 0.70; 294/215 = 1.37 vs 704/523 = 1.35. FLOPs are therefore an acceptable hardware-neutral proxy here.
- **Reporting practice.** Judges from the systems side will expect TTA and bytes. Judges from the LLM-FL side will expect peak memory and message size. Report all four, plus GFLOP per step as the hardware-neutral column.
- **Bytes.** Report upload and download separately. Downloads (global LoRA state) are usually omitted by LLM-FL papers, but they matter for wall-clock on asymmetric links.

### Gaps
- No cost numbers were found in the extracted text of HetLoRA ([arXiv:2401.06432](https://arxiv.org/abs/2401.06432)), FlexLoRA ([arXiv:2402.11505](https://arxiv.org/abs/2402.11505)), FedRA ([arXiv:2311.11227](https://arxiv.org/abs/2311.11227)) or FedLLM-Bench ([arXiv:2406.04845](https://arxiv.org/abs/2406.04845)). These papers mention communication or computation savings qualitatively. FedLLM-Bench reports client counts of 38 to 747, not costs.
- The exact MLPerf timing-start/stop clauses and the number of timing runs were not read from the primary rules file.
- Energy: no FL paper was found that reports measured Joules for LoRA fine-tuning of a GPT-2-size model. The Qiu et al. conflict about networking energy is unresolved.

---

## Q2. Realistic device-speed distributions for a wall-clock simulation

### Takeaway
Production and trace data agree on roughly **one order of magnitude (about 10×) spread in device compute speed**, a similar or larger spread in network bandwidth, and **more than two orders of magnitude spread in per-client round time** once data volume and device state are included. Availability is short-lived: rounds of a few minutes are comparable to typical availability windows. No source found gives a clean fastest/slowest compute ratio as a single number.

### Cited Findings
**FedScale traces**
- FedScale builds its system trace from **AI Benchmark** (training and inference speed of models across phones such as the Huawei P40 and Samsung Galaxy S20) and **MobiPerf** (cloud-to-edge throughput of over 100k mobile clients worldwide).
- It restricts the trace to devices with more than 2 GB RAM on WiFi, following Bonawitz et al.
- Its Figure 4 shows compute latency spanning about 10¹–10² ms and bandwidth spanning about 10³–10⁵ kbps. The text states that compute and network capacity "can exhibit order-of-magnitude difference".

[abs+text] — [FedScale, arXiv:2105.11367](https://arxiv.org/abs/2105.11367)

**Availability traces**
- FedScale availability comes from 136k users and 180 million trace items over one week. It shows diurnal variation, and "the round duration (also a few minutes) is comparable to that of each available slot". [abs+text] — [FedScale, arXiv:2105.11367](https://arxiv.org/abs/2105.11367)
- REFL, using availability traces, reports that about 70% of learners are available for at most 10 minutes and 50% for at most 5 minutes. [abs+text] — [REFL, arXiv:2111.01108](https://arxiv.org/abs/2111.01108)

**Yang et al. (FLASH)**
- Trace of 136k smartphones over one week, covering both hardware capacity and state traces (battery, screen lock, network). Hardware heterogeneity causes 14% failed devices vs 2.5% for state heterogeneity (M-Type task).
- Training failures come from "some low-end devices with too many local data" missing the deadline.

[abs+text] — [Yang et al. 2021, arXiv:2006.06983](https://arxiv.org/abs/2006.06983)

**PAPAYA (Meta production)**
- "Compute capabilities of mobile devices in the field differ by an order of magnitude" (citing Wu et al. 2019).
- "The per-client training time distribution spans more than two orders of magnitude" (Fig. 2, log x-axis).
- With concurrency = aggregation goal = 1000, mean SyncFL round time is **21×** the mean client training time.

[abs+text] — [PAPAYA, arXiv:2111.04877](https://arxiv.org/abs/2111.04877)

**FedBuff (Meta production)**
- FedBuff samples the download-to-upload delay from a **half-normal** distribution, "because it best matches the delay distribution observed in our production FL system". Production observation: millions of clients, concurrency 1000, K = 100. Uniform and exponential distributions were also tested, with consistent conclusions.
- Production FL models are small: "less than 10 million parameters", because of bandwidth and client compute.

[abs+text] — [FedBuff, arXiv:2106.06639](https://arxiv.org/abs/2106.06639)

**Google production (Bonawitz et al.)**
- Devices are eligible only when idle, charging and on an unmetered network (WiFi). Drop-out is higher in daytime than at night.
- Gboard next-word RNN: about 1.4 M parameters, 3000 rounds, 6e8 sentences from 1.5e6 users over 5 days, so each round takes about **2–3 minutes**.
- "For most models receiving updates from a few hundred devices per FL round is sufficient".

[abs+text] — [Bonawitz et al. 2019, arXiv:1902.01046](https://arxiv.org/abs/1902.01046)

**TiFL**
- Profiles client latency and groups clients into tiers. Under resource heterogeneity it reports training time improved "by a magnitude of 6×" without affecting accuracy. [abs+text] — [Chai et al., TiFL, arXiv:2001.09249](https://arxiv.org/abs/2001.09249)

### Inferences
- For a cross-device-flavoured simulation, a **compute-speed multiplier log-uniform over [1, 10]** matches the "order of magnitude" statements of FedScale and PAPAYA.
  - Applied to the T4 step times: weak ≈ 2.15 s per full-depth step and strong = 0.215 s.
  - The team's 5-client setup is closer to cross-silo or "edge-box" FL. A 2–10× ratio is defensible, but more than 10× is not sourced for compute alone.
- Bandwidth should be drawn independently of compute, also with about a 10–100× spread (FedScale Fig. 4: 10³–10⁵ kbps).
  - At 1 Mbps uplink, a 1.475 MB full-depth weak report takes about 11.8 s. That is more than 5 full-depth steps (1.075 s), so **upload, not compute, can dominate the weak client's round time** unless bandwidth is high.
  - The top-only 0.246 MB report takes about 2.0 s.
- The 21× round-time vs mean-client-time ratio in PAPAYA comes mostly from the heavy tail, which includes data-volume heterogeneity. With 5 clients, max-of-5 under a 10× spread gives at most about 10× per-round waste for wait-for-all.

### Gaps
- No single published "fastest/slowest = X" compute ratio was found. FedScale's per-device trace file in its GitHub repo, which holds the per-client compute and bandwidth values, was not downloaded, so percentiles (p5/p50/p95) cannot be quoted.
- The parameters of FedBuff's half-normal (σ, scale) are not given in the text read. Only its shape is reported.
- AI Benchmark and MobiPerf raw numbers were not fetched directly. MobiPerf is cited only via FedScale and Oort.
- No Apple production-FL numbers on device speed were found within the call budget.

---

## Q3. Standard straggler policies and their measured effects

### Takeaway
There are four deployed policies:
- **wait-for-all**: unbiased but slow;
- **over-select and drop** (deadline or first-K-of-1.3K): about 7–10× faster than wait-for-all in PAPAYA, but it biases the model against slow clients, which correlate with data-rich clients. Perplexity is +6% overall and +53% for 99th-percentile-data clients;
- **buffered async (FedBuff, K updates)**: fast and unbiased in PAPAYA, but TimelyFL reports lower final accuracy than sync because fast clients dominate;
- **partial work**: FedProx-style variable local work, or TimelyFL/EmbracingFL partial-model training.

Wasted work from dropping is large. In Google production, 22% of sessions finished training but had their upload rejected.

### Cited Findings
**Google production (Bonawitz et al.)**
- Drop-out from "computation errors, network failures, or changes in eligibility varies between 6% and 10%". The server "typically selects 130% of the target number of devices", tuned by "the empirical distribution of device reporting times and the target number of stragglers to ignore".
- Session outcomes: **75%** completed successfully, **22%** completed training but were rejected because they reported after the window closed, and **2%** were interrupted.
- Round run time ≈ the participation time of most devices, because the server stops when enough devices finish.
- Bias: training only when charging and on unmetered networks is a named potential source of bias.

[abs+text] — [Bonawitz et al., arXiv:1902.01046](https://arxiv.org/abs/1902.01046)

**PAPAYA, the clean drop-vs-no-drop comparison** [abs+text] — [PAPAYA, arXiv:2111.04877](https://arxiv.org/abs/2111.04877)
- Over-selection of 30% "drops the slowest clients", and "the slowest clients often have more training examples". Up to 10% of clients drop.
- Table 1, test perplexity after 1 M client updates (all / 75th / 99th data-volume percentile):

  | Method | All | 75th | 99th |
  |---|---|---|---|
  | SyncFL without over-selection | 68.38 | 66.64 | 47.82 |
  | SyncFL with over-selection | 72.97 | 73.10 | 73.24 |
  | AsyncFL | 57.32 | 55.71 | 38.51 |

- Paper's summary: over-selection causes "a 6% drop in model quality overall and a 50% drop … for clients with more examples". The abstract-level figure is +53% perplexity at the 99th percentile; 73.24/47.82 = 1.53.
- Kolmogorov–Smirnov D-statistic against the unbiased population: 8.8×10⁻⁴ for AsyncFL (p = 0.98) vs 6.6×10⁻² for SyncFL with over-selection (p = 0.0).
- Time: SyncFL without over-selection took **130.60 h**. SyncFL with over-selection and AsyncFL both took about **18.3–18.6 h** (layout-ambiguous: 18.28 and 18.63 cannot be attributed reliably). The text says the unbiased variant is "10× slower", but 130.6/18.5 ≈ 7×. Treat this as a discrepancy inside the paper.
- AsyncFL is "almost 5× faster and 8× more communication-efficient" than SyncFL. Doubling sync concurrency from 1300 to 2600 cuts time by only 17% and raises communication by 73%. The client timeout was 4 minutes.

**Yang et al.**
- What this measures: heterogeneity-aware vs heterogeneity-unaware simulation, not a policy comparison.
- FedAvg loses 3.1% accuracy (up to 9.2%) and training time is 2.32× longer once heterogeneity is modelled.
- 11.6% of selected devices fail to upload per round, even at the optimal deadline. A tighter deadline raises failures, mostly "training failure" from low-end devices.
- Participant bias: more than 30% of devices never participate. The top 30% of devices contribute 81% of computation, vs 54% when heterogeneity is ignored. Median computation load drops 28% (Femnist) to 75% (Reddit).
- State vs hardware heterogeneity: accuracy drop 9.5% vs 0.4% (M-Type); time increase 1.72× vs 1.26× (M-Type) and 2.34× vs 2.62× (Femnist).

[abs+text] — [Yang et al., arXiv:2006.06983](https://arxiv.org/abs/2006.06983)

**Oort (selection on top of over-commit)**
- Collects "the first K completed participants out of 1.3K participants in each round", with K = 100.
- Relative to random selection, it improves TTA by 1.2–14.1× and final accuracy by 1.3–9.8%.
- These are selection-policy gains, not the cost of dropping.

[abs+text] — [Oort, arXiv:2010.06081](https://arxiv.org/abs/2010.06081)

**TiFL (tiering)**
- About 6× training time under resource heterogeneity "without affecting the accuracy".
- 3× under data-quantity heterogeneity.
- 3× time and +8% accuracy on CIFAR-10 in one setting.

[abs+text] — [TiFL, arXiv:2001.09249](https://arxiv.org/abs/2001.09249)

**FedBuff (buffered async)**
- "3.3× more efficient than synchronous FL and up to 2.5× more efficient than asynchronous FL", measured in client trips, with K = 10 as a good default.
- CelebA 90%: 31.9 k trips (FedBuff) vs 37.1 k (FedAsync), 104 k (FedAvgM), 231 k (FedAvg), 228 k (FedProx).
- Sent140: 124.7 k (FedBuff) vs 308.9 k (FedAsync, 2.5×) vs 216 k (FedAvgM, 1.7×). The row's dataset label is layout-ambiguous; the attribution to Sent140 is cross-checked with appendix Table 5.

[abs+text] — [FedBuff, arXiv:2106.06639](https://arxiv.org/abs/2106.06639)

**TimelyFL (async + partial training)**
- Against FedBuff, FedBuff converges faster to intermediate accuracy but "can … lead to a substantial drop in final accuracy compared to SyncFL", because fast devices contribute to many more aggregations.
- TimelyFL improves participation rate by 21.13%, convergence efficiency by 1.28–2.89× and test accuracy by 6.25% over FedBuff.

[abs+text] — [Zhang et al., TimelyFL, arXiv:2304.06947](https://arxiv.org/abs/2304.06947)

**REFL**
- Incorporates stale updates from stragglers rather than discarding them.
- It reports SAFA "wastes around 80% of learners' computation", and that REFL reaches target accuracy with about 20–60% fewer resources than SAFA, depending on IID or non-IID mapping. These comparisons are context-limited from the text read.
- REFL's own Oort baseline over-commits by 30%.

[abs+text] — [REFL, arXiv:2111.01108](https://arxiv.org/abs/2111.01108)

### Inferences
- With N = 5, Bonawitz-style 130% over-selection means "aggregate the first 4 of 5". If one client is persistently weak, it is excluded every round. That is the maximal-bias case PAPAYA warns about: slow clients are under-represented.
- The team's own scheme (weak clients do fewer steps under a common deadline) is a **partial-work** policy in the FedProx / TimelyFL / EmbracingFL family. It is the method under test, not a baseline.
- The PAPAYA numbers are the best quantitative evidence that dropping slow clients hurts exactly the subgroup it removes (+53% perplexity on data-rich clients) while saving about 7× wall-clock.

### Gaps
- FedAsync (Xie et al.) and FedProx accuracy-under-stragglers numbers were not read from primary text.
- The FedProx paper's "drop 90% stragglers" experiments were not fetched.
- No paper found quantifies straggler-drop bias in LLM/LoRA fine-tuning specifically. All numbers are from small mobile models (≤10 M parameters in FedBuff production; LSTM/ALBERT/ResNet in the others).

---

## Q4. How to simulate wall-clock fairly; what Flower supports

### Takeaway
The standard simulator approach (FedScale, followed by Oort and REFL) uses a **virtual clock**: per-client time = samples (or steps) × measured latency + bytes / bandwidth, and round time is set by the aggregation policy. Flower 1.x has real-time timeouts and per-client CPU/GPU resource reservation, but no virtual clock and no built-in per-client timing. A Flower deadline therefore only bites in the Docker demo, where CPU limits create real delays, not in single-host simulation.

### Cited Findings
- FedScale computes computation latency as "(#_processed_sample × latency_per_sample)" and communication latency as "traffic_size / client_bandwidth". The availability trace decides whether a client drops out mid-round. [abs+text] — [FedScale, arXiv:2105.11367](https://arxiv.org/abs/2105.11367)
- Oort runs evaluations on this benchmark, emulating device runtimes, network throughput and availability from AI Benchmark and MobiPerf, and reports "the simulated clock time of clients". [abs+text] — [Oort, arXiv:2010.06081](https://arxiv.org/abs/2010.06081)
- Yang et al.'s simulator has each device check a "reporting qualification" (can it finish training and upload before the deadline, given its hardware capacity and state trace) and marks failures by type (network / interruption / training). [abs+text] — [Yang et al., arXiv:2006.06983](https://arxiv.org/abs/2006.06983)
- FedML Parrot simulates more than 1000 clients with sequential training on a few GPUs and is reported 1.2–4× faster than FedScale. Its focus is simulation throughput, not a wall-clock model. [abs+text] — [Tang et al., FedML Parrot, arXiv:2303.01778](https://arxiv.org/abs/2303.01778)
- FLUTE is a large-scale FL simulation framework; its wall-clock modelling was not examined. [abs] — [FLUTE, arXiv:2203.13789](https://arxiv.org/abs/2203.13789)
- **Flower (docs v1.45.x)** [search: docs pages read through a summarising fetcher]
  - Legacy `ServerConfig(num_rounds=1, round_timeout: float | None = None)` has a per-round timeout. [ServerConfig docs](https://flower.ai/docs/framework/ref-api/flwr.server.ServerConfig.html)
  - The Message-API strategy `flwr.serverapp.strategy.FedAvg.start(..., timeout: float = 3600)` is documented as "Timeout in seconds for waiting for node responses". Missing replies are replaced with error replies.
  - `FedAvg(fraction_train=…, min_train_nodes=…)` controls sampling, so over-selection plus timeout can be emulated. [FedAvg docs](https://flower.ai/docs/framework/ref-api/flwr.serverapp.strategy.FedAvg.html)
  - Simulation resources: `flwr federation simulation-config --num-supernodes 100 --client-resources-num-cpus 4 --client-resources-num-gpus 0.25`, or per run `flwr run . --federation-config="num-supernodes=256 client-resources-num-cpus=1"`.
  - The simulation page documents no per-client simulated speed and no per-client timing. [Simulation docs](https://flower.ai/docs/framework/how-to-run-simulations.html)

### Inferences
- In Flower simulation, `num-cpus`/`num-gpus` only control how many ClientApps run concurrently on the host. They do not make a client "slower". Timeouts measure real elapsed time, so the step-count notion of weakness never meets a deadline.
- To get a virtual clock, time each ClientApp's training and upload inside `fit`/`train` (or compute it from steps × ms/step + bytes/bandwidth) and return it in the reply metrics. The ServerApp then applies the policy (max, k-th order statistic, deadline) offline.
- In the Docker demo, container CPU limits give real slowdowns, so `timeout` works there. Report both the measured container times and the virtual-clock prediction to show that the model is calibrated.

### Gaps
- Not verified: whether Flower 1.45 exposes an asynchronous/buffered strategy (a FedBuff equivalent) in the Message API. Not verified: whether `round_timeout` is still honoured in the new `ServerApp`/`Grid` path or only in the legacy `start_server` path.
- Not verified: the exact `pyproject.toml` key syntax for client resources in current Flower (the docs page showed only CLI forms).

---

## Recommended reporting and simulation setup (deliverables a–c)

### Takeaway
Report a per-mode cost table, simulate time with a sourced 10× log-uniform speed spread plus independent bandwidth, and compare the team's partial-work scheme against wait-for-all, over-select/deadline-drop and buffered async. Write all four as functions of the same per-client time T_i.

### Cited Findings
- Over-selection of 130% and 6–10% drop-out [Bonawitz, arXiv:1902.01046](https://arxiv.org/abs/1902.01046) [abs+text]; first-K-of-1.3K [Oort, arXiv:2010.06081](https://arxiv.org/abs/2010.06081) [abs+text]; buffered async with K updates and a half-normal delay [FedBuff, arXiv:2106.06639](https://arxiv.org/abs/2106.06639) [abs+text]; over-selection bias and timing [PAPAYA, arXiv:2111.04877](https://arxiv.org/abs/2111.04877) [abs+text]; virtual-clock formula [FedScale, arXiv:2105.11367](https://arxiv.org/abs/2105.11367) [abs+text]; order-of-magnitude device spread [FedScale](https://arxiv.org/abs/2105.11367), [PAPAYA](https://arxiv.org/abs/2111.04877) [abs+text].

### Inferences

**(a) Recommended cost table for the 5-client LoRA demo**

Rows: one per training mode, plus a per-round aggregate.
- top-2-only LoRA;
- full-depth LoRA;
- full-depth + activation checkpointing;
- optionally full fine-tuning as a reference.

Below these, one row per client class (weak / strong) giving that class's per-round totals.

Columns:

| Mode | Trainable params | GFLOP / step (measured; analytic) | ms / step (T4, fp32, B = 8 × 128) | Peak GPU mem (GB, `torch.cuda.max_memory_allocated`, reset per step) | Upload / report (MB) | Download / round (MB) | Steps / round (weak, strong) | Client time / round (s) = steps × ms + MB / BW | Rounds to target | Time-to-target (virtual h) | Total bytes to target (MB) | Total GFLOP to target | Energy (Wh, est. = TDP-or-nvidia-smi power × time) |
|---|---|---|---|---|---|---|---|---|---|---|---|---|---|
| top-2 | | 366; 367.5 | 137 | | 0.246 | | | | | | | | |
| full-depth | | 523; 520.5 | 215 | | 1.475 | | | | | | | | |
| full + ckpt | | 704; 699 | 294 | | 1.475 | | | | | | | | |

Notes on the table:
- State the target quality (MLPerf-style fixed target), the hardware, the dtype and the number of seeds.
- Report download bytes separately from upload.
- Give energy as an estimate, with its method named. Measured nvidia-smi power is preferred, following Qiu et al.

**(b) Recommended device-speed distribution for simulation**
- Compute: speed multiplier m_i ~ **LogUniform[1, 10]**, so step time = t_step(mode) × m_i.
  - Source: FedScale "order-of-magnitude difference" (AI Benchmark trace); PAPAYA "differ by an order of magnitude".
  - For 5 clients, use fixed quantiles of this distribution (m = 1, 1.78, 3.16, 5.62, 10) so runs are reproducible.
- Bandwidth: BW_i ~ LogUniform[1, 100] Mbps, drawn independently of compute. Source: FedScale/MobiPerf 10³–10⁵ kbps.
- Per-round jitter: multiply each client's time by (1 + |N(0, σ²)|), i.e. a half-normal delay, with σ ≈ 0.25 as a sensitivity knob.
  - Source for the shape: FedBuff (matches production). σ itself is not sourced and should be swept.
- Optional availability: a drop-out probability of 6–10% per round (Bonawitz) or 11.6% (Yang et al.).
- Label the whole distribution as "parameterised from FedScale/PAPAYA/FedBuff". It is not the FedScale trace itself.

**(c) Three straggler-policy baselines, in the same time model**

Per-client time in round r:

T_i = s_i · t_step(mode_i) · m_i + U(mode_i) / BW_i + D_down / BW_i^down + L

where:
- t_step ∈ {137, 215, 294} ms;
- U ∈ {0.246, 1.475} MB;
- L = fixed RPC latency (e.g. 50–200 ms).

The baselines:
1. **Wait-for-all synchronous (FedAvg).** Everyone does the same s steps at full depth. Round time = max_i T_i. Unbiased and slowest; the reference for "no straggler handling".
2. **Over-select + deadline/drop (Bonawitz / Oort style).** Select all 5 and aggregate the first k = 4 (≈ 5/1.3), or everyone who finishes before deadline D. Round time = min(D, T_(k)), where T_(k) is the k-th order statistic. Report:
   - wasted compute (Σ over dropped clients of their partial T_i; the "22% rejected" analogue);
   - per-client inclusion rate;
   - per-client / per-subgroup accuracy, to expose the PAPAYA-style bias.
3. **Buffered async (FedBuff), K = 2 or 3.** The K = 10 default is impossible with 5 clients. Each client loops independently with period T_i, and the server steps whenever K updates are buffered (staleness-weighted). Wall-clock to target comes from an event-driven simulation over the T_i. Report the per-client update share, since TimelyFL warns that fast clients dominate.

The method under test (COVER partial work: weak clients do s_weak ≪ s_strong full-depth or top-only steps under a common deadline) then sits at round time ≈ D, with all 5 clients included every round.

**Worked illustration** (assumed s values, not results): weak m = 10, s = 5, full-depth, BW = 1 Mbps:
- compute = 5 × 0.215 × 10 = 10.75 s;
- upload = 1.475 × 8 / 1 = 11.8 s;
- total ≈ 22.6 s.

The same client in top-only mode: 5 × 0.137 × 10 + 1.97 ≈ 8.8 s. At low bandwidth, the top-only upload saving (6×) matters as much as the compute saving.
