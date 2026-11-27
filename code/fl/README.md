# COVER-FedLoRA (`cover_fl`)

Federated LoRA implementation built on top of the frozen reference harness in `../lm/` using Flower (`flwr[simulation]`). See [`SPEC.md`](SPEC.md) for the binding design, event schema, and milestones.

---

## Requirements

- **Python 3.12** (required — Ray Windows wheels and `requirements.txt` target Python 3.12).
- **RAM (see `SPEC.md` §3):**
  - Each GPT-2 instance uses **~1.5 GB RAM** (weights are ~550 MB, downloaded from Hugging Face on first run and cached locally).
  - **In-process runs (`--engine inprocess` / `test_m1_core.py`):** need ~1.5–3 GB RAM and work on **8 GB RAM** machines (no Ray required).
  - **Flower/Ray simulation runs (`--engine flower` / `test_m2_flower.py`, `test_m3_robust.py`):** hold ~3 GPT-2 copies concurrently (controller/test process, Flower server, 1 Ray client actor when `max_parallel=1`), needing **~5 GB free RAM**. **16 GB RAM** is recommended for the full suite; on 8 GB machines, run `test_m1_core.py` and `--engine inprocess` locally and let CI run M2/M3.

---

## Windows Quickstart (Native Python 3.12, PowerShell)

No WSL2 is required for Python 3.12 CPU runs. Ensure Python 3.12 is installed (check with `py -3.12 --version`).

### 1. Create virtual environment & install dependencies

From the repository root (`iitb_perceptron`):

```powershell
py -3.12 -m venv .venv-fl
.\.venv-fl\Scripts\Activate.ps1

# Install CPU PyTorch wheel first so pip does not pull a CUDA build
python -m pip install --upgrade pip
pip install torch==2.14.1 --index-url https://download.pytorch.org/whl/cpu
pip install -r code\fl\requirements.txt
```

> **Note:** If PowerShell blocks script activation, either run `Set-ExecutionPolicy -Scope CurrentUser RemoteSigned` or invoke `.\.venv-fl\Scripts\python.exe` directly without activating.

### 2. Set environment variables & pre-fetch GPT-2 (optional)

```powershell
$env:COVER_FL_THREADS = "2"
$env:TOKENIZERS_PARALLELISM = "false"

# Optional: download and cache GPT-2 weights (~550 MB) under %USERPROFILE%\.cache\huggingface
python -c "from transformers import GPT2LMHeadModel; GPT2LMHeadModel.from_pretrained('gpt2')"
```

### 3. Run the tiny CPU profile

All commands below assume working directory `code\fl`:

```powershell
cd code\fl

# In-process engine (no Ray, lowest RAM usage — works on 8 GB machines)
python -m cover_fl.run --engine inprocess --world X --arm COVER-clip --seed 100 --T 4 --eval-every 2 --profile tiny --device cpu --out out\run_inprocess.jsonl

# Flower + Ray simulation engine (requires Python 3.12 + ~5 GB free RAM)
python -m cover_fl.run --engine flower --world X --arm COVER-clip --seed 100 --T 4 --eval-every 2 --profile tiny --device cpu --out out\run_flower.jsonl

# Arm comparison (writes runs/*.jsonl, summary.json, compare.png)
python -m cover_fl.compare --engine inprocess --world X --arms FedAvg-n COVER-clip --seeds 100 --T 4 --eval-every 2 --profile tiny --device cpu --out out\cmp
```

### 4. Run the tests

From `code\fl`:

```powershell
# M1 framework-free core (22 tests, ~5-10 min on CPU, works on 8 GB RAM)
python -m pytest tests\test_m1_core.py -q

# M2 Flower + Ray runtime (6 tests, ~5-8 min)
python -m pytest tests\test_m2_flower.py -q

# M3 failures, departures & compare CLI (5 tests, ~8-10 min)
python -m pytest tests\test_m3_robust.py -q

# Complete test suite (33 tests, ~20-30 min, 16 GB RAM recommended)
python -m pytest tests -q
```

---

## Linux Quickstart (Python 3.12, Bash)

From the repository root:

```bash
python3.12 -m venv .venv-fl
source .venv-fl/bin/activate

python -m pip install --upgrade pip
pip install torch==2.14.1 --index-url https://download.pytorch.org/whl/cpu
pip install -r code/fl/requirements.txt

export COVER_FL_THREADS=2
export TOKENIZERS_PARALLELISM=false

cd code/fl
python -m cover_fl.run --engine inprocess --world X --arm COVER-clip --seed 100 --T 4 --eval-every 2 --profile tiny --device cpu --out out/run_inprocess.jsonl
python -m pytest tests -q
```

Weights cache under `~/.cache/huggingface`.

---

## GPU Demo (`full` profile)

For the full GPT-2 LoRA campaign setup (40/20/10/4/2 local steps, batch 8 × 128 tokens), install CUDA-enabled PyTorch matching your driver and run with `--profile full --device cuda`:

```bash
python -m cover_fl.compare --engine flower --world X --arms FedAvg-n COVER-clip --seeds 100 --T 40 --eval-every 5 --profile full --device cuda --out out/demo_X
```

## Containers (Docker / Compose)

Containerized deployment with Docker and Docker Compose will be covered in follow-up milestones M5a and M5b.
