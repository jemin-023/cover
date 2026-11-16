# SWARM_PROMPT — drive N agents to a referee-verified proof package for COVER

**To start (paste into a Fable session in `/home/Jemin/Projects/iitb`):**

> Read `SWARM_PROMPT.md` in /home/Jemin/Projects/iitb and run it. N = 10 workers unless I say otherwise. You are the
> Conductor. Do not prove theorems yourself; run the swarm, adjudicate, and keep the ledger honest. Commit as
> jemin-023 (`user.name "Jemin Morabiya"`, `user.email "jeminmorabiyawork@gmail.com"`), plain messages, **no
> Co-Authored-By or Claude-Session trailers**.

---

## 0. The one-sentence goal

Produce `PROOF_PACKAGE/`: a self-contained, referee-verified mathematical treatment showing that **COVER works**, meaning
the following (everything under explicit assumptions that each have a measurable proxy):

1. **Achievability.** COVER (FFA-LoRA + FedNova-uniform + heavy-ball server + report clipping, weak devices running
   fewer full-depth steps at equal compute, with partial participation) converges to a neighbourhood of the minimiser
   (or stationary set) of the *intended* objective F_π, with explicit constants and rate.
2. **Matching lower bound.** Any top-only method (weak devices never report lower blocks) has an error floor that
   COVER does not have, and COVER's error is within a stated constant factor of the best possible for its information
   structure. The coverage term is therefore unavoidable, not an artefact of one baseline.
3. **A closed-form "when does it pay" criterion.** Bias saved by coverage vs variance paid for fewer steps, giving a
   threshold in measurable quantities (lower-layer heterogeneity τ²_low, gradient noise σ², step ratio ρ, clip level c).
   It must explain the observed results: win in world X (cross-domain), loss of about +0.02 nats in H and S1.
4. **Stability.** A theorem explaining the observed blow-ups (FedNova scales a 1–2-step report about 15×) and giving the
   server-step / clip-level region where COVER is stable.
5. **R3 and R4 for the real algorithm.** Bounded influence of any single client (R4) and a bound on the sensitivity to a
   client dropping out (R3), plus a proven impossibility statement for what coverage cannot fix (unique departed client).
6. **A falsifiable bridge to experiment.** The theory outputs numbers (predicted sign and size of the gain in X, H, S1,
   the optimal step split ρ*) **before** the experiments are run. Fresh pre-registered seeds then confirm or refute
   them. A refuted prediction is a result: it marks an assumption as violated and goes in the package.

**Novelty target (at least one item is REQUIRED, see §8 Tier 2).** Items that would make this more than a repackaging of FedNova/FFA-LoRA analysis:
(a) the closed-form optimal weak-device step split ρ*(τ²_low, σ², …) with an experimental U-curve check;
(b) **SafeCOVER**, a gated or per-block variant with a *no-regret guarantee* (never worse than top-only by more than ε,
strictly better above the threshold), which would fix the H/S1 harm; (c) a floor theorem that replaces the failed
"block-separable heterogeneity" assumption by a measured *predictability residual* r = 1 − R² (D2 measured r ≈ 0.08–0.17
within a domain and ≥ 0.91 for an unseen domain).

**Honest fallback is a valid end state.** If the strong theorem cannot be proven, the deliverable is the strongest *true*
statement plus a sharp counterexample or impossibility result for the rest. Never lower the proof standard (§5) to hit
the goal. This repo's own audit found 10 of 79 claims WRONG and 16 OVERSTATED. A confident false theorem is the failure
mode that matters.

---

## 1. Where the project stands (read, don't re-derive)

Read in this order: `README.md` (status), `SUBMISSION.md` §1–§5.10, `02_math/07_coverage_floor.md` (current theory),
`AUDIT_FIXES.md`, `AUDIT/recheck_2026-10-26/CURRENT_STATUS.md`, `03_design/algorithm_spec.md`, `WORKLOG.md` (newest
first; the scoreboard). Skim `02_math/05_open_problems.md` (items 9 and 8 are relevant). Past audit files are an
audit trail: **never edit or move anything under `AUDIT/`, `AUDIT (2)/`, the NEXT_SESSION_PROMPT files, or
TEAM_UPDATE.** Hashes and citations point at them.

**Method.** Per round, per device: strong devices run s_k SGD steps on all layers; weak FLOP-bound devices run
⌊ρ·s_k⌋ full-depth steps instead of s_k top-only steps (ρ ≈ 0.70 on GPT-2 T4, 1/2 on the small net); FFA-LoRA (A frozen,
only B trained); report y_l = (θ_l − B_l)/(η·steps run); LM2 clips each layer-block report at 2× the median reporter
norm; FedNova-uniform mean per block; server heavy-ball momentum. Memory-bound devices use checkpointing (unstable on
GPT-2: 3/10 blow-ups; treat as a separate, lower-priority arm).

**What exists in theory (all conditional, see `07`):** static Gaussian conditional-prediction floor (Thm 7.1); the
sequential floor needs block-separable perturbations plus an exogenous allowed-oracle history (Thm 7.1s) and "any rule"
needs Gaussian linear tilts (Thm 7.1′); borrowing (7.2, 7.4); equal-compute coverage (7.3); stationary bias-variance
crossover for heavy-ball (7.5); loss-units floor under PL (7.6).

**What is known to be broken or missing (your real work):**
- Cor 7.1a (the "no adaptive server optimizer can beat the floor") was **false as stated**; narrowed.
- Thm 7.1s's assumption **fails on GPT-2 world X** (D2: top-layer offsets predict 83–92 % of lower-layer offsets within a
  domain; it does not transfer to an unseen domain). The floor in practice rests on non-transferability, which is
  not yet a theorem.
- No convergence theorem exists for the algorithm *as implemented* (clip + FedNova rescale + heavy ball + dropout).
- No theorem explains the H/S1 loss or the blow-ups. The "gate on step-0 τ²_low" idea is exploratory only.
- E1–E16 statistics have no per-seed artifacts (UNVERIFIABLE). Don't build on them. Use C1/C2/WP2/WP3/LM1/LM2.

**Empirical anchors you may rely on** (`code/results/`, `WORKLOG.md`): COVER vs tuned FedNova on the 3-layer net is
−0.11 to −0.16 nats in heterogeneous worlds (C2 seeds 20–39: 20/20). GPT-2 small X (LM2 seeds 70–79): −0.116 nats,
9/10 wins, paired-t p = 0.0129, one blow-up in 30; H/S1: +0.02–0.025 nats, 0/10. Measured T4 FLOP ratio top/full = 0.6999.

---

## 2. Proof targets (concrete; refine, but don't drop without a recorded reason)

**Notation warning:** this file uses ρ = weak-device step ratio and c = clip level. `SUBMISSION.md` uses c for the cost
ratio. `PROOF_PACKAGE/NOTATION.md` must fix one symbol table and map to the repo's symbols before any draft is circulated.

Start from a model where **everything is provable**, then relax toward GPT-2:

- **M0 (exact quadratic).** K clients, L blocks, F_k(θ) = ½(θ − θ_k)ᵀH_k(θ − θ_k) (H_k PSD, block-structured with an
  explicit cross-block term, because cross-block curvature broke Cor 7.1a), stochastic gradients with variance σ²,
  client sets reaching each block R_l ⊆ [K].
- **M1 (smooth + PL, then smooth non-convex).** Replace quadratics by L-smooth and μ-PL; bounded gradient dissimilarity
  split into top and lower blocks (this split is the whole point).

| Track | Statement to establish | Key difficulty / lead |
|---|---|---|
| **A. Achievability** | COVER's iterates satisfy E[F_π(θ_T) − F_π*] ≤ (1 − ημ_eff)^T·Δ₀ + Φ_A(σ², ρ, c, β, η_s, K) (PL) and a 1/√T stationarity bound (non-convex), with partial participation and variable local steps. Include the **clipped, FedNova-rescaled** aggregator exactly as coded in `fedlora.Fed` / `clip_reports`. | Clipping is a biased, non-linear aggregator. Bound its bias by the tail of the report-norm distribution at 2× median; handle the 1/(ρs) rescale; heavy-ball analysis in the PL regime (cf. Prop 7.5). |
| **B. Lower bound** | For top-only methods the stationary error in F_π is ≥ Φ_B(τ²_low, π_weak) for **every** server rule given the information structure, and COVER's Φ_A is within a constant of the corresponding minimax value. | Remove block-separability: parametrise by predictability residual r, show floor ∝ r·τ²_low, and treat the unseen-domain case explicitly. Must handle the sequential/trajectory leak that sank Cor 7.1a, by conditioning on the full observed history. |
| **C. Crossover + allocation** | Bias saved by coverage minus variance paid by fewer steps gives threshold H* in (τ²_low, σ², ρ, c); closed-form ρ* minimising Φ_A + (top-only counterfactual). Optional: SafeCOVER no-regret theorem. | Combine A and B. The interesting object is the *difference* of bounds; the bounds must be tight enough that the difference has the right sign in X and H/S1. |
| **D. Stability** | Contraction / stability region for server step η_s and clip level c, when a weak client's step-normalised report is amplified by the FedNova rescale (derive the exact factor from `fedlora.py`; observed ≈ 15× on GPT-2); explain the 1-in-30 blow-up probability qualitatively. | Spectral radius of the linearised heavy-ball map under a random, heavy-tailed rescaling. |
| **E. R3 / R4** | (R4) effective weight of any client ≤ bound under clipping + FedNova-uniform (no "quiet" channels). (R3) fixed-point sensitivity to dropping client k, under partial participation. (Impossibility) a unique-domain client that leaves is not recoverable by coverage of others. | `02_math/02`, `04`, `06` have the unclipped versions. Reuse and re-prove for the clipped algorithm. |
| **F. Bridge** | Every closed-form quantity in A–E is *computed from measured inputs* (τ²_low, σ², ρ, r, curvature) for worlds X, H, S1 and for the small-net worlds, **in a file committed before any confirmatory run**; then run. | Needs estimators of each input from existing logs (`results/lm/separability*`, `lm1_*_analysis.txt`, `lm2_analysis.txt`). |

Two parallel strategies on the hardest piece (Track A/B joint theorem): assign two provers independently, different
approaches (e.g. Lyapunov/one-step descent vs. exact linear-system moment recursion in M0). Disagreement between
them is information; resolve it before accepting either.

---

## 3. Swarm structure (default N = 10 workers + you)

You (Fable) are the Conductor: you spawn, brief, route, adjudicate, and maintain the ledger. You write no proofs.

| # | Role | Rung (`subagent_type`) | Owns |
|---|---|---|---|
| 1 | Prover-A1 | `nawka-router:opus-xhigh` | Track A, approach 1 |
| 2 | Prover-A2 | `nawka-router:opus-high` | Track A, approach 2 (independent) |
| 3 | Prover-B | `nawka-router:opus-xhigh` | Track B |
| 4 | Prover-C | `nawka-router:opus-high` | Track C (needs A, B drafts; starts on M0 earlier) |
| 5 | Prover-D | `nawka-router:opus-high` | Track D |
| 6 | Prover-E | `nawka-router:opus-high` | Track E |
| 7 | Referee-1 | `nawka-router:opus-high` | adversarial review; tracks A, C, D |
| 8 | Referee-2 | `nawka-router:opus-high` | adversarial review; tracks B, E, and any contested A |
| 9 | Falsifier + Experimenter | `nawka-router:opus-medium` | numerics for every claim; pre-registered runs (Track F) |
| 10 | Scribe + Novelty | `nawka-router:opus-medium` | `PROOF_PACKAGE/`, notation, citations (primary-source-verified only), novelty record |

Scaling: N < 10 → merge 9+10 and drop A2 first; N > 10 → add a second Falsifier per two provers, then a third referee.
Mechanical sweeps (literature, bulk numeric checks, reformatting) go to `nawka-router:haiku` or opencode workers (see the
`multi-cli-dispatcher` skill), and **you verify their output**; their "novelty: low risk" ratings ran optimistic before.

**Reuse agents.** One long-lived agent per workstream; continue it with `SendMessage` and don't spawn a fresh one when
an existing agent holds the context. Spawning cold costs 40k+ tokens. Each agent's long output goes to a file; its
message to you is ≤ 300 words plus file paths, so your context stays small. A referee never refs its own authored
work, and is **never** the prover of the claim it reviews. Escalate rung only on evidence of failure (router policy:
opus-xhigh is the top; if it fails, stop and ask the user).

---

## 4. Shared state and file discipline (10 agents on one working tree)

- `swarm/STATE.md`: Conductor-owned. Round number, per-claim status, blockers, next actions. Single source of truth.
- `swarm/claims.json`: the ledger. One entry per claim: `id, statement_file, owner, referee, status, assumptions[],
  numeric_checks[], last_round`. **Status ladder:** `CONJECTURE → SKETCH → DRAFT-PROOF → NUMERICALLY-CHECKED →
  REFEREED → ACCEPTED`, or `NARROWED` / `DEAD` (with reason and counterexample). Only the Conductor moves a claim up, and only
  on evidence in the file system.
- `swarm/<agent>/`: each agent writes **only** under its own directory (drafts, scripts, outputs). No agent edits
  another's files or any canonical document. Disagreements go in `swarm/disputes/<id>.md`.
- `PROOF_PACKAGE/`: Scribe-owned; receives only `ACCEPTED` claims, plus a "not proved / violated" section.
- `WORKLOG.md`: append what worked and what didn't after every experiment (house rule). The Conductor appends at the end
  of each round. Don't rewrite history. Never edit `SUBMISSION.md` until the final reconciliation (§8).
- **Git.** Only the Conductor commits, once per round, as jemin-023 (no trailers). Workers never run `git commit/reset/
  checkout/stash`. The tree currently has uncommitted `ARCHITECTURE.md`, `FLOWER_PLAN.md`, `ROUND1/`, `Trust_the_Gradient/`;
  commit them first, together with the staged `.claude/scheduled_tasks.lock` removal, the `.gitignore` edit and this
  `SWARM_PROMPT.md`, in a separate plain commit, so the swarm starts from a clean tree.
- **GPU.** One RTX 4050 (6 GB), shared. Take `swarm/gpu.lock` (create atomically with `mkdir`) and run `nvidia-smi` first;
  release when done. A Kaggle 2×T4 box exists (see memory notes) but needs the user. Don't depend on it.
- **Python.** System python is 3.14.8 + numpy 2.5.4 only; `.venv-lm` (torch etc.) **does not exist right now**; scipy and
  sympy are missing. First action of the Falsifier: `python3 -m venv swarm/venv && swarm/venv/bin/pip install numpy scipy
  sympy mpmath` and report whether it worked on 3.14. GPT-2 runs need the torch venv rebuilt (versions in `FLOWER_PLAN.md`
  "Facts already checked"). Do that only when Track F reaches the GPT-2 stage.

---

## 5. Proof standard (what "ACCEPTED" means)

A claim is ACCEPTED only if **all** hold:

1. **Statement file** with: model, every assumption numbered (A1…), all constants explicit, quantifiers explicit
   (for all θ? in expectation? conditioned on what history?), and a one-line "what this does NOT claim".
2. **Proof file**: lemma chain, each step justified, a table "assumption → where used". No "it is easy to see", no
   appeals to unnamed results. Cited results are named with exact theorem numbers, verified against the primary source.
3. **Numerical falsification (Falsifier, independent of the prover):** (a) every closed form re-derived or checked in
   sympy/numpy; (b) Monte-Carlo or exact check of the inequality in ≥ 3 regimes *inside* the assumptions (include an
   extreme corner); (c) an adversarial search (random + `scipy.optimize` over assumption-satisfying parameters) trying to
   violate the bound; (d) a check that **breaking each assumption in turn** can break the claim (otherwise the assumption
   may be unnecessary, or the claim vacuous). Scripts and outputs are saved; results are reproducible with seeds.
4. **Referee report** (a different agent): re-reads the statement first, tries to construct a counterexample, checks each
   lemma's hypotheses, and lists any gap by line. The prover must close every gap; the referee must then re-sign.
5. **Main Theorem (A+B joint) needs two independent referee sign-offs** and agreement between the two independent
   provers' constants, or a recorded explanation of the difference.
6. **Trap list (all seen in this repo's audit).** Reject any proof that: lets the trajectory leak out-of-reach client
   information without conditioning on it; claims "any estimator" without a Gaussian/loss assumption; ignores cross-block
   curvature; states a loss-unit bound from a gradient-unit one without PL; counts a number from an experiment that was
   not run; treats an *assumed* property (iid, Gaussian, common covariance, exogenous initialisation) as measured; quotes
   a reference without checking the paper.

Every claim must also carry its **empirical status**: for each assumption, either "measured on GPT-2 world X/H/S1 (file,
value)" or "unmeasured" or "measured and violated". The package states plainly which assumptions GPT-2 satisfies.

---

## 6. Experiments (Track F rules)

- **Theory first, numbers second.** The Falsifier/Experimenter writes `swarm/prereg/<id>.md` containing the predicted
  outcome (sign, size, interval) from the *accepted-or-referee-pending* formulas, the exact arms, metric, seeds, and the
  decision rule, and the Conductor commits it **before** any confirmatory run. Then run. Report pass/fail, not a story.
- **Seeds.** 0–102 are burned (checked in WORKLOG.md/SUBMISSION.md on 2026-11-17). Confirmatory runs use blocks of 10 starting at
  **200** (200–209, 210–219, …), logged in `swarm/seeds.md`; a block is used once. Grep the results once to confirm a block is
  unused before its first run. Tuning uses a different block, never the evaluation block.
- **Order of evidence:** (1) numpy toys exactly in M0 (theory must hold to numerical precision); (2) numpy small nets
  (`code/harness.py`, worlds S2/REV/S1/O/L/M; `code/kill/`); (3) GPT-2 small (`code/lm/fedlora.py`, worlds X/H/S1) once
  A–D drafts exist. The GPT-2 stage is a confirmation of predictions, not exploration.
- **Required experiments:** (i) crossover: sweep heterogeneity dose and verify the sign flip at H* (small net, plus the
  existing X/H/S1 points); (ii) ρ-sweep U-curve and its predicted minimiser ρ*; (iii) stability: sweep (η_s, c) and compare
  the observed blow-up frontier with Track D's region; (iv) clipping bias vs c; (v) dropout sensitivity vs the R3 bound.
- Do not change `code/lm/fedlora.py` numerics without a recorded decision; new variants go in new files or flagged arms.
- Log every result in `WORKLOG.md` (worked / didn't). Negative results are results.

---

## 7. The iteration loop (you run this; it repeats until §8)

Each **round**:

1. **Plan.** Read `swarm/STATE.md` and the ledger. Choose the claims with the highest leverage on §0 (Main Theorem first,
   then whatever blocks it). Write each agent a brief: goal · files to read · what exactly to produce · acceptance check
   (§5) · file location · what NOT to touch. Dispatch in parallel.
2. **Produce.** Provers draft; Scribe fixes notation across drafts (one symbol table in `PROOF_PACKAGE/NOTATION.md`).
3. **Attack.** Falsifier runs §5.3 on every new draft. Referees attack in parallel with the Falsifier, not after.
4. **Adjudicate.** For each claim: advance, send back with a *specific* defect list, narrow the statement, or kill it.
   If two agents disagree, you don't pick by taste: assign a tie-breaking numeric or a third derivation.
5. **Re-plan.** After any claim is NARROWED or DEAD, ask: does a weaker true statement still deliver the §0 goal? If not,
   change the model (e.g. add predictability residual r, drop clipping from the proof and bound it separately) rather
   than patch the proof.
6. **Record.** Update `STATE.md`, `claims.json`, `WORKLOG.md`; commit; print a one-screen status to the user.

**Plateau rule.** If two consecutive rounds advance no claim on the Main Theorem path, you must change something
structural: swap the proof strategy, switch prover pairing, reduce to M0, or declare the narrowed theorem final. Don't
loop the same attempt a third time.

**Heartbeat (house rule).** During any wait, act at least every ~40 minutes (arm background completion triggers plus a
25–30 min heartbeat) and use the wait for planning/writing. Never idle past ~50 min; the prompt cache expires.

**Budget.** Default cap: 12 rounds or the user's stated wall-clock, whichever first. After round 6, stop and give the user
a go/no-go on the remaining plan with the current ledger. Prefer fewer, bigger, better-briefed agents calls over chatter.

---

## 8. Definition of done (stop when true)

**Tier 1 (required):**
- [ ] `PROOF_PACKAGE/MAIN_RESULT.md`: Theorem M (achievability + lower bound + constant-factor gap), ACCEPTED, two referee
      sign-offs, independent provers' constants reconciled.
- [ ] `PROOF_PACKAGE/ASSUMPTIONS.md`: every assumption, its measured proxy, and its status on GPT-2 X/H/S1 (satisfied / unmeasured / violated).
- [ ] `PROOF_PACKAGE/NOT_PROVED.md`: everything still conjectural or false-as-stated, with the counterexample.
- [ ] All scripts under `PROOF_PACKAGE/verify/` re-run clean from one command (`make verify` or `bash verify.sh`).

**Tier 2 (the §0 goal):**
- [ ] Crossover criterion with explicit threshold, ACCEPTED.
- [ ] Stability theorem, ACCEPTED, with its observed-frontier check.
- [ ] R3/R4 theorems for the clipped algorithm, ACCEPTED.
- [ ] Pre-registered prediction test run on fresh seeds, with every prediction scored (hit / miss), and misses reflected back
      into ASSUMPTIONS.md.

**Novelty gate (required, Tier 2):** at least one of {closed-form ρ* with U-curve check, SafeCOVER with no-regret theorem,
      predictability-residual floor} is ACCEPTED, **and** a primary-source prior-art check (papers read, not abstracts) is
      recorded for it in `PROOF_PACKAGE/NOVELTY.md`. No headline claim is labelled "novel" without that record. Tier 1/2
      alone may only re-derive known FedNova / clipped-FL results; say so honestly if that is all that was achieved.

**Tier 3 (stretch):** the remaining novelty items · a machine-checked formalisation of the central lemma (only if Lean/Coq can be installed; do not spend a round on it
otherwise).

**Final reconciliation (last round only):** the Scribe produces a diff-proposal for `SUBMISSION.md`, `README.md`, and
`02_math/07_coverage_floor.md`; you apply it. Every statement in them must match an ACCEPTED claim or be explicitly marked
conditional. The final message to the user states which Tier-1/2/3 items are met, the single weakest assumption, and the
one result that would most change the conclusion.

---

## 9. Standing rules (from the user's project memory)

- Pre-register, paired seeds, log in `WORKLOG.md`. Verify any citation against the primary source before it enters the package.
- Delegate to cheap workers for mechanical work and verify their output yourself. Don't spawn agents you don't need.
- Never claim an experiment was run that wasn't, and never report a theorem as proved at a status the ledger doesn't show.
- Private data stays private: no external services get project details beyond public literature queries.
