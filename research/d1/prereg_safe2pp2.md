# Preregistration SAFE2+PP2 stability (D1 recommendation (b)). FROZEN 2026-12-04 (md5 in WORKLOG)

Claim to test (from D1's post-hoc LM9 reading, `research/d1/lm9_stability.txt`, which motivated it and is not evidence
here): **SAFE2 (arm COVER-rtr2-r0-clip) deployed with PP2 has no blow-ups and no degraded runs in worlds X, H and L.**

Runs: arm COVER-rtr2-r0-clip only (each run yields a plain row and a +PP2 row, `code/lm/fedlora_dc.py`), worlds X, H, L,
**fresh seeds 216-235** (n = 20 per world, 60 runs), T 40, frozen code as LM9 (fedlora.py e5e4be07…, fedlora_dc.py
58f75c32…, dc_arms.py 047ac69c…). Hyperparameters as LM9: X and H `--stage eval --tune_tag lm2t --hp_arm COVER-clip`;
L `--stage tune --hps 1.0,0.5`. Platform d1 RTX A400 bf16, tag `safe2`, node d.

Definitions (as `research/d1/lm9_stability.py` / analyze_lm9):
- blow-up (D1 flag), on the plain row: non-finite F, or any eval mark whose client-mean CE exceeds the untrained loss;
- degraded (D2), on the +PP2 row: F_PP2 > (median F_PP2 of that world over the 20 seeds) + 0.08.

**Pass rule:** in each of X, H, L: 0 blow-ups among the 20 plain rows AND 0 degraded among the 20 PP2 rows. Report also
the tail (max − median), IQR and worst-client mean per world. Missing runs count as failures unless rerun with the same
seed (environmental failures only).
