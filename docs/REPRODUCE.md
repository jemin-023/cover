# Reproducing the work

All commands run from the repository root unless a step says otherwise.

## Figures and numerical checks (CPU, minutes)

```bash
pip install numpy matplotlib
```

```bash
python docs/assets/make_figures.py
```

```bash
python code/check_identities.py
```

```bash
python code/check_07_coverage.py
```

```bash
python code/toy_sim.py --T 400 --seeds 5
```

The other NumPy experiments are listed in [`code/README.md`](../code/README.md). `bash tools/verify_math.sh` runs the
numerical checks and, if the Lean project is set up, the Lean build.

## Flower runtime (CPU, Python 3.12)

```bash
python3.12 -m venv .venv-fl
```

```bash
source .venv-fl/bin/activate
```

```bash
pip install torch==2.14.1 --index-url https://download.pytorch.org/whl/cpu
```

```bash
pip install -r code/fl/requirements.txt
```

```bash
cd code/fl
```

```bash
python -m cover_fl.compare --engine inprocess --world X --arms FedAvg-n COVER-clip --seeds 100 --T 4 --eval-every 2 --profile tiny --device cpu --out out/cmp
```

GPT-2 weights (about 550 MB) download from Hugging Face on first use. Docker images, the Compose deployment, Windows
instructions and the test suite are in [`code/fl/README.md`](../code/fl/README.md).

## GPT-2 and TinyLlama campaigns (GPU)

The campaigns ran on a laptop RTX 4050 and on Kaggle T4 GPUs.

```bash
pip install torch transformers==5.20.2 peft==0.21.2 numpy datasets
```

```bash
python code/lm/fedlora.py --help
```

The tokenised data for both models is committed (`code/lm/data/`, `code/lm/data_llama/`); `code/lm/prep_data.py`
rebuilds it from the public datasets. Each campaign's seeds, arms and rules are in its `prereg_*.md`, and the scripts
that launched it are in [`code/lm/launchers/`](../code/lm/launchers). Those launchers carry machine and Kaggle account
names; edit them for your own setup.

Stored result rows can be re-analysed without a GPU with the matching `code/lm/analyze_*.py`.

## Lean proofs

Lean 4.36.0 with Mathlib v4.36.0.

```bash
cd lean
```

```bash
lake exe cache get
```

```bash
lake build Audit
```

```bash
lake env lean Audit/Axioms.lean
```

The last command prints the axioms each main theorem depends on; only `propext`, `Classical.choice` and `Quot.sound`
should appear. The most recent modules (secure clipping and the step-0 gate) were built individually and have not been
part of a full `lake build Audit` run; see [`lean/STATUS.md`](../lean/STATUS.md).
