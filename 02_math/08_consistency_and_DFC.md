# 08 — The step-heterogeneity tilt, and drift-free control (DFC): a consistent version of COVER

Session of 2026-11-21. Status tags as in `07`: **[proved]** (proof below), **[numerically verified]** (script named),
**[exploratory M0 evidence]** (literal Monte Carlo, seeds ≥ 5000, *not* pre-registered, not refereed). Everything here
is in model M0 (quadratic clients) unless stated. Nothing here has been run on the small nets or on GPT-2 yet.

Code: `swarm/conductor2/qsim.py` (literal MC: local SGD on quadratics, local drift included, GPT-2 participation /
step / crash constants, measured X/H/S1 heterogeneity and noise from `code/results/lm/tau_start.jsonl`), checks
`check_tilt.py`, `check_tilt2.py`, experiment scripts `t1.py … t10.py` with outputs `t*_*.out`, `t9.out`.

---

## 0. Summary

1. **Recheck of the submission's math (§1).** Theorem 1, Proposition 3's algebra, Prop 7.5 and the payload/heterogeneity
   numbers are correct. Two claims are wrong as written: the R4 claim that "uniform π and step normalisation remove the
   data and step channels" is false at COVER's own fixed point, and so is "clipping caps any one device" when a block
   has ≤ 2 reporters.
2. **New theorem T1 (§2): COVER's fixed point is tilted, and the tilt factorises exactly.** In M0 with a common Hessian,
   COVER's mean iterate converges to a point where client k carries weight
   ω_k(h) ∝ ν_k · φ̄_k(ηh) in each curvature direction h. Here ν is the *participation tilt*,
   ν = (.298, .256, .217, .136, .093) on the GPT-2 law instead of 0.2 each. φ̄_k is the *curvature (step-heterogeneity)
   tilt*: long local runs saturate in sharp directions, so FedNova's 1/steps normalisation is only first-order
   consistent. The formula matches literal simulation to 1–3 %. At the operating step size the tilt is the dominant
   error, not noise and not coverage: in the measured X world it is **0.0096 of tuned COVER's 0.0149** (64 %, §2.3,
   both from `t1.py`/`t2.py` at the same simulator size; the §6 base table, run with a smaller simulator, has COVER at
   0.0144). With equal step
   counts the same noiseless, full-participation run has error 0.0000. No per-client scalar reweighting can remove the
   curvature tilt (Cor. T1c).
3. **New method: EB-DFC = COVER + drift-free control (§3–§5).**
   - Every client already computes its gradient at the server point on its first local step; this costs no extra
     compute.
   - Differences of these first-step gradients across clients measure each client's offset with no staleness bias at
     any step size (Lemma T2a). That is exactly the property whose absence killed KOMA, P&P and FedVARP-style memory in
     exact M0.
   - The server smooths the offsets over rounds and shrinks them by an empirical-Bayes factor λ_k = τ̂²/(τ̂² + V_k)
     (Lemma T3).
   - Each client then runs its local steps on its own loss minus its estimated offset, so every client descends
     (an estimate of) F_π.
   - With exact offsets the fixed point is θ* for every step law, participation law and weight choice (Theorem T2), so
     both tilts vanish. Coverage is still required, because without it the weak clients' lower offsets are never
     measured (Theorem 1 of `07`; confirmed numerically).
4. **Evidence (§6, exploratory, fair interior tuning of (η_s, β) for every arm).** Across 17 M0 worlds (curvature level,
   curvature heterogeneity, small step, the C.3 adversarial constructions), EB-DFC (π weights) against tuned COVER:
   - X-type: **0.16–0.35×**; H-type: **0.44–0.78×**; adversarial: 0.62× and 0.93×.
   - It beats a tuned shrunk SCAFFOLD in almost every world.
   - **It does not win the IID world S1: 1.01–1.24× COVER, 0.99–1.34× top-only** (it ties top-only only at
     h_het = .7, 0.99×; the other four S1 rows are 1.14–1.34×).
   - The gain *grows* with curvature heterogeneity (X: 0.31× at h_het = 0.3, 0.16× at 0.7). That is the drift regime in
     which every earlier memory method in this repo failed.
5. **Costs (§5).** No extra client compute. Server memory: K adapter copies (same as MIFA/FedVARP). Downlink: one extra
   B-sized correction per client. Uplink: one extra B-sized first-step gradient for clients that ran ≥ 2 steps. That
   vector only feeds a slowly averaged memory, so it can be sent compressed (unbiased sparsification).
6. **Prior art (§7).** The local correction is SCAFFOLD's control variate (Karimireddy et al. 2020, option I computed
   for free on the first step). The new elements are: same-point first-step offset differences used as a drift-free
   memory; empirical-Bayes shrinkage of the control variates; the combination with the coverage allocation; and
   theorem T1. A primary-source novelty check has **not** been done.

---

## 1. Recheck of the Round-1 submission's mathematics

| # | Claim (ROUND1_ABSTRACT / SUBMISSION) | Verdict | Note |
|---|---|---|---|
| 1 | Thm 1 (a): E‖ĝ_b − g_πb‖² ≥ D_bτ_b² Σ_Out π_k², any rule using covering reports, fixed θ | **correct** | Re-derived (cross term vanishes; Out offsets independent with mean 0). |
| 2 | Thm 1 (b): Gaussian worst case adds D_bτ_b²Π_out²/n_b | **correct** | Gaussian location minimax. As `07` says, it needs Gaussianity. |
| 3 | Thm 2 (floor through training, any history-based rule) | **correct under its assumptions** | Needs block-separability + exogenous history. D2: separability fails on GPT-2 X. The abstract §6 says so. |
| 4 | Prop 3: R* = [D_low v_low + (1−c)D_top v_top]/(c s D_low τ²_low) | **algebra correct** | Re-derived. But the model omits COVER's *own* fixed-point bias (T1 below), which is of the same order as the noise it trades in X/H at the operating step. Read the crossover with that caveat. |
| 5 | Prop 7.5 (heavy-ball stationary variance, R_HB) | **correct** | AR(2) variance re-derived: γ₀ = σ²α(1+β)/(h(1−β)(2(1+β)−αh)). |
| 6 | R4: "uniform π and step normalisation remove the data and step channels" | **wrong at the fixed point** | T1: effective weights are ω_k(h) ∝ ν_kφ̄_k(ηh). On the GPT-2 law they range from (.30,.26,.22,.14,.09) (flat directions, availability tilt) to (.12,.20,.26,.24,.18) at ηh = 0.12 (curvature tilt reverses it), against a target of .20 each. The data channel is removed; the step channel only to first order in ηh; the availability channel not at all. |
| 7 | R4: "clipping each report at twice the median norm caps any one device" | **wrong for ≤ 2 reporters** | With two reporters, median = mean of the two, so 2·median ≥ max and the clip never binds. It also shrinks noisy (weak) reports more than clean ones (E.R4 Lemma R4.6). |
| 8 | R3: "a device that crashes after one step still gives a valid gradient" | **correct to first order, misleading** | Unbiased as ηh → 0, but the report enters with weight τ_eff/a = 15.2 for a = 1 (the D.1 amplification). |
| 9 | Payload 1.5 MB; lower/top heterogeneity "about 5×" | **correct** | 368,640 floats × 4 B = 1.47 MB. Per block in X: lower 0.0975 vs top 0.0193 → 5.05×. |
| 10 | "COVER removes its share of the floor" (R2) | **correct, incomplete** | It removes the coverage term but keeps both tilts. In X, 64 % of tuned COVER's M0 error is the curvature tilt (§2.3). |

---

## 2. Theorem T1 — the exact fixed point of COVER / FedNova-uniform (step-heterogeneity tilt)

**Model (assumptions).**
- (A1) F_k(θ) = ½(θ − θ_k)ᵀH(θ − θ_k) with a common H ≻ 0, eigenpairs (h_i, u_i).
- (A2) Local plain SGD at constant rate η with 0 < ηh_i < 2, additive zero-mean noise independent of everything else.
  Every client trains every coordinate (COVER allocation; for top-only with block-diagonal H the statement holds per
  block).
- (A3) Per round, the executed step counts a_k ∈ {0, 1, …} (absence, stochastic rounding and crash truncation
  included) are independent across clients and rounds and independent of θ and of the noise. Client k reports iff
  a_k > 0.
- (A4) Server: g = τ_eff Σ_{k∈R} (π_k/π(R)) y_k, with y_k = (θ − x_k^end)/(η a_k), followed by heavy ball with a
  stable mean recursion.

**Statement [proved; numerically verified, `check_tilt2.py`].** Let
`φ_a(x) = (1 − (1−x)^a)/(a x)` (so φ_1 ≡ 1), `φ̄_k(x) = E[φ_{a_k}(x) | a_k > 0]` and `ν_k = E[1{k∈R} π_k/π(R)]`.
(Note Σ_kν_k = P(R ≠ ∅), which is 1 only if some client always reports. On the GPT-2 law client 0 always reports
(p₀ = 1, q₀ = 0), so there Σν = 1. The weights ω below are normalised, so the statement does not need Σν = 1.)
The mean iterate converges to θ° with

```
u_iᵀθ° = Σ_k ω_k(h_i) u_iᵀθ_k ,     ω_k(h) = ν_k φ̄_k(ηh) / Σ_j ν_j φ̄_j(ηh).
```

**Proof.**
1. Unrolling the local recursion e_{j+1} = (I − ηH)e_j − ηξ_j with e = x − θ_k gives
   θ − x^end = (I − (I−ηH)^a)(θ − θ_k) + noise = ηa φ_a(ηH)H(θ − θ_k) + noise.
   Hence y_k = φ_{a_k}(ηH)H(θ − θ_k) + zero-mean noise.
2. The weight π_k/π(R) depends only on the reporter set. Given k ∈ R, the law of a_k is independent of the other
   clients' indicators. So E[1{k∈R}(π_k/π(R)) φ_{a_k}(ηH)] = ν_k φ̄_k(ηH).
3. The round map is affine in θ with coefficients independent of θ_t, so E θ_t follows the mean recursion exactly.
   Momentum does not move its fixed point, which solves Σ_k ν_k φ̄_k(ηH)H(θ − θ_k) = 0.
4. All matrices involved are functions of H, so they are diagonal in the basis u_i. ∎

**Corollary T1a (the two tilts).**
- As ηh → 0, ω → ν/Σν: the participation tilt (= ν on the GPT-2 law, where Σν = 1). There it is
  (.298, .256, .217, .136, .093). It comes from
  renormalising over the random reporter set, and it is present in both arms.
- For ηh·a ≫ 1, φ_a ≈ 1/(aηh), so long-running (strong) clients are *down*-weighted.
- At ηh = 0.12 (the X/H/S1 operating point at t = 0), φ̄ = (.21, .40, .62, .91, .98) and ω = (.12, .20, .26, .24, .18).
- The two tilts point in opposite directions and partially cancel. Which one dominates depends on h, which nobody
  has measured on GPT-2.

**Corollary T1b (random-effects excess) [proved].** If θ_k = c + o_k with o_k iid, mean 0 and covariance
diag(τ_i²/h_i²) in the u-basis, then E[F_π(θ°) − F*] = Σ_i (τ_i²/(2h_i)) ‖ω(h_i) − π‖².
*Proof:* θ° − θ* = Σ_k(ω_k − π_k)θ_k = Σ_k(ω_k − π_k)o_k per direction, and the o_k are independent. ∎

**Corollary T1c (no curvature-blind reweighting is consistent) [proved].** Take per-client scalar multipliers c_k > 0
on the reports, and assume bounded step counts. Then ω_k(h) ∝ c_kν_kφ̄_k(ηh).
- (i) Equality with π at two curvatures x₁ ≠ x₂ forces φ̄_k(x₁)/φ̄_k(x₂) to be the same for every k. This already
  fails for a deterministic 1-step client against a deterministic 40-step client: φ_1 ≡ 1, while φ_40 is strictly
  decreasing on (0, 2). (At one fixed pair x₁, x₂ two *different* step laws can happen to give equal ratios, so (i)
  alone does not cover every pair of laws.)
- (ii) Equality with π on an *interval* of curvatures forces all clients to have the same conditional step law
  P(a_k = a | a_k > 0). Proof: equal ω on an interval means φ̄_k = C_kφ̄_j there. Both sides are polynomials in x
  (φ_a(x) = (1/a)Σ_{i<a}(1−x)^i has degree a − 1), so they agree identically. At x = 0 every φ_a equals 1, so C_k = 1.
  The φ_a have distinct degrees, hence are linearly independent, so their mixing weights (the conditional step law)
  coincide.

So unless every client has the same step law, no scalar reweighting is consistent over a range of curvatures. ∎ (This
formalises prover-2's I4b. It is the reason PW-COVER, COVER-cal and step-proportional weights cannot fix the problem:
they move ω along the wrong axis. Lean: `Misc.t1c_ratio` proves the implication in (i).)

**Numerical check.** The formula is for the mean iterate, so the check uses one fixed world, the chain average, no
noise and constant lr:

| lr | arm | predicted F(θ°) − F* | literal MC |
|---|---|---|---|
| 0.02 | COVER | 0.00653 | 0.00649 |
| 0.08 | COVER | 0.01935 | 0.01896 |
| 0.2 | COVER | 0.01295 | 0.01260 |
| 0.2 | top-only | 0.18440 | 0.18093 |

The gap is finite-T and MC error. Note: E[F] − F* is larger than F(Eθ) − F*. Random reporter sets and step counts add
*participation-induced variance* even with no gradient noise (0.0196 vs 0.0065 at lr 0.02). DFC removes that too,
because once every client estimates the same direction the reporter set no longer changes the direction.

### 2.3 How much of COVER's error is the tilt (X world, h = 0.6, T = 40, lr0 = 0.2/(1 + t/20), tuned (η_s, β))

| variant (each re-tuned) | excess |
|---|---|
| COVER | 0.0149 |
| COVER, no gradient noise | 0.0115 |
| COVER, no noise, full participation | 0.0106 |
| weak clients run s full-depth steps (oracle), no noise, full participation | 0.0100 |
| all clients run **the same** step count (40 or 2), no noise, full participation | **0.0000** |
| step counts (40, 20, 10, 4, 2), no noise, full participation | **0.0096** |

So at T = 40 the step-heterogeneity tilt is 64 % (0.0096/0.0149) of COVER's error in X (`t1.py`, `t2.py`, both with
`World(·, 2000, 5000)`). Against the §6 base-table value 0.0144 (smaller simulator) the ratio would read 67 %; the two
should not be mixed.

---

## 3. Theorem T2 — drift-free control removes both tilts

**Rule (client side).** Client k runs its local steps with the corrected oracle `g_k(x) + ξ − v_k`, where v_k is a
vector the server sends with θ_t.

**Theorem T2 (exactness) [proved].** Assume (A1)–(A3), any normalised weights w_k(R, a) ≥ 0 that are functions of
the round's metadata, and v_k = δ_k − Σ_jπ_jδ_j with δ_k = H(θ_ref − θ_k) for any fixed θ_ref. Then the mean dynamics
have the unique fixed point θ* = argmin F_π, for every step law, participation law and weight rule.

*Proof.*
1. Σ_jπ_jδ_j = H(θ_ref − Σπ_jθ_j), so v_k = H(Σ_jπ_jθ_j − θ_k).
2. Hence g_k(x) − v_k = H(x − Σπθ) = ∇F_π(x): every client runs SGD on F_π.
3. By step 1 of T1's proof, y_k = φ_{a_k}(ηH)H(θ − θ*) + noise.
4. So E[g|θ] = τ_eff M H(θ − θ*) with M = E[Σ_R w_k φ_{a_k}(ηH)]. M ≻ 0 because φ_a(x) > 0 on (0, 2). ∎

**Proposition T2′ (general smooth losses, heterogeneous curvature) [proved].** Let F_k be differentiable. Suppose the
offset memory has converged to δ̂_k = g_k(θ°) − Σ_jπ_jg_j(θ°), and ∇F_π(θ°) = 0. Then θ° is a fixed point of the
noiseless dynamics, whatever the step counts and weights.
*Proof:* the corrected oracle of client k at x = θ° is g_k(θ°) − δ̂_k = ∇F_π(θ°) = 0. So every local path started at θ°
stays there, every report is 0, and θ° is not moved. ∎ This is SCAFFOLD's fixed-point property. With heterogeneous
H_k, a *constant* correction measured at θ_t ≠ θ° leaves a residual (H_k − H_π)(x − θ_t) along the path. That residual
vanishes as θ_t → θ°.

**Lemma T2a (drift-free offset measurement) [proved].** Let z_k be client k's first local minibatch gradient. It is
taken at θ_t before any step, so it costs nothing extra. Under (A1), E[z_k − z_j | θ_t] = H(θ_j − θ_k), which is
*independent of θ_t*. A memory of these differences therefore has no staleness bias at any step size, however far θ
moves between a client's reports.

*Contrast (why KOMA, P&P and FedVARP-style memory failed in exact M0).* Those memories store path-average reports or
offsets between them. E[y_k − y_j | θ] = (φ_{a_k} − φ_{a_j})(ηH)Hθ + const, which depends on θ unless a_k = a_j. In the
saturated regime it drifts at nearly the full rate H. That is the "staleness × drift" term the referee measured.

**Server-side measurement used in the code.**
- ĉ_t = Σ_R w_k(z_k − δ̂_k), an estimate of the common gradient at θ_t from this round's reporters.
- e_k = z_k − ĉ_t; the memory update is δ̂_k ← δ̂_k + γ_k(e_k − δ̂_k) with γ_k = max(1/n_k, γ_min).
- The tracked estimation variance is V_k ← (1−γ_k)²V_k + γ_k²σ̂² (per coordinate or block, σ̂² = per-minibatch noise
  variance, cheap to report).
- The correction is gauge-free: v_k = λ_kδ̂_k − Σ_jπ_jλ_jδ̂_j.

## 4. Lemma T3 — how much to trust the offsets (empirical-Bayes shrinkage)

**Lemma T3 [proved].** Write δ̂_k = δ_k + ε_k, with ε independent of δ, mean 0, per-coordinate variance V_k.
Assume the offsets are *centred*: E δ_k = 0 with per-coordinate second moment τ². (δ_k = H(θ_ref − θ_k) is defined
only up to the gauge θ_ref, and for a general θ_ref it has a non-zero mean, so τ² must not be read as "the variance"
of an arbitrary-gauge δ_k. In the random-effects model θ_k = c + o_k, the gauge θ_ref = c gives δ_k = −Ho_k, which
is centred with second moment τ² = h²·Var o_k. The correction actually sent is gauge-free, and with a common λ
any common component of the δ_k cancels exactly; with unequal λ_k a common component is *not* removed, see
`swarm/optim/theory.md` O3 Remark 1.) The residual left after correction, r_k = δ_k − λδ̂_k, has per-coordinate
second moment (1 − λ)²τ² + λ²V_k. It is minimised by

```
λ*_k = τ² / (τ² + V_k) ,     minimum = τ²V_k / (τ² + V_k)  ≤  min(τ², V_k).
```

So the shrunk correction is never worse than "no correction" (τ², i.e. COVER's offsets left in) or "full correction"
(V_k, i.e. SCAFFOLD's noisy control variate), in residual second moment.

*Lean:* `Algebra1.shrinkage_identity` proves `(1−λ)²τ² + λ²V = τ²V/(τ²+V) + (τ²+V)(λ − τ²/(τ²+V))²` (so the minimiser and minimum value), and `Algebra1.shrinkage_min_le` proves `τ²V/(τ²+V) ≤ min(τ², V)` (hypotheses τ²>0, V≥0). That E δ_k = 0 makes `(1−λ)²τ² + λ²V` the residual second moment (cross term E[δε] = 0, finding A04) is hand-checked: [derived, Lean pending].

**Why the residual second moment is the right target.** (Corrected 2026-11-22, audit A01: the first version used
the un-centred residuals r_k and omitted the gauge term; at λ = 0 it gave θ° − θ* = Σω_kθ_k − θ_ref, which is wrong
unless θ_ref = Σπ_kθ_k.) The correction actually sent is v_k = λδ̂_k − Σ_jπ_jλδ̂_j, so the residual that enters the
dynamics is the *centred* r_k − Σ_jπ_jr_j. With fixed weights and persistent residuals, O3 of
`swarm/optim/theory.md` gives
θ° − θ* = −H⁻¹Σ_k(ν̃_k − π_k) r_k,  ν̃_k = (ΣM_j)⁻¹M_k,  M_k = E[1{k∈R}w_kφ_{a_k}(ηH)],
using Σ_kν̃_k = I. Because Σ_k(ν̃_k − π_k) = 0, any common component of the r_k drops out, so the gauge θ_ref
does not matter. For a global λ, per eigen-direction h:
- Σ_k(ν̃_k − π_k) r_k = (1 − λ)Σ_k(ν̃_k − π_k)δ_k − λΣ_k(ν̃_k − π_k)ε_k.
- With random-effects offsets (Var of the centred part τ²) independent of the mean-zero memory errors ε_k, the
  fixed-point excess is (1 − λ)²·T + λ²·E_ε, with T = (1/2h)Σ_k(ν̃_k − π_k)²τ² (COVER's tilt term from T1b, since
  ν̃ = ω at λ = 0) and E_ε = (1/2h)Σ_k(ν̃_k − π_k)²V_k (the memory-error term).
- It is minimised at λ = T/(T + E_ε): the same shrinkage, at the aggregate level (= τ²/(τ² + V) if V_k ≡ V).

The per-client λ*_k with a plug-in τ̂² is the implementable version.

**Plug-in.** τ̂² = max(0, Σ_kπ_k(δ̂_k − δ̄)² − Σ_kπ_kV_k), a method-of-moments (DerSimonian–Laird type) estimate,
per block. In S1 (IID) τ̂² ≈ 0, so λ ≈ 0 and the rule falls back to COVER. In X, λ ≈ 1 and it acts as a denoised
SCAFFOLD.

**Theorem T4 (decoupling) [proved, a consequence of T2].** Under exact correction the fixed point does not depend on
the weights. So the weights can be chosen for variance alone, e.g. random-effects precision weights
w_k ∝ π_k/(τ̂² + σ̂²/a_k), with no bias penalty. This removes the PW-COVER dilemma (`swarm/referee/review_C.3.md`)
to the extent the correction is accurate. *Measured caveat:* memory errors act as slowly varying bias, so
concentrating weight on few clients re-exposes them. The precision-weighted variant wins S1 at h ≥ 0.6 but loses in
small-step H/S1 (§6). The robust default is therefore π weights.

## 5. The method: EB-DFC (COVER + empirical-Bayes drift-free control)

Per round t:
1. **Allocation:** exactly COVER's (weak clients run ⌊ρs + u⌋ full-depth steps; FFA-LoRA, B blocks only).
2. **Server → client k:** θ_t and its correction v_k = λ_kδ̂_k − Σ_jπ_jλ_jδ̂_j (zero for clients never seen).
3. **Client k:** plain SGD with gradient g − v_k on its trained blocks. It keeps its first minibatch gradient z_k and
   reports y_k (FedNova path average of the corrected gradients) and z_k. If a_k = 1, z_k is implied by y_k, so it
   sends nothing extra.
4. **Server:** COVER's per-block aggregation of y_k (π weights renormalised over reporters, τ_eff, heavy ball; clip
   optional). Then update δ̂_k, V_k, τ̂², λ_k from the z_k as in §3–§4.

**Costs.**
- No extra client FLOPs; one extra B-sized buffer on the client.
- Server memory K·Σ_b D_b floats (same as MIFA/FedVARP).
- Downlink +1 B-sized vector per client.
- Uplink +1 B-sized vector for clients with a_k ≥ 2. It may be sent as an unbiased random-k sparsification, since it
  only feeds a memory averaged over about 1/γ_min rounds.

**GPT-2 implementation sketch (`code/lm/fedlora.py`, not yet written).**
- In `Fed.local`, accept `corr = {l: [3 tensors]}`. In the step loop use `b.sub_(g / LOSS_SCALE + corr[l][j],
  alpha=lr)`.
- Save the first step's `gs` (divided by LOSS_SCALE) as z.
- In `run`, keep `dh[k][l]`, `n[k][l]`, `V[k][l]` per client and block, and per block a noise estimate (e.g. the
  half-batch difference of the first step's gradients).
- Update after aggregation as in `qsim.make_ebdfc`. About 60 lines; arm name `COVER-dfc`.

## 6. Exploratory M0 evidence (literal MC; every arm tuned over the same (η_s, β) grid; optima interior unless noted)

**Base worlds** (h = 0.6, lr0 = 0.2, decay 20, T = 40, S = 1500, paired world/participation seeds). Lower is better.

| arm | X | H | S1 |
|---|---|---|---|
| COVER (as coded) | 0.0144 | 0.0062 | 0.0040 |
| top-only FedNova | 0.0923 | 0.0242 | 0.0030 |
| SCAFFOLD-COVER (λ = 1) | 0.0082 | 0.0080 | 0.0080 |
| SCAFFOLD-COVER, best of λ ∈ {.25, .5, .75} (tuned) | 0.0074 | 0.0058 | 0.0044 |
| equal steps (all clients 1 step, batch rescaled) | 0.0319 | 0.0091 | **0.0021** |
| DFC, λ = 1 (no shrinkage) | 0.0059 | 0.0057 | 0.0057 |
| **EB-DFC (π weights, adaptive λ)** | **0.0058** | **0.0052** | 0.0043 |
| EB-DFC + random-effects weights | 0.0064 | 0.0062 | 0.0026 |
| EB-DFC on the *top-only* allocation | 0.0848 | 0.0228 | 0.0030 |

The last row is the control: without coverage the correction cannot see the weak clients' lower offsets, and the
coverage floor stays.

**Robustness** (`t9.out`, S = 1200; ratio to tuned COVER / tuned top-only):

| world | EB-DFC (π) | EB-DFC + RE weights | SCAFFOLD λ = .5 |
|---|---|---|---|
| X h = .2 | 0.32 / 0.06 | 0.42 / 0.08 | 0.46 / 0.09 |
| X h = 1 | 0.35 / 0.06 | 0.36 / 0.06 | 0.64 / 0.11 |
| X h_het = .3 | 0.31 / 0.05 | 0.37 / 0.06 | 0.58 / 0.10 |
| X h_het = .7 | **0.16** / 0.04 | 0.18 / 0.04 | 0.63 / 0.15 |
| X small step (lr0 .02) | 0.25 / 0.06 | 0.34 / 0.08 | 0.41 / 0.10 |
| H h = .2 | 0.78 / 0.19 | 1.33 / 0.33 | 0.80 / 0.20 |
| H h = 1 | 0.75 / 0.21 | 0.80 / 0.22 | 0.89 / 0.25 |
| H h_het = .3 | 0.71 / 0.19 | 0.92 / 0.24 | 0.88 / 0.23 |
| H h_het = .7 | 0.44 / 0.13 | 0.54 / 0.16 | 0.79 / 0.23 |
| H small step | 0.70 / 0.20 | 1.25 / 0.35 | 0.71 / 0.20 |
| S1 h = .2 | 1.17 / 1.14 | 1.18 / 1.16 | 1.47 / 1.44 |
| S1 h = 1 | 1.02 / 1.34 | **0.56 / 0.73** | 1.16 / 1.52 |
| S1 h_het = .3 | 1.05 / 1.26 | 0.72 / 0.87 | 1.27 / 1.52 |
| S1 h_het = .7 | 1.01 / 0.99 | 0.78 / 0.76 | 1.16 / 1.14 |
| S1 small step | 1.24 / 1.19 | 1.43 / 1.38 | 1.62 / 1.57 |
| ADV3 (C.3) | 0.93 / 0.16 | 1.04 / 0.18 | 0.88 / 0.15 |
| ADV03 (C.3) | 0.62 / 0.15 | 0.84 / 0.20 | 0.63 / 0.15 |

**Reading.**
- (i) The consistent version of COVER wins wherever clients differ: 1.3–6× better than COVER in the X and H worlds,
  1.1–1.6× in the adversarial ones. The gain is largest under curvature heterogeneity, the regime in which C.4 and C.5
  died.
- (ii) It does not satisfy "never worse than both" in IID worlds. EB-DFC (π) loses 1–24 % to COVER there: the
  heterogeneity estimate τ̂² is noisy and positive-part biased, so a little noise is injected. The random-effects
  variant wins S1 at h ≥ 0.6 but loses in small-step H/S1.
- (iii) No blow-ups in any run.

**Not yet done (required before any claim, per SWARM_PROMPT §5–§6):**
- a pre-registered decision rule and fresh confirmatory seeds;
- an independent re-implementation (falsifier) and a referee report on T1–T4;
- the exact-moment engine check of T1 including momentum;
- multi-curvature worlds (spread spectrum inside a block);
- the small-net run (`code/smallnet.py`, `deepnet.py`);
- the GPT-2 run (`COVER-dfc` vs `COVER-clip` and `FedNova-clip`, worlds X/H/S1, seeds from a fresh block ≥ 200);
- measuring ηh·s on GPT-2, i.e. how saturated the local runs really are, which decides how large the curvature tilt
  is there.

## 7. Prior art and what is (possibly) new

> **Update 2026-11-21 (primary-source check, `01_research/priorart_2026-11-21.md`):**
> - T1 is partly known. FedLin Prop. 2 gives the exact finite-η FedNova surrogate, and FedShuffle Eq. 31 gives the
>   renormalisation tilt. Our addition is the combined form under random step laws and random reporter sets, plus T1b
>   and T1c.
> - The plug-in τ̂² below is biased. The correct form is the DerSimonian–Kacker estimator (Kulinskaya et al. Eq. 2.3).
> - EB shrinkage of control variates and the same-round first-minibatch offsets were not found in the FL literature.

- **SCAFFOLD** (Karimireddy et al., ICML 2020). Local correction c − c_i; option I uses the gradient at the server model.
  Our v_k is that correction, with c_i computed for free on the first local step. SCAFFOLD's exact fixed point is
  Prop. T2′.
- **MIFA / FedVARP / FedAU.** Memory and participation correction; their memory stores path-average updates, which
  drift (Lemma T2a contrast).
- **FedNova** (Wang et al., NeurIPS 2020). The normalisation whose first-order-only consistency T1 quantifies; their
  bounds contain O(η) inconsistency terms.
- **James–Stein / DerSimonian–Laird.** Classical shrinkage and heterogeneity estimators.
- **Candidate new content (unverified against the literature):**
  - (a) the exact factorised fixed point T1 for FedNova-uniform under random participation and random step laws,
    with the no-reweighting corollary T1c;
  - (b) the drift-free offset memory from same-point first-step gradient differences (Lemma T2a);
  - (c) empirical-Bayes shrinkage of control variates with the no-worse-than-either property of Lemma T3;
  - (d) the coverage-plus-consistency combination: coverage supplies the weak clients' lower-block information
    (Thm 1), and DFC makes it count with the right weight.

  A primary-source search must check (b) and (c) in particular ("SCAFFOLD control variate smoothing / shrinkage /
  variance-reduced control variates").
