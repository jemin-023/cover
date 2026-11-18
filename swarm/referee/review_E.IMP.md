# Referee review — E.IMP (prover-2) — round 1

Files reviewed (read-only, as of 2026-11-17 04:52): `swarm/prover-2/E.IMP_statement.md` (S), `E.IMP_proof.md` (P).
Cross-checked against `code/smallnet.py::make_world` (world L) and `code/lm/fedlora.py::make_world` (world X).

## 0. What is claimed
In M0 with known curvature, a client k whose offset b_k is independent of every other client's (C2) and which departs
at an exogenous t_dep has these properties.
- **IMP.1.** For every server rule and every allocation of the other clients, the floor at every later round is
  π_k² E tr Cov(b_k | own pre-departure reports). Other clients' coverage is irrelevant to it.
- **IMP.2.** The posterior-mean memory attains the floor.
- **IMP.3.** In the Gaussian case:
  - if k was top-only, the floor never falls below π_k² tr Σ_{ℓ|t};
  - if k was covered, it is ≤ π_k²Dσ²/n_k.
- **IMP.4.** The coded algorithms' stationary mean pays the full prior variance of b_k.

## 1. Proof check
- **IMP.a.** Correct. The trained rows follow an affine recursion with deterministic coefficients. The innovation
  ỹ = y − U_aθ does not depend on θ because H_k is known and the noise is additive and state-independent. So the
  server's choice of query points carries no information about b_k in M0.
- **IMP.b.**
  - (i) The induction is the same as B1.2, now including k's pre-departure innovations. ✓
  - (ii) If (b_k, 𝒵_k) ⊥ (b_{−k}, Ξ_{−k}), the π–λ argument gives Cov(b_k | 𝒢_dep) = Cov(b_k | 𝒵_k). ✓
- **IMP.1.** B1.3 and B1.4 apply. The invariance claim follows because the joint law of (b_k, 𝒵_k) involves only k's
  own prior, steps, participation, noise and H_k. ✓
- **IMP.2.** The equality case holds. It is implementable asymptotically, once the other clients' b_j are learned. ✓
- **IMP.3.** At first order in η the innovations are −b_{k,O} + N(0, σ²I/a_s). z̄ is sufficient. The Gaussian
  conditioning gives Σ_post. The Loewner step Σ_{ℓt}(Σ_tt + εI)⁻¹Σ_tℓ ⪯ Σ_{ℓt}Σ_tt⁺Σ_tℓ uses the range argument, and
  the covered-case bound εΣ(Σ + εI)⁻¹ ⪯ εI is correct.
- **IMP.4.** Correct: θ°' is σ(b_{−k})-measurable, C2 holds, and the law of total variance finishes it. It is stated
  for the mean only; mean-square convergence is flagged as not proved. ✓
- **Necessity of C2 (P l.66–69).** Correct, and it is exactly the issue below.

## 2. Defects
1. **C2 is violated by the construction of both test worlds, so "coverage of the others is worth exactly nothing"
   does not describe them as stated (S l.27–28, l.56–58, l.79–83).**
   - **World L (small net).** `smallnet.make_world` builds every client's teacher as T + **common** + lowrank(spec_k)
     (l.86–88). The common low-rank shift is shared by all clients. So b_4 = (common-induced part) + (specific part),
     and b_4 is **not** independent of b_{−4}: the others' reports reveal the common part. The empirical-status row
     "world L: unique by construction" is wrong for C2 as stated. Only the client-specific component is unique.
   - **World X (GPT-2).** Each client's data is a different domain. But every b_k = −∇F_k(0) shares the
     base-model/language component. With an unknown common mean, b_{−k} is informative about b_k. "Each client is its
     own domain (by construction)" establishes disjoint data, not independent offsets. D2's new-domain residual
     (0.91–1.23) is an *upper* proxy and cannot certify independence.
   - **Fix.** Restate C2 as b_k = μ_k(b_{−k}) + ε_k, with ε_k independent of (b_{−k}, Ξ_{−k}, μ). Either grant the
     shared component μ, or make it a function of the others. Then:
     - IMP.1 holds with Σ_post,k := Cov(ε_k | 𝒵_k), after the shared part is learned from the others.
     - The invariance claim applies to the idiosyncratic part only.
     - Coverage of the others *does* help with the shared part. In world L the strong clients cover the lower blocks
       in both arms anyway, so the practical conclusion may survive, but that must be argued.
     - Correct the empirical-status rows: C2 is a modelling assumption, violated as stated in both worlds; the
       idiosyncratic-part version is untested.
2. **GPT-2 scope.** No departure experiment exists on GPT-2 (world L is small-net only). The statement should say E.IMP
   has no GPT-2 evidence. It also inherits the D7 caveat: theory is about the training objective, while the metric is
   held-out CE.
3. **IMP.3 first-order model.** At higher order the per-round report loses efficiency: covariance
   (ΣA^i)⁻¹(ΣA^{2j})(ΣA^i)⁻¹σ² ⪰ σ²/a (see `review_B.2.md`). So "≤ π_k²Dσ²/n_k" for the covered case holds at first
   order in η only. Add "(first order in η)" to the bullet, not only to the hypothesis.
4. **Wording, S l.58.** "the only allocation lever" should be "the only allocation lever *under C2*", because it is
   false for shared-domain clients by the prover's own necessity check.

## 3. Verdict
**SIGN-AFTER-FIXES.** The mathematics is correct under C1–C4. Fix 1 is substantive, not editorial: C2 as stated fails
in both worlds the claim cites. It needs the idiosyncratic-part restatement and corrected empirical status. Fixes 2–4
are scope and wording.
