# Prereg SCALE2: COVER on a second model (TinyLlama-1.1B), frozen 2026-11-30 before any seed ran

**Question.** Does the robust-trust-region COVER arm (COVER-rtr2-r0-clip, the LM9 arm) keep its advantage on a model other
than GPT-2? The exploratory scale check (`pandeyysurabhi/iitb-lm-scale`, dev seeds 100/101; WORKLOG 2026-11-30) gave
F_pi: rtr2-r0 2.099 / 2.112, FedNova-clip 2.156 / 2.170, FedAvg-n 2.175 / 2.234, base 2.354; COVER-clip diverged.

**Setup (fixed).** Kernel `code/lm/kaggle_scale2/kernel.py` (account pandeyysurabhi, 2x T4). `fedlora_scale.py` md5 fb73d2d2,
fedlora.py e5e4be07, fedlora_dc.py 58f75c32, dc_arms.py 047ac69c. TinyLlama-1.1B-Chat-v1.0, PEFT LoRA r=8 on q,k,v,o,
FFA-LoRA, world X, fp32 (`--no_amp`), lr0 0.002 (from the dev pilot), T = 30, server steps = GPT-2's X picks (untuned here):
COVER-rtr2-r0-clip (1.0, 0.5), FedNova-clip (0.3, 0.5), FedAvg-n (1.0, 0.0). **Fresh seeds 210-215** (never used).

**Metric.** F = plain-deploy `xent` (pi-weighted test CE) at T. Paired by seed.

**Primary rules** (one-sided exact Wilcoxon signed-rank, Holm over the two comparisons, alpha 0.05):
- S-A: d = F(rtr2-r0) - F(FedAvg-n) < 0.
- S-B: d = F(rtr2-r0) - F(FedNova-clip) < 0.
With n = 6 the smallest exact p is 1/64 = 0.016, so a PASS needs 6/6 wins for S-A (after Holm, both need 6/6 at p 0.031).
- S-C (stability): every rtr2-r0 run finishes finite with F below its base F.
**Secondary:** worst-client CE, the number of clients below base, the PP2 deploy rows. Incomplete seeds (time limit) are
dropped pairwise and reported; no reruns on new seeds. One model, one world, untuned server step: no claim beyond that.

**Execution note 2026-11-30 ~22:40:** the first push was deleted while still QUEUED (never ran; account quota ~4 h). Re-push unchanged after the quota reset.
Re-pushed unchanged ~22:55 IST 30 Nov on a third account (`alibabawan/iitb-lm-scale2`, kernel dir `code/lm/kaggle_scale2_a3`, same kernel.py; dataset with the same four .py md5s + TinyLlama data).
