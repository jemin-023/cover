# Optimizer theory for COVER / EB-DFC — statements and line-by-line proofs

Session 2026-11-21 (optimizer track). Each claim carries one tag:
- **PROVEN (self-checked)**: a full proof below, plus a hand special case worked in §S of `REPORT.md`, plus a
  numerical check (script named).
- **CONJECTURED**.
- **REFUTED**.

No external referee was used (project-lead instruction). The lead will check every PROVEN claim independently.

## 0. Model and notation (used by every statement; each assumption is cited by its label where it is used)

- **(M1) Quadratic clients, common curvature.** F_k(θ) = ½(θ − θ_k)ᵀH(θ − θ_k), H ≻ 0 symmetric, eigenpairs
  (h_i, u_i). F_π = Σ_k π_k F_k, so θ* = Σ_k π_k θ_k and F_π(θ) − F_π* = ½(θ − θ*)ᵀH(θ − θ*).
- **(M2) Local SGD.** Client k runs a_k steps x_{j+1} = x_j − η_k(∇F_k(x_j) − v_k + ξ_j) from x_0 = θ. The ξ_j are
  zero-mean, independent of everything else, with covariance σ²I (scalar case: variance σ²). v_k is the correction
  sent by the server (v_k = 0 for COVER). The report is y_k = (θ − x_{a_k})/(η_k a_k).
- **(M3) Round metadata.** The executed step counts a_k ∈ {0,1,…} are independent across rounds, and independent of
  θ and of the noise. Client k reports iff a_k > 0. R is the reporter set.
- **(M4) Server.** g = τ Σ_{k∈R} c_k y_k with coefficients c_k ≥ 0 that are functions of the round metadata. Heavy ball:
  m_{t+1} = βm_t − η_t g_t, θ_{t+1} = θ_t + η^{srv} m_{t+1}, m_0 = 0. COVER: c_k = π_k/π(R), with π(R) = Σ_{j∈R}π_j.
  Notation (fixed throughout): η^{srv} is the constant *server* rate; η_t (or η_s at round s) is the *local* rate of
  round t, which also scales g in the momentum update.
- **Exact DFC.** v_k = v_k* := H(θ* − θ_k) (equivalently 08's gauge-free form δ_k − Σ_jπ_jδ_j).
- **Filter.** For x ∈ (0, 2) and u = 1 − x, define S_a(x) = Σ_{i<a} u^i, Q_a(x) = Σ_{i<a} u^{2i} and
  φ_a(x) = S_a(x)/a = (1 − u^a)/(a x).
  - The identity S_a = (1 − u^a)/x holds because Σ_{i<a} u^i = (1 − u^a)/(1 − u) and 1 − u = x.
- Functions of H (φ_a(ηH), etc.) are defined through the eigenbasis. Every operator below that is built from H is
  diagonal in the basis u_i, so all statements may be read per eigen-direction with the scalars h = h_i and x = ηh_i.

**Lemma 0 (unrolled local run).** Under (M1), (M2), for one client with constant η:
θ − x_a = (I − (I − ηH)^a)(θ − θ_k − H⁻¹v_k) + η Σ_{j<a} (I − ηH)^{a−1−j} ξ_j.

*Proof.*
1. The corrected gradient is ∇F_k(x) − v_k = H(x − θ_k) − v_k = H(x − θ̃_k), with θ̃_k := θ_k + H⁻¹v_k (by (M1)).
2. Let e_j = x_j − θ̃_k. Step (M2) gives e_{j+1} = e_j − η(He_j + ξ_j) = (I − ηH)e_j − ηξ_j.
3. Induction on j gives e_a = (I − ηH)^a e_0 − η Σ_{j<a}(I − ηH)^{a−1−j} ξ_j.
4. θ − x_a = e_0 − e_a, since x_0 = θ.
5. Substitute 3 into 4: θ − x_a = (I − (I − ηH)^a)e_0 + η Σ_{j<a}(I−ηH)^{a−1−j}ξ_j, with e_0 = θ − θ̃_k. ∎

*Lean status.* Step 3 only, in the scalar (one eigen-direction) form: [Lean: `Audit.Extra.unroll`: e_{j+1} = u e_j − ηξ_j ⇒ e_a = u^a e_0 − ηΣ_{j<a}u^{a−1−j}ξ_j]. Steps 1, 2, 4, 5 and the matrix form are hand-checked [derived, Lean pending].

**Corollary 0a.** Per eigen-direction (scalar h, x = ηh), using I − (I−ηH)^a → 1 − u^a = x S_a:
- E[y_k | θ] = (1 − u^a)(θ − θ̃_k)/(ηa) = φ_a(x) h (θ − θ̃_k);
- under exact DFC, θ̃_k = θ_k + H⁻¹H(θ* − θ_k) = θ*, so E[y_k|θ] = φ_{a_k}(x) h (θ − θ*).

---

## O1. Gain freedom under exact DFC — PROVEN (self-checked)

**Statement.** Assume (M1)–(M4) and exact DFC. Let client k use any local rate η_k > 0, any step law, and let the server
use any coefficients c_k ≥ 0 (functions of the round metadata) such that the mean gain operator
𝓜 := E[Σ_{k∈R} c_k φ_{a_k}(η_k H)] is ≻ 0. Then:
- (i) the mean dynamics of θ_t have the unique fixed point θ*, for every choice of (c_k), (η_k) and step laws;
- (ii) (general smooth F_k, heterogeneous curvature) if θ° satisfies ∇F_π(θ°) = 0 and the corrections equal
  v_k = ∇F_k(θ°) − ∇F_π(θ°), then θ° is a fixed point of the noiseless dynamics for any c_k ≥ 0, any η_k and any a_k.

*Proof of (i).*
1. By Cor. 0a, applied with η = η_k under exact DFC: E[y_k | θ, a_k] = φ_{a_k}(η_k H)H(θ − θ*).
2. By (M3), the coefficients c_k and a_k are independent of θ. Hence E[g | θ] = τ E[Σ_R c_k φ_{a_k}(η_kH)] H(θ − θ*)
   = τ𝓜H(θ − θ*).
3. Taking expectations of the heavy-ball recursion (M4), which is linear in (θ, m), gives a linear recursion for
   (Eθ_t, Em_t) whose forcing term is −η_t τ𝓜H(Eθ_t − θ*).
4. A fixed point requires Em = βEm − η_t τ𝓜H(Eθ − θ*) and Eθ = Eθ + η^{srv} Em.
5. The second equation gives Em = 0. The first then gives 𝓜H(Eθ − θ*) = 0.
6. 𝓜 ≻ 0 by assumption and H ≻ 0 by (M1). Both are diagonal in the same basis, so 𝓜H ≻ 0 and Eθ = θ*. ∎

*Proof of (ii).*
1. At x = θ°, the corrected local gradient is ∇F_k(θ°) − v_k = ∇F_π(θ°) = 0.
2. With no noise, every local step from x_0 = θ° leaves x_j = θ° (induction on j using 1).
3. Hence y_k = 0 for every k, whatever c_k, η_k and a_k are, so g = 0 and m stays 0 (if m = 0 at θ°).
4. So θ° is a fixed point. ∎

*Remark.* (i) contains T2 and T4 of `08` (normalised weights) as special cases, and extends them to unnormalised
gains, per-client learning rates and operator-valued coefficients. It is the formal reason the weights, local rates
and step counts are **variance-only knobs** under DFC.

---

## O2. Efficiency of a local run as a gradient estimator — PROVEN (self-checked; numerically `verify.py` V1)

**Statement.** Assume (M1), (M2), exact DFC, scalar direction (h, x = ηh ∈ (0,2)). Define the de-filtered report
ĝ_k := y_k/φ_{a}(x). Then:
- E ĝ_k = h(θ − θ*);
- Var ĝ_k = σ²/n_eff(a,x), with n_eff(a,x) = S_a(x)²/Q_a(x) (Kish's effective sample size of the weights u^i).

Properties:
- (a) n_eff(1,x) = 1;
- (b) n_eff ≤ a, with equality iff a = 1 (for x ∈ (0,2));
- (c) for x ∈ (0,1], n_eff(a,x) = (2−x)(1−u^a)/(x(1+u^a)) ≤ (2−x)/x (the saturation cap). The closed form holds for all
  x ∈ (0,2), but the cap does **not** extend to x ∈ (1,2) in general: there u = 1−x < 0 and
  n_eff − (2−x)/x = −2(2−x)u^a/(x(1+u^a)), so for x ∈ (1,2), a ≥ 1: **n_eff > (2−x)/x iff a is odd**; for even a the cap
  holds (strictly). (Corrected 2026-11-25, review item A11: an earlier wording said the cap fails for every
  x ∈ (1,2). Example x = 1.5: a = 3 gives 3/7 > 1/3, a = 2 gives 0.20 and a = 4 gives 0.29, both < 1/3.)

*Lean status.* [Lean: `Audit.Optim.neff_closed`, `neff_cap` (c, x ≤ 1); `Audit.ReviewOptim.neff_one` (a);
`Audit.Optim.neff_le`, `ReviewOptim.neff_eq_iff`, `neff_lt` (b, including the equality case a = 1);
`ReviewOptim.neff_sub_cap`, `cap_fails_iff_odd`, `cap_holds_of_even` (cap for x ∈ (1,2))]. Steps 1–5 (variance of the
de-filtered report: Lemma 0, Cor. 0a, independence of ξ_j) are probabilistic and **not in Lean**
[derived, Lean pending]; the Lean content starts at the definition n_eff := S_a²/Q_a.

*Proof.*
1. Cor. 0a: E y_k = φ_a(x)h(θ − θ*), so E ĝ_k = h(θ − θ*).
2. Lemma 0, scalar form: the noise part of θ − x_a is ηΣ_{j<a}u^{a−1−j}ξ_j. Its variance is η²σ²Σ_{i<a}u^{2i} = η²σ²Q_a
   (independent ξ_j, by (M2)).
3. Since y = (θ − x_a)/(ηa), the noise variance of y is σ²Q_a/a².
4. Dividing by φ_a = S_a/a, the noise variance of ĝ is (σ²Q_a/a²)·(a²/S_a²) = σ²Q_a/S_a².
5. Hence n_eff = S_a²/Q_a.
6. (a): S_1 = Q_1 = 1.
7. (b): Cauchy–Schwarz gives (Σ_{i<a} u^i·1)² ≤ (Σ_{i<a} u^{2i})·a, so S_a² ≤ aQ_a. Equality holds iff the u^i are all
   equal, i.e. u = 1 (excluded, since x > 0) or a = 1.
8. (c): S_a = (1−u^a)/(1−u) and Q_a = (1−u^{2a})/(1−u²) (geometric sums; u² ≠ 1 for x ∈ (0,2)).
9. S_a²/Q_a = (1−u^a)²(1−u²)/((1−u)²(1−u^{2a})) = (1−u^a)(1+u)/((1−u)(1+u^a)), using 1−u^{2a} = (1−u^a)(1+u^a) and
   1−u² = (1−u)(1+u).
10. With 1−u = x and 1+u = 2−x: n_eff = (2−x)(1−u^a)/(x(1+u^a)).
11. For u ∈ [0,1), 0 < (1−u^a)/(1+u^a) ≤ 1, so n_eff ≤ (2−x)/x. ∎

**Corollary O2b (sample weights are ≥ 8/9-efficient under exact DFC) — PROVEN (self-checked; `verify.py` V2: worst 0.916).**
[Lean: `Audit.ReviewOptim.O2b_efficiency` states the final claim ε = (Σq)²/(Σp·Σq²/p) ≥ 8/9 for p_k = n_eff,k/σ²,
q_k = S_k, any finite nonempty reporter set, any a_k ≥ 1, common x ∈ (0,1], σ² > 0; it assembles `Optim.kantorovich`,
`Optim.eight_ninths` and `Optim.Q_div_S_bounds`. Step 7's "Q_a/S_a decreases in a" is `ReviewOptim.Q_div_S_antitone`.
Steps 3–4 (the BLUE variance 1/Σp and the variance of the q-weighted mean, i.e. the *meaning* of ε as a variance
ratio for independent unbiased ĝ_k) are probabilistic and **not in Lean**: [derived, Lean pending]. Lean takes ε as the
displayed ratio.]

**Statement.** In one round, with reporters k = 1..n all at the same x ∈ (0,1], aggregate the raw reports with
coefficients ∝ a_k (equivalently, sum the raw deltas θ − x_end). The resulting unbiased estimate of h(θ − θ*), after
the common rescaling 1/Σ_k S_k, has variance at most (9/8)× that of the best linear unbiased combination of the
ĝ_k. This holds for every set of step counts.

*Proof.*
1. Σ_k a_k y_k = Σ_k a_kφ_k ĝ_k = Σ_k S_k ĝ_k, since a_kφ_k = S_k. So the coefficient on ĝ_k is q_k = S_k.
2. Precisions p_k = 1/Var ĝ_k = n_eff,k/σ² = S_k²/(σ²Q_k) (O2).
3. The BLUE of a common mean from independent unbiased ĝ_k has variance 1/Σp_k.
4. The q-weighted mean Σq_kĝ_k/Σq_k has variance Σ(q_k²/p_k)/(Σq_k)².
5. Efficiency ε = (1/Σp)/(Σ(q²/p)/(Σq)²) = (Σq)²/(Σp · Σq²/p).
6. Write q_k = p_k t_k with t_k = q_k/p_k = σ²Q_k/S_k. Then ε = (Σp_kt_k)²/(Σp_k · Σp_kt_k²).
7. Bounds on Q_k/S_k:
   - it equals 1 at a = 1;
   - Q_a/S_a = Σu^{2i}/Σu^i is a weighted mean of u^i (weights u^i) over i < a, so it lies in (0, 1] and decreases
     as a grows (adding a smaller u^a). (Lean uses the closed form Q_a/S_a = (1+u^a)/(2−x), `Optim.Q_div_S`; the
     bounds and the monotonicity then follow for u ∈ [0,1).)
   - its limit as a → ∞ is (1−u)/(1−u²) = 1/(1+u).

   So t_k ∈ [σ²/(1+u), σ²], and max t/min t ≤ 1+u ≤ 2.
8. Kantorovich (Pólya–Szegő) inequality: for positive p and t ∈ [m, M], (Σpt)²/(Σp·Σpt²) ≥ 4mM/(m+M)².
9. With M/m = 1+u =: κ ≤ 2: 4κ/(1+κ)² is decreasing in κ ≥ 1, so ε ≥ 4·2/9 = 8/9. ∎

*Remark (COVER's own efficiency).* COVER's coefficients on ĝ_k are ∝ π_kφ_k. Then t_k ∝ φ_kQ_k/S_k² ranges over a
factor of about 67 at x = .045 (from a = 1 to a = 40; 75 at x = .12; `audit/numeric_checks_1.py`), and the efficiency is .22 with all five clients present
(`handcalc.md` H4). This is a variance statement only. Under COVER (no DFC), changing the coefficients moves the fixed
point (T1/T1c). Under EB-DFC with estimated corrections, it moves the memory-error exposure (O3).

---

## O3. Gauge identity for correction errors — PROVEN (self-checked; `verify_o3b.py`: 6/6 within 1–2 se; `verify.py` V3: 3 more cases, two exact, gpt2 x = .12 single chain 22 % off; that instance was not re-run, but the x = .12 setting is re-checked with 8 chains on three fresh draws in `verify_o3b.py`)

**Statement.** Assume (M1)–(M4), common η, and frozen corrections v_k = v_k* + ε_k with Σ_kπ_kε_k = 0. The gauge
holds for every EB-DFC correction v_k = λ_kδ̂_k − Σ_jπ_jλ_jδ̂_j, because v* has the same form with λ = 1 and exact δ.
Define:
- 𝓝_k := E[1{k∈R} c_k φ_{a_k}(ηH)];
- 𝓜 = Σ_k𝓝_k ≻ 0;
- the effective weights ν̃_k := 𝓜⁻¹𝓝_k (Σ_kν̃_k = I).

Then:
- (i) the mean fixed point satisfies H(θ° − θ*) = Σ_k ν̃_k ε_k = Σ_k (ν̃_k − π_k) e_k for any vectors e_k with
  ε_k = e_k − Σ_jπ_je_j. For EB-DFC, e_k = λ_kδ̂_k − δ_k.
- (ii) If the e_k are independent across k, mean zero, with covariance diag(m_{k,i}) in the eigenbasis, then
  E[F_π(θ°) − F*] = Σ_i (1/(2h_i)) Σ_k (ν̃_k(h_i) − π_k)² m_{k,i}.
- (iii) Special cases:
  - λ ≡ 0 gives ε_k = −v_k* and reproduces T1/T1b of `08`;
  - e ≡ 0 reproduces T2.

*Proof.*
1. Corrected optimum (Lemma 0, step 1): θ̃_k = θ_k + H⁻¹v_k = θ_k + H⁻¹v_k* + H⁻¹ε_k = θ* + H⁻¹ε_k, since
   θ_k + H⁻¹H(θ* − θ_k) = θ*.
2. Cor. 0a: E[y_k|θ, a_k] = φ_{a_k}(ηH)H(θ − θ̃_k) = φ_{a_k}(ηH)(H(θ − θ*) − ε_k).
3. Mean aggregate (independence (M3)): E[g|θ] = τ Σ_k 𝓝_k(H(θ − θ*) − ε_k) = τ(𝓜H(θ − θ*) − Σ_k𝓝_kε_k).
4. As in O1 steps 3–5, the mean fixed point has Em = 0 and E[g|θ°] = 0.
5. So 𝓜H(θ° − θ*) = Σ_k𝓝_kε_k. Multiply by 𝓜⁻¹: H(θ° − θ*) = Σ_kν̃_kε_k.
6. Substitute ε_k = e_k − Σ_jπ_je_j: Σ_kν̃_kε_k = Σ_kν̃_ke_k − (Σ_kν̃_k)Σ_jπ_je_j = Σ_kν̃_ke_k − Σ_jπ_je_j
   = Σ_k(ν̃_k − π_k)e_k, using Σ_kν̃_k = I.
7. (ii): per eigen-direction, F_π(θ°) − F* = ½h(θ° − θ*)² = (1/(2h))(Σ_k(ν̃_k − π_k)e_k)².
8. Taking expectations with independent mean-zero e_k removes the cross terms, leaving (1/(2h))Σ_k(ν̃_k − π_k)²m_k.
9. (iii):
   - λ = 0 gives v_k = 0, i.e. ε_k = −v_k*, and θ° = θ* − H⁻¹Σν̃_kv_k* = Σν̃_kθ_k, which is T1;
   - with v_k* = H(θ* − θ_k) and Var θ_k = τ²/h², step 8 gives T1b's τ²/(2h)‖ν̃ − π‖² (here e_k = −δ_k).
   - e = 0 gives θ° = θ*, which is T2. ∎

*Remarks.*
- (1) A common error component (from the shared estimate ĉ_t of 08's memory) cancels exactly when the λ_k are equal,
  because Σ_k(ν̃_k − π_k) = 0.
- (2) **Consequence for weights.** T4 decoupling has a price that is quadratic in the effective-weight deviation:
  moving ν̃ away from π exposes the memory errors with coefficients (ν̃_k − π_k)². This is the bias term of Prop W in
  `swarm/bayes/REPORT.md`, now derived from the dynamics with per-client m_k = (1−λ_k)²τ² + λ_k²V_k. It also gives a
  first-principles reason for π-anchoring.
- (3) Lemma T3's per-client λ* minimises each m_k separately, so it remains optimal for the fixed-point excess
  whatever the (ν̃ − π) factors are.

---

## O4. Sample floor — PROVEN (self-checked; `floor.py`: oracle-Bayes MC .00311/.00281/.00131 ≥ closed form .00298/.00273/.00131)

**Statement.** Model (Gaussian M0):
- common, known, diagonal H;
- θ_k = c + o_k, with o_k iid N(0, diag(τ_i²/h_i²)) and c ~ N(0, diag(C_{0,i})) independent of o;
- every gradient query by client k at any point x (chosen using any past information and independent randomness)
  returns H(x − θ_k) + ξ, with ξ ~ N(0, diag σ_i²) independent of everything before it.

Let N_{k,i} be the number of client-k queries on coordinate i before evaluation time. Assume the N_{k,i} depend only
on randomness independent of (c, o, ξ), as with participation, step and crash laws. Then for every estimator θ̂
measurable w.r.t. the queries and their answers (in particular any server output, which sees less):

E[F_π(θ̂) − F*] ≥ Σ_i (h_i/2) E[ Σ_k π_k² A_iB_{k,i}/(A_i + B_{k,i}) + (Σ_kπ_k(1−λ_{k,i}))² / (1/C_{0,i} + Σ_k 1/(A_i + B_{k,i})) ]

with A_i = τ_i²/h_i², B_{k,i} = σ_i²/(h_i² N_{k,i}) (B = ∞ if N = 0) and λ = A/(A+B). The bound is attained by the
posterior mean. Dropping the second (c-) term and applying Jensen gives the simpler lower bound
Σ_i (1/(2h_i)) Σ_k π_k² τ_i²σ_i²/(E[N_{k,i}]τ_i² + σ_i²).

*Proof.*
1. Coordinates decouple: H, the priors and the noise are all diagonal, so fix one coordinate i and drop the index.
2. Transformed answer: for a query at x with answer γ = h(x − θ_k) + ξ, the quantity ζ := x − γ/h = θ_k − ξ/h. Given θ_k
   and the past, it is distributed N(θ_k, σ²/h²), whatever x is.
3. Likelihood: the joint density of all answers factorises into terms N(ζ_j; θ_{k(j)}, σ²/h²) times the densities of
   the query choices. Those densities do not depend on (c, o) given the past answers (they use only past data and
   independent randomness).
4. So the posterior of (c, o) given all data equals the posterior under a fixed design with the same counts. Only the
   per-client sufficient statistics ȳ_k = mean of the ζ's of client k matter, with ȳ_k | θ_k ~ N(θ_k, B_k).
5. Given c, the θ_k are independent N(c, A), so θ_k | ȳ_k, c ~ N(c + λ_k(ȳ_k − c), λ_kB_k) (Gaussian conjugacy;
   λ_kB_k = AB_k/(A + B_k)).
6. Marginally ȳ_k | c ~ N(c, A + B_k), independent over k. So the posterior of c has precision
   1/C_0 + Σ_k 1/(A + B_k).
7. θ* = Σ_kπ_kθ_k (common H, M1). Given (ȳ, c), Var(θ*|ȳ,c) = Σ_kπ_k²λ_kB_k and E[θ*|ȳ,c] = Σπ_kλ_kȳ_k + cΣπ_k(1−λ_k).
8. Law of total variance: Var(θ*|ȳ) = Σπ_k²λ_kB_k + (Σπ_k(1−λ_k))²·Var(c|ȳ), using step 6 for Var(c|ȳ).
9. For any θ̂: E[½h(θ̂ − θ*)² | data] ≥ ½h·Var(θ*|data) (the posterior mean minimises the posterior squared error).
   Take the expectation over the data and the counts.
10. Simpler bound: drop the nonnegative second term. The function N ↦ AB/(A+B) = τ²σ²/(h²(Nτ² + σ²)) is convex in N,
    so by Jensen E[·] ≥ its value at E N. ∎

*Numbers (qsim worlds, h = .6, expected counts r_k t from `handcalc.md` H1, mean over t = 25…40; `floor.py`).*

| world | floor (closed form, expected counts) | exact Bayes risk (oracle MC) |
|---|---|---|
| X | 0.00298 | 0.00311 ± .00005 |
| H | 0.00273 | 0.00281 ± .00004 |
| S1 | 0.00131 | 0.00131 ± .00002 |

These hold for any server rule, any server optimizer and any local optimizer that uses COVER's sample allocation.

---

## O5. Averaging identity and Polyak-averaged deployment — PROVEN (self-checked; `verify.py` V5: residual ≤ 3e-16)

**Statement.** Per eigen-direction, suppose the server iterate error e_s = θ_s − θ* obeys, for every round s,
e_{s+1} − e_s = β(e_s − e_{s−1}) − G_s e_s − ζ_s (with e_{−1} := e_0), where G_s is any scalar sequence and ζ_s any
sequence. Then pathwise, for 1 ≤ t_0 ≤ t_1:

Σ_{s=t0}^{t1} G_s e_s = −Σ_{s=t0}^{t1} ζ_s − B,  with B = (e_{t1+1} − e_{t0}) − β(e_{t1} − e_{t0−1}).

Under exact DFC in M0, the recursion holds with:
- G_s = η_sη^{srv}τhM_s, where M_s = Σ_{R_s}c_kφ_{a_k}(η_sh);
- ζ_s = η_sη^{srv}τ n_s, where n_s = Σ_{R_s}c_k·(path noise of y_k), a martingale difference.

Consequences:
- (i) The G-weighted average ē_G = Σ G_se_s/ΣG_s equals −Σ_sη_sn_s/(hΣ_sη_sM_s) − B/ΣG_s. Its noise part does not
  depend on η^{srv} or β.
- (ii) The noise part has variance Σ_s η_s² E n_s² / (h Σ_s η_s M_s)² (if M_s is deterministic). With constant M and
  constant η, this is v̄/(h²M²W).
- (iii) With weights ∝ η_s instead of G_s (curvature-free), for any constant M̄,
  ē_η = −(Σζ_s + B)/(η^{srv}τhM̄Ση_s) − Σ_sη_s(M_s − M̄)e_s/(M̄Ση_s). This is exact; the last term is the cost of
  not knowing the realised gains.

*Proof.*
1. The heavy ball of (M4): θ_{s+1} − θ_s = η^{srv}m_{s+1} = βη^{srv}m_s − η^{srv}η_sg_s, and η^{srv}m_s = θ_s − θ_{s−1}
   for s ≥ 1 (and 0 = θ_0 − θ_{−1} for s = 0, since m_0 = 0).
2. Under exact DFC (Cor. 0a), g_s = τΣ_R c_k y_k = τhM_se_s + τn_s. Substituting into 1 gives the stated recursion
   with G_s and ζ_s as defined.
3. Sum the recursion over s = t0..t1.
   - The left side telescopes: Σ(e_{s+1} − e_s) = e_{t1+1} − e_{t0}.
   - The momentum term telescopes: βΣ(e_s − e_{s−1}) = β(e_{t1} − e_{t0−1}).
4. So e_{t1+1} − e_{t0} = β(e_{t1} − e_{t0−1}) − ΣG_se_s − Σζ_s. Rearranging gives the identity.
5. (i): divide by ΣG_s = η^{srv}τhΣη_sM_s and Σζ_s = η^{srv}τΣη_sn_s; the factor η^{srv}τ cancels in the noise part.
   β enters only through B.
6. (ii): the n_s are martingale differences (zero mean given the past, because the path noise is fresh and
   independent of (R_s, a_s) by (M2), (M3)). Their cross terms have zero expectation.
7. (iii): Σ_sη_sM̄e_s = Σ_sη_sM_se_s − Σ_sη_s(M_s − M̄)e_s, and Σ_sη_sM_se_s = ΣG_se_s/(η^{srv}τh). Substitute the
   identity and divide by M̄Ση_s. ∎

**Corollary O5a (what PA can and cannot do).**
- The deployed average changes neither the fixed point nor the bias of O3. It only averages the noise and the
  transient.
- DFC changes only the fixed point. The two act on orthogonal terms of the error decomposition, so their gains
  compose additively, to first order, in the excess.
- The boundary term B/ΣG_s shrinks as η^{srv} grows. Its numerator is O(√(stationary MSE)) = O(√η^{srv}) while
  ΣG_s ∝ η^{srv}. So under PA the server step should be **larger** than the plain-iterate optimum, up to the
  mean-square stability limit. This is the finite-T Polyak–Juditsky mechanism.

---

## O6. Prop W's horizon R from the server dynamics — PROVEN (self-checked; `verify.py` V6: four (G,β) cases within MC error)

**Statement (a), the heavy-ball horizon.** For e_{s+1} = (1+β−G)e_s − βe_{s−1} − ζ_s with constant G, iid ζ of
variance q, and a stable recursion, the stationary variance equals (q/G²)/R_HB with

R_HB = (1−β)(2(1+β) − G) / (G(1+β)).

Since q/G² is the variance of one round's gradient estimate in θ units, R_HB is the number of independent rounds the
plain heavy-ball iterate effectively averages. Special cases:
- β = 0 gives R = (2−G)/G;
- G = 1, β = 0 gives R = 1.

*Lean status (a).* [Lean: `Audit.Misc.ar2_variance` (Yule–Walker algebra), `Misc.hb_variance`, `Misc.RHB_form`,
and the corollary `Audit.ReviewOptim.hb_variance_RHB_of_yw`, which derives γ_0 = (q/G²)/R_HB from the Yule–Walker
equations for φ_1 = 1+β−G, φ_2 = −β, σ_ε² = q by substitution.] The Yule–Walker equations themselves (stationarity of the
AR(2)), the stability region and the Monte-Carlo check are **not in Lean**: [derived, Lean pending] / numerical (V6).

*Proof.*
1. Prop 7.5 of the submission (re-derived in `08` §1, row 5) gives the AR(2) stationary variance
   γ_0 = q(1+β)/(G(1−β)(2(1+β) − G)), with α h ≡ G.
2. (q/G²)/γ_0 = (q/G²)·G(1−β)(2(1+β)−G)/(q(1+β)) = (1−β)(2(1+β)−G)/(G(1+β)).
3. Check β = 0 directly: e' = (1−G)e − ζ has stationary variance q/(1 − (1−G)²) = q/(G(2−G)), so
   R = (q/G²)·G(2−G)/q = (2−G)/G. This matches step 2 at β = 0. ∎

**Statement (b), the dynamics-derived Prop W.** Take one eigen-direction under PA with G-weights, frozen correction
errors (as in O3) and the window [t0, t1]. Define the realised effective weights
ω_k := Σ_s η_s1{k∈R_s}c_{k,s}φ_{k,s} / Σ_s η_sM_s. Then:

1. Σ_kω_k = 1, and hē_G = Σ_k(ω_k − π_k)e_k − Σ_sη_sn_s/Σ_sη_sM_s − hB/ΣG_s, pathwise.
2. If client k's per-report effective weight is spread evenly over its reports and the report noises are independent,
   the noise term has variance Σ_kω_k²σ²/N_k. Here N_k = Σ over k's reports in the window of n_eff(a, x), the
   effective samples of client k in the window.
3. Hence, conditional on participation and with e_k independent (variance m_k), mean zero and independent of the
   noise, the deployed MSE in h·θ units is
   Σ_k(ω_k − π_k)²m_k + Σ_kω_k²σ²/N_k + (boundary terms).
4. Over Σω = 1, this objective is minimised by ω_k = (π_km_k + μ/2)/(m_k + σ²/N_k), with μ fixed by Σω = 1.

So Prop W's s²/(a_kR) is σ²/N_k. The correct horizon for client k is its expected number of effective samples in the
averaging window, N_k ≈ P_k·W·E[n_eff,k] under PA, or P_k·R_HB·E[n_eff,k] for the plain heavy-ball iterate. Its two
corrections to a single R are the participation factor P_k and saturation (n_eff < a).

*Proof.*
1. As in O5, with the O3 forcing: g_s = τΣ_R c_kφ_k(he_s − ε_k) + τn_s, so the recursion of O5 holds with the extra
   forcing +η^{srv}η_sτΣ_R c_kφ_kε_k. Summing gives ΣG_se_s = Σ_sη^{srv}η_sτΣ_R c_kφ_kε_k − Σζ_s − B.
2. Divide by ΣG_s = η^{srv}τhΣη_sM_s: hē_G = Σ_kω_kε_k − Σ_sη_sn_s/Ση_sM_s − hB/ΣG_s.
3. Σ_kω_k = Σ_sη_sΣ_R c_kφ_k/Σ_sη_sM_s = 1, because M_s = Σ_R c_kφ_k.
4. Gauge (as in O3, step 6): Σ_kω_kε_k = Σ_k(ω_k − π_k)e_k.
5. Noise: n_s = Σ_R c_k φ_k ν_{k,s}, where ν_{k,s} is the de-filtered noise of k's report, with variance σ²/n_eff
   (O2). So Σ_sη_sn_s/Ση_sM_s = Σ_k Σ_{s: k∈R_s} (η_sc_{k,s}φ_{k,s}/Ση_sM_s) ν_{k,s}.
6. If client k's per-report weights η_sc_{k,s}φ_{k,s}/Ση_sM_s are proportional to n_eff of that report, they equal
   ω_k·n_eff,s/N_k (they sum to ω_k).
7. The variance of client k's term is then Σ_s ω_k²n_eff,s²/N_k²·σ²/n_eff,s = ω_k²σ²/N_k. Independence across k
   and s adds these up.
8. The cross term between Σ(ω−π)e and the noise vanishes by independence and zero means.
9. Lagrangian: L = Σ(ω_k−π_k)²m_k + Σω_k²v_k − μ(Σω_k − 1), with v_k = σ²/N_k.
   ∂/∂ω_k: 2(ω_k−π_k)m_k + 2ω_kv_k − μ = 0, so ω_k = (π_km_k + μ/2)/(m_k + v_k).
   L is strictly convex when m_k + v_k > 0, so this is the minimiser. ∎

*Lean status (b).* [Lean: `Audit.ReviewOptim.propW_mu_exists` (a μ with Σω = 1 exists, ι nonempty, m_k+v_k > 0),
`propW_obj_sub` (identity obj(w) − obj(ω) = Σ(m_k+v_k)(w_k−ω_k)² for every w with Σw = 1), `propW_minimiser`
(ω minimises the objective over {Σw = 1} and is the unique minimiser); `Misc.propW_kkt` (stationarity). Completing the
square, no differentiation needed.] The reduction of the deployed MSE to this objective (statement items 1–3: variance of
the noise term, independence, cross terms) is probabilistic and **not in Lean**: [derived, Lean pending]. Part (c)
(capped weights): [Lean: `Audit.Fixes1.a13_optimal` and companions].

*Calibration check (handcalc H6).* At the bayes tuned point, R_HB rises from 11 (t = 0) to 23 (t = 30), and the weak
clients' effective factor P_k·R_HB is about 9 at the evaluation window. This is consistent with the hand-picked R = 10
being best. At h = .2, R_HB is 3× larger, which explains why the fixed R = 10 loses 4–8 % there (bayes caveat 2).

**Statement (c), capped weights (fairness).** Add the box constraints 0 ≤ ω_k ≤ κ (non-negativity is part of the
constraint set here; it is not implied by (b)), and assume m_k + v_k > 0 for all k and feasibility Kκ ≥ 1. KKT for
this separable strictly convex QP with one equality constraint and box constraints gives
ω_k = min(κ, max(0, (π_km_k + μ/2)/(m_k + v_k))), with μ any root of Σ_kω_k(μ) = 1.
- Existence of a root: Σω(μ) is continuous and nondecreasing, equals 0 for μ small enough and Kκ ≥ 1 for μ large
  enough.
- μ need not be unique (Σω(μ) can be flat at level 1), but ω is: on a flat stretch every ω_k(μ) is nondecreasing
  and their sum is constant, so each ω_k is constant there. (Uniqueness of ω also follows from strict convexity.)

Proof: standard water-filling. Each ω_k(μ) minimises its own term of the Lagrangian over [0, κ]; because the
unconstrained per-coordinate minimiser is affine increasing in μ, the clipped value is the box-constrained minimiser,
and the KKT conditions with multiplier μ hold at a root. — PROVEN (self-checked; hypotheses completed 2026-11-22,
audit A13).

---

## O7. Per-client learning rates or local momentum cannot remove the curvature tilt — REFUTES direction 4a (PROVEN, self-checked)

**Statement.** In COVER (no correction) under (M1)–(M4), let client k use any deterministic local first-order linear
method of a_k steps (plain SGD with any rate η_k, or heavy-ball/Nesterov local momentum). The mean report is then
P_k(H)(θ − θ_k) with P_k a polynomial in H. If two clients with different maximal step counts have fixed-point weights
ω_k(h)/ω_j(h) constant on an interval of curvatures, the polynomials must be proportional. This is impossible when
their degrees differ. In particular, no choice of (η_k) equalises s_kφ_{s_k}(η_kh) (or φ_{s_k}(η_kh)) on an interval
for s_k ≠ s_j.

*Proof.*
1. Each local step multiplies the error by a matrix that is affine in H: (I − ηH), or, with momentum, a 2×2 block
   companion matrix whose entries are affine in H.
2. Hence after a steps, θ − E x_a = P(H)(θ − θ_k) with P a polynomial in H of degree ≤ a.
3. The degree is exactly a (per eigen-direction h, error e_j := E x_j − θ_k, e_0 = e_{−1} = θ − θ_k, P = 1 − e_a/e_0):
   - plain SGD: e_{j+1} = (1 − ηh)e_j, so P(h) = 1 − (1 − ηh)^a, leading coefficient −(−η)^a ≠ 0;
   - heavy ball: e_{j+1} = (1 + β − ηh)e_j − βe_{j−1}. By induction e_j/e_0 has degree j with leading coefficient
     (−η)^j (only the first term raises the degree), so P has leading coefficient −(−η)^a ≠ 0;
   - Nesterov: e_{j+1} = (1 − ηh)((1 + β)e_j − βe_{j−1}). The first step gives e_1 = (1 − ηh)e_0 (since
     e_{−1} = e_0); afterwards each step multiplies the leading coefficient by −η(1+β). So e_a/e_0 has degree a with
     leading coefficient (−η)(−η(1+β))^{a−1}, and P's leading coefficient is its negative, ≠ 0 for β ≠ −1.

   (Completed 2026-11-22, audit A14: the first version showed exactness only for plain SGD.)
4. For a random step law, E[P_{a}(h)·(normalisation)] is a polynomial whose degree is the largest a in the support.
   Its top coefficient is the positive probability of that a times a nonzero number.
5. By T1's step 2, the fixed-point weights are ω_k(h) ∝ ν_k·(E P_{a_k}(h)/(η_ka_k h)). The ratio ω_k/ω_j constant on an
   interval means E P_k ≡ C·E P_j there.
6. Two polynomials equal on an interval are equal identically, so they have equal degree.
7. Client 0 has degree 40 (q_0 = 0, a = 40 always); client 4 has degree 2. Contradiction. ∎

*Lean status.* Step 3, plain-SGD case: [Lean: `Audit.Optim2.degree_P`: 1 − (1 − ηh)^a has degree exactly a for
η ≠ 0, a ≥ 1]. The heavy-ball and Nesterov cases of step 3 are in Lean too [Lean: `Audit.Fixes2.hb_degree` (η ≠ 0), `Audit.Fixes2.nest_degree` (η ≠ 0, β ≠ −1)], as is the plain-SGD interval version (`Fixes2.mix_inj`, `t1c_interval`). Steps 1–2 and steps 4–7 for momentum (random step law, T1 step 2 link,
polynomial identity on an interval ⇒ equal degree, the degree-40-vs-2 contradiction) are **not in Lean**:
[derived, Lean pending].

*Corollary.* Matching is possible only at a single chosen curvature, or to first order in ηh. First order requires
(a_k − 1)η_k equal for all clients; with a 1-step client that forces (a_k − 1)η_k = 0, i.e. no local progress. Under
DFC the question is moot: O1 makes η_k a variance-only knob.

---

## O8. Server-side un-filtering (direction 1) — REFUTED as a standalone fix; PROVEN memoryless consistency with HT weights

**Statement (a) — PROVEN (self-checked).** In COVER under (M1)–(M4), replacing y_k by the exactly de-filtered
ŷ_k = φ_{a_k}(ηH)⁻¹y_k moves the mean fixed point to ω = ν/Σν (the participation tilt alone, independent of h;
ω = ν on the GPT-2 law, where client 0 always reports and so Σν = P(R ≠ ∅) = 1).

*Proof.*
1. E[ŷ_k|θ,a] = φ⁻¹φH(θ − θ_k) = H(θ − θ_k) (Cor. 0a with v = 0).
2. Mean aggregate τΣ_kE[1{k∈R}π_k/π(R)]H(θ − θ_k) = τΣ_kν_kH(θ − θ_k), using 08's definition of ν.
3. The mean fixed point solves Σ_kν_kH(θ − θ_k) = 0 (O1 steps 3–5 with 𝓜 = I·Σν, which is ≻ 0 iff P(R ≠ ∅) > 0),
   i.e. θ° = Σ_kν_kθ_k/Σ_kν_k. In general Σ_kν_k = P(R ≠ ∅) ≤ 1, not 1. ∎

**(a′) Consequence — REFUTED (as an improvement in X).** By T1b, the fixed-point excess becomes τ²/(2h)‖ω^{UNF} − π‖², where ω^{UNF} = ν/Σν is the tilt of (a) (the object in
the norm is the normalised ν/Σν, not ν itself; they coincide only when Σν = 1, as on the GPT-2 law). On the GPT-2 law
‖ν − π‖² = ‖ν/Σν − π‖² = .0285, against COVER's ‖ω(h) − π‖² = .0095–.0120 (`handcalc.md` H5). The tilts cancel
partially in COVER, and un-filtering destroys that cancellation. In X this predicts an excess about 2.4–3× COVER's
tilt term. *Numerical:* COVER-UNF (oracle de-filter) tuned is in §E of `REPORT.md`.

**(b) — PROVEN (self-checked).** With Horvitz–Thompson coefficients c_k = π_k/P_k on de-filtered reports
(P_k = P(a_k > 0), known, no renormalisation), the mean fixed point is θ* exactly, with no memory. Proof: replace
E[1{k∈R}π_k/π(R)] in step 2 by E[1{k∈R}]π_k/P_k = π_k. — It needs exact per-direction curvature (to de-filter) and the
participation law. It also pays the HT variance Σπ_k²(1−P_k)/P_k‖∇F_k(θ)‖², which is large in X. CONJECTURED inferior
to EB-DFC; not recommended.

---

## O9. Clipping — PROVEN (self-checked; `verify.py` V7)

**Lemma.** Let n be spherically symmetric in ℝ^d, s ≠ 0, and the cap c > 0 fixed (independent of n). Let
f(n) = min(1, c/‖s+n‖)(s+n). Then E f = κ(s)s with κ(s) ≥ 0, and κ(s) > 0 if n has a density that is positive near 0.

*Proof.*
1. Let R be any orthogonal reflection with Rs = s. Then Rn has the law of n (spherical symmetry), and
   ‖s+Rn‖ = ‖R(s+n)‖ = ‖s+n‖, so f(Rn) = Rf(n).
2. Hence E f = E f(Rn) = R E f for every such R. For d ≥ 2, the only vectors fixed by all reflections fixing s are
   multiples of s. So E f = κs. (For d = 1 this is trivial: every vector is a multiple of s ≠ 0.)
3. Positivity: κ‖s‖² = E⟨f(n), s⟩. Pair n with n′ = n − 2(⟨n,s⟩/‖s‖²)s, the reflection across s^⊥, which has the
   same law.
4. Write α = ⟨n,s⟩/‖s‖ ≥ 0, p = ‖n_⊥‖ and σ_s = ‖s‖. Then ⟨s+n, s⟩ = σ_s(σ_s + α), ⟨s+n′, s⟩ = σ_s(σ_s − α), and
   ‖s+n‖ ≥ ‖s+n′‖.
5. Case neither clipped: pair sum = 2σ_s² > 0.
6. Case both clipped: pair sum = cσ_s[g(σ_s+α) + g(σ_s−α)] with g(z) = z/√(z²+p²), which is odd and nondecreasing.
   g(σ_s+α) ≥ g(α−σ_s) = −g(σ_s−α), so the sum is ≥ 0.
7. Case only n clipped (‖s+n‖ > c ≥ ‖s+n′‖): pair sum = σ_s[c·g(σ_s+α) + σ_s − α].
   - If α ≤ σ_s, it is ≥ 0.
   - Otherwise c ≥ ‖s+n′‖ = √((α−σ_s)²+p²) gives α − σ_s ≤ c·g(α−σ_s) ≤ c·g(σ_s+α), so the sum is ≥ 0.
8. (n clipped, n′ not) is the only mixed case, since ‖s+n‖ ≥ ‖s+n′‖.
9. So every pair contributes ≥ 0, and κ ≥ 0.
10. Strict positivity (if n has a density positive near 0 and c > 0). Let P(n) := ⟨f(n) + f(n′), s⟩ be the pair sum.
    - κ‖s‖² = E⟨f(n), s⟩ = ½E[P(n)], because n′ has the law of n.
    - f(z) = min(1, c/‖z‖)z is continuous on ℝ^d (also at z = 0, with value 0, since c > 0), and n ↦ n′ is linear, so
      P is continuous.
    - At n = 0: P(0) = 2⟨f(s), s⟩ = 2 min(σ_s, c)·σ_s > 0.
    - So P > 0 on some ball {‖n‖ < r}, r > 0, which has positive probability. Together with P ≥ 0 everywhere
      (steps 5–9), E[P] > 0, so κ > 0. ∎

    *Lean status.* What is Lean-verified is exactly **E⟨f(s+n), s⟩ > 0** (= κ‖s‖²), under a reflection-invariant noise law
    that charges every ball around 0 and any cap c > 0: [Lean: `Audit.Fixes3.kappa_pos`, with `Fixes3.pairSum_nonneg`
    (steps 5–9), `pairSum_zero`, `pairSum_continuous` (step 10); algebraic core `Optim2.gclip_mono`, `pair_sum_nonneg`].
    That E f(s+n) is a multiple κs of s (steps 1–2: reflection equivariance) and hence that κ = E⟨f,s⟩/‖s‖², so that
    E⟨f,s⟩ > 0 ⇔ κ > 0, is **not formalised** [derived, Lean pending]; neither is the conclusion "κ ≥ 0" as a statement
    about κ itself. The Consequences (i)–(iii) are not in Lean.

    This argument covers every c > 0, including c = σ_s. (Corrected 2026-11-22, audit A12: the first version used the
    event {‖n‖ < min(σ_s, c, |c − σ_s|)/2}, which is empty when c = σ_s.) *(An earlier self-check had already fixed a
    defect here: the first draft claimed κ > 0 always. A two-point noise ±2 with s = 1, c = 1 in d = 1 gives κ = 0.)*

**Consequences.**
- (i) The current rule's cap 2·median over ≤ 2 reporters is ≥ the largest norm, so it never binds (`08` §1 row 7).
- (ii) **A leave-current-out rolling cap** binds whenever a report exceeds c × the pool median. It bounds each report's
  contribution by c_k·c·m_pool. With the pool drawn from past rounds, its cap is independent of the current noise, so
  the Lemma applies.
- (iii) Under exact DFC with spherically symmetric report noise and a common mean direction (scalar per block, as in
  qsim D = 1, or H ∝ I on the block), clipping multiplies each client's mean report by κ_k > 0. The mean field is
  then P(e)·e with P(e) > 0, so θ* remains its only zero. Clipping is **fixed-point-neutral under DFC**; under COVER
  it changes the effective weights, and therefore the tilt.
- For anisotropic noise (real blocks), E f is not parallel to s, and the neutrality is CONJECTURED only to first
  order in the clip rate.

---

## O5b. Why PA can hurt under EB-DFC: averaging a drifting fixed point — PROVEN (self-checked; numbers in REPORT §E)

**Statement.** Suppose the training iterate tracks a moving fixed point θ°_s = θ* + b_s. Here
b_s = (1/s)Σ_{r=1}^{s} ξ_r is the running mean of iid zero-mean errors with variance ς². This is the shape of the
memory error of a DFC offset memory with gain 1/n (O3 maps it to the fixed point linearly). Then for the uniform
suffix average over s ∈ {t0, …, t}, with W = t − t0 + 1:

Var( (1/W)Σ_s b_s ) = κ(t0,t)·Var(b_t),  with κ(t0,t) = (t/W²) Σ_{m=t0}^{t} (2(m − t0) + 1)/m ≥ 1.

Equality κ = 1 holds iff W = 1 [Lean: `Audit.Optim2.kappa_ge_one` (κ ≥ 1), `Audit.ReviewOptim.kappa_eq_one_iff` (κ = 1 ↔ t = t0, i.e. W = 1); also
`Optim2.Tsum_closed`, `odd_sum` (steps 3–4)]. Steps 1–2 (covariance of running means) and 6–7 (harmonic-number and
continuum limits) are **not in Lean** [derived, Lean pending]. For t0 = 1, κ = (2t − H_t)/t (H_t the harmonic number), which is 1.87 at t = 30 (`verify_o5b.py`: formula 1.8668, MC 1.8695). For
t0 ≈ t/2, κ → 4(1 − ln 2) ≈ 1.23.

*Proof.*
1. Cov(b_s, b_u) = (1/(su))·min(s,u)·ς² = ς²/max(s,u), since the two running means share min(s,u) terms.
2. Var((1/W)Σ_s b_s) = (ς²/W²)Σ_{s,u∈[t0,t]} 1/max(s,u).
3. Group the pairs by m = max(s,u): there are 2(m − t0) + 1 ordered pairs with max = m and both in [t0, t].
4. So Var = (ς²/W²)Σ_{m=t0}^{t}(2(m−t0)+1)/m. Divide by Var(b_t) = ς²/t to get κ.
5. κ ≥ 1: each term (2(m−t0)+1)/m ≥ (2(m−t0)+1)/t, and Σ_{m}(2(m−t0)+1) = W², so κ ≥ (t/W²)·W²/t = 1. Equality
   holds iff m = t for every term, i.e. W = 1.
6. t0 = 1: Σ_{m=1}^{t}(2m−1)/m = 2t − H_t.
7. t0 = t/2, large t: (t/W²)Σ ≈ (4/t)∫_{t/2}^{t}(2(m − t/2))/m dm = (4/t)·(t − t ln 2) = 4(1 − ln 2). ∎

**Consequence.** PA trades a noise reduction (O5: by a factor of roughly R_HB/W) against an inflation κ of the
part of the bias that is still converging. That part is the memory term of O3 under EB-DFC, plus the curvature tilt's
drift as η_t decays under COVER. PA wins when the noise dominates (S1, where λ ≈ 0) and loses when a converging bias
dominates (X). Polynomially increasing weights (∝ s^p) interpolate: as p → ∞, κ → 1 and the noise gain disappears.

**Corollary O5c (polynomially increasing weights, w_s ∝ s^p) — PROVEN in the continuum limit (self-checked; `verify_o5b.py`: t = 30
discrete values within 2 % of the limits).** Take weights w_s ∝ s^p on s ∈ (0, t] and the running-mean bias of O5b.
- The bias-variance inflation is κ_p = 2(p+1)/(2p+1).
- The noise-window fraction (Σw)²/(tΣw²) for independent equal-variance terms is (2p+1)/(p+1)².

*Proof (continuum).*
1. κ = ∫∫ s^p u^p / max(s,u) / (∫s^p)², after scaling t to 1 (the factor t cancels).
2. ∫∫ = 2∫_0^1 u^{p−1}(∫_0^u s^p ds) du = 2∫_0^1 u^{2p}/(p+1) du = 2/((p+1)(2p+1)).
3. (∫_0^1 s^p)² = 1/(p+1)², so κ_p = 2(p+1)/(2p+1).
4. (∫s^p)²/∫s^{2p} = (2p+1)/(p+1)². ∎

| p | κ_p (bias inflation) | noise-window fraction |
|---|---|---|
| 0 (uniform from 0) | 2 | 1 |
| 2 (PP2) | 1.2 | 0.56 |
| 4 | 1.11 | 0.36 |
| 8 | 1.06 | 0.21 |

p = 2 keeps more than half of the uniform noise-averaging window while inflating a converging bias by only 20 %. This
is why PP2 is the robust choice in §E of `REPORT.md`. It needs no burn-in parameter and no curvature.
