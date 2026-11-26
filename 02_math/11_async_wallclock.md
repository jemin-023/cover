# 11 — Wall-clock time and asynchrony for COVER (deadlines, buffered async, staleness)

Written 2026-11-26. Everything here is an improvement to, or a check of, **COVER** and **COVER+DC** (`08`, `09`).
Status labels: **[Lean: name]** = the algebraic core builds in `lean/Audit/Async.lean` (21 theorems, standard
axioms only, checked 2026-11-26; Lean found no error in the doc);
**[numeric]** = checked only by a script with saved output in `swarm/async/out/`; **[standard]** = a textbook
result used as a hypothesis, not re-proved. Nothing here is labelled [proved] beyond what Lean checks.

## 0. Summary

1. **The asynchronous tilt is T1 with ν ∝ report rate (Theorem B1).** With buffered asynchronous aggregation (FedBuff),
   COVER's fixed point gives client k the weight ω_k(h) ∝ c_k·Λ_k·φ̄_k(ηh), where Λ_k = λ_k/Σλ is the long-run share of
   reports (λ_k = 1/E[job time], renewal theorem), c_k the per-report weight and φ̄_k the step tilt of `08`.
   Staleness does not move the fixed point; it only affects stability. Numerically, the formula matches literal
   simulation to 3 % (`check_b1.out`).
2. **Which tilt appears depends on the job rule.** Fixed-step jobs (FedBuff default) give Λ_k ∝ speed: fast devices
   dominate (report shares .51/.27/.15/.05/.03 on the GPT-2 speeds). COVER's own allocation equalises job time, so under
   it Λ is nearly uniform (only availability and crashes tilt it) and the *step* tilt φ̄ remains, exactly as in sync.
3. **Horvitz–Thompson fixes the participation part, costs variance (Prop B2).** c_k = π_k/(MΛ_k) gives ω_k ∝ π_kφ̄_k.
   The noise variance per flush rises by the factor (1/K²)Σ_k 1/Λ_k = AM(λ)·AM(1/λ) ≥ 1 (equal π, equal noise), and the
   random total weight adds a composition variance that equal weights do not have. HT cannot remove the step tilt
   (Cor. T1c of `08`).
4. **Under COVER+DC no reweighting is needed (Theorem B3).** With exact offsets every client's oracle is ∇F_π, so the
   fixed point is θ* for every rate, weight, step and staleness law. With exact offsets, equal weights beat HT.
   *Dev numerics:* with estimated offsets this holds only under COVER's allocation (Λ ≈ π). With fixed-step jobs,
   DC needs HT (§B amendment).
5. **But the offsets must be measured at the same point (Lemma C1).** Pooling first-step gradients taken at different
   server versions biases each offset by H(θ_s − θ_s′). FedBuff provides exact same-point groups for free: the clients
   that report into one flush all download the same next version. Group the z's by *download version*. *Dev:* this
   matters only at low noise.
6. **Staleness-aware gain (Prop C2).** A measurement taken at version s and processed τ flushes later is optimally
   merged with gain P_s/(P_s + R), P_s = P_t − Q_τ (Q_τ = drift accumulated over the window), and the posterior is
   (1 − g)P_s + Q_τ: "roll back, update, roll forward". The naive gain P_t/(P_t + R) is too large and its stored
   variance is too small (overconfident) whenever Q_τ > 0. `09`'s per-round ageing already produces P_t; the only
   change is the roll-back. In M0 (q = 0) the two gains coincide. *Dev: no benefit.* q = 0 is best in every world,
   and with q > 0 the aware gain is worse than the naive one.
7. **Deadline (§A).** A deadline is a crash law, so T1 applies with a_k(D). Under COVER, "work until the deadline"
   reintroduces the step tilt in proportion to the speed ratio. Under COVER+DC it is consistent (T2), and the deadline is
   then a pure speed/noise choice. Transient regime: maximise progress per second G(D)/(D + c). In the linear regime the
   optimum is a completion time of some client (breakpoint rule, Prop A3a); with saturation it has a Lambert-W closed form per
   curvature direction (A3b). Noise-dominated regime: D* = √(cB/A) (square-root law, A3c).
8. **Evidence (§E, dev M0):** async COVER+DC (COVER allocation, π weights, q = 0) is the best arm:
   0.32/0.62/0.77/0.23× sync COVER at a fixed wall-clock budget in X/H/S1/Xh, and it reaches COVER's final error
   1.3–2.6× sooner.

**Small-net test (2026-11-27, preregistered, seeds 310–329): FAIL.** Async COVER+DC (q = 0.4, M = 3) loses to sync
COVER+DC in X (+.030 nats, 2/20) and H (+.007, 6/20); it is within +.01 of sync COVER in S1/L; async COVER ≈ sync COVER.
The M0 wall-clock gain does not transfer (`code/results/async/conf310_rules.txt`, WORKLOG 2026-11-27). [numeric]

## Hypotheses used throughout

- (A1)–(A4) of `08` §2 (common Hessian quadratics, local plain SGD at rate η with 0 < ηh < 2, step counts exogenous,
  FedNova path-average reports y_k).
- (W1) Client k does v_k local steps per second. A job of a steps takes a/v_k · J + c seconds, J iid with E J = 1,
  independent of θ and of the gradient noise. c is the communication time per job (round trip).
- (W2) Async: each client runs jobs back to back (after an optional offline gap, iid). It downloads the current
  server version at the start of each job and has at most one job in flight. Report rates λ_k = 1/E[job + gap]
  [standard: elementary renewal theorem].
- (W3) Async server: on every M-th non-empty report, θ ← θ − α Σ_{i∈buffer} c_i y_i (then heavy ball). c_i depends only
  on metadata (client id, step count, counts so far).

## A. Synchronous rounds with a deadline

Round: the server broadcasts θ_t. Client k runs its allocation a_k or until the deadline D, whichever comes first, so
it completes a_k(D) = min(a_k, ⌊v_k D/J⌋) steps. The round lasts min(D, max_k d_k) + c.

**Prop A1 (a deadline is a crash law) [instance of T1; no new algebra].** a_k(D) satisfies (A3), so COVER's fixed point
is T1's with φ̄_k(x; D) = E[φ_{a_k(D)}(x) | a_k(D) > 0] and ν_k(D) computed with presence p_k·P(v_kD ≥ J). If
P(v_kD ≥ J) → 0 then ν_k → 0, so client k loses coverage (`07` Theorem 1).

**Prop A2 (the allocation dilemma and how DC removes it) [instance of T1/T2].**
- "Work until the deadline" (a_k = ⌊v_kD/J⌋, no cap) gives a_k ∝ v_k. By T1, φ̄_k(x) ≈ 1/(a_k x) in sharp directions,
  so fast clients are *down*-weighted by up to the speed ratio. Equal steps a_k ≡ ⌊v_min D⌋ remove the step tilt but
  idle every fast device. Under COVER the deadline therefore trades speed against bias.
- Under COVER+DC with exact offsets, T2 gives the fixed point θ* for every step law. So "work until the deadline" is
  consistent, and the deadline only has to balance speed against noise. The single constraint is coverage:
  P(v_kD ≥ J) > 0 for every k.

**Prop A3 (rate-optimal deadline).** Mean dynamics under DC (no bias), deterministic a_k(D) = min(s_k, v_kD) (no
jitter), full participation, server averaging deltas with π weights: in curvature direction h with x = ηh, the
error contracts per round by 1 − η_s G(D), G(D) = Σ_kπ_k(1 − (1 − x)^{a_k(D)}). Per second, the log-contraction rate is
≈ η_s G(D)/(D + c) when η_sG is small.
- (A3a, linear regime x a ≪ 1) [Lean: `ratio_cross`, `ratio_mono_piece`]. G ≈ x τ(D), with
  τ(D) = Σπ_k min(s_k, v_kD). τ is concave and piecewise linear, with breakpoints D_k = s_k/v_k. On a piece where
  τ = α + βD, the identity (α + βD₂)(D₁ + c) − (α + βD₁)(D₂ + c) = (D₂ − D₁)(βc − α) shows that τ/(D + c) is monotone
  there. Hence the optimum is a breakpoint, i.e. **the deadline equals some client's completion time**. Concretely,
  extend the deadline while the marginal progress of the unfinished clients, β = Σ_{k: D_k > D} π_kv_k, exceeds the
  average α/c of the piece (equivalently βc > α). Uncapped (s_k = ∞): τ = βD, so the rate rises in D and there is no
  finite optimum. The linear regime alone never favours short rounds; saturation and noise do.
- (A3b, saturation, one speed class) [Lean: `lambert_condition`, `lambert_stationary`]. G(D) = 1 − e^{−μD}, μ = −v log(1 − x). The
  stationarity condition of (1 − e^{−μD})/(D + c) is e^{−μD}(1 + μ(D + c)) = 1. Its solution is
  D* = (u − 1)/μ − c with u e^{−u} = e^{−(1+μc)}, u > 1 (u = −W₋₁(−e^{−1−μc})). For small μc, D* ≈ √(2c/μ).
  Different curvature directions give different D*. With many directions there is no single closed form, only this
  per-direction one. *Lean covers stationarity only; that it is the maximum is checked numerically.*
- (A3c, noise-dominated regime) [Lean: `sqrt_law`]. With a 1/t step size and Polyak averaging, the excess after
  T = W/(D + c) rounds is ≈ σ²(D)/(2hT) [standard]. Here σ²(D) = s²Σ_kπ_k²/a_k(D) in the small-x limit. With
  A = Σ_{capped}π_k²/s_k and B = Σ_{uncapped}π_k²/v_k, the cost is J(D) = (D + c)(A + B/D), and exactly
  J(D) − J(D*) = A(D − D*)²/D with **D* = √(cB/A)**, valid on the piece where the capped set is constant.

*Practical reading:* early in training (transient) use long rounds, up to the completion time of the slowest client
worth waiting for (A3a/A3b). Late in training (noise floor), D* = √(cB/A) grows with the communication time c. Only
under COVER+DC may the fast clients fill the deadline without bias.

## B. Buffered asynchronous aggregation (FedBuff-style)

**Theorem B1 (async fixed point) [derived; the deterministic core is Lean: `async_fixed_point`, `fp_weights`; the
averaging step is standard stochastic approximation; numeric: `check_b1.out`].** Assume (A1), (A2), (W1)–(W3); the
arrival process is stationary and ergodic and independent of θ and the noise; staleness is bounded; and the
mean-field ODE is stable. Then the mean field of the server recursion (the small-α / ergodic-averaging limit) has
the unique zero θ° with

```
u_iᵀθ° = Σ_k ω_k(h_i) u_iᵀθ_k ,   ω_k(h) = c_k Λ_k φ̄_k(ηh) / Σ_j c_j Λ_j φ̄_j(ηh),   Λ_k = λ_k / Σ_j λ_j .
```

*Proof sketch.*
1. By step 1 of T1, a report from k started at version s is y = φ_a(ηH)H(θ_s − θ_k) + noise.
2. The share of buffer slots filled by k is Λ_k [renewal-reward]. Given that a report comes from k, its step count
   has the law of a_k, independent of θ.
3. The averaged drift is therefore −α M Σ_k c_kΛ_k φ̄_k(ηH)H(θ − θ_k). The delays θ_s versus θ_t vanish in ODE time,
   so staleness does not enter the mean field. For finite α they enter only the stability condition.
4. The zero solves Σ_k c_kΛ_kφ̄_k H(θ − θ_k) = 0, diagonal in the u-basis. ∎ (Lean: for positive weights w_k, the
   equation Σ_k w_k(x − θ_k) = 0 has the unique solution x = Σw_kθ_k/Σw_k.)

*Check (noiseless, constant lr, η_s = 0.02, time average over [150, 300], steps (8,4,2,2,1) on the GPT-2 speeds,
300 worlds):* π weights: predicted F(θ°) − F* = 0.02342, literal 0.02273. HT weights (true Λ): predicted 0.00283,
literal 0.00300. The remaining gap is the O(α) fluctuation from random buffer composition.

**Corollary B1a (which tilt appears) [Lean: `fixed_steps_tilt`, `fixed_time_tilt`].**
- *Fixed-step jobs* (a_k ≡ a, FedBuff default): φ̄ is common, so ω = cΛ/Σ cΛ. With c ≡ 1, ω = Λ ∝ v_k/(a + c v_k):
  speed tilt.
- *Fixed-time jobs* (COVER's allocation, a_k = v_k·d): E[job] is common, so Λ is uniform (up to availability), and
  ω ∝ c_kφ̄_k(ηh): the step tilt of T1, unchanged from sync.
- So the participation tilt and the step tilt trade places between the two job rules. COVER's allocation already
  avoids the speed tilt of naive FedBuff.

**Prop B2 (Horvitz–Thompson correction and its cost) [Lean: `ht_weights`, `ht_noise_var`, `ht_inflation_eq`,
`ht_inflation_ge_one`, `ht_composition_var`].**
- (i) c_k = π_k/(MΛ_k) gives ω_k ∝ π_kφ̄_k: the participation tilt is removed and the step tilt is not (`08` T1c).
  The expected total weight per flush is Σπ_k = 1.
- (ii) Variance (buffer slots modelled as iid draws from Λ, independent report noise of variance σ_k²): the noise
  variance of Σ c_iξ_i per flush is (1/M)Σ_kπ_k²σ_k²/Λ_k for HT, versus (1/M)Σ_kΛ_kσ_k² for equal weights c = 1/M.
  With π_k = 1/K and σ_k ≡ σ the ratio is (1/K²)Σ_k 1/Λ_k = AM(λ)·AM(1/λ), which is ≥ 1 with equality iff all λ_k
  are equal (Cauchy–Schwarz). On the fixed-step GPT-2 speeds (Λ = .51, .27, .15, .05, .025) the factor is 2.8.
- (iii) Composition variance: even with no noise, the HT total weight Σ_{buffer}c_i is random, with variance
  (1/M)(Σπ_k²/Λ_k − 1). So under DC, where all clients estimate the same gradient, HT injects (1/M)(Σπ²/Λ − 1)·‖∇F_π‖²
  per flush, while equal weights inject none. *(The variance formulas are the iid-slot model; the Lean core is the
  algebraic identity and the inequality.)*
- (iv) The plug-in Λ̂ (running report shares) makes HT weakly data-dependent; that is not covered by B1 and is only
  checked numerically.

**Theorem B3 (DC makes async consistent) [instance of T2; Lean: `dc_async_fixed_point`].** Under (A1), (W1)–(W3) and
exact offsets, every client's corrected oracle is ∇F_π. So the zero of the mean field is θ* for every Λ, c, step law
and staleness law. Consequence *with exact offsets*: equal (or precision) per-report weights beat HT.
**Amendment from the dev numerics (§E):** with *estimated* offsets this holds only when Λ is close to π (COVER's
fixed-time jobs). Under fixed-step jobs (Λ far from π), DC alone fails and DC+HT is best. The reason is `08` T3/O3:
the residual bias is Σ_k(ν̃_k − π_k)r_k with ν̃ ≈ Λ. HT sets ν̃ = π and kills it, whatever the memory error r_k
[follows from `08` O3; no new algebra]. FedBuff and
FedAsync staleness discounts s(τ) are scalar reweightings c_k ∝ E s(τ_k). Without DC they tilt further against slow
clients; with DC they are harmless to the fixed point.

**Remark B4 (staleness and stability, not formalised).** With delays, the mean recursion is a delayed linear system,
and stability needs α·(max curvature)·(max staleness + 1) ≲ 1 [standard for delayed gradient methods]. Fast clients
have small staleness. A report's staleness in flushes is ≈ its job time × the flush rate Σλ/M, so with fixed-step
jobs the slow clients' reports are the stale ones (≈ 18 flushes on the GPT-2 speeds with 10-step jobs, M = 3).

## C. Staleness under COVER+DC

**Lemma C1 (same-point measurement) [Lean: `offset_diff_mixed`].** Under (A1), E[z_k | θ_s] = H(θ_s − θ_k). So
- same version: E[z_k − z_j] = H(θ_j − θ_k) (Lemma T2a, exact);
- versions s ≠ s′: E[z_k − z_j] = H(θ_j − θ_k) + H(θ_s − θ_s′), biased by H × the model movement between the
  versions. Pooling the z's of one flush buffer (mixed download versions) is the naive async port and has this bias
  even in M0.
- In FedBuff the clients that report into flush n all download version n + 1 (W2), so every version has a
  same-point group of size about M ≥ 2 by construction. **Rule:** pool z's by download version and compute
  ĉ_s = Σ_{j∈G_s}p_j(z_j − δ̂_j) inside the group. (In code: the first member of a group is measured when the second
  arrives, and later members are measured on arrival; a group with one reporter is skipped, `09` lone-reporter rule.)

**Prop C2 (staleness-aware gain) [Lean: `staleErr`, `stale_opt`, `stale_unique`, `stale_min`,
`naive_overconfident`, `naive_excess`; dev numerics: no benefit, see §E].** Local-level model of `09` K1. Offset increments over the window [s, t) have total variance Q_τ
(= Σ_{r=s}^{t−1}q_r; = qτ for constant q), mean 0, independent of the measurement noise ε (variance R) and of the
prior error (variance P_s at time s). There is no other measurement of client k in the window (true by W2: one job
in flight). For an update δ̂ ← δ̂ + g(e − δ̂) with e measured at s:
- the error variance about δ_t is X(g) = (1 − g)²P_s + g²R + Q_τ;
- X(g) − X(g*) = (P_s + R)(g − g*)² with **g* = P_s/(P_s + R)**, so g* is the unique minimiser and
  X(g*) = P_sR/(P_s + R) + Q_τ;
- with the stored predicted variance P_t = P_s + Q_τ (which `09`'s per-round ageing already maintains):
  g* = (P_t − Q_τ)/(P_t − Q_τ + R), V_t = (1 − g*)(P_t − Q_τ) + Q_τ;
- the naive in-time gain g_n = P_t/(P_t + R) exceeds g*. Its excess error is X(g_n) − X(g*) = (P_s + R)(g_n − g*)²,
  with g_n − g* = Q_τR/((P_s + Q_τ + R)(P_s + R)). Its stored variance P_tR/(P_t + R) is strictly below its true
  error X(g_n) when Q_τ > 0, R > 0, P_s ≥ 0, so it is overconfident.

**Corollary C3 (does the existing memory cover it?) [follows from C2].**
- *Ageing:* yes, unchanged. P_k grows by q per server step while k is away, which in async means while its job is in
  flight. So λ_k = τ̂²/(τ̂² + V_k) automatically shrinks slow, stale clients more: V_k ≈ V_k⁰ + q·τ_k. That is the
  "V += qτ" of the brief.
- *Gain:* one change is needed: roll P back by Q_τ before the gain and add it back after.
- *Measurement:* one change is needed: same-version grouping (C1).
- In M0 (q = 0), C2 changes nothing and C1 is the only change. With heterogeneous curvature, q > 0 and C2 matters.
- Approximation used in code: if a client was measured *after* its next job started (as the first member of a
  group), the roll-back over-shoots slightly; it is clamped at 0.

## E. Evidence (dev only, M0 block 8100–8199; `swarm/async/out/summary.txt`) [numeric]

Every arm was tuned over the same 36-point (η_s, β) grid on tuning worlds (600 samples) and re-run on fresh worlds and
noise (2000 samples). Metric: mean E[F_π − F*] at wall-clock t ∈ {25, 30, 35, 40}. One COVER round ≈ 1 time unit of
compute + jitter (CV 0.5) + communication 0.1.

| world | sync COVER | sync COVER+DC (q=0) | async COVER | async COVER+DC (q=0) | async +DC+HT, fixed-step jobs |
|---|---|---|---|---|---|
| X | .01730 | .00870 | .01485 | **.00553** (t_hit 17.8) | .00550 |
| H | .00817 | .00735 | .00688 | **.00509** (24.2) | .00416 |
| S1 | .00575 | .00612 | .00439 | .00443 (32.0) | .00321 (pi weights: .00267) |
| Xh (h_het .5) | .02870 | .00986 | .02953 | **.00672** (15.3) | .00753 |

t_hit = wall-clock time to reach sync COVER's t = 40 value. Findings:
- B1/B1a confirmed: fixed-step jobs give report shares .515/.265/.145/.050/.026, and plain async is then 3.9–6.9×
  worse than sync COVER in X/H/Xh. HT fixes it (0.54–0.60×). Under COVER's allocation the shares are
  .24/.23/.21/.18/.14 and HT *costs* (1.08–1.57×), as B2 predicts.
- Async with COVER's allocation beats sync on wall-clock time (0.76–0.86× in X/H/S1) because nobody waits for the
  slowest jittered job. In Xh it ties (1.03×).
- **Async COVER+DC (q = 0, π weights) is the best arm with COVER's allocation:** 0.32/0.62/0.77/0.23× sync COVER and
  0.64/0.69/0.72/0.68× sync COVER+DC (X/H/S1/Xh).
- C1 (version grouping): no effect at operating noise (grouped vs mixed within 3 %, all worlds). It matters only at
  low noise (noise ×0.01, X, fixed-step jobs: .0044 grouped vs .0102 mixed). At operating noise the memory noise
  dominates the mixed-version bias.
- C2 (staleness-aware gain): **negative.** With q = 0.4 s² per time unit, the naive gain beats the aware gain in Xh
  (.0120 vs .0158 with COVER's allocation; .084 vs .113 with fixed steps). Any q > 0 hurts in every world, Xh included
  (q = 0: .0067). The math is right, but the drift it corrects for is not present at that size here, and adding Q_τ
  only forgets faster.
- Deadline (sync, X): COVER capped at D = .5/1/2/4 gives 2.26/1.00/.89/.90×. "Fill" without DC gives
  2.20/.99/1.43/3.33× (the step tilt, A2). DC + fill gives .58/**.40**/.62/1.53×: an interior optimum near COVER's
  nominal round time, consistent with A3. DC + fill at D = 1 is the best synchronous arm (H: .89×).

## F. Open points

- B1 is stated for the mean field (small α). For finite α, random buffer composition adds participation-induced
  variance (as in `08`'s note on E[F] versus F(Eθ)).
- HT with a plug-in Λ̂ is data-dependent (B2 iv).
- Stability under staleness (B4) is not formalised.
- With heterogeneous H_k, the C1 rule is exact only at the same point; the residual is `09`'s drift, handled by C2.
