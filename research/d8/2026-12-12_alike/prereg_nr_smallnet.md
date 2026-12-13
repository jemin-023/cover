# Preregistration: COVER+NR on the small net, D8 (frozen Sun 2026-12-13 00:05, before any confirmatory row)

Harness `d8_smallnet.py` (COVER_NR.md mechanism; SAFE2 / FedAvg-n (FAN) / NR arms; lr0 0.15, decay 60, T 200, no tuning).
Analysis `rules_nr.py`. md5s in `frozen_md5.txt`.

## Dev (done, seeds 6000-6019; rows dev1.jsonl, dev2.jsonl)
- dev1 (repo make_world: the base network changes with the seed): R depends on the base net (seeds 6000 and 6005 read
  R ~0.02-0.12 in every world, including S2/W8 where COVER wins by 0.17-0.27). No threshold separates S1 from the other worlds.
- Decision from dev1: use ONE fixed pretrained base network (base seed 5999; `make_world_fixed`), the deployed situation of the
  GPT-2 runs (one pretrained GPT-2, the seed changes the data only). dev2 (seeds 6010-6019, fixed base):
  S1 R 0.020-0.047; A1 0.035-0.143; A2 0.063-0.539; S2 0.109-0.923; W8 0.167-0.966.
- SAFE2 - FAN, S1, plain: dev1 +0.0074 (3/10 wins), dev2 +0.0022: the small net has only a small alike-world cost
  (DEV_COST = mean 0.0048). PP2: dev1 -0.0075, dev2 -0.0152 (no cost). COVER wins in every non-IID world (A1 -0.040 / -0.062).
- kappa_s = **0.04** = geometric midpoint of S1 max (0.047) and A1 min (0.035) of dev2, rounded. (kappa is model-specific:
  GPT-2 uses 1.0, COVER_NR.md s4.)

## Confirmatory (fresh seeds 6100-6139, n = 40, base seed 5999, D8_KAPPA=0.04)
Worlds S1 (alike, IID), A1 (all clients shift 0.15), S2 (repo default), W8 (weak-unique 0.8). Arms SAFE2, FAN, NR.
Command: `D8_KAPPA=0.04 PROCS=8 python d8_smallnet.py run 6100 40 conf_nr.jsonl S1,A1,S2,W8 SAFE2,FAN,NR`.

## Rules (plain F = mean pi-uniform test xent of the last 4 evals; a blown-up run counts F = 10)
- **H1** (S1): mean(F_NR - F_FAN) <= 0.5 x DEV_COST = +0.0024 AND the 95% t-interval upper end < DEV_COST = +0.0048.
  Context line (no pass/fail): SAFE2 - FAN on the same seeds; if its mean is <= 0 there was no cost to remove and H1 is
  uninformative (reported as such).
- **H2-A1, H2-S2, H2-W8** (retained advantage): mean(F_NR - F_SAFE2) <= +0.01 AND 95% t-interval upper end < +0.02.
- Verdict ALL PASS iff H1 and the three H2 pass. Secondary: PP2 deployment of every pair. A failed rule is reported.
- Expected weak point, stated before running: A1 (dev2 A1 min R 0.035 < kappa): a closed A1 seed loses COVER's gain.
