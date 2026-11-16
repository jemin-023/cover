# Referee attack checklist (prepared before the drafts arrive)

Order of work on every draft: (1) re-read the statement alone and write down what it claims in one line;
(2) run the §0 universal checks; (3) run the track-specific families; (4) check each lemma's hypotheses against the
algorithm as coded (`algo_check.md` S1–S14) and the empirical register (`measured_inputs.md`); (5) list gaps by line.
Tools: `scripts/m0_cover.py` (COVER/top-only exactly as coded on M0), `scripts/eff_weights.py` (exact w̄, step laws),
`scripts/schedule_lm2.py`. Seeds ≥ 1000.

## 0. Universal checks (every claim)

| # | Check | Fails if |
|---|---|---|
| U1 | Object of the theorem = COVER as coded? | It analyses y = ∇F_k(θ_t)+noise (no local drift), weights π instead of w̄, E a_k in place of the law of a_k, τ_eff = Σπ_k a_k instead of Σπ_k s_k, or drops the clip/heavy ball/decay without saying so. |
| U2 | Target objective | Claims convergence to argmin F_π. As coded, the mean field targets F_w̄, w̄ = (.298,.256,.217,.136,.093) (`m0_cover.py`: noiseless limit excess 0.0648 = F_π(argmin F_w̄) − F_π* 0.0650). The bound must contain the term ‖Σ(w̄_k − π_k)∇F_k‖ (or be stated for F_w̄). |
| U3 | Quantifiers | "for all θ" vs "at the fixed point" vs "E over the trajectory"; what σ-field the expectation conditions on; whether the bound is per block or global; finite T vs t→∞. |
| U4 | Regime | Stationary/t→∞ statements applied to T=40 with η_t falling 0.2→0.068 and metric = mean of rounds 25–40. Demand a finite-T statement or a quantified transient. |
| U5 | Units | gradient-unit bound turned into loss units without PL (trap); per-coordinate τ² (as measured) vs trace (D_b τ²) in the theorem; τ² estimator 0.8 × random-effects τ² (measured_inputs A). |
| U6 | Non-vacuity | Plug GPT-2-scale inputs (η_s η_t τ_eff ≈ 3 at t=0, β=.5, T=40): if the bound needs η L ≪ 1, (1−ημ)^T ≈ 1, or exceeds the total improvement over the pretrained model (X: 3.30 → 2.87, ≈0.43 nats; H/S1 ≈0.55), it explains nothing. Report the numeric value of the bound. |
| U7 | Assumption necessity | Falsifier §5.3(d): break each A_i in `m0_cover.py`; if nothing breaks, the assumption is decorative or the claim vacuous. |
| U8 | Empirical status | Each A_i tagged M/M\*/D/U/V exactly as in `measured_inputs.md`. Reject "measured" for: Gaussian, iid, common covariance, separability (V in X), curvature, norm tails, clip rate, r in H/S1, anything along the trajectory. |
| U9 | Trap list (§5.6) | see §6 below; run every item. |
| U10 | Citations | Only results in `reuse_table.md` marked YES, with their hypotheses re-verified; external papers by exact theorem number with the primary source checked. |

## A. Achievability (prover-1, Lyapunov + stability)

Counterexample families to try first:
- **A-1 renormalisation bias.** Homogeneous H, heterogeneous θ_k, σ=0, lr→0: COVER converges to argmin F_w̄ ≠ argmin
  F_π. Any Φ_A that → 0 as σ→0, η→0 is false.
- **A-2 heterogeneous H_k + local drift.** Mean-field fixed point solves Σ w̄_k E[M_k(a_k)](θ − θ_k) = 0,
  M_k(a) = (ηa)⁻¹(I − (I−ηH_k)^a). With H_k spread (`make_problem(hetH>0)`), the fixed point moves with ρ and with
  η_t; a bound using "bounded dissimilarity ζ²" at θ* of F_π must include this drift term (FedNova objective
  consistency needs equal-H or a_k → 1).
- **A-3 amplified short reports.** a_k = 1 w.p. .626 for client 4; the server step on it is τ_eff·w·ηg = 15.2·w·ηg
  with *unsaturated* curvature. Test the draft's step-size condition with λ_max·η_s·η_t·τ_eff·w_k > 2(1+β) for one
  weak reporter while all others are saturated: Lyapunov drift must be allowed to be positive in such rounds.
- **A-4 random operator, mean stability ≠ mean-square stability.** E[per-round operator] contractive but
  E[operator²] not (heavy-tailed τ_eff/a_k, |R_l| small). Construct: two reporters {0, 4}, client 4 a=1, stiff λ.
- **A-5 clip bias with few reporters.** |R_l| ≤ 2 → clip void (cap = 2·median ≥ max). A bias bound "≤ tail mass above
  c·median" that does not vanish/hold for |R| ≤ 2 is miscomputed; |R|=4 uses n_(2)+n_(3).
- **A-6 clip bias direction.** Clipping a heterogeneous but honest client (its norm is large *because* its gradient
  is far from the others) biases toward the majority: bias ∝ heterogeneity, not only to noise tails. Construct a
  noiseless case where client 4's report norm > 2·median at every round: COVER-clip then targets a re-weighted
  objective with client 4 down-weighted by cap/n_4 — it re-creates part of the coverage floor. Check the draft's clip
  bias term on this.
- **A-7 heavy-tailed report norms.** Student-t gradient noise (ν ≤ 2): median-based cap is finite but the
  *unclipped* reports (|R| ≤ 2 rounds) have infinite variance → "bounded variance σ²" assumption fails exactly when
  the clip is void. Reject proofs that use clip to bound variance in rounds where it is void.
- **A-8 PL without convexity.** f(x) = x² + 3 sin² x (PL, non-convex): checks a PL proof does not use convexity
  (e.g. ⟨∇F(θ), θ − θ*⟩ ≥ F − F*).
- **A-9 per-block PL vs global PL.** Block-wise descent with stale heavy ball per block; cross-block curvature makes
  per-block descent lemmas insufficient (descent in each block separately does not sum without the cross term).
- **A-10 decaying lr with momentum.** Heavy-ball Lyapunov functions typically need constant step or slowly varying
  η_t; check the η_{t+1}/η_t terms are handled (here η_t/η_{t+1} = (1+(t+1)/20)/(1+t/20)).
- **A-11 empty blocks / stale momentum** (S14): fine on GPT-2, but a general partial-participation theorem must
  state the convention.
Hypothesis checks: L-smooth per block *and* jointly; bounded dissimilarity split top/lower; the variance bound
  conditional on |R_l| and a_k; independence of report noise and R_l given θ_t (holds; clip couples them).

## B. Lower bound (prover-2)

- **B-1 trajectory leak (Remark 7.1b).** F_k = ½(x²+z²) + c x z + b_k(x+z): per-block top-only rule recovers b_2
  exactly. Any lower bound for "every server rule" must either assume separability/linear tilts (state it, and note
  it is V on GPT-2 X) or condition on the full history and use the Schur complement given O_k.
- **B-2 sketch side channel.** LM2 primary (sketch="all") gives the top-only arm A_low built from weak clients'
  full-depth gradients at B=0 — a one-shot rank-8 projection of their lower offsets. A floor for the LM2 primary
  comparison must condition on A, or be stated only for sketch="reach" (M7).
- **B-3 non-Gaussian estimators.** Exp(1)−1 offsets beat the mean term (check [1d] 0.0425 < 0.05). "Any rule" ⇒
  Gaussian needed, or restrict to linear unbiased.
- **B-4 predictability residual r.** If the floor is "∝ r·τ²_low": (i) r must be the Schur-complement fraction given
  *all* blocks the Out client trains; (ii) in X the relevant r is new-domain (0.91–1.23), not within (0.08–0.17);
  (iii) r > 1 measured (seed 61) means the fitted predictor is worse than the mean — a floor must use the population
  quantity, which is ≤ 1 by definition; don't plug 1.234.
- **B-5 "unseen domain" formalisation.** If non-transferability is modelled as "Out client's offset independent of
  the covered clients' (top,low) relation", check it isn't assumed into the conclusion (circular).
- **B-6 matching constant.** "COVER within a constant of minimax": the constant must survive U2 (COVER's own w̄
  floor) — compare COVER's Φ_A including its renormalisation floor against the minimax value; on `make_problem`
  seed 1000 COVER's floor 0.065 is a 4.5× improvement over top-only 0.29 but not zero.
- **B-7 random participation.** Π_out and weights must be E[1{k∈R}/|R|]-based (top-only lower: .392/.330/.278),
  never π times them (R-availability).
- **B-8 lower bound vs time-uniform floor.** tr Σ_bb(θ_t) can → 0 along training (R-persistent); a floor at every t
  needs a lower bound on it along the path.

## C. Crossover / ρ* / new method (prover-3)

- **C-1 sign check against data.** Plug the measured start-point inputs (X τ²_low 1.24e-5, H 3.15e-6, S1 2e-7;
  σ² per batch ≈1.2e-5 low) into the criterion: it must give X win, H and S1 loss of ≈ +0.02 (LM2). If it gets H
  right only by a tuned constant, flag post-hoc fitting. LM1 (unclipped) vs LM2 (clipped) must use the right c.
- **C-2 the variance term.** The H/S1 loss was attributed (WORKLOG) to 1–2-step lower-layer report noise and the
  server-step ceiling. The variance paid must use E[(τ_eff/a_k)²]-type averages over the actual law of a_k (Jensen,
  S4), not σ²/(ρ s_k).
- **C-3 bias saved.** The bias top-only pays is w̄-based (lower-block weights .392/.330/.278) and its own floor; the
  bias COVER pays is not zero (U2). The crossover is a difference of two biased quantities.
- **C-4 ρ* domain.** ρ is not continuous in the code: a_k = ⌊ρ s_k + u⌋ with s_k ∈ {4, 2}; equal compute ties ρ to
  the cost ratio. A "closed-form ρ*" must say whether ρ is a free design variable (then compute is no longer equal:
  ρ ≠ 0.70 changes cost) or a split of a fixed budget between full and top-only steps. Check ρ* ∈ the feasible set and
  that the U-curve experiment varies the right thing at equal FLOPs.
- **C-5 stationary vs T=40.** A crossover derived from Prop 7.5 stationary laws vs. a T=40 decaying-lr transient
  (U4). Demand the finite-T version or a check that the transient term is negligible at the measured inputs.
- **C-6 separately tuned server steps** (D6): the experiment compares min over a 4-point grid per arm; a criterion at
  a common α is not what was measured (X: COVER (1,.5) vs FedNova (.3,.5)).
- **C-7 M0 moment recursion exactness.** For the exact second-moment recursion: the per-round operator is random
  (R_l, a_k, crash), so the recursion is on E[θθᵀ] with E[A_t ⊗ A_t] — check the prover did not use E[A_t] ⊗ E[A_t];
  check the clip (nonlinear) is excluded or bounded separately; check common random numbers when computing the
  *difference* between arms (paired variance).

## D. Stability

- **D-1 the right factor.** Amplification = τ_eff/a_k on the client's own displacement (12.35 expected for client 4
  under COVER, 15.2 for a=1), *times* w_k ≤ 1/|R_l|. "≈15×" holds only for a=1.
- **D-2 two-reporter rounds.** R_l = {0, k} with a_k = 1: clip void, weight 1/2, step 7.6·η_t·g_k on unsaturated
  curvature. Stability condition must cover these rounds (seed 75 round 1 is one, `schedule_lm2.py`).
- **D-3 what was observed is transient.** Blow-up = eval F_π above base at round 10 that recovers. A theorem about
  divergence (spectral radius > 1 forever) does not explain it; need a finite-time excursion bound (large early η_t,
  t ≤ 10) or a probability of a large excursion.
- **D-4 probability claim.** "1-in-30 blow-up" is 1 event (plus ckpt 3/10, reach 1/10, all on seed 75 or T4 fp16).
  A theory "explaining" the rate cannot be validated by n=1; check for over-fitting to seed 75. Numerics dependence
  (LM1 seed 60 laptop vs T4) means the trigger may be precision, which no stability theorem in exact arithmetic sees.
- **D-5 random-coefficient heavy ball.** Mean-square stability of θ_{t+1} = θ_t − α_t A_t θ_t + β(θ_t − θ_{t−1}) with
  random A_t: needs a condition on E[A_t ⊗ A_t] (or a.s. bound), not on E A_t. Counterexample: A_t ∈ {0, κ}
  w.p. (1−p, p) with p κ fixed and κ → ∞.
- **D-6 clip as stabiliser.** The clip caps norm at c·median per block — it bounds the *step* only if |R_l| ≥ 3; and it
  caps the norm, not curvature-amplified growth along a stiff direction over several rounds.

## E. R3 / R4

- **E-1 R4 bounded influence.** Effective weight of client k ≤ bound "under clipping": false when |R_l| ≤ 2 (clip
  void) — then a single client has weight 1/2 per block and unbounded norm. Bound must be in terms of
  min(1, c·median/‖y_k‖) *and* the |R_l| ≤ 2 event, whose probability is > 0 (top-only lower blocks: P(|R|=1)=0.021).
- **E-2 "no quiet channels".** Influence via heavy-ball memory (a past report persists in m_t with weight β^j), via
  τ_eff rescaling (a 1-step client gets the same τ_eff as a 40-step one), via the median (a client moves everyone's
  cap). Check all three are in the influence definition.
- **E-3 clipped removal identity.** 02 Prop 4 is exact only unclipped; removing j changes the median → every
  reporter's scale changes. R3 must bound |median(S) − median(S∖j)| (can be large for |S| = 3 → 2: cap jumps from
  2·n_mid to n_1+n_2).
- **E-4 dropout sensitivity under partial participation.** Fixed-point sensitivity to dropping k = change in w̄ (and
  in E M_k) → shift of argmin F_w̄. Check it uses the re-normalised w̄ after removal (not π_k/(1−π_k)).
- **E-5 impossibility (unique departed client).** Must condition on the pre-departure history (07 §7.6: pre-departure
  reports are in the history and carry information); a Le Cam two-point construction must keep all pre-departure
  observations identical under both hypotheses, including curvature-coupled leakage (B-1) and the sketch (B-2).

## 5. A "new method" claim (GOAL_UPDATE C.3) must pass all of these

| # | Test | How I check | Fails if |
|---|---|---|---|
| N1 | **Derived, not tuned** | The method must be the argmin/optimal rule of a *stated* problem (objective, decision variables, constraint set, information available to the server) and the proof that it is the optimum must be in the proof file. | The "optimal" weights/split are fitted to X/H/S1 outcomes, or optimal for a surrogate (stationary proxy, known Σ) while the deployed rule plugs in estimates without a plug-in analysis. |
| N2 | **Information-feasible** | Every quantity the rule uses must be computable by the server/clients from what they observe (no oracle τ²_low, Σ, H_k, θ_k, w̄ unless estimated, with the estimator inside the guarantee). | Uses oracle inputs (e.g. true τ²_low to gate) or step-0 τ² measured with full-depth gradients weak clients cannot compute. |
| N3 | **Guarantee non-vacuous** | Evaluate the bound numerically at GPT-2/M0 inputs; "no-regret vs top-only up to ε" must state ε and it must be < the observed effects (≈0.02 nats in H/S1, 0.12 in X). | ε ≥ the gap it claims to close; a bound that holds trivially (e.g. regret ≤ F(θ_0) − F*); "never worse" only asymptotically when T=40. |
| N4 | **Guarantee COVER and top-only lack** | Show by explicit counterexample in M0 that COVER and top-only FedNova each violate the guarantee (else it is not a distinguishing property). | Both baselines also satisfy it. |
| N5 | **Equal compute, memory, communication** | FLOPs per round (count full vs top steps with the measured 0.6999 / allocated 0.7035), peak memory (full-depth +1518 MiB vs top +797 MiB on T4; ckpt +742), uplink floats (all blocks vs top 2), extra server state and any extra client passes (gating probes, second sketches, variance estimates). | Extra full-depth probes, extra rounds, a second backward for variance estimation, or uplink beyond COVER's, not charged. |
| N6 | **Fair comparison protocol** | Same tuning grid and tuning seeds for all arms, pre-registered fresh seed block (≥200, from `swarm/seeds.md`), paired, same platform per pair; a "gate" chosen on the evaluation seeds is post-hoc. | Method tuned on more configurations, or evaluated on tuning seeds. |
| N7 | **Wins in order M0 → small net → GPT-2** | Each stage pre-registered with predicted sign/size; small-net stage uses the small-net algorithm variant (ρ = 1/2, no clip). | Only one stage, or predictions written after the run. |
| N8 | **Prior art (primary source)** | Candidate → known names to check, papers read, not abstracts: variance-optimal / inverse-variance aggregation of heterogeneous-step reports (FedNova Wang et al. 2020; FedLin; "FedVARP"; "FedAU" Wang & Ji; MIFA Gu et al. 2021; "arbitrary participation" analyses Wang & Ji 2022); unbiased participation reweighting = Horvitz–Thompson/IPW (FedAU, Li et al. 2020 sampling schemes; tested here as K2 and failed empirically); depth/layer allocation (FedRolex, FedRA, DepthFL, HeteroFL, TimelyFL, FedPLT, InCo, LEFF, EmbracingFL); gated partial training (SA-FL); clipping (adaptive clipping Andrew et al. 2021; median-based robust aggregation, e.g. coordinate-median/trimmed mean Yin et al. 2018, centered clipping Karimireddy et al. 2021); cross-layer borrowing (InCo, CK = 07 Thm 7.2); per-layer adaptive server steps (LAMB-style trust ratios, FedLAMB). | A paper already has the rule (possibly under another name) — then it is a re-derivation and must be labelled so. |
| N9 | **Not a re-parametrisation of COVER/top-only** | A "gate" that reduces to "run COVER iff τ̂² > threshold" with threshold from the crossover is only new if the threshold rule and its no-regret proof are new (R-gating: step-0 gate is UNSUPPORTED so far). Removing the w̄ ≠ π bias by HT weights is IPW (K2), not new. | The method equals an existing arm with a hyperparameter set. |
| N10 | **Robust to the assumptions that are V/U on GPT-2** | State what the guarantee becomes when separability fails (X), when r is the new-domain value, and when curvature is unmeasured. | The guarantee silently needs a V assumption. |
| N11 | **Implementation equals theory** | The coded rule (new file/flagged arm, not edits to fedlora numerics) matches the analysed rule term by term (as I did for COVER in `algo_check.md`). | Discrepancies in rounding, renormalisation, τ_eff, clip order, momentum convention. |

Candidate directions I already expect and their main risk (for quick triage): (a) inverse-variance weights across
step counts → FedNova/FedVARP-style prior art and needs σ_k² estimates (N2, N8); (b) bias-variance-optimal per-block
step split → compute accounting (N5) and continuous-ρ fiction (C-4); (c) no-regret gate → oracle τ² (N2), vacuous ε
(N3), R-gating history; (d) r-based borrowing → Prop 7.4 needs n ≥ r+2 with K=5 (r ≤ 1), new-domain r ≈ 1 in X makes
it inert where coverage matters; (e) stable replacement of 1–2-step reports (pool over rounds / weight by a_k / cap
τ_eff/a_k) → delayed-report staleness analysis needed, and weighting by a_k is FedAvg-like (N8).

## 6. Trap list (§5.6) as per-lemma checks

| Trap | Concrete check in this project |
|---|---|
| Trajectory leaks out-of-reach info | B-1; also leak via heavy-ball buffer (shared across rounds, per block) and via the sketch A (B-2). Does the lemma condition on the full history σ(all reports, all blocks, A, coins)? |
| "Any estimator" without Gaussian/loss assumption | B-3; any "for every rule" must name Gaussianity or restrict the class. |
| Cross-block curvature ignored | Every block-wise descent/variance lemma: is H block-diagonal assumed? Test with `make_problem(cross>0)`. Per-block clip and per-block heavy ball interact with cross terms (S6). |
| Loss units from gradient units without PL | Any F-gap statement from ‖∇F‖ bounds (Prop 7.6 history: WRONG S1). |
| Counting an unrun experiment | Every number traced to `measured_inputs.md`; E1–E16 rejected; prereg exists before the run. |
| Assumed property treated as measured | iid offsets, Gaussian, common covariance, exogenous init, separability, bounded variance along trajectory, PL — all U/V on GPT-2. |
| Unchecked citation | `reuse_table.md`; external theorem numbers verified in primary source by the Scribe/prover, not from memory. |
| (project-specific) w̄ ≠ π | U2. |
| (project-specific) E a_k vs law of a_k | S4: E[1/a] ≠ 1/E a. |
| (project-specific) arm-dependent participation | D4: P(report) differs between arms (client 4: .3805 vs .4250). |
| (project-specific) small-net ≠ GPT-2 algorithm | algo_check §3: no clip, ρ=1/2 deterministic, core adapter, T=200. |
