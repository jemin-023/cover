# DRAFT (not committed, not run) — Preregistration LM7: COVER+DC / COVER+DC+DQ / PP2 on GPT-2 small

Status: draft written 2026-11-26 while the dev pilot (tag `dcp`, tuning seeds 100–102) was running. Every value marked
**TBD-from-pilot** is fixed from the pilot analysis (`code/lm/analyze_dcpilot.py` → `dcpilot_analysis.txt`) BEFORE this file
is committed and pushed. Nothing confirmatory may run before that commit (rule: commit before launch).
Framing: all arms are COVER and its improvements (COVER+DC, COVER+DC+DQ); FedAvg-n and FedNova-clip are references.

## Code and engines
- Arms and worlds: `code/lm/fedlora_dc.py` + `code/lm/dc_arms.py` (md5s recorded at commit time), frozen `code/lm/fedlora.py`
  (md5 e5e4be071253ae2d732dcbc2b375e8f0) underneath. Reference path bitwise equal to `fedlora.run` for COVER-clip and
  FedNova-clip at a shared sketch (WORKLOG 2026-11-26).
- Kaggle 2xT4: batched engine path (`--engine fast`, R = **TBD-from-profile**), fp16, no compile. Engine-vs-reference check
  of the new arms: **TBD (Kaggle phase 1, `equivfast_k.jsonl`)**; the engine is used for confirmatory runs only if that check
  passes the Part A bars (|mean d| ≤ 0.010 per arm), else the reference path runs everywhere.
- d1 A400: reference path, R = 1, bf16. Each (world, horizon) block runs entirely on ONE machine/path/precision, assigned
  below before launch; paired comparisons are only made within a block.

## Worlds (5 clients, compute budgets / availability / crashes as fedlora.py)
- X (rho 1), H (rho 0.5), S1 (rho 0): fedlora.py.
- Q (data-rich): n = 2400/400/400/400/400 (shares .6/.1/.1/.1/.1), client 0 is a strong device, rho 0.5.
  (Note: the default worlds already have shares .5/.2/.15/.1/.05; Q makes client 0 larger and the four others equal.)
- L (permanent departure): X, and weak client 4 (code, unique data) leaves for good at round int(0.375 T) (15 at T = 40);
  it stays in F_pi.

## Arms (all with PP2 deployment reported from the same run)
- FedAvg-n (naive n-weighted averaging, plain server step, never tuned) — all worlds.
- FedNova-clip, COVER-clip — all worlds.
- COVER+DC = `EBDFC-k<q>[-s<c>]-clip`, q = **TBD-from-pilot** (default 0.4), correction scale c = **TBD-from-pilot** (1, .5, .25).
- COVER+DC+DQ = `EBDFC-k<q>[-s<c>]-dq-tz-clip` — world Q (primary) and X/H/S1 (safety, if compute allows: **TBD**).
- Deployment per arm: plain and PP2 both reported; the deployment used in rules D1–D4 is **TBD-from-pilot** (one choice for
  all worlds, fixed here).

## Tuning (seeds 100–102 only; not reused for any rule)
- Server step (eta_s, beta) per (world, arm, deployment) from grid **TBD-from-pilot** (pilot grid: (1.0,0.5), (1.0,0.0)),
  pick = lowest mean F_pi over the 3 tuning seeds (fedlora.pick rule, 3 seeds). Worlds Q and L have no pilot yet: tune them
  on seeds 100–102 before the commit of this file, same rule.

## Seeds (fresh; registry: GPT-2 60–99 and 110–121 used, 100–102 tuning)
- T = 40: seeds **130–154** (25 paired seeds) in X, H, S1, Q, L; spare 155–159 only for replacing crashed runs, in order.
- T = 120: seeds **160–184** (25 paired seeds) in X, H, S1.
- Every arm runs every seed of its block (paired). Non-finite runs count as failures (F_pi = +inf in the paired comparisons).

## Decision rules (Delta = F_pi(arm) − F_pi(reference), paired per seed; one-sided Wilcoxon signed-rank; Holm over the
## family of each rule; bootstrap 95 % CI reported)
- **D1 (COVER+DC gains where clients differ):** COVER+DC vs COVER-clip in X, Q, L at T = 40: mean Delta ≤ −δ1 with
  δ1 = **TBD-from-pilot** (≥ 0.01), ≥ 60 % of seeds better, Holm-corrected p < .05. PASS per world.
- **D2 (no regret where they do not):** COVER+DC vs COVER-clip in H and S1 at T = 40: mean Delta ≤ +0.010. PASS per world.
- **D3 (data quantity):** COVER+DC+DQ vs COVER+DC in Q: mean Delta ≤ −δ3, δ3 = **TBD-from-pilot** (≥ 0.01), p < .05.
  Safety (if run): mean Delta ≤ +0.010 in X, H, S1.
- **D4 (naive averaging lets the data-rich device dominate):** in Q, FedAvg-n vs COVER-clip: mean Delta on F_pi > 0 and the
  mean over clients 1–4 worse, both p < .05. Also reported for X, H, S1, L (no rule).
- **D5 (departure):** in L, COVER+DC vs COVER-clip on client 4's CE (the departed client): mean Delta ≤ +0.010.
- **D6 (long horizon):** T = 120, COVER+DC vs COVER-clip: X mean Delta ≤ the T = 40 X mean (persistence, no shrinkage beyond
  +0.010); H and S1 mean Delta ≤ +0.010.
- **D7 (PP2):** per arm and world, PP2 − plain is reported with sign counts and blow-up counts (no rule; the small net had
  PP2 blow-ups at (1.0, 0.5)). A deployment claim needs PP2 ≤ plain in every world with 0 non-finite runs.
- Replication (no rule): COVER-clip vs FedNova-clip per world (LM3/LM4/LM6 reference values: X −0.145, H +0.0255, T=120 X −0.216).

## Budget and assignment (TBD-from-profile)
- Runs: T = 40: 5 worlds x 25 seeds x (4 arms + DQ in Q) ≈ 525; T = 120: 3 worlds x 25 x 4 = 300 (≈ 900 T=40-equivalents).
- Machine per block: **TBD** (d1 reference ≈ 530 s per T = 40 run; Kaggle engine runs/hour from the phase-1 profile).

## Analysis
- Script `code/lm/analyze_lm7.py` (to be written and dry-run on the pilot rows before the commit), applying D1–D7 exactly;
  output `code/results/lm/lm7_analysis.txt`.
