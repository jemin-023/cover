# D8 knowledge: what COVER costs when devices hold alike data (2026-12-12)

Compiled from the repo (sources named per line). Evidence labels as in the brief.

## 1. What "alike" means in the code
- GPT-2 worlds (`code/lm/fedlora.py` WORLDS, `fedlora_dc.py` WSPEC): X rho = 1 (client k = domain k), H rho = 0.5 (half own domain,
  half 5-domain mixture), S1 rho = 0 (IID), Q / QX = H / X with a data-rich client 0. The **compute** spread (TAU 40/20/10/4/2,
  weak clients 3, 4 top-2-layers-only under the baselines) is the same in every world. "Alike" = alike data, not alike devices.
- COVER (SAFE2 = `COVER-rtr2-r0-clip`, hp (1.0, 0.5), lr0 0.2): weak clients run floor(C_RATIO s + u) full-depth steps instead of
  s top-only steps; FedNova-pi aggregate, 2 x median clip, robust trust region. FedNova-clip: same server, weak top-only
  (hp (1.0, 0.5) in H/S1, (0.3, 0.5) in X). FedAvg-n: n-weighted raw deltas, crashed clients dropped, plain step (1, 0), lr0 0.2.

## 2. The cost, measured [existing GPT-2 rows, LM9 seeds 170-189, device d1 bf16; `research/d1/lm9_res/lm9_analysis.txt`]
| world | SAFE2 - FedNova-clip | SAFE2 - FedAvg-n | SAFE2+PP2 - FedAvg-n+PP2 |
|---|---|---|---|
| H | +0.0123, 1/20 wins, CI [+0.0064, +0.0181] | +0.0067, 5/20, CI [+0.0022, +0.0111] | -0.0049, 17/20 |
| S1 | +0.0158, 1/20, CI [+0.0098, +0.0218] | **+0.0276, 0/20**, CI [+0.0238, +0.0314] | +0.0158, 0/20 |
- In S1 untuned FedAvg-n is the best arm; in H FedNova-clip is. FedNova-clip - FedAvg-n: H -0.0056, S1 +0.0118.
- X / QX / L: SAFE2 wins -0.165 / -0.19 / -0.175 vs FedNova-clip, 20/20 (LM9, LM11). FedAvg-n blows up in X 17/20 (LM9).
- LM12 WAIT-E non-inferiority FAIL (+0.0169, CI upper +0.0208 vs margin +0.02): a different question (wait for full-depth).
- F1 (`research/2026-12-06_failure_regimes/PHASE1.md` s3): the win needs a domain whose data sit mostly on weak devices;
  weak-only share X 1.0 (win), Q .47, H .38, S1 .15 (all lose). G1 GPT-2 dev: share .75 -0.035, .5 -0.011, .25 +0.002.

## 3. Step-0 heterogeneity, already measured [existing GPT-2 rows, `code/results/lm/tau_start.jsonl`, seeds 60-69, 100, 101]
`fedlora.tau2` (frozen): cross-fitted between-client heterogeneity tau2_b of the full-depth B-gradient at B = 0 (16 minibatches
per client, two independent half-means), mu2_b = squared mean gradient. Ratio on the 10 lower blocks (the blocks only COVER
trains on weak clients), my recomputation from the file:
- X: 1.89 - 2.12 (12 seeds); H: 0.39 - 0.63; S1: -0.03 - 0.12. Never used as a gate (PS_TEAM_PLAN D8: "step-0 gate proposed,
  never run").

## 4. What was tried and failed
- EB-DFC (COVER+DC) was not no-regret in S1 (PS_TEAM_PLAN D8 row). PP2 halves the cost post hoc (exploratory).
- No gate was ever run.

## 5. Small net [exploratory, my dev rows `dev1.jsonl`, seeds 6000-6009]
The repo small net gives each client its own teacher, so any nonzero SPEC makes weak clients' data unique. COVER wins in every
non-IID world tried (A1 all shift .15: SAFE2 - FedAvg-n -0.040 plain); only exact IID (S1) shows a (small, noisy) cost.
See IDEAS.md / prereg for numbers.

## 6. Open
- No gate, no no-regret guarantee, no Lean statement for the alike-world regime.
- The fallback choice matters: FedNova-clip is not the best plain rule in S1, FedAvg-n is not in H.
