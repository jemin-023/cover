# Claim B.2 — minimax value of COVER's information structure (Gaussian noise, known curvature), and what a matching upper bound must look like (revision r1)

Owner: prover-2. Status: **DRAFT-PROOF** for B.2a (lower bound under Gaussian additive noise and known H; the matching
value is attained by an *oracle* estimator only), B.2b, Prop B.2-W, Prop B.2-N (asymptotic negative result, now for
heavy ball β ∈ [0, 1) too) and Cor B.2-X; **OPEN**: a federated training algorithm attaining 𝔐_C within a constant
(B.2d, SKETCH/CONJECTURE). Referee response: `B.2_response_r1.md`. Proofs are short and given inline below each item. Numerics: `num/b2_check.{py,out}`
(seed 1017), `num/r4_exact.out` Part B (exact M0 weights).

## Symbols (in addition to `B.1_statement.md`)
| symbol | meaning |
|---|---|
| σ² | per-step gradient-noise variance per coordinate: oracle noise ξ ~ N(0, σ²I_D) i.i.d. across steps |
| n_k = n_k(T) | total gradient evaluations by client k up to round T (exogenous; ≥ 1) |
| 𝔐_C(T) | minimax excess of F_π for COVER's information structure (all clients, all blocks) |
| ρ_k, P̄_k, ω_k(h) | participation share, expected local-drift matrix (E.R3), exact M0 weight along a curvature eigendirection h: ω_k(h) = ρ_kp̄_k(h)/Σ_jρ_jp̄_j(h), p̄_k(h) = E[(1 − (1 − ηh)^a)/(aηh) \| k reports] |
| θ_ρ | (Σ_kρ_kH_k)^{-1}Σ_kρ_kH_kθ_k: the η → 0 limit of COVER-as-coded's mean-field fixed point |

## Assumptions
B.1's A1 (deterministic H; here also known to the server for the lower bounds), A3 (oracle model, all blocks for
every client under COVER), A4 (exogenous participation/steps, independent of b), Gaussian additive noise as above.
Prop B.2-W/N additionally: E.R3's B0–B4 (unclipped COVER as coded, M0), and for B.2-W a common block-diagonal H
and offsets b_k independent across clients with a common mean and Cov(b_{k,ℓ}) = τ_k²I (per coordinate).

## B.2a (minimax value of COVER's information structure under Gaussian additive oracle noise, known H_k, conditioned on the participation/step pattern) — DRAFT-PROOF
Condition on the exogenous participation/step pattern. For every estimator θ̂ that is measurable in **all individual
gradient evaluations** of all clients (more than the server receives) and every T,
```
inf_θ̂ sup_{b ∈ ℝ^{KD}} E[F_π(θ̂) − F_π*]  =  𝔐_C(T)  :=  ½ σ² tr(H_π^{-1}) Σ_k π_k² / n_k(T),
inf_θ̂ sup_b E‖∇F_π(θ̂)‖²                =  σ² D Σ_k π_k² / n_k(T),
```
attained by the **oracle** plug-in estimator θ̂ = H_π^{-1}Σ_kπ_kb̄_k, b̄_k := mean over k's evaluations of (H_kθ_s − g_s),
which needs every individual evaluation, every query point and the H_k. **No federated training algorithm attaining
𝔐_C, even within a constant, is given here (OPEN, B.2d); B.2-N shows COVER as coded does not.** The report-level
structure (one path-averaged report per round) carries less information: inverting y_k with known H gives, per round,
the noise covariance (Σ_{i<a}A^i)^{-1}(Σ_{j<a}A^{2j})(Σ_{i<a}A^i)^{-1}σ² ⪰ σ²I/a, A = I − ηH_k (Cauchy–Schwarz per eigenvalue;
equality iff A = I; referee's computation, re-derived), so its minimax value is ≥ 𝔐_C(T), with equality at first order in η.
*Distributional scope.* Gaussianity is essential to the lower bound. For non-Gaussian noise with the same covariance
the plug-in risk is unchanged, so the formula remains an **upper** bound for that estimator, but the minimax risk can be
smaller: for bounded noise (e.g. uniform) the midrange estimates a location at rate 1/n², so the minimax risk is o(1/n).
(For noise with finite Fisher information J per coordinate, a van Trees-type argument would give the same form with σ²
replaced by 1/J ≤ σ²; that is not proved here.)
*Proof.* Each evaluation is g_s = H_kθ_s − b_k + ξ_s with θ_s a function of earlier evaluations and coins, so
z_s := H_kθ_s − g_s = b_k − ξ_s; since ξ_s is independent of the past and of b, (z_s) are i.i.d. N(b_k, σ²I) given b
whatever the query rule, and b̄_k ~ N(b_k, σ²I/n_k) is sufficient. The plug-in has
H_πθ̂ − b_π = Σ_kπ_k(b̄_k − b_k), so by B.1 Lemma B1.4 its risk is ½E[eᵀH_π^{-1}e] with Cov e = σ²Σπ_k²/n_k·I: exactly
𝔐_C for every b. Lower bound: under the prior b_k ~ N(0, λI) independent, the posterior covariance of b_k is
(1/λ + n_k/σ²)^{-1}I, and by B.1 Lemmas B1.3–B1.4 every rule's Bayes risk is ≥ ½tr(H_π^{-1})Σπ_k²(1/λ + n_k/σ²)^{-1};
sup_b ≥ Bayes risk for each λ; let λ → ∞. Gradient units: same with H_π^{-1} replaced by I and ½ dropped. ∎

## B.2b (top-only structure has a floor that does not shrink with T) — DRAFT-PROOF (from B.1)
For every top-only rule, every T, and the class 𝔅 of Cor B.1-M:
sup_{b∈𝔅} E[F_π(θ̂) − F_π*] ≥ ½tr(S_π^{-1})Σ_{k∈W}π_k²δ_k²/(D_ℓ + 2) =: Φ_B^𝔅, whereas 𝔐_C(T) → 0 as n_k(T) → ∞. Hence the
ratio of the best top-only worst-case risk to the best COVER-structure worst-case risk is ≥ Φ_B^𝔅/𝔐_C(T) → ∞: the
coverage term is unavoidable *for the information structure* (any top-only rule), not an artefact of FedNova —
**whenever δ_k > 0** (the frequentist form of r > 0), which no measurement certifies on GPT-2 (B.1 empirical status).
Equal compute (weak clients run n_k^C ≈ ρ·n_k^top evaluations under COVER): a sufficient condition for the best
COVER-structure rule to beat every top-only rule in worst case over 𝔅 is
½σ²tr(H_π^{-1})Σ_kπ_k²/n_k^C < Φ_B^𝔅. (Proof: Cor B.1-M and B.2a.) ∎

## Prop B.2-W (COVER-as-coded's own floor: the participation tilt) — DRAFT-PROOF
Under E.R3's B0–B4 with a common block-diagonal H (eigenpairs (h_v, v) on the lower block) and offsets as in the
assumptions, the mean-field fixed point θ° satisfies, averaged over offsets,
```
E‖∇_ℓF_π(θ°)‖² = Σ_{v lower} Σ_k (ω_k(h_v) − π_k)² τ_k²       →(η→0)     D_ℓ Σ_k (ρ_k − π_k)² τ_k² .
```
GPT-2 participation law (`num/r4_check.out`, `num/b2_check.out`), equal τ²: COVER ‖ρ − π‖² = **0.0286**, top-only FedNova
lower blocks **0.1399** (it has ρ_{3,ℓ} = ρ_{4,ℓ} = 0), so COVER-as-coded removes ≈ 80 % of top-only FedNova's lower-block
weight error but not all of it. MC check: 0.06012 vs formula 0.05995 (COVER), 0.29468 vs 0.29382 (top-only).
*Proof.* Block-diagonal common H decouples the blocks; on the lower block E.R3 R3.1 gives, along each eigenvector v,
v·θ° = Σ_kω_k(h_v)(v·θ_k) (P̄_k acts on v as the scalar p̄_k(h_v)). Since ∇F_π(θ°)·v = h_v(v·θ° − v·θ*_π) and
h_v(v·θ_k) = v·b_k, ∇F_π(θ°)·v = Σ_k(ω_k(h_v) − π_k)(v·b_k). The weights ω_k(h_v) and π_k both sum to 1, so the common
mean cancels, and independence gives E[(·)²] = Σ_k(ω_k(h_v) − π_k)²τ_k². As η → 0, p̄_k(h) → 1 and ω_k → ρ_k. ∎

## Prop B.2-N (asymptotic negative result: COVER as coded is not within any constant factor of 𝔐_C) — DRAFT-PROOF
Take B.2-W's setting (common block-diagonal H), heavy-ball server with any β ∈ [0, 1) (β = 0 is the plain step; every
tuned LM run uses β = 0.5), local step η_t → 0 with Σ_tη_t = ∞ (the code's η_t = η₀/(1 + t/20) qualifies) and server
step α_t = η_sη_tτ_eff. If ρ ≠ π, then (asymptotically in T)
```
liminf_T E‖∇F_π(θ_T)‖²  ≥  E_b‖∇F_π(θ_ρ)‖²  =  D Σ_k (ρ_k − π_k)² τ_k²  >  0     (all blocks; COVER),
```
while σ²DΣπ_k²/n_k(T) → 0. So no constant C gives E‖∇F_π(θ_T)‖² ≤ C·(minimax value) for all T, and the target "COVER is
within a constant factor of the minimax value of its information structure" is **false for COVER as coded** whenever
availability is heterogeneous (ρ ≠ π; on GPT-2 ‖ρ − π‖² = 0.0286).
*Proof (β = 0).* Assume α_tλ_max(G_t) ≤ 1 eventually. Given b, x_t := E[θ_t | b] (expectation over the round randomness) follows x_{t+1} = x_t − α_tG_t(x_t − θ°_t),
G_t = Σρ_kP̄_k(η_t)H_k symmetric with G_t ⪰ μI for some μ > 0 eventually (G_t → Σρ_kH_k ≻ 0), and θ°_t → θ_ρ as η_t → 0
(P̄_k(η) → I continuously). Then x_{t+1} − θ_ρ = (I − α_tG_t)(x_t − θ_ρ) + α_tG_t(θ°_t − θ_ρ) and ‖I − α_tG_t‖ ≤ 1 − α_tμ,
so with ε_t := ‖G_t‖‖θ°_t − θ_ρ‖ → 0 and u_t := ‖x_t − θ_ρ‖: u_{t+1} ≤ (1 − α_tμ)u_t + α_tε_t. Fix ε > 0 and t_0 with
ε_t ≤ ε and α_tμ ≤ 1 for t ≥ t_0; v_t := u_t − ε/μ satisfies v_{t+1} ≤ (1 − α_tμ)v_t + α_t(ε_t − ε) ≤ (1 − α_tμ)v_t. Once
v_t ≤ 0 it stays ≤ 0; while v_t > 0 it is ≤ Π_{s<t}(1 − α_sμ)v_{t_0} → 0 because Σα_s = ∞. So limsup u_t ≤ ε/μ for every
ε, i.e. u_t → 0.
Jensen: E[‖∇F_π(θ_t)‖² | b] ≥ ‖∇F_π(x_t)‖² → ‖∇F_π(θ_ρ)‖²; Fatou over b; the value of E_b‖∇F_π(θ_ρ)‖² is B.2-W's
formula with ω = ρ on every block.
*Proof (heavy ball, β ∈ (0, 1)).* The mean recursion is exactly linear (client 0 always reports, so no block skips its
momentum step): with m_0 = 0, x_{t+1} − x_t = β(x_t − x_{t−1}) − α_tG_t(x_t − θ°_t). With a common H, G_t = Σ_kρ_kP̄_k(η_t)H
and θ°_t are functions of H, so the recursion decouples along each eigenvector v of H; write e_t := v·(x_t − θ_ρ),
g_t := v·G_tv = Σ_kρ_kp̄_k(η_th_v)h_v → h_v > 0, f_t := g_t·v·(θ°_t − θ_ρ) → 0. Then
e_{t+1} = (1 + β − α_tg_t)e_t − βe_{t−1} + α_tf_t, i.e. z_{t+1} = M_tz_t + α_tf_t(1, 0)ᵀ with z_t = (e_t, e_{t−1}) and
M_t = [[1 + β − a_t, −β], [1, 0]], a_t := α_tg_t → 0. With P = [[1, β], [1, 1]] (eigenvectors of M at a = 0, eigenvalues
1 and β), P^{-1} = (1−β)^{-1}[[1, −β], [−1, 1]], one computes P^{-1}M_tP = [[1 − c_t, −βc_t], [c_t, β + βc_t]] with
c_t := a_t/(1 − β). For w = P^{-1}z put N(w) := |w_1| + ½|w_2|. Then
N(P^{-1}M_tP w) ≤ (1 − c_t + ½c_t)|w_1| + (βc_t + ½β(1 + c_t))|w_2|, and the second coefficient is ≤ ½(1 − c_t/2) as soon as
c_t ≤ c₀(β) := (1 − β)/(1 + 3β) (it reads βc_t + ½β + ½βc_t ≤ ½ − ¼c_t ⟺ c_t(β + ½β + ¼)·2 ≤ 1 − β, implied by
c_t(1 + 3β) ≤ 1 − β). Hence N(P^{-1}M_tPw) ≤ (1 − c_t/2)N(w) eventually. The forcing is P^{-1}(α_tf_t, 0)ᵀ =
α_tf_t(1 − β)^{-1}(1, −1)ᵀ, of N-size ≤ (3/2)α_t|f_t|/(1 − β). So u_t := N(P^{-1}z_t) satisfies, eventually,
u_{t+1} ≤ (1 − κα_t)u_t + α_tε'_t with κ := (inf_t g_t)/(2(1 − β)) > 0 and ε'_t := 3|f_t|/(2(1 − β)) → 0, which is the
β = 0 recursion above; hence u_t → 0, e_t → 0 for every v, x_t → θ_ρ, and the Jensen/Fatou step concludes. ∎
Numerical check of the mean recursion for (η_s, β) ∈ {(1,0), (1,.5), (.3,.5), (.1,.9)}: `num/b2_hb_check.out`.
(Without a common H, G_t and θ°_t need not commute across t and the per-direction reduction fails; heavy ball with
heterogeneous H_k is not covered.)

## Cor B.2-X (bias-only crossover against EVERY top-only rule) — DRAFT-PROOF in the small-step limit
In B.2-W's setting (η → 0, lower block, gradient units), COVER-as-coded's stationary mean has lower-block error
D_ℓΣ_k(ρ_k − π_k)²τ_k², and every top-only rule has E‖∇_ℓF_π(θ̂)‖² ≥ r·D_ℓΣ_{k∈W}π_k²τ_k² (Thm B.1(a)). So COVER's
stationary mean beats every top-only rule iff
```
r  >  r*(ηh) := Σ_k (ω_k(h) − π_k)² τ_k² / Σ_{k∈W} π_k² τ_k²      (per curvature direction h; ω_k → ρ_k as ηh → 0).
```
With equal τ² on the GPT-2 participation and step laws (exact weights `num/r4_exact.out` Part B; table cross-checked
with the referee's):

| ηh | → 0 | 0.01 | 0.05 | 0.1 | 0.2 | 0.5 |
|---|---|---|---|---|---|---|
| Σ_k(ω_k − π_k)² | 0.0286 | 0.0210 | 0.0092 | 0.0105 | 0.0229 | 0.0637 |
| r* | 0.357 | 0.263 | 0.115 | 0.131 | 0.287 | 0.797 |

So r* ranges over [0.11, 0.80] for plausible ηh (unmeasured on GPT-2), non-monotonically: the availability tilt and the
step-saturation tilt partly cancel near ηh ≈ 0.05. A multi-direction lower block mixes these values with weights τ_v².
D2's unseen-domain value 0.91 is an *upper* proxy of r and cannot certify r > r* (B.1 empirical status); with a
shared-domain r ≈ 0.1 the inequality would fail for most ηh, and the Bayes top-only rule (predictive completion,
B.1(c)) would beat COVER's mean. This compares a bias with a floor; it
ignores COVER's extra variance from fewer steps (Track C adds it). Caveat: D2 shows the weak clients' offsets are larger
than the strong ones' on X (|z| ≈ 3.5–4.5 vs 1–2 in `separability.log`), so the equal-τ² number is only illustrative.

## B.2d (what a matching upper bound must look like) — OPEN; SKETCH / CONJECTURE (for prover-1, prover-3)
**OPEN:** no federated training algorithm is shown to attain 𝔐_C within a constant. The natural candidate (HT weights,
c/t steps, iterate averaging of Polyak–Ruppert type) is neither proved nor cited from a checked primary source here.
For an algorithm to be within a constant factor of 𝔐_C(T) it must (i) be objective-consistent: its mean-field fixed
point must be θ*_π — this excludes renormalised FedNova-uniform weights under heterogeneous availability (B.2-N) and
holds with Horvitz–Thompson weights w_k = π_kI_k/p_k (or any weights with E[w_k1{k∈R}·(step factor)] = π_k·const);
(ii) have its step-count inconsistency vanish (P̄_k → I, i.e. η_t → 0); (iii) have its clip bias vanish (clip
asymptotically non-binding); (iv) use a step schedule α_t = c/t with 2cλ_min(H_π) > 1 (constant-step methods keep an
O(α) variance and cannot match a 1/n rate). Conjectured form under (i)–(iv), with expected-step normalisation
(METHOD_IDEAS I3):
```
E[F_π(θ_T) − F_π*]  ≤  κ_step · κ_part · 𝔐_C(T) (1 + o(1)),   κ_step = max_i (c h_i)²/(2c h_i − 1),
κ_part = [Σ_k π_k² / (p_k E a_k)] / [Σ_k π_k² / E n_k-per-round]  (HT-weight variance inflation)
```
The scalar SA constant x²/(2x − 1) (x = ch) is the classical one for step c/t on a 1-D quadratic
(variance recursion v_{t+1} = (1 − x/t)²v_t + c²σ²/t² ⇒ v_t ≈ c²σ²/((2x − 1)t)); its multi-dimensional, heavy-ball,
random-participation version is **not proved here**. HT weights are prior art (FedAU-type, see METHOD_IDEAS I4); their
variance cost is why IPW lost in the repo's pilots (AUDIT_FIXES N-Knegative), which is consistent with κ_part > 1.

## What this does NOT claim
No achievability theorem (B.2d is a target for Track A); no statement about the clipped algorithm's fixed point; no
GPT-2 prediction beyond the illustrative r* (it needs Track C's variance term and a certified r, see B.1).

## Empirical status
| input | status |
|---|---|
| participation law, ρ | exact from the code's constants (`num/r4_check.out`) |
| equal τ² across clients (B.2-W numbers) | measured-and-violated on X at the start point (weak clients' lower offsets larger, D2 log) |
| common block-diagonal H | model (GPT-2 has cross-block curvature, unmeasured) |
| Gaussian noise | unmeasured |
