# Team plan 4-15 Dec: three workstreams and research directions

This replaces the direction in `PS_COVERAGE_REVIEW.md` §3. The gap tables there (§1-2) still hold.
**The demo track is the floor and nobody takes people off it.** Research directions run alongside it, and each person
explores the directions assigned to them below. The aim is a modest, honest improvement in every direction.

Owner slots are suggestions; swap names as needed:
- **A: Flower / demo engineering.** Owner: Surabhi.
- **B: dashboard + results + experiment operations.** Owner: Tarun. He is already building the dashboard against
  `code/fl/cover_fl/events.py`.
- **C: research leadership, theory, paper/deck.** Owner: Jemin. He owns the harness, the preregistrations, Lean, and
  d1/Kaggle access.

---

## 1. Research directions (areas to explore, not specific ideas), each assigned to one workstream

Each direction gives: why it matters for the PS, what is already known or tried (so nobody repeats it), and an owner.

| # | Direction | PS phrase | Known / tried already | Owner |
|---|---|---|---|---|
| D1 | **Training stability under heterogeneity** (server-side safeguards, step-size control, report normalisation) | "training stays stable" | Report clipping (LM2), trust region LM8 (not adopted), robust TR rtr2-r0 (LM9 verdict unfetched; TinyLlama stabilises, exploratory). The clip is vacuous with ≤2 reporters (Lean) | C |
| D2 | **Dropout and churn robustness** (mid-round crashes, departures, rejoin, stale state) | "drop out mid-run", stretch 1 | Partial work used (step-normalised); L world −0.124 vs FedNova (LM7, 8/10); LM9 L (unfetched). DC memory went stale on departure (small net); async/FedBuff preregistered FAIL | C (theory/experiments) + A (live kill/rejoin, PR #15) |
| D3 | **Influence control and auditability** (who moves the model, how visibly, with what cost to the data-rich client) | "can't quietly dominate" | LM10 PASS (rho_0 0.29-0.35 vs ~2.9). COVER under-weights the data-rich client (+0.005 cost in Q). Capped DQ mixed; strategic-client defence bounds the effect but does not neutralise it; influence ledger PR #17 draft | B (measurement, dashboard audit view) + C (method) |
| D4 | **Weak-device contribution: compute allocation** (how a small budget is spent across depth, steps, rank, layers) | "low-power devices meaningfully contribute", "compute budgets" | Full depth beats top-only (core COVER, weak −0.387). Borrowing inert; checkpointing 3/10 blow-ups (before the robust TR). Depth rotation / rank heterogeneity never tested (prior art: FedRolex, HetLoRA) | C |
| D5 | **Cost and efficiency, measured** (FLOPs, bytes per round, memory, wall-clock, time-to-quality) | "cheap", "lightweight" | `bench_cost.jsonl` (top/full 0.70, ckpt 0.52). No per-round cost or wall-clock numbers shown. Batched engine gave no T4 speed-up | B |
| D6 | **Wall-clock and real device heterogeneity** (deadlines, slow devices, CPU-limited containers, deployed practice such as waiting for or dropping stragglers) | "weak, scattered devices", MV "compute budgets" | Weakness is simulated as step counts. Compose has CPU/memory limits (PR #14/#16). Never compared against wait/drop baselines | A (Compose measurement) + B (analysis) |
| D7 | **Aggregation against stronger baselines** (naive and modern) | stretch 2 "smarter vs naive averaging" | FedAvg-n (LM10, LM9 P4), FedNova. CHORUS, IPW/DR/OFS and DC all failed. FedProx, FedAdam, MIFA, trimmed mean not run on GPT-2 | B (runs) + C (design) |
| D8 | **Cost when devices are alike** (no-regret in IID / mixed worlds) | "converges despite heterogeneity" (and no harm without it) | +0.016 to +0.028 in S1/H at T=40, ~0 at T=120. Step-0 gate proposed, never run; EB-DFC was not no-regret in S1 | C |
| D9 | **Generality / scale** (TinyLlama, more clients, partial participation, other data) | "GPT-2 or TinyLlama scale" | ~1500 GPT-2 runs; TinyLlama exploratory + SCALE2 (complete, unfetched). Only 5 clients and 5 domains so far | B (runs) + C (prereg) |
| D10 | **Privacy: data never leaves the device** (what is sent, SecAgg compatibility, leakage of LoRA-B) | "without moving the raw data anywhere" | SecAgg on M0 (`02_math/13`, Lean `Privacy`). Images contain every client's shard (Compose fix pending). No leakage measurement on GPT-2 | A (own-shard mounts) + C (theory) |
| D11 | **Evaluation that judges read** (perplexity/accuracy per domain, worst-client, convergence curves, task-level samples) | MV "show the shared model converges" | Final-CE tables only. −0.39 nats = 32 % lower perplexity. The worst client does not improve. No loss-vs-round figure | B |
| D12 | **Theory that matches the experiments, Lean-checked** (elite-lab axis: claims that predict the measurements) | supports soundness 25 % | Lean: 180+ theorems, algebraic cores only. Coverage floor 7.1 [derived, Lean pending], and its premises fail on GPT-2 (D2). T1 tilt formula not validated on GPT-2 | C |
| D13 | **Reproducibility and rigour** (preregistration, paired fresh seeds, results index, one-command reruns) | evaluation rigour 15 % | Preregistered LM3-LM10. The results index and shared stats helper are open (STRUCTURE_AUDIT). Seeds used: 0-215 | B |

Rules for every direction: preregister before any confirmatory run, use fresh seeds from 216 upward, give every new
derivation a Lean core or label it [derived, Lean pending], run every job under memguard, and log each run in WORKLOG.

---

## 2. Workstreams: tasks, deliverables, dependencies, compute

### A: Flower / demo engineering (Surabhi). Directions D2 (live), D6 (Compose), D10 (mounts)
| Task | Deliverable | Depends on | Compute |
|---|---|---|---|
| M4: COVER-rtr2-r0-clip + PP2 in `cover_fl` (#4) | `tests/test_m4_final.py` green, SPEC M4, in-process = Flower | C's test checklist (day 1) | CPU |
| Merge PR #15 (fast dropout + rejoin) | Live kill → training continues, no 120 s stall | CI billing fixed, or local/d1 test logs | CPU |
| Merge PR #17 (influence ledger + cost fields) | `events.py` carries w_k, c_k, share, bytes, wall time, RAM | B's schema | CPU |
| Own-shard mounts in Compose | Each container sees only its own shard | none | none |
| Real-device measurements | Per-node wall time and RAM under container CPU limits (feeds D5/D6) | #17 | CPU |
| `demo.sh` | One command, offline: 5 nodes → COVER vs FedAvg-n → kill node → rejoin | M4, #15, #17 | CPU |
| Fallback recordings | Full-profile X, L, QX × 2 arms × 3 seeds, replayable | M4 | ~2 T4-h |

### B: dashboard + results + experiment operations (Tarun). Directions D3 (measurement), D5, D6 (analysis), D7/D9 (runs), D11, D13
| Task | Deliverable | Depends on | Compute |
|---|---|---|---|
| Dashboard v1 + replay | Per-node loss, influence panel, cost panel, dropout markers | `events.py` (#17) | none |
| Convergence figure + perplexity framing | Loss vs round, mean ± band, global + per node, all worlds, 3 arms | LM9 fetched (C) | none |
| Results table + results index | LM3/LM6/LM9/LM10/SCALE2; tag → prereg, commit, device | C's analyses | none |
| Experiment operations | Launch and fetch kernels for D7/D9 and other directions; quota ledger (3 Kaggle accounts + rental) | C's code + prereg | rental / Kaggle |
| Cost numbers | Params, bytes per round, RAM, wall time per node | #17, `bench_cost.jsonl` | small |

### C: research + theory + paper/deck (Jemin). Directions D1, D2 (method), D3 (method), D4, D7/D9 (design), D8, D10 (theory), D12
| Task | Deliverable | Depends on | Compute |
|---|---|---|---|
| Close LM9 | Rerun missing L FedAvg-n(+PP2) seed; fetch from d1; verdict | d1 | ~20 GPU-min |
| Close SCALE2 | `analyze_scale2.py` first, then fetch + verdict | none | 0 |
| M4 checklist for A | Test skeleton + SPEC | none | 0 |
| Explore assigned directions | Per direction: dev exploration on used seeds → prereg → confirmatory run on fresh seeds, through B | rental / Kaggle | share of budget below |
| Lean | Cores of any new derivation used on slides; STATUS rows | none | memguard |
| Deck + talk + Q&A | One slide per PS phrase, results, Lean scope, team slide | B's figures | 0 |

**GPU / quota.** Fixed needs: LM9 repair 0.3 T4-h and demo recordings 2 T4-h. The rest of the rental (200-300 GPU-h) is
split across the directions, roughly 20-40 T4-h each for D1/D2/D4/D7/D8/D9, with confirmatory runs at 10-20 seeds. B keeps
the quota ledger. Without the rental, confirmatory runs drop to about 10 seeds in one world each, spread over 3 Kaggle
accounts after the weekly reset.

---

## 3. Day-by-day, 4-15 Dec

| Day | A (Surabhi) | B (Tarun) | C (Jemin) |
|---|---|---|---|
| Thu 4 | Read #4; own-shard mounts | Dashboard skeleton + replay on current events | LM9 missing seed + fetch; SCALE2 script + fetch; M4 checklist to A |
| Fri 5 | M4 implementation | Convergence-figure script (LM6/LM10) | LM9/SCALE2 verdicts; dev exploration of D1/D4/D8 on used seeds |
| Sat 6 | M4 equivalence tests; rebase #15 | Figure on LM9; results table v1; D7 baseline runs spec'd with C | Dev exploration of D2/D3; first preregs frozen (fresh seeds 216+) |
| Sun 7 | Merge #15 | Influence + cost panels; launch first confirmatory kernels | Dev on D9/D10; Lean cores for anything new |
| Mon 8 | Merge #17; `demo.sh` v1; per-node wall time / RAM (D6) | Monitor runs; cost numbers (D5) | More preregs as directions mature; deck skeleton |
| Tue 9 | Offline dry run of `demo.sh` | Dashboard wired to `demo.sh` | Deck v1; read early confirmatory rows only per prereg |
| Wed 10 | Record fallbacks (2 T4-h) | Fetch results; figures v2 | Analyses as preregistered; WORKLOG verdicts |
| Thu 11 | Fix demo bugs only | Final figures + table | Deck v2 with every direction's outcome (wins and honest negatives); Q&A |
| Fri 12 | Code freeze, tag | Dashboard freeze | Paper/report PDF (no arXiv, rule 4); Lean STATUS final |
| Sat 13 | Full dress rehearsal (all three), offline, timed | | |
| Sun 14 | Buffer; images + recordings on USB | Buffer | Buffer; Q&A rehearsal |
| Mon 15 | Finals | | |

**Floor rule:** if M4 or `demo.sh` is not green by Tue 9 evening, C pauses the research directions and joins A.
