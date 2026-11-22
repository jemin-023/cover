# Preregistration — LM5 (X, reach sketch) and LM4 (H, S1): GPT-2 small, seeds 80–99 (written 2026-11-23, BEFORE any run)

Same frozen setup as `prereg_lm3.md`: `code/lm/fedlora.py` md5 e5e4be071253ae2d732dcbc2b375e8f0, d1 A400, bf16,
LM2-tuned server steps (`--tune_tag lm2t`), T = 40, paired seeds in seed order. They run after LM3 in the d1 queue
(`code/lm/run_queue.sh`), in this order: LM5, LM4-H, LM4-S1. There is no time cap; the analysis uses every complete
pair (n ≥ 10 required, otherwise reported as incomplete).

## LM5 — replication of LM2 M7 (reach sketch), world X
COVER-clip vs FedNova-clip, both with `--sketch reach`: weak clients contribute only their top 2 layers to the FFA
sketch.
- **P1:** mean Δ < 0, ≥ 70 % of pairs better, one-sided Wilcoxon p < .05 (Δ = COVER-clip − FedNova-clip, F_π).
- **P2:** at most 1 COVER-clip blow-up.

## LM4 — no-regret test in H (ρ = .5) and S1 (IID), sketch "all"
COVER-clip vs FedNova-clip. LM2 M4 failed here (+0.024/+0.025, 0/10).
- **N1 (per world):** mean Δ ≤ +0.005 (the LM2 bar). Report the mean, the 95 % bootstrap CI and the two-sided
  Wilcoxon p.
- If N1 fails, the paper reports COVER-clip's regret in H/S1 with this CI. No new claim is made from LM4.
