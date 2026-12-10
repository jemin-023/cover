# PS coverage review: Theme 1 / Problem 1, state on 2026-12-04, plan to the 15-18 Dec finals

Read-only review. Builds on `00_problem/PS_COVERAGE_AUDIT.md` (28 Nov) and adds what changed after that: LM10 passed, LM9
mostly ran on d1 but has not been fetched, SCALE2 finished on Kaggle but has not been fetched, and the Flower PRs.
Sources: `Perceptron_Hackathon_by_optive_PS.pdf`, `00_problem/problem_statement.md`, `HANDOFF.md`, `TODOS.md`, `WORKLOG.md`
(newest entry 30 Nov), `code/results/lm/lm10_analysis.txt`, `code/results/lm/prereg_lm9.md`, `lean/STATUS.md`,
`updates/2026-12-01_midway_report.md`, GitHub PRs and issues. I also checked live status read-only: d1 `lm9_wd0.jsonl`
row counts and the Kaggle status of `alibabawan/iitb-lm-scale2`.

Grades: **COVERED** means there is evidence I could put in front of a judge today. **PARTIAL** means there is a hole a
judge can find. **MISSING** means not done.

---

## 0. Facts that changed since the 28 Nov audit

1. **LM10 passed every primary rule** (seeds 190-209, preregistered). In world QX, COVER-rtr2-r0-clip beat FedAvg-n by
   −0.524 nats (20/20). The data-rich client's pull rho_0 was 0.29-0.35 under COVER and 2.9 under FedAvg-n. In the QX
   leave-one-out test, FedAvg-n gets better when client 0 is removed and COVER does not. This is our best answer to
   "naive averaging" and "quietly dominate".
2. **LM9 has almost all its data, but it sits on d1 and has not been fetched or analysed.** Rows on d1 (`lm9_wd0.jsonl`,
   574 rows, checked today): X 12 seeds × 8 arms (the other 8 seeds are local in `lm9_wk*.jsonl`, so 20/20), H 20/20,
   L 20/20 except **FedAvg-n and FedAvg-n+PP2 at 19/20**, S1 20/20. Q never ran (the job stopped after L on 2 Dec at
   05:36). Under the prereg rule "every arm complete on all 20 seeds of X, H and L, or the rules of that world FAIL",
   **P4-L fails unless the one missing FedAvg-n L seed is rerun.** The prereg allows that: same seed, no new seeds.
   About 20 GPU-minutes.
3. **SCALE2 (TinyLlama, seeds 210-215) shows COMPLETE on `alibabawan/iitb-lm-scale2`, and its output has not been
   fetched.** `analyze_scale2.py` still has to be written before anyone reads the rows (prereg rule).
4. **Flower:** M4 (#4, the final method COVER-rtr2-r0-clip in Flower) is **still open and unassigned**. PR #15
   (fast dropout + rejoin) is open and its CI is red (GitHub Actions billing). PR #17 (M6 influence ledger and per-client
   cost fields) is a draft. Dashboard v1 (Tarun) is not merged; `code/fl/docker/dashboard.py` is a placeholder. The
   documented demo command still compares **FedAvg-n vs COVER-clip**, which is the unstable arm, not the final one.
5. **No deck exists in the repo.** The newest paper draft is `ROUND2/COVER_Submission_v5.tex` (22 Nov), which is out of
   date. The midway report still has an empty `[LM9: …]` slot. Check whether the team leader submitted it on 1 Dec.
6. There have been no commits since 30 Nov, and the 30 Nov WORKLOG entry is the newest.

---

## 1. The PS, quoted and split into atomic requirements

> **Cheap Fine-Tuning Across Weak, Scattered Devices.** *Context:* Organizations often want to specialize a shared model
> using data that lives on many different machines without moving the raw data anywhere. *Challenge:* Build a
> lightweight fine-tuning scheme where even low-power devices can meaningfully contribute updates to a shared model,
> training stays stable even when devices drop out mid-run, and one data-rich device can't quietly dominate the result.
> *Starter resources:* HuggingFace PEFT (LoRA) + an open federated learning framework (e.g. Flower), applied to a small
> open model (GPT-2 or TinyLlama scale). *Minimum viable:* Simulate 3–5 nodes with different data splits and compute
> budgets; Show the shared model converges despite the heterogeneity. *Stretch goals:* Simulate node dropout
> mid-training; Compare a smarter aggregation strategy against naive averaging.

Finals rule: "Teams must bring a working code / prototype demonstrating their Minimum Viable scope (and any stretch goals
attempted) … an actual functioning build to present and demo to the judges." Rule 4: the solution must be "original and
not protected by … publications".

Title words: **"Cheap"** maps to H1/MV3, **"Weak"** to H2/H3, **"Scattered"** to C2/C3.

| ID | PS words | Evidence in the repo | Grade | Hole |
|---|---|---|---|---|
| C1 | "specialize a **shared model**" | One global LoRA adapter on GPT-2 small, `code/lm/fedlora.py`, `code/fl/cover_fl/` | COVERED | none |
| C2 | "data that lives on **many different machines**" | 5 clients, each with its own shard. Compose demo: 1 server + 5 SuperNodes in separate containers (PR #14, `code/fl/docker/docker-compose.yml`) | COVERED (simulated) | Containers on one host. Say so; it is fine for the MV |
| C3 | "**without moving the raw data anywhere**" | Only LoRA-B leaves a client (by construction). SecAgg result on M0 (`02_math/13`, Lean `Privacy`) | PARTIAL | `Dockerfile.cpu` bakes every shard into every image, so a judge can open a client container and find the other clients' data. Mount only the client's own shard per container (a small Compose change), plus one slide on "what leaves the device" |
| H1 | "**lightweight** fine-tuning" / "**Cheap**" | FFA-LoRA, B only. `code/results/lm/bench_cost.jsonl` has FLOP and memory measurements. PR #17 adds per-client cost fields | PARTIAL | No number on screen for trainable params, bytes per round or client peak RAM. Merge #17 or print these 3 numbers once and put them on a slide |
| H2 | "**even low-power devices**" | Local-step budgets 40/20/10/4/2. Compose has CPU/memory limits per container. PR #16 demo profile shows the heterogeneity | PARTIAL | Weakness is mostly a step count. Show each node's wall time and peak memory in the demo |
| H3 | "can **meaningfully contribute updates**" | LM3: weak clients −0.387 vs FedNova-clip, 20/20 (world X). LM10 per-client gains g_k > 0 for all clients in Q | COVERED (GPT-2) / PARTIAL (demo) | No demo panel showing the weak node's own loss under COVER vs FedAvg |
| H4 | "**training stays stable**" | LM7/LM8 blow-ups (6/20, 3/20) led to the robust trust region (`-rtr2-r0`, Lean `Audit/RobustTR.lean`). LM9 X (8 local seeds) has no blow-ups; S1 P1/P3 pass; LM10 has 0 D1 for COVER in Q and QX; TinyLlama confirms it stabilises (exploratory) | PARTIAL, probably closable for free | **The LM9 P1-X/P1-H verdict sits unfetched on d1.** This is the biggest open risk in the 25 % criterion, and the data already exists |
| H5 | "**even when devices drop out mid-run**" | Harness: availability 1-0.5, mid-round crashes 0-30 %, departure world L. LM7 L −0.124 vs FedNova (8/10). LM9 L is 20 seeds (unfetched). Flower M3 failure injection | PARTIAL | P4-L needs the 1 missing seed. Live container kill: PR #15 (fast dropout + rejoin) merged on main (`189572e`); live dropout check on current main not yet run. DR1 GPT-2 test run (n = 4, 2026-12-10, `research/2026-12-09_dropout/REPORT.md`): a strong-device outage, the strongest device leaving and rejoining are stable, PP2 cost ≤ 0.012. Churn and mass strong departure fail R1 on the raw iterate (CH 2/4 at eval marks, likely 4/4 by per-round traces; DM 1/4); COVER still beats both baselines 24/24 |
| H6 | "**one data-rich device can't quietly dominate**" | LM10 (preregistered): rho_0 0.35/0.29 vs 2.93/2.91 for FedAvg-n; G_0 −0.96; QX leave-one-out. "Quietly" = influence made explicit: per-client w_k, clip factors c_k and shares are logged | COVERED (GPT-2) / PARTIAL (demo) | (a) The influence ledger is not in the demo (PR #17 draft, no dashboard). (b) Judges will ask about the other side: COVER gives the data-rich client **0.35×** an equal share, and in Q it costs +0.005 F vs FedAvg-n. Prepare the answer: the PS target is equal standing, every client keeps g_k > 0, and the cost is small when the data-rich client is on-domain |
| S1 | "**HuggingFace PEFT (LoRA)**" | peft in `fedlora.py` and `cover_fl` | COVERED | none |
| S2 | "**open federated learning framework (e.g. Flower)**" | `cover_fl/flower_apps.py` (ServerApp/ClientApp), `flwr_app/`, 33 tests, Linux and Windows CI, Docker | PARTIAL | **The final method (rtr2-r0-clip) is not in Flower (M4 #4 open).** As it stands, the demo would run an arm we know is unstable |
| S3 | "**small open model (GPT-2 or TinyLlama scale)**" | About 1500 GPT-2 runs. TinyLlama exploratory run (2 seeds) plus SCALE2 preregistered (complete, unfetched) | COVERED (GPT-2); TinyLlama pending fetch | Fetch SCALE2. Having both named models is a visible plus |
| MV1 | "**Simulate 3–5 nodes**" | 5 nodes | COVERED | none |
| MV2 | "with **different data splits**" | Worlds X, H, S1, Q, QX, L | COVERED | none |
| MV3 | "and **compute budgets**" | Step budgets, depth for top-only arms, container CPU limits | PARTIAL | Same as H2: show it on screen |
| MV4 | "**Show the shared model converges despite the heterogeneity**" | Final-loss tables for LM3-LM10. `cover_fl.compare` writes `compare.png` (tiny profile) | PARTIAL | **There is no convergence figure** (loss vs round, mean ± band over seeds, global and per node, per world). That is the literal MV deliverable. The per-eval losses are in the jsonl rows, so this is a plotting job with no GPU |
| SG1 | "**Simulate node dropout mid-training**" | See H5 | PARTIAL | See H5 |
| SG2 | "**Compare a smarter aggregation strategy against naive averaging**" | LM10 A-QX −0.524 (20/20, preregistered). LM9 P4-X/P4-L (X 8 seeds: −0.405, 8/8; full data unfetched). Flower `compare` runs FedAvg-n vs COVER | COVERED (LM10) / PARTIAL (LM9 and demo) | The demo needs the final arm (M4). Disclose that COVER is about +0.03 worse than FedAvg-n in S1 (IID) and Q |
| F1-F3 | "working code / prototype … MV (and stretch goals attempted) … functioning build … demo" | Compose "federation in a box" (tiny/demo profile), Docker images with weights baked in | PARTIAL | No one-command stage script, no dashboard, no recorded full-profile fallback, M4 missing, PR #15 unmerged |
| F4 | Midway report, 1 Dec | `updates/2026-12-01_midway_report.md` | Unknown (`[LM9]` slot empty in the repo) | Confirm it was submitted. Not scored |
| F6 | Rule 4: no publications | Nothing posted | COVERED | Do not post to arXiv before 18 Dec |

### Rubric view (Round-1 weights; assume the finals use the same)

| Criterion | Now | Main lever before 15 Dec |
|---|---|---|
| Understanding 20 % | strong | One crux slide: coverage floor + "quiet" channels |
| Soundness 25 % | weakest | LM9 verdict (stability), M4 in Flower, a demo that does not blow up |
| Innovation 20 % | medium-good | Coverage allocation + robust TR + influence audit; Lean-checked cores. The coverage floor (Thm 7.1) is still **[derived, Lean pending]**: it must not be called "proved" |
| Clarity 10 % | medium | One name on stage (COVER = COVER-rtr2-r0-clip), one slide per PS phrase, a dashboard |
| Rigor 15 % | good after LM10 | LM9 + LM10 + SCALE2 in one table, preregistered, paired, vs FedAvg-n **and** FedNova |
| Team fit 10 % | fine if shown | Milestone slide (M1-M6, who did what) |

---

## 2. Gaps ranked by marks at stake against effort

| # | Gap (PS words) | Marks at stake | Effort | Compute |
|---|---|---|---|---|
| 1 | **Fetch and analyse LM9**, after rerunning the 1 missing FedAvg-n(+PP2) L seed (H4 "stable", H5, SG2) | Very high (25 % + 15 %) | 2-3 h | ~20 GPU-min (d1 or Kaggle) |
| 2 | **Fetch SCALE2**, write `analyze_scale2.py` first (S3, generality) | Medium | 2 h | 0 |
| 3 | **M4: final arm in Flower**, so the demo runs COVER-rtr2-r0-clip vs FedAvg-n (S2, SG2, F1) | Very high (the demo is the finals) | 1-1.5 days | CPU / tiny |
| 4 | **Convergence figure** from existing jsonl (MV4, the literal MV deliverable) | High | 0.5 day | 0 |
| 5 | **Stage demo**: one command, dashboard (or a minimal matplotlib/rich live view as a fallback), live kill with PR #15, influence ledger with PR #17, recorded full-profile run as fallback (F1-F3, H3, H5, H6) | Very high | 3-4 days, team | some GPU for the recording |
| 6 | Per-container own-shard mounts + "what leaves the device" slide (C3) | Medium-low, but an easy judge question | 2 h | 0 |
| 7 | Cost numbers (params, bytes per round, peak RAM, wall time per node) on a slide and in the demo (H1, H2, MV3) | Medium | 0.5 day | 0 |
| 8 | Deck + talk + Q&A (data-rich client under-weighted? S1 cost? why not FedProx/FedAdam? Lean scope?) | High (clarity + every criterion) | 2 days | 0 |
| 9 | Lean core of the coverage floor (Gaussian-conditioning / Schur-complement algebra), so the headline idea has a Lean-checked core and a numerically checked rest | Medium (innovation, credibility with IITB professors) | 1 day, can fail | 0 (Lean build under memguard) |
| 10 | Extra baselines (FedProx, trimmed mean, FedAdam) on GPT-2 | Low-medium | 1 day + ~10 T4-h | Kaggle quota |
| 11 | Fixing the +0.025 IID cost / Step-0 gate | Low | open-ended | lots |
| 12 | LM9 Q leg (secondary) | Low | 0 attention | ~12 GPU-h |

Do not start before the finals: new methods (DC, async, privacy extensions), mechanism tests of T1 / the floor on GPT-2,
or any new preregistered campaign beyond the LM9 repair. Their expected marks per hour are far below items 1-8.

---

## 3. Recommendation (one direction)

> **Superseded (user feedback, 4 Dec):** the research direction and the schedule are now in `PS_TEAM_PLAN.md`. It sets up
> three workstreams and 13 research directions, each assigned to one workstream. The demo floor below still applies.

**Stop doing research. Spend the next 11 days turning the evidence we already have into a stable live demo, and do just
one small theory item.** The open questions are already answered by data we have not read (LM9, SCALE2). The marks
at stake are the 25 % soundness and the demo, and both depend on the Flower build, not on new science. The single
research-type item worth doing is the Lean-checked algebraic core of the coverage floor (gap 9), and only after M4 is
green. Until then it stays "[derived, Lean pending]".

If the rented GPU arrives, use it for exactly two things: the recorded full-profile demo runs (X, L, QX; COVER vs FedAvg-n,
3 seeds each), and the missing LM9 seed if d1 is not available. Do not open new campaigns.

### Day-by-day outline (Thu 4 Dec to Mon 15 Dec)

| Day | Work | Owner (suggested) |
|---|---|---|
| **Thu 4** | Rerun the missing LM9 L FedAvg-n(+PP2) seed on d1 (same seed, prereg allows it). Fetch `lm9_wd0.jsonl` + log into a new empty dir. Fetch the SCALE2 output (`kaggle-acct3 kernels output alibabawan/iitb-lm-scale2`). Write `analyze_scale2.py` before opening the rows. WORKLOG | Jemin |
| **Fri 5** | `analyze_lm9.py`, then the verdict as preregistered (honest if any rule fails; if P1 fails, the demo uses the most stable arm and the deck reports the trade-off). SCALE2 verdict. Update README "Settled", HANDOFF. Start the M4 test file `code/fl/tests/test_m4_final.py` + SPEC section | Jemin; Surabhi starts M4 |
| **Sat 6** | M4 implementation (rtr2-r0-clip + PP2 in `cover_fl`), in-process vs Flower equivalence test. Fix CI billing or run the tests locally under memguard / on d1. Rebase and merge PR #15 (dropout + rejoin) | Surabhi + Jemin review |
| **Sun 7** | Convergence figure script from existing jsonl (LM9 X/H/S1/L, LM10 QX): global + per-node loss vs round, mean ± band, COVER vs FedNova vs FedAvg-n. One results table: LM9 + LM10 + SCALE2 | Jemin |
| **Mon 8** | Merge PR #17 (influence ledger + cost fields). Own-shard mounts in Compose. Print the cost numbers (params, bytes per round, RAM, wall time per node). Dashboard v1 reads `events.py` (Tarun); fallback is a terminal/matplotlib live view | Surabhi / Tarun |
| **Tue 9** | End-to-end stage script: `docker compose up` → 5 heterogeneous nodes → kill node 4 mid-run → rejoin → COVER vs FedAvg-n side by side, influence panel. Rehearse offline (no network) | team |
| **Wed 10** | Record the full-profile fallback runs (GPU rental / d1 / Kaggle: X, L, QX × 3 seeds × 2 arms, ~2 T4-h). Start the Lean coverage-floor core (`lean/Audit/CoverageFloor.lean`), only if M4 and the demo are green | Jemin |
| **Thu 11** | Deck v1: crux, method, one slide per PS phrase (C1-SG2 above), results table, Lean scope (what is proved and what is derived), team/milestones. Finish or drop the Lean item (STATUS row + Axioms if it builds; else keep "[derived, Lean pending]") | Jemin |
| **Fri 12** | Q&A prep (data-rich under-weighting, S1 cost, FedAvg-n "blow-up" in QX = drift to the off-domain client, why not FedProx, Lean scope, privacy). Deck v2. Freeze the code tag | team |
| **Sat 13** | Full dress rehearsal on the demo laptop, offline, timed. Fix only bugs | team |
| **Sun 14** | Buffer. Final paper/report PDF if required (no arXiv posting, rule 4). Pack the Docker images and the recordings onto a USB drive | team |
| **Mon 15** | Venue / finals start | team |

Constraints respected: the only GPU need before the finals is ~20 GPU-min (LM9 repair) + ~2 T4-h (demo recordings),
which fits the Kaggle weekly reset or d1. Any new derivation (the floor core) goes through `lean/chk.sh` and gets a
`lean/STATUS.md` row. All jobs run under `tools/memguard.sh`. Nothing is called proved without Lean.

---

## 4. Risks a judge will probe (prepare one-line answers)

- **"Your naive baseline blew up in QX."** LM10 flags D1 for FedAvg-n on 20/20 QX seeds, and G_0 = 0.59: naive FedAvg
  drifts to the off-domain data-rich client. That is the PS failure mode, not mis-tuning. FedAvg-n used server lr 1.0,
  momentum 0 (plain FedAvg). Show FedNova-clip (−0.160, 20/20) as the strong-baseline comparison too.
- **"COVER silences the data-rich client"** (rho_0 0.35). Every client keeps a positive gain in Q. The cost vs FedAvg-n in Q
  is +0.005 nats. Uniform π is a stated objective; a capped data-quantity weighting (DQ, Lean `DataQuantity`) is the
  option for orgs that want data-proportional standing.
- **"No gain when devices are alike."** About +0.016 to +0.028 in S1 at 40 rounds, ~0 at 120 rounds. Disclose it.
- **"Is it proved?"** Only what `lean/STATUS.md` lists. The coverage floor is derived and checked numerically, and its
  algebraic core is either Lean-checked (if gap 9 lands) or pending.
