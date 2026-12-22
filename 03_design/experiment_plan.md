# Small-scale experiment plan and record

The first stage of the work, on small models before GPT-2. Raw outputs are in [`code/results/`](../code/results); the GPT-2
and TinyLlama campaigns are summarised in [`docs/RESULTS.md`](../docs/RESULTS.md). numpy on CPU (12 processes × 1 BLAS thread). Testbeds: a quadratic toy, a
3-layer MLP (16-64-64-8) and a 6-layer MLP (16-48×5-8), each with 5 heterogeneous clients and LoRA-type adapters.

## Fixed protocol (since 2026-10-22)
- **Worlds** (3-layer net): **S2** default (client 4 = small unique domain on the weakest device), **REV** reversed
  compute (the data-rich client is the weakest device), **S1** IID (harmlessness), **O** client 4 offline in rounds
  60–110, **L** client 4 leaves for good at round 15, **M** = S2 with client 4 memory-bound (top-only forever).
  Compute: steps (40, 20, 10, 4, 2); availability (1, .9, .8, .6, .5); mid-round crashes (0, .05, .1, .3, .3); weak
  clients train the top layer only.
- **Tuning:** every arm's server optimizer is tuned on seeds 100–102, over momentum {(1, 0)} ∪ {0.1, 0.3, 1} × {0.5, 0.9}
  and Adam lr {0.003 … 0.3}, by mean uniform cross-entropy.
- **Evaluation:** 10 (or 20) *paired* fresh seeds that were not used to pick the idea. Report mean diff, sd and wins/n
  against a reference. Hypotheses and thresholds are written down before running.
- **Metrics:** F_π (uniform-mean test cross-entropy, the objective the theory controls), worst-client accuracy, mixture
  accuracy (data-weighted; favours FedAvg), jitter (sd of F_π over the last 4 evals), outage drop (O), and the departed
  client's accuracy and cross-entropy (L). Labels: WIN / TRADE-OFF / NO BENEFIT / HARM (/ NARROW MISS).

## Record
| ID | question | script | seeds | outcome |
|---|---|---|---|---|
| E1–E9 | closed forms; CHORUS on the toy | `check_identities.py`, `toy_sim.py` | — | verified; CHORUS best on the toy |
| E6–E13 | small net: exactness, heterogeneity, departure | `smallnet.py` | 3 | mixed; departure of a unique weak client unsolved |
| E14–E16 | planning arms; local Adam; FFA-LoRA | `plan_check.py`, `adam_check.py`, `ffa_check.py` | 3 | cap+step-norm TRADE-OFF; Adam erases magnitudes; FFA-grad exact, no loss |
| E17–E19 | server Adam / momentum; outages, departure | `server_adam.py`, `server_mom.py`, `harness.py` | 10 | FedNova-unif + momentum ties CHORUS (F_π), beats it on worst |
| K1–K10 | coverage, IPW/DR, OFS, borrowing | `kill/k12_arms.py`, `kill/k10_offset.py` | 0–9 | coverage big on F_π; borrowing TRADE-OFF; others killed |
| C1 | pre-registered coverage + borrowing | `kill/confirm_c1.py` | 10–19 | H1 narrow miss (L 7/10); H2 failed; H3 TRADE-OFF |
| D1 | why L was marginal | `kill/diag_L.py` | (C1 data) | smaller effect, underpowered bar; departed client's xent |
| C2 | coverage replication + step/compute controls | `kill/confirm_c2.py`, `kill/analyze_c2.py` | **20–39** | coverage helps, 20/20 seeds; not step count or compute |
| WP2a | guarded borrowing | `kill/wp2_scheme.py guard` | **40–49** | guard removes borrowing's harm; no gain on plain FedNova |
| WP2b | final scheme vs every baseline (FFA adapter) + world M | `kill/wp2_scheme.py table` | **40–49** | COVER best on F_π in the tested worlds |
| WP3 | deeper net: dose-response in lower-layer heterogeneity | `deepnet.py run`, `deepnet.py tau` | 20–29 | gain grows with lower-layer heterogeneity |
| WP4 | theory checks [1]–[6] | `check_07_coverage.py` | MC | all PASS |
| WP6 | optimizer-invariant pooling (I4) | `kill/k13_i4_unprecondition.py` | toy | KILLED |
| R4 | effective objective weights per block | `kill/r4_weights.py` | MC | top-only: strong devices own the lower blocks |
| WP3b | floor in loss units (Prop 7.6) | `kill/floor_slack.py` | 20–24 | identity holds; slack does not predict the gain |
| C3 | coverage via activation checkpointing at equal expected FLOPs | `kill/confirm_c3_ckpt.py`, `kill/analyze_c3.py` | **50–59** | H9 MET; worst-client −1 pt in S2/O |

## Outside this plan
- Real activation memory and checkpointing cost were measured later on GPT-2 (`code/lm/bench_cost.py`).
- Natural-language non-IID splits: the GPT-2 and TinyLlama campaigns in `code/lm/`.
