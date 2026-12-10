# Preregistration: COVER+AG attack probe on GPT-2 (D3 influence control, d1 queue, 2026-12-11) — EXPLORATORY

Written and frozen (md5s in `frozen_md5_gpt2.txt` and WORKLOG) **before** any run of this probe. Method doc `COVER_AG.md`
(AG1-AG7 Lean-checked, `lean/Audit/D3Guard.lean`). COVER+AG = SAFE2 plus a parameter-free anti-consensus guard after the clip.

**Status: exploratory probe (n = 4 fresh seeds).** It can show whether the small-net picture carries to GPT-2 and what the
honest cost is; it cannot confirm a claim. The small-net prereg (`prereg_ag_smallnet.md`) was NOT ALL PASS (H1 REV IPM
damage ratio 0.566 vs <= 0.5; H2-H4 pass), so by its own consequences no confirmatory GPT-2 prereg is written; this probe was
ordered by the user's brief (option (b) in the NEXT_STEPS D3 seed note). Results go on slides only as "exploratory".

## Design
- Code: `code/lm/fedlora_attack.py` (new, md5 below) on the unchanged reference path (`fedlora.py` e5e4be07,
  `fedlora_dc.py` 58f75c32, `dc_arms.py` 047ac69c); d1 RTX A400, bf16, T = 40, lr0 0.2, decay 20, world X.
- Attacker = client 4 (weakest device). It trains honestly, then replaces its report before the clip (as `d3_smallnet.py`):
  `X~flip` sign flip (-y); `X~ipm` clip-aware IPM, -(0.95 x 2 x median honest norm / |m|) x m per layer, m = mean of the
  honest reporters' reports (omniscient attacker); `X` no attack.
- Arms (no tuning): SAFE2 = `COVER-rtr2-r0-clip` (1.0, 0.5) vs AG = `COVER-rtr2-r0-clip~ag` (1.0, 0.5): guard on the
  clipped reports of all layers concatenated, uniform pi, leave-self-out consensus r_k, as in COVER_AG.md section 2.
- **Deviation from the small net (stated before running):** the guard is off in round 0, because SAFE2's `-r0` trust-region
  reference is the minimum clipped report norm of round 0, read inside `dc_arms.server_round` after the clip; a guard
  that zeroes an IPM report there would set the trust radius to 0 for the whole run. Rounds 1-39 are guarded.
- **Fresh GPT-2 seeds 281-284** (block 281-300 claimed for D3 GPT-2 work in NEXT_STEPS; 285-300 unused).
  3 scenarios x 2 arms x 4 seeds = 24 runs, seed-major; the queue runs it after LM12-E and the PW block A.
- Cost on d1: about 600 s per run, about 4 h.

## Metrics (analysis `code/lm/analyze_ag_gpt2.py`, frozen with this file)
H = mean test CE of honest clients 0-3, F = all clients, last 4 marks, PP2 unless stated. Damage = H(attack) - H(X), same
arm and seed. Paired dH = AG - SAFE2, same scenario and seed. D1 = an eval mark above the untrained CE (plain).

## Expectations (mirroring the small-net rules; reported as MET / NOT MET, no PASS claim at n = 4)
- **E1 (IPM):** if SAFE2's mean IPM damage >= 0.05 (testable), AG's mean damage <= 0.5 x SAFE2's and AG better in >= 3/4 seeds.
- **E2 (flip):** mean paired dH < 0, AG better in >= 3/4 seeds, AG plain D1 <= SAFE2's.
- **E3 (no-attack cost):** X mean paired dF_PP2 <= +0.015 and dH_PP2 <= +0.015.
Descriptive: guard fire rates (honest and attacker), plain numbers, per-scenario H and F.

## Consequences
- All met: write a confirmatory GPT-2 prereg (fresh seeds from 285) for the user to decide on; until then AG is an opt-in
  guard with an exploratory GPT-2 result.
- E3 not met: AG's honest cost on GPT-2 is too high for default use; keep as opt-in only, disclose the cost.
- E1/E2 not met: AG is not an attack defence at GPT-2 scale; keep the Lean properties (AG1-AG7) as the only claim.

## Timing (from the d1 smoke test before freezing)
d1 smoke (T = 5, seed 100, 2026-12-11 03:30-03:45 IST): about 9 s per round, 12.7 s per full eval, X run 96 s, CH run 60 s (incl. setup). Extrapolated to T = 40: X about 680 s, X~CH about 450 s per run (fewer reporters), so about 38 min per PW seed (4 runs). Queue order and cumulative wall time: LM12-E 6 runs about 1 h; PW block A (604-623) about 12.5 h (done about 13.5 h after launch); AG probe about 1 h per seed, 4 h (about 17.5 h); PW block B (624-649) about 16.5 h (about 34 h). Block A kept at 20 seeds (per-run time is about 20-30 % above LM9's 520 s, not 'much worse'). If the user stops the queue after about 8 h, block A will be incomplete (about 7 seeds) and exploratory only.
