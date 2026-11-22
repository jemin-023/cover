# Preregistration — EB-DFC on the small net, fresh seeds 80–99 (written 2026-11-22, BEFORE any run on seeds 80+)

Development data: `dev_s2_s1.json/.txt` (worlds S2, S1; tuning seeds 100–102; dev seeds 0–4). In development the M0
setting (memory gain floor gmin = 0.05) was unstable on the net (offsets drift as θ moves; λ → 0.97 trusts a stale
memory). gmin = 0.5 fixed it. That choice is frozen here.

## Candidate (frozen)
- **C-SN** = arm `EBDFC-W-g0.5` of `code/kill/dfc_smallnet.py` (EB-DFC: first-step offsets, memory gain
  max(1/n, 0.5), exact pooled τ̂² per layer, λ_k = τ̂²/(τ̂² + V_k); Prop-W weights, R = 10) **with PP2 deployment**.
- Comparators: COVER (= harness FedNova+deep) plain; COVER + PP2; FedNova (top-only) plain.
  Reported without a rule: `EBDFC-g0.5` (π weights) plain/PP2, C-SN plain.

## Protocol
- `python code/kill/dfc_smallnet.py 80 20 code/results/dfc/conf_sn80.json` with
  `ARMS=FedNova,COVER,EBDFC-g0.5,EBDFC-W-g0.5`, worlds S2, REV, S1, O, L.
- Server (lr, momentum) tuned on seeds 100–102 per (world, arm, deployment) on `harness.MOM_GRID`; evaluation on 20
  paired seeds 80–99 (never used before). Metric: F_π = mean uniform test cross-entropy over the last 4 evals; also
  mean and worst-client accuracy.

## Decision rules (Δ = C-SN − comparator per seed; "better" = Δxent < 0)
1. **P1 (vs COVER plain):** mean Δxent < 0 and ≥ 14/20 seeds better, in ≥ 4 of the 5 worlds.
2. **P2 (beyond averaging, vs COVER + PP2):** mean Δxent < 0 in ≥ 4 of the 5 worlds.
3. **P3 (no regret):** no world with mean Δxent > +0.01 vs COVER plain, and no diverged run of C-SN.
4. Worst-client accuracy vs COVER plain is reported for every world (no rule).
