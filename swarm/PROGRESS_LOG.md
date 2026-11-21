# Swarm progress log (Conductor-owned; append-only, newest at the bottom)

Purpose: the swarm runs in parts across usage-limit windows. Anyone (or a fresh session) can resume from this file
plus `swarm/STATE.md` (current plan) and `swarm/claims.json` (ledger). Each entry: what happened, what worked,
what did not, what to do next.

## How to resume after an interruption
1. Read this file's last entry, then `swarm/STATE.md`, then `swarm/claims.json`.
2. Workers are long-lived agents named in STATE.md. In the same session, continue them with SendMessage
   ("continue from your NOTES.md"). In a fresh session they are gone: re-spawn each with
   `swarm/BRIEF_COMMON.md` + its brief in `swarm/briefs/<name>.md`, and tell it to read `swarm/<name>/NOTES.md` first.
3. Every worker keeps `swarm/<name>/NOTES.md` up to date, so work survives a hard stop.
4. Only the Conductor commits (once per round, as Jemin Morabiya, no trailers).

---

## 2026-11-17 04:00–04:21 IST — session 1, round 1 start
- **Done.** Audit trail (AUDIT/, "AUDIT (2)/", NEXT_SESSION_PROMPT*, TEAM_UPDATE; 138 files) was deleted in the
  working tree, unstaged; restored from HEAD. Clean-up commit a4d4cbc. Git identity set in repo config.
- **Done.** Swarm scaffolding: STATE.md, claims.json (14 claims, all CONJECTURE), ALGO_AS_CODED.md (Conductor's
  extraction of the aggregator from fedlora.py), BRIEF_COMMON.md, seeds.md. N = 5 roster (see STATE.md).
- **Did not work.** All five workers were launched ~04:10; four (prover-1, prover-2, referee, falsifier) died within
  minutes on the 5-hour usage limit (reset 04:20) before writing anything. Only side effect: `swarm/venv/` was
  created (package install not confirmed). No proof work exists yet.
- **Goal change from the user (04:20).** The deliverable must include a **genuinely new training method** that is
  effective, novel and mathematically proven, not only an analysis of COVER as it stands. Recorded in
  `swarm/GOAL_UPDATE.md`; the novelty gate (SWARM_PROMPT §8) is now the primary target, and claim C.3 (new method)
  is required, not optional.
- **Next.** Resume the workers after the reset with the goal update; round 1 deliverables unchanged otherwise.

## 2026-11-17 04:25 IST — workers resumed
- prover-1, prover-2, referee, falsifier resumed by message after the 04:20 reset, each told to start from its brief,
  read GOAL_UPDATE.md, and keep NOTES.md + incremental files so a limit stop loses nothing. prover-3 had not reported
  a failure; goal update and C.3 ownership queued to it.
- Cold-start briefs saved in `swarm/briefs/` (one per worker).
- **Lesson.** Launching five Opus workers minutes before a limit reset wasted the launch. Start a part right after a
  reset, and stagger: provers first, referee/falsifier attack phase when drafts exist.
- **Waiting on:** round-1 drafts from all five.

## 2026-11-17 04:35 IST — heartbeat; first groundwork landed (no proof drafts yet)
- **Worked.** Referee `algo_check.md` and the falsifier independently confirmed the Conductor's algorithm extraction.
  venv works on Python 3.14; `swarm/falsifier/m0_sim.py` exists; package skeletons + NOTATION.md exist.
- **Findings that change the plan** (added as an addendum to ALGO_AS_CODED.md and sent to the provers):
  (a) LM2 primary runs used sketch="all", so top-only FedNova DID see weak clients' lower-block gradients once at
  step 0 — the lower bound's information structure only matches the lm2s (sketch="reach") runs;
  (b) the one LM2 "blow-up" is a transient excursion at round 10 that recovered, not divergence — the stability
  theorem must be about finite-time excursions, not only spectral radius;
  (c) small-net COVER is unclipped, ρ = 1/2 deterministic — clip claims have no small-net evidence;
  (d) code ρ = 0.7035; arms are separately tuned; T = 40 with decaying lr, so "stationary" analysis needs care.
- **Waiting on:** proof drafts from prover-1/2/3 (all three have started; prover-3 has an exact-recursion script).

## 2026-11-17 04:40 IST — referee groundwork complete (4 files in swarm/referee/)
- **Key finding (referee, exact enumeration + M0 check, not yet a ledger claim).** COVER as coded does not converge to
  argmin F_π: renormalising the uniform mean over the random reporter set gives effective client weights
  w̄ = (.298,.256,.217,.136,.093) instead of .2 each (top-only lower blocks: (.392,.330,.278,0,0)). In M0 the
  noiseless limit excess 0.0648 equals F_π(argmin F_w̄) − F_π* = 0.0650. Weak clients are under-weighted even with
  coverage. Consequences: (i) SWARM_PROMPT §0.1 "converges to the minimiser of the intended objective" is false as
  coded and must be stated with this bias; (ii) it is a concrete lead for the new method (participation-corrected
  weights), but inverse-probability weighting is known in the literature, so by itself it is not novel.
- Amplification of a weak report is τ_eff/a_k with the actual law of a_k (client 4: mean 12.35, a=1 in 62.6 % of its
  reports), not a flat 15×.
- In world X the relevant predictability residual for a weak client is the unseen-domain one (0.91–1.23), not
  0.08–0.17; r is unmeasured in H and S1; curvature, report-norm tails and clip rate are unmeasured.
- Existing R3/R4 theorems (02_math/04) are for the old CHORUS weights and do not transfer; 02 Prop 4 fails with clip.
- **Waiting on:** prover drafts; falsifier's background sweeps.

## 2026-11-17 04:38 IST — progress checkpoint (user asked for a log entry every 20–30 min; earlier entry times were approximate)
No statement/proof files yet; all three provers are mid-derivation with checks running. State per worker (from NOTES.md):
- **prover-1 (A1, D).** Unclipped COVER in M0 written as a linear random recursion; exact fixed point is tilted:
  effective weights ν = (.298,.256,.217,.136,.093), independently matching the referee's enumeration. Mean-square
  stability condition in the scalar case verified against the 3×3 characteristic polynomial in sympy
  (0/20000 mismatches). Amplification factor τ_eff/a_k = 15.2 / 7.6 / 5.07 for a = 1/2/3. Files planned: A1M0, A1PL, D1.
- **prover-2 (B, E).** Key structural lemma: a weak client's top-block gradients at all θ identify F_k up to a function
  of the lower block alone, so cross-block curvature is visible and the leak sits inside the conditioning when r is
  defined on gradient offsets. Floors drafted: gradient units ≥ r·V_W (curvature-free), loss units ≥ r·V_W/(2λ_max(S_π));
  no Gaussianity needed for the MMSE version; unseen-domain theorem; sketch="all" case holds with a smaller,
  unquantified r (OPEN). **Negative result in progress:** constant-factor matching (B.2) FAILS for COVER as coded
  under heterogeneous availability because of the participation tilt; it holds only with participation-corrected
  weights. R4: with ≤ 2 reporters influence is unbounded for every c; with ≥ 3 it is bounded; coalition of ⌈n/2⌉ breaks it.
- **prover-3 (A2, C, C.3).** Exact second-moment solver + literal Monte Carlo agree (10 comparisons, χ²/df = 1.08).
  Crossover: the stationary linear model explains "win in X, loss in H/S1" only if a curvature×step quantity lies in a
  window (0.41, 1.25) — prover-3 itself flags this as a window, not yet a prediction. C.2/C.3 checks running.
- **referee:** groundwork done (idle until drafts). **falsifier:** simulator + skeletons done; background sweeps running.
- **What did not work / open:** B.2 as originally targeted (see above); C.1 not yet predictive; sketch="all" leak unquantified.
- **Next:** when drafts land → referee + falsifier attack in parallel; reconcile prover-1 vs prover-3 on A.

## 2026-11-17 04:50 IST — heartbeat checkpoint: first drafts on disk (provers still running; nothing adjudicated yet)
- **Drafts present (owner-marked, NOT yet reviewed; ledger still CONJECTURE until I read the hand-in reports):**
  prover-1: A1M0 statement+proof, D1 statement+proof. prover-2: B.1 statement+proof, E.R4 statement+proof,
  METHOD_IDEAS. prover-3: A2M0, C1, C2, C3 statement+proof, CLIP_note, METHOD_IDEAS.
- **New-method candidate (prover-3, C.3 draft): "PW-COVER"** — precision-weighted per-block aggregation,
  w_k ∝ 1/(τ²_g + σ²_g/n_k) with a participation-debias correction, derived as the KKT minimiser of the stationary
  error over metadata-measurable weights. Prover's own numbers in the linear random-effects model with the GPT-2
  participation law: 0.62–0.79× top-only error in X, H and S1 (COVER: 0.65–2.0×). Self-declared weakness: needs a
  curvature×step quantity known within ~×2. UNREVIEWED, and prior art (inverse-variance weighting, MIFA, FedVARP,
  Horvitz–Thompson participation weights) is NOT yet checked — this is the main novelty risk.
- **Negative / narrowing results so far:** (i) C.2: an interior full-depth/top-only split never beats the better
  endpoint on GPT-2 constants, so "optimal ρ*" is not a method there (kept as a falsifiable prediction);
  falsifier's exploratory sweep agrees (ρ-sweep monotone; split is bang-bang). (ii) falsifier: no blow-ups in M0 at
  GPT-2-like settings; needs a larger server step to reproduce — consistent with the "transient, not divergence" reading.
  (iii) falsifier: at zero lower-block heterogeneity COVER is slightly worse than top-only (0.019 vs 0.016), the right
  sign for the H/S1 loss.
- **Dispatched now:** referee → adversarial review of B.1 and E.R4 (files stable since 04:47).
- **Next:** on prover hand-ins → referee on A (both approaches) + C.3; falsifier §5.3 on every draft; prior-art sweep
  for PW-COVER (cheap worker via agy, Conductor verifies against primary sources).

## 2026-11-17 05:02 IST — PART 1 ENDS: all five workers stopped on the 5-hour usage limit (~04:55–05:00; resets 09:20)
- **Saved on disk (nothing lost):** statement+proof files for A1.M0, A1.PL, D.1 (prover-1); B.1, E.R4, E.R3, E.IMP
  (prover-2); A2.M0, C.1, C.2, C.3 (prover-3); METHOD_IDEAS from all three provers; referee groundwork (4 files);
  falsifier simulator (self-test 11/11), exploratory sweeps, package skeletons. Ledger moved to DRAFT-PROOF / SKETCH on
  file evidence only — NOTHING is refereed, numerically attacked, or accepted.
- **Cut off mid-task:** referee's review of B.1/E.R4 (no report file written); prover-3's Monte-Carlo check of the new
  method (output in `swarm/prover-3/C3_mc_output.txt`, uninterpreted); prover-2's B.2 file and R3 numeric check;
  falsifier's blow-up sweep write-up (raw output in `explore_stab.out`); no prover delivered a hand-in report.
- **What did not work:** five Opus workers in parallel exhaust a 5-hour window in ~35 minutes of work. Part 1 produced
  drafts but no review.
- **Plan for part 2 (after 09:20), in this order, at most 2–3 workers at a time:**
  1. referee: finish reports on B.1, E.R4; then A1.M0 vs A2.M0, then C.3.
  2. falsifier: §5.3 attack on B.1, A2.M0, C.3 (the three that matter most for the goal).
  3. prover-3: interpret the C.3 Monte Carlo and harden C.3; provers 1, 2 only to answer referee defect lists.
  4. Prior-art sweep for the new-method candidate via agy (free), Conductor verifies against primary sources.
- Checkpoint commit made at this point (see git log).

## 2026-11-17 05:12 IST — between parts (Claude workers blocked until 09:20)
- Checkpoint commit fc80e4d (part 1). Referee resume sent as a probe of whether Opus workers can run yet.
- Read the new-method draft C.3 (PW-COVER) and its Monte Carlo: PW beats min(COVER, top-only) in 5/6 X-like draws
  (linear) and 6/6 with drift; 6/6 S1-like. **Conductor's doubts recorded in `swarm/disputes/C.3_conductor_questions.md`**:
  gain in S1 may be re-weighting, not coverage (needs a PW-top-only baseline); τ²→0 limit is FedAvg-style weighting;
  optimality is only Bayes under a common-curvature random-effects prior; needs an unmeasured input R_HB; model's S1
  loss for COVER (2×) is far larger than the +0.02 nats observed.
- Prior-art candidate sweep for PW-COVER launched on agy (gemini flash, free) → `swarm/priorart/pw_candidates.md`;
  output is a candidate list only, to be verified by the Conductor against primary sources.

## 2026-11-17 05:22 IST — PART 2 STARTS (probe succeeded: workers can run again)
- **Referee r1 on B.1 and E.R4: SIGN-AFTER-FIXES for both** (no counterexample to the theorems as stated; several
  surrounding claims wrong or unproven). Reports persisted by the Conductor in `swarm/reviews/` because the referee
  could not write files named report_*.md (told to use review_*.md from now on).
  B.1 key defects: holds only when heterogeneity is in the linear terms (random curvature leaks: counterexample
  gives error 0 against claimed floor π²); it is a Bayes-risk bound over a prior on clients, not a statement about
  five fixed domains; D2 gives no lower bound on r, so NO positive GPT-2 floor follows yet; non-vacuity unproven;
  "COVER has no floor" is misleading (COVER has its participation-tilt floor); covers sketch="reach" runs only.
  E.R4 key defects: upper bound loose by 2×; two side claims unproven/false; per-round cap only with ≥ 3 reporters
  (P(n ≤ 2) = 0.094 / 0.289); the availability tilt is itself quiet dominance by the data-rich client.
- **Dispatched (3 workers, not 5):** prover-2 → fix B.1 and E.R4 per defect lists; referee → C.3 (new method) and
  A2.M0; falsifier → §5.3 attack on C.3 (with a PW-top-only baseline) and B.1.

## 2026-11-17 05:06 IST — heartbeat checkpoint (clock correction)
- **Correction:** the two entries above headed "05:12" and "05:22" were written at about 05:03 and 05:05 by the wall
  clock; the Conductor had estimated the times. From this entry on, headers are stamped by `date`.
- State: part 2 dispatched ~05:05 (prover-2 fixing B.1/E.R4; referee on C.3 + A2.M0; falsifier on C.3 + B.1). No new
  results yet. agy prior-art sweep still running (started 05:02, 15-minute budget), no output file yet.
- prover-1 and prover-3 parked to conserve the usage limit; their drafts (A1.M0, A1.PL, D.1; A2.M0, C.1–C.3) are on disk.
- Next: on hand-ins, adjudicate C.3 first (it decides whether the new-method goal is reachable with PW-COVER or
  needs a different idea); verify the agy candidate list against primary sources.

## 2026-11-17 05:18 IST — ADJUDICATION: first new-method candidate rejected; direction changed
- **Referee on C.3 (PW-COVER): method claim REJECTED** (`swarm/referee/review_C.3.md`). The weight formula is a correct
  optimum in the linear random-effects model, but: it equals this repo's CHORUS memoryless weights at R_HB = 1 (and
  CHORUS already lost to tuned FedNova); an adversarial instance with client-specific curvature makes it 2–14× worse
  than both COVER and top-only while the safety gate still picks it; the S1 gain is re-weighting, not coverage;
  the no-regret statement was true by construction; the needed input R_HB cannot be estimated. Ledger: C.3 NARROWED
  to a lemma. **This did not work as a method.**
- **Referee on A2.M0 (exact recursion): SIGN-AFTER-FIXES, minor only** — the referee's own simulator reproduces the
  exact solver. This is the first solid piece of the package (still needs the falsifier's check).
- **Re-plan (SWARM_PROMPT §7.5): new direction "Probe-and-Predict"**, written up in `swarm/METHOD_DIRECTION_2.md`
  (new ledger claim C.4): weak clients mostly run their full top-only budget and occasionally a full-depth probe; the
  server keeps a per-client lower-block offset memory and predicts between probes. Chosen because it is tied to the
  lower bound (moves the residual from unseen-domain ≈ 0.9 to within-domain ≈ 0.1), averages probe noise instead of
  amplifying it, and its safety gate can rest on a measured probe residual. Main risk: overlap with SCAFFOLD / MIFA /
  FedVARP memory methods — these are mandatory baselines and prior-art checks.
- **Dispatched:** prover-3 → C.4a–c (and the 7 minor A2.M0 fixes). Still running: prover-2 (B.1/E.R4 fixes),
  falsifier (C.3 confirmation + B.1). Parked: prover-1, referee.

## 2026-11-17 05:18 IST — agy prior-art sweep failed
- **Did not work:** agy (gemini-3.8-flash-high) timed out after 14 min without writing `swarm/priorart/pw_candidates.md`.
  Not retried: its target (PW-COVER) has since been rejected. Lesson: give agy a smaller order (one topic, ≤ 10 rows)
  and a prior-art sweep only after a candidate survives its first decisive experiment.
- Next prior-art order (for Probe-and-Predict, if it survives): SCAFFOLD, MIFA, FedVARP, FedRolex/depth-rotation,
  partial-layer probing — split into 2–3 small orders.

## 2026-11-17 05:20 IST — prover-2 hand-in (all referee r1 defects closed, none disputed)
- **B.1 (rev r1):** now stated as a Bayes-risk floor for strict top-only methods (sketch="reach") in M0 with fixed
  curvature: gradient units ≥ r·V_W; loss units ≥ r·V_W/(2λ_max(S_π)); exact (posterior mean attains it). The false
  "drop A1" claim is withdrawn. Added Gaussian, linear-rule, minimax and random-curvature corollaries and an
  unseen-domain theorem. **Honest limit: no positive GPT-2 floor is certified** (D2 only bounds r from above);
  the statement lists the measurements that would certify one. Open: sketch="all" leak; non-quadratic models.
- **B.2 (new draft):** minimax value for COVER's information structure ½σ² tr(H_π⁻¹) Σ π_k²/n_k. **Negative result:
  COVER as coded is not within any constant factor of it** under uneven availability; matching needs
  participation-corrected weights. Bias-only crossover against every top-only rule at r* = 0.357.
- **E.R4 (rev r1):** exact worst-case influence, valid only with ≥ 3 reporters (brute force agrees to 1e-15); unbounded
  with ≤ 2 (P = 0.094 COVER, 0.289 top-only lower blocks); availability tilt named as a quiet-dominance channel.
- **E.R3:** exact identity for the unclipped algorithm; clipped version needs an unproven monotonicity assumption.
  **E.IMP:** draft done.
- **Dispatched:** referee → re-sign B.1/E.R4, first review of B.2, E.R3, E.IMP. prover-2 parked until prover-3's
  decisive Probe-and-Predict experiment reports (then C.4d). Running: prover-3 (C.4), falsifier (C.3 + B.1 checks).

## 2026-11-17 05:26 IST — referee batch 3: first referee signature
- **B.1 (lower bound, rev r1): referee SIGN** — all 7 defects verified closed in the files; new corollaries re-derived.
  Five wording notes left for the Scribe. Ledger stays at DRAFT-PROOF until the falsifier's numerical check passes
  (the ladder requires NUMERICALLY-CHECKED before REFEREED).
- **SIGN-AFTER-FIXES:** E.R4 (3 small), B.2 (5), E.R3 (3), E.IMP (4, one substantive). Nothing rejected.
  B.2: lower bound is real but needs Gaussian noise and known curvature; the upper bound is attained only by an oracle
  estimator, not by a training algorithm; the "COVER is not within a constant factor" result is proved only without
  momentum, while every tuned run uses β = 0.5; r* = 0.357 only in the small-lr limit (0.115–0.797 with drift).
  E.IMP: the independence assumption fails in the worlds cited as evidence (shared common component), so
  "coverage of others is worth nothing" must be restated for the client-specific part.
- **Dispatched:** prover-2 → close these fix lists. Referee parked. Running: prover-3 (C.4 decisive experiment),
  falsifier (C.3 + B.1 numerics).

## 2026-11-17 05:29 IST — heartbeat checkpoint
- **prover-3 (C.4 Probe-and-Predict), running.** A2.M0's 7 referee fixes applied. Built a generic exact engine with
  memory state (validated against the earlier solver to 1e-14) and MIFA / FedVARP baselines. **Early, partial, not
  encouraging:** on the two adversarial-curvature instances finished so far (stationary), P&P is 2.17× WORSE than the
  best baseline (FedVARP-style memory with full coverage) on one and only 3 % better than FedVARP-top on the other.
  The X/H/S1 stationary rows are not in yet; the T = 40 runs all returned NaN (a bug in the run, not a result).
  Prover-3's own note: in the linear model the stationary optimum is degenerate (memory just averages a constant), so
  the T = 40 and client-specific-curvature cases are the real test. **Warning sign: an existing method (FedVARP-type
  memory) is the strongest arm so far; P&P may reduce to it.**
- **falsifier (C.3 check), running.** Independent re-derivation of the optimal-weight formula PASSES; (i),(ii) never
  violated in search; per-instance counterexamples found independently: PW-COVER 5.3× worse than top-only on a
  "lower-only heterogeneity on weak clients, cancelling" instance. Confirms the referee's rejection of C.3 as a method.
- **prover-2, running:** closing the E.R4/B.2/E.R3/E.IMP fix lists (B.1 wording notes already applied, response r2 written).
- **referee, prover-1:** parked.
- **Next:** wait for prover-3's decisive numbers. If P&P does not clearly beat FedVARP-type baselines, direction 2 is
  dead as a novel method and the question becomes whether ANY aggregation/allocation change beats existing memory
  methods here — candidate fallbacks: prover-1's curvature-saturated report (a stability guarantee, different axis),
  or stating honestly that the novel content is the theory (floor with predictability residual, exact recursion,
  participation-tilt and influence results) with no new method.

## 2026-11-18 20:25 IST — PART 3 STARTS (N = 3 workers, per user). Reconstruction of how part 2 ended
- Part 2 stopped after the 05:29 heartbeat (last files written 06:21 on 11-17); no worker hand-in reports after that.
  The worker sessions are gone, so part 3 workers start cold from `briefs/` and their own NOTES.md.
- **C.4 (Probe-and-Predict) decisive experiment FINISHED** (prover-3, exact engine `pp_engine.py`; outputs
  `prover-3/C4_check_output.txt`, `C4_T40_{X,H,S1,ADV3,ADV03}.txt`, `C4_T40b_*.txt`). Read by the Conductor; not refereed:
  - Stationary: P&P beats the best baseline in RE X-like (0.47–0.70×) and H-like (0.48–0.62×); ties top-only in S1
    (0.94–1.05×); adversarial curvature: 0.75–0.97× on two instances but **2.17× WORSE than FedVARP-COVER** (lam0=3, σ=.3).
  - T = 40 (tuned server grid): wins X (0.64× FedVARP-COVER), H (0.65× COVER); **loses S1 (1.31× top-only),
    ADV3 (8.2× FedVARP-COVER), ADV03 (4.0× FedVARP-COVER)**.
  - Best P&P at T = 40 is ε = 1 (probe every round), i.e. "COVER + EMA lower-offset memory": the probe-allocation part
    of the idea buys nothing at T = 40; only the memory does.
  - FedVARP/MIFA + probe allocation (`C4_T40b`): improves monotonically with ε → again full coverage wins.
- **What did not work:** P&P as specified is not a uniform improvement; an existing method (FedVARP-style stale-update
  variance reduction over all clients and blocks, with full coverage) beats it by 4–8× on the adversarial-curvature
  instances, and top-only beats it on S1. Prover-3's diagnosis: P&P anchors on the strong-client mean, so it keeps the
  strong-client participation tilt and the top-block tilt (bias² 0.004–0.006 where FedVARP-COVER has 0).
- **What did work:** in random-effects worlds the offset memory roughly halves COVER's error (bias almost removed and
  variance below COVER's), which no baseline matches.
- Part 3 plan (3 workers): prover-3 → hand-in for C.4 + derive a bias-free variant (memory-corrected anchor, so both
  tilts are removed) and run it on the same 5 instances; falsifier → independent reproduction of the C.4 headline
  numbers with its own simulator + the pending B.1 numerical check; referee → audit of the C.4 engine/baselines
  (fair tuning, equal compute) and the unreviewed A1.M0 draft against A2.M0.
- **20:28 dispatched (3 workers):** prover-3 (opus-high) → C.4 hand-in + C.5 derivation + decisive check;
  referee (opus-high) → review_C.4.md (engine/baseline/tuning audit) then review_A1.M0.md; falsifier (opus-medium) →
  check_C.3.md, check_B.1.md, check_C.4.md (independent MC of 8 headline numbers). Ledger: C.4 → SKETCH; C.5 added.

## 2026-11-18 20:30 IST — user raised N to 5 (plenty of token budget; Claude Pro expires on the 9th)
- **Dispatched 2 more:** prover-2 (opus-xhigh) → C.4d / C.5-LB: lower bound for the memory information structure,
  achievability (B.2d), minimax-within-κ theorem for C.5 vs COVER/top-only not within any constant; exact check on the
  5 instances. prover-1 (opus-xhigh) → C.5-CONV: MS stability of the memory family M(γ,w) (does memory remove the
  1–2-step amplification blow-up?), smooth non-convex / μ-PL rate with no participation-tilt term, optimal γ(a)
  derived independently of prover-3; closes review_A1.M0 defects first if they land. Isolation from prover-3 kept.
- Running: prover-3, referee, falsifier, prover-2, prover-1 (all five).

## 2026-11-18 20:39 IST — ADJUDICATION: referee REJECTS the C.4 experiment's conclusions; A1.M0 SIGN-AFTER-FIXES
- **review_C.4.md: REJECT.** Engine is correct in M0-lin (referee's literal MC agrees, |z| ≤ 1.3), costs equal, baselines
  reasonable (label "FedVARP-style": its correction is biased under unequal availability; MIFA memory starts at 0).
  But: (1) T=40 server grid too coarse, every arm at the grid edge — wider grid improves COVER 1.6–3.6× (X .0304,
  H .0089, S1 .0030) and the X win becomes a tie; (2) **M0-lin is invalid at these steps (ηhs ≈ 3–5): in exact M0 with
  drift ADV3 reverses (COVER .00100, P&P .00147, FedVARP-COVER .01279), H reverses (P&P 1.33× COVER), X 0.96×;
  MIFA/FedVARP-style memory is the WORST arm under drift in every instance**; (3) the win used no probing (ε=1);
  (4) P&P got 48 evaluations vs 4 per baseline; (5) SCAFFOLD/CK/CHORUS-memory/PW missing; (6) no client-specific-curvature
  winning world. §8 lists 9 checks any C.5 run must pass (exact-M0 verdicts, interior grid, equal knobs, prereg rule).
- **What did not work:** Probe-and-Predict (direction 2) — nothing survives a fair grid plus the exact model. Second
  method candidate dead. Lesson: never adjudicate on M0-lin at ηhs > 1; tune every arm to an interior optimum.
- **review_A1.M0.md: SIGN-AFTER-FIXES (6 minor).** Fixed point agrees with A2.M0 to 2e-16; variance formula matches A2
  to 7 digits (commuting) / bound 1.002–1.003× (non-commuting); closed bias bound (b) is 23–1800× loose; q_k clash.
  No dispute. All 7 A2.M0 fixes confirmed applied.
- **Actions:** §8 checks sent to prover-3 as binding for C.5 (exact-M0 primary, decision rule written before the run);
  falsifier retargeted to confirm the exact-M0 reversal independently; prover-1, prover-2 told the drift regime is
  decisive (negative results acceptable); referee continued → D.1, C.1, C.2.

## 2026-11-18 20:47 IST — ADJUDICATION: C.5 (KOMA) fails its own pre-registered screen; direction 3 opened
- prover-3 hand-in: C.4 hand-in now records the rejection. **C.5 = KOMA** (Kalman-gain offset memory: per client-block
  memory with gain K(n) = n/(n+λ*), λ* root of Σ_n P(report,n)·n/(n+λ) = λq/σ²). Thm A (participation-only gains ⇒ mean
  fixed point θ* in M0-lin, bias² = 0; FAILS under drift, ADV3 bias² .0068), Thm B (exact moments), Thm C (optimal gain),
  Thm D(i–iii) (floor + margins; D(iv) unproved) — DRAFT-PROOF, unrefereed.
- **Screen (decision rule written before the numbers, `C5_decision_rule.md`): FAIL.** Exact M0, stationary, η = .02 fixed
  server setting: best-KOMA / best non-oracle baseline X .714, H .692, **S1 1.319** (vs COVER with KOMA's step weights),
  ADV3 .926, **ADV03 1.259** (vs smoothed FedVARP). KOMA beats COVER (0.20–0.70×) and top-only everywhere, but the
  winning ingredient is the gain law K(n), not KOMA's anchor; and η = .02 is ηhs ≈ 0.8, far from the operating regime.
- **What did not work:** a third method construction (KOMA). **What did:** step-aware gains K(n) = n/(n+λ) are the one
  ingredient that helps in every instance at small step — but in memoryless form this is close to PW-COVER/CHORUS (prior art in repo).
- **Re-plan → `METHOD_DIRECTION_3.md`:** measure headroom first (floor vs fairly tuned COVER at the operating regime),
  optimise a broad implementable linear family exactly, derive only a stable structure; explicit kill criterion (< 10 %).

## SESSION SUMMARY — part 3 so far (session started 2026-11-18 20:19 IST; summary written at the user's request)
**Setup.** Resumed from this log; old worker sessions were gone, so workers restarted cold from `briefs/` + their NOTES.md.
Started with N = 3 (user), raised to N = 5 at ~20:40 (user: ample token budget; Claude Pro expires on the 9th).

**Results this session (all unrefereed unless marked):**
1. **C.4 Probe-and-Predict — REJECTED** (referee `referee/review_C.4.md`). Engine valid in M0-lin (referee MC |z| ≤ 1.3),
   costs equal. But the T=40 server grid was too coarse (every arm at an edge; COVER improves 1.6–3.6× on a wider grid),
   M0-lin is invalid at ηhs ≈ 3–5, and in exact M0 with drift the verdicts reverse (ADV3: COVER .00100, P&P .00147,
   FedVARP-COVER .01279). The "win" used no probing (ε = 1). Second method candidate dead.
2. **A1.M0 (prover-1) — referee SIGN-AFTER-FIXES (6 minor)**; agrees with A2.M0 to 2e-16 (two independent Track-A
   approaches reconciled, no dispute). All 7 A2.M0 fixes confirmed applied.
3. **C.5 KOMA (prover-3) — failed its own pre-registered screen** (`prover-3/C5_decision_rule.md`, written before the
   numbers): exact M0 stationary, η = .02: X .714, H .692, S1 1.319, ADV3 .926, ADV03 1.259 vs best simpler arm.
   Lemmas kept (DRAFT-PROOF): Thm A no-tilt fixed point (M0-lin only), Thm B exact moments, Thm C optimal gain
   K*(n) = n/(n+λ*), Thm D(i–iii). Third method construction dead.
4. **The one robust ingredient found:** step-aware gains K(n) = n/(n+λ) on the steps actually run beat COVER (1.4–5×) and
   top-only in all 5 instances at small step — but memoryless it is close to PW-COVER/CHORUS (in-repo prior art), and
   it is untested at the operating regime.

**Lessons (binding from now on):** adjudicate only in exact M0 with drift at the operating regime; tune every arm to an
interior optimum with equal evaluation budget; write the decision rule before the run; baselines get the same knobs.

**Open / in flight at the time of this summary:**
- prover-3 → Direction 3 item 2: exact optimisation of a broad linear family at the operating regime (`D3_decision_rule.md` first).
- prover-2 → headroom table `C4d_headroom.md` (information floor vs fairly tuned COVER/top-only), then lower bound / κ theorem.
- prover-1 → A1.M0 fixes, then stability of K(n) weighting (does it remove D.1's 1–2-step amplification?) and the
  staleness × drift term.
- referee → reviews of D.1, C.1, C.2.
- falsifier → check_C.3.md, check_B.1.md (B.1 needs it to advance), check_C.4.md (independent exact-M0 reversal).
- **Kill criterion (METHOD_DIRECTION_3.md):** if the best implementable rule beats fairly tuned COVER/top-only by < 10 % on
  X, H, S1 at the operating regime, the package reports "no new method beyond step-aware weighting; headroom = …".

**To resume in a new session:** read this summary, `METHOD_DIRECTION_3.md`, `STATE.md`, `claims.json`, then each
worker's NOTES.md; re-dispatch the in-flight items above (N = 5); check for the files named above first — some may
already be on disk.

## 2026-11-18 20:48 IST — heartbeat
- All five workers running; no new hand-ins since the session summary. falsifier writing exact-M0 C.4 Monte Carlo (check_C4_mc.jsonl).

## 2026-11-18 20:50 IST — PART 3 STOPPED (user: ~5 % usage left). All 5 workers terminated mid-task
- Nothing from the in-flight items completed: prover-3 (D3 family optimisation — not started), prover-2 (headroom table
  C4d_headroom.md — not written), prover-1 (A1.M0 fixes + K(n) stability — not done), referee (D.1/C.1/C.2 reviews —
  not written), falsifier (check_C.3/B.1/C.4 — partial raw outputs only, e.g. falsifier/check_C4_mc.jsonl, run_C4m0b.out).
- Resume exactly from the SESSION SUMMARY above ("Open / in flight" list), N = 5. Check each worker's NOTES.md and dir
  for partial files first. Committed and pushed at this point.

## 2026-11-21 — single-session method work (Opus 5.5, no swarm workers), user: "improve the mathematically proven architecture"
- Built `swarm/conductor2/qsim.py` (literal exact-M0 MC, GPT-2 constants, measured X/H/S1 inputs; reproduces the
  referee's tuned COVER/top-only orders of magnitude). Seeds ≥ 5000, exploratory.
- **Theorem T1** (exact factorised fixed point of COVER: ω_k ∝ ν_k φ̄_k(ηh)), verified 1–3 %. Answers Direction 3's
  headroom question for X: 64 % of tuned COVER's T=40 error is the step-heterogeneity tilt, a bias no reweighting fixes.
- **New method candidate C.6 = EB-DFC** (drift-free control): SCAFFOLD-type local correction with offsets from same-point
  first-step gradient differences (no staleness bias in common-H at any step — Lemma T2a, the failure mechanism of
  C.4/C.5), smoothed memory, empirical-Bayes shrinkage λ = τ̂²/(τ̂²+V). Exactness T2/T2′, shrinkage T3, decoupling T4.
  Exploratory M0: X 0.16–0.35× COVER, H 0.44–0.78×, ADV 0.62/0.93×; S1 1.01–1.24× (fails no-regret in IID).
- Write-up `02_math/08_consistency_and_DFC.md`; WORKLOG entry. Not refereed, not pre-registered, no GPT-2 run.
- Resume: prereg C.6 screen in exact M0 (review_C.4 §8 items), falsifier re-implementation, referee on T1–T4,
  multi-curvature worlds, S1 fix, then small net and GPT-2 (`COVER-dfc` arm sketch in 08 §5).
