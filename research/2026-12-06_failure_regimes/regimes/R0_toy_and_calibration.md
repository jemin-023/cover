# R0: the Phase-2 toy (`scripts/ftoy.py`) and what it can and cannot say

**What it is.** A numpy copy of the GPT-2 harness's *server* logic on a separable quadratic model:
- client budgets, availability, crashes and lr decay as in `code/lm/fedlora.py`;
- FedNova-uniform per-block mean with constant τ_eff = π·budgets;
- the 2×median report clip;
- the robust trust region rtr2-r0, as in the D1 toy;
- naive FedAvg-n: n-weighted raw deltas, no clip, crashed reports dropped.

Weak devices train either the top block only (top-only arms) or 0.7× the steps at full depth (COVER).

**Calibration, step 1** (`p2_calibrate.out`, `p2_calgrid.out`). Target: GPT-2's ratio of improvements over the
untrained model, COVER/FedNova-clip, from LM9: X 1.55, H 0.98, S1 0.96.

| world | GPT-2 target | best toy config | toy, first version |
|---|---|---|---|
| X | 1.55 | 1.34 | far more |
| H | **0.98** | **1.06** | far more |
| S1 | 0.96 | 1.00 | |

- The best of 18 configs (shared shift 1, lower-block domain scale 1, lr0 0.06) hits none of the targets.
- The toy **overstates the value of coverage**: H shows a gain where GPT-2 shows a small cost.
- It never makes naive FedAvg collapse as it does on GPT-2 X (improvement ratio 0.03). Toy FedAvg/FedNova is 0.7–1.0.
- Reason: every block is separable and domain-specific, so a block that weak data never reaches always keeps a floor.
  That is the separability premise, which is unproven on GPT-2 (3 Dec audit #8).

**Calibration, step 2: stability** (`p3_stabcal.out`). Setting: shared shift 2, lr0 0.3, noise 0.3, GPT-2's server steps
(1.0, 0.5). With no bursts, this matches GPT-2's stability pattern:
- COVER-clip blows up on 10/60 seeds (GPT-2: 6/20 in LM7 and 3/20 in LM8);
- SAFE2, FedNova-clip and FedAvg-n do not.

P3 and P4 use this setting.

**Transfer rule for everything that follows.**
- The toy is fit for **server-rule mechanism questions**: clip, trust region, amplification, attack surface.
- It is **not** fit for **data-split questions** (P1, P2, how big the X gain is). On those it is biased towards COVER.
- At most it gives a one-sided hint: if the toy shows no gain, GPT-2 probably shows none either. The converse does
  not hold.
- No GPT-2 claim is made from it.
