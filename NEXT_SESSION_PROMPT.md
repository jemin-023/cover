# Mission: a mathematical breakthrough for federated LoRA across weak, scattered devices

You are joining a research project in `/home/Jemin/Projects/iitb`. The goal is a **novel, provable, implementable**
result for the problem below, strong enough for a paper. You have full autonomy to explore. Use subagents in
parallel for the literature sweep and for quickly killing candidate ideas.

## The problem (verbatim in `00_problem/problem_statement.md`)
Build a lightweight fine-tuning scheme where:
- **R2:** low-power devices meaningfully contribute;
- **R3:** training stays stable when devices drop out mid-run;
- **R4:** one data-rich device can't quietly dominate.

The starter stack is HF PEFT (LoRA) + Flower on GPT-2-scale models.

## Read first, in this order
1. `WORKLOG.md`: the lab notebook and the claims scoreboard C1–C22 (what worked and what didn't). This is the most important file.
2. `README.md`, then `02_math/02_failure_modes.md`, `03_chorus.md`, `04_guarantees.md`, `05_open_problems.md`.
3. `01_research/`: literature notes A–G, `gap_analysis.md` and `references.bib`. Also `PROJECT_PLAN.md`, a teammate's simpler plan.
4. `code/README.md`.

## Where we honestly stand (don't re-derive this; verify only if you doubt it)
- **The theory holds up.** Our method, CHORUS, does empirical-Bayes / random-effects aggregation, with a staleness-aware memory per client, on an exactly linear LoRA core. Its results:
  - the quiet-dominance decomposition (FedAvg's effective weight ∝ p_k·τ_k·ρ_k);
  - an influence ceiling and floor;
  - a BLUP form;
  - the EB weights equal the Donahue–Kleinberg optimal weights (checked to 1e-17).
- **It has no empirical edge in steady state.** A properly tuned simple baseline, FedNova (uniform π) + server heavy-ball momentum, ties it on the target loss F_π. That baseline beats it on worst-client accuracy by about 2 points (E18, 10 paired seeds).
- **Any Adam erases CHORUS's edge,** local or server (E15, E17). Per-coordinate normalisation removes the update magnitudes the estimator relies on.
- **Step normalisation can hurt.** When the data-rich client is the weakest device, it makes the worst client worse (C19).
- **Use FFA-style adapters.** With A frozen to a gradient-SVD basis and only B trained, they are exactly linear and match inexact LoRA (E16).
- **Trust only 10 paired seeds.** The 3-seed results were optimistic.
- **Not yet tested, and possibly where something survives:** long outages and permanent early departure, against the strong baseline.

Conclusion: tuning CHORUS further is a dead end. We need a new idea.

## What counts as a breakthrough (the bar)
Meet all four, or say clearly that you didn't:
1. **A new, non-trivial theorem** about this problem. Examples: a lower bound or impossibility result with a matching algorithm, a characterisation of a Pareto frontier, or a guarantee no existing method has. It must say something the strong baseline provably cannot do: prove or exhibit the baseline's failure.
2. **Verified novelty.** Run a targeted literature search: arXiv, OpenReview, and NeurIPS / ICML / ICLR / AISTATS / COLT 2019–2026. Record the closest prior work and the exact difference in `01_research/`.
3. **Implementable.** Give a client + server protocol that maps to PEFT (FFA-style B blocks) and to a Flower strategy, and state the overhead: uplink floats, extra gradients, server memory.
4. **Confirmed on small nets** against the strongest baselines, using the fixed protocol below. Write a pre-registered success criterion in `WORKLOG.md` before running.

## Directions worth exploring
These are seeds, not orders. Reject any that don't hold up.
- **Impossibility / Pareto frontier.** Formalise three properties:
  - *influence:* the sensitivity of the aggregate, or of its fixed point, to one client's data or reports;
  - *dropout stability;*
  - *statistical efficiency.*

  Prove that no aggregator can go beyond some frontier on all three, as a function of (n_k, τ_k, availability q_k, heterogeneity τ²). Then give an algorithm that attains the frontier.
- **Mechanism design / strategyproofness.** Read "can't quietly dominate" as incentive compatibility. Clients report n_k, τ_k and variances. Design weights such that misreporting can't increase a client's influence, with bounded efficiency loss. Our influence ceiling already holds against σ² = 0 misreports; generalise it.
- **Participation as missing data.** Treat dropout and departure as possibly informative missingness. Look for doubly robust or control-variate aggregation that stays unbiased if *either* the availability model *or* the memory model is right. Develop theory for permanent departure, where both memory and momentum fail (C16).
- **Optimizer-invariant estimation.** Find an estimator whose guarantees survive per-coordinate preconditioning (Adam). For example, clients could send sufficient statistics instead of Δ, or the estimation could be done in a preconditioned geometry.
- **Active compute allocation.** The server knows the posterior variances, so it could assign layers, steps or devices to minimise the variance of the target direction under device budgets. This is optimal experimental design (open problem 9).
- **Something else entirely** that you find in the literature or derive from first principles.

## Process
1. **Literature sweep** with parallel subagents. Produce at least 6 candidate ideas, each with:
   - its core claim;
   - why the strong baseline fails on it;
   - the closest prior work and the novelty risk;
   - the cost to test.
2. **Kill fast.** Check each idea on a toy (quadratic) or the small net in under 30 minutes. Log every kill in `WORKLOG.md`.
3. **Derive the survivors.** For the 1–2 survivors, write the full derivation with proofs in `02_math/07_*.md`. Check every identity and bound numerically in a check script, like `code/check_identities.py`.
4. **Implement, test** with the protocol below, and log.
5. **Finish with an honest summary:**
   - a paper-style abstract;
   - a claims table with the status of each claim;
   - a novelty table;
   - what would still need checking.

## Fixed experimental protocol
- **Tools:** numpy only, small nets and toys; no big models (this is the user's rule).
  - `code/smallnet.py` is a 16-64-64-8 MLP with 5 heterogeneous clients. Its entry point is `e6b(method, seed, T, outage, depart, server_lr=, server_mom=)`; `SPEC` sets the per-client domain shift.
  - `code/toy_sim.py` is the quadratic toy; `code/chorus.py` is the aggregator.
- **Worlds:**
  - S2: the default, where client 4 is a small unique domain;
  - REV: reversed compute;
  - S1: IID clients, the harmlessness check;
  - O: client 4 offline in rounds 60–110;
  - L: client 4 leaves for good at round 15.

  Add any world your theory says should separate the methods, but also show the worlds where it says they shouldn't differ.
- **Baselines:** tune each as hard as your method, on held-out seeds 100–102:
  - FedNova-unif + server momentum (the one to beat);
  - A5 cap+stepnorm + momentum;
  - FedAdam;
  - FedAvg-n;
  - MIFA;
  - CHORUS.

  See `code/server_mom.py` and `code/server_adam.py`.
- **Seeds and metrics:**
  - Use 10 evaluation seeds, paired, and report mean difference, sd and wins out of 10.
  - Metrics: worst-client accuracy, mixture (data-weighted) accuracy, mean cross-entropy F_π, jitter, outage drop, and departed-client fit.
- **Compute:** 12 CPU cores. Run each process with `OMP_NUM_THREADS=1` and parallelise with multiprocessing, as `server_adam.py` does. A 200-round run takes about 10 s. The GPU (an RTX 4050, no torch installed) is pointless at this size, so don't port.

## Rules
- Log every experiment in `WORKLOG.md`, newest on top: what was tried → numbers → WORKED / DIDN'T / MIXED → consequence. Update the scoreboard each time, and log failures as carefully as wins.
- Tag every claim as *proved*, *numerically verified*, *heuristic* or *conjecture*. Make no novelty claim without a search record.
- These don't count: a theorem that only restates a known result in new notation, and a bound the strong baseline already satisfies. Check for both explicitly.
- Don't fabricate success. If nothing reaches the bar, say so plainly. Report the strongest partial result and why the other ideas died.
