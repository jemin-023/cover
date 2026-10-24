# Mission: close the gaps and produce a submission-ready package for the federated-LoRA problem

You are continuing a research project in `/home/Jemin/Projects/iitb`. Two earlier sessions found a proved result
(the coverage floor) and killed CHORUS. What is missing is a coherent, finished, honestly-framed package. Work
autonomously until every work package below is done or explicitly marked BLOCKED with a reason. Do not stop
after the first one. Do not ask me questions unless something in "Stop and ask" happens.

## The problem (verbatim in `00_problem/problem_statement.md`)
Lightweight federated LoRA fine-tuning where (R2) low-power devices meaningfully contribute, (R3) training
survives mid-run dropout, (R4) one data-rich device can't quietly dominate. Minimum viable: 3-5 simulated
nodes with different data splits and compute budgets, show convergence. Stretch: dropout, and a smarter
aggregation compared with naive averaging. Starter stack (not mandatory): HF PEFT + Flower, GPT-2/TinyLlama scale.

## Read first, in this order (do not re-derive what is established)
1. `TEAM_UPDATE_2026-10-23.md` (self-contained status), then `WORKLOG.md` (scoreboard C1-C31 and the
   "Session 2026-10-22 (b)" summary).
2. `02_math/07_coverage_floor.md` (the surviving theorem), `02_math/02_failure_modes.md` (quiet dominance).
3. `01_research/sweep/NOVELTY.md` and `S5-S7`. 4. `PROJECT_PLAN.md` (a teammate's plan; Round 1 is plan-only
judging according to them, which is unverified). 5. `code/README.md`, `code/harness.py`, `code/kill/confirm_c1.py`.

## Established facts (verify only if you doubt them)
- CHORUS is dead as a headline: FedNova-uniform + tuned server momentum ties it on F_pi and beats it on
  worst-client accuracy by ~2 pts, also under outage/departure (E18, E19).
- Coverage floor (Thm 7.1, proved + verified): any rule that fuses each block only from the clients that train
  it keeps an irreducible lower-layer error, including FedNova + momentum/Adam.
- Equal-FLOP full-depth steps for weak clients ("deep") lower F_pi in all worlds; confirmatory run C1 missed
  its pre-registered bar narrowly (world L: 7/10 seeds, needed 8/10). Cross-block borrowing (CK) is a
  worst-client vs F_pi trade-off and hurts in REV.
- Any local or server Adam erases update-magnitude information. 3-seed results were optimistic; only 10 paired
  seeds count.

## Hard rules (inherited from me; do not break)
- **No big-model training.** No GPT-2/TinyLlama downloads or runs. Toys and small nets only, numpy/CPU, 12 cores,
  `OMP_NUM_THREADS=1`, multiprocessing as in `server_adam.py`. A tiny from-scratch model you build yourself
  (for example a 4-6 layer numpy MLP or a small transformer, under ~1M parameters) counts as a small net.
- **Log everything in `WORKLOG.md`**, newest entry on top: what was tried -> numbers -> WORKED / DIDN'T / MIXED
  -> consequence; update the scoreboard each time. Log failures as carefully as wins.
- **Pre-register before running** any confirmatory experiment: write hypotheses and thresholds into WORKLOG
  first. Tune every arm's server optimizer on held-out seeds 100-102; evaluate on 10 paired seeds that were not
  used to pick the idea (use fresh seeds, for example 20-29, and say which). Report mean diff, sd, wins out of 10.
- Tag every claim *proved*, *numerically verified*, *heuristic* or *conjecture*. No novelty claim without a
  search record in `01_research/`. Do not fabricate success: if a bar is missed, say so and report the label
  (WIN / TRADE-OFF / NO BENEFIT / HARM).
- Check every identity or bound you add numerically, in the style of `code/check_07_coverage.py`.
- Do not touch `.agents/shadow/`. Keep scratch files in the scratchpad, not in the repo.
- Cheap mechanical steps (bulk runs, table formatting, read-only sweeps) may go to opencode free workers
  (see `.agents/orders/` for the format); you verify their output yourself. Use parallel subagents for
  literature work. Do not spawn agents for things you can do inline.

## Work packages (in priority order; WP1 decides what the rest is about)

### WP1. Settle the headline claim with one more honest, larger test
Goal: decide whether equal-compute coverage ("deep") can honestly be called a WIN, and understand why world L
was marginal.
- Diagnose L first (departure at round 15, client 4 gone for good): why are there only 7/10 wins? Is it
  noise, a tuning artefact, or a real effect of the departed client's block going stale? Look at per-seed
  paired differences before running anything new.
- Pre-register a new confirmatory run on fresh seeds (20-29, then optionally 30-39 for 20 total) with the same
  worlds S2, REV, S1, O, L, same tuned baselines, and the original thresholds PLUS a combined test across
  worlds. State in advance what outcome counts as WIN.
- Add the missing comparison: **deep vs "same total steps, full depth"** and **deep vs top-only + more steps**,
  so we know the gain is from coverage and not from extra compute or a changed step count.
- Outcome is reported as-is. If still < 8/10 in L, say so and keep the label TRADE-OFF / NARROW MISS.

### WP2. Build the best actual end-to-end scheme and test it as one system
Currently the pieces were tested one at a time against FedNova. Define the final recommended scheme explicitly:
FFA-LoRA (A = gradient-SVD basis, only B trained) + FedNova-uniform weighting (optionally capped) + server
momentum + deep equal-compute weak clients + (optionally) guarded borrowing. Then:
- Implement the guard for borrowing (use the fitted map only when its cross-fitted R^2 > 0) and test that it
  removes the REV harm without losing the S2/O/L worst-client gain. Pre-register it.
- Run the full scheme against: FedAvg-n (naive), FedAvg-unif, FedNova-unif + momentum (top-only), A5
  cap+stepnorm + momentum, FedAdam, MIFA, CHORUS, in all five worlds, 10 paired seeds. Include the
  PROJECT_PLAN's cap+stepnorm as a fair baseline.
- Produce one results table with every metric in the protocol: worst-client acc, mixture acc, F_pi, jitter,
  outage drop, departed-client fit.
- Make R2, R3 and R4 each map to a specific, measured number for this scheme. If R3 (dropout) is just inherited
  from momentum and has no contribution of ours, say so plainly.

### WP3. Answer "does the floor matter on deeper / more realistic nets?" without a big model
This is the main reviewer attack: tau_low^2 could be tiny on real LMs.
- Build a **deeper small net** (>= 6 layers, or a tiny transformer from scratch, < 1M params) with
  depth-structured client heterogeneity, and measure tau_b^2 per block and the realised gain from deep coverage
  as a function of lower-layer heterogeneity. Show the gain scales with tau_low^2 as Thm 7.1 / Prop 7.3 predict
  (a dose-response curve), including the case tau_low^2 -> 0 where the gain must vanish.
- Include a world where clients differ only in the *top* layers' optimum, to show the method is harmless there.
- Report plainly what this does and does not tell us about real LMs.

### WP4. Finish the theory gaps (each tagged proved / verified / conjecture)
- Finite-sample bound for plug-in borrowing, of the form (1-R^2)(1+O(r/n)) under rank-r heterogeneity: either
  prove it (and verify numerically) or reduce it to a clearly stated conjecture with the evidence.
- Interaction of the coverage floor with server momentum: state exactly what the "averaging horizon" R means
  for heavy-ball and prove the R* crossover for it, not only for an EMA/window.
- A short, rigorous statement of the *lower-bound class*: which aggregation rules does Thm 7.1 cover, and name
  one natural rule that escapes it (so the theorem is not vacuous or over-claimed).
- Update `02_math/07_coverage_floor.md`; add numerical checks to `code/check_07_coverage.py`.

### WP5. Close the novelty gaps
- Run the OpenReview / arXiv / NeurIPS-ICML-ICLR-AISTATS-COLT 2019-2026 pass that was skipped. Use parallel
  subagents. Read the **full texts** of EmbracingFL (2406.15125), FedPLT, InCo (2308.11464), InclusiveFL,
  DepthFL, LEFF, FedRevive (2511.00655), plus any new hit.
- For each of the three contributions (block-level coverage lower bound, cross-block borrowing, R*), record the
  closest prior work and the exact difference in `01_research/sweep/NOVELTY.md`. Be adversarial: try to find
  that it is already known. If it is, downgrade the claim and say so.
- Also check whether any of this was already done under names like layer-wise / depth-wise heterogeneous FL,
  partial training, split-depth, or "submodel" FL.

### WP6. (Optional, only if WP1-WP5 are done) the optimizer-invariant idea I4
Cheap kill test only: if a client sends something that survives Adam preconditioning, does any pooling gain
reappear against FedNova + momentum? A 30-minute toy test and a verdict. Do not sink more time than that.

### WP7. Rewrite the project documents so they match reality
- `README.md`: current status, not the 2026-10-21 CHORUS status.
- `03_design/algorithm_spec.md`: replace the CHORUS-only spec with the final scheme from WP2: client procedure,
  server procedure, Flower `configure_train` / `aggregate_train` mapping, PEFT mapping (FFA-LoRA B blocks),
  and overhead (uplink floats, extra gradients, server memory, device activation memory and the checkpointing
  fix). Keep CHORUS in a clearly labelled "negative result / baseline" section.
- `03_design/experiment_plan.md`: reflect what was run.
- Write `SUBMISSION.md` (the single document to hand over), containing:
  1. a one-paragraph problem restatement and a plain-language summary,
  2. the method with a diagram-ready description,
  3. an R2 / R3 / R4 mapping with the measured numbers,
  4. the theorem(s) with proof sketches and their tags,
  5. the main results table(s) with the honest labels,
  6. a claims table (claim -> status -> evidence file),
  7. a novelty table (claim -> closest prior -> exact difference -> risk),
  8. a limitations section (what a small net cannot tell us, REV/borrowing harm, memory cost, departure of unique
     clients unsolved),
  9. a "how to reproduce" section with exact commands and approximate runtimes.
- Add an appendix describing the real-model path (HF PEFT FFA-LoRA on GPT-2 + Flower strategy, with the exact
  `configure_train` payloads) as a *proposed, not run* extension, clearly labelled as untested.

## Definition of done
- WP1, WP2, WP3, WP5 and WP7 complete; WP4 complete or reduced to explicit conjectures; WP6 optional.
- Every number in `SUBMISSION.md` traces to a file in `code/results/` and an entry in `WORKLOG.md`.
- Scoreboard updated. All new scripts run from a clean checkout with numpy only.
- The final message to me contains: (a) verdict on the bar (theorem / novelty / implementable / pre-registered
  10-seed win), stated plainly, including anything that failed; (b) the headline claim as it now stands;
  (c) a list of what is still unverified; (d) the paths of the files to read.

## Stop and ask only if
- a result contradicts the central story (for example deep coverage turns out to be a pure extra-compute effect in
  the WP1 controls), because then the headline decision is mine;
- you find a prior paper that already proves or demonstrates the coverage floor or borrowing;
- the only way to make progress is to violate the no-big-models rule.

Otherwise keep going. If a work package fails, log it, state the consequence, and move to the next one.
