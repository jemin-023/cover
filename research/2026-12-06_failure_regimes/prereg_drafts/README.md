# GPU probe drafts (each needs the user's go-ahead)

Status 2026-12-07: **G1 and G2 ran as dev probes** (config frozen in WORKLOG 2026-12-06 night; results in
`regimes/R7_G1_G2_gpt2_dev.md`), with a best-step baseline follow-up and checks (2026-12-07). G3 and G4 are not frozen
and not launched.

Common to all four drafts:
- **Model and harness:** GPT-2 small, T = 40, the LM9 setup.
- **Runner:** a NEW file `code/lm/fedlora_regimes.py` that imports `fedlora_dc.run_ref` and `dc_arms` unchanged and
  adds the world, burst or attack hook (frozen files untouched). Estimated 60–100 lines.
- **Acceptance check first:** with the hook switched off (f = 0, no burst, no attack), the new runner must be BITWISE
  equal to `run_ref` on one seed. This follows the pattern of `check_scale.py` and `check_inf.py`.
- **Dev probes** use LM9 seeds that are already used (X 170–172). They are exploratory, so no preregistration is
  needed, and they are labelled as dev. Pair only within one device and precision, and rerun the baseline arm on that
  same device: never pair against LM9's rows.
- **Confirmatory follow-up:** only if a dev probe shows an effect, on fresh seeds from the proposed block **500–549**
  (pending the user's seed decision), frozen before launch.
- **Cost rate:** 0.1 T4-h per run (LM9 rate).

| draft | question | runs | T4-h |
|---|---|---|---|
| G1 | where the X win ends as weak-domain data moves to strong clients | 12 | 1.2 |
| G2 | win when weak devices hold low-headroom domains (permuted) | 9 | 0.9 |
| G3 | SAFE2 under a strong-client dropout burst | 12 | 1.2 |
| G4 | one malicious weak client vs SAFE2 | 18 | 1.8 |
| **all** | | 51 | **5.1** |

Must-do before the finals: **G1 + G2 (2.1 T4-h)**. They decide what the deck says about where COVER works. G3 and G4
are toy-backed and can be stated as toy results with a caveat.
