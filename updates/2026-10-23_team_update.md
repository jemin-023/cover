# Where we stand: federated LoRA on weak, scattered devices (23 Oct 2026)

Theme 1, Problem 1. Weak devices must contribute meaningfully (R2), training must survive dropout (R3), and a
data-rich device must not quietly dominate (R4). This note summarises 21–22 Oct and is self-contained. File
paths point into the shared `iitb/` folder if you want the detail.

---

## TL;DR

1. **Our first method (CHORUS, empirical-Bayes aggregation with per-client memory) is a dead end.** The theory
   holds, but on the small-net testbed a *tuned* simple baseline ties it. That baseline is **FedNova (uniform
   weights) + server heavy-ball momentum**. It ties CHORUS on target loss and beats it on worst-client accuracy by
   ~2 pts, in steady state and under outages or departure (10 paired seeds).
2. **We tested your PROJECT_PLAN ideas (cap + step-norm on FFA-LoRA).** The cap math is exactly right. Cap +
   step-norm is a **trade-off** by your own pre-registered rule: worst-client +5.1 pts, mixture accuracy −4.7 pts,
   jitter 3×. Step-norm **hurts** when the data-rich client is also the weakest device. Local Adam(W) erases
   most differences between aggregation rules.
3. **New direction, with a proved theorem: the coverage floor.** Weak devices that train only the top LoRA
   layers leave the lower layers fitted to the strong clients' data. We prove that *no* aggregation rule can fix
   this from lower-layer reports. That includes FedNova, MIFA, FedVARP, CHORUS, and any server momentum or Adam.
   This explains why every aggregation tweak ties the baseline.
4. **The cheapest fix works on the testbed.** At the same FLOPs, a weak device runs half as many steps but
   backpropagates through all layers. Target loss F_π drops in **every** world (−0.05 to −0.09 nats, 7–9/10
   fresh seeds), bigger than anything CHORUS ever gained. It narrowly **missed our pre-registered bar** in one
   world (7/10 seeds, needed 8/10).
5. **Bar for a "breakthrough":** theorem ✅, implementable ✅, novelty ⚠️ medium, pre-registered empirical win ❌.
   No single method wins without a trade-off.

---

## Ground rules we've been working under

- **No big-model training.** Everything runs on numpy: a quadratic toy and a small MLP (16-64-64-8) with LoRA-style
  adapters, 5 heterogeneous clients and 200 rounds (~10 s per run on CPU). The math is the main deliverable.
  Experiments only confirm or refute it.
- **Every result is logged** in `WORKLOG.md`, wins and failures alike, with a claims scoreboard (C1–C31).
- **10 paired seeds or it doesn't count.** Our early 3-seed results were optimistic: worst-client accuracy fell by
  3 pts for every arm at 10 seeds, and the gaps between methods shrank.
- **Baselines are tuned as hard as our method.** Each arm gets its own server optimizer, tuned on held-out
  seeds 100–102 over momentum and Adam grids.

### Test worlds and metrics (used in every table below)

| world | what it is |
|---|---|
| S2 | default: 5 heterogeneous clients; client 4 is a small, unique domain on a weak device |
| REV | reversed compute: the data-rich client 0 is the weakest device (top layer only, 50 % availability) |
| S1 | IID clients (harmlessness check: fairness rules shouldn't hurt here) |
| O | client 4 offline in rounds 60–110 |
| L | client 4 leaves for good at round 15 |

**F_π:** uniform-weighted mean cross-entropy over clients; lower is better. **worst:** worst-client accuracy.
**mixt:** data-weighted accuracy, which favours FedAvg. **jitter:** round-to-round fluctuation.
A result written "(9/10)" means it was better on 9 of 10 paired seeds.

---

## Phase 1 (21 Oct): CHORUS: theory held, practice didn't

**Idea.** Treat each client update as a noisy, possibly stale measurement of its gradient. Pool the updates by
empirical Bayes (random effects) towards an explicit target weighting π, and keep a staleness-aware memory per
client.

**What held up (verified numerically, mostly to ~1e-15):**
- **"Quiet dominance" decomposition.** FedAvg's effective weight is ∝ p_k·τ_k·ρ_k (data share × local steps ×
  availability), so it is roughly quadratic in data share. On the toy, 50 % of the data gave 82 % of the weight.
  Uniform weights alone don't fix it: the strong client still got 62 % through extra steps. This is a nice,
  explainable framing of the word "quietly" in the problem statement.
- **Influence ceiling and floor.** A client's weight saturates as its data → ∞ (closed form matches).
- **The EB weights equal the Donahue–Kleinberg optimal weights** (exact, 1e-17).
- **On the toy, CHORUS beats MIFA.** It hits the target weights, with distance 0.269 vs 0.353, jitter 0.059 vs
  0.258, and a 4× smaller outage shock.

**What didn't:**
- Exact LoRA aggregation gave no accuracy gain on the small net. Its capacity gap was later closed by FFA-style
  adapters with a gradient-SVD A (see Phase 2).
- **Permanent early departure of a weak client with unique data.** Plain CHORUS loses most of that client's fit
  (0.282 vs 0.327 had it stayed). Curvature memory and Laplace exit summaries didn't fix it. A function-space exit
  memory did (0.387), at a cost to the other clients, but the idea is already published (FedRevive, NeurIPS'26).

## Phase 2 (22 Oct, morning): your plan + strong baselines

| test | result | verdict |
|---|---|---|
| Cap math (γ = 1.5, κ = γ/\|S\|) | your 3 worked examples exact; 6 properties hold on 2000 random cases; §10.3 and §13.1 numbers re-derived ✅ | WORKED |
| A5 cap + step-norm vs A1 FedAvg (S2, 3 seeds) | worst +5.1, mixt −4.7, jitter 3× (the noise amplification your §13.1 predicted) | TRADE-OFF |
| Cap alone (A3) | +1.2 worst: dominance flows mostly through steps, as your §10.3 says | small effect |
| IID world S1 | all arms within 0.6 pts | harmless ✅ |
| REV world | step-norm **cuts** worst-client 0.365 → 0.300: FedAvg's compute bias was accidentally rebalancing | ❌ step-norm can hurt |
| Local Adam instead of SGD (E15) | Adam gives sign-like steps, so update magnitudes stop carrying information; all rules ≈ FedNova | differences vanish |
| FFA-LoRA, A = gradient-SVD basis, train B only (E16) | exact aggregation **and** matches inexact LoRA (0.484 vs 0.480) | WORKED: use this |
| Server Adam (E17) | hurts CHORUS, rescues the baselines (FedNova jitter 0.256 → 0.026) | baselines get stronger |
| **Server momentum (E18)** | FedNova-unif + momentum (β = 0.5, tuned): ties CHORUS on F_π, beats it on worst by ~2 pts | **strongest baseline** |
| Outages / departure (E19) | CHORUS still no edge. MIFA + momentum serves the absent client best (+4.3 pts in L) but costs mixt −4.8 and F_π +0.10 | CHORUS ❌ |

## Phase 3 (22 Oct, evening): search for a genuinely new result

We ran a literature sweep with 6 parallel agents plus an arXiv check, then tested 8 candidate ideas fast.

| idea | outcome |
|---|---|
| Influence × dropout × efficiency frontier on static weights | KILLED: classical (Cummings+ NeurIPS'22, DP-FedAvg caps) |
| Strategyproof weights (clients can't gain by misreporting) | KILLED: a Sybil twin pair grabbed 0.83 of the weight; FedNova-unif is already proof against misreported n |
| Doubly-robust / IPW participation correction | KILLED: it is FedVARP's estimator; also a trade-off, and harmful in REV |
| Optimizer-invariant estimation (un-precondition Adam, then pool) | PARKED: not tested |
| **Coverage (weak devices' lower layers)** | **SURVIVES**: became the theorem below |
| **Cross-block borrowing** | **SURVIVES**, with a trade-off |
| Function-space memory for departed clients | KILLED for novelty (FedRevive, FedEcho) |
| Two-way fixed effects (shared drift + persistent offsets) | KILLED for novelty (CROWD, FedAR); still useful as a diagnostic |

### The surviving result: the coverage floor (`02_math/07_coverage_floor.md`)

**Theorem 7.1 (proved, verified numerically).** Suppose every block is aggregated only from the clients that
train it. Then block b has an irreducible error floor, even with infinitely many noiseless reports:

```
E‖ĝ_b − g_π,b‖²  ≥  D_b τ_b² ( Σ_{k not training b} π_k²  +  Π_out² / n_b )
```

Here D_b is the block size, τ_b² is the between-client heterogeneity in that block, Π_out is the target weight of
the clients that skip block b, and n_b is the number of clients that train it. The floor doesn't shrink with
rounds, local steps or tuning. **Corollary:** the strong baseline (FedNova + any momentum or Adam) provably keeps
this floor. This is the "prove the baseline fails" part we needed.

**Exit 1, coverage at equal compute (Prop. 7.3, proved).** A weak device with budget for s top-only steps runs
s/2 full-depth steps instead (in our net, full backprop costs ≈ 2×). This removes the floor whenever the server's
averaging horizon R exceeds a closed-form R* = (2 D_low v_low + D_top v_top) / (s D_low τ_low²). Momentum makes R
large, so the strong baseline is exactly what makes this reallocation pay off.

**Exit 2, cross-block borrowing (Thm 7.2, proved for known covariance).** The server predicts a weak client's
lower-layer gradient from its top-layer report, by regression fitted on the full-depth clients. This cuts the
floor by a factor (1 − R²), optimally among linear rules, at zero device cost. On the small net 1 − R² ≈ 0.09–0.28,
so the predictions are good.

### Confirmatory run (pre-registered before running, fresh seeds 10–19)
Every arm is compared to FedNova-unif with top-only weak clients, and every arm has its own tuned server
optimizer.

| world | coverage ("deep"): F_π | deep: mixt | deep: worst | borrowing: worst | borrowing: F_π |
|---|---|---|---|---|---|
| S2 | **−0.079 (9/10)** | +0.008 | +0.002 | +0.015 (9/10) | +0.090 (0/10) |
| REV | **−0.079 (8/10)** | +0.010 | −0.002 | −0.021 (1/10) | +0.094 (0/10) |
| O | **−0.085 (9/10)** | +0.013 | +0.013 | +0.023 (9/10) | +0.101 (0/10) |
| L | −0.046 (**7/10**) | +0.008 | +0.005 | +0.041 (9/10) | +0.140 (0/10) |
| S1 (IID) | −0.013 (8/10) | +0.002 | +0.005 | −0.002 | +0.019 |

- **Coverage (H1): narrowly NOT MET.** F_π improves in every world with mixture accuracy up too, but L reached
  7/10 seeds against the 8/10 we pre-registered. This is still the most consistent gain we have found.
- **Coverage + MIFA memory (H2): FAILED.** It helps in S2 and O but breaks on departure: F_π +1.12 in L.
- **Borrowing (H3): TRADE-OFF, as pre-stated.** Worst-client +1.5 / +2.3 / +4.1 pts in S2 / O / L, but F_π gets
  worse and REV is hurt. In REV the "weak" clients are the data-rich ones, so predicting their lower layers adds
  error.

### Novelty check (`01_research/sweep/NOVELTY.md`)
| our result | closest prior | difference | risk |
|---|---|---|---|
| Coverage floor (lower bound) | EmbracingFL (2406.15125) has an *upper* bound with a floor, for its own method; SA-FL (ICML'24) proves never-participating *clients* are unlearnable | ours is a lower bound at block level, for a whole class of rules and any server optimizer | medium |
| Cross-block borrowing | InCo (2308.11464) mixes gradients of *present* clients; synthetic gradients (Jaderberg+) | ours predicts a *missing* block of a weak client from other clients, with an optimality statement | medium |
| Equal-compute crossover R* | FedPLT, Fed-pilot, ZorBA allocate layers but have no bias–variance crossover | closed-form R* tied to the server's averaging horizon | medium-high (elementary) |

Not yet done: an OpenReview pass, and the full texts of InclusiveFL, DepthFL and LEFF.

---

## What this means for the PROJECT_PLAN / Round 1 write-up

These are suggestions. Your plan's structure (pre-registration, honest tags, the IID harmlessness check) held up
well and is worth keeping.

1. **Baseline:** "naive averaging" is too weak a comparison. Any "smarter aggregation" claim should be measured
   against **FedNova-unif + tuned server momentum (FedAvgM-style)**. Ours didn't beat it.
2. **FFA-LoRA:** keep it, but initialise the frozen A from a **gradient-SVD basis**, not at random. Then it is exact
   and loses no accuracy.
3. **Local AdamW:** expect the aggregation arms to look nearly identical, because Adam erases the update
   magnitudes that weighting acts on. Either use local SGD for the weighting comparison or report this as a
   finding.
4. **Cap + step-norm:** present it as a trade-off. Always report mixture accuracy next to worst-client, and
   include the REV world, because step-norm can hurt there.
5. **The best lever is compute allocation, not weighting.** "Weak devices: fewer steps, full depth" is cheap,
   maps directly onto Flower `configure_train` (`{lowest_layer: 0, local_steps: ⌊s/2⌋}`), and comes with a
   theorem explaining why aggregation tweaks plateau. The cost: activation memory grows to full depth (fix:
   activation checkpointing), and uplink grows from one block to all blocks.
6. **Use 10 paired seeds** for every headline claim.

## Open questions / next steps
- **Does τ_low² matter on a real LM?** If lower-layer heterogeneity is small, the floor (and the gain) is small.
  This is the one claim the small net can't settle. We need to agree on whether a single small GPT-2 sanity check
  is in scope, given the no-big-models rule.
- **Guard for borrowing:** only borrow when the cross-fitted R² > 0, to avoid the REV harm. Not implemented yet.
- **A finite-sample bound** for plug-in borrowing (currently a conjecture; the toy supports it).
- The optimizer-invariant idea (I4) was never tested.
- **Story decision:** do we lead the submission with (a) your balanced-weights plan, updated with the points
  above, or (b) the coverage-floor theorem plus equal-compute coverage as the contribution, with
  cap / step-norm / CHORUS as the "why aggregation alone plateaus" evidence?

## Where things live
| file | what |
|---|---|
| `WORKLOG.md` | full lab notebook, newest first, claims scoreboard C1–C31 (**start here**) |
| `02_math/02_failure_modes.md` | the quiet-dominance decomposition |
| `02_math/03_chorus.md`, `04_guarantees.md` | CHORUS derivation and guarantees |
| `02_math/07_coverage_floor.md` | coverage-floor theorem, borrowing, R*, protocol and overhead, limits |
| `01_research/sweep/` | literature sweep S1–S7 and `NOVELTY.md` |
| `code/harness.py`, `code/kill/confirm_c1.py` | test harness (all worlds, tuned baselines) and the confirmatory run |
| `code/results/` | every raw output referenced above |
