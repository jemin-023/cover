# Literature sweep brief (shared by all sweep agents, 2026-10-22)

## Problem
Federated LoRA fine-tuning across weak, scattered devices (Theme 1 / Problem 1):
- R2: low-power devices (few local steps, can only backprop through the top layers, noisy updates) must
  *meaningfully* contribute;
- R3: training stays stable when devices drop out mid-run (short outages, crashes mid-round, permanent
  departure);
- R4: one data-rich device can't *quietly* dominate (dominance enters through unconfigured channels: data
  share p_k, local steps τ_k, availability q_k, update norm; FedAvg's effective weight ∝ p_k·τ_k·ρ_k).
Stack: HF PEFT (LoRA) + Flower. We only run numpy toys / small MLPs.

## What we already have (CHORUS; don't re-find these)
Empirical-Bayes / random-effects (DerSimonian–Laird τ²) aggregation of work-normalised client updates on an
exactly linear adapter, with a staleness-aware per-client memory (Kalman-like). Proved: influence ceiling
ω_k ≤ π_k + Λ₋ₖ/(1+τ²W₋ₖ), contribution floor, BLUP form, EB weights = Donahue–Kleinberg fine-grained
weights, dropout perturbation bound.

**Empirically it has no edge** over a tuned **FedNova (uniform π) + server heavy-ball momentum** baseline in
steady state; any Adam (local or server) erases its edge (Adam removes the update magnitudes the estimator
reads). So we need a *new* idea.

Already in our notes (01_research/A–G, references.bib): FedIT, FFA-LoRA, FLoRA, FedEx-LoRA, LoRA-FAIR,
FedSA-LoRA, RoLoRA, Fed-SB, HetLoRA, FlexLoRA, HeteroFL, FjORD, FedRolex, FedRA, Fed-pilot, MeZO, FedKSeed,
FwdLLM, Spry, ZorBA, FedAvg, FedProx, SCAFFOLD, FedNova, MIFA, FedVARP, FedAU, FedBuff, FedOpt/FedAdam,
FedExP, FedEve, q-FFL, AFL, TERM, FedMGDA+, PropFair, Zhao et al. COLT'23, Donahue–Kleinberg
(model-sharing games), median/trimmed mean/Krum/RFA/centered clipping, FedPA, FedHB, FIVA, DWFed.

## The bar for a "breakthrough"
1. A new non-trivial theorem (lower bound / impossibility with matching algorithm, Pareto frontier, or a
   guarantee no existing method has) that the strong baseline provably fails.
2. Verified novelty against arXiv, OpenReview, NeurIPS/ICML/ICLR/AISTATS/COLT/UAI/TMLR/JMLR 2019–2026.
3. Implementable as a client+server protocol (PEFT B-blocks + Flower strategy) with stated overhead.
4. A win on 10 paired seeds on our small net.

## Your output
Write your findings to the file named in your task (inside `01_research/sweep/`), in this format:

```
# <topic> — sweep log (date)
## Queries run
- <query> → <engine/site> → <n useful hits>
## Closest prior work
| paper (authors, venue year, arXiv id/URL) | what it proves / does (1–2 lines, precise) | relevance to us |
## What is NOT done (gaps), with confidence (high/med/low)
## Candidate ideas (1–3), each: core claim · why FedNova+momentum fails it · closest prior work · novelty risk (low/med/high) · cost to test on a toy
```
Be precise about what each paper *proves* (assumptions, the exact quantity bounded). Prefer primary sources
(arXiv abs pages, OpenReview, proceedings). Mark anything you could not open as "(abstract only)" or
"(not verified)". Never invent a citation: if unsure a paper exists, say so.
