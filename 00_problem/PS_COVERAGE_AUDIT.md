# PS coverage audit: every word of Theme 1 / Problem 1, and what we still owe (2026-11-28; refreshed 2026-11-28 evening)

Sources: `Perceptron_Hackathon_by_optive_PS.pdf` (official, read in full), `ROUND1/ROUND1_ABSTRACT.md` (our submitted plan),
code in `code/lm/` and `code/fl/`, results in `code/results/lm/`, `HANDOFF.md`, `TODOS.md`, GitHub issues #2–#9.

Status key: **DONE** = shown with evidence we can put in front of a judge · **PARTIAL** = some evidence, a hole a judge
can find · **OPEN** = not done.

---

## Part 1. What the PS asks for, word for word

### 1a. Problem 1 text, split into atomic requirements

| ID | Exact PS words | What a judge will look for | Status | Evidence / hole |
|---|---|---|---|---|
| C1 | "Organizations often want to **specialize a shared model**" | One shared global model, fine-tuned on a task | DONE | GPT-2 small + LoRA, one global adapter (`code/lm/fedlora.py`) |
| C2 | "using data that **lives on many different machines**" | Data split over separate nodes | DONE in simulation, PARTIAL as "machines" | 5 clients with own shards. Separate containers in M5b Compose (#9 closed, PR #14 merged): 1 server + 5 SuperNodes with CPU/memory limits |
| C3 | "**without moving the raw data anywhere**" | Only updates leave a node; raw text never sent | PARTIAL | True by construction (only LoRA-B sent). Not *shown*: in simulation all shards sit in one process. Compose images still bake in every shard (`code/fl/docker/Dockerfile.cpu`); each container should mount only its own shard. SecAgg/privacy only in M0 (`02_math/13`, Lean `Privacy`) |
| H1 | "Build a **lightweight** fine-tuning scheme" | Few trainable params, small uplink, low memory | PARTIAL | FFA-LoRA, B only, ~1.5 MB/round (Round-1 claim). **Not measured or shown in the demo**: no bytes/round, trainable params, peak RAM per client in `events.py` |
| H2 | "where **even low-power devices**" | Devices that are actually weak (CPU, little RAM, slow) | PARTIAL | Weakness = local-step budgets 40/20/10/4/2 only. No real resource limit (CPU quota, memory cap, no GPU). M5b per-container device limits OPEN |
| H3 | "can **meaningfully contribute updates** to a shared model" | Weak nodes' data measurably changes the model | DONE (GPT-2 X) / PARTIAL (demo) | Weak clients −0.387 nats vs FedNova-clip, 20/20 (LM3). No demo view of "weak node's own loss: COVER vs FedAvg vs top-only"; no leave-one-out influence |
| H4 | "**training stays stable**" | No divergence, no blow-ups, smooth curves | **OPEN (biggest risk)** | COVER-clip diverges early on 6/20 X seeds (LM7, seeds 130–149; seed 148 also H). Trust-region fix LM8 **failed** P1-X/P1-H (not adopted). Robust TR (`-rtr2-r0`, Lean `RobustTR`) under preregistered test LM9 (seeds 170–189, frozen ea85741) |
| H5 | "**even when devices drop out mid-run**" | Dropout injected during training; loss still converges | PARTIAL | Harness: availability 1/.9/.8/.6/.5, mid-round crashes 0/5/10/30/30 %, departure world L (client 4 leaves at 37.5 %). LM7 L: COVER −0.124 vs FedNova (8/10). Flower M3: injected failures. **Missing: live process kill in the demo; 50-round outage world (promised in Round 1); blow-up rate metric** |
| H6 | "**one data-rich device can't quietly dominate** the result" | A device with much more data does not take over; its influence is visible | **PARTIAL (weak spot)** | Uniform π + step normalisation + 2×median clip. Worlds Q/QX (client 0 has 2400 vs 400) exist. **Missing: measured per-client effective weight on GPT-2** (promised in Round 1 as "effective weight vs 0.20 target"); no influence field in events, no dashboard audit view. Known limit: clip is vacuous with ≤ 2 reporters or when weak ≥ half (Lean `TrustRegion.clip_two_vacuous`); T1 tilt leaves ν·φ̄ tilt |
| S1 | "**HuggingFace PEFT (LoRA)**" | PEFT library actually used | DONE | peft 0.21.2 in `fedlora.py` |
| S2 | "an **open federated learning framework (e.g. Flower)**" | Real Flower ServerApp/ClientApp | PARTIAL | `cover_fl/flower_apps.py` (M2, custom ServerApp/ClientApp, not a built-in Strategy), `flwr_app/` (deploy mode, committed 9ad8bf9), 33 tests. Final method not in Flower (M4 #4 open, unblocked 2026-11-28) |
| S3 | "applied to a **small open model (GPT-2 or TinyLlama scale)**" | GPT-2 or TinyLlama | DONE (GPT-2) | ~940 GPT-2 runs. TinyLlama/Qwen scale check = TODOS 3, OPEN (optional, but helps feasibility) |
| MV1 | "**Simulate 3–5 nodes**" | 3–5 nodes | DONE | 5 nodes |
| MV2 | "with **different data splits**" | Non-IID splits | DONE | Worlds X (cross-domain), H (half-mixed), S1 (IID), Q/QX (quantity skew), L (departure) |
| MV3 | "and **compute budgets**" | Nodes differ in compute | PARTIAL | Different step budgets (and depth for top-only arms). Same as H2: simulated, not enforced |
| MV4 | "**Show the shared model converges despite the heterogeneity**" | Loss-vs-round curves for global + each node, across seeds | PARTIAL | Final-loss tables exist (LM3–LM8). `compare.py` makes `compare.png` (tiny profile). Missing: one clean figure, mean ± band over seeds, per node, per world, full profile; and the divergent seeds (H4) contradict "converges" |
| SG1 | "**Simulate node dropout mid-training**" | Dropout scenario + result | PARTIAL | See H5 |
| SG2 | "**Compare a smarter aggregation strategy against naive averaging**" | COVER vs FedAvg, fair, many seeds | **PARTIAL (gap)** | All preregistered GPT-2 campaigns compare COVER vs **FedNova**, not naive FedAvg. COVER vs FedAvg-n exists only in the 3-seed DC dev pilot (X: FedAvg +0.49 worse than COVER-clip; H: ~0). Flower demo compares FedAvg-n vs COVER-clip at tiny profile only |

### 1b. Round-2 / finals rules (binding)

| ID | Exact words | Status | Hole |
|---|---|---|---|
| F1 | "Teams must bring a **working code / prototype demonstrating their Minimum Viable scope**" | PARTIAL | Flower code runs (33 tests, Docker images). No end-to-end demo script for stage yet |
| F2 | "**(and any stretch goals attempted)**" | PARTIAL | Dropout and FedAvg comparison must both run *live in the demo*, not only in tables |
| F3 | "an **actual functioning build to present and demo to the judges**" | PARTIAL | Compose "federation in a box" merged (PR #14; default `tiny` profile, T=5); dashboard (Tarun) not merged (placeholder tailer `code/fl/docker/dashboard.py`); no offline fallback recording |
| F4 | Midway: "confirm the team ... **has not stalled or pivoted away from its stated plan**" — 1 page, due **1 Dec** | OPEN | Draft 30 Nov (TODOS 5). Explain kept/added/dropped vs the Round-1 abstract (Part 2) |
| F5 | "present to a **joint panel of judges from Optiver and IIT Bombay professors**", normalised across ~30 teams, top 3 overall win | OPEN | Deck, talk track, Q&A prep. Optiver judges care about engineering, speed, robustness; professors about rigour |
| F6 | General rule 4: "Solutions must be **original and not protected by patents, copyrights, or publications**" | DONE so far | Do not post the paper (arXiv etc.) before the finals. Cite FFA-LoRA / FedNova as the base we build on |

### 1c. The scoring rubric (published for Round 1; assume finals judge the same), word for word, and what a 5 needs

| Criterion (weight) | What reviewers check (verbatim) | What earns a 5 for us | Current risk |
|---|---|---|---|
| Problem Understanding & Relevance (20 %) | "correctly identify the actual technical crux ... Is the scope realistic for the problem's Minimum Viable bar?" | Name the crux in one line (weak nodes skip depth → blocks nobody covers → error floor; "quiet" dominance through steps/availability/norms) and hit every MV bullet visibly | Low. Our framing is strong |
| Technical Soundness & Feasibility (25 %) | "method technically valid? named tools ... appropriate ... Can this be built by 3 people" | Working Flower + PEFT build, stable training, theorem claims that match `lean/STATUS.md` (coverage floor is derived, Lean pending; only algebraic cores are Lean-checked) | **High: divergence (H4), M4 not done, demo not assembled** |
| Innovation / Novelty (20 %) | "go beyond the obvious baseline named in 'Starter Resources'? original ideas in method, evaluation, or framing" | Coverage floor (derived, Lean pending) + equal-compute reallocation (Lean-checked) + Lean-checked algebraic cores + influence audit (LM10) | Low–medium. Weak on dropout ("inherited from FedNova", Round-1 §6) |
| Clarity & Structure (10 %) | "precise and specific ... Can a reviewer picture the actual system" | One architecture picture, one live dashboard, one results slide per requirement | Medium: too many arms/names (DC, DQ, PP2, tr2) |
| Impact & Rigor of Evaluation (15 %) | "metrics/baselines meaningful? Would the comparison actually prove the claim" | Preregistered, paired seeds, vs FedAvg AND FedNova, a metric per requirement (weak loss, dropout loss, effective weight, cost) | **High: no prereg FedAvg comparison, no effective-weight metric, promised baselines FedAdam/MIFA not run** |
| Team Fit & Readiness (10 %) | "skill mix plausibly support the plan? credible week-by-week or milestone sense" | Show the 3-person split (research / Flower / dashboard), the milestone board (M1–M5) and dates | Low if shown on a slide |

---

## Part 2. Older plan documents (context only, not a to-do list)

The Round-1 abstract (submitted 31 Oct) and the 22 Nov status update (`ROUND2/COVER_Submission_v5.tex`) are out of date.
The current plan is what `HANDOFF.md`, `README.md` "Current status" and `TODOS.md` say (LM8, Flower M1–M5, DC dropped on
GPT-2). Parts 1 and 3 measure against the PS and that current state, not against the old documents.

The old documents matter only for the midway report (F4), which checks that we "ha[ve] not stalled or pivoted away from
[our] stated plan". The judges only have the Round-1 abstract, so the report should explain in one line each:
- **Kept:** COVER (full-depth coverage for weak devices, step-normalised aggregation, heavy-ball server), GPT-2 + PEFT +
  Flower, 5 nodes, preregistered paired-seed tests.
- **Added since:** tilt theorem T1, Lean verification, stability work (trust region), PP2 deployment, capped DQ, influence/strategic analysis.
- **Dropped, with evidence:** COVER+DC (does not transfer to GPT-2, dev pilot in all 5 worlds); async (preregistered FAIL).
- **Not run yet, from the Round-1 list:** FedAdam/MIFA on GPT-2, 50-round outage world, Step-0 gate, Proposition 3
  crossover test. Either run them (Part 3, P2) or say they were set aside for the demo.

---

## Part 3. What is not addressed yet, in priority order

### P0: without these we lose points in the 25 % and 15 % criteria, or the demo can fail on stage
1. **Stability (H4, "training stays stable").** Fix the trust-region warm-up (TODOS 1), Lean the cap lemmas, preregister LM9
   (seeds 170–189), run X/H/S1/L. Target: 0 blow-ups in 20 seeds per world. If it cannot be fixed by ~5 Dec, ship
   COVER with a fallback that is stable (e.g. smaller server step) and report the trade-off honestly.
2. **Naive averaging comparison (SG2).** Covered by LM9 P4 (X, L; H/S1/Q secondary) and `code/results/lm/prereg_lm10.md` (QX primary, plus the Q/QX influence audit). A preregistered COVER vs **FedAvg-n** campaign on GPT-2, paired seeds, worlds
   X, H, S1, Q, L (FedNova as the second baseline). This is the stretch goal *as written*; today our headline numbers are
   against FedNova only.
3. **"Quietly dominate" made visible (H6).** (a) Measure each client's effective weight on GPT-2 (e.g. share of the
   aggregated update / leave-one-out change in global loss) in world Q/QX, FedAvg vs COVER, against the 0.20 target.
   (b) Add a per-client influence field (weight used, clipped yes/no, share of update) to `events.py` and an audit panel to
   the dashboard. (c) Show the data-rich client's share under FedAvg (~0.48 data weight × more steps) vs COVER.
4. **Final method in Flower (M4, issue #4).** Unblock after item 1; tests + SPEC section.
5. **Demo build (F1–F3).** Compose "federation in a box" (#9: 1 server + 5 client containers with CPU/memory limits, each
   mounting only its own shard), dashboard (Tarun) reading the event stream, a one-command script, and a pre-recorded
   full-profile run as fallback (GPT-2 T=40 takes minutes per arm). Must work offline at the venue (weights baked into the
   image: done).
6. **Midway 1-page report (F4), due 1 Dec.** Map progress to the Round-1 plan; state the stability fix as the current
   work, not a pivot.

### P1: needed so every PS phrase is visibly shown
7. **Live dropout (H5/SG1).** In the demo, kill a client container mid-round and show training continue; report blow-up rate as a metric.
8. **Real low-power devices (H2/MV3).** Per-container CPU quota / memory cap / CPU-only for weak nodes; report each
   node's wall time and peak memory, so "low-power" is not just a step count.
9. **Lightweight, measured (H1).** Report trainable params, bytes up/down per round, client peak RAM, FLOPs per round
   (bench exists: `bench_cost.jsonl`); add to events and the deck.
10. **Convergence figure (MV4).** Loss vs round, mean ± band over seeds, global and per node, for X/H/S1 and dropout,
    COVER vs FedAvg vs FedNova.
11. **Weak node contributes (H3) in the demo.** Panel: weak node's own loss under COVER vs FedAvg vs top-only.
12. **Data never moves (C3).** Show in compose that each client container sees only its shard; one slide on what leaves
    the device (LoRA-B only) and the SecAgg result (M0, Lean `Privacy`).

### P2: score boosters
13. **TinyLlama (or Qwen 0.5B) scale check** (TODOS 3), few seeds, exploratory.
14. **Theory on GPT-2:** T1 tilt check and coverage-floor check (TODOS
    item 2). Until then present the coverage gain on GPT-2 as empirical.
15. **Reduce COVER's +0.025 cost when devices are alike** (H/S1), or make the Step-0 gate switch coverage off there.
16. **Clarity:** one name (COVER) on stage; DC dropped (fails on GPT-2), PP2 and capped DQ as options; one slide per
    requirement R1–R6 with its number.
17. **Deck + talk + Q&A** for Optiver (systems, speed, robustness) and IITB professors (proofs, Lean, preregistration);
    team/milestone slide for the 10 % team-fit criterion.
18. **Keep rule 4:** no public posting of the paper before 18 Dec.
19. **Optional, from the old Round-1 list (only if time):** FedAdam and MIFA baselines on GPT-2, a 50-round outage world,
    Step-0 gate, Proposition 3 crossover test. Not PS requirements; the midway report can say they were set aside.
