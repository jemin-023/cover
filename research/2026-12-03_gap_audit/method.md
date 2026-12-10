# Track 2 — Method: dominance (R4), stability and dropout (2026-12-03)

The evidence is exploratory: used seeds and M0 (numpy) simulations only. Scripts and outputs are in `scripts/method/`. The
schedule replica `sched.py` matches 1577/1577 logged step totals, and `m0sim.py` is the M0 model. New math is **[derived, Lean
pending]**. LM9 and LM10 are pending fetch.

M0 numbers depend on the calibration (lr·h log-uniform in [0.02, 1], while GPT-2 measures lr·h·s = 2–55). Quote them only as
directions or ratios.

## 0. One mechanism behind R4, stability and dropout

The following identity is exact **[Lean-checked core (2026-12-09): `Dec09.amplification_identity`, hypothesis i_k ≠ 0; the two code facts it starts from are a reading of the code, not formalised]**:

applied update of client k (before momentum/TR) = −lr·τ_eff·w_k·c_k·y_k = **A_k · c_k · raw_k**, with **A_k = w_k·τ_eff / i_k**

It follows from y = −raw/(lr·i) (`code/lm/fedlora.py:218`) and `delta = -lr*tau_eff*Σ w y` (`code/lm/dc_arms.py:401`).
FedAvg-n has A_k = n_k/n(R) ≤ 1, so it never amplifies.

Distribution of A_k on the full-profile schedule (`s6_amplification.out`):

| client | median A_k | 95th percentile |
|---|---|---|
| 0 | 0.095 | 0.19 |
| 3 | 1.27 | 3.8 |
| 4 | 3.04 | 5.07 |

- In a round whose reporters are {0, client 4 with 1 step}, A_4 = 7.6 and A_0 = 0.19.
- 5 % of rounds have max A ≥ 4.
- In the demo profile (τ_eff = 3.2) A never exceeds 1.07, so the demo cannot show the full-profile instability.

How A_k plays into each requirement:
- **R4.** Client 0's A is small, and that is what curbs it.
- **Stability.** The weak clients' A is large, and in weak-majority rounds the median clip cannot bind.
- **Dropout.** w = 1/|R|, so every absence raises everyone else's A.
- **Trust region.** rtr2-r0 rescales only the norm of the total step. It changes neither A_k nor the direction. It is a principled norm safeguard (Lean algebra) but a patch for the cause.

## Findings (ranked)

### M1 (High). COVER replaces "data-rich dominates" with "few-step clients are over-weighted". The data-rich client pays.
- **Report norms.** `lm8dev/diag_X130.json`, round 0, layer 0: |y| = 0.057 / 0.12 / 0.163 / 1.26 for 40/20/10/2 steps. So |y|·i ≈ 2.3 for every client: local runs are saturated.
- **Paired client gains in X**, LM8 seeds 150–169, D1 excluded (`s3_client_gains.out`), COVER-tr2-clip − FedNova-clip:

| client | 0 | 1 | 2 | 3 | 4 |
|---|---|---|---|---|---|
| median d_k | −0.019 | +0.007 | −0.004 | +0.505 | +0.334 |
| seeds with d_k < 0 | 18/19 | 4/19 | 15/19 | 0/19 | 0/19 |

  - For client 0, p < 1e-3, and its gain ratio is 0.49.
  - Caveat: FedNova-clip ran at server step (0.3,0.5) and COVER at (1.0,0.5).
  - This is a "d_k < 0 = lost gain" sign convention (g = gain over untrained). In absolute terms the cost to client 0 is about 0.02 nats.
- **Compose demo** (one seed, not evidence): COVER-clip gains are −0.071, 0.292, 0.868, 0.153, −0.032.
  - Client 0 ends worse than untrained.
  - The 2-step client takes 72 % of the total gain.
  - Pull is ordered exactly by step count.
- **M0.** The weak clients' over-weighting persists with gradient noise switched off (pull 2.12 / 2.44). So it is systematic step and curvature over-weighting, not noise.
- **Changes a headline.** Yes, R4 wording: SUBMISSION's "0.30 in every block" (`SUBMISSION.md:90`) is a modelled small-net coefficient. The correction note credits EB-DFC, which was dropped on GPT-2.
- **Fix.**
  - State the trade honestly.
  - Candidate (untested): equal step counts, with compute spent on batch size; `08` §2.3 gives 0.0000 tilt with equal steps. Check speed and stability in M0 first.
  - Negative result: an amplification cap A_k ≤ 1 made the M0 excess worse (1.77 → 3.05; `s7_dropout.out`).

### M2 (High). The blow-up channel is predictable, and the method used in the demo is unprotected.
- **Predictor.** Out of sample (seeds outside 130–149), "weak devices are at least half of the reporters in some round t < 10" gives:
  - bad runs in 7/26 flagged seeds vs 1/27 unflagged (Fisher one-sided p = 0.022; `s2b_oos.out`);
  - in-sample LM7 5/11 vs 1/9.
- **M0, clients 0–2 absent in rounds 10–14.** COVER-clip diverges (excess 250 vs 1.77); rtr2-r0 stays at 1.74.
- **Demo.** It runs COVER-clip without a trust region: `code/fl/cover_fl/core.py:28` BASELINE_ARMS and `:32-36` TUNED_HP have no rtr arm, and M4 (#4) is not done.
- **What rtr2-r0 leaves open.**
  - It caps magnitude, not direction.
  - Its round-0 reference assumes some client reports every layer.
  - It does not touch A_k.
- **Falsifiable prediction, written before the LM9 fetch.**
  - X seeds flagged in 170–189: 170, 172, 173, 174, 178, 179, 182, 183, 184, 186, 188. Round-0 weak-majority: 170, 174, 179.
  - L has the same list.
  - QX seeds flagged in 190–209: 190, 191, 195, 196, 197, 201, 205, 206.
  - COVER-clip's LM9 D1 seeds should concentrate in these lists.
- **Fix.**
  - Put rtr2-r0 into Flower (M4).
  - Take the clip reference across rounds or from an anchor client, so it does not collapse with ≤ 2 reporters.

### M3 (High/Med). LM10's influence metric is not a valid dominance measure for COVER.
- **What the share measures.** Share ≈ (w·c·|y|)² / Σ: correlation 0.965 for COVER, 1.000 for FedAvg-n (`s1_share_vs_norm.out`). It is quadratic in weight and dominated by stiff directions.
- **Under COVER, n_k never enters the update**, so ρ_0 is set by the step count.
  - Predicted full-profile ρ_0 in X is 0.21–0.32 (`s4_predict_rho_full.out`), so I2 (≤ 1.25) is close to automatic.
  - In M0, FedAvg-n has ρ_0 = 2.05 while ω_0/π = 4.0: the metric understates real dominance about 2×.
- **The threshold.**
  - Equal-norm envelope for a clipped report: pull ≤ nκ²/(κ² + n − 1), giving **2.29 (16/7) at n = 4 and 2.5 at n = 5**, attained **[Lean-checked: `Dec09.envelope_pull`, `envelope_attained`, `envelope_numbers`; hypotheses: the other reports have norm ≥ c, the clipped one ≤ κc, orthogonal updates, equal voices 1/n, n ≥ 2]**. A plain median clip does **not** give this bound: norms (κc, c, c, 0, 0) at n = 5 give pull 10/3 > 5/2 (`Dec09.envelope_needs_equal_norm`; AUDIT_DISCREPANCIES J01). This matches the demo's 2.26 / 2.39.
  - Reaching 1.25 needs κ ≈ 1.16, and in M0 κ = 1.15 makes the excess worse.
  - The 1.25 bound has no derivation (`prereg_lm10.md:109`).
- **Two definitions of pull.**
  - The dashboard (`code/fl/dashboard/store.js:72-91`, branch `dashboard/v1`) averages over the rounds a client reported.
  - `analyze_lm10.py:60-67` counts absent rounds as s = 0.
  - Demo weak clients: 2.26 / 2.39 under the first definition vs 0.44 / 0.28 under the second. The WORKLOG 12-01 line "weak exceed 1.25" mixes the two.
- **G_0.** It is ill-conditioned (see eval E11) and gives a false positive for a fair outlier in M0.
- **Fix (CPU).** Report a fixed-point or linear-response influence (finite difference with common random numbers, `m0sim.influence`) or the LOO result next to the share. Normalise gains by headroom. Use one pull definition.

### M4 (Med). The median clip is itself a quiet norm channel that penalises distinct domains.
- **Evidence.** In M0 with a fair process and client 0's domain 3× farther: COVER-clip gives ω_0 = 0.173 and excess 0.69, vs plain COVER 0.20 / 0.10.
- **Fix.** Log clip factors by domain on GPT-2.

### M5 (Med). The R3 evidence is narrower than claimed.
- **Partial work.** "Crashed devices still report partial work" holds only for simulated crashes. In Flower a "crash" is a server-planned truncation (`core.py:344-349`), and a real failure or timeout loses the round.
- **Strong-client dropout is never exercised.** AVAIL[0] = 1 and MIDDROP[0] = 0 (`fedlora.py:48-49`). Departure world L covers only client 4.
- **Rejoin is unverified** (PR #15 is not merged). M0: client 0 departing at round 15 gives excess 6.5 (5.2 with rtr) vs 1.77; a rejoin after 10 rounds is harmless.
- **Early transients are invisible.** D1 is checked only at rounds 10, 20, … (`prereg_lm9.md:92`), so rounds 2–8 are not checked.
- **Fix.**
  - Add a client-side deadline that returns i steps.
  - Add a strong-absence world.
  - Evaluate densely in early rounds.

### M6 (Med). The demo misrepresents the method.
- **Zero-step rounds.** `int(0.7035·1 + u)` is 0 in about 30 % of the demo's weak rounds (`code/fl/cover_fl/profiles.py:34`, demo TAU = [8,4,2,1,1]).
- **No amplification visible.** τ_eff = 3.2 hides it.
- **No protection.** There is no trust region.
- **Client 0 regresses on stage.**
- **Fix (CPU).** Give weak demo devices ≥ 1 step and add rtr in Flower.

### M7 (Low/Med). Data under-use costs little; DQ targets the wrong imbalance.
- **Evidence.**
  - n-weighted `mixt` in X: COVER-tr2 3.197 vs FedNova-clip 3.254.
  - DQ / capped π was not adopted (Stage B MIXED/FAIL). It corrects sample-size noise, not the step tilt.

### M8 (Low).
- τ_eff uses planned steps, not realised ones.
- `influence.clip` is the minimum over layers, as SPEC allows.
- The M6 ledger matches SPEC 6.1.

## What is solid
- FedAvg-n dominance is real: its weak clients end worse than untrained (−0.25 / −0.22), and in M0 ω_0 = 0.80. COVER removes this.
- The schedule is reproducible, and `check_inf` showed bitwise neutrality.
- The trust-region algebra is in Lean. In M0, rtr2-r0 neutralises the weak-only divergence at no baseline cost.
- Clients are stateless, so rejoin needs no stale memory.
- The M0 weights reproduce T1's participation tilt ν, which sanity-checks the simulator.
