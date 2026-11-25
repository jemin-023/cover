# A COVER-fitted optimizer: theory, M0 evidence and a preregistered plan

Session 2026-11-21, optimizer track (opus-high). This is the agent's report, saved by the coordinator.

**How this session ran.**
- It started under a no-compute rule. Compute was granted later, CPU-only, through `tools/memguard.sh`.
- The lead withdrew the Sonnet referee and the agy worker. Every proof is therefore self-checked (special cases plus
  numerics, §S), and the prior-art check is from memory (§P).
- The coordinator independently re-derived O2 (n_eff), O5c (weights s^p) and O6 (R_HB, which agrees with Prop 7.5), and
  matched the §E.4 table to `out/fresh7100.out`.

**Layout** (`swarm/optim/`; see `README.md`):
- notes:
  - `theory.md`: statements and line-by-line proofs, O1–O9.
  - `handcalc.md`: hand calculations made before compute was granted.
  - `selfcheck.md`: special cases and corrections.
  - `priorart.md`: the prior-art table.
  - `prereg_7100.md`: the fresh-seed decision rule, written before the run.
- code:
  - `osim.py`: bsim/qsim plus averaging modes, an oracle-Bayes floor estimator, and oracle DFC and un-filter arms.
  - `selftest.py`: reproduces bsim to 1e-12.
  - `exp.py` + `runjobs.sh`: tune one arm per job on a 60-point grid; every deployment mode is tuned separately.
  - `tab.py`.
  - checks: `verify.py`, `verify_o3b.py`, `verify_o5b.py`, `floor.py`.
- `jobs/`: the job lists for each round.
- `out/`: every output.

**Tags.**
- PROVEN (self-checked): full proof in `theory.md`, plus a hand special case, plus a numerical check.
- CONJECTURED.
- REFUTED.

Everything is in model M0 (quadratic clients) unless stated. Nothing here has run on the small nets or on GPT-2.

---

## 0. Verdict

1. **The big lever is already pulled.**
   - In M0, COVER's error is dominated by a fixed-point bias: the step tilt T1 plus the participation tilt. EB-DFC
     removes it.
   - The new sample floor (O4, PROVEN) is X .0030, H .0027, S1 .0013.
   - Against that floor, EB-DFC sits at 1.8–2.9× and the incumbent (Prop W, R=10) at 1.6–1.7× (development seeds
     7000, §E.2; `handcalc.md` H2's own table, on a different seed block, gives 1.9/1.9/3.3 and 1.8/1.6/1.7).
   - So no optimizer can deliver another large factor in X or H.
2. **The recommended optimizer is a deployment rule, not a new step rule: polynomially increasing-weight iterate averaging (PP2, weights ∝ η_s(s+1)²).**
   - Train as now (EB-DFC, Prop-W weights, heavy-ball server, re-tuned). Deploy and evaluate
     θ̄_t = Σ_{s≤t} η_s(s+1)²θ_s / Σ_{s≤t} η_s(s+1)².
   - Cost: one server buffer; nothing on the clients; no extra payload.
   - Development, seed 7000: PP2 improves every arm in every base world (COVER, EB-DFC, incumbent) by 2–13 %.
   - Robustness: in 9 worlds it is better or tied for EB-DFC and the incumbent everywhere, except the incumbent at
     X h=.2 (+3 % in §E.3: .33 → .34; +1.9 % on the fresh seeds of §E.4: 1.019).
   - Fresh seeds 7100: the preregistered candidate passes (§E.4).
3. **Why it works (PROVEN: O5, O5b, O5c).**
   - Averaging cannot remove bias; it averages noise.
   - Under exact DFC, the averaged iterate's noise term is independent of the server step. This is an exact pathwise
     identity.
   - But EB-DFC's fixed point keeps drifting as its offset memory sharpens. Uniform averaging inflates that converging
     bias by up to 2× (O5b).
   - Weights ∝ s² cut the inflation to 1.2× and keep 56 % of the noise window (O5c).
   - This explains the screen:
     - uniform or suffix (Polyak–Juditsky) averaging helps oracle-DFC (frozen bias) and S1;
     - it hurts EB-DFC in X by 6–14 %;
     - PP2 helps everywhere.
4. **Weights.** O3 (gauge identity) plus O6 derive the bayes track's Prop W from the server dynamics.
   - The bias term is Σ_k(ν̃_k−π_k)²m_k, with effective weights ν̃ and per-client memory error m_k.
   - The horizon R is the per-client effective number of samples in the averaging window (R_HB for heavy ball).
   - This explains why R=10 fits at h=.6 and fails at h=.2.
   - A dynamics-derived horizon (WHB, which needs the true curvature) beats R=10 without averaging: X h=.2 0.95×,
     H h=.2 0.94×.
   - With PP2 the advantage disappears. It needs the curvature, so it is not recommended; it stays a diagnostic.
5. **Refuted directions.**
   - Direction 1, server un-filtering φ̂ on its own: measured 1.88× worse in X and 1.24× worse in H (0.52× in S1),
     as O8 predicts.
   - Direction 4a, per-client local lr to equalise the filter: impossible on any interval (O7). Under DFC it is
     unnecessary (O1).
   - Uniform or tail averaging as a default: hurts X (O5b).
6. **S1 / IID non-regret.**
   - EB-DFC with the exact unbiased pooled τ̂² is 1.02–1.03× COVER at h=.6 and 1.10× at h=.2, on both seed blocks.
     It is not non-regret.
   - The unbiased τ̂² is larger than 08's biased one, so it corrects more in IID worlds.
   - Adding PP2 gives 0.90× tuned COVER at h=.6 but still 1.10× at h=.2.
   - The incumbent+PP2 is non-regret on fresh seeds: 0.49× (h=.6) and 0.86× (h=.2).

---

## 1. Directions ranked

| rank | direction | verdict | where |
|---|---|---|---|
| 1 | 3, iterate averaging (finite-T, metric-specific) | adopt as PP2 (polynomial weights), not uniform or tail averaging | O5, O5b, O5c; §E |
| 2 | 6, combine with EB-DFC: weights from dynamics | Prop W explained (O3, O6); the dynamics horizon helps without averaging; recommendation stays R=10 + PP2 | O3, O6; §E |
| 3 | 2, (η_s, β) schedule from the finite-T recursion | under averaging the optimum moves to β=0 and η_s ×4–10, as O5a predicts; no separate schedule needed | O5a; argmins in §E |
| 4 | 5, amplified 1–2-step weak reports | under DFC this is variance-only (O1). COVER's π weights are 0.22 noise-efficient (O2b; measured 0.21–0.22 with oracle DFC). Leave-current-out rolling clip binds for any \|R\| and is fixed-point-neutral under DFC (O9) | O1, O2b, O9 |
| 5 | 4, per-client local lr / local momentum | REFUTED as a tilt fix (O7); a variance knob under DFC | O7 |
| 6 | 1, server step from ‖y‖/‖z‖ (un-tilt at server) | REFUTED as a standalone fix (O8; 1.88× worse in X). Memoryless consistency with Horvitz–Thompson weights needs the exact curvature | O8 |

---

## 2. The optimizer: EB-DFC-W-PP2 (exact spec)

**Server state, per block b:**
- θ_b and the momentum m_b;
- the PP2 accumulator A_b (adapter-sized) and the scalar Z;
- the EB-DFC memory δ̂_{kb}, n_{kb}, V_{kb}, the pooled τ̂²_b and λ_{kb}.

```
for t = 0..T-1:
  eta_t = lr0/(1 + t/20)
  w_t = eta_t*(t+1)**2 ;  A_b += w_t*theta_b ;  Z += w_t ;  deployed_b = A_b/Z   # evaluate THIS model
  allocation: exactly COVER's (weak: floor(rho s + u) full-depth steps; FFA-LoRA B blocks)
  send theta and v_kb = lam_kb dh_kb - sum_j pi_j lam_jb dh_jb (0 if client unseen)
  client k: plain SGD with gradient g - v_kb for a_k steps; report y_kb (FedNova path average),
            z_kb (first-step gradient; omitted if a_k = 1), a_k
  server, per block:
    weights: Prop W, R = 10 (bayes incumbent)      [option C2: pi renormalised]
    clip (GPT-2 only): cap = 2 * median of this block's report norms over the previous 3 rounds
                       (current round excluded; O9)
    g_b = tau_eff * sum_k w_k clip(y_kb);  m_b = beta m_b - eta_t g_b;  theta_b += eta_s m_b
    EB-DFC memory update from z (08 §3); pooled unbiased
      tau2_b = max(0, [Q - sum p_k(1-p_k)V_k]/(1 - sum p_k^2)),  p = pi over seen clients
    lam_kb = tau2_b/(tau2_b + V_kb)
```

**Costs.**
- Clients: unchanged.
- Payload: unchanged relative to EB-DFC.
- Server memory: one extra adapter copy (A), plus EB-DFC's K copies. Server compute: O(D) per round.
- FFA-LoRA: A is frozen, so averaging B is exactly averaging ΔW = BA.
- Training continues from θ_t. The average is used only for deployment and evaluation.

**Tuning.**
- Use the existing (η_s, β) grid, with η_s extended to 1.5 (or 3).
- On the h=.6 base worlds, PP2 optima are β=0 with η_s between .3 and 1.0.
- At h=.2 some optima sit at the 1.5 edge.

---

## 3. Theorems (short statements; full proofs in `theory.md`)

| id | statement | tag | numerical check |
|---|---|---|---|
| O1 | Under exact DFC, any per-client gains (unnormalised or operator-valued), per-client local lr and step laws keep θ* as the unique mean fixed point. In the smooth heterogeneous case, any positive scalar gains keep stationary fixed points. | PROVEN | implied by the ε=0 case of O3 |
| O2 | A de-filtered a-step local SGD report estimates ∇F(θ) with variance σ²/n_eff, where n_eff = (Σu^i)²/Σu^{2i} = (2−x)(1−u^a)/(x(1+u^a)) ≤ a for all x ∈ (0,2), and ≤ (2−x)/x for x ∈ (0,1]; for x ∈ (1,2) the cap fails exactly for odd a (x=1.5, a=3 gives 3/7 > 1/3) and holds for even a (a=2: 0.20, a=4: 0.29, both < 1/3). This is Kish's effective sample size. | PROVEN | `verify.py` V1: 15 cases, ratio .998–1.004 |
| O2b | Under exact DFC, sample-weighted aggregation of raw deltas is ≥ 8/9 noise-efficient for any step counts. COVER's π weights are .22-efficient. | PROVEN | V2: worst .916. Oracle DFC π vs sample weights: .00375/.00082 → .22 (X), .21 (H, S1) |
| O3 | Gauge identity: H(θ°−θ*) = Σ_k(ν̃_k−π_k)e_k, so excess = Σ_i(1/2h_i)Σ_k(ν̃_k−π_k)²m_k. It contains T1/T1b (λ=0) and T2 (e=0). | PROVEN | `verify_o3b.py`: 6/6 cases within 1–2 se; `verify.py` V3: 3 more cases, two exact, one single chain (gpt2 x=.12) 22 % off; that instance was not re-run, the x=.12 setting is re-checked on three fresh draws in `verify_o3b.py` |
| O4 | Sample floor for any algorithm with COVER's query counts (closed form): X .00298, H .00273, S1 .00131. | PROVEN | `floor.py`: oracle-Bayes MC .00311 / .00281 / .00131, ≥ the closed form (Jensen) |
| O5 | Pathwise ΣG_s e_s = −Σζ_s − B for heavy ball with random gains, so the G-weighted average's noise is independent of (η_s, β). | PROVEN | V5: residual ≤ 3e-16 |
| O5b | Suffix averaging inflates a running-mean bias by κ = (t/W²)Σ_m(2(m−t0)+1)/m ∈ [1, 2). | PROVEN | `verify_o5b.py`: within 0.3 % |
| O5c | With weights s^p: inflation 2(p+1)/(2p+1), noise window (2p+1)/(p+1)². For p=2: 1.2 and .56. | PROVEN (continuum limit) | discrete t=30 within 2 % |
| O6 | Heavy-ball horizon R_HB = (1−β)(2(1+β)−G)/(G(1+β)). PA deployed MSE = Σ(ω−π)²m + Σω²σ²/N_k, minimised by Prop W with s²/(a_kR) → σ²/N_k. Capped version by KKT. | PROVEN | V6: 4 cases within MC error |
| O7 | No per-client lr or local momentum makes the filters proportional on an interval when step counts differ (polynomial-degree argument). | PROVEN (Lean: exact degree for plain SGD, heavy ball and Nesterov, `Optim2.degree_P`, `Fixes2.hb_degree`, `nest_degree`; plain-SGD interval argument `Fixes2.t1c_interval`; momentum steps 4–7 [derived, Lean pending]) | hand case with steps (2,1) |
| O8 | (a) Exact de-filtering in COVER gives fixed point ν/Σν (= ν on the GPT-2 law, where Σν = 1). (b) With Horvitz–Thompson weights it gives exactly θ* (memoryless). (a′) As a standalone fix it is 2.4–3× COVER's tilt in X. | (a), (b) PROVEN; (a′) REFUTED as an improvement | COVER-UNF: X 1.88×, H 1.24×, S1 0.52× COVER |
| O9 | With a cap independent of the current report, E clip(s+n) = κs with κ ≥ 0 (κ > 0 if n has a density near 0), for spherically symmetric n. So clipping is fixed-point-neutral under DFC. | PROVEN (a defect was found and fixed). Lean-verified: E⟨f(s+n),s⟩ > 0 (`Fixes3.kappa_pos`); E f = κs is not formalised | V7: κ ∈ [.054, .994], perpendicular part ≤ .0015 |

---

## 4. Predicted gains

**Before compute (handcalc H7).**
- I predicted −10 to −30 % for uniform averaging on EB-DFC. That was wrong in X: it is +6 to +14 %.
- Cause: I treated EB-DFC's bias as frozen; it drifts (O5b).
- The prediction does hold when the bias really is frozen (oracle DFC): −8 % with PA3, −14 % with PP2.

**After the screen (M0; D=16; same 60-point grid for every arm and mode).**
- Assumptions: quadratic common-H M0; the GPT-2 participation, step and crash law; the measured X/H/S1 heterogeneity
  and noise.
- Fresh-seed effect of PP2:
  - incumbent+PP2 vs incumbent: X −4 %, H −6 %, S1 −12 %;
  - EB-DFC+PP2 vs EB-DFC: X −7 %, H −9 %, S1 −12 %;
  - COVER+PP2 vs COVER: X −5 %, H −10 %, S1 −12 %.
- Distance to the floor: incumbent+PP2 is at 1.68× (X), 1.57× (H), 1.46× (S1).

**GPT-2 (CONJECTURED): −2 to −10 %.**
- The mechanism needs a noise-dominated tail and a slowly converging bias.
- Non-convex weight averaging inside a basin (the SWA literature) usually helps further.
- Risk: early excursions entering the average. s² weighting gives round 5 about 1/50 of round 40's weight per unit lr.

---

## 5. Preregistered test plan

### qsim / osim (M0)

| test | setup | pass rule | status |
|---|---|---|---|
| Q-floor | floor closed form vs every arm | all arms ≥ floor − 2se | holds; the lowest implementable arm is .00191 in S1, against .00131 |
| Q-PP2-fresh | `prereg_7100.md` | see the file | run; PASS (§E.4) |
| Q-edge | h=.2 rerun with η_s ∈ {1.5, 2, 3} for C1 and C2 | settles the three edge optima; C1 passes the stress rule if ≤ 1.03× | not run |
| Q-multi-curvature | bsim world, per-coordinate curvature log-uniform on [0.06, 1.2] inside each block, D=16; arms COVER / EB-DFC-P / incumbent, each plain and PP2 | PP2 ≤ 1.00× plain for every arm; kill if > 1.03× | not run |
| Q-clip | EB-DFC-P with rolling leave-current-out clip vs no clip, D=1 | within 1.03× (O9); COVER+clip should move | not run |
| Q-WHB-est | curvature-free estimate of R_HB (needs a per-block curvature estimator; open) | only if one is found | not run |

### GPT-2 (lead runs; `code/lm/fedlora.py`)

- **Arms:** COVER-clip, COVER-dfc (exact pooled τ̂²) and COVER-dfc-W (Prop W, R=10), each plain and with PP2.
- **PP2 implementation:** about 10 lines in `run`. Keep `A[l]` and `Z`; at each evaluation swap in A/Z, evaluate,
  swap back.
- **Worlds and seeds:** X, H, S1; fresh seed block ≥ 200.
- **Grid:** the LM2 4-point grid plus (0.5, 0) and (1.0, 0) for the PP2 arms.
- **Primary rule:** COVER-dfc-W-PP2 ≤ COVER-dfc-W − 0.5·SE_paired in ≥ 2 of 3 worlds, and not worse by more than
  1 SE_paired in any world.
- **Secondary rule:** the same comparison for COVER-clip-PP2 vs COVER-clip. This isolates the deployment rule.
- **Kill:** PP2 worse in ≥ 2 worlds.
- **Diagnostics:**
  - per-block φ̂ = ⟨y_0, z_0⟩/‖z_0‖² for client 0, which measures how saturated the local runs are (η·h·s on GPT-2);
  - the PP2 mass on rounds ≤ 10.

---

## E. Evidence

### E.1 Checks of the PROVEN claims
`out/verify.out`, `out/verify_o3b.out`, `out/verify_o5b.out` and `out/floor.out`, as summarised in §3.

### E.2 Development screen
Seed 7000/7001, D=16, h=.6, S=500. Files: `out/base7000.out`, `out/r3_7000.out`, `out/r2_7000.out`.

Numbers in parentheses are ratios to tuned COVER (plain). PA3 = uniform averaging from round 3; PP2 = polynomial
weights.

| arm | X plain | X PA3 | X PP2 | H plain | H PA3 | H PP2 | S1 plain | S1 PA3 | S1 PP2 |
|---|---|---|---|---|---|---|---|---|---|
| COVER | .01431 (1.00) | 1.00 | 0.98 | .00617 (1.00) | 0.98 | 0.91 | .00375 (1.00) | 0.97 | 0.88 |
| EB-DFC, exact pooled τ̂² | .00530 (.37) | .42 | .35 | .00477 (.77) | .81 | .72 | .00387 (1.03) | 1.00 | .92 |
| incumbent (BAWB10) | .00524 (.37) | .45 | .36 | .00456 (.74) | .81 | .70 | .00225 (.60) | .52 | .52 |
| Prop W R=10 on exact pooled τ̂² | .00522 (.36) | .45 | – | .00453 (.73) | .79 | – | .00226 (.60) | .56 | – |
| WHB (R = R_HB, true h) | .00516 (.36) | .52 | .37 | .00444 (.72) | .89 | .71 | .00238 (.64) | .53 | .52 |
| WPA5 (R = W_eff) | .00532 (.37) | .45 | .35 | .00467 (.76) | .78 | .69 | .00247 (.66) | .50 | .54 |
| oracle DFC, π weights | .00375 | .00346 | .00322 | .00364 | .00347 | .00318 | .00361 | .00347 | .00317 |
| oracle DFC, sample weights | .00082 | .00070 | .00070 | .00078 | .00070 | .00070 | .00077 | .00070 | .00070 |
| COVER-UNF (true de-filter) | .02695 (1.88) | | | .00767 (1.24) | | | .00196 (.52) | | |

- Participation-corrected horizons (WHBP, WPAP5, WHBPM) are worse than R=10 everywhere (X .38–.40, H .76–.80,
  S1 .62–.64).
  - So the P_k factor in hand argument H6 is wrong in practice. Per-round renormalisation already accounts for
    participation.
- Prop W on the exact pooled τ̂² matches the bayes BMA-pool version to within 1 %.

### E.3 Robustness
Seed 7000, S=300, file `out/r2_7000.out`. Entries are ratios to tuned COVER (plain), shown as plain → PP2.

| world | EB-DFC-P | Prop W R=10 (exact τ̂²) | WHB (true h) |
|---|---|---|---|
| X h=.2 | .31 → .30 | .33 → .34 | .31 → .35 |
| H h=.2 | .75 → .75 | .85 → .84 | .80 → .85 |
| S1 h=.2 | 1.10 → 1.10 | .91 → .84 | .91 → .84 |
| X h=1 | .37 → .34 | .32 → .30 | .34 → .31 |
| H h=1 | .75 → .69 | .60 → .58 | .64 → .58 |
| S1 h=1 | 1.01 → .90 | .53 → .45 | .57 → .41 |
| X hhet=.7 | .16 → .14 | .16 → .15 | .16 → .15 |
| H hhet=.7 | .45 → .39 | .43 → .40 | .43 → .40 |
| S1 hhet=.7 | 1.00 → .81 | .70 → .55 | .72 → .55 |

- At h=.2, R=10 loses to π weights by 8–13 % in X and H, which replicates the bayes caveat.
- WHB cuts that loss to 2.5–6 % without averaging.

### E.4 Fresh seeds 7100/7101
File `out/fresh7100.out`. Decision rule from `prereg_7100.md`, written before the run.

| world | COVER | COVER+PP2 | EB-DFC-P | C2 = EB-DFC-P+PP2 | incumbent | C1 = incumbent+PP2 | C1/incumbent | C2/EB-DFC-P |
|---|---|---|---|---|---|---|---|---|
| X h=.6 | .01430 | .01359 | .00541 | .00504 | .00521 | .00500 | 0.960 | 0.931 |
| H h=.6 | .00628 | .00568 | .00489 | .00447 | .00456 | .00429 | 0.942 | 0.914 |
| S1 h=.6 | .00392 | .00344 | .00401 | .00353 | .00217 | .00191 | 0.880 | 0.881 |
| X h=.2 | .05045 | .04967 | .01551 | .01519 (edge) | .01703 | .01735 (edge) | 1.019 | 0.980 |
| H h=.2 | .01665 | .01687 | .01270 | .01257 | .01429 | .01436 (edge) | 1.005 | 0.989 |
| S1 h=.2 | .00716 | .00720 | .00784 | .00787 | .00666 | .00616 | 0.926 | 1.003 |

**Decisions.**
- **C1: PASS.**
  - Base worlds: 3/3 ≤ .97 (all ≤ 1.02).
  - Stress worlds: max 1.019 ≤ 1.03.
  - Two stress optima sit on the η_s = 1.5 edge, so those cells are provisional. A larger η_s can only lower C1's
    value.
  - Base-world optima are interior: (.75, 0), (.5, 0), (.5, 0).
- **C2: PASS.** Base 3/3 ≤ .97; all six worlds ≤ 1.003.
- **S1 non-regret against tuned COVER:**
  - C1: 0.49 (h=.6) and 0.86 (h=.2). Met.
  - C2: 0.90 (h=.6) and 1.10 (h=.2). Not met at h=.2; this is EB-DFC's own IID price.
- **Absolute standing:** C1 is 0.35 / 0.68 / 0.49× COVER, and 1.68 / 1.57 / 1.46× the floor (X / H / S1).
- **Still open at h=.2:** the incumbent's weights stay 1.12–1.14× worse than π-weight EB-DFC in X and H. PP2 does not
  fix that; it is a weights problem. The dynamics horizon (O6) points at the fix, but it needs a curvature estimate.

---

## S. Self-check log (replaces the referee log)

Full detail in `selfcheck.md`.

| claim | special case or check | outcome | correction made |
|---|---|---|---|
| O2 | hand case a=2; closed form; 15 Monte Carlo cases | match; MC within 0.4 % | – |
| O2b | hand case with steps (2,1): efficiency .992 at u=.5; numeric worst case | .916 ≥ 8/9 | bound restated as t ∈ [σ²/(1+u), σ²] |
| O3 | 2 clients, steps (2,1): he = −xε/(4−x) both ways; GPT-2-law chains | within 1–2 se | first single chain was MC noise; redone with 8 chains |
| O4 | K=2 hand case; n=0 reproduces 07's coverage floor; oracle-Bayes MC | match | unit slip (h/2 vs 1/(2h)) in the hand c-term fixed |
| O5 | β=0 hand case; machine-precision check | match | caveat noted: blocks with no reporter freeze m (never happens here) |
| O5b | κ formula vs MC | match | value at t=30 corrected from 1.89 to 1.87 |
| O6 | β=0 gives (2−G)/G; G=1 gives 1; 4 MC cases | match | – |
| O7 | steps (2,1) | filters proportional only if η_2 = 0 | – |
| O9 | two-point noise (d=1, n=±2, s=1, c=1) | defect: gives κ = 0 | statement fixed to κ ≥ 0, with κ > 0 under a density near 0 |

Two wrong pre-compute positions are recorded rather than hidden:
- the averaging prediction (H7), corrected by O5b;
- the participation factor on R (H6), refuted by E.2.

## P. Prior art

From memory; entries the agent is unsure of are marked [unverified] in `priorart.md`.

**Known tools that this work uses:**
- server-side weight averaging (SWA) in FL: Caldarola et al. 2022;
- Polyak–Juditsky and tail averaging;
- polynomial or increasing-weight averaging: Shamir & Zhang 2013 [unverified exact form]; Lacoste-Julien et al. 2012;
- Kish effective sample size; the Kantorovich inequality;
- the clipping symmetry argument: Chen, Wu, Hong 2020;
- T1's curvature tilt is close to Charles & Konečný 2020/21.

**Plausibly new, pending a primary-source search:**
- O3 gauge identity: SCAFFOLD-type correction errors map to effective-weight deviations;
- O5b/O5c: when averaging hurts a control-variate method, and why p=2;
- O6: Prop W's horizon derived from the server dynamics;
- O4 as a headroom certificate for this allocation;
- O7 (simple; may be folklore).

None of FedAvgM, FedAdam/Yogi, FedNova, SCAFFOLD, FedDyn, FedLin, Scaffnew/ProxSkip, FedPD or FedExP analyses iterate
averaging against a drifting control-variate fixed point.
