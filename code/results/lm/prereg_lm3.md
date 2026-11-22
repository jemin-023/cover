# Preregistration — LM3: COVER-clip vs FedNova-clip on GPT-2 small, world X, fresh seeds 80–99 (written 2026-11-23, BEFORE any run)

**Purpose.** A confirmatory replication, with twice the sample, of the Round-1 GPT-2 claim (LM2 M1/M3: X, COVER-clip −
FedNova-clip, mean −0.116, 9/10, n = 10). It is the first run of the large-scale GPT-2 campaign.

**Frozen setup.**
- Code: `code/lm/fedlora.py` at this commit (md5 e5e4be071253ae2d732dcbc2b375e8f0), unchanged.
- Machine: d1, NVIDIA RTX A400 (4 GB), torch 2.14.1+cu130, transformers 5.20.2, peft 0.21.2.
- Precision: bf16 autocast (FEDLORA_AMP=bf16; LM2 ran fp16 on T4, so numbers are paired within this run only).
  torch.compile is on; a run is retried with FEDLORA_COMPILE=0 if compile fails (logged).
- Server (eta_s, beta): the LM2 tuned values from tuning seeds 100–101 (`--tune_tag lm2t`), X: COVER-clip (1.0, 0.5),
  FedNova-clip (0.3, 0.5). No retuning.
- Config: T = 40, lr0 = 0.2, decay 20, sketch "all" (as LM2 M1).
- Seeds 80–99, run as pairs in seed order (both arms per seed before the next seed). Wall-clock cap 12.5 h.
  The analysis uses every seed with both arms finished (n ≥ 10 required; otherwise the run is reported as incomplete).

**Decision rules** (Δ = COVER-clip − FedNova-clip, per seed, F_π = mean held-out CE of the last 4 evals):
- **L1 (primary):** mean Δ < 0, at least 70 % of paired seeds better, and a one-sided paired Wilcoxon p < .05.
- **L2:** weak-client CE (clients 3, 4), mean Δ < 0 with a one-sided Wilcoxon p < .05.
- **L3:** at most 1 blow-up (non-finite xent) among the COVER-clip runs. A blow-up counts as a loss in L1.
- Reported without a rule: worst-client CE, per-client CE, run times.

Results go to `code/results/lm/lm3_w*.jsonl` on d1, then are copied here. The analysis script is written after the
run and applies exactly these rules.
