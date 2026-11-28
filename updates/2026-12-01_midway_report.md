# COVER — Midway progress report (Theme 1, Problem 1) · Team Trust the Gradients · 1 Dec 2026

<!-- DRAFT 2026-11-28. Fill [LM9] from code/results/lm/lm9_analysis.txt before submitting. Target: one page (~550 words). -->

**Plan (unchanged since Round 1).** COVER: federated LoRA where weak devices run *fewer full-depth* steps instead of
top-layer-only steps, so every device reaches every layer; step-normalised, uniform-weight aggregation with a tuned
heavy-ball server. Stack: HuggingFace PEFT (LoRA, A frozen) + Flower, on GPT-2 small, 5 nodes with different data
splits and compute budgets (40/20/10/4/2 local steps, availability 1–0.5, mid-round crash rates 0–30 %).

**Minimum viable: done in the research harness, being finished in Flower.**
- 5 simulated nodes, 5 data splits (cross-domain X, half-mixed H, IID S1, data-rich node Q, node departure L).
- ~940 recorded GPT-2 runs. The shared model converges on typical seeds in every world, but plain COVER is not yet
  stable on every seed (see Results); making it stable is the current work.
- Flower implementation (`cover_fl`): ServerApp/ClientApp, framework-free core checked against our reference harness,
  33 automated tests, CI on Linux and Windows, CPU and CUDA Docker images, and a Docker Compose federation
  (1 server + 5 client containers with different CPU/memory limits).

**Stretch goals: in place, being hardened.**
- *Node dropout mid-training:* crashed nodes' partial work is used (step-normalised); absences and a permanent
  departure are simulated; failures can be injected into the Flower run, or a client container stopped.
  Departure world L: COVER −0.124 nats vs FedNova, 8/10 seeds (secondary, n = 10, no pass rule).
- *Smarter aggregation vs naive averaging:* the Flower demo runs FedAvg (naive) and COVER on the same nodes. On GPT-2,
  COVER vs naive FedAvg has dev seeds only so far; pre-registered tests are running (below).

**Results (pre-registered, paired fresh seeds; loss in nats/token, lower is better).**
- Cross-domain X: COVER −0.145 vs tuned FedNova (19/20 seeds, p = 2e-6); weak nodes −0.387 (20/20). At 120 rounds −0.216.
  The worst node does not improve: the gain moves loss towards the weak nodes' domains.
- Devices alike (H, IID): COVER costs ~+0.025 at 40 rounds, ~0 at 120.
- Instability found and diagnosed: with ≤ 2 reporters in a round the median clip cannot bind (Lean-checked), and a weak
  node's overshoot can blow up an early round (6/20 X seeds in one campaign, 3/20 in the next). A first server trust
  region improved X (−0.165 vs FedNova, 20/20) but failed its pre-registered stability rule, so it was **not adopted**.
  A robust trust region is under pre-registered test on fresh seeds [LM9: …].
- Theory: the trust-region lemmas and the algebraic core of the fixed-point weight ("tilt") theorem are proved in
  Lean 4 + Mathlib (180+ theorems, standard axioms only). The coverage lower bound (no server rule can recover a layer
  a device never trains) is derived and checked numerically; its probabilistic part is not Lean-checked.

**Changes since Round 1 (no pivot).**
- Kept: COVER, the stack, the worlds, pre-registration.
- Added: Lean verification, the tilt theorem, the server trust region, iterate averaging at deployment, a capped
  data-quantity weighting, and an influence audit against data-size/report attacks.
- Dropped with evidence: drift-free control (strong in simulation, does not transfer to GPT-2) and asynchronous
  aggregation (pre-registered test failed).

**To finals (15 Dec).**

| Dates | Work | Owner |
|---|---|---|
| 28 Nov–6 Dec | robust trust region test; pre-registered COVER vs naive FedAvg and per-node influence test | Jemin |
| 1–6 Dec | final method in Flower (M4); influence and cost fields in the event stream (M6); live dropout hardening | Surabhi, Jemin |
| 1–8 Dec | live dashboard: per-node loss, dropouts, per-node influence, bytes sent | Tarun |
| 6–12 Dec | TinyLlama scale check; figures; deck; recorded fallback demo | all |

**Risks.** Instability fix may not pass pre-registration (fallback: smaller server step, reported honestly); GPU time
(Kaggle + lab GPU); live-demo runtime (tiny live run + recorded full run).
