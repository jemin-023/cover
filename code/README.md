# code/

| Folder | What it is | Needs |
|---|---|---|
| [`fl/`](fl) | The Flower implementation of COVER: server, clients, Docker Compose, live dashboard, tests | Python 3.12, PyTorch CPU |
| [`lm/`](lm) | GPT-2 and TinyLlama federated LoRA harness, baselines, campaigns and analyses | GPU for the campaigns |
| this folder and [`kill/`](kill) | NumPy simulators and small-network experiments | NumPy, CPU |
| [`results/`](results) | Stored outputs | — |

## NumPy testbed

The first stage of the work: the method was designed and tested on small networks before moving to language models.
`chorus.py` and the CHORUS arms belong to the first aggregator that was tried; a tuned FedNova with momentum ties it, so
it is kept as a baseline.

| file | purpose | runtime |
|---|---|---|
| `chorus.py` | the CHORUS aggregator (reference implementation, framework-agnostic) | — |
| `check_identities.py` | numerical checks [1]–[12] of every closed form in `02_math/` | seconds |
| `toy_sim.py` | quadratic federated toy: 7 methods × 4 scenarios (dominance, outages, departure) | ~70 s |
| `diag_drift.py` | calibration check of the staleness variance (predicted vs realised memory error) | seconds |
| `smallnet.py` | numpy MLP 16-64-64-8 with LoRA/core adapters: `--exp a` exactness, `--exp b` heterogeneity | ~35 s / ~4 min |
| `plan_check.py` | planning arms A1–A5 (cap γ, step-norm) + CHORUS; worlds `S2` default, `S1` IID, `REV` reversed compute; `--world cap` checks the cap math; uses the `smallnet.SPEC` hook (per-client domain shift, all 0 ⇒ IID) | ~15 min / world |
| `adam_check.py` | local Adam vs SGD: `--part 1` norm-vs-steps diagnostic, `--part 2` federated arms | seconds / ~15 min |
| `server_adam.py` | E17: local SGD / server Adam vs alternatives, server lr tuned per arm on held-out seeds, 10 paired seeds, parallel (`--lrs`, `--worlds S2,REV`); `smallnet.e6b(server_lr=...)` is the hook | ~15 min on 12 cores |
| `server_mom.py` | E18: server heavy-ball momentum, (η_s, β) tuned per arm on held-out seeds, paired with E17's JSON; hook `smallnet.e6b(server_lr=..., server_mom=...)` | ~15 min on 12 cores |
| `ffa_check.py` | exact adapters at different capacity: core vs FFA (random / gradient-SVD A) | ~1 min |
| `harness.py` | shared protocol: worlds S2/REV/S1/O/L/M, per-arm server-optimizer tuning on seeds 100–102, paired evaluation, JSON | — |
| `check_07_coverage.py` | checks [1]–[6] of `02_math/07` (floor, borrowing, crossover, heavy-ball horizon, finite-n plug-in, all-rules floor) | ~4 min |
| `kill/confirm_c2.py` | C2: coverage replication + step/compute controls, 5 worlds, 20 seeds (20–39) | ~45 min on 12 cores |
| `kill/analyze_c2.py` | C2's pre-registered statistics (H1r, H1-20, H1-comb, K-a/b/c, X1/X2) | seconds |
| `kill/wp2_scheme.py guard` | WP2a: guarded borrowing (OFS+CKg, NovaCK/NovaCKg) on the C1 testbed, seeds 40–49 | ~25 min |
| `kill/wp2_scheme.py table` | WP2b: the final scheme (FFA adapter) vs every baseline, 5 worlds + world M, seeds 40–49 | ~60 min |
| `kill/wp2_scheme.py m2` | WP2b world M with guarded OFS borrowing (H8′) | ~8 min |
| `deepnet.py run` / `tau` | WP3: 6-layer net, dose-response in lower-layer heterogeneity; τ_b² at start and end | ~35 min / ~10 min |
| `kill/analyze_wp2.py`, `kill/analyze_wp3.py` | pre-registered statistics for WP2 (`guard`/`table`/`m2`) and WP3 | seconds |
| `kill/floor_slack.py small` / `deep` | WP3b: lower-block slack and stationarity gap at the end of training (Prop 7.6) | ~8 / ~12 min |
| `kill/confirm_c3_ckpt.py`, `kill/analyze_c3.py` | C3: coverage via activation checkpointing at equal expected FLOPs, seeds 50–59 | ~25 min |
| `kill/diag_L.py`, `kill/r4_weights.py`, `kill/k13_i4_unprecondition.py` | D1 world-L diagnosis; R4 effective weights; WP6 I4 toy | seconds–1 min |
| `results/` | saved outputs of every experiment | — |

Setup (NumPy is the only dependency):

```bash
pip install numpy
```

```bash
cd code
```

```bash
python check_identities.py
```

```bash
python toy_sim.py --T 400 --seeds 5
```

```bash
python smallnet.py --exp a --seeds 3
```

```bash
python smallnet.py --exp b --seeds 3 --T 200 --methods FedAvg-n,FedNova-pi,MIFA-pi,CHORUS,CHORUS-noMem
```

Method variants (`--methods` in smallnet, all listed in toy_sim): `CHORUS`, `CHORUS-perRound` (c = 1),
`CHORUS-noMem`, `CHORUS-curv` (curvature-corrected memory), `CHORUS-het` (per-client uniqueness τ_k²),
`CHORUS-exit` (Laplace exit summary, smallnet), `CHORUS-fs` (function-space exit memory, smallnet).
Departure scenarios: toy `--scenarios E`, smallnet `--scen L`.

Using the aggregator elsewhere (for example inside a Flower `aggregate_train`):
```python
from chorus import ChorusAggregator
agg = ChorusAggregator(block_sizes=[r*r]*num_blocks, target_weights=pi)
g_hat, diag = agg.aggregate({client: {block: (y, sigma2, q)}}, theta_blocks, eta_eff=lr * tau_eff)
theta_blocks = [th - lr * tau_eff * g for th, g in zip(theta_blocks, g_hat)]
```
