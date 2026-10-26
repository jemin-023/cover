# G. Tooling notes (for later implementation; no big-model runs planned now)

This is a proposed Flower Message-API mapping. Numeric layer IDs fit MetricRecord; string names require configuration metadata. Pin Flower/PEFT versions and run an equivalence test before claiming deployed integration.

The independent audit checked documented API shapes, not an installed end-to-end Flower application. Any version numbers below are historical documentation observations, not validated dependency pins.


## Flower (docs at v1.41.x, checked 2026-10-21) ✔
- **Strategy abstraction (Message API):** subclass `Strategy` and implement
  - `configure_train(server_round, arrays, config, grid) -> Iterable[Message]`: one Message **per
    selected node**, so per-client configs (local steps, trained layers, rank) are natural;
  - `aggregate_train(server_round, replies) -> (ArrayRecord | None, MetricRecord | None)`;
  - `configure_evaluate`, `aggregate_evaluate`, `summary()`; `start(grid, initial_arrays, num_rounds,
    timeout=3600, train_config, evaluate_config, evaluate_fn)` runs the loop.
- Types: `Message`, `ArrayRecord` (params), `ConfigRecord` (config), `MetricRecord` (metrics), `Grid`.
- **Failures:** `Message.has_error()` marks failed replies inside `aggregate_*`. Clients that don't reply
  before `timeout` are missing. This is where CHORUS's memory takes over.
- CHORUS report → Flower mapping: `y` blocks in the ArrayRecord; `sigma2`, `q`, `steps`, the list of
  trained blocks and `round_measured` in the MetricRecord/ConfigRecord.
- FlowerTune LLM example (1.41): PEFT LoRA, Flower Datasets, simulation engine, layout
  `client_app.py / server_app.py / dataset.py / models.py`, run with `flwr run . --stream`;
  `--run-config` overrides (e.g. `strategy.fraction-train`).

## Flower Datasets ✔
- `FederatedDataset(dataset=..., partitioners={"train": DirichletPartitioner(num_partitions, partition_by="label", alpha, min_partition_size=10, self_balancing=False, seed=42)})`, `load_partition(i)`.
- Also `PathologicalPartitioner` (fixed classes per client), `ShardPartitioner`, `Linear/Square/ExponentialPartitioner`
  (quantity skew!), `NaturalIdPartitioner`; `plot_label_distributions` for figures.
- **For the PS:** `ExponentialPartitioner` / `SquarePartitioner` give the data-rich-node setting;
  `DirichletPartitioner` gives label skew.

## PEFT notes (○ verify against installed version)
- FFA-LoRA = standard LoRA with `lora_A` frozen (`requires_grad_(False)`).
- An r×r core is not stock PEFT. Write a small wrapper module (forward `x ↦ W₀x + U(S(Vᵀx))`), or freeze
  lora_A/lora_B and insert S between them via a custom layer.
- GPT-2 uses `Conv1D` (weight shape (in, out)). Modules: `attn.c_attn` 768→2304, `attn.c_proj` 768→768,
  `mlp.c_fc` 768→3072, `mlp.c_proj` 3072→768, 12 layers.
- TinyLlama-1.1B: 22 layers, hidden 2048, MLP 5632, GQA with 4 KV heads (q/o 2048×2048, k/v 2048×256).

## Benchmarks / frameworks for federated LLM tuning (○)
- OpenFedLLM (Ye et al., KDD 2024, arXiv 2402.06954); FederatedScope-LLM (Kuang et al., KDD 2024,
  arXiv 2309.00363); FedLLM-Bench (Ye et al., NeurIPS 2024 D&B); FlowerTune LLM leaderboard.
- Natural non-IID text splits: Dolly-15k by category (used by FedIT and FlexLoRA), Super-NaturalInstructions by task.
