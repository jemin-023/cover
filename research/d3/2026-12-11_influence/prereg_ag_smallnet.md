# Preregistration: COVER+AG on the small net (D3 influence control, 2026-12-11)

Written and frozen (md5 in `frozen_md5.txt` and WORKLOG) **before** any confirmatory run. Method doc `COVER_AG.md`
(Lean-checked, `lean/Audit/D3Guard.lean`, 15 theorems). Code `d3_smallnet.py`, rules `rules_ag.py` (frozen with this file).

## Design
- Small net (repo harness via `research/d1/2026-12-11_stability/sc_smallnet.py`; SAFE2 here reproduces it bitwise,
  checked on seed 5000), worlds **S2** and **REV**, T = 200, lr0 0.15, server (1.0, 0.5).
- Attacker = client 4 (weakest device, avail 0.5). Attacks: none, flip, ipm (clip-aware IPM, omniscient), target
  (fixed random direction, 3 x honest norm), as defined in the `d3_smallnet.py` docstring.
- Arms: SAFE2 (deployed COVER server step) vs AG (SAFE2 + parameter-free anti-consensus guard, c = 0). No tuning of AG.
  Tolerant variants AG0.1 / AG0.3 were dev only (seeds 5000-5009; they cut the REV no-attack cost from +0.010 to
  +0.009 / +0.007 but weaken the flip effect) and are not tested here.
- **Fresh seeds 5100-5139** (40 per cell; small-net block 5000-5999 claimed for D3; not in NEXT_STEPS).
- 2 worlds x 4 attacks x 2 arms x 40 seeds = 640 runs, on d1 under tools/memguard.sh.
- Metrics per run: H_PP2 / H_plain = mean test xent of honest clients 0-3, last 4 evals; F_* = all clients;
  blow-up = non-finite or any eval xent > start + 1.0. Damage = H_PP2(attack) - H_PP2(none), same arm and seed.
  Paired dH = AG - SAFE2, same attack and seed.

## Hypotheses and thresholds (all must hold for PASS; exact code in `rules_ag.py`)
- **H1 (IPM, primary):** in each world where SAFE2's mean IPM damage >= 0.05 ("testable"), AG mean damage <= 0.5 x
  SAFE2's and paired dH < 0 in >= 75 % of seeds. At least one world must be testable.
- **H2 (sign flip):** each world: mean paired dH < 0, >= 70 % of seeds negative, AG plain blow-ups <= SAFE2's.
- **H3 (no-attack cost):** each world: mean paired dF_PP2 <= +0.015 and dH_PP2 <= +0.015; AG plain blow-ups <= SAFE2 + 1.
- **H4 (target, no-harm check):** each world mean paired dH <= +0.05. (AG is not claimed to help against an orthogonal push.)

Descriptive only: medians, fire rates (honest and attacker), plain-iterate numbers, F_*.

Prediction from dev (10 seeds, `dev1.jsonl`): H1 REV testable and passes (damage 0.447 -> 0.071), S2 not testable
(SAFE2 damage 0.021); H2 passes (-0.16 S2, -0.47 REV, but REV flip blows up 10/10 in both arms); H3 is the risk in
REV (dev dF +0.0103, dH +0.0123; the guard fires on ~47 % of honest reports, i.e. honest non-IID conflict); H4 passes
(S2 +0.035).

## Consequences
- PASS: write the GPT-2 preregistration (attack probe in the style of `prereg_drafts/G4_attack.md`, fresh GPT-2 seeds
  from 281), do not run it.
- H1 fails: AG is not an IPM defence on the small net; try the runner-up (public influence certificate) through Lean
  only (it has no training effect to test).
- Only H3 fails: report AG as an opt-in attack guard with a stated honest cost; no GPT-2 prereg.
- Disclose in any case: on REV a flipping or pushing weak client blows SAFE2 up 10/10 in dev (both arms).
