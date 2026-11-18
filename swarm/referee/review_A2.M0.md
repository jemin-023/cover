# Referee review — A2.M0, exact moment recursion in M0 (prover-3) — round 1

Files reviewed (read-only, as of 2026-11-17 04:48):
- `swarm/prover-3/A2M0_statement.md` (S), `A2M0_proof.md` (P)
- `m0_exact.py` (`step_sequences`, `report_matrices`, `weights`), `A2M0_check_output.txt`
- Checked against `code/lm/fedlora.py::run/alloc/local`, `swarm/ALGO_AS_CODED.md` (incl. the 04:35 addendum) and
  `swarm/disputes/ALGO_AS_CODED_falsifier.md`.

Prover-1's A1.M0 was not read, per the Conductor's instruction.

Independent check: `swarm/referee/scripts/a2m0_crosscheck.py` compares prover-3's exact stationary solver with the
referee's own simulator `m0_cover.py`. That simulator was written before I saw prover-3's code, directly from
fedlora semantics. Results (COVER, constant η, 40 chains × 2000 rounds after 1000 burn-in, seeds 5000–5039):

| instance | exact excess (A2.M0) | referee MC | z |
|---|---|---|---|
| `make(1001, eta=.02)`, plain step | 0.038804 | 0.03907 ± 0.00035 | +0.77 |
| `make(1003, eta=.015, η_s=.3, β=.5)` | 0.008499 | 0.00840 ± 0.00009 | −1.1 |

## 1. Affine-map construction vs the code (all confirmed)

| item | code | A2.M0 | status |
|---|---|---|---|
| presence Bern(p_k), crash Bern(q_k), a ← ⌊f a⌋ with f ~ U(0,1), so j ∈ {0..a−1} w.p. 1/a; skip if 0 | `run` l.299–307 | `step_sequences` l.86–96; P Lemma 1.3 | ✓ |
| stochastic rounding ⌊ρs + u⌋, ρ = 0.703546 | `alloc` l.276 | `_floor_law` | ✓ |
| top-only weak: s_k steps on the top groups, crash applies | `alloc` l.272–273 | `plans` for arm 'top' | ✓ |
| report −(θ_end − θ_t)/(η · steps after crash) per trained group | `local` l.217–218 | Lemma 1.1, D_k = Σ P_g/n_{g,k} | ✓ (COVER/top: n_g = a for every trained group) |
| renormalised π-weights per group over reporters | l.320 | `weights()` | ✓ |
| empty group: neither m nor θ moves (addendum item 2) | `if not ks: continue` | E_R in Lemma 1.3: m_{t+1} = (I−(1−β)E_R)m + Δ, θ_{t+1} = θ + η_sβE_R m + η_sΔ | ✓ (I re-derived both identities) |
| plain step (1,0) uses θ += Δ | l.326–327 | same map with β = 0, η_s = 1 | ✓ |
| τ_eff from full budgets; α = η_s η τ_eff | l.289 | `Inst.tau`, `alpha` | ✓ |

## 2. Proof check
- **Lemma 1.1/1.2.** The path is affine. The one-phase form G = φ_a(ηH_SS)P_SH_k is correct, and so is the drift bound
  λ(1 − φ_a(ηλ)) ∈ [0, ηλ²(a−1)/2] for ηλ ≤ 1.
- **Lemma 1.4 and (1.5).** Weights depend on R only (no clip). Given R, clients' step counts are independent. So the
  factorisation over k ≠ j is valid, and E[𝒩 | 𝒜̃, z] = 0.
- **Thm 1(c).** The block-triangular ordering (xx, x1, 1x, 11) has diagonal blocks E[𝒜⊗𝒜], E𝒜, E𝒜 and 1, so the
  stationary system is uniquely solvable with S̃_ll = 1. Existence and convergence need A5 (ϱ₂ < 1); Lemma S then
  gives ρ(E𝒜) < 1. Lemma S's proof is correct: monotonicity of 𝒯, then 𝒯ⁿ(vv\*) ⪰ |λ|^{2n}vv\*.
- **Thm 1(d).** The bias² + variance decomposition is exact for quadratic F_π.
- **Prop 1.**
  - m̄ = 0 needs Ē ≻ 0 (A6), and that derivation is right.
  - M̄ is invertible: a null vector v would make (v, 0) a fixed vector of Ā.
  - The bias identity splits into participation and drift terms.
- **Thm 2.** Under A7–A9 the map is deterministic plus additive iid innovations. The AR(2) stability region is proved
  inline. The Yule–Walker γ₀ and λγ₀ = α(1+β)Var/((1−β)(2(1+β)−αλ)) check out, and so does κ tr(Σ_ε𝓡).
- **Cor 3.** Γ = Z(I − π1ᵀ) is correct. So are E[P_gZXZᵀP_g] = τ²_g tr(X)P_g, tr(ΠCΠᵀ) = tr C (from C1 = 0), the
  vanishing cross-group terms, and the H = hI reduction κ/(2(1+β)−αh) = 1/(2hR_HB).
- **Stationarity/existence.** A5 is the exact condition, but it is evaluated numerically except under A7–A9, where it
  is the closed form 0 < αλ < 2(1+β). Cor 4 handles the T = 40 decaying-η transient exactly in M0. That is the correct
  answer to "is stationarity the relevant regime?": the stationary formulas (Thm 2, Cor 3, and everything C.1–C.3 use)
  are not; Cor 4 is.

No counterexample found; the numerics agree (prover's 10 cases, χ²/df 1.08, plus my two independent ones).

## 3. Defects (all minor or scope)
1. **S l.65.** "T-rows φ_s(ηH_{k,TT})…" should be φ̄_k, the average of φ_a over the crash-truncated step law. P l.80
   and the displayed equation (S l.66) already use φ̄_k.
2. **Clipping is outside the recursion (S l.102). Put it in the headline.** The LM2 comparisons M1–M5 are COVER-clip
   vs FedNova-clip. A2.M0 (and every C.1–C.3 number derived from it) describes LM1-type *unclipped* COVER and the small
   net, not LM2.
3. **Paired comparisons.** Thm 1 gives per-arm moments. The arms share random numbers in the code (common
   presence/crash/rounding draws and common minibatch indices). Any claim about the *variance of the paired
   difference* between arms, or about win counts, is not covered. Say so in "What this does NOT claim".
4. **S l.108 empirical status of A10.**
   - The measured τ²_g (`tau_start.jsonl`) is a 5-client finite-population dispersion: 0.8× the random-effects τ² of
     A10.
   - It is start-point only, measured in the `sketch="all"` adapter basis, on seeds 60–69 and 100–101.
   - σ²_g is per coordinate per minibatch of 8 sequences, pooled over clients.
   - Write "M\* (start-point proxy)", not "measured". Under A8 the start-point gradient dispersion equals the
     dispersion at θ\*. Without A8 it does not (see `review_C.3.md` §3, where this gap breaks the C.3 method).
5. **A7 (M0-lin) is a model, not an approximation with a bound.** Its noise model σ²/n ignores drift propagation of
   the noise, and the drift effect is −42 % to +7 % in the prover's own checks. Open gap 2 says this; Thm 2 and Cor 3
   should carry "(model M0-lin)" in their titles.
6. **Extension arm 'mix'.** `report_matrices` divides each group by its own n_g. The code's `Fed.local` divides every
   block by the *total* step count. The mix arm is not in `fedlora.py`, so this is a design choice. It must be fixed in
   the C.2 statement if mix is ever implemented.
7. **Unit of R_HB.** Cor 3 with H = hI needs one scalar h. For the GPT-2 mapping, h and the effective dimension are
   unidentified (open gap 3). Every downstream numeric prediction inherits this.

## 4. Verdict
**SIGN-AFTER-FIXES (minor).** The exact recursion, the code mapping (empty-block rule, crash truncation, stochastic
rounding, τ_eff from full budgets), the existence/stationarity condition and the bias²+variance decomposition are
correct and independently reproduced. Fixes 1–7 are wording and scope. The substantive caveat for consumers is that
the stationary closed forms (Thm 2, Cor 3) are M0-lin with common isotropic curvature and constant η: they are not the
T = 40 regime and not the clipped LM2 algorithm.
