# agent.md — rules for every agent working in this repo (Claude, opencode, agy, subagents)

## Lean verification of derivations (binding, from 2026-11-22)

**Every new derivation must be checked and verified in Lean before it is called proved.**

- "Derivation" means any new theorem, proposition, lemma, corollary, closed form, identity or inequality written in
  `02_math/`, `swarm/*/theory.md`, a REPORT, the paper or the deck. It also covers corrections to existing ones.
- Until its Lean proof builds, label the claim **[derived, Lean pending]**, not [proved]. Only Lean-checked claims
  may be cited as proved in the paper, the deck or a submission.
- Where it goes: a new file under `lean/Audit/`, imported from `lean/Audit.lean`. Add the main theorems to
  `lean/Audit/Axioms.lean` (`#print axioms`), and add a row to `lean/STATUS.md`. The row gives the doc item, the Lean
  theorem and every hypothesis the Lean statement adds beyond the doc.
- Standards: only the standard axioms (`propext`, `Classical.choice`, `Quot.sound`). No `sorry`, `admit`, `axiom` or
  `native_decide`. The Lean statement must say what the doc says. If it needs an extra hypothesis, either add that
  hypothesis to the doc or log the gap in `AUDIT_DISCREPANCIES.md`.
- Probabilistic or analytic content that Mathlib cannot reasonably express (laws of total variance, Gaussian minimax,
  stationarity of SGD chains, Monte Carlo claims): formalise the deterministic or algebraic core in Lean. Check the
  rest numerically with a script whose output is kept, and mark which part is Lean-verified and which is only
  numerically checked.
- If Lean finds an error, fix the doc and note it in `WORKLOG.md` (what was wrong, what changed).

How to build (see `lean/STATUS.md`):
- quick check of one file: `lean/chk.sh Audit/X.lean`;
- full build: `cd lean && ../tools/memguard.sh lake build Audit && lake env lean Audit/Axioms.lean`.
- Toolchain: Lean 4.36.0 + Mathlib v4.36.0. Get Mathlib oleans with `lake exe cache get <Module.Name>`.
- The disk is nearly full and `/tmp` is a RAM tmpfs, so do not unpack large archives there.

## Other standing rules
- Run every job (training, simulation, Lean build) under `tools/memguard.sh` (5 GB cap; the laptop has no swap).
- Log every experiment and derivation check in `WORKLOG.md` (newest first: tried → numbers → verdict → consequence).
- Fresh seeds for confirmatory runs; seeds already used are listed in `NEXT_STEPS.md`. Preregister before running.
- Framing: everything is presented as part of **COVER** (COVER+DC, COVER+DC+PA). Code arm names may stay.
