# Swarm state (Conductor-owned; single source of truth)

**Part 3 running (since 2026-11-18 20:25 IST), N = 5. Methods so far: C.3 PW-COVER rejected, C.4 Probe-and-Predict REJECTED, C.5 KOMA failed its prereg screen. Current direction: METHOD_DIRECTION_3.md (headroom first, then exact family optimisation, kill criterion < 10 %). In flight: prover-3 (D3 family optimum), prover-2 (headroom/floor), prover-1 (A1.M0 fixes; K(n) stability), referee (D.1, C.1, C.2), falsifier (C.3, B.1, C.4 checks). See the SESSION SUMMARY in PROGRESS_LOG.md.**

## Roster (N = 5; SWARM_PROMPT §3 scaled down)
| Name | Rung | Owns |
|---|---|---|
| prover-1 | opus-xhigh | Track A approach 1 (Lyapunov), Track D |
| prover-2 | opus-xhigh | Track B, Track E |
| prover-3 | opus-high | Track A approach 2 (exact M0 recursion, independent of prover-1), Track C |
| referee | opus-high | adversarial review of all tracks; never proves |
| falsifier | opus-medium | Falsifier + Experimenter + Scribe (numerics, prereg, PROOF_PACKAGE) |

Second sign-off for Theorem M: a prover of a *different* track acts as second referee (prover-2 on A, prover-1 on B).
prover-1 and prover-3 do not read each other's directories until the Conductor reconciles constants.

## Round 1 plan
- Provers: first drafts in M0 (A1.M0, A2.M0, B.1), plus D.1, C.1/C.2, E.* at sketch/draft level.
- Referee: algorithm-extraction check, reuse table for existing theorems, attack checklist, measured-inputs register.
- Falsifier: venv, independent M0 simulator, exploratory sweeps, NOTATION.md + package skeletons, Track F inputs.
- Phase 2 (after drafts land): referee + falsifier attack every draft in parallel; Conductor adjudicates.

## Pre-swarm housekeeping (done)
- Audit trail (AUDIT/, "AUDIT (2)/", NEXT_SESSION_PROMPT*, TEAM_UPDATE) was deleted in the working tree (unstaged, 138
  files); restored from HEAD, untouched. Clean-up commit a4d4cbc. Git identity set in repo config.

## Claim status
See `claims.json`. All CONJECTURE at round start.

## Goal update (2026-11-17, user)
A genuinely new, proven, effective training method is required: see `GOAL_UPDATE.md`. C.3 is required; owner prover-3;
all provers keep METHOD_IDEAS.md. Resume instructions and history: `PROGRESS_LOG.md`; cold-start briefs: `briefs/`.

## Blockers
None. (`.venv-lm` absent: only matters at the GPT-2 stage of Track F. Kaggle box needs the user.)
