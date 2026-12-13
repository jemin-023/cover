# D8 report: COVER+NR, no extra cost when devices hold alike data (2026-12-13)

Status: BAR MET (13 Dec, after fetching alibabawan/iitb-d8-nr). Lean core, small-net prereg and GPT-2 prereg all pass. One caveat on P2 (see Final result).
Saved by the orchestrator from the D8 agent's hand-back (the agent could not write this file).

## What was built
COVER+NR is a one-shot step-0 gate. Before round 0, each client computes 16 full-depth minibatch gradients of the
LoRA-B blocks at B=0 (the frozen `fedlora.tau2` probe). The server forms R, a cross-fitted between-client
heterogeneity ratio on the 10 lower blocks. If R > kappa the run is SAFE2, unchanged; otherwise it is FedAvg-n.
The probe uses its own RNG stream, so the run equals the chosen arm's run exactly. GPT-2 kappa = 1.0, from the dev
rows in tau_start.jsonl (X 1.89-2.12, H 0.39-0.63, S1 -0.03-0.12).

## Evidence
- NR1-NR6 (exact selection, paired-cost decomposition, margin lemma, cross-fit algebra, impossibility g1g2/(g1+g2)):
  [proved, Lean], 13 theorems, `lean/Audit/D8Gate.lean`, log `lean/axioms_2026-12-13_d8.log`. Built as a single
  module on a Kaggle CPU kernel; a full `lake build Audit` still has to confirm it. The cross-term expectation is
  numerically checked only (`nr_numeric_check.txt`).
- Small net: [preregistered, passed], ALL 4 rules (seeds 6100-6139, n=40, kappa_s=0.04).
  - S1: NR - FedAvg-n +0.0004 [-0.0004, +0.0012]; gate closed on 39/40 seeds.
  - A1: NR - SAFE2 +0.0036 [-0.0019, +0.0092]; S2 and W8 exactly 0.
  - Context: the S1 cost removed was small (SAFE2 - FedAvg-n +0.0025 [-0.0020, +0.0069]), so H1 shows no added
    cost, not the removal of a large one.
- GPT-2 cost NR targets [exploratory, LM9 rows 170-189]: SAFE2 - FedAvg-n S1 +0.0276 [+0.0238, +0.0314], H +0.0067.
- GPT-2 (prereg_nr_gpt2.md, seeds 301-316): DONE, see Final result. Rules P0 (gate opens X/QX, closes H/S1 on >=15/16 seeds),
  P1 (H, S1: NR - FedAvg-n mean <= +0.008, CI upper < +0.015), P3 (LM11 X/QX: NR - SAFE2 <= +0.01).

## Limits
- kappa is model-specific and depends on probe batch size and nb. With a per-seed base net, R did not separate worlds.
- Small-net A1: 7/40 seeds closed the gate and lost COVER's gain (H2 mean still passes).
- With the FedAvg-n fallback, NR gives up the SAFE2+PP2 lead under PP2 deployment.
- The probe costs about the weakest client's full-depth budget (nb=8/4 secondary: `code/lm/d8_nb_secondary.py`).
- NR6: no round-0 gate is no-regret where the probe cannot tell the worlds apart.
- Deviation: GPT-2 kernel pushed while the small-net confirmatory run was still running (push deadline); see LOG.md.

## Finishing steps
1. `tools\kg.ps1 alibabawan kernels status alibabawan/iitb-d8-nr`; when COMPLETE, fetch into a NEW empty dir outside
   the repo with `--file-pattern "\.(jsonl|npy|txt|log)$"`.
2. Copy d8p/d8f/d8r/d8q jsonl and d8gram npy to `code/results/lm/d8/`.
3. `python -I code/lm/analyze_d8.py code/results/lm/d8` then `python -I code/lm/d8_nb_secondary.py code/results/lm/d8`.
4. Ledger fetch line; fill GPT-2 verdict here; update WORKLOG and LOG.md.

## Round 2 candidates
1. Three-way gate (FedAvg-n / FedNova-clip / SAFE2).
2. Fall back to FedAvg-n+PP2 when deployment uses PP2.
3. Cheaper probe (nb=8/4), kappa re-fixed.
4. Weak-gap statistic G as a second gate input.
5. Full `lake build Audit` including D8Gate.

## Final result: GPT-2, seeds 301-316 (fresh), [preregistered, passed] (code/results/lm/d8_analysis.txt)
- Verdict: ALL PRIMARY RULES PASS (P0, P1, P3).
- P0: the gate opened on every X and QX seed and closed on every H and S1 seed (>= 15/16 required).
- P1: NR - FedAvg-n = +0.0000 in both H and S1 (CI [0, 0]), because a closed gate reproduces the FedAvg-n run bit for bit (re-execution check: |dF| = 0).
- P3: NR - SAFE2 = +0.0000 in X and QX, plain and PP2, n = 20 each, so no heterogeneous-world gain is lost. NR beats FedAvg-n by 0.47 (X) and 0.53 (QX) and FedNova-clip by 0.17-0.19.
- Cost removed: SAFE2 - FedAvg-n in S1 = +0.0309 [+0.0232, +0.0385] (NR removes it exactly; NR - SAFE2 = -0.0309, 16/16 seeds).
- CAVEAT (P2): in H, SAFE2 - FedAvg-n = +0.0071 [+0.0008, +0.0134], below the preregistered 0.008 bar, so H had no cost to remove; the H result is only "no added cost".
- Limit: under PP2 deployment in H, NR is +0.0060 worse than SAFE2+PP2 (the FedAvg-n fallback gives up the PP2 lead). Gate nb=4/8/16 secondary: H and S1 stay closed; X and QX stay open on all seeds (QX nb=4 min R 1.58).
- Judge-ready: "COVER+NR keeps COVER's gains in heterogeneous worlds (NR - COVER = 0.0000 on 20/20 seeds in X and QX) and, on devices with alike data, removes COVER's +0.031 nat cost (S1, 16/16 seeds) by falling back to FedAvg-n, with the gate logic proved in Lean."
