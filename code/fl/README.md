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

From the repository root:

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

## Docker (CPU + CUDA)

Container definitions live in [`docker/`](docker/) (`Dockerfile.cpu`, `Dockerfile.cuda`) with a repository-root [`.dockerignore`](../../.dockerignore). **All `docker build` commands MUST use the repository root as the build context** so the image receives both `code/fl/` and the frozen reference files `code/lm/{fedlora.py,dc_arms.py,fedlora_dc.py}` and `code/lm/data/*.npy` resolved by `cover_fl/profiles.py` via `../../lm`.

Both images:
- Run as a non-root user (`appuser`) with `WORKDIR /workspace/code/fl`.
- Set `ENV PYTHONUNBUFFERED=1`, `TOKENIZERS_PARALLELISM=false`, `COVER_FL_THREADS=2`, and `HF_HOME=/opt/hf_cache`.
- Pin the exact versions from [`requirements.txt`](requirements.txt) on Python 3.12.

### A. CPU Image (`Dockerfile.cpu`, `python:3.12-slim`)

Installs `torch==2.14.1` from the PyTorch CPU index first, then `requirements.txt`.

```bash
# Build (from repo root)
docker build -f code/fl/docker/Dockerfile.cpu -t cover-fl:cpu .

# Run tiny-profile simulation
docker run --rm cover-fl:cpu python -m cover_fl.run \
  --engine inprocess --world X --arm COVER-clip --seed 100 --T 4 --eval-every 2 \
  --profile tiny --device cpu --out /tmp/run.jsonl

# Run the complete tiny-profile test suite (M1 + M2 + M3)
docker run --rm cover-fl:cpu python -m pytest tests -q
```

### B. CUDA Image (`Dockerfile.cuda`, `ubuntu:24.04` + CUDA torch wheel)

Uses plain `ubuntu:24.04` (native Python 3.12) and installs `torch==2.14.1` from `https://download.pytorch.org/whl/cu126`. The wheel bundles its own CUDA 12.6 runtime, cuBLAS and cuDNN, so no `nvidia/cuda` base is needed; the NVIDIA Container Toolkit mounts only the host driver. Any CUDA 12.x driver (`>= 525`, e.g. 551.x on an RTX 4050 laptop) works through CUDA minor-version compatibility.

```bash
# Build (from repo root)
docker build -f code/fl/docker/Dockerfile.cuda -t cover-fl:cuda .

# Verify GPU availability inside the container (must print True)
docker run --rm --gpus all cover-fl:cuda python -c "import torch; print(torch.cuda.is_available())"

# Run the full test suite on a GPU host
docker run --rm --gpus all cover-fl:cuda python -m pytest tests -q

# Run the full-profile GPU comparison demo (mounts local ./out to persist artifacts)
docker run --rm --gpus all -v "$(pwd)/out:/tmp/out" cover-fl:cuda python -m cover_fl.compare \
  --engine flower --world X --arms FedAvg-n COVER-clip --seeds 100 --T 40 --eval-every 5 \
  --profile full --device cuda --out /tmp/out/demo_X
```

### C. Windows PowerShell (Docker Desktop + WSL2)

Prerequisites on Windows:
- **Docker Desktop** with the **WSL2 backend** enabled (`wsl --install` on Windows 10/11).
- For `--gpus all` with `cover-fl:cuda`, install a Windows NVIDIA driver that supports CUDA on WSL2 (no separate Linux driver inside WSL2).

Run from the repository root in PowerShell:

```powershell
# Build CPU and CUDA images
docker build -f code/fl/docker/Dockerfile.cpu -t cover-fl:cpu .
docker build -f code/fl/docker/Dockerfile.cuda -t cover-fl:cuda .

# CPU test suite
docker run --rm cover-fl:cpu python -m pytest tests -q

# CPU tiny-profile run saving output to .\out
New-Item -ItemType Directory -Force out | Out-Null
docker run --rm -v "${PWD}\out:/tmp/out" cover-fl:cpu python -m cover_fl.run `
  --engine inprocess --world X --arm COVER-clip --seed 100 --T 4 --eval-every 2 `
  --profile tiny --device cpu --out /tmp/out/run.jsonl

# CUDA availability check and test suite
docker run --rm --gpus all cover-fl:cuda python -c "import torch; print(torch.cuda.is_available())"
docker run --rm --gpus all cover-fl:cuda python -m pytest tests -q
```

### D. Linux & NVIDIA Container Toolkit

On Linux, CPU containers require Docker Engine (`docker build` / `docker run` commands in §A). To pass host GPUs into `cover-fl:cuda` with `--gpus all`:
1. Install the host NVIDIA driver (CUDA 12.x-compatible) and **NVIDIA Container Toolkit** (`nvidia-container-toolkit`).
2. Configure the Docker runtime and restart Docker:
   ```bash
   sudo nvidia-ctk runtime configure --runtime=docker
   sudo systemctl restart docker
   ```
3. Verify with `docker run --rm --gpus all cover-fl:cuda python -c "import torch; print(torch.cuda.is_available())"`.

**Troubleshooting: `nvidia-container-cli: requirement error: unsatisfied condition: cuda>=12.6`** (typical on driver 551.x, which reports CUDA 12.4). This comes from an image built from the older `nvidia/cuda:12.6.3-runtime` base, which sets `NVIDIA_REQUIRE_CUDA=cuda>=12.6`. The current `Dockerfile.cuda` uses `ubuntu:24.04` and sets no such requirement, so rebuild from the current checkout (`git pull`, then `docker build --no-cache -f code/fl/docker/Dockerfile.cuda -t cover-fl:cuda .`; use `--no-cache` only if an old base layer is cached). The cu126 wheel runs on drivers `>= 525` via CUDA minor-version compatibility. A cu124 wheel is not an option: the PyTorch index has no `torch==2.14.1` for cu124 (only cu126 and cu130).

### E. Docker Memory Allocation

Per [`SPEC.md`](SPEC.md) §3, M2 and M3 Flower/Ray tests concurrently hold ~3 GPT-2 copies (controller, Flower server, and 1 Ray client actor at `max_parallel=1`), requiring **~5 GB RAM** inside the container.

On **Docker Desktop for Windows**:
- **WSL2 backend (default):** WSL2 defaults to 50% of host RAM (which may be < 5–6 GB on 8–12 GB laptops). Create or edit `%USERPROFILE%\.wslconfig`:
  ```ini
  [wsl2]
  memory=8GB
  ```
  Then apply it in PowerShell with `wsl --shutdown` and restart Docker Desktop.
- **Hyper-V backend:** Open **Docker Desktop → Settings → Resources → Memory** and allocate at least **6–8 GB**.

### F. GPT-2 Weights Caching & Image Size

- **Default (build-time caching):** Both Dockerfiles pre-fetch GPT-2 (`~550 MB`) into `HF_HOME=/opt/hf_cache` during `docker build` so containers are self-contained and run tests offline without downloading weights again.
  - Measured image sizes (`docker images`): **`3.45 GB`** for `cover-fl:cpu`; **`12.9 GB`** for `cover-fl:cuda` (16.6 GB on the earlier `nvidia/cuda` base) (includes Python, PyTorch, dependencies, `code/lm/data/*.npy` ~3.3 MB, and cached GPT-2 ~550 MB).
- **Alternative (`HF_HOME` persistent volume):** To override the cache directory with a reusable named Docker volume `cover-fl-hf-cache`:
  ```bash
  docker volume create cover-fl-hf-cache
  docker run --rm -e HF_HOME=/opt/hf_cache -v cover-fl-hf-cache:/opt/hf_cache cover-fl:cpu \
    python -m pytest tests -q
  ```

### Ray shared memory (`--engine flower`)

Ray's object store wants `/dev/shm` larger than Docker's 64 MB default. For `--engine flower` add `--shm-size=2g` to
`docker run` (and `shm_size: 2gb` per service in Compose), otherwise Ray falls back to `/tmp/ray` and warns.

Verified 2026-11-27 on Arch Linux, Docker 29.9.3, RTX 4050 Laptop (driver 615): CPU image all 33 tests in the container
(`--network none`; the Flower tests were OOM-killed at `--memory=5g` and pass at `--memory=6500m`, so give the container
≥ 6.5 GB for the full suite),
CUDA image `torch.cuda.is_available() == True`, and the tiny profile on `--device cuda` gives identical results with
`--engine inprocess` and `--engine flower`. Image sizes: `cover-fl:cpu` 3.49 GB, `cover-fl:cuda` 12.9 GB.

### G. Compose Demo (M5b)

Multi-container federated deployment lives in [`docker/docker-compose.yml`](docker/docker-compose.yml) with [`docker/compose_server.py`](docker/compose_server.py) and the dashboard in [`dashboard/`](dashboard/README.md), using the `cover-fl:cpu` image (`Flower 1.45.0`).

#### Architecture & Resource Limits
- **`server`:** Starts `flower-superlink --insecure --disable-runtime-dependency-installation --host 0.0.0.0`, initializes `/events` ownership for `appuser` (`uid=1000`), copies `flwr_app/flwr-config.toml` to `$FLWR_HOME/config.toml` (`local-deployment` -> `server:8000`), runs both `FedAvg-n` and `COVER-clip` (`world="X"`, `seed=100`, `T=12`, `eval_every=3`, `profile="demo"`; override with `COMPOSE_T`, `COMPOSE_EVAL_EVERY`, `COMPOSE_PROFILE`, `COMPOSE_WORLD`, `COMPOSE_SEED`, `COMPOSE_ARMS`) via `flwr run`, validates each stream with `validate_stream(events, T)`, and archives each arm's JSONL.
- **`client0`–`client4`:** Five independent `flower-supernode` containers (`partition-id=0..4`, `num-partitions=5`, `shm_size: 2gb`, `PYTHONPATH=/workspace/code/fl`) with decreasing CPU limits. Local steps follow the `demo` profile (`TAU` 8/4/2/1/1: the real 40/20/10/4/2 ordering at demo size; the `full` profile has the real 40/20/10/4/2), with the real availability 1.0/0.9/0.8/0.6/0.5 and lowest layer 0/0/0/10/10 (`code/lm/fedlora.py`). CPU caps change wall-clock time, not seeded math; `>= 2g` RAM per client is required because each GPT-2 copy uses ~1.5 GB:
  - `client0`: `cpus: 2.0`, `mem_limit: 3g`
  - `client1`: `cpus: 1.5`, `mem_limit: 2560m`
  - `client2`: `cpus: 1.0`, `mem_limit: 2560m`
  - `client3`: `cpus: 0.75`, `mem_limit: 2g`
  - `client4`: `cpus: 0.5`, `mem_limit: 2g`
- **`dashboard`:** Read-only web page at http://127.0.0.1:8501 (this machine only; `DASHBOARD_PORT` changes the port). Mounts `events:/events:ro` and the [`dashboard/`](dashboard/README.md) folder, so page edits need no image rebuild. Starts without waiting for the server and stays up after it exits. `docker/dashboard.py` is the old terminal view, kept as a fallback: `docker compose -f code/fl/docker/docker-compose.yml run --rm --no-deps -v ./code/fl/docker:/workspace/code/fl/docker:ro dashboard python /workspace/code/fl/docker/dashboard.py`.

#### Running the Demo (Linux & Windows PowerShell)
```bash
# Build/refresh cover-fl:cpu from repo root
docker build -f code/fl/docker/Dockerfile.cpu -t cover-fl:cpu .

# Stage demo: run in the background, open http://127.0.0.1:8501, follow the server log
docker compose -f code/fl/docker/docker-compose.yml up -d
docker compose -f code/fl/docker/docker-compose.yml logs -f server

# Same run as an unattended check (stops everything, the dashboard too, when the server exits)
docker compose -f code/fl/docker/docker-compose.yml up --abort-on-container-exit --exit-code-from server

# Clean up containers/network (add -v to also remove the events volume; do that between demos)
docker compose -f code/fl/docker/docker-compose.yml down
```

#### Events Volume & Files
- **Volume:** Named volume `events` mounted at `/events` (read-write on `server`, read-only on `dashboard`).
- **Live stream:** `/events/events.jsonl` (truncated at each run start by `EventSink`, flushed after `run_start` and each round).
- **Archived per-arm streams:** `/events/X_FedAvg-n_s100.jsonl` and `/events/X_COVER-clip_s100.jsonl`.

#### Live Dropout Demo (`client3`)
`COVER_FL_ROUND_TIMEOUT` defaults to `120` seconds. During an active round where `client3` is planned (e.g., round 3 in `world="X"`, `seed=100` after round 2 completes):
```bash
# 1. Stop client3 mid-run -> server marks client3 as status="failed" after timeout and continues to run_end
docker compose -f code/fl/docker/docker-compose.yml stop client3

# 2. Restart client3 -> container reconnects to SuperLink for subsequent runs
#    (Note: in Flower 1.45, a restarted SuperNode registers a new ephemeral node_id, so it
#    cannot rejoin the existing run under the protected configuration and the already-running
#    ServerApp's cached node_of[3] keeps marking round 5 as failed; subsequent flwr run
#    invocations discover the new node_id. Dropout handling and continued training still succeed.)
docker compose -f code/fl/docker/docker-compose.yml start client3
```

#### Numerical Reproducibility Note
- Compose (`flwr run`) matches `--engine flower` with `COVER_FL_THREADS=2` to six decimal places (`FedAvg-n` summary `xent=4.566238` vs `4.566238`).
- `COVER-clip` remains within `CE_TOL=2e-4` against `--engine inprocess` (`max_ce_diff=1.846e-05`).
- Unclipped `FedAvg-n` on world `X` is sensitive to PyTorch thread-count differences, so comparison against `--engine inprocess` exceeds `CE_TOL=2e-4` from round 3 onward (`1.818e-03`–`3.774e-02`). This is a numerical reproducibility limitation of unclipped `FedAvg-n`, not a Compose aggregation bug.
