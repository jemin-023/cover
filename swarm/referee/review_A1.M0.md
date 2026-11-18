# Referee review — A1.M0 (prover-1, Lyapunov approach) — round 1

Files reviewed (read-only, 2026-11-18): `swarm/prover-1/A1M0_statement.md` (S), `A1M0_proof.md` (P), `checks/check_m0.py`.
Reconciled against prover-3's `A2M0_statement.md` (exact recursion; my round-1 review `review_A2.M0.md`).
Referee scripts (seeds ≥ 1000): `swarm/referee/scripts/a1m0_reconcile.py`, `a1m0_noncomm.py`, `a1m0_bfp.py` (+ `.out`).

## 0. What is claimed, in one line
For unclipped COVER in M0 with frozen η: the conditional mean of the aggregate is Ā(θ − θ̄) with an explicit,
η-dependent fixed point θ̄ ≠ θ*; an exact bias formula; a Lyapunov mean-square bound (any β); a stationary small-gain
level that is exact per eigendirection when the H_k commute; a loss decomposition; and a clip-perturbation bound
that is conditional on the realised clip excess.

## 1. Verification

**(a) Conditional mean.** Correct.
- The factorisation E[χ_k w_k M_{k,a}] = π_k E[χ_k M] E[1/(π_k + π(R_{−k}))] holds because, under COVER, R_l = R_t for
  every block and R_{−k} is independent of (χ_k, a_k).
- Ā is symmetric, and κ_lo H_π ⪯ Ā ⪯ max(ω_k q_k) H_π follows from Lemma 1(ii).
- ν = (0.298, 0.256, 0.217, 0.136, 0.093) reproduces my exact w̄ (`algo_check.md`, `eff_weights.py`).

**(b) Exact bias.** Correct. It agrees with A2.M0 Prop 1 identically:
- A2 writes θ̄ − θ* = M̄⁻¹Σ_k[(W_k − π_k)Ḡ_k + π_k(Ḡ_k − H_k)](θ_k − θ*). Under COVER, W_kḠ_k = ν_k E[G_k | report]
  = π_kω_kM̄_k.
- Using Σπ_kH_k(θ_k − θ*) = 0, both reduce to M̄⁻¹Σ_kν_kḠ_k(θ_k − θ*).
- Numerically, θ̄ from A1's formula equals `m0_exact.exact` to 2e-16 on 3 non-commuting instances (`a1m0_noncomm.out`)
  and to 7 digits on 4 commuting ones (`a1m0_reconcile.out`).
- The drift bounds also agree. A1 gives D_k ⪯ δ_k I with δ_k = E[χ min{1, (a−1)ηΛ/2}]. A2 gives
  H − Ḡ ⪯ ½η(E a − 1)H². These are the same bound in two norms.

**(c) Lyapunov bound.** Correct. I re-derived Lemma 5 (Gramian identity 𝒯̄ᵀP𝒯̄ = r(P − 𝒥𝒥ᵀ), the AR(2) Yule–Walker
closed form for γ_r) and Lemma 6 (quadratic, cross and constant terms; the Young step). γ_1 reproduces the gain of
02_math/07 Prop 7.5. The prover reports the bound loose by about ×9.

**(d) Stationary level.** Correct, and sharp.
- **Commuting case (H_k = λ_kI).** The referee adversarial-curvature instance, exact M0 with drift, COVER, 4 settings
  (β ∈ {0, 0.5, 0.9}, η up to 5× the base value). A1's per-direction formula α²γ_1Eζ²/(1 − α²γ_1 Var A) equals A2's
  exact stationary variance to 7 significant digits in all 4 settings, e.g. 1.079478e-02 = 1.079478e-02 at λ₀ = 3.
  The claimed equality is therefore confirmed.
- **Non-commuting (instances.make 1001–1003, cross-block coupling, β ∈ {0, 0.5, 0.9}).** Z_1/(1 − N_1) exceeds the
  exact tr Cov by a factor of only 1.002–1.003. The bound holds and is essentially tight, because N_1 ≈ 0.005–0.011.

**(e) Loss decomposition.** Correct. **Lemma 8 (rate).** Correct, including the complex-root region.

**(f) Clip, β = 0.** Lemma 9(i)–(iv) are correct.
- The fact "clip void for |R| ≤ 2 at c = 2" matches `algo_check.md`.
- The cross term uses E[(I − α𝐀)ζ] = −αE[Eζ]. That is right because 𝐀_t and ζ_t are built from unclipped reports at
  the clipped iterate and are independent of F_t.
- The bound is conditional on B_T, which depends on the state. The prover says so (Remark 7, gap G2).

## 2. Agreement with A2.M0 where both apply
| object | A1.M0 | A2.M0 | agreement |
|---|---|---|---|
| mean fixed point θ̄ | Ā⁻¹b̄ (Lemma 2–3) | M̄⁻¹c̄ (Prop 1) | identical algebraically; numerically 2e-16 |
| bias split | participation Σ(ν−π)g* + drift Σπω D g* | (W−π)Ḡ + π(Ḡ−H) | same total; the splits differ in bookkeeping only |
| stationary variance | (d): exact if commuting, upper bound otherwise | exact (Thm 1) | commuting: 7 digits; non-commuting: bound 1.002–1.003× exact |
| M0-lin, common H | N_1 = 0 (E_t ≡ 0) ⇒ (d) exact; α²γ_1Eζ² · ½λ = κ(𝓡)Eζ² | Thm 2: κ tr(Σ_ε𝓡) | identical constants (κ = α(1+β)/(2(1−β)), 𝓡 = (2(1+β) − αH)⁻¹) |
| scope | COVER only, unclipped (a–e); clip conditional (f) | COVER + top-only, unclipped | A1 adds a finite-T Lyapunov bound and a clip bound; A2 adds top-only and exact non-commuting moments |

No disagreement, so no dispute file is needed. A1 and A2 are two proofs of the same mean and stationary objects, and
A1's (d) is the closed form of A2's solver in the commuting case.

**A2.M0 fixes R1.1–R1.7: confirmed applied** in `A2M0_statement.md`:
- R1.1: φ̄_k in the top-only T-rows.
- R1.2: unclipped scope in the header.
- R1.3: paired-difference disclaimer.
- R1.4: τ² status "M\* (start-point proxy)", 0.8×.
- R1.5: "(model M0-lin)" in the titles of Thm 2 and Cor 3.
- R1.6: per-group normalisation note, in `C2_statement.md` l.11.
- R1.7: R_HB unit caveat.

## 3. Defects (minor; none affects correctness)
1. **The B_fp bound in (b) is loose by 23–1800×** (`a1m0_bfp.out`). Bound / exact bias²: 109 (make 1001), 237
   (make 1002), 1837 (adversarial λ₀ = 3), 23 (λ₀ = 0.3). The loss comes from Cauchy–Schwarz plus Ā⁻¹ ⪯ H_π⁻¹/κ_lo,
   with κ_lo ≈ 0.39–0.47 set by the weakest client.
   - The exact formula is the usable object.
   - The statement should say that the closed bound is qualitative only.
   - It must not be used for any numeric claim (test N3).
2. **Wording in (b): "the first (participation) term does not depend on η, α, β, σ or T."** This is true of the
   bracket Σ(ν − π)g\*. It is false of its contribution to θ̄ − θ\*, because that contribution is multiplied by Ā⁻¹,
   which depends on η through M̄_k (local drift).
   - Suggested wording: "the bracket is independent of …; its image under Ā⁻¹ depends on η only through drift and
     reduces to H_π-type scaling as η → 0".
3. **Symbol clash.** S uses q_k for P(client k reports). BRIEF_COMMON, A2.M0 and the code use q_k for the crash
   probability. Rename, e.g. to r_k or P_k^rep, before the Scribe merges NOTATION.md.
4. **Part (c) is not usable at its stated sharpness.** The factor (1+1/δ)/(1−r) is about ×9 loose in the prover's own
   check. Any numeric use should go through (d) or A2's exact solver. Gap G3 says this; repeat it in S next to (c).
5. **Empirical status of A4 ("satisfied by construction").** This holds per arm. Add the A2.M0 R1.3 caveat: the code
   shares random numbers across arms, so nothing here covers paired differences.
6. **(f′) is a valid but loose bound.** The code's LM2 runs use clip with β > 0, so (f′) is the only clip statement
   that applies to them. Put that in the "does NOT claim" line.

## 4. Verdict
**SIGN-AFTER-FIXES (minor; wording only).**
- (a), (b) exact formula, (c), (d) and (e) are correct, and independently reproduced to machine or 7-digit precision
  against A2.M0's exact solver, including the claimed per-direction equality in the commuting case.
- (f) is correct as a conditional bound.
- Consumers should use the exact formulas and (d), not the closed B_fp bound or (c), for numbers.
