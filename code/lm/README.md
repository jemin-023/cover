# code/lm: federated LoRA on GPT-2 and TinyLlama

Five simulated clients, five text domains, different data sizes, step budgets, availability and crash rates. Every run is
seeded, and runs that are compared share seeds, clients and schedules.

## Core

| File | What it is |
|---|---|
| `fedlora.py` | The harness: PEFT FFA-LoRA model, gradient sketch, local training, evaluation, COVER's step allocator, the federated loop |
| `fedlora_dc.py` | Campaign runner used by the confirmatory runs |
| `dc_arms.py` | Server rules: COVER's clipping, FedNova average, momentum and trust region, plus baselines |
| `fedlora_scale.py` | TinyLlama 1.1B version |
| `fedlora_inf.py` | Runner that also records each client's influence on the model |
| `prep_data.py`, `prep_data_llama.py` | Build the per-domain data in `data/` and `data_llama/` |
| `bench_cost.py` | FLOPs and memory of top-only, full-depth and checkpointed steps (the 0.70 and 0.52 ratios) |
| `separability.py` | Can lower-layer updates be predicted from upper layers? |

Some files are frozen: preregistrations list their checksums. One later fix changed `dc_arms.py` after the campaigns: the
`-s<number>` knob no longer also matches arm names such as `full-same`. It does not change any recorded arm; to match the
listed checksum, check out the file from before that commit.

## Campaigns and analyses

`analyze_*.py` turn stored rows into the `*_analysis.txt` files in [`../results/lm/`](../results/lm). The launch scripts
are in [`launchers/`](launchers).

## Data

The committed `.npy` files hold 128-token blocks, a few thousand per domain, tokenised from public datasets:

| Domain | Source |
|---|---|
| News | `vblagoje/cc_news` |
| Wiki | `Salesforce/wikitext` (wikitext-103-raw-v1) |
| Dialogue | `knkarthick/dialogsum` |
| Legal | `FiscalNote/billsum` |
| Code | `codeparrot/codeparrot-clean-valid` |

Each dataset keeps its own licence; see its page on the Hugging Face Hub.

## Setup

```bash
pip install torch transformers==5.20.2 peft==0.21.2 numpy datasets
```

```bash
python code/lm/fedlora.py --help
```
