# Claim A2.M0 — exact moment recursion of COVER and top-only FedNova in model M0 (prover-3)

Status: **DRAFT-PROOF** (Thm 1, Prop 1, Lemma S, Thm 2, Cor 3: complete proofs in `A2M0_proof.md`; numerically
confirmed in `A2M0_check_output.txt` and `C1_check_output.txt`). Open gaps are listed at the end.
Referee round 1 (`swarm/referee/review_A2.M0.md`): SIGN-AFTER-FIXES; fixes 1–7 applied below (marked [R1.n]).

**Scope [R1.2]: this is the UNCLIPPED algorithm** (LM1-type COVER, and the small-net algorithm up to its ρ = 1/2,
deterministic a = max(1, s//2)). The LM2 comparisons M1–M5 are COVER-clip vs FedNova-clip; the clip is outside the
recursion (`CLIP_note.md`), so neither A2.M0 nor any C.1–C.3 number derived from it describes LM2 directly.

## Symbols
| symbol | meaning |
|---|---|
| K, k | clients; π_k objective weights (Σπ_k = 1) |
| groups g | partition of the d coordinates into blocks that always share a reporter set: g = T (top blocks a weak client reaches, GPT-2: layers 10–11), g = B (lower blocks). P_g = coordinate projector |
| H_k, θ_k | client curvature (symmetric PSD, any cross-block part H_k,TB) and client optimum; F_k(θ) = ½(θ−θ_k)ᵀH_k(θ−θ_k) |
| H_π, θ*, F* | Σπ_kH_k (assumed PD), H_π^{-1}Σπ_kH_kθ_k, F_π(θ*) |
| Σ_k | per-step stochastic-gradient noise covariance (σ²-scaled; isotropic case Σ_k = σ²I or Σ_g σ²_g P_g) |
| p_k, q_k | availability, crash probability; s_k step budget; ρ weak step ratio (code: 0.703546) |
| a_k, n_{g,k} | steps executed (after rounding and crash); steps that trained group g (= a_k for every trained g in COVER/top-only) |
| η, η_s, β | local rate, server step, momentum; τ_eff = Σπ_k s_k (= 15.2), α = η_s η τ_eff |
| R_g, w^g_k | clients reporting group g this round; w^g_k = π_k/Σ_{j∈R_g}π_j on R_g, 0 elsewhere |
| z_t | (θ_t, m_t, 1) ∈ R^{2d+1} (homogeneous state) |
| G_k, n_k | report matrix and report noise: y_k = G_k(θ_t − θ_k) + n_k |
| φ_a(X) | (1/a)Σ_{i<a}(I − X)^i (so (I − (I−X)^a) = a φ_a(X) X) |
| ν^g, C^g, V^g | E w^g; Cov(w^g); E Σ_k (w^g_k)²/n_{g,k} (participation moments, exact finite sums) |
| κ, 𝓡 | α(1+β)/(2(1−β)); (2(1+β)I − αH)^{-1} |
| R_HB | (1−β)(2(1+β) − αh)/(αh(1+β)) (Prop 7.5's averaging horizon) |

## Model M0 and assumptions
- **A1** F_k quadratic as above, H_k symmetric PSD, H_π positive definite.
- **A2** A local step of client k on mask S (a union of groups) is θ ← θ − η P_S(H_k(θ − θ_k) + ξ), with ξ mean 0,
  covariance Σ_k, independent across steps, clients and rounds and of all participation draws. **No Gaussianity.**
- **A3** Participation draws exactly as coded (`swarm/ALGO_AS_CODED.md` + addendum): presence Bern(p_k), stochastic
  rounding a = ⌊ρs_k + u⌋ for a weak client under COVER, crash Bern(q_k) with a ← ⌊f a⌋, skip if a = 0; independent
  across clients and rounds. A block with no reporter is left untouched (θ_g and m_g unchanged).
- **A4** Constant local rate η for the stationary statements (decaying η_t only in Cor 4).
- **A5** Mean-square stability: ϱ₂ := spectral radius of E[𝒜⊗𝒜] < 1 (𝒜 = the (θ, m) block of the round map;
  computed exactly by `m0_exact.exact`, field `rho_meansq`).
- **A6** P(R_g ≠ ∅) > 0 for every g.
- **A7** (Thm 2 only) Model **M0-lin**: the report is the start-point gradient averaged over the steps run,
  y_k = Σ_{g reported} P_g H_k(θ_t − θ_k) + n_k (the first-order term in η·n·‖H‖ of the M0 report; exact in M0 when every a_k = 1).
- **A8** (Thm 2 only) common curvature H_k = H (PD; cross-block coupling allowed).
- **A9** (Thm 2 only) P(R_g = ∅) = 0 for every g (GPT-2: client 0 has p = 1, q = 0, s = 40, so it reports every block every round).
- **A10** (Cor 3 only) random effects on gradient offsets: γ_k := H(θ_k − θ*) = ζ_k − Σ_jπ_jζ_j, ζ_k iid mean 0,
  Cov ζ_k = Σ_g τ²_g P_g; noise Σ_k = Σ_g σ²_g P_g.

## Statements
**Theorem 1 (exact affine round map and moment recursion).** Under A1–A3 there are iid random pairs (𝒜̃_t, 𝒩_t),
independent of z_t, with E[𝒩_t | 𝒜̃_t] = 0, such that z_{t+1} = 𝒜̃_t z_t + 𝒩_t, where, for a round with
reporter pattern R and step counts a,
  M̃ = Σ_k Q_k [G_k, −G_kθ_k], Q_k = Σ_g w^g_k P_g, E_R = Σ_{g: R_g≠∅} P_g,
  𝒜̃ = [[I, η_sβE_R, 0],[0, I−(1−β)E_R, 0],[0,0,1]] − J M̃ P̃, J = [αI; ητ_eff I; 0], P̃(θ, m, 1) = (θ, 1),
  𝒩 = −J Σ_k Q_k n_k,
  G_k = D_k(I − Φ_k)/η with Φ_k = Π_steps (I − ηP_{S}H_k), D_k = Σ_{g reported} P_g/n_{g,k};
  for one-phase clients G_k = φ_{a_k}(ηH_{k,SS}) P_S H_k (S = trained coordinates), Cov(n_k | a) =
  D_k [Σ_j Ψ_j P_SΣ_kP_S Ψ_jᵀ] D_k with Ψ_j the product of the step matrices after step j.
Hence, exactly, for all t: vec S̃_{t+1} = E[𝒜̃⊗𝒜̃] vec S̃_t + vec E[𝒩𝒩ᵀ], S̃_t = E z_t z_tᵀ, where E[𝒜̃⊗𝒜̃] and
E[𝒩𝒩ᵀ] are finite sums over client report types (formula (1.5) of the proof). Under A5, from any z_0 with finite
second moment, E θ_t → θ̄, E m_t → m̄, Cov θ_t → Σ_θ (unique solution of the stationary linear system) and
  **lim_t E F_π(θ_t) − F* = ½(θ̄ − θ*)ᵀH_π(θ̄ − θ*) + ½ tr(H_π Σ_θ)   (bias² + variance).**

**Proposition 1 (mean fixed point and its bias).** Under A1–A6: m̄ = 0 and
  θ̄ = M̄^{-1} c̄, M̄ = Σ_k W_k Ḡ_k, c̄ = Σ_k W_k Ḡ_k θ_k, W_k = Σ_g ω^g_k P_g, ω^g_k = E w^g_k, Ḡ_k = E[G_k | k reports, type],
(type-mixtures summed when a client has several report types) independent of (η_s, β) and of τ_eff. θ̄ = θ* fails in
general; exactly
  θ̄ − θ* = M̄^{-1} Σ_k [ (W_k − π_k I) Ḡ_k  (participation/renormalisation)  +  π_k(Ḡ_k − H_k)  (local drift + coverage) ] (θ_k − θ*),
with, for a full-depth client and η‖H_k‖ ≤ 1, 0 ⪯ H_k − Ḡ_k ⪯ ½η(E[a_k | report] − 1) H_k² (commuting, PSD order).
**Top-only (coverage bias, cross-block curvature explicit).** In top-only FedNova a weak client's report has zero
B-rows and T-rows φ̄_k[H_{k,TT}, H_{k,TB}], φ̄_k = E[φ_a(ηH_{k,TT}) | report] over the crash-truncated step law [R1.1]; so the B-rows of M̄θ̄ = c̄ only contain strong clients:
  Σ_{k∈T-reporters} ω^T_k φ̄_k [H_{k,TT}(θ̄_T − θ_{k,T}) + H_{k,TB}(θ̄_B − θ_{k,B})] = 0,
  Σ_{k strong} ω^B_k [Ḡ_k(θ̄ − θ_k)]_B = 0.
For common H (A7, A8, A9): θ̄_top − θ* = H^{-1}(P_T H Θ̃ ν^T + P_B H Θ̃ ν^B), Θ̃ = [θ_k − θ*]_k, versus
θ̄_COVER − θ* = Θ̃ ν. Weak clients' lower offsets enter θ̄_top only through the T-rows, i.e. through H_{TB}.
**Narrowing of the brief's phrase** "the lower blocks converge to the strong-clients-only optimum": true only for
H_{k,TB} = 0 (or when θ̄_T happens to equal the strong-only optimum's top block). In general θ̄_B is the strong-only
lower-block best response to θ̄_T, which is set by all clients; counterexample: any instance with H_TB ≠ 0 and weak
top offsets ≠ strong ones (e.g. `instances.make(1001)`, where θ̄_top differs from the strong-only minimiser).

**Lemma S.** ϱ₂ < 1 implies spectral radius of E[𝒜] < 1 (so A5 implies mean stability).

**Theorem 2 (closed form; model M0-lin) [R1.5].** Under A1–A4, A7–A9: M̃ = [H, −Σ_kQ_kHθ_k] (deterministic first block), the
mean-square stability condition A5 is equivalent to |β| < 1 and 0 < αλ_i(H) < 2(1+β) for all i, and
  **lim E F_π − F* = ½ bᵀHb + κ tr(Σ_ε 𝓡)**,
  b = H^{-1} Σ_g P_g Γ ν^g, Γ = HΘ̃ (gradient offsets at θ*),
  Σ_ε = Σ_{g,h} P_g Γ Cov(w^g, w^h) Γᵀ P_h + E[Σ_k Q_k Cov(n_k|a) Q_k],  κ = α(1+β)/(2(1−β)), 𝓡 = (2(1+β)I − αH)^{-1}.
The three terms are: coverage/participation bias, participation noise (∝ heterogeneity), gradient noise.

**Corollary 3 (random effects; model M0-lin) [R1.5].** Under additionally A10:
  E_ζ lim E F_π − F* = Σ_g τ²_g [½‖ν^g − π‖² tr(P_gH^{-1}) + κ tr(C^g) tr(P_g𝓡)] + κ Σ_g σ²_g V^g tr(P_g𝓡).
For H = hI (d_g coordinates in group g):
  **E_ζ lim E F_π − F* = (1/(2h R_HB)) Σ_g d_g [ τ²_g ( R_HB ‖ν^g − π‖² + tr C^g ) + σ²_g V^g ].**

**Corollary 4 (finite T, decaying η_t).** With η_t in round t, S̃_T = Π_t E[𝒜̃_t⊗𝒜̃_t] S̃_0 + Σ (…) exactly (same
operators at η_t); `m0_exact.transient` evaluates E F_π(θ_t) exactly for every t ≤ T.

## Numerical status (prover's own checks; the Falsifier must redo independently)
- Thm 1/Prop 1: 10 exact-vs-literal-MC comparisons (4 regimes incl. an empty-block/heavy-crash/β = 0.9 corner and a
  near-unstable step, Gaussian and non-Gaussian noise, anisotropic Σ_k, heterogeneous H_k with cross-block terms,
  arms COVER, top-only, mix, time-sharing): all |z| < 1.9, χ²/df = 1.08 (`A2M0_check_output.txt`); |θ̄ − θ̄_formula| ≤ 1.3e-15.
- Thm 2: closed form = exact solver in M0-lin to ≤ 5e-15 relative (9 cases). Drift (exact M0 vs M0-lin) changes the
  stationary error by −42 % … +7 % at η λ s_0 ≈ 1–1.6: Thm 2 is a first-order model, not M0.
- Cor 3: RE formula vs 4000 random draws: z = −0.70, −0.35.

## What this does NOT claim
[R1.3] Theorem 1 gives per-arm moments only. The code's arms share random numbers (presence, crash, rounding,
minibatch indices), so no statement here covers the variance of a PAIRED difference between arms or win counts.
[R1.5] M0-lin (A7) is a model, not an approximation with a proven error bound: its noise model σ²/n ignores drift
propagation, and exact-M0 vs M0-lin differs by −42 % … +7 % in the checks (open gap 2).
[R1.7] R_HB needs a single curvature scale h; for GPT-2 h and the effective dimension are unidentified (open gap 3),
and every downstream numeric prediction inherits this.
Nothing about GPT-2 or any non-quadratic loss; nothing about T = 40 except through Cor 4 in M0; Thm 2 ignores local
drift (A7) and needs a common H (A8); clipping is not in the recursion (see `CLIP_note.md`); held-out vs training loss is not addressed.

## Empirical status of assumptions on GPT-2 (X/H/S1)
A1 violated (non-quadratic CE; at best a local model) · A2 additive noise independent of θ: unmeasured · A3 measured
(code-exact, referee `swarm/referee/algo_check.md`) · A4 violated (η_t decays; Cor 4 handles it in M0) · A5 unmeasured
· A6/A9 hold by construction (client 0 always reports) · A7 unmeasured (drift size unknown) · A8 unmeasured, almost
surely violated · A10 assumed; its inputs are **M\* (start-point proxy)**, not measured [R1.4]: `tau_start.jsonl` τ²_g is a 5-client
finite-population dispersion (= 0.8× the RE τ² of A10), at the start point only, in the `sketch="all"` adapter basis,
seeds 60–69 and 100–101; σ²_g is per coordinate per minibatch of 8 sequences, pooled over clients. Under A8 the
start-point dispersion equals the dispersion at θ*; without A8 it does not (`swarm/referee/review_C.3.md` §3).

## Open gaps
1. Thm 2 needs A7–A8; with drift or heterogeneous H the closed form is replaced by the exact finite-sum solver (Thm 1), which is exact but not "closed".
2. No bound yet on |exact M0 − M0-lin| in terms of η s‖H‖ beyond Prop 1's mean-drift bound (variance part open).
3. The mapping of M0 constants (h, effective dimension) to GPT-2 is not identified; C.1 uses only ratios.
