# Claim E.R3 — fixed-point sensitivity to a permanent drop (mean field; M0, partial participation) — statement (revision r1)

Scope in one line: this bounds how far the **mean-field fixed point** moves when a client leaves for good. It does not
bound the post-drop transient or the round-to-round fluctuation ("jitter"), so it covers `00_problem` R3 ("the
aggregate changes little when a device disappears") only at the level of the fixed point. Mid-round crashes are
inside the participation law (through ρ, P̄). Referee response: `E.R3_response_r1.md`.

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
- B3. P(R = ∅) = 0 before the drop (client 0 always reports on GPT-2). After the drop the remaining reporter set may
  be empty with positive probability. On GPT-2 this happens only if k = 0, with P(R∖{0} = ∅) = 0.0061 under COVER. An
  empty round applies no step and leaves the momentum buffer unchanged (addendum item 2). The mean recursion stays
  linear and its fixed point is still θ°', defined by G'(θ − θ°') = 0, where ρ' now sums to P(R∖k ≠ ∅) < 1
  (proof of R3.1, remark). R3.2–R3.3 therefore hold for every k, including k = 0; stability of this recursion is part
  of B4.
- B4. G ≻ 0 and G' ≻ 0; the mean heavy-ball recursion is stable (spectral radius < 1).

## Statements
**R3.1 (mean field and fixed point).** Under B0–B4, E[θ_t] obeys the linear heavy-ball recursion with direction
−ητ_eff Σ_j ρ_jP̄_j∇F_j(E θ_t); its unique fixed point is θ° = G^{-1}Σ_jρ_jP̄_jH_jθ_j, independent of (η_s, β, τ_eff), and
E[θ_t] → θ°. **θ° depends on η through P̄_j.** P̄_j → I as η → 0, which gives the minimiser of Σ_jρ_jF_j. At GPT-2's ηh
the local drift reverses the weights (E.R4 R4.5 table), so which client is most influential, and hence most
sensitive to drop (largest ρ_jP̄_j), depends on ηh, which is unmeasured. In general θ° ≠ θ*_π (participation bias: ρ ≠ π, and P̄_j ≠ P̄_i).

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
w_k n_k appears instead. If R = {k} (always possible when k = 0 is dropped on GPT-2, and for any k when all others are
absent), A_{R∖k} := 0 (no step that round), so ‖A_R − A_{R∖k}‖ = n_k: single reporter, unclipped, unbounded in the
report (E.R4 R4.1, n = 1). Here D'(θ) := E[A_{R∖k}(θ)1{R∖k ≠ ∅}].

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
