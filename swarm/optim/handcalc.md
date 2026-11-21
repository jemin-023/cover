# Hand calculations behind `REPORT.md` (no code run; every number below was worked by hand)

All numbers here are hand arithmetic, rounded to 2–3 significant figures. They are **predictions to be checked**, not
measurements. The preregistered checks Q1–Q3 in `REPORT.md` §6 recompute the exact ones.

Constants (GPT-2 law, `ALGO_AS_CODED.md` + addendum): s = (40,20,10,4,2), p = (1,.9,.8,.6,.5),
q = (0,.05,.1,.3,.3), ρ = 0.703546. Weak laws: client 3 a ∈ {2,3} with P(3) = .8142; client 4 a ∈ {1,2} with
P(2) = .4071. Crash: a ← ⌊f a⌋, f ~ U(0,1). Local lr η_t = 0.2/(1 + t/20). qsim worlds: h = 0.6.

## H1. Expected gradient queries per round per coordinate (COVER allocation: every client trains both coordinates)

| client | E[a | present], after crash truncation | × p | rate r_k (queries/round) |
|---|---|---|---|---|
| 0 | 40 | 1 | 40 |
| 1 | .95·20 + .05·E⌊20f⌋ = 19 + .05·9.5 = 19.475 | .9 | 17.53 |
| 2 | .9·10 + .1·4.5 = 9.45 | .8 | 7.56 |
| 3 | .7·2.8142 + .3·(.8142·1 + .1858·.5) = 2.2421 | .6 | 1.345 |
| 4 | .7·1.4071 + .3·(.4071·.5) = 1.0460 | .5 | 0.523 |

E⌊mf⌋ = (m−1)/2 for integer m. Check against the addendum: P(report) of client 3 = .6(1 − .3(.8142/3 + .1858/2)) = .5344,
and of client 4 = .5(1 − .3(.4071/2 + .5929)) = .3805. Both match `ALGO_AS_CODED.md` addendum item 4.
By evaluation t, client k has made N_k(t) = r_k·t queries in expectation (rounds 0..t−1).

## H2. Sample floor (Theorem O4), per coordinate, averaged over t ∈ {25,30,35,40}

Per-client term T_k(t) = π_k² τ² σ² / (N_k τ² + σ²), with π_k = .2, σ² = s2 and τ² = t2 of the world. Then
floor = (1/(2h)) Σ_k mean_t T_k(t). The 1/(2h) factor is 0.833 for h = .6.

**X lower** (τ² = .9746, σ² = 1). The term is .03898/(.9746 N + 1).

| client | t=25 | 30 | 35 | 40 | mean |
|---|---|---|---|---|---|
| 4 (N = 13.1…20.9) | .002835 | .002393 | .002069 | .001823 | .002280 |
| 3 (N = 33.6…53.8) | .001155 | .000967 | .000831 | .000730 | .000921 |
| 2 | .000211 | .000176 | .000151 | .000132 | .000167 |
| 1 | 9.1e-5 | 7.6e-5 | 6.5e-5 | 5.7e-5 | 7.2e-5 |
| 0 | 4.0e-5 | 3.3e-5 | 2.9e-5 | 2.5e-5 | 3.2e-5 |

The sum is .003472, so the lower coordinate gives 0.833·.003472 = **.00289**.
The X top coordinate (τ² = .0385, σ² = .016) gives Σ ≈ 6.0e-5, i.e. 5e-5 after the factor.
The c-unknown correction (exact Gaussian, second term of O4(c)) gives (h/2)(Σπ(1−λ))²/Σ(A+B_k)⁻¹ ≈ 6e-5.
**X floor ≈ 0.0030.**

**H lower** (τ² = .2223, σ² = 1). Per-client means: .001896, .000851, .000165, .000072, .000032. The sum is .003016,
giving .00251. The top coordinate adds 5e-5 and the c-term adds 2.0e-4. **H floor ≈ 0.0028.**

**S1 lower** (τ² = .0126, σ² = 1). Per-client means: 4.15e-4, 3.26e-4, 1.25e-4, 6.3e-5, 3.0e-5. The sum is 9.59e-4,
giving 8.0e-4. The c-term is large here, because offsets are tiny and the common mean must be pooled. At t = 30:
- A = τ²/h² = .035 and B_k = σ²/(h² N_k) = (.00232, .00529, .01224, .0688, .177);
- λ_k = A/(A+B_k) = (.938, .869, .741, .337, .165), so Σπ(1−λ) = .39;
- Σ(A+B_k)⁻¹ = 87.1;
- c-term = .3·.39²/87.1 = 5.2e-4, and the mean over the evaluations is about 5.0e-4.

The top coordinate adds about 2e-5. **S1 floor ≈ 0.0013.**

Ratios, using qsim (D = 1) numbers from `08` §6 (COVER, EB-DFC) and `swarm/bayes/REPORT.md` (Prop W R=10, D = 16; a
cross-setting comparison):

| world | floor | tuned COVER | EB-DFC | Prop W R=10 | COVER/floor | EB-DFC/floor | Prop W/floor |
|---|---|---|---|---|---|---|---|
| X | .0030 | .0144 | .0058 | ≈.0053 | 4.8 | 1.9 | 1.8 |
| H | .0028 | .0062 | .0052 | ≈.0046 | 2.2 | 1.9 | 1.6 |
| S1 | .0013 | .0040 | .0043 | ≈.0022 | 3.1 | 3.3 | 1.7 |

## H3. Local-run efficiency n_eff(a,x) = (Σ_{i<a} u^i)² / Σ_{i<a} u^{2i}, u = 1 − x (Prop O2)

Closed form: n_eff = (2−x)(1−r)/(x(1+r)) with r = u^a.

| a | x = .12 (t=0): r | n_eff | x = .045 (eval window): r | n_eff | φ_a(.045) = (1−r)/(a x) |
|---|---|---|---|---|---|
| 40 | .0060 | 15.5 | .1585 | 31.6 | .468 |
| 20 | .0775 | 13.4 | .398 | 18.7 | .669 |
| 10 | .2785 | 8.84 | .631 | 9.83 | .820 |
| 3 | .6815 | 2.97 | .871 | 2.99 | .956 |
| 2 | .7744 | 1.99 | .912 | 1.998 | .978 |
| 1 | – | 1 | – | 1 | 1 |

Saturation cap (2−x)/x: 15.7 at x = .12 and 43.4 at x = .045.

## H4. Noise efficiency of aggregation rules under exact DFC (all five present, x = .045, client 3 at a = 3, client 4 at a ≈ 1.5 with n_eff 1.5, φ .99)

- BLUE variance (σ² units) = 1/Σ n_eff = 1/(31.6 + 18.7 + 9.83 + 2.99 + 1.5) = 1/64.6 = .0155.
- **COVER (π on raw y)**: the coefficient on the de-filtered report is ∝ φ_k. Variance = Σφ²/n_eff / (Σφ)²
  = (.0069 + .0239 + .0684 + .306 + .653)/(3.89)² = 1.058/15.1 = .070, so efficiency is .0155/.070 = **.22**.
- **π on de-filtered reports**: variance = (1/25)Σ 1/n_eff = (1/25)(.032 + .053 + .102 + .334 + .667) = .0475, so
  efficiency is .33.
- **Sample weights on raw y (∝ a_k)**: efficiency ≥ 8/9 by Cor. O2b.

## H5. Mean-fixed-point weights at the eval window (x ≈ .045), GPT-2 law

- ν = (.298, .256, .217, .136, .093) (from `08`).
- ν_kφ̄_k = (.140, .172, .178, .131, .092), with sum .713.
- Normalised: ν̃ = (.196, .241, .250, .184, .129), so ν̃ − π = (−.004, .041, .050, −.016, −.071) and ‖ν̃ − π‖² = .0095.
- For comparison, ‖ν − π‖² = .0285, and at x = .12 COVER's ω = (.12, .20, .26, .24, .18) gives ‖ω − π‖² = .0120.

**EB-DFC memory-bias term (O3)** in X, with m_k ≈ V_k ≈ σ²/(number of z reports by t = 30) ≈ (1/30, 1/27, 1/24, 1/15, 1/11):
- Σ(ν̃−π)²m_k = .0017/27 + .0025/24 + .00026/15 + .0050/11 ≈ 6.3e-4.
- Divided by 2h, this gives about **5e-4** in F (≈ 9 % of EB-DFC's 0.0058).

**Un-filtered COVER (O8)**, X lower block: T1b gives a fixed-point excess of τ²/(2h)·.0285 = .97/1.2·.0285 = **.023**.
COVER's own tilt term is .97/1.2·(.0095 … .0120) = .0077 … .0097. Un-filtering alone therefore multiplies COVER's
fixed-point tilt by 2.4–3×.

## H6. Effective horizon of the tuned heavy ball (to read Prop W's R)

At the tuned point (η_s, β) = (.075, .5), with τ_eff = 15.2 and h = .6, the per-round gain is
G_t = η_s η_t τ_eff h M_t, with M_t ≈ (π-mean of φ over reporters):

| t | η_t | M_t | G_t | R_HB = (1−β)(2(1+β)−G)/(G(1+β)) |
|---|---|---|---|---|
| 0 | .2 | .62 | .085 | 11 |
| 10 | .133 | .70 | .064 | 15 |
| 20 | .10 | .75 | .051 | 19 |
| 30 | .08 | .78 | .043 | 23 |

The effective samples of client k inside the horizon are P_k·R_HB·n_eff,k. For client 4 (P = .38) at t = 30 that is
.38·23·1.4 ≈ 12 samples. A Prop-W horizon R that multiplies s²/a_k (no participation factor) should therefore be about
.38·23 ≈ 9 for the weak clients that dominate the trade-off. This matches the bayes agent's hand-picked R = 10. At
h = .2, G is 3× smaller, so R_HB is about 3× larger and R = 10 is too short. That matches the measured 4–8 % loss at
h = .2.

## H7. Error budget of EB-DFC in X (hand estimate, used for the PA prediction)

| part | estimate | share of .0058 |
|---|---|---|
| report noise under π weights (server horizon ≈ 23 rounds) | ≈ .0032 | ≈ 55 % |
| transient (θ₀ = 0; Σ G/(1−β) ≈ 3.0 by t = 25 → e^{-6}·1.9·.3 ...; mean over evaluations) | ≈ .0006 | ≈ 10 % |
| memory bias (H5) | ≈ .0005 | ≈ 9 % |
| rest (top coordinate, participation-induced variance, renormalisation in small reporter sets) | ≈ .0015 | ≈ 26 % |

PA effect:
- The noise term is multiplied by R_HB·mean_t(1/W_t), with W_t = t − t₀. For t₀ = 3 that factor is about
  23·.0352 = .81; for an effective horizon of 20.6 rounds it is .72.
- The transient goes to about 0.
- The boundary term adds back up to about +5 %.

So the predicted change on X is −(.55·(.19….28) + .10 − .05), i.e. **−15 % to −20 %**. The quoted range of −10 % to
−30 % widens this for the roughness of the budget.
