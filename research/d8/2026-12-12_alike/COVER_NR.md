# COVER+NR: a no-regret step-0 gate for COVER (D8, 2026-12-12)

## 1. Problem
COVER (deployed: SAFE2 = COVER-rtr2-r0-clip) changes WHAT weak devices train (fewer full-depth steps instead of more
top-only steps). That helps only if the lower layers have something to learn from weak devices' data that strong devices
do not already provide. When devices hold alike data (S1 IID, H half-mixed), it costs: LM9 (seeds 170-189) SAFE2 - FedAvg-n
+0.0276 in S1 (0/20 wins), +0.0067 in H; SAFE2 - FedNova-clip +0.0158 / +0.0123 [existing GPT-2 rows].

## 2. Mechanism
Before round 0 (after the FFA-LoRA sketch, which already asks every client for a full-depth gradient), every client computes
NB = 16 minibatch gradients of the LoRA-B blocks at B = 0 over all 12 blocks (the frozen `fedlora.tau2` Step-0 probe, RNG
stream [seed, 5], never used by training). The server forms, on the L_low = 10 lower blocks (those only COVER trains on weak
clients), from each client's two half-means h1_k, h2_k (8 + 8 minibatches):

  tau2-hat = (1/K) sum_k <h1_k - mean_j h1_j, h2_k - mean_j h2_j>      (cross-fitted between-client heterogeneity)
  mu2-hat  = || (mean_k h1_k + mean_k h2_k) / 2 ||^2                    (squared mean gradient)
  R = sum_{b < 10} tau2-hat_b / sum_{b < 10} mu2-hat_b

Gate: **R > kappa -> run SAFE2 unchanged; R <= kappa -> run plain FedAvg-n** (n-weighted raw deltas, plain step, lr0 0.2).
The decision is made once. The probe does not touch theta, A or any training RNG stream, so the run that follows IS the
chosen arm's run (bitwise; small-net check `d8_smallnet.py check`; GPT-2 re-execution check d8r).

kappa (GPT-2) = 1.0, fixed from the existing dev rows `code/results/lm/tau_start.jsonl` (seeds 60-69, 100, 101; same
estimator, nb = 16): X 1.89-2.12, H 0.39-0.63, S1 -0.03-0.12. 1.0 is just below the geometric midpoint 1.09 of H max and X min
(a misfire in X costs ~0.47 nats because FedAvg-n blows up there; a misfire in H costs ~0.007).

Why FedAvg-n as the fallback (not FedNova-clip): it is the best plain rule in S1 (where the cost is largest, FedNova-clip is
+0.012 worse) and within 0.006 of FedNova-clip in H (LM9). A three-way gate is round 2 (IDEAS #6).

Secondary statistic (logged, not used): weak gap G = cross-fitted ||mean_weak - mean_strong||^2 / mu2 on the same blocks, the
floor theory's quantity (the bias top-only training leaves on a lower block is (|W|/K)(mu_W - mu_S)).

Cost of the probe (disclosed): 16 full-depth minibatch gradients per client, once. For the weakest client (4) this is of the
order of its whole 40-round full-depth budget (about 0.5 x 40 x floor(C_RATIO x 2 + u) steps); for client 0 it is 1 % of its
budget. nb = 8 / 4 decisions are recomputed offline from the saved Gram matrices (secondary).

## 3. Guarantees
Lean file `lean/Audit/D8Gate.lean` (namespace Audit.D8Gate). Status: **[proved, Lean]** for NR1-NR6 as stated below
(13 theorems, standard axioms only, Kaggle CPU Lean kernel 13 Dec 00:24, `lean/axioms_2026-12-13_d8.log`); the expectation
step of NR5 is **numerically checked only**.
- NR1 `gated_closed`, `gated_open`, `gated_traj_closed`: R <= kappa => every iterate of the NR run equals the baseline's;
  R > kappa => it equals COVER's.
- NR2 `paired_cost`, `paired_cost_w`, `cost_zero_of_closed`: sum_s (F_NR,s - F_B,s) = sum_{s: open} (F_C,s - F_B,s);
  no open seed => cost exactly 0. Weighted form = the expected cost E[F_NR] - F_B = sum over open outcomes of p (F_C - F_B).
- NR3 `cost_le_card`: cost <= #open x max per-seed COVER cost.
- NR4 `decision_open_margin`, `decision_closed_margin` (kappa >= 0, mu2-hat > 0): the plug-in decision equals the true
  one whenever |tau2-hat - tau2| + kappa |mu2-hat - mu2| < |tau2 - kappa mu2|. This is the "loss bounded by a function of the
  estimation error" statement: regret is 0 unless the estimation error exceeds the true margin, and then it is at most the
  COVER/baseline gap of that seed (NR3).
- NR5 `tauHat_const`, `tauHat_add`: identical half-means give tau2-hat = 0 (gate closed for any kappa >= 0); the statistic is
  bilinear = signal + cross terms. That the cross terms have expectation 0 under independent halves is checked numerically
  (`nr_numeric_check.txt` (a): cross-fit mean 1.7 +- 2.0 at true 0, 1999.9 vs 1997.0, 7988.1 vs 7988.0; the plug-in is biased
  by +1800). [numerically checked only]
- NR6 `pretest_lower` (impossibility; holds for any real p): if two worlds give the probe the same distribution (open with probability p in both)
  and COVER costs g1 > 0 in one and gains g2 > 0 in the other, every such gate has max regret >= g1 g2/(g1 + g2). So no
  round-0 gate is no-regret everywhere: it can only be no-regret where the probe separates the worlds. With g1 = 0.028 (S1) and
  g2 = 0.165 (X), the bound would be 0.024 if S1 and X were indistinguishable; they are not (R 0.0 vs 2.0).
- Numerical caveat: mu2-hat is the plug-in squared mean, biased upward by noise, so R shrinks toward 0 as the probe noise
  grows (`nr_numeric_check.txt` (b): true ratio 2.0 reads 1.79 at sigma 3 and 1.11 at sigma 8). kappa is therefore tied to
  the probe's batch size and nb, and must be calibrated on the deployed base model with the same probe (done here: tau_start
  used the identical estimator).

## 4. Limits (stated up front)
- kappa is model-specific. On the repo small net with a per-seed base network, R depended on the base network (seeds 6000,
  6005 read R ~0.05 in every world, including worlds where COVER wins by 0.17): see prereg_nr_smallnet.md, dev1.jsonl. With
  one fixed pretrained base (the deployed situation, GPT-2) the seed only changes the data.
- The fallback is FedAvg-n: NR inherits FedAvg-n's cost against FedNova-clip in H (+0.0056, LM9) and SAFE2+PP2's advantage
  in H under PP2 deployment (-0.0049) is given up.
- The probe is a one-time cost on the weakest device.
