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
