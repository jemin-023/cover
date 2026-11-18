# Referee review — E.R3 (prover-2) — round 1

Files reviewed (read-only, as of 2026-11-17 04:51): `swarm/prover-2/E.R3_statement.md` (S), `E.R3_proof.md` (P),
`num/r3_check.out`.

## 0. What is claimed
- **R3.1–R3.3.** In M0 with unclipped COVER-as-coded at constant η:
  - R3.1: the mean-field fixed point is θ° = G⁻¹Σρ_jP̄_jH_jθ_j.
  - R3.2: permanently dropping client k moves it by an exact amount.
  - R3.3: that move is bounded by ρ_k·(gradient dissimilarity)/λ_min(G'), with a matching lower bound under full
    participation.
- **R3.4.** The clipped version holds, conditional on strong monotonicity (B1) of the clipped mean field.

## 1. Proof check
- **Lemma R3.0.** Correct: E[y|θ,a] = P_k(a)∇F_k(θ) because H_k commutes with (I − ηH_k)^s, and P_kH_k ⪰ 0 for
  ηλ_max ≤ 1.
- **Lemma R3.1.** Correct: on {I_j = 1}, w_j depends only on the other clients' indicators, so
  E[w_jI_jP_j(a_j)] = ρ_jP̄_j. This is the same factorisation as A2.M0 Prop 1, which I have already verified.
- **R3.1.** Correct. It is the same mean equation as A2.M0 Prop 1, and every G term is symmetric PSD. The fixed point
  does not depend on (η_s, β, τ_eff), but it does depend on η through P̄. That is implicit in the text; make it
  explicit (fix 3).
- **R3.2.** Re-derived:
  - G'(θ°' − θ°) = −Σ_{j≠k}ρ'_jP̄_j∇F_j(θ°). Split it with Σ_jρ_jP̄_j∇F_j(θ°) = 0. ✓
  - Monotonicity ρ'_j ≥ ρ_j holds pointwise. ✓
  - The sum identity holds, and on GPT-2 the sum is exactly ρ_k because client 0 always reports. ✓
  - The full-participation specialisation is right. ✓
- **R3.3.** Correct, both the triangle-inequality upper bound and the full-participation lower bound
  ‖M⁻¹v‖ ≥ ‖v‖/λ_max(M).
- **The interpretive remark** is accurate and important: the weak clients' small R3-sensitivity (ρ_3 = .136,
  ρ_4 = .093) is partly their availability under-weighting (E.R4 R4.5), not robustness.
- **R3.4.** The transfer step under B1 is correct (μ‖Δ‖² ≤ ⟨D'(θ°), Δ⟩). So is the deterministic one-round
  removal bound: three-term decomposition, Σ_{j≠k}(w'_j − w_j) = w_k, and min(n_j, ·) is 1-Lipschitz. The prover's
  20 000-instance check has max ratio 0.983.
  - B1 is assumed, not proved. It is correctly labelled "conditional".
  - The clipped mean field is positively homogeneous at large ‖θ‖ (clip factors are scale-free) but not obviously
    monotone, so B1 is a substantive assumption.

## 2. Hypothesis gaps
1. **R3.4 when the remaining reporter set can be empty.** The one-round bound needs |R| ≥ 2. The transfer needs D' to
   be defined with R∖{k} ≠ ∅ a.s. On GPT-2, dropping **client 0** makes R∖{0} empty with positive probability (no
   other client has p = 1). Then B3 fails for the post-drop system, and the empty-block rule (no momentum step)
   changes the mean recursion. R3.2's general sum identity covers this case, but R3.3/R3.4 as stated do not.
   - State k ≠ 0 for the GPT-2 law, or include P(R∖k = ∅) > 0 explicitly. In the latter case θ°' is still
     well-defined, because the conditioned recursion has the same fixed point, as the remark in P l.29–31 says.
2. **Scope relative to requirement R3** (`00_problem` R3: "stable when devices drop out mid-run; the aggregate changes
   little when a device disappears").
   - E.R3 covers *permanent* departure at the level of the mean-field fixed point. Mid-round crashes are inside the
     participation law, so they are covered implicitly through ρ, P̄.
   - It does not cover the transient after the drop, or the fluctuation (variance). The latter is the "jitter" the
     project has measured. The "What this does NOT claim" section says this; the headline should say "fixed-point
     sensitivity", not "stability" (fix 2).

## 3. Fixes
1. Add "k ≠ 0, or the empty post-drop reporter set handled by the conditioned recursion" to R3.3/R3.4 (S l.27–33,
   l.47–56), per gap 1.
2. Title and headline: "fixed-point sensitivity to a permanent drop (mean field)". A bound on the post-drop transient
   or jitter is not part of the claim.
3. R3.1: say explicitly that θ° depends on η through P̄_j. At GPT-2's ηh the drift reverses the weights
   (E.R4 R4.5 table), so the identity of the "most sensitive" client depends on ηh.

## 4. Verdict
**SIGN-AFTER-FIXES (fixes 1–3, all hypothesis or wording).** R3.1–R3.3 are correct and exact in M0 for unclipped
COVER as coded. R3.4 is a correct conditional statement whose condition B1 is unproved and unmeasured.
