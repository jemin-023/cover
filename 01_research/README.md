# 01_research — literature map

| File | Covers |
|---|---|
| `A_federated_lora_aggregation.md` | FedIT, FFA-LoRA, FLoRA, FedEx-LoRA, LoRA-FAIR, FedSA-LoRA, RoLoRA, Fed-SB, SFed-LoRA, FedPA-LoRA, Fed-PLoRA |
| `B_heterogeneous_compute.md` | cost model; HetLoRA, FlexLoRA, HeteroFL, FjORD, FedRolex, FedRA, depth-FL; MeZO, FedKSeed, FwdLLM, Spry, ZorBA |
| `C_participation_dropout.md` | FedNova (full equations), FedProx, MIFA, FedVARP, FedAU (full equations), FedBuff, FedEve |
| `D_fairness_dominance_robustness.md` | q-FFL, AFL, TERM, FedMGDA+, PropFair; Zhao COLT'23; Donahue–Kleinberg; median/trimmed mean/Krum/RFA/clipping |
| `E_statistical_aggregation.md` | fixed vs random effects, DerSimonian–Laird, James–Stein, empirical Bayes, FedPA, FedHB, FIVA, Kalman, SGD-as-filter |
| `F_lora_parameterizations.md` | LoRA, rsLoRA, LoRA+, DoRA, AdaLoRA, PiSSA, VeRA, LoRA-XS, LoRA-SB (init formulas) |
| `G_tooling_flower_peft.md` | Flower 1.41 Message API, Flower Datasets partitioners, PEFT notes, model dims |
| `gap_analysis.md` | what's missing → CHORUS; novelty claims and their caveats |
| `references.bib` | BibTeX for everything above |

## Taxonomy at a glance

```
                       ┌─ geometry (is the aggregate exact?) ── FedIT ✗ │ FFA ✓ │ FLoRA ✓ │ FedEx ✓ │ Fed-SB ✓
Federated LoRA ────────┤
                       └─ heterogeneity of adapters ──────────── HetLoRA │ FlexLoRA │ FLoRA │ Fed-PLoRA │ FedRA
Federated optimisation ─ one bias at a time ── steps: FedNova │ availability: FedAU, MIFA, FedVARP │ partial work: FedProx │ async: FedBuff
Objective choice ─────── fairness ── q-FFL │ AFL │ TERM │ FedMGDA+ │ PropFair
Robustness ───────────── median │ trimmed mean │ Krum │ RFA │ centered clipping
Statistics ───────────── FE meta-analysis (FedPA, FIVA) │ Kalman (FedEve) │ hierarchical Bayes (FedHB) │ RE/EB  ← unused for FL aggregation
```

## The ten papers to read first (in this order)
1. FedNova: the objective-inconsistency lens and the χ² bound.
2. FedAU: availability as a hidden weight.
3. MIFA: memory for unavailable devices.
4. Fed-SB / LoRA-SB: the exactly-linear core.
5. FedEx-LoRA: the exactness problem stated cleanly, with GPT-2 numbers.
6. FLoRA: stacking and heterogeneous ranks.
7. HetLoRA: rank heterogeneity and norm-weighted aggregation (a "quiet" channel).
8. Donahue & Kleinberg, Model-sharing games: the random-effects model of federation.
9. FedEve: closest prior to a Kalman server.
10. Zhao et al., COLT 2023: why more aggregation isn't always better.
