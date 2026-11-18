# prover-1 NOTES (resume file; update after every finished lemma)

Tracks: A (approach 1 = Lyapunov / one-step descent), D (stability). Do NOT read swarm/prover-3/.
Binding: swarm/BRIEF_COMMON.md, SWARM_PROMPT §0-2,§5, swarm/ALGO_AS_CODED.md, swarm/GOAL_UPDATE.md (new method req'd).

## Status log
- 2026-11-17 r1 restart: read all binding files + fedlora.py run/alloc/local/clip_reports. ALGO_AS_CODED matches code
  (checked lines 199-219, 259-277, 280-330). Extra facts from code: (i) if R_l empty the block is skipped entirely
  (buffer AND theta frozen); under GPT-2 constants client 0 has p=1, q=0 so R is never empty under COVER.
  (ii) crash applies to every client (q=(0,.05,.1,.3,.3)), a <- floor(f a). (iii) Under COVER every reporter
  trains every block, so R_l = R for all l: without clipping the block structure is irrelevant to the aggregator.

- Conductor msg 2: read GOAL_UPDATE (new proven method required; keep METHOD_IDEAS.md) and ALGO_AS_CODED addendum
  (rho=0.703546; weak laws a3 in{2,3} P(3)=.8142, a4 in{1,2} P(2)=.4071; empty block = no momentum step; eff. server
  step eta_t*tau_eff*eta_s; P(report) 3/4 = .5344/.3805 COVER; blow-up = TRANSIENT excursion at round 10 (T=40,
  eta_t=.2/(1+t/20)) -> D.1 needs a FINITE-TIME one-round-overshoot statement, not only a spectral region).

## Core math decisions (r1)
- Unclipped COVER in M0 = linear random recursion: ghat = A_t e_t + zeta_t, e=theta-thetabar, A_t=sum_R w_k M_{k,a_k},
  M_{k,a}=(I-(I-eta H_k)^a)/(eta a). E A_t = Abar = sum_k pi_k omega_k E[chi_k M_{k,a_k}] (symmetric PSD),
  omega_k = E[1/(pi_k+pi(R_-k))]. Fixed point thetabar = Abar^{-1} sum A_k theta_k != theta* (participation bias
  nu_k=pi_k q_k omega_k, plus local drift). EXACT stationary mean.
- MS stability Lyapunov: discounted observability Gramian P_r of deterministic heavy ball; P_11 = gamma_r(Abar),
  gamma_r(l) = r^2 (r+b) / ((r-b)((r+b)^2 - r s^2)), s = 1+b-alpha l. Condition alpha^2 ||E[E_t gamma_r E_t]|| (1+d) <= r.
  Exact in commuting/scalar case: alpha^2 Var(A)(1+b) < alpha Abar (1-b)(2(1+b)-alpha Abar).
- beta=0 Euclidean one-step descent for clip-bias (right DC scaling 4B^2/lambda^2).
- Amplification factor of client k's report = tau_eff/a_k (15.2, 7.6, 5.07 for a=1,2,3).
- Clip: |R|<=2 & c>=2 never binds; in a scalar direction during an excursion (signal>>noise) clip replaces A_t by
  A^c_t = sum_R w_k min(m_k, c med_R m) (scale-invariant) -> computable.

## Verified so far
- checks/law.py: exact law. COVER q=(1,.8977,.792,.5344,.3805) (matches referee), omega=(1.491,1.424,1.371,1.271,
  1.224), nu=pi q omega=(.298,.256,.217,.136,.093) -> fixed point tilted to strong clients (client 4 weight .093 vs .2).
  P(|R|=2 with a weak client)=.0108/round; law of |R|: 1:.006 2:.088 3:.345 4:.416 5:.145.
- checks/check_ms_sympy.py: scalar MS condition == p(1) of 3x3 char poly (sympy exact), 0/20000 numeric mismatches;
  discounted gain closed form rel err 1e-13.

- checks/check_m0.py (.out): report formula exact (1e-15); long-run mean within .002 of thetabar, .289 from theta*;
  Lemma-6 bound 3.86 >= MC .42; small-gain stationary bound Z1/(1-N1) = .597 >= MC .425+-.057.
- checks/check_d1.py (.out): MS margins and finite-time excursion table (see D1 files).
- DONE r1: A1M0_statement.md, A1M0_proof.md (Lemmas 0-9). Remark 7: crude clip closure impossible (Lambda_M>=lambda_min).

- DONE r1: D1_statement.md, D1_proof.md (amplification tau_eff/a; eta_s* closed form; necessity via renewal identity;
  finite-time excursion formula + MC table; heuristic GPT-2 account).
- DONE r1: A1PL_statement.md, A1PL_proof.md (beta=0, explicit constants; nonconvex 1/sqrt(T)+4E_bias; block split).
  NOT numerically checked yet. Heavy ball for PL = gap (z-iterate identity noted).
- TODO: METHOD_IDEAS.md; numeric check of A1.PL in M0 maybe; dispute none so far.


## Part 3 (2026-11-18, cold restart) — task C.5-CONV (memory family M(γ,w)); A1.M0 referee fixes
- DONE: review_A1.M0 r1 (SIGN-AFTER-FIXES, 6 wording defects) closed -> A1M0_response_r1.md. Symbol: report prob is now
  P^rep_k everywhere (q_k = crash prob in code). Backups of pre-fix files in scratchpad (not needed).
- C.5-CONV plan: (1) exact MS stability of M(γ,w) in the D.1 scalar shared-direction model via augmented state
  z = (e_t, e_{t-1}, u_1..u_K), u_k = η_s τ_eff π_k η<v,g_k>; MS iff ρ(E[A⊗A]) < 1 (exact, enumeration of law.py);
  mean char poly (z²−(1+β)z+β)Π(z−1+λ_k) + z²Σ λ̃_k Π_{j≠k}(z−1+λ_j); single-class = heavy ball with β'=1−λ.
  (2) nonconvex/PL β=0 via auxiliary iterate z_t = θ_t − αΣπ_k((1−λ_k)/λ_k)ε_{k,t} (memory noise -> martingale
  difference), staleness Lyapunov c_k = 2απ_k/λ_k; λ_k = P^rep_k E_rep[γ]. Noise V_k(γ) = c_σσ²Ψ(2−λ)/(P^rep Γ1(2Γ1−Γ2)).
  (3) optimal shape at fixed λ: minimise E[γ²/a]/(2Γ1 − E γ²) -> Kalman-type γ(a) = min{1, A a/(a + r)}.

## Plan / files
- A1M0_statement.md, A1M0_proof.md  (quadratic model, exact fixed point bias, Lyapunov contraction, clip term)
- A1PL_statement.md, A1PL_proof.md  (smooth+PL, nonconvex sketch)
- D1_statement.md, D1_proof.md      (amplification factor, MS stability region, Kesten heuristic, clip)
- METHOD_IDEAS.md                   (per GOAL_UPDATE)
- checks/*.py                       (numpy/sympy sanity checks; seeds >= 1000)

## Key derivations (so far)
(see files)
