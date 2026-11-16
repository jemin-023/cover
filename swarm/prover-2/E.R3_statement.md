# Claim E.R3 — sensitivity of the fixed point to permanently dropping a client (M0, partial participation) — statement

Owner: prover-2. Status: **DRAFT-PROOF** for R3.1–R3.3 (unclipped COVER, exact in M0); **DRAFT-PROOF conditional on
assumption B1 (strong monotonicity, unverified)** for R3.4 (clipped). Proof: `E.R3_proof.md`. Numerics:
`num/r3_check.{py,out}` (seed 1013).

## Symbol table
| symbol | meaning |
|---|---|
| F_k(θ) = ½(θ − θ_k)ᵀH_k(θ − θ_k) | M0 client objective (H_k ≻ 0 symmetric), ∇F_k(θ) = H_k(θ − θ_k) |
| R | reporter set of a round (COVER: the same for every block); I_k = 1{k ∈ R} |
| w_k = π_k / Σ_{j∈R}π_j | FedNova-uniform weight; ρ_k = E[w_k I_k] (participation share), ρ'_j its value after k is removed |
| a_k, P_k(a) | steps run; P_k(a) = (1/a)Σ_{s<a}(I − ηH_k)^s, so E[y_k | θ, a] = P_k(a)∇F_k(θ) in M0 |
| P̄_k = E[P_k(a_k) \| k ∈ R] | expected local-drift matrix (commutes with H_k) |
| G = Σ_j ρ_jP̄_jH_j, G' = Σ_{j≠k}ρ'_jP̄_jH_j | mean-field "curvature" before / after the drop (symmetric PSD) |
| θ°, θ°' | fixed points of the mean field before / after k drops permanently |
| c, μ, μ' | clip level; median report norm with / without k (clipped version) |

## Assumptions (unclipped, R3.1–R3.3)
- B0. M0 (quadratic F_k, H_k ≻ 0, known to nobody — not needed), constant local step η with η λ_max(H_k) ≤ 1, constant
  server parameters (η_s, β, τ_eff), unclipped COVER (every reporter reports every block).
- B2. Per round, presence/crash/step counts are independent across clients, i.i.d. over rounds, independent of the
  SGD noise; SGD noise has conditional mean 0. (True in `run`; the law is **arm-dependent**, addendum item 4 — use
  the COVER law for COVER.)
- B3. P(R = ∅) = 0 (client 0 always reports on GPT-2; otherwise see the proof remark: the no-reporter round has no
  momentum step, addendum item 2, which changes the mean recursion but not the fixed point).
- B4. G ≻ 0 and G' ≻ 0; the mean heavy-ball recursion is stable (spectral radius < 1).

## Statements
**R3.1 (mean field and fixed point).** Under B0–B4, E[θ_t] obeys the linear heavy-ball recursion with direction
−ητ_eff Σ_j ρ_jP̄_j∇F_j(E θ_t); its unique fixed point is θ° = G^{-1}Σ_jρ_jP̄_jH_jθ_j, independent of (η_s, β, τ_eff), and
E[θ_t] → θ°. In general θ° ≠ θ*_π (participation bias: ρ ≠ π, and P̄_j ≠ P̄_i).

**R3.2 (exact sensitivity).** If client k is removed permanently (k ∉ R from then on),
```
θ°' − θ°  =  G'^{-1} [ ρ_k P̄_k ∇F_k(θ°)  −  Σ_{j≠k} (ρ'_j − ρ_j) P̄_j ∇F_j(θ°) ],
```
with ρ'_j ≥ ρ_j for every j ≠ k and Σ_{j≠k}(ρ'_j − ρ_j) = ρ_k − [P(R ≠ ∅) − P(R∖{k} ≠ ∅)] ≤ ρ_k (= ρ_k on GPT-2).
Full participation, ρ = π: θ°' − θ° = (G − G_k)^{-1}π_kP̄_k∇F_k(θ°), G_k = π_kP̄_kH_k.

**R3.3 (bound, and the R2/R3 trade-off).**
```
‖θ°' − θ°‖  ≤  ρ_k ( ‖P̄_k∇F_k(θ°)‖ + max_{j≠k} ‖P̄_j∇F_j(θ°)‖ ) / λ_min(G')
```
— proportional to the client's participation share times the gradient dissimilarity at the fixed point, over the
mean-field curvature. Under full participation also ‖θ°' − θ°‖ ≥ π_k‖P̄_k∇F_k(θ°)‖/λ_max(G − G_k): a client that pulls the
fixed point (∇F_k(θ°) ≠ 0, i.e. it is not already fitted by the others) necessarily moves it when it leaves. Small
R3-sensitivity of the weak clients on GPT-2 (ρ_3 = 0.136, ρ_4 = 0.093 under COVER, vs π = 0.2) is partly the
availability under-weighting of E.R4 Prop R4.5, not robustness.

**R3.4 (clipped COVER, conditional).** Let D(θ) := E[A_R(θ)] be the expected clipped aggregate at θ (reports from θ,
clip at c × median as coded) and D' the same with k removed. Assume B1: D' is μ-strongly monotone
(⟨D'(θ) − D'(θ'), θ − θ'⟩ ≥ μ‖θ − θ'‖²) and D(θ°) = 0, D'(θ°') = 0. Then
```
‖θ°' − θ°‖ ≤ (1/μ) E‖A_R(θ°) − A_{R∖k}(θ°)‖,
‖A_R − A_{R∖k}‖ ≤ w_k ( min(n_k, cμ_R) + c μ_{R∖k} ) + (1 − w_k) c |μ_R − μ_{R∖k}|        (every realisation, |R| ≥ 2)
```
(μ_R = median report norm over R). With n ≤ 2 reporters the clip does not bind (E.R4 R4.1) and the unclipped term
w_k n_k appears instead.

## What this does NOT claim
No statement about the transient after the drop, about the stochastic fluctuation around θ° (only the mean), about
θ°' being close to θ*_π (it is not: participation bias, 0.578 in the simulated instance), or about fitting the
departed client's data (that is E.IMP). B1 for the clipped mean field is assumed, not proved; without clipping D'(θ) = G'(θ − θ°') and B1 holds
with μ = λ_min(G') (R3.4 then reproduces a weaker form of R3.3), but clipping makes D non-affine and possibly
non-monotone.

## Empirical status
| item | status |
|---|---|
| B0 quadratic, constant η | violated on GPT-2 (non-quadratic; η_t decays, addendum item 6) — M0 is a model |
| B2 independence | true by construction in `run` (arm-dependent law: COVER (1, .898, .792, .534, .381)) |
| B3 | true on GPT-2 (client 0, p = 1, no crash) |
| B1 (clipped) | unmeasured |
| numerics | identity exact to 1e-14 over 300 random instances; bound ratio ≤ 0.78; simulated long-run average within 0.015/0.022 of θ°/θ°' (`num/r3_check.out`) |
