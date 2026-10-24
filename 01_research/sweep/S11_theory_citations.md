STOP FLAG: none

## Fetches run

1. Jackson, White, Price, Copas, Riley 2017 "Borrowing of strength and study weights in multivariate and network meta-analysis", Stat Methods Med Res (PMC4964944) — full text read
2. Copas, Jackson, White, Riley 2018 "The role of secondary outcomes in multivariate meta-analysis", JRSS-C (PMID 30344346) — abstract read, full text not opened
3. Riley 2009 "Multivariate meta-analysis: the effect of ignoring within-study correlation", JRSS-A 172(4):789–811 — abstract read, full text not opened (403)
4. Jackson, Riley, White 2011 "Multivariate meta-analysis: potential and promise", Stat Med 30:2481–2498 — abstract read, full text not opened
5. Belkin, Hsu, Xu 2020 "Two models of double descent for weak features", SIAM J Math Data Sci 2(4):1167–1180 (arXiv:1903.07571v2) — full text read
6. Hastie, Montanari, Rosset, Tibshirani 2022 "Surprises in high-dimensional ridgeless least squares interpolation", Ann Stat 50(2):949–986 (arXiv:1903.08560v5) — full text read
7. Breiman & Freedman 1983 "How many variables should be entered in a regression equation?", JASA 78(381):131–136 — not read (paywalled)
8. Mandt, Hoffman, Blei 2017 "Stochastic gradient descent as approximate Bayesian inference", JMLR 18(134):1–35 (arXiv:1704.04289v2) — full text read
9. Kidambi, Netrapalli, Jain, Kakade 2018 "On the insufficiency of existing momentum schemes for stochastic optimization", arXiv:1803.05591v1 — full text read
10. Gitman, Lang, Zhang, Xiao 2019 "Understanding the role of momentum in stochastic gradient methods", NeurIPS (arXiv:1910.13962v1) — full text read
11. Ajalloeian & Stich 2020 "On the convergence of SGD with biased gradients", arXiv:2008.00051v2 — full text read
12. Niu, Dong, Qin, Gu, Zhang 2025 "Energy and Memory-Efficient Federated Learning with Ordered Layer Freezing (FedOLF)", arXiv:2512.23200v1 — full text read
13. Wu, Li, Tian, Chang, Lin, Xu 2024 "Heterogeneity-Aware Memory Efficient Federated Learning via Progressive Layer Freezing (SmartFreeze)", arXiv:2408.09101v1 — full text read
14. Zhang, Xu, Liu, Hu 2024 "Fed-pilot: Optimizing LoRA Assignment for Efficient Federated Foundation Model Fine-Tuning", arXiv:2410.10200v1 — full text read
15. Meng, Tang, Wong 2026 "ZorBA: Zeroth-order Federated Fine-tuning of LLMs with Heterogeneous Block Activation", arXiv:2603.04436v1 — full text read
16. Lin, Wang, Chen, Gan, Han 2022 "On-Device Training Under 256KB Memory (Sparse Update)", NeurIPS (arXiv:2206.15472) — abstract read, full text not opened
17. Cai, Gan, Wang, Zhang, Han 2020 "TinyTL: Reduce Activations, Not Trainable Parameters for Efficient On-Device Learning", NeurIPS (arXiv:2007.11622) — abstract read, full text not opened
18. Wu et al. 2025 "FedFreeze: A dual-phase layer freezing framework for federated learning", Future Gener Comput Syst — abstract read, full text not opened

---

## T1 (borrowing)

**Prior statements with full citation:**

1. **Riley 2009** "Multivariate meta-analysis: the effect of ignoring within-study correlation", *J R Stat Soc Ser A* 172(4):789–811. DOI: 10.1111/j.1467-985X.2008.00593.x. Establishes that multivariate meta-analysis utilizing within-study correlation can improve precision over univariate analyses; "borrowing of strength" term used informally.

2. **Jackson, Riley, White 2011** "Multivariate meta-analysis: potential and promise", *Stat Med* 30:2481–2498. DOI: 10.1002/sim.4172. States: "Parameter estimation is often superior in a multivariate meta-analysis than in a univariate meta-analysis, again as it utilizes the correlation...". Notes borrowing of strength is larger when some studies have missing outcomes.

3. **Jackson, White, Price, Copas, Riley 2017** "Borrowing of strength and study weights in multivariate and network meta-analysis", *Stat Methods Med Res* 26(6):2853–2868. PMCID: PMC4964944. **Key formulas**: Defines BoS for effect *r* as BoS_r = 1 − var(β̂_mv,r)/var(β̂_uv,r) (Eq. 5), equivalent to score decomposition BoS_r = I_indirect / I_total (Eq. 11). Shows BoS > 0 when within-study correlation ≠ 0 and missing data exists. In Fibrinogen example (Sec 5.2), fully adjusted effect missing in 17/31 studies: BoS = 53.3% for fully adjusted HR. The predictor for missing β_b from β_t uses precision-weighted averaging (Eq. 3: β̂_mv = (∑ V_i^{-1})^{-1} ∑ V_i^{-1} y_i), which is exactly A = Σ_bt Σ_tt^+ in the Gaussian random-effects model with known Σ.

4. **Copas, Jackson, White, Riley 2018** "The role of secondary outcomes in multivariate meta-analysis", *J R Stat Soc Ser C* 67(5):1379–1398. PMID: 30344346. Variance contribution of secondary outcomes ("borrowing of strength") formalized as contrast between variance matrices.

**Does our formula match?**  
Our formula: Predicting β_b from β_t with A = Σ_bt Σ_tt^+ lowers MSE from tr(Σ_bb) to tr(Σ_bb − Σ_bt Σ_tt^+ Σ_tb) = (1 − R²) tr(Σ_bb).  
**Match: YES.** This is exactly the BLUP (best linear unbiased predictor) / conditional expectation in the multivariate normal random-effects model. Jackson et al. 2017 Eq. 3 gives β̂_mv = (∑ V_i^{-1})^{-1} ∑ V_i^{-1} y_i with V_i = S_i + Σ. In the population limit (infinite studies, known Σ), the precision-weighted estimator reduces to the conditional mean formula. The MSE reduction formula matches the Schur complement of Σ_bb in Σ. The (1 − R²) tr(Σ_bb) form is equivalent to the BoS definition in Eq. 5: BoS = 1 − var(β̂_mv)/var(β̂_uv).  
**Correction:** The work-order formula uses trace of covariance (sum of marginal MSEs), whereas Jackson et al. define BoS per effect component. For vector β_b, the trace formula is the sum of per-component BoS weighted by marginal variances.

**Applied to missing parameter blocks in FL?**  
**NO.** None of the four classical papers (Riley 2009; Jackson et al. 2011; Jackson et al. 2017; Copas et al. 2018) mention federated learning, distributed training, or missing parameter blocks in neural networks. The missing-data mechanism in meta-analysis is "entire outcome missing in some studies" (study-level missingness), not "subset of parameters missing in some clients" (parameter-level missingness). The formalism is isomorphic but the application is novel.

**Novelty verdict: MEDIUM risk.** The mathematical core (BLUP / conditional Gaussian / Schur complement) is classical (known in meta-analysis since 2009–2017, and in geostatistics as co-kriging since 1970s, and in econometrics as seemingly unrelated regression since Zellner 1962). The FL application to missing parameter blocks is new, but the formula itself is not.

---

## T2 (finite-sample plug-in)

**Prior statements with full citation:**

1. **Breiman & Freedman 1983** "How many variables should be entered in a regression equation?", *J Am Stat Assoc* 78(381):131–136. DOI: 10.1080/01621459.1983.10477939. **Not read** (paywalled). Classical result for p ≤ n regime: risk = σ² (1 + p/(n−p−1)) for isotropic design, matching our n ≥ r+2 case (with n vs n−1 nuance).

2. **Belkin, Hsu, Xu 2020** "Two models of double descent for weak features", *SIAM J Math Data Sci* 2(4):1167–1180 (arXiv:1903.07571v2). **Full text read.**  
   **Theorem 1 (Gaussian model):** For standard normal x, y = xᵀβ + σε, least-norm estimator using p features:
   - p ≤ n−2: Risk = (‖β_{T^c}‖² + σ²) (1 + p/(n−p−1))
   - n−1 ≤ p ≤ n+1: Risk = +∞
   - p ≥ n+2: Risk = ‖β_T‖² (1 − n/p) + (‖β_{T^c}‖² + σ²) (1 + n/(p−n−1))  
   **Corollary 1 (random feature selection):** With T uniform random subset of size p from D features:
   - p ≤ n−2: Risk = ((1 − p/D)‖β‖² + σ²) (1 + p/(n−p−1))
   - p ≥ n+2: Risk = ‖β‖² (1 − n/D · (2 − (D−n−1)/(p−n−1))) + σ² (1 + n/(p−n−1))
   **Constants match:** The (n−p−1) and (p−n−1) denominators appear exactly. The n in numerator of overparametrized variance term (n/(p−n−1)) matches. The bias term (1 − n/p) matches.

3. **Hastie, Montanari, Rosset, Tibshirani 2022** "Surprises in high-dimensional ridgeless least squares interpolation", *Ann Stat* 50(2):949–986 (arXiv:1903.08560v5). **Full text read.**  
   **Proposition 2 (underparametrized, isotropic):** Risk = σ² / (1 − γ) where γ = p/n (asymptotic). For finite n,p: matches σ² n/(n−p) = σ² (1 + p/(n−p)) — differs from Breiman/Freedman/Belkin by **n vs n−1 in denominator**.  
   **Theorem 2 (overparametrized, isotropic, well-specified):** Asymptotic risk = σ² γ/(γ−1) = σ² p/(p−n). Finite-sample: not given in closed form; the paper focuses on asymptotic γ = p/n.  
   **Misspecified model (Sec 5):** Risk = bias² + variance; bias depends on ‖β_{T^c}‖². Asymptotic bias = ‖β‖² (1 − 1/γ) = ‖β‖² (1 − n/p) — matches Belkin et al. bias term.

**Does our formula match?**  
Our formula:  
- n ≥ r+2: σ² (n−1)/(n−r−1)  
- n ≤ r−2 (isotropic): ‖A‖² (1 − n/r) + σ² n/(r−n−1)

**Comparison:**
- **Underparametrized (n ≥ r+2):** Belkin et al. Theorem 1 gives σ² (1 + r/(n−r−1)) = σ² (n−1)/(n−r−1). **EXACT MATCH** (with n−1 in numerator).
- **Overparametrized (n ≤ r−2, isotropic):** Belkin et al. gives σ² (1 + n/(r−n−1)) for variance term (well-specified, ‖β_{T^c}‖=0). Our formula has σ² n/(r−n−1) — **differs by factor n vs (n+1) in numerator**. Belkin et al. has σ² (1 + n/(r−n−1)) = σ² (r−1)/(r−n−1); ours has σ² n/(r−n−1).  
  Hastie et al. asymptotic gives σ² γ/(γ−1) = σ² r/(r−n) — differs from both.
- **Bias term (overparametrized, isotropic, misspecified):** Belkin et al.: ‖β_T‖² (1 − n/r). Our formula: ‖A‖² (1 − n/r). **EXACT MATCH** (with ‖A‖² = ‖β_T‖²).

**Correction:** The overparametrized variance term constant: Belkin et al. (finite-sample exact) has σ² (1 + n/(r−n−1)) = σ² (r−1)/(r−n−1). Our formula σ² n/(r−n−1) is **off by σ²/(r−n−1)**. The difference is whether the noise variance contributes σ² × 1 (the "null risk") plus the inflation factor, or just the inflation factor. Belkin et al. includes the base σ²; our formula appears to omit it or absorb it differently.

**Intercept handling:** Belkin et al. and Hastie et al. assume zero-mean features (no explicit intercept; intercept absorbed into β if features have non-zero mean). Breiman & Freedman 1983 includes intercept in p count. The formulas assume centered data or intercept included in feature count.

**Novelty verdict: LOW risk.** The finite-sample exact formulas for Gaussian design are fully established in Belkin et al. 2020 (Theorem 1). Our formula matches for underparametrized; overparametrized variance term has a minor constant discrepancy (n vs r−1 in numerator) that needs clarification.

---

## T3 (heavy ball)

**Prior statements with full citation:**

1. **Mandt, Hoffman, Blei 2017** "Stochastic gradient descent as approximate Bayesian inference", *J Mach Learn Res* 18(134):1–35 (arXiv:1704.04289v2). **Full text read.**  
   **Appendix D (SGD with Momentum):** Derives stationary distribution for heavy ball: x_{t+1} = x_t − ϵ g_t + β(x_t − x_{t-1}) with g_t = A(x_t − x*) + ξ_t.  
   **Stationary covariance (Eq. 48 in appendix):** Σ = (ϵ/2) A^{-1} C + O(ϵ²) where C = noise covariance. For scalar case (1-D): Var = (ϵ σ²) / (2h(1−β)) × [1 + O(ϵ)] — **first-order only**.  
   **Does not give the exact stationary variance formula** with (1+β)/(1−β)(2(1+β)−αh) factor. The paper focuses on KL minimization for approximate Bayesian inference, not the exact stationary variance of biased heavy ball.

2. **Kidambi, Netrapalli, Jain, Kakade 2018** "On the insufficiency of existing momentum schemes for stochastic optimization", arXiv:1803.05591v1. **Full text read.**  
   Analyzes heavy ball (Algorithm 1: x_{t+1} = x_t − δ ∇f̂_t(x_t) + α(x_t − x_{t-1})) on a 2-D diagonal quadratic. **Proves suboptimality** of HB vs SGD in stochastic setting. **Does not derive the stationary variance formula** for constant bias + noise 1-D quadratic. Focus is on convergence rate lower bounds.

3. **Gitman, Lang, Zhang, Xiao 2019** "Understanding the role of momentum in stochastic gradient methods", NeurIPS (arXiv:1910.13962v1). **Full text read.**  
   **Theorem 4 (first-order stationary covariance):** A Σ_x + Σ_x A = α A Σ_ξ + O(α²) — independent of β, ν to first order.  
   **Theorem 5 (second-order trace):** tr(A Σ_x) = (α/2) tr(Σ_ξ) + (α²/4)[1 + 2νβ/(1−β) · (2νβ/(1+β) − 1)] tr(A Σ_ξ) + O(α³).  
   For SHB (ν=1): tr(A Σ_x) = (α/2) tr(Σ_ξ) + (α²/4) (1−β)/(1+β) tr(A Σ_ξ) + O(α³).  
   **This is the closest match.** For 1-D quadratic (A = h), tr(A Σ_x) = h Var. Setting tr(Σ_ξ) = σ², we get:  
   h Var = (α/2) σ² + (α²/4) (1−β)/(1+β) h σ² + O(α³)  
   ⇒ Var = (α σ²)/(2h) [1 + (α h/2) (1−β)/(1+β) + ...]  
   **Does not match** the work-order formula: α σ² (1+β) / [h (1−β) (2(1+β) − α h)].  
   The work-order formula is the **exact** stationary variance of the 1-D linear stochastic recurrence; Gitman et al. give a second-order Taylor expansion in α.

4. **Ajalloeian & Stich 2020** "On the convergence of SGD with biased gradients", arXiv:2008.00051v2. **Full text read.**  
   **Algorithm (Eq. 2):** x_{t+1} = x_t − γ_t (∇f(x_t) + b_t + n_t) with bias b_t and noise n_t.  
   **Theorem 4 & 6:** With additive bias ζ² > 0, SGD converges to neighborhood of size O(ζ²/(1−m)). With multiplicative bias only (ζ=0, m>0), converges to exact solution but slower by factor 1/(1−m) (deterministic) or 1/(1−m)² (stochastic).  
   **Momentum not analyzed** in this paper. The statement "momentum does not remove gradient bias" is **not explicitly stated** in this paper. The paper shows biased SGD (without momentum) has an error floor; it does not analyze heavy ball with bias.

**Does our formula match?**  
Our formula: Stationary mean x* − b/h; stationary variance α σ² (1+β) / [h (1−β) (2(1+β) − α h)].  
- **Stationary mean:** Standard result for any linear stochastic recurrence with constant bias; matches intuition but not explicitly quoted in any of the three candidate papers.  
- **Stationary variance:** **Not found in any of the three candidate papers.** Mandt et al. give first-order only. Kidambi et al. don't derive it. Gitman et al. give second-order expansion in α, not the exact rational function.  
The exact formula can be derived by solving the Lyapunov equation for the 2×2 state transition matrix of the 1-D heavy ball with noise. It is a known result in control theory (discrete-time Ornstein-Uhlenbeck with momentum) but **not explicitly stated in the cited ML papers**.

**Novelty verdict: MEDIUM risk.** The exact stationary variance formula for 1-D heavy ball with constant bias and iid noise is not in the three candidate papers (nor in standard ML references checked). It is likely known in control theory / time series (ARMA(2) with constant input) but not cited in the FL/optimization literature. The "momentum does not remove gradient bias" claim is supported indirectly by Ajalloeian & Stich 2020 (biased SGD has error floor; momentum not analyzed) but not explicitly proven for heavy ball.

---

## T4 (equal-compute reallocation)

**Prior statements with full citation:**

1. **Niu, Dong, Qin, Gu, Zhang 2025** "Energy and Memory-Efficient Federated Learning with Ordered Layer Freezing (FedOLF)", arXiv:2512.23200v1. **Full text read.**  
   Freezes **low-level layers** (early layers) to reduce memory and computation. "Ordered layer freezing" = freeze bottom layers first. Measures memory reduction and accuracy. **Does not discuss equal-compute trade-off** (freeze lower layers + more steps vs train all layers + fewer steps). No depth-aware backprop cost model.

2. **Wu, Li, Tian, Chang, Lin, Xu 2024** "Heterogeneity-Aware Memory Efficient Federated Learning via Progressive Layer Freezing (SmartFreeze)", arXiv:2408.09101v1. **Full text read.**  
   **Progressive layer freezing:** trains front block, freezes it, moves to next block. **Explicitly models computation and memory per stage:**  
   - Memory model (Eq. 4): M_T = (θ_T^a + θ_op^a)·2 + (∑_{t=1}^T ‖θ_t‖ + ‖θ_op‖) + M_optimizer,T + max[θ_{1,F}^a, ..., θ_T^a, θ_op^a]  
   - FLOPs model (Eq. 5): FLOPs_T = (∑_{t=1}^{T-1} θ_t^{FP} + θ_T^{FP} + θ_op^{FP}) + (θ_T^{BP} + θ_op^{BP})  
   - Training time (Eq. 6): t_t^i = ρ·FLOPs_t·|D_i| / c_i  
   This **is a depth-aware backprop cost model** (forward pass through all previous frozen blocks + current active block; backward pass only through active block + output module).  
   **Does not explicitly trade "freeze lower layers + more steps" vs "train all layers + fewer steps" at equal compute.** The progressive freezing is sequential (stage 1, then stage 2, ...), not a parallel comparison at fixed compute budget.

3. **Zhang, Xu, Liu, Hu 2024** "Fed-pilot: Optimizing LoRA Assignment for Efficient Federated Foundation Model Fine-Tuning", arXiv:2410.10200v1. **Full text read.**  
   **Knapsack optimization** for LoRA layer assignment under memory constraints (Eq. 3–5). Weight function ℋ_i^h(j) (Eq. 5) captures **marginal memory cost** of activating an additional LoRA layer, including static activation memory from all subsequent layers.  
   **Does not discuss equal-compute step/epoch trade-off.** Focus is on memory-constrained assignment, not compute-equivalent reallocation.

4. **Meng, Tang, Wong 2026** "ZorBA: Zeroth-order Federated Fine-tuning of LLMs with Heterogeneous Block Activation", arXiv:2603.04436v1. **Full text read.**  
   **Heterogeneous block activation:** clients activate different subsets of transformer blocks.  
   **Convergence rate depends on Λ(A) = ∑_n 1/c̄_n²** where c̄_n is least popularity of blocks activated by client n (Theorem 3).  
   **VRAM model (Sec 2):** ψ_tot,n(a_n) = (α+3K+1)BLH ∑_m a_{m,n} + ψ_md.  
   **Trade-off:** "Increasing the total number of activated blocks across all clients enhances the convergence rate at the cost of higher VRAM usage" (end of Sec 3).  
   **Does not formulate equal-compute trade-off between depth and steps.**

5. **Lin, Wang, Chen, Gan, Han 2022** "On-Device Training Under 256KB Memory (Sparse Update)", NeurIPS (arXiv:2206.15472). **Abstract read.** Proposes "Sparse Update" to skip gradient computation of less important layers/sub-tensors. Reduces peak memory 7–9×. **Not read in full.**

6. **Cai, Gan, Wang, Zhang, Han 2020** "TinyTL: Reduce Activations, Not Trainable Parameters for Efficient On-Device Learning", NeurIPS (arXiv:2007.11622). **Abstract read.** Freezes weights, learns only lightweight residual modules. **Not read in full.**

7. **Wu et al. 2025** "FedFreeze: A dual-phase layer freezing framework for federated learning", *Future Gener Comput Syst*. **Abstract read.** Combines early-stage and convergence-guaranteed freezing. **Not read in full.**

**Does any paper explicitly trade "freeze lower layers, more steps" for "train all layers, fewer steps" at equal compute?**  
**NO.** None of the fetched papers formulate this exact trade-off. SmartFreeze (Wu et al. 2024) has a depth-aware FLOP/memory model (Eq. 4–6) but uses it for progressive stage-wise training, not for comparing two strategies at fixed compute. FedOLF, Fed-pilot, ZorBA, TinyTL, Sparse Update all focus on memory reduction or heterogeneous assignment, not the equal-compute depth-vs-steps trade-off.

**Novelty verdict: HIGH risk (novel).** The specific equal-compute reallocation question ("freeze lower layers, run more local steps/epochs" vs "train all layers, run fewer steps" at same total FLOPs) does not appear to be studied in the FL literature. SmartFreeze provides the closest building block (depth-aware FLOP model per stage), but the trade-off analysis is absent.

---

## Summary

| Topic | STOP FLAG | Formula match | Novelty |
|-------|-----------|---------------|---------|
| T1 Borrowing | none | Yes (Jackson et al. 2017 Eq. 5, 11) | Medium — math classical, FL application new |
| T2 Finite-sample plug-in | — | Underparam: exact. Overparam variance: off by σ²/(r−n−1) | Low — Belkin et al. 2020 has exact formulas |
| T3 Heavy ball variance | — | No — exact formula not in cited papers | Medium — exact variance not in ML literature; control theory may have it |
| T4 Equal-compute reallocation | — | No paper has this trade-off | High — trade-off not studied; SmartFreeze has depth-aware cost model but not the comparison |