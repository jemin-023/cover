# A1.M0 — COVER as coded in the exact quadratic model M0: exact fixed point, its bias, and Lyapunov convergence

Status (self-assessed): **DRAFT-PROOF** for parts (a)–(e) unclipped and (f) clipped with β = 0; part (f′) (clip with
β > 0) is a loose but valid bound; open gaps listed at the end. Prover: prover-1 (Lyapunov approach).
Proof: `A1M0_proof.md`. Checks: `checks/check_m0.py` (+ `.out`), `checks/check_ms_sympy.py`, `checks/law.py`.

## Symbols
| symbol | meaning |
|---|---|
| K, L | clients, blocks; θ = (θ_1,…,θ_L) ∈ ℝ^d |
| π_k | objective weights; F_π = Σ_k π_k F_k, F* = min F_π, θ* = argmin |
| H_k, θ_k | client Hessian (symmetric PSD, arbitrary cross-block entries) and client optimum |
| H_π, μ, L_π, Λ | Σπ_kH_k; λ_min(H_π); λ_max(H_π); max_k λ_max(H_k) |
| η, η_s, β | local lr (held constant, see A7), server step, heavy-ball momentum |
| s_k, τ_eff | step budgets; τ_eff = Σ_k π_k s_k (code: 15.2) |
| a_k, χ_k | steps actually run; χ_k = 1{k reports this round} |
| R_t, R_{t,−k} | reporters in round t; reporters other than k |
| α | effective server step = η_s · η · τ_eff (ALGO addendum item 3) |
| σ² | per-local-step gradient-noise second moment, E‖ξ‖² ≤ σ² |
| P^rep_k, ω_k, ν_k | P(χ_k = 1) (report probability; renamed from q_k in r1 — q_k is the crash probability in the code); E[1/(π_k + π(R_{−k}))]; ν_k := π_k P^rep_k ω_k (effective objective weight) |
| M_{k,a}, S_{k,a} | (I − (I−ηH_k)^a)/(ηa); (1/a)Σ_{j<a}(I−ηH_k)^j, so M = H_kS = SH_k |
| Ā, θ̄ | E𝐀_t (below); Ā^{-1}b̄, the stationary mean |
| g_k* | ∇F_k(θ*) = H_k(θ* − θ_k); ζ*² := Σ_k π_k‖g_k*‖² (heterogeneity at the optimum) |
| χ²(ν‖π) | Σ_k (ν_k − π_k)²/π_k |
| ρ, c | weak step ratio (0.703546 in code), clip level (2 in code) |

## Model and algorithm (M0, COVER exactly as `fedlora.run` with arm "COVER"/"COVER-clip", local lr frozen)
- Round t: draw (χ_{t,k}, a_{t,k})_k (presence p_k, weak allocation ⌊ρs_k+u⌋, crash a ← ⌊f a⌋, report iff a ≥ 1).
- Each k ∈ R_t runs a_k SGD steps from θ_t on **all** blocks: x_{j+1} = x_j − η(H_k(x_j − θ_k) + ξ_{t,k,j}).
  Report y_{t,k} = (θ_t − x_{a_k})/(η a_k). Under COVER every reporter trains every block, so R_{t,l} = R_t ∀ l.
- Unclipped aggregate ĝ_t = Σ_{k∈R_t} w_k y_{t,k}, w_k = π_k/π(R_t). Server: m_{t+1} = βm_t − ητ_eff ĝ_t,
  θ_{t+1} = θ_t + η_s m_{t+1}, i.e. θ_{t+1} = θ_t − αĝ_t + β(θ_t − θ_{t−1}), θ_{−1} = θ_0.
- Clipped ("-clip"): per block l, n_{k,l} = ‖y_{k,l}‖, m_l = median_{j∈R_t} n_{j,l} (numpy median),
  ỹ_{k,l} = y_{k,l} min(1, c m_l/n_{k,l}); ĝ^c_t = Σ_{k∈R_t} w_k ỹ_{t,k}.

## Assumptions
- **A1 (quadratic clients).** F_k(θ) = ½(θ − θ_k)ᵀH_k(θ − θ_k), H_k ⪰ 0 symmetric, any block structure; H_π ≻ 0.
- **A2 (local step).** ηΛ ≤ 1.
- **A3 (additive gradient noise).** ξ_{t,k,j} independent over (t,k,j), independent of all participation draws and of
  F_t := σ(θ_0,…,θ_t, m_t); E ξ = 0; E‖ξ‖² ≤ σ². (State-dependent minibatch-Hessian noise is not covered.)
- **A4 (participation law).** The vectors (χ_{t,k}, a_{t,k}), k = 1..K, are mutually independent across k, i.i.d.
  across t, independent of noise and of F_t; a_{t,k} ∈ {1,…,a_max} on {χ_{t,k} = 1}.
- **A5 (some reporter).** P(R_t = ∅) = 0. (If it fails, Lemma 0 of the proof: with frozen η a round with R_t = ∅ leaves
  θ and the momentum buffer unchanged (code: block skipped), so the chain observed on non-empty rounds is this model
  with the law of (χ, a) conditioned on R ≠ ∅.)
- **A6 (stability of the mean recursion).** ρ̄ := max_{λ ∈ spec(Ā)} ρ₂(1+β−αλ, β) < 1, where ρ₂(s,β) is the largest root
  modulus of z² − sz + β; 0 ≤ β < 1.
- **A7 (frozen local lr).** η is constant over the rounds considered. (The code's η_t = 0.2/(1+t/20) is NOT covered;
  the statement applies to a stretch of rounds with η frozen. Finite-time behaviour under the schedule is in D.1(c).)

## Definitions used in the statement
𝐀_t := Σ_{k∈R_t} w_k M_{k,a_{t,k}};  Ā := E𝐀_t = Σ_k π_k ω_k M̄_k,  M̄_k := E[χ_k M_{k,a_k}];  b̄ := Σ_k π_kω_k M̄_k θ_k;
θ̄ := Ā^{-1}b̄;  e_t := θ_t − θ̄;  E_t := 𝐀_t − Ā;  ζ_t := Σ_{k∈R_t} w_k[M_{k,a_k}(θ̄ − θ_k) + n_{t,k}], with
n_{t,k} := (1/a_k)Σ_{i<a_k}(I − ηH_k)^{a_k−1−i}ξ_{t,k,i}.
c_a := (1 − (1 − ηΛ)^a)/(aηΛ) ∈ (0, 1];  κ_lo := min_k ω_k E[χ_k c_{a_k}];  δ_k := E[χ_k min{1, (a_k − 1)ηΛ/2}].
Λ_𝐀 := ess sup ‖𝐀_t‖ (≤ max over the support of max_k (1 − (1−ηΛ)^{a})/(ηa) ≤ Λ).
For r ∈ (ρ̄², 1]: s(λ) := 1+β−αλ, γ_r(λ) := r²(r+β) / ((r−β)((r+β)² − r s(λ)²)), Γ_r := γ_r(Ā) (matrix function);
N_r := α² ‖E[E_t Γ_r E_t]‖,  Z_r := α² E[ζ_tᵀ Γ_r ζ_t],  C_0(r) := (1 + β/√r)² ‖e_0‖²_{Γ_r}.

## Theorem A1.M0
Under A1–A7 (no clipping) the following hold for every t ≥ 0, expectations over all participation and noise draws,
θ_0 deterministic (or independent of everything else).
**(a) Exact conditional mean.** E[ĝ_t | F_t] = Ā(θ_t − θ̄). Ā is symmetric with κ_lo H_π ⪯ Ā ⪯ (max_k ω_k P^rep_k) H_π, so
Ā ≻ 0 and θ̄ is well defined. ē_t := E e_t follows the deterministic heavy ball ē_{t+1} = ((1+β)I − αĀ)ē_t − βē_{t−1}.
**(b) The stationary mean is θ̄, not θ*. Exact bias:**
  θ̄ − θ* = −Ā^{-1} [ Σ_k (ν_k − π_k) g_k*  −  Σ_k π_k ω_k D_k g_k* ],  D_k := E[χ_k (I − S_{k,a_k})], 0 ⪯ D_k ⪯ δ_k I,
and B_fp := F_π(θ̄) − F* = ½‖θ̄ − θ*‖²_{H_π} ≤ ( √χ²(ν‖π) · ζ* + Σ_k π_k ω_k δ_k ‖g_k*‖ )² / (2 κ_lo² μ).
The bracket Σ_k(ν_k − π_k)g_k* (participation term) does not depend on η, α, β, σ or T; its image under Ā^{-1} depends on
η only through the local drift in M̄_k and reduces to H_π-type scaling as η → 0 (r1 wording, referee defect 2). Σ_k ν_k = 1.
**The closed bound on B_fp is qualitative only** (referee r1: loose by 23–1800× on the test instances, from Cauchy–Schwarz
and Ā^{-1} ⪯ H_π^{-1}/κ_lo); every numeric use must go through the exact formula for θ̄ − θ* above (referee defect 1).
**(c) Mean-square convergence (Lyapunov, any β ∈ [0,1)).** If for some r ∈ (ρ̄², 1) and δ > 0, (1+δ)N_r ≤ r, then
  E‖θ_T − θ̄‖² ≤ r^T C_0(r) + (1 + 1/δ) Z_r / (1 − r),     and ‖ē_T‖² ≤ r^T C_0(r).
(c) is a valid finite-T bound but not sharp: (1 + 1/δ)/(1 − r) costs ≈ ×9 in `checks/check_m0.out` (gap G3). Numeric
use must go through (d) or A2.M0's exact solver (referee defect 4).
**(d) Stationary level (small gain).** If N_1 < 1 then lim_T E‖θ_T − θ̄‖² exists and is ≤ Z_1/(1 − N_1). In the commuting
case (all H_k, hence all M_{k,a}, simultaneously diagonalisable) the bound holds with equality per eigen-direction.
**(e) Loss.** E F_π(θ_T) − F* = ½E‖e_T‖²_{H_π} + ⟨ē_T, θ̄ − θ*⟩_{H_π} + B_fp, hence
  E F_π(θ_T) − F* ≤ (L_π/2) r^T C_0 + L_π r^{T/2} √C_0 ‖θ̄ − θ*‖ + (L_π/2)(1+1/δ) Z_r/(1−r) + B_fp,
and lim_T E F_π(θ_T) − F* = ½ E‖e_∞‖²_{H_π} + B_fp ≥ B_fp (B_fp is an exact floor of COVER in M0).
Rate: if αλ_max(Ā) ≤ (1+√β)², then ρ̄ ≤ max{√β, 1 − αλ_min(Ā)/(1−β)} ≤ max{√β, 1 − α κ_lo μ/(1−β)}; so r can be taken
as any number above max{β, (1 − α_eff κ_lo μ)²}, α_eff := α/(1−β) = η_s η τ_eff/(1−β), i.e. μ_eff ≈ κ_lo μ (rate in
squared distance ≈ (1 − α_eff κ_lo μ)^{2T}).
Noise level: Z_r ≤ α²‖Γ_r‖(V_het + V_noise), V_noise := E Σ_{k∈R} w_k² E‖n_k‖² ≤ σ² E[Σ_{k∈R} w_k²/a_k],
V_het := E‖Σ_{k∈R} w_k M_{k,a_k}(θ̄ − θ_k)‖² ≤ Σ_k ν_k ‖∇F_k(θ̄)‖²; and N_r ≤ α²‖Γ_r‖ ‖E[E_t²]‖.
**(f) Clipping, β = 0.** Let b_t := ĝ^c_t − ĝ_t (clip perturbation) and τ_{t,l}(c) := Σ_{k∈R_t} w_k (n_{t,k,l} − c m_{t,l})_+.
Then ‖b_{t,l}‖ ≤ τ_{t,l}(c), and τ_{t,l}(c) = 0 whenever max_k n_{t,k,l} ≤ c m_{t,l}; in particular **the clip never binds
when |R_{t,l}| = 1 and c ≥ 1, or |R_{t,l}| = 2 and c ≥ 2** (the GPT-2 setting c = 2). If more than half of R_{t,l} have
n_{k,l} ≤ Y then every clipped report has norm ≤ cY. If αΛ_𝐀 < 2, with c_0 := α(2 − αΛ_𝐀)λ_min(Ā) and
B_T² := max_{t<T} E Σ_l τ_{t,l}(c)², the clipped iterates satisfy
  E‖θ_T − θ̄‖² ≤ (1 − c_0/4)^T ‖e_0‖² + (4/c_0)[(1 + c_0/4)(α² V_ζ + 2α⁴‖E[E_tζ_t]‖²/c_0) + (1 + 4/c_0) α² B_T²],
V_ζ := E‖ζ_t‖². The clip term scales as 16 B_T²/((2 − αΛ_𝐀)² λ_min(Ā)²) (the right "bias/curvature" scaling, constant
loose). **(f′) Clipping, β > 0:** E‖θ_T − θ̄‖² ≤ ((1+r)/2)^T C_0 + (2/(1−r))[ ((1+r)/2)(1+1/δ)Z_r/r + ((1+r)/(1−r)) α²‖Γ_r‖ B_T² ]
under the hypothesis of (c) (valid but loose by a factor ≈ 1/(α_eff λ_min(Ā)) on the clip term).

## What this does NOT claim
No statement for non-quadratic losses (see A1.PL), for the decaying η_t schedule (A7), for state-dependent minibatch
noise (A3), or for the top-only arm; (f) is conditional on the realised clip excess B_T (state-dependent; closing it in
primitives by the crude route "clipping only shrinks" fails: it needs max‖M_{k,a}‖ < λ_min(Ā)/4, which is never true
(proof, Remark 7); a primitive-only clip bound is OPEN, D.1 treats the clip in the excursion regime instead); COVER is **not** claimed to converge to argmin F_π — part (b) shows it does not unless ν = π and D_k g_k* ≡ 0.
The only clip statement that covers the LM2 runs (clip with β = 0.5) is (f′), which is valid but loose by ≈ 1/(α_eff λ_min(Ā))
on the clip term; no sharp clipped-momentum statement is claimed (referee defect 6).

## Empirical status of the assumptions on GPT-2 (X / H / S1)
| assumption | status |
|---|---|
| A1 quadratic | violated (non-convex LM); M0 is a local model |
| A2 ηΛ ≤ 1 | unmeasured (local-lr probe WORKLOG LM1: lr 0.1 fine, 0.3 marginal, ≥1 diverges for 40 steps; consistent with ηΛ ∈ (0.2, 2) at η = 0.2, not a measurement) |
| A3 additive noise | unmeasured; minibatch noise is state-dependent in principle |
| A4 participation independence/iid | satisfied by construction **per arm** (`run`: presence, crash, f, u drawn independently per (t,k)); law computed exactly in `checks/law.py`. The code shares random numbers across arms, so nothing here covers paired (arm-difference) statements (A2.M0 R1.3 caveat; referee defect 5) |
| A5 some reporter | satisfied by construction (client 0: p = 1, q = 0) |
| A6 mean-recursion stability | unmeasured (depends on spec(Ā)) |
| A7 frozen η | violated (η_t = 0.2/(1+t/20)) |
Measured from the code (exact, `checks/law.py`): ν = (0.298, 0.256, 0.217, 0.136, 0.093) vs π = 0.2, χ²(ν‖π) = 0.143
(√ = 0.378). So in M0 COVER's fixed point weights client 4 at 0.093, not 0.2.
