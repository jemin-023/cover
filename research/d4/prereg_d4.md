# D4 preregistration — COVER-clip-r4 (nested-rank weak reports) on GPT-2 small. FROZEN 2026-12-04 (md5 in WORKLOG)

Supersedes `prereg_d4_draft.md`. Written after 4 dev smoke rows (seed 400) had been seen; no confirmatory seed touched.

**Arms.** COVER-clip-r4: the 4- and 2-step devices run COVER's full-depth steps but train and upload only the first 4 of
the 8 LoRA-B columns per block; the server averages each column over its reporters (`research/d4/fedlora_d4.py`).
Comparator COVER-clip = `fedlora_d4.run(arm="COVER-clip-r8")`, bit-identical to fedlora.run COVER-clip on the CPU mock
(`test_fedlora_d4.out`). Fixed: (eta_s, beta) = (1.0, 0.5) in every world (LM2's tuned COVER-clip value), T 40, lr0 0.2,
decay 20, eval_every 5. Platform: d1 RTX A400, bf16, torch.compile on; both arms of a pair on the same machine.

**Certain by construction:** weak upload per report −50 % (1.475 → 0.737 MB), compute −0.5 % (Lean `Audit.D4.up_ratios`,
`cost_rank_small`). The test is whether this costs accuracy.

## Stage 1 — dev smoke (seeds 400-402; no claim)
X, S1 × {r8, r4, r2} × 3 seeds = 18 runs. **Gate to stage 2** (all must hold; `analyze_d4.py gate`):
(a) mean X F_pi of COVER-clip over the dev seeds in [2.78, 2.95] (LM2 X COVER-clip seeds 70-79: 2.80-2.87, one blow-up 3.19);
(b) no non-finite run of COVER-clip-r4; (c) mean X weak-CE(r4 − r8) ≤ +0.05.
If the gate fails, stage 2 is not run and the numbers are reported.

## Stage 2 — confirmatory (fresh seeds 410-429, n = 20 paired)
Worlds X, H, S1 × {COVER-clip-r8, COVER-clip-r4} = 120 runs. Metrics: F_pi (`xent`), weak-client CE (`weak`, clients 3-4).
- **P1 (non-inferiority, X weak):** paired weak(r4 − r8): one-sided 95 % bootstrap upper bound (10 000 resamples, rng 0)
  < +0.05 nats.
- **P2 (no overall harm):** paired F_pi(r4 − r8) upper bound < +0.02 in each of X, H, S1.
- **P3 (exploratory, no pass role):** S1 F_pi(r4 − r8) mean < 0.
A non-finite r4 run fails P2 for its world; a pair with a non-finite r8 run is dropped and reported.
**PASS = P1 and P2.** Report n, mean, median, wins, bootstrap bound for every comparison, whatever the outcome.
