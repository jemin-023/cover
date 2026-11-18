# Referee review — B.2 (prover-2) — round 1

File reviewed (read-only, as of 2026-11-17 05:15): `swarm/prover-2/B.2_statement.md` (S). The proofs are inline in
that file. I re-derived every item.

## 0. What is claimed
- **(a)** In M0 with known H and Gaussian oracle noise, the minimax excess for COVER's information structure is
  ½σ²tr(H_π⁻¹)Σπ_k²/n_k.
- **(b)** Top-only has a T-independent floor over the class 𝔅.
- **(W)** COVER-as-coded's mean-field gradient error is Σ_v Σ_k(ω_k(h_v) − π_k)²τ_k².
- **(N)** COVER-as-coded is therefore not within any constant factor of (a).
- **(X)** A bias-only crossover r\* = 0.357.
- **(d)** A conjectured matching upper bound.

## 1. Conductor's questions

**Is B.2a a real lower bound over all rules, and under which distributional assumption?**
- **Yes, over all rules, under Gaussian noise.** The estimator class is everything measurable in *all individual
  gradient evaluations* and coins, a superset of every server rule. Adaptivity of the query points is handled correctly:
  z_s = H_kθ_s − g_s = b_k − ξ_s is iid N(b_k, σ²I) whatever the query rule, because ξ_s is independent of the past.
  The Bayes argument with b_k ~ N(0, λI), λ → ∞, is the standard proof that the sample mean is minimax for a Gaussian
  location. It gives exactly the plug-in risk, which is constant in b.
- **Gaussianity is essential to the lower bound.** With non-Gaussian noise the plug-in risk is unchanged (it uses only
  second moments), so the formula remains an *upper* bound for that estimator. The lower bound can fail: for bounded
  noise (e.g. uniform) location can be estimated at rate 1/n² by the midrange, so the minimax risk is o(1/n).
- **It also needs known H (A1)** and the exogenous, conditioned-on participation pattern (n_k fixed).
- The headline should read "minimax value under Gaussian additive oracle noise with known curvature". The assumptions
  list has it; the title and the abstract sentence do not (fix 1).

**Is the upper bound attained by a stated algorithm?** Only by an **oracle estimator**, not by a training algorithm.
- θ̂ = H_π⁻¹Σπ_kb̄_k needs every individual evaluation, every query point θ_s, and the H_k.
- The server receives one path-averaged report per round. In M0 it could invert y_k = φ_a(ηH_k)(H_kθ_t − b_k) + n_k
  if H is known. The resulting per-round covariance is (Σ_iA^i)⁻¹(Σ_jA^{2j})(Σ_iA^i)⁻¹σ² ⪰ σ²/a, with A = I − ηH_k
  (Cauchy–Schwarz; equality iff A = I). So the report-level structure loses efficiency at second order in η, which
  matches S l.31–32.
- No federated training method (COVER, FedNova, PW) is shown to attain 𝔐_C. B.2-N shows COVER-as-coded does not, and
  B.2d is a conjecture.
- The phrase "attained by the plug-in" must be qualified as "an oracle estimator with access to all evaluations and
  known H; no implementable training algorithm attaining it is given" (fix 2).

## 2. Item-by-item check
- **B.2a (S l.23–39).** Correct, under the hypotheses above. The gradient-unit version (H_π⁻¹ → I, drop ½) is also
  correct: ∇F_π(θ̂) = H_πθ̂ − b_π.
- **B.2b (S l.41–48).**
  - Correct. The class comparison has the right direction: COVER's worst case over 𝔅 is ≤ its worst case over ℝ^{KD},
    so ratio ≥ Φ_B^𝔅/𝔐_C → ∞.
  - The equal-compute sufficient condition follows from Cor B.1-M and B.2a.
  - Note that δ_k > 0 is the frequentist form of "r > 0". No measurement certifies it (B.1 empirical status). "The
    coverage term is unavoidable" is therefore conditional on δ_k > 0 (fix 3).
- **Prop B.2-W (S l.50–62).**
  - Correct: with common block-diagonal H, v·θ° = Σω_k(h_v)(v·θ_k), ∇F_π·v = Σ(ω_k − π_k)(v·b_k), the common mean
    cancels, and the offsets are independent.
  - The numbers 0.0286 (COVER) and 0.1399 (top-only lower) check out from the participation shares.
- **Prop B.2-N (S l.64–82).**
  - Correct for **β = 0**. The mean recursion is exactly linear because the plain step has no empty blocks (client 0).
  - G_t = Σρ_kP̄_k(η_t)H_k is symmetric, since each P̄_kH_k is a function of H_k, and G_t → Σρ_kH_k ≻ 0.
  - Then Σα_t = ∞ (η_t = η₀/(1+t/20)), the standard contraction argument, Jensen (∇F_π is affine) and Fatou complete
    it.
  - **Heavy ball is not proved** ("not written out", S l.81–82). Every tuned LM configuration uses β = 0.5, and the
    small-net picks use β ∈ {0.5, 0.9}, so the negative result for the configurations actually run rests on an
    unwritten step (fix 4).
  - The result is asymptotic (T → ∞, η_t → 0). At T = 40 the ratio to 𝔐_C is finite, so the statement should say
    "for all T" explicitly, as it does, and add "asymptotic" to the headline.
- **Cor B.2-X (S l.84–94).** The algebra is correct, but the headline value 0.357 is the η → 0 value. With drift the
  same formula uses ω_k(h) (B.2-W) and the threshold is regime-dependent. From the exact weights in
  `num/r4_exact.out` (COVER, equal τ²):

  | ηh | → 0 | 0.01 | 0.05 | 0.1 | 0.2 | 0.5 |
  |---|---|---|---|---|---|---|
  | Σ(ω − π)² | 0.0286 | 0.0210 | 0.0092 | 0.0105 | 0.0229 | 0.0637 |
  | r\* | 0.357 | 0.263 | **0.115** | 0.131 | 0.287 | **0.797** |

  - So r\* ranges over [0.11, 0.80] for plausible ηh (unmeasured on GPT-2), non-monotonically: the availability tilt
    and the step-saturation tilt partly cancel near ηh ≈ 0.05.
  - The sentence "with r_unseen-proxy ≈ 0.91 the inequality would hold" must also say that D2's 0.91 is an *upper*
    proxy of r, which cannot certify r > r\* (B.1 empirical status).
  - The prover already flags that equal τ² is violated on X (fix 5).
- **B.2d.** Labelled SKETCH/CONJECTURE.
  - The scalar SA constant x²/(2x − 1) checks out: v_t ≈ c²σ²/((2x−1)t).
  - The requirement list (objective consistency, P̄ → I, non-binding clip, c/t steps) is a sound necessary-conditions
    sketch.
  - HT weights as prior art and the κ_part > 1 variance cost are correctly attributed (AUDIT_FIXES N-Knegative).
  - Nothing to sign there yet.

## 3. Fixes
1. S title and l.23–27: "minimax value under Gaussian additive oracle noise, known H_k, conditioned on the
   participation/step pattern". Add a remark that for non-Gaussian noise the formula is an upper bound only.
2. S l.30: "attained by an oracle plug-in estimator using all individual evaluations and known H; not by any stated
   federated training algorithm". Make B.2d the open item that would supply one.
3. S l.44–45: "unavoidable for the information structure *whenever δ_k > 0* (equivalently r > 0); not certified on
   GPT-2".
4. Prop B.2-N: either write the heavy-ball mean-convergence step (β ∈ (0,1), α_t → 0: the companion-matrix mean
   recursion with slowly varying coefficients), or restrict the headline to β = 0 and list β > 0 as a gap. Mark the
   result as asymptotic in T.
5. Cor B.2-X: replace the single r\* = 0.357 with the η → 0 value plus the ηh-dependent range [0.11, 0.80] (table
   above). Say D2 cannot certify r > r\*. Keep the "bias only, no variance" caveat.

## 4. Verdict
**SIGN-AFTER-FIXES (fixes 1–5).** B.2a, B.2b, B.2-W and B.2-N (β = 0) are correct. The negative result is valuable:
it kills the Track-B target "COVER as coded is within a constant of minimax", and it points to objective-consistent
weights as a necessary ingredient. No achievability is claimed, and B.2d stays a conjecture.
