# 13 — Privacy and secure aggregation for COVER, COVER+DC and COVER+DC+DQ

Direction #3 (2026-11-26). The problem statement asks for training "without moving the raw data anywhere". COVER+DC as
written in `08`/`09` keeps a per-client offset memory δ̂_k on the server and reads every client's first-step gradient
z_k. That conflicts with secure aggregation (SecAgg: the server learns only sums over the round's reporters). This
note settles (a) which server quantities need per-client values and gives a SecAgg version of COVER+DC with its exact
equivalences and gaps, (b) what differential privacy (DP) costs and how it enters the empirical-Bayes shrinkage, and
(c) which direction-#2 defences survive.

Lean: `lean/Audit/Privacy.lean`, 26 theorems, standard axioms only (`propext`, `Classical.choice`, `Quot.sound`;
`swarm/privacy/out/lean_axioms.out`). Numerics: `swarm/privacy/` (M0 dev block 8300-8399). Labels: **[Lean]** =
algebraic core Lean-verified (theorem names given, with the hypotheses Lean adds); **[derived, Lean pending]**;
**[cited]** = a standard result used without proof; **[numeric]**; **[model statement]** = argued, not formalised.

## 0. Summary

| server quantity (COVER+DC, `08`/`09`) | needs per-client values? | under SecAgg |
|---|---|---|
| COVER aggregate Σ_R π_k y_k / π(R) | no | exact (one secure sum; π(R) is public) |
| common-gradient estimate ĉ_t = Σ_R π_k(z_k − δ̂_k)/π(R) | no | exact (one secure sum) — P2 |
| offsets δ̂_k | yes (state) | move to the client; exact — P2 |
| Kalman variance V_k, gain, lone-reporter skip, ageing of absent clients | no: a function of metadata | exact, computed anywhere — P1 |
| τ̂² (pooled method of moments) | sums over all *seen* clients, also absent ones | exact from delta-maintained sums — P3 |
| λ_k = τ̂²/(τ̂² + V_k) | no (τ̂² broadcast, V_k metadata) | exact on the client — P1 |
| gauge G = Σ_k π_k λ_k δ̂_k (centring of the corrections) | yes: absent clients with their *current* λ_k | **not** a secure sum with per-client λ and partial participation; exact with pooled λ or centred memory; lagged otherwise — P4 |
| DQ weights w*_k (self-reported n_k) | scalar per client | scalar secure sums; cap enforced as a verifiable norm bound — P9 |
| DQ server-side noise ŝ²_k (`12` S4) | yes | **lost**; a pooled ŝ² survives |
| ledger W / M / C / Y (`12` §7) | W metadata; M, C, Y per client | W survives; M, C, Y only as aggregates — §4 |

Main results.
1. **SecAgg COVER+DC is exact except for one quantity, the gauge (P1–P4) [Lean core + numeric].** Everything the
   EB machinery needs except the memories themselves is a function of public metadata. The memories move to the
   clients, and τ̂² comes from two delta-maintained secure sums. With pooled λ (one λ per block) or with the new
   *centred memory* (P4c), the whole algorithm is SecAgg-exact. The SecAgg form also *saves* traffic: no per-client
   correction downlink, no K server-side adapter copies.
2. **The gauge carries the cost (P4, P5).** A gauge error ΔG moves the fixed point by H⁻¹ΔG with weight 1, whatever
   the weights (`gauge_shift`). A per-client offset error enters only through the tilt (ν̃_k − π_k). Pooling λ costs
   exactly Σ_k c_k(τ² + V_k)(λ − λ*_k)² with c_k = (ν̃_k − π_k)² (`pooling_price`).
3. **DP (P6–P8).** The DP noise on the common-gradient estimate adds to the Kalman observation noise. The
   DP-aware shrinkage λ* = τ²/(τ² + V_DP) is never worse than COVER in the residual at equal y-noise, and its gain
   τ⁴/(τ² + V_DP) goes smoothly to 0 as ε → 0. At equal total ε the budget share of the extra releases outweighs this
   gain on M0 (§5: SA-C-DP ×1.08 to 1.33 COVER-DP at ε = 30 to 100).
   A naive rule pays exactly τ⁴σ⁴/((τ²+V)²(τ²+V+σ²)) more. Gauge noise counts 1/κ times,
   with κ = Σ(ν̃−π)² ≈ 0.03 on the GPT-2 law, so the gauge is the privacy-critical aggregate.
   - Under record-level DP-SGD the first-step gradient z_k is post-processing, so it costs no privacy
     (`path_average`). Without DP-SGD, z_k is the most exposed message: a records in step 1 move it a times more than
     they move the report y_k (`first_step_shift`).
   - COVER's allocation lowers the weak clients' record-level loss (fewer data accesses, ε × ≈ √0.70). Under
     client-level DP the loss depends on the number of reports, not on the steps.
4. **Clean impossibility (§4, P9) [Lean core + cited].**
   - Under SecAgg no per-round rule can attribute a lie: moving the lie from client a to client k leaves the view
     unchanged (`secagg_no_attribution`).
   - Across rounds, attribution by participation patterns works, and it is exactly the differencing attack that
     client-level DP must block.
   - Under (ε, δ) client-level DP, any lie detector has power ≤ e^ε·(false-positive rate) + δ. So detection
     (gate, ledger M/C/Y, per-client ŝ²) and client-level privacy exclude each other.
   - What survives is *influence bounding*: per-client clipping and the DQ cap as norm bounds checked by input
     validation, the `12` S0a displacement bound, DC's weight decoupling, and the pooled-ŝ² DQ.
5. **Five devices cannot have meaningful client-level DP (P6d) [numeric arithmetic].** At ε = 8 over 40 rounds the
   per-coordinate noise-to-signal ratio of the GPT-2 B-block sum is ≈ 1060 per round (≈ 150 at ε = 100). The privacy mode COVER should
   ship is **SecAgg + client-side memory (centred, pooled λ) + optional record-level DP-SGD on each device**.

---

## 1. Setting, threat model, hypotheses

The COVER+DC round is as in `08` §5 / `09` §1 (k0.4 Kalman memory, fixed q = 0.4 s²):
- clients run corrected local SGD and report y_k (path average) and z_k (first minibatch gradient at θ_t);
- the server forms ĉ_t = Σ_R p_j(z_j − δ̂_j), with p_j = π_j/π(R), and innovations e_k = z_k − ĉ_t;
- it runs the per-client Kalman update with R_k = s²(1 − 2p_k + Σp²);
- it computes τ̂² as the pooled method-of-moments estimate over seen clients, and λ_k = τ̂²/(τ̂² + V_k);
- it sends the corrections v_k = λ_kδ̂_k − Σ_jπ_jλ_jδ̂_j.

Hypotheses (used throughout; each theorem names the ones it needs).
- **(H1) SecAgg view.** Each round the server learns the reporter set R_t, public metadata (π, the round index, the
  block layout, s² if it is a public constant, q) and the sums Σ_{k∈R_t} u_k of vectors the reporters submit. It
  learns nothing else about individual u_k. This is the honest-but-curious server of Bonawitz et al. 2017 [cited].
  SecAgg reveals R_t (it must know who dropped out), so participation is treated as public.
- **(H2) Several passes per round.** A round may contain several secure-sum passes among that round's reporters (the
  protocol already has several message exchanges). Dropouts between passes are handled by the SecAgg protocol.
- **(H3) Clients follow the protocol** in (a) and (b). In (c) one client may deviate arbitrarily.
- **(H4) M0** (common H, quadratic clients) for every fixed-point statement, as in `08`. Everything is per
  coordinate or per eigen-direction.
- **(H5) DP adjacency.** Client-level DP is replace-one: one client's entire data, and hence all its messages, may
  be replaced; participation is public. Record-level DP is replace-one example inside one client's data.
  Accounting uses zCDP (Bun & Steinke 2016) [cited]:
  - the Gaussian mechanism with L2 sensitivity Δ and noise N(0, σ²I) is ρ = Δ²/(2σ²)-zCDP;
  - composition adds the ρ's;
  - ρ-zCDP implies (ρ + 2√(ρ log(1/δ)), δ)-DP.
  No subsampling amplification is used (conservative).

## 2. (a) SecAgg-compatible COVER+DC

**P1 (metadata determinism) [Lean: `age_closed` (closed form of ageing); the rest by inspection of the recursion].**
Fix s² (public, or client-local s_k²) and q. The Kalman recursion of `09` for client k reads only metadata:
- its prediction step P ← P + q runs every round, so after m absent rounds P = P₀ + mq;
- its observation noise R_k = s²(1 − 2p_k + Σ_Rp²) depends only on R_t and π;
- its gain P/(P + R_k) and posterior (1 − gain)P are functions of P and R_k;
- the lone-reporter skip depends only on |R_t|.

So V_k and the gain are deterministic functions of (R_1, …, R_t, π, s², q). Any party can compute them, and so can
client k on its next visit with the closed form `age_closed`. Hence λ_k = τ̂²/(τ̂² + V_k) is computable on the
client from a broadcast τ̂². **Per-client λ_k is not lost under SecAgg.** If s_k² is private, client k computes V_k
itself, and P3 needs Σπ_k q_k as one more delta-maintained scalar.

**P2 (client-side memory) [Lean: `chat_shift`, `centred_invariant`; numeric: SA-X = DC to rounding].**
1. Reporters submit u_k = π_k y_k and π_k w_k with w_k = z_k − δ̂_k (the *corrected* first-step gradient) to two
   secure sums.
2. The server uses Σu/π(R) for COVER's aggregation, and broadcasts ĉ_t = Σ π_k w_k/π(R).
3. Reporter k updates its own memory with e_k − δ̂_k = w_k − ĉ_t, using the gain from P1.

The sequence of δ̂_k is identical to server-side COVER+DC (same arithmetic, same metadata). z_k never leaves the
device except inside a secure sum.

**P3 (τ̂² from secure sums) [Lean: `delta_sum`, `weighted_var_identity`].** The pooled estimator is
τ̂² = max(0, [Q − Σ p̃_k(1−p̃_k)V_k]/(1 − Σp̃_k²)), with p̃ = π renormalised over the seen clients and
Q = Σ p̃_k(δ̂_k − δ̄)². It needs, per block:
- Q = A2/π_seen − (A1/π_seen)², where A1 = Σ_seen π_kδ̂_k (a vector) and A2 = Σ_seen π_k‖δ̂_k‖²/D (one scalar per
  block), by `weighted_var_identity`;
- the V terms, which are metadata (P1).

A memory changes only when its client reports. So the server maintains A1 and A2 exactly from one secure sum of the
reporters' deltas π_k(δ̂_k^new − δ̂_k^old) and π_k(‖δ̂_k^new‖² − ‖δ̂_k^old‖²)/D (`delta_sum`). The absent clients do
not need to be online.

**P4 (the gauge).** The correction v_k = λ_kδ̂_k − G_t needs G_t = Σ_k π_kλ_k(t)δ̂_k over **all** clients, absent ones
included, with their current λ_k(t).
- (a) **Why it matters [Lean: `gauge_shift`].** Client k runs on h(x − θ_k) − v_k. With normalised mean weights ν̃
  (Σν̃ = 1) and Σπ = 1, the mean fixed point satisfies
  h(x − θ*) = −Σ_k(ν̃_k − π_k)r_k + Σ_kπ_kv_k, with r_k = δ_k − v_k and δ_k = h(θ* − θ_k).
  The first term is the `08` O3 residual, weighted by the tilt. The second is the π-mean of the applied
  corrections. With an approximate gauge Ĝ it equals G − Ĝ. **A gauge error moves the fixed point by ΔG/h with weight
  1, for every step law and weight rule.**
- (b) **Pooled λ is exact [Lean: `pooled_gauge`].** If λ_k = λ̄ for every seen client (per block), then G = λ̄A1, a
  secure sum (P3).
  - *Convention (implementation, 2026-11-27).* While no client of a block has been seen (π_seen = 0, e.g. a first
    round with a lone reporter, which updates no memory), τ̂² = 0 and V̄ = 0, so λ̄ = τ̂²/(τ̂² + V̄) is 0/0. Set
    λ̄ := 0 there; then A1 = 0 and G = 0, as for every λ̄. This is not a new result and changes no claim of P4. The first
    M0 run lacked the guard: G = NaN·0 reached every client, and SA-P diverged on the 1–3 seeds in 400 whose round 0
    had ≤ 1 reporter (F ≈ 1.5·10⁹ = the 10⁶ sentinel averaged over S). That was a code bug, not an instability of
    pooled λ. After the fix, SA-P's secure-sum gauge matches the oracle Σπ_kλ_kδ̂_k to ≤ 2·10⁻¹⁶ (`check_eq.out`).
- (c) **Centred memory (new) [Lean: `centred_invariant`].** Estimate the common gradient with the gain-weighted mean
  ĉ_g = Σ_R π_kg_kw_k / Σ_R π_kg_k. The weights π_kg_k are public by P1. Then
  ΔA1 = Σ_R π_kg_k(w_k − ĉ_g) = 0 exactly, so A1 ≡ 0 (Σ_seen πδ̂ stays 0 from the first round on).
  - With pooled λ the gauge is identically 0. τ̂² needs only the scalar A2 per block, and the round needs only the two
    vector secure sums that server-side DC already uploads (y and z).
  - The change is not free in principle: ĉ_g weights uncertain memories more, and the Kalman R_k is no longer exact
    (it assumes p-weights). Whether this costs accuracy is measured (arm SA-C).
- (d) **Per-client λ with partial participation: lagged gauge [Lean: `lagged_gauge_bound`].** The server can maintain
  Ĝ from the reporters' deltas π_k(λ_kδ̂_k − last contribution). Absent clients then enter with their λ at their
  last report, and the error is |G − Ĝ| ≤ Σ_{k absent} π_k|λ_k(t) − λ_k(t_k)||δ̂_k|. It comes from the ageing and
  from the τ̂² change since t_k.
  - [model statement] No exact secure-sum version exists in general. The absent part of G_t − G_{t−1} is
    Σ_{j absent} π_j(λ_j(t) − λ_j(t−1))δ̂_j: a combination of offline private vectors whose public coefficients
    change at client-specific rates (λ_j(t) = τ̂_t²/(τ̂_t² + A_j + qt)). It is a fixed combination of earlier releases
    only if those rates coincide.
- (e) **Absent clients' memory ageing** is exact in every variant: their V_k ages by P1, and their δ̂_k is frozen
  in all versions alike.

**P5 (price of pooling) [Lean: `shrink_complete_square`, `pooling_price`].** Assume, as in `08` T3, independent
residuals with fixed-point excess (1/2h)Σ_k c_k[(1−λ_k)²τ² + λ_k²V_k] with c_k = (ν̃_k − π_k)². A common λ costs
exactly Σ_k c_k(τ² + V_k)(λ − λ*_k)² more than the per-client λ*_k = τ²/(τ² + V_k). The best common λ is
Σc_kτ²/Σc_k(τ² + V_k). Every seen client that reports regularly has nearly the same steady-state V, so the price is
second order in the spread of V (absent clients dominate it).

**Costs of SA-C** (centred memory, pooled λ), per round, compared with server-side COVER+DC:

| | server-side DC | SA-C |
|---|---|---|
| uplink | y, z | the same two vectors, plus one scalar per block |
| downlink | θ plus one correction vector | θ, ĉ, τ̂², λ̄ (one vector less) |
| server memory | K adapter copies | none |
| client | — | one B-sized buffer more |

SA-L (lagged per-client λ) adds two vector secure sums (the ΔA1 and Δgauge deltas).

## 3. (b) Differential privacy

### 3.1 Record-level DP (DP-SGD on each device)

**P7a (the first-step gradient is free under DP-SGD) [Lean: `path_sum`, `path_average`].** Local SGD
x_{j+1} = x_j − η(g̃_j + v) from x_0 = θ gives y = (θ − x_a)/(ηa) = (1/a)Σ_j g̃_j + v, and z = g̃_0. Under DP-SGD
the accountant (Abadi et al. 2016 [cited]) covers releasing every noisy gradient g̃_j. So (y, z) is
post-processing, and **the extra report costs no record-level privacy**.

**P7b (without DP-SGD, z is the most exposed message) [Lean: `first_step_shift`, `first_step_shift_le`; quadratic
model].**
- A perturbation Δ of the first minibatch gradient (one record's contribution) moves z by Δ.
- It moves the report y by Δ(1 − ηh)^{a−1}/a, i.e. by at most |Δ|/a for 0 ≤ ηh ≤ 2. The downstream path terms
  telescope to the factor (1 − ηh)^{a−1}.
- So the first-step gradient is a times more sensitive to the records it touches. It is also a gradient at a known
  point, which is what gradient-inversion attacks use (Zhu et al. 2019 [cited]).
- Server-side DC uploads z_k in the clear. SA-C uploads it only inside a secure sum.

**P7c (COVER's allocation and record-level loss) [Lean: `Dec10.p7c_rho_ratio`, `p7c_eps_ratio`, `sqrt07_bounds` (√0.70 ∈ (0.836, 0.837)); zCDP linear composition cited, randomised rounding not formalised].** Under DP-SGD at a fixed
noise multiplier, zCDP grows linearly with the number of data accesses (local steps). The weak clients in COVER run
⌊ρs_k + u⌋ full-depth steps (E = ρs_k, ρ = 0.70) instead of top-only's s_k steps, which also touch data. Their
record-level ρ is therefore ×0.70, and in the regime ε ≈ 2√(ρ log 1/δ) their ε is ≈ ×0.84. **COVER's allocation is
a record-level privacy gain for the weak devices.**

### 3.2 Client-level DP (clipping + Gaussian noise on the secure sums)

Each reporter clips its secure-sum inputs (L2): y_k to C_y and w_k to C_w. The memory is projected to radius C_d per
block. Distributed Gaussian noise of total variance σ² per coordinate is added to each sum (Kairouz et al. 2021,
distributed DP [cited]). With π_k ≤ π_max, the replace-one sensitivity of Σπy is 2π_maxC_y.

**P6a (per-client loss under COVER's allocation) [cited composition + arithmetic].** Client k's loss is
ρ_k = Σ_{rounds k reports} Σ_releases Δ²/(2σ²) = n_k·ρ_round. It depends on the **number of reports** n_k, not on the
local steps, because the clip bounds a report whatever the step count. With σ calibrated for the always-reporting
client 0 (ρ = Tρ_round), client k's loss is ρ_k = (n_k/T)ρ. On the GPT-2 law the report rate is
p_k(1 − q_k P(⌊f a_k⌋ = 0)). The step count acts on utility instead: weak clients' y is noisier, so it is clipped
more often (a clipping-induced tilt).

**P6b (the extra z report) [Lean: `budget_split`, `budget_split_eq`].** Under client-level DP the w (z) sum is one
more Gaussian release per round. With a budget c split into the shares P (for y) and Q (for w), and accuracy cost
α²/P + β²/Q (α² = Δ_y²·∂F/∂σ_y², β² = Δ_w²·∂F/∂σ_w²), the cost is at least (α+β)²/(P+Q). Equality holds at the share
β/(α+β) for w. The w-noise reaches the fixed point through the per-client residuals (weight κ) *and* through the gauge
(weight 1, P6c), so β is not small. The dev split is (y, w, A2) = (0.60, 0.35, 0.05).

**P6c (fold σ² into the shrinkage) [Lean: `kalman_ss_mono`, `dp_optimal_shrink`, `dp_naive_penalty`,
`residual_mono`, `residual_le_min`, `dc_gain`, `gauge_amplified_lambda`, `centred_invariant`].**
1. *Observation noise.* With SecAgg noise ξ on Σc_kw_k (c_k = π_kg_k), ĉ_g carries noise σ_w²/(Σc)². So
   R_k^DP = R_k + σ_w²/(Σ_R c)². The noise is common to the round's reporters; treating it as independent is
   conservative. The steady-state predicted variance solves P² = qP + qR. It is non-decreasing in R
   (`kalman_ss_mono`), so V_DP ≥ V and λ falls.
2. *Optimal shrinkage.* λ*_DP = τ²/(τ² + V_DP) minimises the residual (1−λ)²τ² + λ²V_DP (`dp_optimal_shrink`, with
   V_DP = V + σ²_eff). The residual τ²V_DP/(τ² + V_DP) is ≤ min(τ², V_DP) (`residual_le_min`) and non-decreasing in
   σ² (`residual_mono`). The gain over COVER is τ⁴/(τ² + V_DP) (`dc_gain`): positive, and → 0 as ε → 0. **In this
   model, and at equal noise on the y-sum, DP-aware COVER+DC is never worse than COVER and degrades smoothly into it.**
   At equal *total* budget, the w and A2 releases take a share of ρ (P6b). That raises the y-noise by 1/FRAC_y, which
   this comparison does not count. On M0 this share is the whole loss of SA-C-DP against COVER-DP (§5, [numeric]).
3. *Naive rule.* A rule that ignores σ² (λ_n = τ²/(τ²+V)) pays exactly τ⁴σ⁴/((τ²+V)²(τ²+V+σ²)) more
   (`dp_naive_penalty`). Its plug-in τ̂² is also biased upward by the unsubtracted noise. In an IID world (τ² = 0) it
   therefore keeps λ > 0 and injects DP noise that COVER does not have.
4. *Gauge amplification.* With centred memory and noisy ĉ_g, `centred_invariant` gives ΔA1 = −ξ exactly (before the
   radius projection). So A1 = −Σ_s ξ_s performs a random walk with variance Γ_t = Σ_s σ_{w,s}². This is generic: the
   common gauge is a neutral direction of the memory recursion, so noise injected into it never decays.
   - The applied corrections then have π-mean λ̄A1 ≠ 0, which enters the fixed point with weight 1 (P4a), while the
     memory errors enter with weight κ = Σ(ν̃_k − π_k)².
   - The excess (1−λ)²τ²κ + λ²(Vκ + Γ) is minimised at λ = τ²/(τ² + V + Γ/κ) (`gauge_amplified_lambda`). On the
     GPT-2 law ν = (.298, .256, .217, .136, .093), so κ ≈ 0.0285 and **gauge noise is weighted ≈ 35×**.
   - As Γ_t grows linearly in t, the aware λ → 0 and SA-C-DP falls back to COVER-DP.
   - Tree aggregation for running sums (Dwork et al. 2010; Chan, Shi & Song 2011; DP-FTRL, Kairouz et al. 2021
     [cited]) would make Γ_t grow polylogarithmically. Not done.
   - The aware rule implemented: λ̄ = τ̂²/(τ̂² + V̄ + Γ_t/κ̂), with κ̂ from the empirical reporter shares (public). Its
     τ̂² subtracts Γ_t/π_seen² from Q.

**P6d (five clients) [numeric arithmetic].** Per round the noise on a d-dimensional π-weighted sum is
σ = 2π_maxC/√(2ρ/T) per coordinate, against a per-coordinate signal ≈ C/√d. The noise-to-signal ratio is
≈ 2π_max√(dT/(2ρ)).
- GPT-2 B blocks: d = 368,640, π_max = 0.2, T = 40. ε = 8 gives ρ ≈ 1.05 and a ratio ≈ 1060 per round. ε = 100
  still gives ≈ 150.
- M0 (d = 32): the ratio is ≈ 9.9 at ε = 8, 3.3 at ε = 30 and 1.4 at ε = 100 (the dev numbers below).

Client-level DP needs populations of thousands (McMahan et al. 2018 [cited]); with K = 5 it is not a meaningful
mode for COVER.

## 4. (c) The tension with direction #2: what survives

**P9a (no per-round attribution under SecAgg) [Lean: `secagg_transfer`, `secagg_no_attribution`].** Moving a
perturbation Δ from reporter a's input to reporter k's input leaves the secure sum unchanged. So any decision F that
sees only the sum (and metadata) takes the same value in "a lies by Δ" and "k lies by Δ". It flags the honest a in
the second world exactly when it flags the liar a in the first.

**P9b (attribution by participation patterns) [model statement; ordinary least squares].** A persistent lie b_a
appears in the round sums exactly in the rounds where a reports. Regressing the anomaly S_t − Ŝ_t on the presence
indicators 1{k ∈ R_t} identifies (b_1, …, b_K) whenever the T × K presence matrix has full column rank (random
participation gives this). So SecAgg alone prevents per-round, not per-client, attribution. The regression is the
*same* differencing computation that would expose an honest client's data. This is why client-level DP is needed to
make SecAgg's protection hold across rounds.

**P9c (DP excludes detection) [cited: DP definition, hypothesis-testing form, Kairouz, Oh & Viswanath 2015].** A lie
is a change of one client's messages, and replace-one client-level DP covers every such change. If the whole server
transcript is (ε, δ)-client-level DP, then any test T satisfies
P(T flags a | a lies) ≤ e^ε·P(T flags a | a honest) + δ.
- **Impossibility:** no server rule can be (ε, δ)-client-level DP *and* detect a client's lie with power above
  e^ε·FPR + δ.
- At ε ≤ 1 (meaningful privacy), the gate, the ledger columns M, C, Y and per-client ŝ² have essentially no power.
- At the ε that five clients need for utility (§3.2), detection is possible again, but then the privacy is nominal.

**P9d (what survives) [Lean: `cap_norm_bound`; `12` S0a/S1/S4 carry over].**

| defence (`12`) | under SecAgg | under client-level DP |
|---|---|---|
| per-client report clip (S0a influence bound ν_aC/(hM₋ₐ)) | survives if enforced by input validation (ZK norm proofs: EIFFeL, Roy Chowdhury et al. 2022; ACORN, Bell et al. 2023; RoFL, Lycklama et al. 2023 [cited, primary sources not re-read]) | survives (DP clips anyway) |
| COVER's "2 × median norm" clip | median is not a sum; replace by a public C or the RMS of the previous round (secure sum of ‖y‖²) | private quantile (Andrew et al. 2021 [cited]) |
| DC weight decoupling (S1: influence ≤ (1−λ)ν̃_a + λπ_a) | survives (property of the client-side correction) | survives, with λ_DP smaller |
| DQ with self-reported n_k | μ and the water-filling need only scalar secure sums; the client applies its own weight | same, scalars with small noise |
| DQ cap w ≤ 2π (S4 capture bound) | survives as the norm bound ‖w_ky_k‖ ≤ 2π_kC (`cap_norm_bound`), checkable by input validation | survives |
| server-side ŝ²_k (S4) | **lost**; pooled ŝ² = Σ_R c_k‖w_k − ĉ‖² (secure scalar sum) survives. Use it for every client and keep the cap: capture is bounded by the cap | pooled, noisy |
| ledger W (realised weight) | survives (metadata, or scalar sums under DQ) | survives |
| ledger M (memory lever), C (first-step agreement), Y (y/z consistency) | per client **lost**; aggregates Σ (existence of an inconsistency, not its owner) survive | lost (P9c) |
| gate (exclusion) | **lost** (P9a); across rounds only by the participation regression (P9b) | lost (P9c) |
| z-lie in the memory (S6) | becomes a common shift π_ab/π(R) of ĉ (`chat_shift`), i.e. a gauge-like shift of every reporter's innovation. A liar controls only its own memory, which equals the consistent-fake-optimum channel (S8, irreducible anyway). A lie in the A2 scalar moves τ̂²; λ ≤ 1 bounds the harm (at worst DFC without shrinkage) | bounded by the clip |

In one sentence: **under SecAgg, and under client-level DP, COVER can bound every client's influence but cannot say
who misbehaved.** The defences of direction #2 that are norm bounds survive. The ones that are detectors do not.

## 5. Numerical results (M0, dev block 8300/8310; `swarm/privacy/summary.txt`)

**[numeric] M0 dev numerics, not proved.** Seeds: tune 8300, eval 8310 (out of sample), check 8390; S = 400 simulated
deployments, D = 16, T = 40. Not preregistered. Laptop rerun of 2026-11-27, after fixing `psim.py`; the first (Kaggle)
run is kept in `swarm/privacy/out/kaggle_v0/`. Files: `swarm/privacy/out/{check_eq.out, tables.txt, campaign.jsonl,
split_demo.out}`.

**Fixes before these numbers** (`psim.py`; WORKLOG 2026-11-27):
- (i) SA-P divergence: λ̄ = 0/0 at π_seen = 0 sent a NaN gauge to every client. This was a code bug (P4b convention
  above), not an instability.
- (ii) The DP-aware accumulators Γ_t and κ̂ were pooled over the S simulated deployments. They are now per deployment.
- (iii) The clip norms were calibrated on the evaluation seed. They now use the tune seed.
- (iv) Block D uses a wider step grid (η_s from 10⁻⁴), and the no-training value F0 is reported.

**Equivalence (P2–P4) [numeric].**
- SA-X equals DC to a relative difference ≤ 3·10⁻¹⁶ (metric, memories and λ, all worlds, two step settings).
- SA-P's secure-sum gauge λ̄A1 equals the oracle Σπ_kλ_kδ̂_k to ≤ 2.2·10⁻¹⁶.

**Block B, no DP (eval excess F; ratio to DC).**

| | X | H | S1 |
|---|---|---|---|
| COVER | 0.01388 (1.649) | 0.00604 (1.041) | 0.00374 (1.000) |
| DC | 0.00841 | 0.00580 | 0.00374 |
| SA-L (lagged gauge) | 0.00773 (0.918) | 0.00575 (0.991) | 0.00375 (1.003) |
| SA-P (pooled λ) | 0.00839 (0.997) | 0.00581 (1.001) | 0.00374 (1.000) |
| SA-C (centred memory) | 0.00841 (1.000) | 0.00582 (1.002) | 0.00374 (1.000) |
| SA-0 (no gauge) | 0.01083 (1.287) | 0.00588 (1.013) | 0.00374 (1.000) |

- Both SecAgg-exact variants match DC within ±0.3 % (se ≈ 2 %). The pooling price of P5 is not measurable.
- Dropping the gauge costs up to 29 % (X), so P4a matters.

**Block C, record-level noise s² → m s² (ratio to COVER at the same m).**
- The s²-aware DC and SA-C are at 0.94 to 1.00.
- The naive rules (base s² in V and τ̂²) are at 1.13 to 1.26 for m = 4 (H, S1) and 1.38 to 1.51 for m = 16. In X at
  m = 4 they are at 0.85.
- So P6c item 3 (the naive penalty) shows clearly at large m.

**Block D, client-level DP** (zCDP, δ = 10⁻⁵, ε of the always-reporting client 0). Each cell gives eval F and, for
SA-C-DP, its ratio to COVER-DP. F0 is the no-training value (X 0.586, H 0.412, S1 0.369).

| ε | X COVER-DP | X SA-C-DP | H COVER-DP | H SA-C-DP | S1 COVER-DP | S1 SA-C-DP |
|---|---|---|---|---|---|---|
| clip only | 0.0188 | 0.0111 (0.593) | 0.00619 | 0.00602 (0.972) | 0.00331 | 0.00331 (1.002) |
| 100 | 0.2549 | 0.3307 (1.298) | 0.1776 | 0.2309 (1.300) | 0.1450 | 0.1925 (1.328) |
| 30 | 0.4782 | 0.5167 (1.081) | 0.3352 | 0.3626 (1.081) | 0.2947 | 0.3198 (1.085) |
| 10 | 0.5652 | 0.5733 (1.014) | 0.3969 | 0.4023 (1.014) | 0.3545 | 0.3603 (1.016) |
| 3 | 0.5836 | 0.5849 (1.002) | 0.4097 | 0.4104 (1.002) | 0.3676 | 0.3683 (1.002) |
| 1 | 0.5881 | 0.5910 (1.005) | 0.4131 | 0.4152 (1.005) | 0.3704 | 0.3720 (1.004) |

- **The tuned optimum is interior for ε ≥ 3.** The one exception is H SA-C-DP at ε = 3, a flat optimum at the smallest
  step with F/F0 = 0.997.
- **At ε = 1, F > F0 at every step ≥ 10⁻⁴.** The optimum is the no-training limit, η_s → 0. At ε ≤ 3 nothing learns
  (F/F0 ≥ 0.995). At ε = 10, COVER-DP removes 4 % of the initial excess.
- The first run's ratios of 1.23 to 1.67 at ε ≤ 10 were artefacts of the grid edge.
- The naive SA-C-DPn is 0.1 to 5 % worse than the aware SA-C-DP in every cell.
- **SA-C-DP is worse than COVER-DP at every finite ε ≤ 100.** It is better only with clipping alone.

**Why: the budget split [numeric].** SA-C-DP gives the y-sum only the share 0.60 of ρ (P6b), so its y-noise standard
deviation is ×1/√0.6. COVER-DP-0.6 is COVER-DP with that same y-noise (`split_demo.py`, tuned and evaluated the same way):

| ε | X: COVER-DP-0.6 / SA-C-DP | H: COVER-DP-0.6 / SA-C-DP | S1: COVER-DP-0.6 / SA-C-DP |
|---|---|---|---|
| 100 | 0.3317 / 0.3307 | 0.2325 / 0.2309 | 0.1938 / 0.1925 |
| 30 | 0.5171 / 0.5167 | 0.3632 / 0.3626 | 0.3205 / 0.3198 |
| 10 | 0.5734 / 0.5733 | 0.4025 / 0.4023 | 0.3605 / 0.3603 |

- At equal y-noise, SA-C-DP is 0.0 to 0.7 % *better* than COVER, as P6c predicts.
- The whole loss against COVER-DP is the share of the budget that the w and A2 releases take. P6c's "never worse than
  COVER" holds at equal noise on the y-sum, not at equal total ε (P6c item 2 now says so).
- With K = 5 and ε ≤ 100, the memory's gain (≤ 0.7 %) is far below the cost of the split (8 to 33 %).

**Consequence.**
- The privacy mode stays SecAgg + SA-C (or SA-P) without client-level DP, plus optional on-device DP-SGD with the
  s²-aware rule.
- If client-level DP is required, use plain COVER-DP.
- A DP-COVER+DC would need a far smaller w/A2 share or many more clients.

## 6. Hypotheses Lean adds, and what is not in Lean

See the docstrings of `lean/Audit/Privacy.lean`. The main extra hypotheses:
- τ² + V > 0 (P5, P6);
- Σ_R c ≠ 0 (P2, `centred_invariant`; it fails only when no client updates);
- π ≥ 0 (P4d);
- q > 0, R ≥ 0, P > 0 (`kalman_ss_mono`);
- η ≠ 0, a ≥ 1 (`path_average`);
- 0 ≤ ηh ≤ 2 (`first_step_shift_le`);
- P, Q > 0 (`budget_split`);
- κ > 0 (`gauge_amplified_lambda`).

Not formalised: the Gaussian mechanism, zCDP composition and conversion, the DP hypothesis-testing bound, the
identifiability in P9b, the MMSE property of the Kalman filter, and the mean-field step from the noisy recursion to
the fixed point.

## 7. Prior art (not re-read from primary sources in this session)
- **SecAgg.** Bonawitz et al. CCS 2017.
- **DP.** DP-FedAvg (client-level, McMahan et al. ICLR 2018); DP-SGD (Abadi et al. CCS 2016); zCDP (Bun & Steinke
  TCC 2016); distributed discrete Gaussian (Kairouz, Liu & Steinke ICML 2021); adaptive clipping (Andrew et al.
  NeurIPS 2021); tree aggregation (Dwork et al. 2010, Chan et al. 2011, DP-FTRL Kairouz et al. 2021).
- **Robust secure aggregation.** EIFFeL, ACORN, RoFL.
- **Client-side control variates.** SCAFFOLD keeps c_i on the client (Karimireddy et al. 2020). It still sends c_i
  deltas in the clear, and its server-side c is a plain mean, which is our pooled gauge.

Candidate new content:
- the metadata determinism of the EB/Kalman state (P1);
- the centred memory, which makes EB-shrunk control variates SecAgg-exact with no extra vector (P4c);
- the gauge-amplification factor 1/κ under DP (P6c);
- the a× sensitivity of the first-step gradient (P7b).
