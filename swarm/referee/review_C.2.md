# Referee review — C.2 (prover-3): optimal equal-compute split ρ\* — round 1

**Version reviewed:**
- `swarm/prover-3/C2_statement.md`, mtime 2026-11-17 05:23. The A2.M0 R1.6 note is applied.
- `C2_proof.md`, mtime 2026-11-17 04:43.
- `C2_check_output.txt`.

Referee script: `swarm/referee/scripts/c2_drift.py` → `c2_drift.out`.

## 0. Claim in one line
In M0-lin-RE with common isotropic H:
- under the relaxation C2-R (no rounding, no weak crash, every weak client covers), the stationary excess of mix(ρ) is
  const + K·Ω[S2_low/ρ + S2_top/(1 − κ_cρ)];
- this is strictly convex, with ρ_u = 1/(κ_c + √(κ_c S2_top/S2_low));
- COVER is optimal on [ρ_lo, c] iff S2_top/S2_low ≤ c/(1−c);
- on the code-exact law the curve is a hump, and the optimum is an endpoint (bang-bang), as decided by C.1.

## 1. Verification
**Normalisation and variance.** The top normalisation n_F + n_T = s(1 + ρ − ρ/c) = s(1 − κ_cρ) is correct. Under C2-R:
- participation is ρ-independent;
- the M0-lin report matrix is H for any step count, so the bias terms are ρ-independent;
- the noise is σ²/n.

So 𝓔(ρ) has the stated form.

**Calculus.** f' = 0 ⇔ 1/ρ − κ = √(κB/A) gives ρ_u. Then ρ_u ≥ c ⇔ √(κB/A) ≤ 1/c − κ = 1 ⇔ B/A ≤ c/(1−c) = 2.373. The
numbers are reproduced: B/A = 0.016 gives ρ_u = 1.986.

**Endpoints.** mix(c) ≡ COVER and mix(0) ≡ top-only. This is checked in the prover's output (|V diff| ≤ 1.7e-6).

**The theorem is correct as stated.** Its content is narrow:
- Inside the covering range, splitting compute toward top-only steps only buys top-block noise reduction.
- Top-block noise is about 1.6 % of lower-block noise on GPT-2, so the split never pays.
- The top-only endpoint lies outside C2-R and is compared through C.1.

## 2. Does it survive local drift? (`c2_drift.out`)
**Setup.** Stationary, RE-averaged exactly by polarisation, h = 0.6, (η_s, β) = (0.3, 0.5), η ∈ {0.02, 0.1}
(ηh·s₀ = 0.48 and 2.4). The prover's own `mix` arm is evaluated with `lin = False`, on the ρ grid {0.1, …, 0.6, c}.

**Endpoint ordering: unchanged under drift.**
- X and H: COVER beats top-only.
- S1: top-only beats COVER. Drift makes COVER's S1 loss larger: 2.29× vs 1.74× at η = 0.1.

**Hump: present under drift** (S1 maximum near ρ ≈ 0.3; H at η = 0.1 non-monotone near 0.2).

**One exception to "no interior minimum".** In X at η = 0.02 there is an interior minimum at ρ = 0.5:
- M0-lin: 0.245 vs COVER 0.252;
- exact M0: 0.192 vs 0.198.

Details:
- The gain is about 3 % and exact (no Monte Carlo error).
- It sits at R_HB ≈ 18, outside the prover's tested range 0.5–3.
- It comes from rounding: at ρ = 0.5, client 3 runs exactly 2 full-depth steps and client 4 exactly 1.

The statement's prediction "no interior minimum" must be restricted to R_HB ≤ 3, or weakened to "no interior minimum
worth more than a few %".

## 3. Defects (minor)
1. **Scope of the "no interior minimum" prediction.** Restrict it to the tested R_HB range, or give the X counterexample
   above (R_HB ≈ 18, ρ = 0.5, −3 %).
2. **"Heterogeneity τ² does not enter"** is a property of M0-lin (report matrix = H for every step count). In exact M0,
   G_k depends on n through drift, so the bias terms become ρ-dependent. Label Thm C2 "(model M0-lin)" as A2.M0 R1.5
   requires.
3. **C2-R assumes q_w = 0, but the code has q_w = 0.3.** This is stated, and the exact curves cover it. Repeat it in
   the headline, because the theorem's clean bang-bang form needs it.
4. **Relevance after C.4.** C.2 says a *memoryless* per-round split cannot beat both endpoints. The time-sharing curve
   ts(λ) is nearly linear. That is the right negative result to cite for C.4/C.5: any gain from probing must come from
   memory, i.e. information carried across rounds, not from the split itself. Add one sentence saying so.

## 4. Verdict
**SIGN-AFTER-FIXES (minor).** Thm C2 is correct in its model. The qualitative bang-bang conclusion and the endpoint
ordering survive local drift. The one interior-minimum exception (X, large R_HB, 3 %) narrows the prediction but does
not overturn it.
