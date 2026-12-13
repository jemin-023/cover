# D8 ideas (ranked). Sources: KNOWLEDGE.md, README.md (literature).

| # | mechanism | failure addressed | falsifiable prediction | cost | risk | novelty | chance | Lean |
|---|---|---|---|---|---|---|---|---|
| 1 | **COVER+NR step-0 gate (picked).** Before round 0 every client computes 16 full-depth minibatch B-gradients at B = 0 (the frozen `fedlora.tau2` probe). Server forms R = tau2_low / mu2_low on the 10 lower blocks. R > kappa: run SAFE2 unchanged; else run plain FedAvg-n. | alike-world cost of SAFE2 | H/S1: NR - FedAvg-n = 0 on every closed seed; X/QX: NR = SAFE2 exactly | one-time probe: 16 full-depth gradients per client (weak client 4: ~ its full-depth budget of 16 rounds, once) | misfire in X runs FedAvg-n, which blows up in X; threshold model-specific | 3 | 4 | selection identity, paired-cost identity, margin lemma, IID-zero, impossibility (D8Gate.lean) |
| 2 | Weak-gap gate: G = cross-fitted ||mean_weak - mean_strong||^2 / mu2 (floor theory's quantity: the bias top-only leaves on the lower blocks is (|W|/K)(mu_W - mu_S)) | as 1, robust to worlds where only strong clients differ | as 1 | as 1 | no dev data on GPT-2 (logged as secondary) | 4 | 3 | same lemmas |
| 3 | Soft shrinkage on lower blocks: m = m_S + lambda (m_COVER - m_S), lambda = positive-part James-Stein from per-round reports | lower-block variance from 1-2-step weak reports | H/S1 cost halves, X unchanged | per-round, no extra compute | weak top-block step loss stays (allocation unchanged); noise estimate needs s2 uploads | 3 | 2 | convex-combination regret bound |
| 4 | Explore-then-commit by validation loss after R rounds (both allocations alternate) | same | | needs validation data at the server (none in COVER's PS) | wastes rounds | 2 | 2 | |
| 5 | FedExP-style dispersion gate (README b2) per round | same | | free | 5 reporters: noisy; confounded with step count | 2 | 2 | |
| 6 | Three-way gate {SAFE2, FedNova-clip, FedAvg-n} | the H vs S1 best-baseline split | H -> FedNova-clip, S1 -> FedAvg-n | as 1 | needs a second threshold inside the alike region (H R 0.4-0.6 vs S1 0-0.1) | 3 | 3 | as 1 |
| 7 | PP2 deployment everywhere (already exists, halves the cost post hoc) | | | | not a gate | 1 | 4 | |

**Pick: idea 1**, with idea 2's statistic logged. Why: it keeps COVER's deployed behaviour bit-for-bit whenever the gate opens
(so X/QX advantage is retained exactly), it uses a probe the repo already defined and measured (12 dev seeds per world, wide
gap between H and X), the fallback FedAvg-n is the best plain rule in S1 and within 0.006 of the best in H, and its whole
guarantee is algebraic given the decision (Lean-checkable). Its limits are stated up front: (i) the threshold is
model-specific (small net R scale differs), (ii) NR6 impossibility: no round-0 gate is no-regret when two worlds give the
probe the same distribution but opposite gaps, (iii) the probe is a one-time compute cost on weak devices.
Idea 6 is round 2.
