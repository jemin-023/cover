# COVER — Midway progress report (Theme 1, Problem 1) · Team Trust the Gradients · 1 Dec 2026

<!-- DRAFT 2026-11-28. Fill [LM9] from code/results/lm/lm9_analysis.txt before submitting. Target: one page (~550 words). -->

**Plan (unchanged since Round 1).** COVER: federated LoRA where weak devices run *fewer full-depth* steps instead of
top-layer-only steps, so every device reaches every layer; step-normalised, uniform-weight aggregation with a tuned
heavy-ball server. Stack: HuggingFace PEFT (LoRA, A frozen) + Flower, on GPT-2 small, 5 nodes with different data
splits and compute budgets (40/20/10/4/2 local steps, availability 1–0.5, mid-round crash rates 0–30 %).

**Minimum viable: done.**
- 5 simulated nodes, 5 data splits (cross-domain X, half-mixed H, IID S1, data-rich node Q, node departure L).
- The shared model converges in all worlds; ~1000 recorded GPT-2 runs.
- Flower implementation (`cover_fl`): ServerApp/ClientApp, framework-free core checked against our reference harness,
  33 automated tests, CI on Linux and Windows, CPU and CUDA Docker images.

**Stretch goals: in place, being hardened.**
- *Node dropout mid-training:* partial work from crashed nodes is used (step-normalised reports); absent nodes and a
  node that leaves permanently are simulated, and failures can be injected into the Flower run.
  Departure world L: COVER −0.124 nats vs FedNova, 8/10 seeds.
- *Smarter aggregation vs naive averaging:* the Flower demo compares FedAvg (naive) and COVER side by side.

**Results (pre-registered, paired fresh seeds; loss in nats/token, lower is better).**
- Cross-domain X: COVER −0.145 vs tuned FedNova (19/20 seeds, p = 2e-6); weak nodes −0.387 (20/20). At 120 rounds −0.216.
- Devices alike (H, IID): COVER costs ~+0.025 at 40 rounds, ~0 at 120.
- Found and diagnosed an instability: with ≤ 2 reporters in a round the median clip cannot bind (proved), and a weak
  node's overshoot can blow up an early round (3 of 20 seeds in X). A server trust region removes most cases
  (X: −0.165 vs FedNova, 20/20); its warm-up is being fixed and re-tested [LM9: …].
- Theory: coverage lower bound (no server rule can recover a layer a device never trains), the fixed-point weight
  ("tilt") theorem behind quiet dominance, and the trust-region lemmas, all proved in Lean 4 + Mathlib (180+ theorems,
  standard axioms only).

**Changes since Round 1 (no pivot).**
- Kept: COVER, the stack, the worlds, pre-registration.
- Added: Lean verification, the tilt theorem, the server trust region, iterate averaging at deployment
  (helps when devices are alike), a capped data-quantity weighting, and an influence audit against data-size/report attacks.
- Dropped with evidence: drift-free control (strong in simulation, does not transfer to GPT-2) and asynchronous
  aggregation (pre-registered test failed).

**To finals (15 Dec).**

| Dates | Work | Owner |
|---|---|---|
| 28 Nov–4 Dec | trust-region fix, preregistered test LM9; COVER vs FedAvg campaign on GPT-2; per-node influence metric | Jemin |
| 1–6 Dec | final method in Flower (M4); Docker Compose "federation in a box": 1 server + 5 nodes with CPU/memory limits | Surabhi |
| 1–8 Dec | live dashboard: per-node loss, dropouts, per-node influence, bytes sent | Tarun |
| 6–12 Dec | TinyLlama scale check; figures; deck; recorded fallback demo | all |

**Risks.** Instability fix may not pass pre-registration (fallback: smaller server step, reported honestly); GPU time
(Kaggle + lab GPU); live-demo runtime (tiny live run + recorded full run).
