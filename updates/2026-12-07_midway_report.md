# COVER — Midway Progress Report

**Theme 1, Problem 1 · Team Trust the Gradients · Status as of 7 Dec 2026 (finals 15–18 Dec)**

**Summary.** We are on plan. The idea, stack and evaluation are the ones we submitted in Round 1. We have not pivoted.
Since Round 1 the work went into making COVER stable, testing it harder against fair baselines, and building a runnable
Flower demo.

**The plan (unchanged).** COVER: a weak device runs *fewer full-depth steps* instead of top-layer-only steps at about
the same compute, so every device reaches every layer. Reports are normalised by the steps actually run, so a device
that crashes mid-round still contributes. Same stack as Round 1: HuggingFace PEFT (LoRA) + Flower, GPT-2 small, five
simulated devices with 40/20/10/4/2 local steps, uneven availability and mid-round crashes.

**Progress against our Round-1 milestones**
- **Minimum viable scope: done.** Five devices with different data and compute train one shared LoRA model in our
  research harness and in Flower (custom `ServerApp`/`ClientApp`). 9 merged pull requests, 40+ automated tests, CI on
  Linux and Windows, CPU and GPU Docker images, and a Docker Compose federation (1 server + 5 client containers with
  different CPU and memory limits).
- **Dropout mid-training: working.** Crashed devices' partial work is used, devices can leave and rejoin, and failures
  can be injected into the Flower run or by stopping a client container.
- **Smarter vs naive aggregation: working and tested on GPT-2** (results below).
- **In progress:** wiring the final COVER version into the Flower demo; live dashboard (the per-device event stream
  is built, the UI is being finished); a recorded fallback demo.

**Rigour**
- Every comparison is **pre-registered**: pass/fail rules are written and frozen before the run, on fresh seeds, paired
  against tuned baselines (FedNova, naive FedAvg), with multiple-comparison correction. 2,000+ GPT-2 runs are logged.
- **Devices differ:** COVER beats tuned FedNova by 0.165 nats/token (20/20 seeds) and naive FedAvg by 0.470 (20/20).
- **A data-rich device cannot quietly dominate:** its pull on the shared model is 0.3× an equal device's share under
  COVER, against 2.9× under naive averaging (20/20 seeds). All pre-registered rules passed.
- **Stability:** a fresh 60-run pre-registered test of the deployed version (three worlds, 20 new seeds each) found 0
  blow-ups and 0 degraded runs; naive FedAvg was flagged unstable on 17/20 cross-domain seeds. The pre-registered TinyLlama-1.1B check (6 seeds) did **not** meet
  its rules: COVER was best on 5 of 6 seeds (about 2.10 vs FedNova 2.16, naive FedAvg 2.18) but one seed diverged.
- **Negative results are reported, not hidden.** One stability rule failed (1 of 20 seeds, 0.087 vs a 0.08 limit). When
  devices are alike COVER costs about 0.02–0.03 nats at 40 rounds. An earlier trust region failed its rule and was not
  adopted. Two ideas (drift-free control, asynchronous aggregation) were dropped after failing pre-registered tests.
- **Theory is machine-checked:** 180+ results verified in Lean 4 + Mathlib with standard axioms only and no `sorry`.
  Anything not yet verified is labelled as such, and an independent audit of our claims has been applied.

**Changes since Round 1 (no pivot).** *Kept:* COVER, the stack, the five-device worlds, pre-registration.
*Added:* a robust server trust region (stability), iterate averaging at deployment, an influence audit for data-rich
devices, Lean verification. *Dropped with evidence:* drift-free control, asynchronous aggregation.

**Plan to finals**

| Dates | Work | Owner |
|---|---|---|
| 7–10 Dec | Final COVER in the Flower demo; dashboard UI | Surabhi, Jemin; Tarun |
| 7–12 Dec | Running now (3 GPU accounts): tuned naive-FedAvg baseline and a drop-the-weak-devices baseline, both pre-registered | Jemin |
| 10–14 Dec | Figures, deck, recorded fallback demo, rehearsal | all |

**Risks.** running baselines may beat COVER or not finish (we report them as they land); GPU time (Kaggle quota + one lab GPU);
live-demo runtime (short live run + recorded full run).
