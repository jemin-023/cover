# Common brief for every swarm worker (read first, then your own brief)

Project: /home/Jemin/Projects/iitb. Goal and targets: `SWARM_PROMPT.md` §0–§2 (read them), proof standard §5 (binding),
experiment rules §6. Algorithm ground truth: `swarm/ALGO_AS_CODED.md` and `code/lm/fedlora.py`.
Background, read as needed and do not re-derive: `02_math/07_coverage_floor.md`, `SUBMISSION.md` §1–§5.10,
`AUDIT_FIXES.md`, `03_design/algorithm_spec.md`, `02_math/02,04,05,06`, top of `WORKLOG.md`.

Rules
1. Write ONLY under `swarm/<your-name>/`. Never edit another agent's files, any canonical doc (SUBMISSION, README,
   02_math, WORKLOG, code/), anything under AUDIT/, "AUDIT (2)/", NEXT_SESSION_PROMPT*, TEAM_UPDATE*, or
   swarm/STATE.md / swarm/claims.json. Disagreements go in `swarm/disputes/<claim-id>.md`.
2. No git commands that change state (commit/reset/checkout/stash/restore/add). Read-only git is fine.
3. Python: use `swarm/venv/bin/python` (numpy, scipy, sympy, mpmath) if it exists, else system python3 (numpy only).
   No GPU work unless your brief says so. Seeds 0–102 are burned; exploratory numerics use seeds ≥ 1000.
4. Every claim gets `swarm/<you>/<claim-id>_statement.md` (model; assumptions numbered A1…; explicit constants and
   quantifiers; what history is conditioned on; one line "what this does NOT claim"; empirical status of each
   assumption on GPT-2 X/H/S1: measured (file, value) / unmeasured / measured-and-violated) and
   `<claim-id>_proof.md` (lemma chain, every step justified, table assumption → where used, no "easy to see",
   cited results by exact theorem number and only if you checked the primary source; otherwise prove it inline).
5. Trap list (each one sank a claim in this repo's audit): trajectory leaking out-of-reach client information without
   conditioning on it; "any estimator" without a Gaussian/loss assumption; ignoring cross-block curvature; loss-unit
   bound from a gradient-unit one without PL; counting an experiment that was not run; treating an assumed property
   (iid, Gaussian, common covariance, exogenous init) as measured; citing a paper unchecked.
6. Honesty beats ambition. If the target statement is false or you cannot close a step, say exactly where, give the
   strongest statement you CAN prove and, if possible, a counterexample for the rest. Mark each claim yourself as
   SKETCH or DRAFT-PROOF and list open gaps explicitly. A confident false theorem is the worst outcome.
7. Symbols: ρ = weak step ratio, c = clip level, η = local lr, η_s = server step, β = momentum, s_k = step budget,
   a_k = steps run, τ_eff = Σ π_k s_k, π = objective weights, p_k = availability, σ² = per-step gradient noise
   variance, τ²_low = lower-block heterogeneity, r = predictability residual 1 − R². Put a symbol table at the top of
   each statement file; the Scribe will unify into PROOF_PACKAGE/NOTATION.md.
8. Final message to the Conductor: ≤ 300 words: per claim — status, the exact headline formula, open gaps, file paths.
   Long content lives in files. You will be continued via messages in later rounds; keep a `NOTES.md` in your dir
   with whatever you need to resume.
