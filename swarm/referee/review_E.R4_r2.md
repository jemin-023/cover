# Referee re-sign check — E.R4 revision r1 (prover-2)

Files checked (read-only, as of 2026-11-17 05:18):
- `swarm/prover-2/E.R4_statement.md` (S), `E.R4_proof.md` (P), `E.R4_response_r1.md`
- `num/r4_exact.out`

## 1. Round-1 defects (verified in the files)
| # | defect | where closed | verified |
|---|---|---|---|
| 1 | R4.2 upper bound loose | S l.47–55, P "Proof of R4.2": exact S\*; my example reproduces 1.333 | ✓ (re-derived below) |
| 2 | "clipping cannot restore the availability weights" | withdrawn (S l.3–6, l.95–97); R4.5 now makes no claim about the clipped mean field | ✓ |
| 3 | "noisier reports are shrunk more" | Lemma R4.6 keeps only γ ≤ 1; monotonicity is now a conjecture (S l.84–87) | ✓ |
| 4 | first order fails at η·a = 8 | R4.5 replaced by the exact M0 fixed point via E.R3 R3.1, with per-direction weights ω_k(h) (S l.68–82, P R4.5) | ✓, with one missing hypothesis (fix 1) |
| 5 | state which sense of R4 holds | new section S l.9–23 | ✓ |

## 2. The new exact worst case S\* (R4.2) — re-derived, correct
**Step 1 (reduction).** ‖A − A'‖ ≤ w_k(φ + φ') + Ψ(μ) − Ψ(μ'). All summands of Ψ's difference are ≥ 0 because
min(n_j, ·) is nondecreasing. The bound is attained with the others aligned (u_j = e) and y = xe, y' = −x'e, since all
three terms then add along e. So S^up is the exact supremum over the client's two reports and the others' directions
(norms and weights fixed).

**Step 2 (φ̄).**
- Odd n, c ≥ 1: φ̄(μ) = μ on [M_lo, M_hi), and φ̄(M_hi) = cM_hi.
- Even n, c ≥ 2: interior x = 2μ − o_(q) (from med = (x + o_(q))/2), and min(2μ − o_(q), cμ) = 2μ − o_(q) because
  cμ ≥ 2μ. At μ = M_lo the value is o_(q−1) = 2M_lo − o_(q), so φ̄ is continuous there.

**Step 3.** The μ-maximum is at M_hi because both terms are nondecreasing. g = w_kφ̄ − Ψ is affine minus concave,
hence convex on [M_lo, M_hi), so its supremum is at an endpoint. The left limit at M_hi (w_kM_hi or w_ko_(q+1)) is
≤ w_kcM_hi because c ≥ 1, respectively o_(q+1) ≤ 2M_hi ≤ cM_hi. Hence
S\* = max(2w_kcM_hi, w_k(cM_hi + λ_lo) + Ψ(M_hi) − Ψ(M_lo)). ✓

**Numerics.** Prover's brute force (400 cases) agrees to 1.4e-15, and random directions never exceed S\*. My round-1
example: second term 0.9997 < 1.333 ✓.

**Reading.** S\* is a worst case over configurations of the *other* clients' directions, which client k does not
control. As an influence ceiling it is conservative, which is the right direction for R4.

## 3. R4.5 (exact M0 long-run weights)
- **The fixed point.** θ° = (Σρ_kP̄_kH_k)⁻¹Σρ_kP̄_kH_kθ_k is the same mean-field equation as A2.M0 Prop 1, which I
  have already verified. The factorisation E[w_k1_kP_k(a_k)] = ρ_kP̄_k holds because, given that k reports, a_k is
  independent of the other clients' report events.
- **The table.** p̄ for client 0 at ηh = 0.2 is 0.125 ≈ (1 − 0.8⁴⁰)/(40·0.2). ✓
- **Missing hypothesis.** The per-eigendirection decoupling for **top-only** needs the eigendirections of the common H
  to lie inside one group, i.e. no cross-block curvature (H block-diagonal). Under top-only the weights differ between
  groups (Q_k ≠ scalar·I), so an eigendirection that mixes top and lower coordinates does not decouple, and the
  weak-client factor uses masked dynamics. The proof says "their top-block factor uses H_tt" but the statement's
  assumption line (S l.29–30) says only "common H". COVER's rows are fine, because all groups share ρ there.

## 4. Fixes (small; no re-review needed)
1. S l.29–30 and the top-only columns of the R4.5 table (S l.73–78): add "H block-diagonal (no cross-block curvature)
   for the top-only per-direction weights".
2. S l.15–16: "a weak client's 1–2-step report (≈ 15× its own work)": the factor is τ_eff/a = 15.2 for a = 1 and 7.6
   for a = 2.
3. S l.17–21: the "(b) fails" conclusion is regime-dependent in the exact M0 form.
   - At small ηh the always-on client 0 is over-weighted (1.49×).
   - At ηh ≳ 0.05 the step channel reverses and the weak clients are over-weighted (client 3 at 1.41× at ηh = 0.2).
   - Say "(b) fails: long-run weights are set by availability and step saturation, not by π. *Which* client is
     over-weighted depends on ηh, which is unmeasured on GPT-2."

## 5. Verdict
**SIGN-AFTER-FIXES (fixes 1–3 are one hypothesis line and two wording changes; no re-review needed).**
R4.1, R4.3, R4.4, Lemma R4.6 (γ ≤ 1) and the new exact S\* are correct. R4.5 is correct for COVER, and correct for
top-only once block-diagonal H is assumed.
