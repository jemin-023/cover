# 09 — Drift-aware offset memory for COVER+DC (Kalman memory, automatic ageing)

Written 2026-11-22 (NEXT_STEPS A1). Builds on `08_consistency_and_DFC.md` §3–§5 (offsets, Lemma T2a, Lemma T3) and
`swarm/bayes/REPORT.md` Prop B1. Status of every claim is marked. Code: `code/kill/dfc_smallnet.py`, arms `-k<r>` /
`-ka`.

**Verification (`agent.md` rule).** The algebraic core of K1–K5 and of the τ̂² step is verified in Lean:
`lean/Audit/DriftMemory.lean`, 30 theorems, plus the review additions in `lean/Audit/ReviewDrift.lean`
(`k05_*`, `gainfloor_V_tendsto`, `one_sub_sq_iff`, `one_sub_sq_eq_zero_iff`, `one_sub_sq_pos_iff_two`). They use only
the standard axioms (`propext`, `Classical.choice`, `Quot.sound`), and the rows are in `lean/STATUS.md`. Lean does
*not* cover:
- that the Kalman recursion is the MMSE filter (a standard result);
- convergence of the Riccati iteration for P (the steady state is the unique positive fixed point, `ss_unique`, but
  the iteration is not proved to converge to it; only the V iteration of K1a is, `gainfloor_V_tendsto`);
- the integral mean-value step and the C² assumption of K3;
- the moment model E d² = κΣM + R + R′ of K4 (independence and the neglected gauge term enter there);
- that independence of the errors implies a diagonal second-moment matrix: in the τ̂² step (`tau_moment_diag`,
  `tau_unbiased`) and in `obs_noise`, independence is *encoded* as a diagonal matrix C (resp. covariance s²I);
- that E[N/D] = κ̂ in K4: Lean shows only that the *ratio of the pooled expectations* equals κ (`pooled_ratio`).

The steady state, K1a and K5 were also checked numerically: the Riccati iteration and a 400k-step Monte Carlo agree
with the closed forms to 3 digits. Lean added hypotheses (copied from `lean/STATUS.md`): q, R > 0 (steady state);
0 < g < 1, R > 0 (K1a); 0 < g < 2, R > 0, 0 < K < 1 (K5); τ² > 0, V ≥ 0, q ≥ 0 (K2; q > 0 for the bound, the limit
and the half-life); D, D_l > 0 (K3); Σ w·den > 0 and κ ≥ 0 for the truncation (K4); Σp = 1 and 1 − Σp² ≠ 0 (τ̂²
step; on the simplex this holds iff no client has all the weight, i.e. at least two reporters, `one_sub_sq_iff`,
`one_sub_sq_pos_iff_two`); independence as diagonal covariance (τ̂² step, `obs_noise`).

## 0. Summary

- **Problem.** COVER+DC stores each client's offset δ_k = g_k(θ) − g_π(θ) (measured from first-step gradients) and
  shrinks it by λ_k = τ̂²/(τ̂² + V_k). Lemma T2a ("drift-free") needs a common Hessian. In a real network the offset
  moves with θ: δ_k(θ') − δ_k(θ) ≈ (H_k − H_π)(θ' − θ). V_k counts only noise, so it goes to 0, λ_k → 1, and the
  server trusts a stale memory. A departed client's frozen offset keeps steering every correction (small-net world L).
- **Model.** Treat δ_{k,t} := δ_k(θ_t) as a random walk with per-round increment variance q_t. The optimal memory is
  then a local-level Kalman filter. Three consequences follow, and none needs a tuning knob:
  1. the gain stays bounded away from 0 while the offsets drift and returns to 1/n when they stop (K1, K5);
  2. the variance used in λ is the *predicted* variance at the point where the correction is applied, which grows
     while a client is absent, so absent clients **age out continuously** (K2);
  3. q is tied to how far the server moved: q_{l,t} = κ_l·‖θ_{t+1} − θ_t‖²/D, where κ_l (a curvature-heterogeneity
     constant) is estimated online from consecutive reports at no communication cost (K3, K4).
- **Relation to what we have.** The current fix, gain floor g = 0.5 (`-g0.5`), is the steady-state Kalman gain for
  q/R = g²/(1−g) = 0.5 (Prop B1; R = the observation noise, which `08`'s arms take as s²). But its V is too small by a factor (2−g)/(1−g) = 3, so λ is still too trusting
  (K1a). It also never ages absent clients. And in M0 (common H, so κ = 0) the drift-aware memory is exactly the 1/n
  memory of `08`, which is why "Kalman memory, no gain" in `swarm/bayes` was the expected result there.

## 1. Setting and observation model

Per block l (a LoRA block on GPT-2; a layer of the core on the small net), D_l coordinates, everything per
coordinate. Round t, reporters R_t, normalised weights p_j = π_j/Σ_{R_t}π.

- First-step gradient of reporter k: z_k = c_t + δ_{k,t} + ε_k, with c_t = g_π(θ_t), Var ε_k = s²_t (per coordinate,
  estimated free from the half-batch difference of the first step).
- Server's same-round measurement (as in `08` §3): ĉ = Σ_j p_j(z_j − δ̂_j), e_k = z_k − ĉ.
- Then e_k = δ_{k,t} − Σ_j p_j(δ_{j,t} − δ̂_j) + (ε_k − Σ_j p_jε_j).
  - The middle term is common to all clients (a gauge term). The correction actually sent,
    v_k = λ_kδ̂_k − Σπ_jλ_jδ̂_j, cancels it exactly when λ is common (`08` T3 remark); we ignore it as `08` does.
  - **Observation noise** (exact, independent ε): R_{k,t} = Var(ε_k − Σp_jε_j) = s²_t(1 − 2p_k + Σ_j p_j²).
    `08` used s² (conservative). With 5 equal clients R = 0.8 s².
  - The noise terms of different k in one round are correlated through Σp_jε_j. The per-client filter below ignores
    this (as `08` does); it is the standard decoupled approximation.
  - **Lone reporter (erratum, 2026-11-22) [Lean: `lone_reporter`].** If only client k reports (p_k = 1),
    then ĉ = z_k − δ̂_k and e_k = δ̂_k exactly: the measurement carries no information about the offsets. Consistently,
    R_k = s²(1 − 2 + 1) = 0. Feeding it to the filter anyway is wrong in two ways. With q > 0 the gain is 1 and V
    collapses to 0, so the memory becomes falsely confident. With q = 0 (or κ̂ = 0) the gain is 0/0, giving NaN. The
    first code version had this bug (M0: EBDFC-K0 diverged to ~1e10; it probably caused part of the `-ka`
    divergences). **Rule:** skip the observation step for a block with fewer than two reporters. Keep the
    prediction (ageing) step.
  - The gauge term G_t = Σ_{j∈R_t} p_j(δ_{j,t} − δ̂_j) is common to the round's reporters, so e_k measures δ_k − G_t.
    The shift does not matter for offset differences. It does vary between rounds, though, so averaging a client's
    reports across rounds mixes gauges. Its size is about Σp_j²P_j, small once the memory has settled, but not in the
    first rounds or with few reporters. This is left as an approximation, as in `08`.

## 2. Drift model and the optimal filter

**Model (local level).** δ_{k,t+1} = δ_{k,t} + w_{k,t}, E w = 0, Var w = q_{l,t} per coordinate, independent of
past noise. E w = 0 is the modelling assumption: the server does not predict the *direction* of the drift
(it could in principle; that is the T2′ residual (H_k − H_π)Δθ. Predicting it needs D² numbers per client; see §7).

**Proposition K1 (drift-aware memory) [standard Kalman filter; exact MMSE under Gaussian model, best linear
otherwise; step 5's τ̂² identity Lean-verified with independence encoded as a diagonal second-moment matrix: `tau_moment_diag`, `tau_unbiased`, `obs_noise`; Riccati convergence not formalised].** Keep, per client and coordinate (or block), the mean δ̂_k and the *predicted* variance P_k (variance of
δ̂_k − δ_{k,t} at the next round's point). With a flat prior:
1. First report: δ̂_k ← e_k, posterior variance V = R_{k,t}.
2. Later report: K_k = P_k/(P_k + R_{k,t}); δ̂_k ← δ̂_k + K_k(e_k − δ̂_k); V = (1 − K_k)P_k.
3. No report: V = P_k (nothing changes).
4. Every round, for every client seen at least once: P_k ← V + q_{l,t} (prediction to θ_{t+1}).
5. Two variances, two time points:
   - **τ̂² at θ_t, with V.** τ² is the spread of the offsets δ_{k,t}, and the memory's error with respect to δ_{k,t}
     is V_k (the variance *before* the prediction step). So τ̂² = max(0, [Q − Σp_k(1−p_k)V_k]/(1 − Σp_k²)), the
     unbiased pooled form of `swarm/bayes`, with V_k (for an absent client, its accumulated P from earlier rounds).
   - **λ at θ_{t+1}, with P.** λ_k = τ̂²/(τ̂² + P_k), P_k = V_k + q_{l,t} (Lemma T3 with V_k := P_k).
   *Erratum (2026-11-22, found in the first dev run):* the first version used P_k in τ̂² as well. That subtracts an
   extra q from the spread, so τ̂² is biased low by exactly q **before truncation at 0** (q common to the block, since Σp(1−p) = 1 − Σp²;
   Lean `tau_bias_eq_q`; after the max(0,·) the bias is not exactly q). In the run τ̂² was driven to 0 for whole stretches,
   and Prop-W weights then fell back to pure precision weights in heterogeneous worlds.
*Proof.* Steps 1–4 are the Kalman recursion for a scalar local-level model, coordinate by coordinate (equal P across
the coordinates of a block, because s² and q are per block). In step 5, E Q = (1 − Σp²)τ² + Σp(1−p)V for
independent errors of variance V around δ_{k,t} (`swarm/bayes` N-section), so the τ̂² line is unbiased before
truncation. The λ line is Lemma T3 applied to the error of δ̂_k as an estimate of δ_{k,t+1}, the offset that
matters during round t+1's local run. ∎

**Steady state (constant q, a report every round) [Lean: `ss_quadratic`, `ss_unique`, `ss_gain`; numerically checked].** Put r = q/R. The predicted variance solves
P² − qP − qR = 0, so

```
P* = R·(r + √(r² + 4r))/2 ,   gain K* = (−r + √(r² + 4r))/2 ,   K*²/(1 − K*) = r ,   V* = K*R ,  P* = K*R/(1 − K*).
```
Lean proves that P* is the unique positive fixed point of the Riccati map; that the Riccati iteration converges to it
is **not formalised** (checked numerically). Check: r = 0.5 gives P* = R, K* = 0.5. For small r, K* ≈ √r: the memory's effective window is 1/√r rounds.

**Corollary K1a (what the gain floor g got wrong) [Lean: `gainfloor_V`, `gainfloor_V_tendsto`, `gainfloor_ratio`, `gainfloor_Pstar`; numerically checked].** A constant gain g with the `08` recursion
V ← (1−g)²V + g²R converges to V_run = gR/(2 − g) (Lean: unique fixed point `gainfloor_V`, convergence from any start
`gainfloor_V_tendsto`, since (1−g)² < 1). If the offsets really drift with q = g²R/(1−g) (the drift for which
g is optimal), the true predicted error variance is P* = gR/(1 − g). So

```
P* / V_run = (2 − g)/(1 − g)      (= 3 at g = 0.5, ≈ 2 at g = 0.05).
```
The shrinkage of `-g0.5` uses a variance three times too small and is too trusting. (Prop B1 states the posterior
factor 2 − g; the extra 1/(1 − g) is the prediction step, which B1 left out because in M0 q = 0.)

## 3. Ageing of absent clients falls out

**Corollary K2 (continuous ageing) [Lean: `ageing_antitone(_nat, _seq)`, `ageing_bound`, `ageing_tendsto`, `ageing_half`].** If client k is absent for m rounds, P_k grows by Σ_{r} q_{l,r} over
those rounds. Here V_k is the *posterior* variance at the client's last report (the variance before any prediction
step, as in §2 step 5), and every prediction step since then, including the one to the round where λ is applied,
adds its q. Hence

```
λ_k = τ̂² / (τ̂² + P_k) = τ̂² / (τ̂² + V_k + Σ_{prediction steps since the last report} q_{l,r})  →  0 .
```
(The Lean `lam τ2 V q m = τ²/(τ²+V+mq)` takes V to be the posterior variance at the last report and m the number of
prediction steps since then. In the τ̂² of step 5 an absent client enters with its accumulated variance at the
current round's point, i.e. its P from the previous prediction steps.)
For constant q, λ_k halves after m½ = (τ̂² + V_k)/q rounds and then decays like τ̂²/(mq). Consequences:
- a departed client's offset leaves the correction (λ_k → 0) and also leaves the gauge mean Σπ_jλ_jδ̂_j;
- its growing P_k enters the Vt term of τ̂², so its stale spread does not inflate τ̂²;
- a client that comes back is re-learned at gain P_k/(P_k + R) ≈ 1: the stale memory is overwritten in one report.
Compared with the hard age-out (`-a10`, exploratory fix of world L), there is no threshold to tune, and the speed of
forgetting follows the drift actually present. If the server stops moving (q → 0), nothing is forgotten, which is
right, because then the offset really is still valid.

## 4. Where q comes from: curvature heterogeneity × server movement

**Proposition K3 (drift variance) [derived under the stated isotropy assumption; the trace step is Lean-verified: `iso_trace`, `second_moment_trace`, `drift_variance_K3`].** Let F_k be C². By the mean value
theorem in integral form,

```
w_{k,t} = δ_k(θ_{t+1}) − δ_k(θ_t) = A_{k,t} Δθ_t ,   A_{k,t} = ∫₀¹ (H_k − H_π)(θ_t + sΔθ_t) ds ,   Δθ_t = θ_{t+1} − θ_t .
```
Write M_t = ‖Δθ_t‖²/D for the mean-square server movement (D = number of trained coordinates). If the direction of
Δθ_t is isotropic relative to A_{k,t} (E[uu^T] = I/D for u = Δθ/‖Δθ‖), then for the coordinates of block l

```
E‖w_{k,t,(l)}‖²/D_l = κ_{k,l,t}·M_t ,     κ_{k,l,t} = ‖A_{k,t,(l,:)}‖_F² / D_l ,
```
where A_{(l,:)} are the rows of block l. So q_{l,t} = κ_l·M_t, with κ_l = Σπ_kκ_{k,l} (pooled over clients).
*Proof.* E‖A u‖² = tr(A E[uu^T] A^T) = ‖A‖_F²/D; multiply by ‖Δθ‖². ∎

What this says:
- κ_l is a per-block **curvature-heterogeneity constant** (zero iff the clients' Hessians agree on the rows of block
  l along the path). In M0 (A1, common H) κ = 0 and the filter is the `08` 1/n memory exactly. Lemma T2a is the
  special case κ = 0.
- The drift scales with **how far the server moved**. Early in training (big steps) the memory is fast. As the step
  size decays and θ converges, M_t → 0, so q → 0 and the gain returns to the averaging regime 1/n. A fixed gain floor
  cannot do this. It keeps g = 0.5 forever, so late in training the memory is noisy for no reason (K5).
- Isotropy is an assumption. Δθ is in fact aligned with the top Hessian directions. In that case κ is the
  Δθ-weighted version of the same quantity. The online estimate in K4 measures the effective κ along the actual
  path, so it does not rely on isotropy.

**Proposition K4 (online estimate of κ, method of moments) [derived; under the stated model the *ratio of the pooled expectations* E N/E D equals κ, the pooling algebra being Lean-verified: `pooled_ratio`, `pooled_ratio_trunc`, `drift_sum`. E[N/D] = κ, i.e. unbiasedness of the ratio estimator itself, is not formalised and is only approximate (ratio estimator with random D)].**
For a client reporting at rounds t' < t (consecutive reports), d = e_{k,t} − e_{k,t'} has, per coordinate,

```
E d² = κ_l · Σ_{r=t'}^{t−1} M_r  +  R_{k,t} + R_{k,t'}
```
(independent noise across rounds; the gauge term's change between rounds and the cross-client noise correlation are
neglected). Pool over clients and reports with forgetting factor ρ (code: ρ = 0.99 per report, about a 20-round
window with 5 reporters; 0.95 was too noisy: κ̂ jumped from 153 to 0 within the first 30 rounds):

```
κ̂_l = max(0, N_l / D_l) ,   N_l ← ρN_l + [mean(d²) − R_{k,t} − R_{k,t'}] ,   D_l ← ρD_l + Σ_{r=t'}^{t−1} M_r .
```
Cost: no extra communication; the server keeps the previous e_k per client and block (K·D floats, the same size as the
offset memory) and a running sum of M_t. An alternative with no extra storage is innovation covariance matching
(E[(e_k − δ̂_k)²] = P_k + R, Mehra 1972), but it depends on the filter being right, while the difference estimator
does not use the filter at all.
- Truncation at 0 biases κ̂ up slightly when the true κ = 0 (IID, M0). In that case q is tiny but positive and the
  memory forgets slowly. The cost is a small loss of averaging, not a bias.
- Until the first pair of reports κ̂ = 0, so the first rounds use the static model.
- **Correlated increments (caveat).** The moment equation needs uncorrelated drift increments w_r = A_rΔθ_r across
  rounds, which is the random-walk assumption of §2. Along a real path, A persists and successive steps point the same
  way (momentum), so E(Σw)² can far exceed ΣE w². κ̂ is then biased **up** when the steps are aligned, and the memory
  forgets too fast. A regressor (Σ_r √M_r)² (the fully aligned case) would bound this bias from the other side.

## 5. Gain-floor mismatch (why "fixed g" cannot be right across training)

**Proposition K5 [Lean: `constgain_X`, `constgain_opt`, `constgain_min_at_Kstar`; numerically checked].** A constant gain g tracking a local-level offset (drift q, noise R) has steady-state
posterior error variance

```
X(g) = [(1 − g)² q + g² R] / (g(2 − g)) ,
```
minimised at g = K*(q/R) of K1, uniquely. Exactly X(g) − K*R = R(g − K*)²/((1 − K*)g(2 − g)) for 0 < g < 2.
*Proof.* The error x_t = δ̂_t − δ_t satisfies x_t = (1−g)(x_{t−1} − w) + gν, so
X = (1−g)²(X + q) + g²R. ∎
With q_t = κM_t falling by orders of magnitude over training (the step size decays and θ converges), no single g is
near K* for the whole run. At q → 0, X(g) → gR/(2−g) > 0, while the 1/n memory's error → 0.

## 6. Implementation (small net, `code/kill/dfc_smallnet.py`)

Arm suffixes (combine with `EBDFC` / `EBDFC-W`):
- `-k<r>`: K1 with fixed drift q_l = r·s²_l per round (s²_l = the round's pooled noise estimate). `-k0.5` is
  *close to*, not equal to, the drift-aware counterpart of `-g0.5`. The Kalman arms use R = s²(1 − 2p + Σp²) = 0.8 s²
  with 5 equal reporters, so r = q/R = 5/8 and K* = (√185 − 5)/16 ≈ 0.538 [Lean: `ReviewDrift.k05_ratio` (R = 0.8 s², r = 5/8), `k05_closed_form`
  (K* = (√185 − 5)/16), `k05_bounds` (0.5375 < K* < 0.5377), `k05_gain` (whole chain from q = s²/2, R = 0.8 s²); `k05_gain_gt_half`: K* > 1/2] The exact
  counterpart of g = 0.5 would be q = 0.5·R = 0.4 s² (`-k0.4`).
- `-ka[<ρ>]`: K1 + K3 + K4: q_{l,t} = κ̂_l·M_t, κ̂_l from consecutive reports, ρ = 0.99 by default.
- The memory update runs after the whole server step (it needs M_t of all layers). The old arms' code path is
  unchanged. A run of `EBDFC-W-g0.5` with the new file is identical to the committed version to the last digit.
- Observation noise R_{k,t} = s²(1 − 2p_k + Σp²) in the Kalman arms (`08`'s arms keep s²).

GPT-2 port (`code/lm/fedlora.py`, NEXT_STEPS B6): same per-block state (δ̂, P, previous e, κ̂ numerator and
denominator), M_t from the B-block movement of the server step. Add about 30 lines to the COVER-dc sketch.

## 7. Open points

- **Predictable drift.** w = A_kΔθ is known in direction if A_k is. A rank-1 or diagonal estimate of A_k (from the
  regression of e_{k,t} − e_{k,t'} on θ_t − θ_{t'}) would turn the random walk into a controlled local-level model and
  remove part of the T2′ residual instead of only discounting it. Not attempted (storage and noise).
- **Fixed-point bias vs gain** (NEXT_STEPS A4): with the drift model, the T2′ residual during a local run is
  (H_k − H_π)(x − θ_t) plus the memory error with variance P_k. A bound in terms of κ, the local path length and K*
  would quantify "a faster memory helps". To be written.
- κ̂'s variance with few clients per block, and whether one κ per block (not per client) is enough.

## 8. Evidence

Small net, dev seeds 0–4, exploratory (`code/results/dfc/dev_kalman2.txt`; details in `WORKLOG.md` 2026-11-22 part 3):
- K1 with fixed drift and π weights (`EBDFC-k0.5`) is ≤ COVER in all 5 worlds (S1 ≈ 0).
- With PP2 it is −.022 to −.099 vs COVER, with no blow-ups. The heavy tail of DFC+PP2 is gone.
- With Prop-W weights it loses in REV and L.
- The online κ̂ (`-ka`) is unstable. It is shelved until the correlated-increment bias (§4 caveat) is handled.
- **M0 (24 worlds, block 7300, exploratory):** fixed drift q = 0.4 s² is never worse than COVER (max 1.003; with
  PP2 1.047 = COVER+PP2). It fixes the IID small-step failure. But it keeps less gain: X .55 vs .35 for the slow
  memory, H .95 vs .76. This is K5's prediction: a fixed q forgets when κ = 0.
- After the lone-reporter fix (§1), `-ka` is still unstable on the small net, so the κ̂ estimator itself is the
  problem.
- Open: a q that is ≈ 0 in M0 and ≈ 0.4 s² on the net. Candidate: multiple-model adaptive estimation over a q grid,
  with weights from the innovation likelihood. Fresh-seed preregistration is pending.

## 8b. Multiple-model memory (MMAE): drift chosen by the data

**Why.** The measured trade-off (§8):
- Slow memory (q = 0) is best in M0 and stale on the net.
- Fixed q = 0.4 s² is safe on both but gives up M0 gain.
- The online κ̂ is unstable.
A classical answer to an unknown process-noise level is multiple-model adaptive estimation (MMAE; Magill 1965),
with IMM-style switching (Blom and Bar-Shalom 1988).

**Rule (code: small net `-m<r>`, M0 `EBDFC-M<r>`).** Models m = 1..M with drift q_m (here {0, r·s²}).
1. Each model runs its own K1 filter (δ̂_k^m, P_k^m) on the same measurements e_k^m = z_k − ĉ^m. Its ĉ^m uses its own
   memory. Lone-reporter blocks are skipped (§1).
2. Model weights μ_m per block. Update with the Gaussian innovation likelihood of the block's reporters:
   log μ_m ← log μ_m + Σ_{k, coords} [−½ log S_k^m − ½ (ν_k^m)²/S_k^m], where ν = e − δ̂^m and S = P^m + R.
   Normalise, then floor: μ ← (1 − ε)μ + ε/M (ε = 0.05, a uniform switching probability).
3. Output by moment matching: δ̂_k = Σμ_m δ̂_k^m. The variances are V_k = Σμ_m(V_k^m + (δ̂_k^m − δ̂_k)²) for τ̂²
   (before prediction) and P_k = Σμ_m(P_k^m + (δ̂_k^m − δ̂_k)²) for λ_k = τ̂²/(τ̂² + P_k).
4. Each model predicts with its own q_m. Absent clients age in every model.

**Properties [Lean: `lean/Audit/MultiModel.lean` — `mix_var_identity`, `mix_var_ge`, `mix_sqerr_exact`, `mix_sqerr_le`, `mix_sqerr_vec`, `floor_simplex`, `bayes_update(_equal)`; (d) is not a theorem].**
- (a) Moment matching gives the exact mean and variance of the model mixture: Σμ(P + (d − d̄)²) = Σμ(P + d²) − d̄².
- (b) **Bounded between the models:** for any true offset δ, (δ − Σμ_m d_m)² = Σμ_m(δ − d_m)² − Σμ_m(d_m − d̄)²
  ≤ Σμ_m(δ − d_m)² ≤ max_m (δ − d_m)². So the combined memory's squared error never exceeds that of the worse model
  at that moment.
- (c) The floor keeps every weight in [ε/M, 1 − ε + ε/M]. No model is ever switched off for good, so a regime change
  (e.g. drift stops late in training) can be followed.
- (d) Expected behaviour (not a theorem): with κ = 0 (M0) the innovations of the q = 0 model are not larger than
  predicted, and its smaller S gives it a higher likelihood, so μ → the q = 0 model. With drift, the q = 0 model's
  innovations grow beyond P⁰ + R and the likelihood moves μ to the drifting model.
  - Caveat: the likelihood is misspecified (cross-client noise correlation, the gauge term, the estimated s²). A
    systematic underestimate of R pushes μ towards the drifting model even with κ = 0.
- (e) Cost: M parallel memories (2× server memory for M = 2). No communication.

**Smoke test (2026-11-22, d1): FAILED on the small net.**
- The weights choose q = 0 in M0 (as intended: full slow-memory gain, X .396, H .802 of COVER). But S1 small step
  is 1.145, the old IID failure.
- They also choose q = 0 on the net, where the zero-drift memory goes stale: S2 +.10, O +.17, L +.09 vs COVER, while
  the fixed q = 0.4 s² is ≤ COVER in the same run.
- So (d) fails in practice. The one-step likelihood does not detect a drift that is small per round but builds up
  over the correction horizon. The theorems (a)–(c) hold but do not help here: bounded by the worse model *at each
  moment* does not protect against picking the stale model persistently.
