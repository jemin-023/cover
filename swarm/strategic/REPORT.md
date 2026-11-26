# Direction #2: strategic clients (2026-11-26), dev only

Doc `02_math/12_strategic_clients.md`. Lean `lean/Audit/Strategic.lean` (23 theorems, standard axioms, built; not yet in
`Audit.lean`/`Axioms.lean`/`STATUS.md`). Numbers `summary.txt`, `out/tables.txt`.

- **Negative (main):** COVER+DC+DQ as specified is capturable by two self-reports (huge n and huge s² clamp τ̂² at 0,
  then w_a = 1/(1+εW) → 1). Dev X: ω .67–.78, F_π ×14–23. Fix: server-side ŝ² (innovation variance of z) plus the cap
  w ≤ 2π. That gives ω .20, ×0.99, at zero honest cost. In IID worlds the cap is the only guarantee.
- **Positive:** DC decouples influence from weight channels at its fixed point (ω_a = (1−λ)ν̃_a + λπ_a). The gauge-free
  memory is self-cancelling for z-only lies (bias ∝ π_a − ν̃_a).
- **New channel:** a z-lie by a client that ignores its own correction shifts every honest client by λπ_a b (X ×7.9).
  The influence ledger (corrected-first-step agreement C, y/z self-consistency Y, memory lever M, realised weights W)
  flags it, with zero false positives on iid honest clients.
- **Limit:** a consistent fake optimum has ω = π(1+κ)/(1+κπ) (dynamic) or π(1+κ) (static). It is indistinguishable from
  a genuine unique-domain client (bit-identical trajectories in M0). So the ledger makes dominance visible, not lies
  provable.

## Small-net test (2026-11-27, preregistered, seeds 340–359)
`code/kill/strategic_smallnet.py`, prereg `code/results/strategic/prereg_strategic_sn.md`, result `conf340_rules.txt`.
Capture real (DQ: +.41…+1.04 nats honest xent, W .96–.98); ŝ² + cap 2 bounds it (+.007…+.079, ≤ 0.2× DQ's damage, w/p ≤ 2)
at no honest cost; R2 "neutralise ≤ +.01" FAILS 3/4 (claimed-n lie keeps the 2× cap weight).
