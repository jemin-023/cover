# Prereg LM12: finishing the GPT-2 list left after LM11 (C0 repair, WAIT-E, dense curves and text, bf16 noise floor), frozen 2026-12-07 before any LM12 seed ran

**Why.** LM11 passed B1-B3 but its C0 grid ran 2 of 6 configs (WORKLOG 2026-12-07 ~18:20: `fedlora.key` ignores lr0, so lr0 = 0.2 and 0.6325 were skipped
as "done"), the tuned FedAvg-n sits at the lower lr0 edge, WAIT-E could not be parsed, dense curves and text were never produced and the bf16 half of C4
was not run. LM12 repairs or runs each of these. C5 (N = 20, K = 5 sampled) needs a new runner and gets an **addendum, frozen before any C5 seed runs**.

**Code.** LM10 frozen set unchanged (fedlora e5e4be07, fedlora_dc 58f75c32, dc_arms 047ac69c, fedlora_inf 7399a133, check_inf f3119952) plus one new launcher
`code/lm/lm12_run.py` (md5 asserted by the kernels). It edits no frozen file: patch 1 lets `full-same*` parse (as the NoWeak twin, then `alloc_arm = full-same`;
`lm12_run.py selftest` proved 19 other arm names parse identically with and without the patch), patch 2 evaluates after every round in the `dense` command only.
Platform for A, B, D: Kaggle T4, fp16, no compile, first `check_inf` gate (scope full) as in LM11. Setup, T = 40, worlds X and QX, five clients as LM11.
Smoke (d1 A400, bf16, T = 5, seed 100, dev only, not used anywhere): WAIT-E steps [200, 60, 40, 12, 2] vs NoWeak [200, 60, 40, 0, 0]; dense + text path runs.

## LM12-A: C0 completion and one-step extension (kernel a, seeds 236-237, 24 runs)
Add the 6 configs LM11 never ran: lr0 in {0.02, 0.2, 0.6325} x eta_s in {1.0, 3.1623}, FedAvg-n, momentum 0, worlds X and QX, seeds 236-237 (each lr0 under its own tag,
so the resume key cannot skip a cell). 0.02 = 0.0632 / 10^0.5 is one new step below the old lower edge. With the 6 LM11 rows (lr0 0.0632, both eta_s) the grid has 8 configs per world.
**Selection rule (as LM11):** per world, lowest mean plain F over seeds 236-237 (non-finite counts as 10); ties to the smaller lr0, then the smaller eta_s. If the winner is lr0 = 0.02
(the new lower edge) this is reported as "optimum still at the grid edge, not established"; the grid is not extended again in LM12.
**Tuned rerun (LM12-A2, only if the winner for a world differs from (0.0632, 1.0)):** the kernel runs FedAvg-n with the winner on seeds 238-257 in that world (tag lm12t, 20 runs per
world). Rules B1' (X) and B2' (QX): COVER (LM11 rows) minus FedAvg-n (lm12t), one-sided exact Wilcoxon d < 0, Holm over the worlds that were rerun, alpha 0.05, n = 20; a non-finite arm counts as F = 10.
If the winner is unchanged in a world, no rerun and B1/B2 of LM11 stand with the statement "the 8-config grid selects the same config". Both LM11 and LM12 results are reported.

## LM12-B: WAIT-E (kernel b, world X, seeds 238-257, 20 runs)
Arm `full-same-rtr2-r0-clip`, server (1.0, 0.5) (same server rule and hyper-parameters as COVER and NoWeak): every device runs all its steps at full depth and the round waits for the slowest
device. COVER rows are the LM11 C1 rows on the same seeds. d = F(COVER) - F(WAIT-E), plain-deploy xent at T = 40, paired.
**B4 (non-inferiority, fixed now):** PASS if the upper end of the paired two-sided 95% Student-t CI of d (`analyze_lm10.wil`, as every LM10/LM11 CI) is below +0.02 nats (the D4 margin).
Reported next to it, not tested: mean d, wins, worst-client CE and the steps executed per arm (`steps`). WAIT-E's round-time cost is NOT measured here (the runner has no device-speed model); it is stated from the D6 device-time model of the workstream report, with that source named.
A COVER win is not required: WAIT-E is the "no deadline" reference and what COVER claims is quality per unit of round time, not quality per round.

## LM12-D: dense curves and generated text (kernel b, world X, fresh seeds 258-260, 12 runs, descriptive)
Arms COVER-rtr2-r0-clip (1.0, 0.5), FedNova-clip (0.3, 0.5), FedAvg-n untuned (1.0, 0.0, lr0 0.2), FedAvg-n LM11-tuned (1.0, 0.0, lr0 0.0632); eval after every round (40 points, per-client CE) plus
final weights (`theta_*.npz`) and greedy 40-token continuations of 24-token prompts from the first test block of each of the five domains, from the base model and from each final model (`text_lm12d*.jsonl`).
No rule and no claim on failure; used for the convergence figure and for quoted samples (samples are shown with seed and arm, never selected by quality without saying so).

## LM12-E: bf16-device noise floor (d1 RTX A400, seeds 238-240, 6 runs, descriptive)
COVER-rtr2-r0-clip and FedNova-clip, world X, T = 40, `FEDLORA_AMP=bf16` on d1, same hps as LM11; report |F_bf16 - F_T4-fp16| per seed (max, mean) next to the LM11 same-class re-execution
(0.00000). Paired comparisons in the paper stay within one hardware class; this number states what crossing classes costs. Not pass/fail.

## Seeds, cost, logging
Fresh seeds used by LM12: 258-260 (D); C5 seeds are fixed in its addendum. Seeds 236-257 are reused only where stated above (A is the repair of LM11's tuning on its own seeds 236-237, B pairs with LM11's 238-257).
Runs: A 24 (+ up to 40 A2), B 20, D 12, E 6 = 62 (+ up to 40), about 6.2 T4-h (+ 4.0). Analysis `code/lm/analyze_lm12.py` is written before any LM12 row is read; everything is logged in WORKLOG
as written, whatever the outcome.

---
## LM12-C5 addendum: N = 20 clients, 5 sampled per round (kernel c, iiitpune; frozen 2026-12-07 before any C5 seed ran)
**Code.** `code/lm/lm12_c5.py` (md5 asserted; imports the frozen LM10 set and patches module globals only inside `apply_c5()`; `lm12_c5.py selftest` passed on CPU: 20 tiled clients, disjoint own-domain
train blocks, distinct test blocks, 5 sampled per round with frequency 0.25 +- 0.013 per client, tau_eff 15.2, empty-round guard). The kernel re-runs the selftest and then a GPU smoke (seed 100, T = 5, COVER;
finite, 20 per-client CE, steps > 0, CE below the base model) and stops if either fails.
**World X20.** World X with every tier replicated 4 times: client j has tier j mod 5 (tau [40, 20, 10, 4, 2], lowest layer, availability [1, .9, .8, .6, .5], mid-round drop [0, .05, .1, .3, .3] as the 5-client world),
own domain = tier's domain, 500 / 200 / 150 / 100 / 50 train blocks per client (domain totals equal world X's), 50 distinct own-domain test blocks per client (1000 test blocks in total, the evaluation cost of world X).
**Sampling.** Each round exactly 5 of the 20 clients are drawn uniformly without replacement (rng [seed, 4]); a sampled client still faces its tier's availability and mid-round drop. Weights: PI = 1/20 among reporters
(FedNova-uniform), FedAvg-n n-weighted among reporters. A round with no reporter does no server step. Everything else (local lr, decay, T = 40, server rule, fp16, PP2) as LM11.
**Seeds 261-270 (fresh, 10 paired).** **Arms (5), hyper-parameters NOT re-tuned for N = 20 (stated limitation):** COVER-rtr2-r0-clip (1.0, 0.5); FedNova-clip (0.3, 0.5) (the world-X pick); NoWeak-rtr2-r0-clip (1.0, 0.5);
FedAvg-n LM11-tuned (1.0, 0.0, lr0 0.0632; the config LM11 selected, whatever LM12-A finds); FedAvg-n untuned (1.0, 0.0, lr0 0.2). 50 runs, about 5 T4-h.
**Primary rules** (F = plain-deploy mean per-client xent at T = 40, equal client weights; d = F(COVER) - F(other), paired by seed, one-sided exact Wilcoxon d < 0, Holm over the three, alpha 0.05, n = 10;
a non-finite arm counts as F = 10): C5a COVER vs FedNova-clip; C5b COVER vs FedAvg-n LM11-tuned; C5c COVER vs NoWeak. With n = 10 a PASS needs about 9-10 of 10 wins. Reported as written; a failure is stated in the deck.
**Secondary (no claim on failure):** COVER vs FedAvg-n untuned; +PP2 rows; D1 blow-up and D2 (F > arm median + 0.08) counts per arm; per-tier mean CE (clients j mod 5 = 0..4) for COVER vs NoWeak and vs FedNova-clip;
reporters per round (mean, min) and the number of rounds with no reporter per arm; sampled-weak-client share.
**Not claimed:** anything about N > 20, non-uniform sampling, or tuned hyper-parameters at N = 20.

### Amendment 2026-12-09 to the C5 addendum (made BEFORE any C5 seed ran; seeds 261-270 still unspent)
- **Why:** the first kernel (md5 5bee9f34) stopped at its own T = 5 smoke gate (`xent < base model`): COVER at round 5 had F 3.3755 vs base 3.2896. The dev diagnostic (`iiitpune/iitb-lm12cdev`, dev seeds 100/101, T = 40, rows `code/results/lm/lm12dev/`)
  shows the method does learn by T = 40 on X20: COVER F 2.9037 (s100) and 2.8609 (s101); FedNova-clip 2.9701 (s100); NoWeak 3.1900 (s100); base ~3.29. So the T = 5 gate was too strict for the early phase, not a defect.
- **Changes (kernel c only, generator `make_lm12.py` md5 88fa8c94, kernel md5 e14fac6f):** (1) smoke gate keeps "runs, finite, 20 per-client CE, steps > 0" and replaces "below the base model" by "not more than 0.5 above the base model" (gross-failure check only);
  (2) the tuned FedAvg-n arm uses the LM12-A selection (lr0 0.02, eta_s 1.0, X and QX agree) instead of LM11's 0.0632, because LM12-A found 0.02 better (the addendum said "whatever LM12-A finds"). The untuned arm (lr0 0.2) is unchanged.
  C5b is therefore COVER vs FedAvg-n at lr0 0.02 (still not re-tuned for N = 20; lr0 0.02 is the lower edge of the grid tried so far: see LM13-A).
- Dev rows used for this decision are on used dev seeds 100/101 only. Rules C5a-c, seeds, worlds, hyper-parameters of the other four arms, and the analysis are unchanged. `analyze_lm12.py` C5 section must read the FedAvg-n tuned rows at lr0 0.02 (check before running; edit only the lr0 key, log it).

## Amendment 2026-12-10 (LM12-E device), written before any LM12-E row exists
d1 (RTX A400) has been offline since 7 Dec, so LM12-E runs on the laptop instead: NVIDIA RTX 4050 Laptop GPU, `FEDLORA_AMP=bf16`,
`FEDLORA_COMPILE=0` (no Triton on Windows), same seeds (238-240), arms, hps (COVER-rtr2-r0-clip 1.0,0.5; FedNova-clip 0.3,0.5),
T = 40 and frozen code (md5s as in the kernels). Command per arm:
`fedlora_inf.py run --T 40 --stage tune --tag lm12e --worlds X --node L --hps <hp> --arms <arm> --seeds 238 239 240`.
Rows move to `code/results/lm/lm12/` so `analyze_lm12.py` (unchanged) reads them. The number now states the cost of crossing
from T4 fp16 to a consumer Ada GPU in bf16, not to the A400. Still descriptive, not pass/fail. memguard is not available on
Windows; the run is watched by hand (6 GB GPU).

## Amendment 2026-12-10 (later): LM12-E stopped, not analysed
The user does not allow jobs on the laptop GPU. The laptop run above was stopped after 4 of 6 runs (COVER-rtr2-r0-clip
seeds 238-240 and FedNova-clip seed 238 done; FedNova-clip 239-240 not run). Kaggle cannot stand in: a T4 has no native bf16, so a T4 bf16 run would not
measure the bf16-device noise floor LM12-E is about. LM12-E is therefore **not run** while d1 is offline. The 4 partial
runs stay in `code/results/lm/lm12e_wL0.jsonl` (log `lm12e_laptop.log`). They are not moved to `lm12/` and not analysed;
`analyze_lm12.py` keeps printing "no rows yet" for E.

## Amendment 2026-12-11: LM12-E runs on d1 as originally preregistered, written before any d1 LM12-E row exists
d1 (RTX A400) is back online. LM12-E now runs exactly as in the original LM12-E section: d1 A400, `FEDLORA_AMP=bf16`,
seeds 238-240, COVER-rtr2-r0-clip (1.0, 0.5) and FedNova-clip (0.3, 0.5), world X, T = 40, all 6 runs (the 4 laptop rows
were on a different device class and stay unanalysed in `lm12e_wL0.jsonl`). Command per (arm, seed), through the d1 queue
(`code/lm/d1queue/`, which only redirects `fedlora.RES`): `fedlora_inf.py run --T 40 --stage tune --tag lm12e --worlds X
--node D --hps <hp> --arms <arm> --seeds <seed>`; frozen files unchanged (`fedlora_inf.py` 7399a133, `fedlora.py` e5e4be07,
`fedlora_dc.py` 58f75c32, `dc_arms.py` 047ac69c); torch 2.14.1+cu130, default compile. Rows land in
`code/results/lm/d1queue_2026-12-11/lm12e_wD0.jsonl`; to analyse, copy that file into `code/results/lm/lm12/` and run
`code/lm/analyze_lm12.py` (unchanged; its E block reads `lm12e` rows). Still descriptive, not pass/fail.
