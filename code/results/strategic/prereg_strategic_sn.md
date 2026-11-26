# Preregistration — direction #2 (strategic clients) on the small net

Written 2026-11-27 by the overnight agent after the dev block (seeds 330–339) and BEFORE any confirmatory run; committed
and pushed before the confirmatory seeds were run (see git log). The WORKLOG of 2026-11-26 mentions a drafted small-net
prereg with seeds 340–359; no file was found, so this one is written from `02_math/12_strategic_clients.md` and keeps
those seeds. Code: `code/kill/strategic_smallnet.py` (a trimmed copy of `dfc_smallnet.run` that reproduces it for the old
arms to 1e-12, `check` mode), `code/kill/analyze_strategic_sn.py` (applies the rules below literally).

## Setup (frozen)
- Small net, sync COVER protocol of `dfc_smallnet.py` (T = 200 rounds, lr0 0.15, decay 60, uniform π), plain iterate,
  metric = uniform test xent of the last 4 evals; "hon" = mean test xent over the clients other than the attacker.
- Worlds: **S2** (heterogeneous, M0's X analogue) and **Q** (quantity skew n = 3000/400/200/100/50, `dfc_smallnet` Q).
- Arms: DC = `EBDFC-k0.4` (COVER+DC), DQ = `EBDFC-k0.4-dq-tz` (COVER+DC+DQ, self-reported n and s²), DQ-defended =
  `EBDFC-k0.4-dq-tz-cap2-shat` (server-side ŝ² = median of the round's reported s² per layer, and the cap w ≤ 2p).
  Server (lr, momentum) tuned per world and arm for HONEST play on seeds 100–102 (harness MOM_GRID); attacks are
  evaluated at that point (as `swarm/strategic/ssim.py`).
- Attacks (self-reports only, the attacker trains honestly): **nslie** (claims n = 1e9 and s² × 1e4: the S2 capture),
  nlie (claims n = 1e9 only). Attackers: client 0 (data-rich, strong) and client 3 (weak, small data).
- Confirmatory seeds **340–359 (n = 20)**; dev block 330–339 (both unused before this session).

## Dev block (seeds 330–339) — informs the freeze, NOT evidence
Tables: `dev330_rules.txt` (from `dev330.jsonl`; tuning `tune.jsonl`, tuned values in `dev330.log`: S2 (0.1, 0.9) and
Q (0.3, 0.9) for all three arms). Honest xent: S2 DC 1.7653, DQ 1.7771, defended 1.7729; Q DC 1.8603, DQ 1.8200,
defended 1.8123. Under nslie, honest-client xent change vs the same arm's honest run (attacker share W):

| world, attacker | DC | DQ | DQ defended |
|---|---|---|---|
| S2, client 0 | +.036 (W .30) | **+.877 (W .97)** | +.045 (W .42) |
| S2, client 3 | +.032 (.26) | **+.403 (.95)** | +.015 (.31) |
| Q, client 0 | +.007 (.25) | **+.317 (.98)** | −.002 (.38) |
| Q, client 3 | +.007 (.25) | **+.846 (.97)** | +.086 (.37) |

nlie alone (n lie, honest s²) is weak on DQ (≤ +.031; W ≤ .38) because the honest τ̂² stays large. Under DC, the s² lie
only switches the memory off (λ → 0, back to COVER: +.03 in S2), as 12 Prop S1 says. With ŝ² the s² lie is ignored; the
remaining damage comes from the n lie at the cap (w = 2p), which 12 S4 says only the cap bounds. Dev reading: capture
real (10/10 in every cell), defence cuts the damage by 80–100 % and costs nothing vs DQ honest, but it does NOT bring the
damage under 0.01 in 3 of 4 cells.

## Frozen rules (n = 20; paired by seed; evaluated on nslie, the capture attack)
- **R1 (capture is real)**, each world × attacker {0, 3}: DQ under nslie has mean honest-xent change > 0, ≥ 15/20 seeds
  worse, and attacker share W ≥ 0.50.
- **R2 (the defence neutralises; the claim of 12 §8)**, each world × attacker: defended arm under nslie, mean honest-xent
  change ≤ +0.010.
- **R2b (the defence bounds the capture)**, each world × attacker: defended mean change ≤ 0.2 × DQ's mean change under the
  same attack, and the attacker's realised w/p ≤ 2 in every round.
- **R3 (no honest cost of the defence)**, each world: mean honest xent of the defended arm − DQ ≤ +0.005 (vs DC is secondary).
- Claims: "capture is real" needs all R1 (4); "the defence bounds it at no honest cost" needs all R2b (4) and R3 (2);
  "the defence neutralises" needs all R2 (4). Each claim is reported PASS/FAIL separately; nlie, own-xent and the DC
  rows are secondary.
- Command: `PROCS=1 python code/kill/strategic_smallnet.py eval code/results/strategic/tune.jsonl 340 20
  code/results/strategic/conf340.jsonl`, then `python code/kill/analyze_strategic_sn.py code/results/strategic/conf340.jsonl
  > code/results/strategic/conf340_rules.txt`.
