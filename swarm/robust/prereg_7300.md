# Preregistration — M0 robustness confirmation on fresh seeds (written 2026-11-22, BEFORE any run on block 7300)

Development data used: `swarm/optim/out/{base7000,r2_7000,fresh7100}.out` (seed blocks 7000/7100) and
`swarm/robust/out/dev7200.out` (block 7200: the new curvature-spread worlds). Block 7300 has never been run.

## Method under test (frozen, = C1 of `swarm/optim/prereg_7100.md`)
- **C1** = training rule BAWB10 (`bsim.make_bdfc(0.05, "bma", pool=True, weights="baw", Rh=10)`: EB-DFC with
  Prop-W bias-aware weights, horizon 10) + PP2 deployment θ̄_t = Σ η_s (s+1)² θ_s / Σ η_s (s+1)².
- Comparators, each tuned the same way: COVER (plain iterate), COVER + PP2, TOP (top-only allocation, COVER's
  aggregation, plain), EBDFC-P + PP2 (π weights; reported, no rule).

## Protocol
- Simulator `swarm/robust/rexp.py` (osim.run on `World3` = bsim.World2 + optional common curvature spread
  `hspread`; with hspread = 0 identical to World2, checked in `selftest.py`).
- World seed 7300, run seed 7301, D = 16, S = 400, T = 40, metric = mean excess over t ∈ {25,30,35,40}.
- Every arm and deployment mode tuned on the same 60-point (η_s, β) grid (`osim.GRID`), best point per mode.
- Worlds (24): {X, H, S1} × {base (h=.6), h=.2, h=1, hhet=.3, hhet=.7, lr0=.02, hspread=.5, hspread=1.0}.
  (hhet = 1.0 was dropped after the dev screen: at lr0 = .2 its tail clients have η h > 2 and local SGD diverges for
  every arm; that is a world-construction failure, not a property of any aggregator.)

## Decision rules
1. **R1, never worse than tuned COVER:** C1 ≤ 1.00 × COVER(plain) in all 24 worlds. Report the count either way.
2. **R2, averaging is not the whole gain:** C1 ≤ 1.00 × (COVER + PP2) in ≥ 20 of 24 worlds and ≤ 1.05 × in all 24.
3. **R3, coverage:** C1 < TOP in every X and H world (16).
4. **R4, curvature robustness:** in the X and H worlds with hhet ∈ {.3, .7} or hspread ∈ {.5, 1.0} (8 worlds),
   C1 ≤ 0.80 × COVER(plain).
5. **Edges:** an optimum on the η_s grid edge (0.007 or 1.5) or at β = .9 is flagged; a rule decided only by flagged
   cells is reported as provisional.
The method is called "confirmed robust in M0" iff R1–R4 all pass.
