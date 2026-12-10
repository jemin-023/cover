# Prompt for Opus: find where COVER fails and research fixes (written 2026-12-06)

Paste everything below the line into a fresh Opus session opened at the repo root `D:\iitb`, with branch
`research/b-workstream-2026-12-05` checked out. `main` does not have the `research/` folder or the D1/D4/B work.

---

You are a research lead joining the COVER project, a federated LoRA fine-tuning system for the Techfest IIT Bombay
hackathon (Theme 1 / Problem 1, "Cheap fine-tuning across weak, scattered devices"). Finals are **15–18 Dec 2026**.
Today is **6 Dec 2026**. The team has done many rounds of research. Your job is to find the **gaps, flaws and regimes
where COVER does poorly or would do poorly**, check each one with the cheapest honest test, and propose fixes. The
result is a ranked register and a research plan the team can act on.

## 0. The two questions, kept apart

Answer both. They need different fixes, so keep them separate throughout.

- **(A) Evidence weaknesses.** Where the *claims* are weaker than they look. Examples: untuned baselines, missing seeds,
  mislabelled bounds, metrics that do not measure what they claim, missing provenance, confounded world design.
- **(B) Method weaknesses.** Regimes where the *method itself* does worse than a reasonable alternative, or would do
  worse in deployment. This covers regimes that were never tested.

For (B), the most valuable output is a **failure-regime map**: conditions, predicted outcome for COVER against the
best baseline, why, and how confident you are.

## 1. Binding project rules (from `agent.md`; read it and `CLAUDE.md` first)

- **Lean.** No new derivation is called proved until its Lean proof builds. Until then label it
  **[derived, Lean pending]**. Lean files go under `lean/Audit/`, with entries in `lean/Audit.lean`,
  `lean/Audit/Axioms.lean` and a row in `lean/STATUS.md`. Standard axioms only, no `sorry`/`admit`/`axiom`/`native_decide`.
  Probabilistic content: formalise the algebraic core, check the rest numerically, keep the script output, and say
  which part is which.
- **WORKLOG.** Log every experiment and derivation check in `WORKLOG.md`, newest first: tried → numbers → verdict → consequence.
- **Preregister** before any confirmatory run. Use fresh seeds only. Dev work uses seeds that are already used.
- **Framing.** Everything is part of **COVER** (COVER+DC, COVER+DC+PA). Code arm names may stay.
- **No GPU, Kaggle or d1 job without the user's explicit go-ahead.** Write GPU items as proposals with a cost in T4-hours.
- **No posting anywhere public** (finals rule 4: no prior publication). No arXiv before 18 Dec.
- Do not push, merge or edit other people's PRs. Create a new branch `research/failure-regimes-2026-12-06` **from
  `research/b-workstream-2026-12-05`, not from `main`** (main lacks most of the reading list). Commit your folder and
  the WORKLOG entry there at the end, and do not push.

## 2. Environment facts you cannot infer (checked 6 Dec on this Windows machine)

- Windows 11, Git Bash + PowerShell. Python `py -3` has **numpy 2.5.1 and scipy 1.18 only. No torch, no `.venv-lm`.**
  GPT-2 runs are not possible here. The RTX 4050 (6 GB) exists but has no torch environment.
- **No Lean toolchain** (`lake`/`lean` are not on PATH). Every derivation you write stays [derived, Lean pending].
  List the Lean cores you want, and Jemin builds them on Linux (`lean/chk.sh`, `lake build Audit`).
- `tools/memguard.sh` uses `systemd-run` and **does not work on Windows**. Keep CPU jobs small: numpy only, ≤ 4 GB,
  a few minutes each. Say in WORKLOG that memguard was unavailable.
- Run scripts as `py -3 -I <script> <args>`, as the workstream-B scripts do.
- Disk D: has about 53 GB free. Do not unpack large archives.
- Research runs that exist as rows (jsonl) can be re-analysed on CPU. The LM9 complete set is in
  `research/d1/lm9_res/lm9_wd0.jsonl` (574 rows). `code/results/lm/lm9_wd0.jsonl` is a *different*, S1-only file.

## 3. Read first, in this order (verify every number yourself; agent reports are self-reports)

1. `README.md`, `HANDOFF.md` (top blocks), `NEXT_STEPS.md`, `TODOS.md`, `agent.md`.
2. `00_problem/problem_statement.md`, `00_problem/PS_COVERAGE_AUDIT.md`, `PS_COVERAGE_REVIEW.md`, `PS_TEAM_PLAN.md`
   (directions D1–D13 and owners).
3. **Three earlier flaw hunts. Do not redo them.**
   - 3 Dec gap audit, on an unmerged branch. Read with
     `git show research/gap-audit-2026-12-03:research/2026-12-03_gap_audit/REPORT.md`, and the same for `eval.md`,
     `method.md`, `theory.md`, `priorart.md` (`git show --stat ed403ae` lists the files). It has 23 ranked gaps.
   - 28 Nov judging-panel review: `WORKLOG.md`, entry "2026-11-28 22:30".
   - 5 Dec workstream B: `research/2026-12-05_b_workstream/README.md`, `reports/COVER workstream B research.md`,
     `repo_evidence.md`, `scripts/*.out`.
4. D1 and D4 research: `research/REPORTS_D1_D4.md`, `research/d1/`, `research/d4/theory.md`, `research/d4/theory_budget.md`.
5. Method and theory: `03_design/algorithm_spec.md` (§3a, §3b robust trust region), `02_math/07_coverage_floor.md`,
   `02_math/08_consistency_and_DFC.md` (T1 tilt), `02_math/05_open_problems.md`, `02_math/12_strategic_clients.md`,
   `02_math/13_privacy_secagg.md`, `lean/STATUS.md`, `AUDIT_DISCREPANCIES.md` (§I).
6. Harness: `code/lm/fedlora.py` (header docstring = the setup), `code/lm/fedlora_dc.py` (`WSPEC` worlds),
   `code/lm/dc_arms.py` (arms, clip, `-rtr`), `code/lm/fedlora_inf.py` (influence). Results: `code/results/lm/*_analysis.txt`,
   `research/d1/lm9_res/lm9_analysis.txt`, `code/results/lm/lm10_analysis.txt`.
7. Flower and demo state: `code/fl/SPEC.md`, `code/fl/cover_fl/`, and `gh pr list --state all` / `gh issue view 4`.

Then check which items of the 3 Dec audit (§5 P0) and the B report (P0) have been done since. Many likely have not
(for example, the README status block is dated 28 Nov). Report this as a table: item, status (done / partly / open), evidence.

## 4. State snapshot (a starting point; confirm each number against the cited file)

**Setup** (`code/lm/fedlora.py`): GPT-2 small, 5 clients, domains news/wiki/dialog/legal/code, train blocks
2000/800/600/400/200 × 128 tokens, local-step budgets 40/20/10/4/2, availability 1/.9/.8/.6/.5, mid-round crash rate
0/5/10/30/30 %. FFA-LoRA r = 8 on c_attn, attn.c_proj and mlp.c_proj (A frozen from a gradient sketch, B trained).
Local plain SGD, lr0 0.2 (fixed by a FedNova-only pilot). T = 40 rounds. Metric: per-client held-out CE in nats,
mean of the last 4 evals, F_π = uniform mean. Worlds (`WSPEC`): X ρ = 1 (client k = domain k), H ρ = 0.5, S1 IID,
Q (data-rich client 0 with 2400 blocks and the other four with 400 each, ρ = .5), QX (same sizes, ρ = 1),
L (X, plus weak client 4 (code) leaves for good at round int(0.375·T) = 15 and stays in the F_π metric;
`fedlora_dc.py` lines 42–60).

**Method.** COVER = weak devices (clients 3 and 4) spend their budget on fewer *full-depth* steps instead of top-2-layer
steps, FedNova-uniform per-block aggregation, tuned heavy-ball server step. The arm the evidence supports is
**SAFE2 = `COVER-rtr2-r0-clip`** (median report clip + robust server trust region), deployed plain or with
**PP2** (polynomial iterate averaging).

**Settled wins** (preregistered):
- X vs tuned FedNova-clip: LM3 −0.145 (19/20); LM6 at T = 120 −0.216; LM9 P2-X −0.165 (20/20).
- vs **untuned** FedAvg-n: LM9 P4-X −0.470 (20/20); LM10 QX −0.524 (20/20).
- LM10 dominance: data-rich client's pull ρ_0 is 0.29–0.35 under COVER, about 2.9 under FedAvg-n.
- SAFE2 had 0 blow-ups in 80 LM9 runs (one-sided 95 % bound < 13.9 % per world).

**Known weaknesses: do not rediscover these. Build on them, re-rank them, or show one is wrong.**

| # | Weakness | Source |
|---|---|---|
| K1 | FedAvg-n never tuned (η_s = 1, β = 0); best-stored-mark stopping still leaves −0.345 in X, but that mark is round 10 in 18/20 seeds, so not an upper bound | B report D7; `b6_oracle_baselines.out` |
| K2 | Cost when devices are alike: +0.016 to +0.028 at T = 40 in H and S1 (0/20 wins); vs FedAvg-n in Q +0.005 (5/20) | LM4, LM9, `lm10_analysis.txt` |
| K3 | Worst client (wiki) not lifted: L +2.5 % ppl vs FedNova, 0/20 | B report D11 |
| K4 | Data-rich client gets almost nothing: QX G_0 ≈ 0.001 under COVER; weights scale like 1/steps (A_k = w_k·τ_eff/i_k) | LM10; 3 Dec audit #3 |
| K5 | Stability not fully closed: LM9 P1-X fails (X seed 175, late transient); P4-L missing one FedAvg-n seed; Q leg never ran; pre-SAFE2 pooled X mean −0.015 with 11/60 blow-ups | `research/d1/lm9_res/lm9_analysis.txt`; 3 Dec audit #1 |
| K6 | Influence metric: update share ≈ squared-norm share; dashboard pull flags COVER's weak clients in 100 % of runs (clip envelope 2.3–2.5); share does not track benefit | B report D3; 3 Dec audit #5 |
| K7 | Weak devices upload ×6 per report (+26 % per run), activation memory ×1.9; round time not neutral when rounds are short | B report D5, D6 |
| K8 | World design is COVER's best case: data size, steps, availability, crashes are rank-aligned, and the weak devices hold unique domains. No REV (data-rich = weakest) world on GPT-2 | 3 Dec audit #15; `02_math/05` item 14 |
| K9 | Theory–experiment gap: coverage floor (Thm 7.1) is Lean pending; its separability test has no power; T1 premises violated on GPT-2 (lr·h up to 13.8) | 3 Dec audit #8–#10; `lean/STATUS.md` |
| K10 | Scale: only N = 5, full participation; TinyLlama 2 exploratory seeds; SCALE2 (seeds 210–215) complete on Kaggle but not fetched; TinyLlama lr never swept | B report D9 |
| K11 | Novelty: depth-as-dominance is FedRA prior art; no FedRA-style random-layer baseline | 3 Dec audit #7 |
| K12 | Provenance: rows lack device/precision/commit; two `lm9_wd0.jsonl`; fp16 and bf16 disagree on the same seed (2.907 vs 2.872); 41 uncorrected tests | B report D13 |
| K13 | Demo: final arm not in Flower (M4, issue #4); PR #15 (dropout + rejoin) CI red; every client's shard is baked into every image; weak demo devices round to 0 steps in about 30 % of rounds | `PS_COVERAGE_REVIEW.md`; 3 Dec audit #21 |
| K14 | Strong-client dropout never tested; partial work used only for simulated crashes; the 2×median clip is vacuous with ≤ 2 reporters | 3 Dec audit #16; D1 |

**Already tried and dropped: do not re-propose unless you have a new reason.** COVER+DC / EB-DFC (fails on GPT-2),
async/FedBuff (preregistered FAIL on the small net), CHORUS, IPW/DR/OFS, server Adam, the batched engine, the LM8 trust
region (not adopted), TRC (D1: no gain after PP2), token subsampling, second-moment sketch, same-round shrinkage (D4),
depth rotation (≤ 42 % more steps, no memory saving).

**Directions with no research report yet:** D2 (dropout/churn method), D8 (alike-world cost), D10 (privacy leakage),
D12 (theory that predicts the measurements). These are the least-explored parts of the PS.

## 5. What to do

### Phase 1 (about 1 h): verify and re-rank
Confirm the snapshot and the K-table against the files. Fix anything wrong. Mark what has changed since 3 Dec.
Produce a single **deduplicated** weakness list that merges the three earlier hunts.

### Phase 2 (main work): failure-regime map
For each regime below, and any you add, **write the prediction before you test**: COVER vs the best baseline
(better / tie / worse), the mechanism, and your confidence. Then run the cheapest test that could prove you wrong:
- CPU re-analysis of existing rows;
- the M0 quadratic simulator (`swarm/`);
- the small net (`code/smallnet.py`, `code/harness.py`, `code/kill/`);
- a new numpy toy.
Use used seeds or a new toy-seed block (see §6). Keep every script and its output under your folder.

**Transfer-risk rule (binding for this task).** In this repo, cheap proxies have repeatedly failed to transfer to
GPT-2: COVER+DC passed M0 and failed on GPT-2; T1's premises break on GPT-2; the quadratic model is quantitatively off
(lr·h ≫ 2, `NEXT_STEPS.md`). So:
- tag every result with its scope: **[M0 only]**, **[small net only]**, **[toy only]** or **[existing GPT-2 rows]**;
- in each regime note, state the proxy's known transfer record for that mechanism;
- state the GPT-2 outcome as a prediction marked **[untested on GPT-2]** until a GPU run exists;
- a proxy can falsify a theory claim or show a mechanism is possible. It cannot establish a GPT-2 result. Never write
  "COVER loses in regime R" from a proxy alone.

Regimes to test, from most to least likely to embarrass the project in front of judges:

1. **REV / permuted worlds.** The data-rich client is also the weakest device. Also: budgets permuted so weak devices
   hold common domains, and domain rotation. Does COVER's gain vanish or reverse when compute weakness is not aligned
   with domain uniqueness? On the small net, step normalisation made the worst client worse in REV (`02_math/05` item 14).
2. **Smaller, sourced compute spread.** The literature reports about 10×, not the harness's 28×. Use Prop 7.3's
   crossover (`Algebra1.crossover_general`) to predict at which spread COVER stops beating top-only, then check on M0
   and the small net.
3. **Malicious or faulty weak client under SAFE2.** COVER gives weak devices full-depth reach, and the clip envelope
   allows pull up to about 2.3–2.5. What can one weak client do (scaled report, sign flip, targeted drift) against
   SAFE2 compared with FedNova-clip? The strategic work (`02_math/12`) covered DQ self-reports, not this.
4. **Correlated and adversarial dropout.** Both weak devices drop together. Strong-client dropout. Rounds with ≤ 2
   reporters, where the clip is vacuous. Rejoin after a long absence with a stale state. A late-joining new client
   (cold start).
5. **Local AdamW instead of SGD.** Most deployments use it. `02_math/05` item 13 says Adam erases update magnitudes.
   What happens to FedNova-uniform normalisation and to the trust region?
6. **Standard LoRA (A trainable) and heterogeneous ranks.** Does COVER's coverage argument survive when A moves?
   (open problem 10).
7. **Many clients with partial participation:** N = 20–100, K = 5 sampled per round, Dirichlet within-domain splits.
   Does the median clip and trust region still behave? Does per-block coverage still matter when many strong clients
   cover every block?
8. **Long horizon and over-fitting.** T ≥ 120 in S1 and L. Small clients (200 blocks) may over-fit at full depth. Is
   the alike-world cost transient (H says yes) or persistent (S1 never tested at T = 120)?
9. **Bandwidth-bound and memory-bound devices.** Short rounds with ×6 upload. Devices that cannot fit full-depth
   activations (COVER-B from D4 is the candidate fix). When does top-only become the right choice?
10. **Privacy.** Do full-depth updates from tiny weak-client datasets leak more (membership or reconstruction from
    LoRA-B)? Is the robust trust region / median clip compatible with secure aggregation, given that it needs
    per-client report norms? (`02_math/13` covers SecAgg without the clip.)
11. **Hyperparameter fragility.** COVER's server step is an edge pick (3 Dec audit #13). The local lr is FedNova's.
    How sensitive is the X win to both? What is COVER's own tuning budget compared with the baselines'?
12. **Metric dependence.** Does the win hold for the n-weighted objective, for worst-client CE, and for a generation
    or task metric? Does choosing uniform π hide a cost that a data-proportional user would see?

Add any regime you find in the code or literature that is missing here. A short literature check per regime is
welcome. Tag each source as [abs], [abs+text] or [search], as workstream B did, and spot-check arXiv IDs.

### Phase 3: fixes
For each confirmed or likely weakness, propose the smallest fix:
- an evidence fix (wording, analysis, a missing baseline);
- a method fix (an algorithm change, with a dev test on CPU);
- or a scope statement ("COVER is for regime R; outside R use X").

Prefer fixes that also tighten the theory. Example: equal step counts with compute spent on batch size removes the
1/steps amplification at its source (`02_math/08` §2.3). For every new formula, write the Lean core statement you
would want (Lean statement, hypotheses), and label the claim [derived, Lean pending].

## 6. Seeds, compute and time

- **Seeds.** Used: GPT-2 and small net 0–215, small net 300–359, D4 400–499, toy 1000–1999, M0 blocks 6100, 7300
  and 7400; M0 block 7500 is reserved (`HANDOFF.md` seed registry, `NEXT_STEPS.md`). **Conflict:** D1 proposed
  216–235 (`NEXT_STEPS.md`) and workstream B proposed 216–254 for C0–C6. Do **not** claim seeds. In your report,
  propose a non-overlapping block for each GPU proposal (for example 500+) and a toy block (for example 2000+), and
  flag the 216+ conflict for the user to resolve.
- **Time box.** The finals are 9 days away, and the demo comes first (`PS_TEAM_PLAN.md` floor rule: M4 and `demo.sh`
  green by Tue 9 Dec). Split every recommendation into:
  - **before finals:** CPU only, or ≤ 2 T4-h, and it changes what a judge sees or hears;
  - **after finals:** everything else.
- **GPU budget context.** Free Kaggle T4 quota on three accounts (about 30 h each per week, often queued), d1 (RTX A400)
  when the user allows it, and the laptop RTX 4050. GPT-2 run ≈ 0.1 T4-h; TinyLlama run ≈ 1.0 T4-h. Workstream B
  already proposed C0–C6 (36.1 T4-h; must-do 13.6). Say how your proposals overlap with or replace those.

## 7. Deliverables (in `research/2026-12-06_failure_regimes/`)

1. `REPORT.md`, the synthesis:
   - executive summary of 10 bullets or fewer;
   - the deduplicated weakness list with done/open status;
   - the failure-regime map;
   - the ranked register;
   - the fix plan;
   - open decisions for the team.
2. **Ranked register** (a table in `REPORT.md` and as `register.csv`). One row per item, with these columns:
   - id; title;
   - type: A (evidence) or B (method);
   - PS phrase hit and rubric criterion (Understanding 20, Soundness 25, Innovation 20, Clarity 10, Rigor 15, Team 10);
   - evidence (file:line or script output);
   - prediction written before the test, then the test result;
   - severity (H/M/L) and likelihood a judge asks;
   - proposed fix; cost (CPU-h or T4-h);
   - before or after finals;
   - Lean core needed / numeric only.
3. `regimes/` with one short note per regime tested: prediction, test, numbers, verdict, consequence.
4. `scripts/` with every script and its kept `.out` output. Each script reruns with `py -3 -I scripts/<name>.py .`.
5. `prereg_drafts/`: a draft preregistration for each GPU proposal you recommend. Include arms, worlds, seeds
   (proposed, not claimed), pass rules with the multiplicity plan, estimands, and cost. **Do not freeze or launch.**
6. `lean_wishlist.md`: each new derivation, its proposed Lean statement, its hypotheses, and which part is numeric only.
7. `judge_QA.md`: the 15 hardest questions a judge could ask given your findings, each with an honest one-to-three-line
   answer backed by evidence.
8. A WORKLOG entry at the top of `WORKLOG.md`, in the house format.

**Minimum deliverable if time runs short:** Phase 1, regimes 1–4 with their notes, `register.csv` and `judge_QA.md`.
Everything else is optional. Finish the minimum before you widen the scope.

## 8. Quality bar

- Every number traces to a file or a kept script output. Never paste a number from memory or from an earlier report
  without re-checking it.
- Negative results are results. If a regime shows COVER losing, say so plainly, and say whether it matters for the PS.
- No word "proved" without a Lean row. No "significant" without the test and multiplicity stated. Report wins as k/n
  with exact Clopper-Pearson intervals; label one-sided bounds as one-sided.
- Never pair runs across devices or precisions.
- Prefer one decisive cheap test over many weak ones. If a test has no power to detect the effect, say so; that was
  the flaw in the separability check.
- Keep the report readable for the three team members: short sentences, a table per finding, no padding.

Start with Phase 1. When it is done, post the deduplicated weakness list and your top 5 regime predictions before
starting Phase 2, so the user can redirect you.
