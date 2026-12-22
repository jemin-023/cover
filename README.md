# COVER: federated LoRA fine-tuning where weak devices still train every layer

![Python 3.12](https://img.shields.io/badge/Python-3.12-3776AB?logo=python&logoColor=white)
![PyTorch](https://img.shields.io/badge/PyTorch-EE4C2C?logo=pytorch&logoColor=white)
![Hugging Face PEFT](https://img.shields.io/badge/HF-PEFT%20LoRA-FFD21E?logo=huggingface&logoColor=black)
![Flower 1.45](https://img.shields.io/badge/Flower-1.45-6B47DC)
![Docker Compose](https://img.shields.io/badge/Docker-Compose-2496ED?logo=docker&logoColor=white)
![Lean 4](https://img.shields.io/badge/Lean%204-Mathlib-0A0A0A)
[![License: MIT](https://img.shields.io/badge/License-MIT-green.svg)](LICENSE)

Several devices hold private text and want to fine-tune one shared language model without moving the data. Some are
weak, some drop out mid-run, and one holds far more data than the others. A common fix for a weak device is to let it
train only the top layers, so the lower layers never learn from its data.

**COVER flips the trade: a weak device runs fewer steps, but at full depth.** Same compute budget, every layer covered
by every device. Around that idea this repository has the aggregation rule and its safety guards, a Flower + Docker
runtime with a live dashboard, preregistered experiments up to a 1.1B-parameter model, and proofs in Lean 4.

| 2.1× | −15% | 10 / 10 | 430+ |
|:---:|:---:|:---:|:---:|
| the loss reduction of tuned FedAvg (GPT-2) | perplexity against the strongest baseline | seeds won against FedAvg on TinyLlama 1.1B | theorems machine-checked in Lean 4 |

## Training curves

<picture>
  <source media="(prefers-color-scheme: dark)" srcset="docs/assets/training_curves_dark.png">
  <img alt="Held-out loss by federated round for COVER, FedNova and FedAvg on GPT-2 (20 seeds) and TinyLlama (10 seeds). COVER ends lowest on both." src="docs/assets/training_curves_light.png">
</picture>

Mean test loss across the five clients at each evaluation round, median over paired seeds.

## Results

### GPT-2 small (124M), five clients with five different domains

Five clients hold news, encyclopedia, dialogue, legal and code text, with 2000 down to 200 training blocks. They run
40 down to 2 local steps per round, are available 100% down to 50% of rounds and crash mid-round up to 30% of the time.
The two smallest are the weak devices. 40 federated rounds, 20 paired seeds.

| Method | Held-out loss, nats/token (lower is better) | Next-token accuracy | Seeds where COVER is better |
|---|---:|---:|:---:|
| **COVER** | **2.820** | **48.8%** | |
| FedNova + update clipping | 2.988 | 46.8% | 20 / 20 |
| TrimmedMean | 3.047 | 46.2% | 20 / 20 |
| MIFA | 3.067 | 45.9% | 20 / 20 |
| FedAdam | 3.073 | 45.8% | 20 / 20 |
| FedProx | 3.081 | 45.7% | 20 / 20 |
| FedAvg, tuned | 3.082 | 45.7% | 20 / 20 |
| Drop the weak devices | 3.153 | 44.4% | 20 / 20 |
| FedAvg, untuned | 3.288 | 42.4% | 20 / 20 |

The reference case, where every device runs all its steps at full depth and each round waits for the slowest one,
reaches about 2.80. COVER gets within 0.02 of it without waiting.

<picture>
  <source media="(prefers-color-scheme: dark)" srcset="docs/assets/improvement_dark.png">
  <img alt="Loss reduction over the un-adapted model: COVER 0.49, FedNova 0.32, the other baselines 0.23 to 0.26, untuned FedAvg 0.02." src="docs/assets/improvement_light.png">
</picture>

### Where the gain comes from

<picture>
  <source media="(prefers-color-scheme: dark)" srcset="docs/assets/per_domain_dark.png">
  <img alt="Loss reduction per domain. COVER is far ahead on the legal and code domains held by the weak devices." src="docs/assets/per_domain_light.png">
</picture>

On the legal and code domains, held by the two weak devices, COVER reduces the loss by 0.87 and 0.69 nats. FedNova,
where weak devices train only the top layers, manages 0.36 on each.

### Scale

| Setting (both preregistered, 10 seeds) | Result |
|---|---|
| **TinyLlama 1.1B** | Loss of the deployed (round-averaged) model: COVER **2.096**, FedNova 2.204, FedAvg 2.909. COVER better than FedNova on 9/10 seeds and than FedAvg on 10/10 (FedAvg diverged on some). |
| **20 clients, 5 sampled per round** | COVER ahead by 0.118 over FedNova, 0.203 over tuned FedAvg and 0.304 over dropping the weak devices, on 10/10 seeds each. |

### Robustness

| Concern | What was measured |
|---|---|
| **Devices drop out** | A device that crashes mid-round still contributes its finished steps. In the live deployment a killed client costs one timeout, is then skipped, and rejoins when restarted. |
| **One data-rich device dominates** | Its pull on the model relative to an equal share: FedAvg 2.9×, FedNova 0.59×, COVER 0.35× (preregistered bound: at most 1.25×). |
| **Training blows up** | With update clipping and a server trust region, all 318 stored full-length GPT-2 runs of the final method ended with a lower loss than the untrained model. |
| **Devices have similar data** | Plain COVER costs up to about 0.03 nats here. A check before round 1 picks the better method, correct in 64 of 64 cases. |
| **Privacy** | A secure-aggregation variant costs 0.0003 nats and cuts the server's single-round guess of a device's domain from 98% to 28% correct (chance is 20%). |

Result rows, logs, preregistrations and analysis scripts are in [`code/results`](code/results). The summary with
sources is in [`docs/RESULTS.md`](docs/RESULTS.md).

## How it works

![System diagram: the server sends the model and a shared LoRA basis, each device trains only the B matrices at full depth for a budget-matched number of steps, and the server clips, averages per block and applies momentum.](docs/assets/system_diagram.png)

1. **Shared frozen basis (FFA-LoRA).** A short gradient sketch picks the LoRA `A` matrices once. Devices train and send
   only `B`: at most 1.47 MB per round, about 1/340 of the GPT-2 weights.
2. **Equal compute, full depth.** A weak device that could afford `s` top-layer-only steps runs about `0.70·s` steps
   over all layers instead. 0.70 is the measured FLOP ratio on GPT-2 (0.52 with activation checkpointing).
3. **Step-normalised averaging.** Each block is averaged FedNova-style with equal client weights, so more data, more
   steps or a faster machine do not buy more influence.
4. **Guards.** Reports are clipped at twice the median norm, the server uses heavy-ball momentum, and a robust trust
   region stops runaway steps.

The diagram shows the core round; the trust region acts on the server step. Full specification:
[`03_design/algorithm_spec.md`](03_design/algorithm_spec.md). System design: [`docs/ARCHITECTURE.md`](docs/ARCHITECTURE.md).

## Theory, checked by machine

A result is called *proved* here only when it builds in **Lean 4 + Mathlib** with the standard axioms, with no `sorry`
and no `native_decide`. Everything else is labelled as derived or measured.

- **Why coverage matters.** If no weak device trains a layer, there is an error floor that no server rule can remove,
  under stated independence assumptions. The algebraic core is Lean-checked; the probabilistic part is derived by hand
  and checked numerically.
- **When full depth wins.** The exact training horizon beyond which fewer full-depth steps beat more top-only steps,
  including heavy-ball server momentum (proved for a quadratic model).
- **Server safety and client behaviour.** Lemmas for the trust region and secure clipping, the fixed point under
  uneven participation, and results on asynchronous, strategic and private clients.

Proofs are in [`lean/`](lean), what each theorem does and does not claim is in [`lean/STATUS.md`](lean/STATUS.md), and
the mathematics is in [`02_math/`](02_math).

## Run it

Install the two packages the light-weight scripts need:

```bash
pip install numpy matplotlib
```

Redraw every figure above from the stored results:

```bash
python docs/assets/make_figures.py
```

Check the closed forms numerically (seconds):

```bash
python code/check_identities.py
```

Run a toy federation with dropouts and a data-rich client (about 2 minutes):

```bash
python code/toy_sim.py --T 400 --seeds 5
```

Watch a recorded GPT-2 federated run in the dashboard at http://127.0.0.1:8501 (standard library only):

```bash
python code/fl/dashboard/server.py --events code/fl/dashboard/recordings/events.jsonl
```

Start a 1-server, 5-client deployment with CPU and memory limits per client:

```bash
docker build -f code/fl/docker/Dockerfile.cpu -t cover-fl:cpu .
```

```bash
docker compose -f code/fl/docker/docker-compose.yml up -d
```

The live demo, with a client killed and rejoining mid-run, can also be driven from a **desktop console** (Electron):
see [`code/fl/docker/STAGE.md`](code/fl/docker/STAGE.md).

Full setup for the Flower runtime, the GPU experiments and the Lean build: [`docs/REPRODUCE.md`](docs/REPRODUCE.md).

## Limits and negative results

- When devices hold **similar data**, coverage is not needed and plain COVER is slightly worse than FedAvg.
- The **worst-off client** is only slightly better off than under FedNova (loss 3.74 against 3.76), and tuned FedAvg
  does better on the news domain.
- A data-consistency correction (COVER+DC) that helped on small networks **did not transfer** to GPT-2 and was dropped.
  Asynchronous aggregation showed no gain.
- **Privacy:** secure aggregation does not stop differencing across rounds or membership inference on the final model,
  and COVER's weak devices are more exposed than under FedAvg. Closing that needs differential privacy.
- Baselines were tuned on small grids, and the clients are simulated from public text domains, not real field devices.

## Repository map

| Path | Contents |
|---|---|
| [`code/fl/`](code/fl) | Flower server and clients, Docker/Compose deployment, live dashboard, desktop console, tests |
| [`code/lm/`](code/lm) | GPT-2 and TinyLlama federated LoRA harness, baselines, analysis scripts, data preparation |
| [`code/`](code) | NumPy simulators and small-network experiments |
| [`code/results/`](code/results) | Stored result rows, logs, preregistrations and analyses |
| [`02_math/`](02_math), [`lean/`](lean) | Theory write-ups and their Lean 4 proofs |
| [`03_design/`](03_design) | Algorithm specification and experiment plan |
| [`00_problem/`](00_problem), [`01_research/`](01_research) | Problem statement and literature review |
| [`research/`](research), [`swarm/`](swarm) | Focused studies: stability, dropout, influence, allocation, privacy |
| [`docs/`](docs) | Results summary, reproduction guide, architecture, technical report, short paper |

## Team

Built by team **Trust the Gradients**:

- **Jemin Morabiya** ([jemin-023](https://github.com/jemin-023))
- **Surabhi Pandey** ([pandeyysurabhi](https://github.com/pandeyysurabhi))
- **Tarun Ahuja** ([tarunahuja19](https://github.com/tarunahuja19))

Made for the IITB–Optiver *Perceptron Hackathon 2026*, Theme 1 "Efficient AI at Scale", Problem 1: *Cheap fine-tuning
across weak, scattered devices*. A 3-page [short paper](docs/paper/COVER_short_paper.pdf) covers the first stage of the
work.

## License

[MIT](LICENSE). The bundled text samples come from public datasets that keep their own licences (see
[`code/lm/`](code/lm)).
