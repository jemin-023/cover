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

---

## ADDENDUM 1 (2026-11-23, written BEFORE any non-d1 run): distribution over three machines — a declared deviation

**Why.** The d1 queue died on 2026-11-23 16:40 IST (someone pressed the d1 power key; no fault) after 12 LM5 pairs. To
finish the remaining pairs faster the user asked to use the laptop and Kaggle as well. The frozen setup above says
"d1 A400, bf16", so every run off d1 is a **deviation from this preregistration**, listed here before it starts.
Decision rules (P1, P2, N1) are unchanged. No seed is re-run or dropped.

**Assignment (disjoint; one seed pair = both arms back to back on ONE machine; a pair is never split across machines):**

| Job | Seeds | Machine | Precision | Result files |
|---|---|---|---|---|
| LM3 X | 80–99 | d1 (done, 20/20 pairs) | bf16 | `lm3_wd0.jsonl` |
| LM5 X, sketch reach | 80–99 | **d1 only** (all 20 pairs; no deviation) | bf16 | `lm5_wd0.jsonl` |
| LM4 H | 80–84 | d1 | bf16 | `lm4_wd0.jsonl` |
| LM4 H | 85–89 | laptop RTX 4050 (6 GB) | bf16 | `lm4_wL0.jsonl` |
| LM4 H | 90–99 | Kaggle 2×T4 (one worker per GPU) | **fp16**, fixed loss scale, no compile | `lm4_wk00.jsonl`, `lm4_wk10.jsonl` |
| LM4 S1 | 80–99 | laptop RTX 4050 | bf16 | `lm4_wL0.jsonl` |

**Frozen across machines (verified before launch):** `code/lm/fedlora.py` md5 e5e4be071253ae2d732dcbc2b375e8f0 (same
file everywhere), the LM2-tuned server steps `--tune_tag lm2t` (the three `lm2t_*.jsonl` files are byte-identical on
d1 and the laptop and are shipped to Kaggle in the dataset, so `pick` returns the same (eta_s, beta)),
torch 2.14.1+cu130 / transformers 5.20.2 / peft 0.21.2 on the laptop (a clone of d1's `pip freeze`),
transformers 5.20.2 / peft 0.21.2 on Kaggle (torch is Kaggle's stock build).

**What differs and how it is handled.**
- Hardware and precision differ per machine, so a paired Δ is only ever formed within one machine and precision
  (Δ per seed = COVER-clip − FedNova-clip, both arms from the same machine).
- The pooled N1 verdict uses all complete pairs from all machines (this is the registered rule on n = 20 per world).
  The report ALSO prints, for each world, the per-machine mean Δ and n, and the d1-only verdict where d1 has n ≥ 10.
  LM4-H pooled = d1 (5) + laptop (5) + Kaggle (10); LM4-S1 = laptop only (20, bf16).
- If the per-machine Δ disagree in sign, or the Kaggle fp16 pairs alone move the pooled N1 verdict, the report says so
  and the pooled verdict is flagged as machine-dependent.
- Retries: a job that fails or stalls is retried with FEDLORA_COMPILE=0 (as on d1); the log records every attempt.

## ADDENDUM 2 (2026-11-23 21:05 IST, written BEFORE seeds 90-99 of LM4-H were run anywhere): Kaggle seeds moved to the laptop

The Kaggle kernel `jeminm/iitb-lm4-h-k` (LM4-H seeds 90-99, fp16) stayed in Kaggle's queue ("QUEUED", no GPU assigned) for
about 4.5 hours after its push at 12:36 UTC, and produced no run. It is cancelled and none of its output will be used.
LM4-H seeds 90-99 are run on the **laptop (RTX 4050, bf16)** instead, queued after the laptop's seeds 85-89, with the same
launcher (`code/lm/run_queue_laptop.sh`), `--tune_tag lm2t`, and per-seed pairs on one machine.

Revised LM4-H assignment: 80-84 d1 (bf16), 85-99 laptop (bf16). LM4-S1 and LM5 are unchanged. Nothing runs in fp16 now, so
the fp16 deviation of Addendum 1 no longer applies. Decision rules (N1) and the per-machine reporting are unchanged.
