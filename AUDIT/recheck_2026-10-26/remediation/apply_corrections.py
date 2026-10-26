"""Apply reviewed corrections to the audited checkout; fail if anchors drift.

Run once against the clean pinned checkout. Historical audit artifacts stay intact.
"""
from pathlib import Path
import json, re, hashlib, subprocess

OUT = Path(__file__).resolve().parents[1]
SRC = OUT / 'source'
HERE = Path(__file__).resolve().parent
ledger = json.loads((OUT / 'ledger.json').read_text(encoding='utf-8'))
claims = {x['id']: x for x in ledger}
changes = {}
pending = {}

def read(p):
    return pending[p] if p in pending else (SRC / p).read_text(encoding='utf-8')

def save(p, text):
    old = read(p) if (SRC/p).exists() or p in pending else ''
    if old != text:
        changes[p] = {'before_sha256': hashlib.sha256((SRC/p).read_bytes()).hexdigest() if (SRC/p).exists() else None}
        pending[p] = text

def rep(s, a, b):
    assert a in s, f'Missing anchor: {a[:100]}'
    return s.replace(a, b)

def between(s, a, b, new):
    i=s.index(a); j=s.index(b, i+len(a))
    return s[:i]+new.rstrip()+'\n\n'+s[j:]

def c(cid):
    return claims[cid]['corrected_statement']

def remove_errata(s):
    return re.sub(r'\n> \*\*Audit errata.*?(?=\n[^>\n])', '\n', s, count=1, flags=re.S)

p='02_math/02_failure_modes.md'; s=remove_errata(read(p))
s=between(s, 'Each factor is O(', '---', c('A02-P1-wording')+'\n\nE6a reported relative errors 3.2%, 8.3%, 12.4% at τ=5,20,50; these are observations, not a monotonicity theorem.')
s=rep(s, 'so for small η the limit\npoints of FedAvg are stationary points of the **surrogate**', 'which identifies the first-order **surrogate**')
s=rep(s, 'A stochastic-approximation (mean-ODE)\nargument gives the limit points.', 'This establishes the first-order drift only. A limit-point claim requires additional stochastic-approximation conditions; it does not follow at fixed local step size.')
s=rep(s, '### Corollary 2a (dominance is quadratic in data share)', '### Corollary 2a (quadratic dominance in the epoch-based special case)\n'+c('A02-C2a'))
s=between(s, 'HetLoRA-style weights', '### Corollary 2d', c('A02-C2c'))
s=rep(s, 'So the surrogate weight of a top-only device', 'So the direct first-order coefficient of a top-only device')
s=between(s, 'No reweighting can repair this:', '**The four quiet channels**', c('A02-C2d'))
s=between(s, '## Proposition 3', '---', '## Proposition 3 (inverse-variance analogy)\n'+c('A02-P3')+'\n\nProof: 1/v_k is proportional to n_k τ_k exactly under that variance relation. This does not mean FedAvg estimates or enforces the relation.')
s=rep(s, 'For reporting set S and j ∈ S,', 'For reporting set S and j ∈ S with S∖{j} nonempty,')
s=between(s, 'At a stationary point of a heterogeneous problem', '---', c('A02-P4')+'\n\nThe one-step change is proportional to update disagreement. Fixed nonzero steps and heterogeneous gradients can sustain jitter; decreasing steps or coincident gradients can make it vanish. The stored MIFA comparisons are configuration-specific.')
s=rep(s, 'All numerical claims are reproduced by', 'Selected algebraic identities are checked by')
s=rep(s, '**The four quiet channels** (the fifth, depth allocation, is Corollary 2d), all multiplying the nominal weight:', '**Channels of unequal influence.** The first three combine as τ_kρ_k. Norm weighting changes the normalization jointly; LoRA cross-covariance is a matrix error rather than a scalar weight factor.')
s=s[:s.index('## What a fix must do')]+'''## Design implications
Shared frozen factors give exact matrix aggregation; work normalization removes the explicit local-step factor in the first-order approximation. Memory and empirical-Bayes weighting are candidate corrections for missing/noisy reports, conditional on their models, not guaranteed solutions. CHORUS did not consistently beat the tuned FedNova baseline. See `07_coverage_floor.md` for the scoped coverage results.
'''
save(p,s)

p='02_math/03_chorus.md'; s=remove_errata(read(p))
s=rep(s, 'The metaphor: every voice is heard, the loudest cannot drown the rest, and the song goes on when a\nsinger drops out.', 'CHORUS is a historical negative result: E18, E19 and C1 do not establish superiority over tuned FedNova with momentum. The statements below are conditional estimator identities.')
s=rep(s, '**Heterogeneity knobs, all exact.**', c('A03-capacity')+'\n\n**Heterogeneity knobs.**')
s=rep(s, '### Theorem 3.1 (posterior mean of the target)', '### Theorem 3.1 (posterior mean of the target)\n'+c('A03-T3.1')+' Assume a nonempty reporting set and positive total variances so the conditional posterior is proper.')
s=rep(s, 'The prefactor does not depend on client k\'s own variance.', c('A03-C3.3')+'\n\nThe prefactor does not depend on client k\'s own variance.')
s=between(s, 'Every client is represented by its optimal personal estimate.', '### Limits', c('A03-C3.4'))
s=rep(s, '**Drift model.**', c('A03-memory')+'\n\n**Drift model.**')
s=rep(s, '**Consequence.** For final-model quality,', '**Heuristic extension beyond the quadratic model.** For the proxy final-model quality,')
s=between(s, '**Consistency.** As η → 0:', '**Empirical status:', 'Consistency requires every target client to be represented and max_k v_k/τ² → 0. Learning-rate decay alone does not establish this for the plug-in estimator or its variance floors.')
s=between(s, 'Averaging over D_b coordinates makes', '## §7', c('A03-DL'))
s=rep(s, 'Server momentum or Adam can be applied to ĝ. With momentum β the transmitted noise grows (heavy-ball\nstationary variance ≈ 1/(1−β) larger), so increase c accordingly or treat it as tunable.', 'Server momentum or Adam can be applied to ĝ. The heavy-ball noise factor depends on both raw step and momentum; see `07_coverage_floor.md`, Prop. 7.5. A scalar adjustment for nonlinear training is a tuning heuristic.')
s=rep(s, '**calibrated staleness variance**', '**model-based staleness variance (calibration unvalidated in general)**')
save(p,s)

p='02_math/04_guarantees.md'; s=remove_errata(read(p))
s=rep(s, 'For every block and every client k ∈ J:', c('A04-T1')+'\n\nFor every block and every client k ∈ J:')
s=between(s, '**Consequences.**', '## Theorem 2', '''**Consequences and limits.** The ceiling is conditional on fixed other inputs and τ²>0. It can equal one (for example K=1). With K=5, uniform π and four other fresh reports with v_j=τ², it is 0.333. Misreporting one variance cannot exceed this fixed-input ceiling, but manipulating fitted hyperparameters is not covered. Every client retains the term π_kλ_k; recovering π requires representation and v_k/τ²→0. Permanent departure has no unconditional protection guarantee; see `06_early_departure.md`.
''')
s=rep(s, '(a) Under A4 with Gaussian errors, `ĝ_π = E[g_π|y]` minimises `E‖ĝ − g_π‖²` over **all** estimators.', '(a) Under the independent Gaussian model with known variances and a proper conditional posterior under the flat location prior, `ĝ_π = E[g_π|y]` minimizes conditional posterior squared error over all estimators.')
s=rep(s, '**Exact excess risk of any other rule:**', '**Exact excess risk of any other fixed linear unbiased rule:**')
s=between(s, '(c) If every client covering a block', '*Proof.* (a)', '(c) '+c('A04-T3c'))
s=rep(s, '(c) `Λ` is continuous in v and vanishes at\nv = 0 (absent mass excluded on fully covered blocks).', '(c) With no absent target mass, each v_k/(τ²+v_k) tends to zero under the ratio condition.')
s=rep(s, 'Let client j be in J.', c('A04-T4')+'\n\nLet client j be in J.')
s=between(s, '**Reading.** Both terms', '## Theorem 5', 'The innovation includes report noise as well as drift. Stationarity alone does not make either random innovation or participation jitter vanish. The recorded jitter comparisons are empirical configuration-specific results.')
s=rep(s, 'Assume A1–A3. Further assume:', c('A04-T5')+'\n\nAssume A1–A3. Further assume:')
s=rep(s, '**What the floor says about each method** (same theorem, different ω):', '**Terms in the conditional upper bound.** This is an upper error bound, not a lower-bound impossibility theorem. Its assumptions must be checked separately for each implementation:')
s=rep(s, '| **CHORUS** | `≤ 4Λ̄²/π_min`, Λ → 0 under Thm 3(c); V̄ minimised jointly with bias (Thm 2) | **yes** |', '| **CHORUS** | `≤ 4Λ̄²/π_min` if the sketch assumptions hold; Thm 2 concerns fixed model inputs | only under Thm 3(c); unproved for the implementation |')
s=between(s, '## Proposition 6', '## Proposition 7', '## Proposition 6 (innovation diagnostic)\n'+c('A04-P6')+'\n\n`NIS_k = ‖y_k − m_k‖² / [D(σ_k² + P^raw_k + d_k)]`. Under the model the numerator has expectation equal to the denominator. Biased or correlated errors invalidate that calculation.')
s=rep(s, '## Proposition 7 (secure aggregation)', '## Proposition 7 (secure aggregation)\n'+c('A04-P7'))
s=rep(s, '`Σu_k‖y_k‖²`, `Σu_ky_k`, `Σu_k`, `Σu_k²`.', '`Σu_k‖y_k‖²`, `Σu_ky_k`, `Σu_k`, `Σu_k²`, and the reporter count |J|.')
s=rep(s, 'λ_k → 1 with memory', 'λ_k → 1 only under the variance-ratio condition')
s=rep(s, 'Thm 4 (staleness-driven, not heterogeneity-driven)', 'Thm 4 (conditional perturbation bound)')
s=rep(s, 'Thm 5 with a vanishing floor (Thm 3)', 'Thm 5 conditional sketch; vanishing terms require Thm 3(c)')
save(p,s)

p='02_math/06_early_departure.md'; s=remove_errata(read(p))
s=between(s, '**Proposition 6.2', '## 6.4', '''**Proposition 6.2 (memory error including snapshot uncertainty).** Put δ=θ−θ̃ and e₀=∇F_k(θ̃)−m_k. The fundamental theorem of calculus gives

```
∇F_k(θ) − m_k = e₀ + H̄δ
∇F_k(θ) − ĝ_k(θ) = e₀ + (H̄ − diag h)δ.
```

Thus the first-order norm is at most ‖e₀‖+L‖δ‖; with an L₂-Lipschitz Hessian the second-order norm is at most
`‖e₀‖ + (‖∇²F_k(θ̃)−diag h‖ + L₂‖δ‖/2)‖δ‖`.
The displacement-only bounds require an exact snapshot. Diagonal quadratics remove curvature approximation error, but not snapshot error.

**Proposition 6.3 (sufficient protected radius).** For fixed τ²,P and κ>0 with P≤τ²,
`λ_k=τ²/(τ²+P+κ‖δ‖²/D)`. Since ω_k≥π_kλ_k, solving λ_k≥1/2 gives
`‖δ‖≤sqrt(D(τ²−P)/κ)`. This is sufficient, not necessary: the pooled component can also protect ω_k.
For the same P and τ², replacing positive q by positive r scales this sufficient radius by sqrt(q/r).
Changing estimates of P,τ² or κ invalidate an unconditional lifetime interpretation. If κ=0 and P≤τ² the bound holds at every displacement; P>τ² yields no radius from this argument.
''')
s=rep(s, 'Curvature-corrected memory only works when the Hessian is near-diagonal (toy).', c('A06-6.9'))
save(p,s)

p='02_math/07_coverage_floor.md'; s=read(p)
s=rep(s, 'block-separable heterogeneity or linear tilts.', 'block-separable heterogeneity or linear tilts, and the exogenous observation model stated below.')
s=rep(s, 'Let ĝ_b be any estimator', 'Assume n_b≥1 (if no client reports, an unrestricted unknown mean has infinite minimax risk). Let ĝ_b be any estimator')
s=rep(s, 'of the blocks it trains (C_k fixed; local steps, learning rates, crashes and minibatch noise arbitrary).', 'of the blocks it trains (C_k fixed). Initialization and F are independent of the perturbations. Reports, local choices, participation and noise are measurable functions only of the permitted gradient-oracle transcript and exogenous randomness independent of unobserved perturbations. No private-loss values, data-dependent initialization/sketches or other side channels may reveal unobserved perturbations.')
s=between(s, 'Reading: under separable heterogeneity', '**Corollary 7.1a', c('R-persistent')+'\n\nUnder the exogenous observation model this offset bound applies to every permitted server rule. Linear tilts with independent blocks give constant covariance as a special case; real data-dependent initialization requires a separate argument.')
s=rep(s, 'with random availability the weights become ∝ π_k ρ_k, Thm 2 of `02`', 'with random availability use expected normalized reporter weights ρ_k, which already include π_k; the full update needs E[τ_eff times the normalized coefficient]')
s=rep(s, 'w_k ∝ π_k ρ_k: Thm 2 of `02`, and the identity below gains a reweighting term.', 'use expected normalized reporter coefficients; ρ already contains π, and the full update includes its joint factor τ_eff. The identity below assumes full participation.')
s=between(s, 'Under the random-effects model, `E‖∇_low F_Out‖²`', '**Theorem 7.1′', c('A07-P7.6')+'\n\nA finite refit only upper-bounds the achievable improvement from that refit procedure; it is not an exact computation of the global infimum.')
s=rep(s, 'is a linear tilt, `F_k(θ) = F(θ) + β_k·θ`.', 'is a linear tilt, `F_k(θ) = F(θ) + β_k·θ`, with the same independent initialization and exogenous allowed-oracle/no-side-information conditions as Thm 7.1s.')
s=rep(s, 'SA-FL (Yang et al., ICML\'24) shows that a client that *never*\nparticipates is unlearnable.', 'SA-FL (Yang et al., ICML\'24) establishes a worst-case PAC limitation under incomplete client participation and studies server assistance.')
s=between(s, 'Let a weak client k ∈ Out_b report its top block,', 'Predicting `β̂', 'Let a weak client k ∈ Out_b have observable top offset β_{k,t}. Assume known means to isolate the offset term. '+c('A07-knownmu')+'\n\n'+c('A07-T7.2')+'\n\n')
s=between(s, '**[measured]** On the small net (K6)', '**Proposition 7.4', c('N-K6'))
s=rep(s, 'r − 1 ≤ n ≤ r + 1:  +∞  (interpolation peak)', 'r − 1 ≤ n ≤ r + 1:  +∞ only if tr Σ_e > 0 (positive-noise interpolation peak)\nΣ_e = 0: risk = ‖B‖_F²(1−n/r) for n<r; risk = 0 for n≥r')
s=between(s, 'The server knows neither r nor R².', '## 7.4', 'The server knows neither r nor R². Centered ridge regression with a selected leave-one-client-out score is a heuristic guard, not the exact population threshold above. Mean estimation, λ selection, dependent folds and noisy predictors require their own risk analysis. The threshold is exact only in the stated Gaussian OLS population model.')
s=rep(s, 'Any averaging horizon beyond R* makes coverage strictly better.', 'Within this stationary proxy and equal-curvature model, an averaging horizon beyond R* makes coverage strictly better.')
s=rep(s, 'coverage is always the better allocation whenever τ_low² > 0.', 'the stationary proxy favors coverage if its other inputs stay fixed and τ_low²>0; this is not a transient convergence guarantee for a decaying-step run.')
s=rep(s, 'Device compute is\n  unchanged by construction (in executed FLOPs on GPT-2 small: top/full 0.700 measured vs the 0.704 allocated).', 'Expected planned compute is matched in the chosen cost model. Measured top/full=.699915 versus allocated .703546 means about .52% excess before crash effects and setup overhead.')
s=between(s, 'So ⌊0.52·s⌋ checkpointed full-depth steps fit any device', '- **Borrowing', c('R-device')+'\n')
s=between(s, '  offsets. **Measured on GPT-2 (D2,', '- Borrowing hurt', '  offsets and an exogenous allowed-oracle history. '+c('R-D2')+' '+c('R-D2-raw')+'\n')
save(p,s)

p='PROJECT_PLAN.md'; s=read(p)
s=rep(s, 'where λ ≥ 0 is the unique scale with', 'where λ ≥ 0 is a scale satisfying')
s=rep(s, '**Step 3: normalized update.**', c('AP-cap')+'\n\n**Step 3: normalized update.**')
save(p,s)

p='02_math/01_setup.md'; s=read(p)
s=rep(s, 'The convergence theorem (Thm 5 in `04`) needs only A1–A3.', 'The conditional convergence sketch (Thm 5 in `04`) additionally needs predictable coefficients and its stated bias, variance and drift bounds; those are unproved for the plug-in implementation.')
s += '\n## 1.7 Scope of the coverage results\n\n'+c('R-sequential')+'\n\n'+c('R-persistent')+'\n\nGaussianity, common covariance, independence across clients, the linear-tilt model, PL, and independent initialization/oracle noise have not been validated for GPT-2. Numerical checks of model identities do not establish these empirical assumptions.\n'
save(p,s)

p='SUBMISSION.md'; s=read(p)
s=rep(s, 'Every number below traces to a file in `code/results/` and an entry in `WORKLOG.md` (session 2026-10-24 unless noted).', 'Revised 2026-10-26 against the independent audit. Later results are independently reducible from stored records; some historical E2–E16 statistics lack per-seed artifacts. See `AUDIT_FIXES.md` for the applied corrections and unresolved evidence limits.')
s=between(s, '**Plain-language summary.**', 'On a 3-layer numpy testbed,', '''**Plain-language summary.** Top-only training gives a weak client's data no direct lower-layer gradient report. Under independent block-separable random perturbations, independent initialization, and reports generated only by the allowed gradient oracles and exogenous randomness, Theorem 7.1s bounds how well any server rule can estimate the target gradient from that transcript. The bound depends on the perturbation variance at the current iterate; a positive time-uniform floor needs a positive variance lower bound along training. These assumptions have not been established for GPT-2. D2 observes cross-block predictability within domains and poor transfer of the tested predictor to held-out domains; it neither measures a Gaussian oracle floor nor rules out other predictors.

**COVER reallocates a weak client's budget to fewer full-depth steps.** This removes the missing-observation term in the model when all target clients report each block; it does not remove every noise, bias or loss term. On the measured GPT-2 T4 configuration top/full FLOPs=.699915. The implemented allocator uses .703546, approximately .52% above planned equality before crashes and setup overhead. Checkpointing has ratio .520569 and lower incremental peak allocated memory in that configuration. This is not a guarantee for every device. The small-net checkpointing experiment simulates a step budget; actual GPT-2 checkpointed training fails M6, with three blow-ups in ten runs. Borrowing is optimal under known-moment Gaussian assumptions (or among linear predictors under second moments), but its implemented guard is heuristic and the recorded training benefit is unreliable.

''')
s=rep(s, '**Status.** At LM scale COVER is a *conditional* win: switch it on when the Step-0 measurement shows large\n  lower-layer heterogeneity, not by default.', '**Status.** '+c('R-gating'))
s=rep(s, 'Full spec, Flower/PEFT mapping and overhead:', c('R-design-clip')+'\n\nThe diagram describes expected planned work under a chosen cost ratio; it is not an exact realized-compute identity.\n\nFull spec, Flower/PEFT mapping and overhead:')
s=rep(s, '**Plainly:**', c('N-R4')+'\n\n**Plainly:**')
s=rep(s, 'block-separable (independent lower- and top-layer parts), then at every round,', 'block-separable (independent lower- and top-layer parts), with independent initialization and reports restricted to permitted gradient oracles plus exogenous randomness, then at every round,')
s=rep(s, '  No Gaussianity is needed.', '  No Gaussianity is needed. A positive time-uniform floor also requires covariance bounded away from zero along the trajectory.')
s=rep(s, '  heterogeneity. *Sketch:*', '  heterogeneity with the same exogenous oracle and initialization assumptions. *Sketch:*')
s=rep(s, '  an interpolation peak near n ≈ r.', '  an infinite interpolation peak near n ≈ r only with positive residual noise; noiseless risk is zero for n≥r.')
s=rep(s, 'The cross-fitted R² > 0 guard is\n  its finite-sample test.', 'The selected centered-ridge cross-validation guard is a heuristic, not this population test.')
s=rep(s, '  `R* = [D_low v_low + (1−c) D_top v_top]/(c s D_low τ_low²)`.', '  `R* = [D_low v_low + (1−c) D_top v_top]/(c s D_low τ_low²)`. This is a stationary equal-curvature proxy, not a transient convergence guarantee under learning-rate decay.')
s=rep(s, '## 5. Main results', c('A07-P7.6')+'\n\n## 5. Main results')
for heading,cid in [('### 5.2','N-WP2'),('### 5.5','N-WP3'),('### 5.6','N-slack'),('### 5.7','N-C3')]:
    pos=s.index('\n',s.index(heading)); s=s[:pos+1]+c(cid)+'\n\n'+s[pos+1:]
s=rep(s, 'peak activation memory above the resident model', 'peak allocated CUDA memory above the resident baseline (including temporary tensors and gradients)')
s=between(s, '- **Equal compute holds in FLOPs.**', '- **The old memory rule', '- **Cost accounting.** '+c('D-cost')+'\n- **Checkpointing scope.** '+c('D-ckpt')+' '+c('R-device')+'\n')
s=between(s, 'Pre-registration: WORKLOG session 2026-10-25, committed before launch', 'Arms: FedNova-clip', 'Protocol: WORKLOG session 2026-10-25, commit 7848265. '+c('R-prereg-LM2')+' X/S1 and checkpointing use Kaggle T4 fp16; H uses the laptop. '+c('R-sketch-platform')+'\n')
s=rep(s, '| S1 (IID), F_π | +0.025, 0/10 (t p 3e-5) | +0.024, 0/10 |', '| S1 (IID), F_π | +0.024991, 0/10 (t p 3e-5) | +0.021703, 0/10 |')
s=rep(s, '| H (ρ = 0.5), F_π | +0.024, 0/10 (t p 0.002) |', '| H (ρ = 0.5), F_π | +0.023490, 0/10 (t p 0.002) |')
s=rep(s, '0 (seed 75 spiked to 3.51 and recovered)', '1/10 (seed 75 crossed the pretrained-loss threshold and recovered)')
s=rep(s, 'The honest sketch costs nothing; the result holds without weak clients\' full-depth gradients', 'M7 is a final-metric win; it does not establish zero instability or zero causal performance cost versus all-sketch')
s=rep(s, 'but with a 3× larger, significant gain in X and a much smaller reallocation\ncost.', 'with a descriptively larger mean gain in X. The protocols, seeds and some platforms differ, so the ratio to LM1 does not isolate clipping causally.')
s=between(s, '**Reading.** On GPT-2, COVER pays', '### 5.11', c('R-gating')+' The main clipped arm still has one threshold blow-up in 30 runs; the reach-sketch arm has one in ten.')
s=rep(s, '| seed 61, start point | 0.15 | ≥ 0.94 |', '| seed 61, start point | 0.15 | 1.23 |')
s=between(s, '- **Not separable.**', '## 6. Claims table', c('R-D2')+'\n\n'+c('R-D2-raw')+'\n\nScope: three exploratory diagnostics, two seeds, one domain mix. Twenty shards share five domains; they are not twenty independent domains. The noise-corrected ratios are estimated held-out prediction errors, not population Schur complements.')
s=rep(s, 'under block-separable heterogeneity |', 'under block-separable heterogeneity and exogenous allowed-oracle/initialization assumptions |')
s=rep(s, 'fits wherever top-only fits;', 'lower incremental peak on the measured configuration;')
s=rep(s, '| 22 | Equal compute holds in executed FLOPs on GPT-2 | **measured** (top/full 0.700 vs 0.704 allocated) |', '| 22 | Planned compute approximately matches the measured GPT-2 ratio | **measured** (top/full .699915 vs .703546 allocated; .52% excess before crashes/setup) |')
s=rep(s, '| 11 | The whole scheme beats every baseline on F_π (S2/REV/O/L), mixture up vs FedNova |', '| 11 | COVER beats the listed baseline methods on F_π (S2/REV/O/L); its capped-π variant is better in REV; mixture up vs FedNova |')
s=rep(s, 'with tightness (Thm 7.1′) and a finite-sample guard', 'with model-conditional tightness (Thm 7.1′); the empirical guard is heuristic')
s=rep(s, 'FedPLT, LEFF (≈2× backward cost models, no trade-off); **TimelyFL (2304.06947): its scheduler already cuts local epochs to 1 before cutting depth, a heuristic with no theory or test**', 'FedPLT uses explicit configuration-dependent costs; LEFF discusses efficiency versus approximation error. TimelyFL (2304.06947) evaluates a scheduler that prefers depth while reducing epochs; no controlled test of our exact s-versus-s/2 comparison was identified')
s=rep(s, 'DepthFL\'s final venue.', 'DepthFL is confirmed at ICLR 2023.')
s=rep(s, '**Status.** COVER is a win when lower-layer heterogeneity is high. Gate it per deployment with the Step-0 τ²_low\n  measurement.', '**Status.** '+c('R-gating'))
s=rep(s, 'Apart from §5.8 every experiment is a numpy MLP with synthetic teachers.', 'Sections 5.8–5.11 concern GPT-2; the earlier training testbeds are numpy MLPs with synthetic teachers.')
s=rep(s, 'Memory-bound devices are better served by activation\n   checkpointing (§5.7).', 'Checkpointing has measured memory benefits, but its GPT-2 M6 criterion fails; superiority on memory-bound deployments is unestablished.')
s=rep(s, 'allocation (Thm 7.1 applies to it with Out = everyone).', 'allocation (that client is in Out_b for each block). Pre-departure history can remain informative, so the static theorem alone does not prove a sequential departure floor.')
s=rep(s, 'Most of E1–E16 kept only rounded\n    summaries, so they can be checked seed by seed only by rerunning their (deterministic) scripts.', 'Most of E2–E16 kept only rounded summaries. Some original numerical diagnostics are missing; rerunning would produce new evidence rather than independently recover the historical run.')
s=rep(s, '### 5.1 Equal-compute', '### 5.1 Equal-compute')
# Direct rounding corrections restricted to known table cells.
s=s.replace('−0.140', '−0.139490').replace('1.682', '1.681482')
s=rep(s, '## Appendix A.', c('D-api')+'\n\n## Appendix A.')
save(p,s)

p='README.md'; s=read(p)
s=between(s, '## Status (', '## Start here', '''## Status (2026-10-26, audit corrections applied)
- COVER uses FFA-LoRA, FedNova-uniform aggregation and a tuned server optimizer, reallocating weak-device work to full-depth steps under a cost model. LM2 clips each layer-block report at twice the reporter median norm before aggregation.
- The static floor separates a distribution-free independent-offset bound from a Gaussian minimax mean-estimation term. Sequential results require independent/exogenous allowed-gradient observations and initialization, plus block-separable perturbations or Gaussian linear tilts as specified in `02_math/07_coverage_floor.md`. A positive time-uniform floor needs a positive covariance lower bound along the trajectory. These are conditional results, not a universal GPT-2 impossibility theorem.
- Stored LM2 X results reproduce: mean difference −0.115863 nats, 9/10 wins, paired t p=.012937. M1–M3 and M7 pass; M4–M6 fail. S1/H worsen. Reach-sketch wins 10/10 on the final metric but has one threshold blow-up (seed 75); checkpointing has three in ten.
- Step-0 heterogeneity is exploratory, not a validated deployment switch. D2 shows poor transfer of the tested predictor across held-out domains; it does not establish an oracle floor or exclude other predictors. Its underlying gradient/fold data were not retained.
- Measured T4 top/full FLOPs=.699915 versus .703546 allocated (about .52% excess before crashes/setup). Checkpointed full depth has lower incremental peak memory in the measured configurations, not a guarantee for every device. Its GPT-2 training result is unstable.
- CHORUS remains a negative result against tuned FedNova. Flower wiring is proposed and untested.
- `AUDIT_FIXES.md` records applied corrections, validation, and unresolved evidence. The independent audit remains available in the parent directory; its original verdicts describe the pre-fix commit.

''')
s=rep(s, 'weights are ≈ quadratic in data share', 'weights are quadratic in data share only when local steps are proportional to data size')
save(p,s)

p='03_design/algorithm_spec.md'; s=read(p)
s=rep(s, 'Devices that cannot hold full-depth activations stay top-only by\nuse **activation checkpointing**', 'Devices that cannot hold full-depth activations can test **activation checkpointing**')
s=rep(s, '**Blocks** = one B per layer.', '**Aggregation blocks** collect the three B matrices per GPT-2 layer (c_attn, attention c_proj and MLP c_proj).')
s=rep(s, 's = ⌊s_k(budget) · c_top/c_full⌋', 's = ⌊s_k(budget) · c_top/c_full + u⌋, u ~ U(0,1)')
s=rep(s, 'aggregate, per block l (DEFAULT):', 'aggregate, per block l (DEFAULT):\n    for LM2 -clip arms: cap each report norm at 2 × median reporter norm for l, preserving direction')
s=rep(s, '← guard (Prop 7.4)', '← empirical heuristic guard (not the population guarantee of Prop 7.4)')
s=rep(s, '## 4. Flower mapping (Message API, docs v1.41.x as checked in `01_research/G_tooling_flower_peft.md`)', '## 4. Proposed Flower mapping (version must be pinned and integration tested)\n'+c('D-api'))
s=rep(s, '## 5. Overhead', '## 5. Overhead\n'+c('D-cost')+'\n\n'+c('D-ckpt')+'\n\n'+c('D-memory')+'\n\n'+c('D-server')+'\n\n'+c('R-device'))
s=rep(s, '**the same** (⌊', '**same expected planned cost in the model** (⌊')
s=rep(s, 'device activation memory (GPT-2 small, measured peak above the model)', 'incremental peak allocated CUDA memory (GPT-2 small; includes temporaries and gradients)')
s=rep(s, 'By Thm 7.1 it is coverage-restricted, so it keeps the same floor.', 'Thm 7.1 bounds its fixed-parameter risk under the observation model; extending this through training needs the additional conditions of Thm 7.1s or 7.1′.')
s += '\n### Realized work under crashes\n\nFor planned integer S>0 and crash probability d, with a crash uniformly selecting completed work in {0,…,S−1}, E[completed|S]=(1−d/2)S−d/2. If S can be zero, average this as (1−d/2)E[S]−(d/2)P(S>0). Zero-step clients do not report. Thus unbiased rounding of the planned budget does not ensure exact equality of executed work or reporter weights after crashes. Setup/sketch and diagnostic costs must be added separately.\n'
save(p,s)

p='01_research/G_tooling_flower_peft.md'; s=read(p)
s=s.split('\n',1)[0]+'\n\n'+c('D-api')+'\n\nThe independent audit checked documented API shapes, not an installed end-to-end Flower application. Any version numbers below are historical documentation observations, not validated dependency pins.\n\n'+s.split('\n',1)[1]
save(p,s)

p='01_research/sweep/NOVELTY.md'; s=read(p)
s=rep(s, "DepthFL's final venue is unverified", 'DepthFL is confirmed at ICLR 2023')
s=rep(s, 'heterogeneity) and the demonstrated experiments.', 'heterogeneity and exogenous allowed-oracle/initialization assumptions) and the demonstrated experiments.')
s=rep(s, 'SA-FL (ICML\'24): never-participating *clients* unlearnable.', 'SA-FL (ICML\'24): a worst-case PAC limitation under incomplete participation.')
s=rep(s, 'FedPLT (2605.02337) and LEFF: backward ≈ 2× forward cost models, no trade-off.', 'FedPLT (2605.02337; separate from its PIMRC 2025 predecessor) uses explicit cost parameters. LEFF discusses efficiency versus approximation error.')
s=rep(s, 'which justifies the cross-fitted guard.', 'which motivates, but does not prove validity of, the selected centered-ridge cross-validation guard.')
s=rep(s, 'The correction (momentum per se does not lengthen the horizon) is ours.', 'The stationary heavy-ball formula is classical AR(2) algebra; at fixed effective step, momentum lengthens the horizon by less than one round.')
s=rep(s, 'TimelyFL\'s priority implies it without testing it', 'TimelyFL evaluates its scheduler; we did not identify an isolated equal-budget test of this priority')
s += '\n## Audited related-work scope (2026-10-26)\n\n'+ '\n\n'.join('**'+cid+'** — '+c(cid) for cid in ['L01','L02','L03','L04','L05','L07','L08','L09','L10','L11','L12','L13','L15'])+'\n'
save(p,s)

p='01_research/references.bib'; s=read(p)
m=re.search(r'(@\w+\{yang2025fedlorasurvey,.*?)(?=\n@|\Z)',s,re.S); assert m
entry=m.group(); fixed,n=re.subn(r'author\s*=\s*\{[^}]*\}', c('R-bib-author'),entry); assert n==1
s=s[:m.start()]+fixed+s[m.end():]
# Tag uncertainty as audit scope, without changing unverified bibliographic metadata.
inv=json.loads((OUT/'bibliography_inventory.json').read_text(encoding='utf-8'))
save(p,s)

p='01_research/bib_verification.md'; s=read(p)
s=rep(s, '**Result: 54 verified, 11 fixed, 0 unverified, 0 not found, 6 skipped.**', '**Historical author-reported result:** 54 verified, 11 fixed, 0 unverified, 0 not found, 6 skipped. This is not the independent audit verdict.\n\n**Independent audit follow-up (2026-10-26):** of 71 entries, 15 were confirmed, 54 remained unverified, one was imprecise and one was wrong. The missing Chengqi Zhang author in `yang2025fedlorasurvey` is now restored against https://ijcai.org/proceedings/2025/1196 . The other verification limits remain; see `bibliography_audit_status.md`.')
s=rep(s, 'The only difference was author order', 'The historical review reported the only difference as author order')
save(p,s)

p='WORKLOG.md'; s=read(p)
notice='''## Session 2026-10-26 — audit corrections applied

This dated correction supersedes the affected interpretations in older session notes. Historical protocols, chronology and raw experiment records are retained; correcting a claim does not authenticate launch timestamps or supply missing data. See `AUDIT_FIXES.md` for the correction manifest and test results.

'''
for cid in ['R-LM2-S1','R-sketch-blowup','R-sketch-platform','R-prereg-LM2','R-D2','R-D2-raw','R-gating','N-WP2','N-WP3','N-slack','N-C3','N-R4','N-LM1','N-E1E16','N-E17E19','N-C1','N-K13','N-Knegative','N-K6','P-prereg']:
    notice += '**'+cid+'** — '+c(cid)+'\n\n'
pos=s.index('\n'); s=s[:pos+1]+'\n'+notice+s[pos+1:]
s=rep(s, '❌ S1 +0.025 / +0.024; H +0.024 / +0.021', '❌ S1 +0.024991 / +0.021703; H +0.023490 / +0.021')
s=rep(s, 'Seed 75 spiked (3.51) and recovered instead of blowing up:', 'Seed 75 crossed the registered blow-up threshold (3.51) and then recovered; it counts as one blow-up in ten:')
s=rep(s, 'gate it with the Step-0 τ²_low measurement.', 'Step-0 τ²_low remains an exploratory diagnostic, not a validated gate.')
s=rep(s, 'Equal compute holds on GPT-2 in executed FLOPs; checkpointing fits where top-only fits', 'GPT-2 planned compute approximately matches measured FLOPs; checkpointing has lower incremental peak on tested configurations')
s=rep(s, 'block-separable heterogeneity, *every* rule', 'block-separable heterogeneity and exogenous allowed-oracle/initialization assumptions, *every* permitted rule')
s=s.replace('0 unverified, 0 not found. All 62', '0 unverified, 0 not found in that author review; the independent audit retained 54 unverified entries and found a missing survey author (now fixed). All 62')
save(p,s)

p='code/lm/analyze_lm2.py'; s=read(p)
s=rep(s, '    print("\\ndescriptive: worst-client CE and per-world tables")', '''    # Use the same registered threshold for secondary arms. Recovery does not erase a crossing.
    for label, tab, arm in (("checkpointed", ck, "COVER-ckpt-clip"), ("reach sketch", sk, C)):
        bad_secondary, n_secondary = blowups(tab, arm, worlds=("X",))
        print(f"   (descriptive) {label} blow-ups in {n_secondary} runs: {bad_secondary or 'none'}")

    print("\\ndescriptive: worst-client CE and per-world tables")''')
save(p,s)

def finish():
    p='02_math/07_coverage_floor.md'
    save(p,rep(read(p),'A finite refit only upper-bounds the achievable improvement from that refit procedure; it is not an exact computation of the global infimum.',"A finite refit's achieved improvement is a lower bound on the true global slack Δ_low; it does not compute the global infimum. When Π_out=0, use ∇_low F_π=0 directly without defining F_Out or dividing by Π_out."))
    p='02_math/04_guarantees.md'
    save(p,rep(read(p),'If τ² → 0 instead (homogeneous clients), λ → 0 but then `∇F_k ≡ ∇F_π`, so misweighting costs nothing\n(the bound in (b) is a product of the two small quantities).','If offsets vanish, misweighting costs nothing in that model because the client gradients coincide. The limit of λ still depends on v_k/τ²; τ²→0 alone does not fix it.'))
    p='SUBMISSION.md'; s=read(p)
    s=rep(s,'wall), DepthFL is confirmed at ICLR 2023. Most `references.bib` metadata has not been checked against the publisher (audit,','wall). DepthFL is confirmed at ICLR 2023. Most `references.bib` metadata has not been independently confirmed against the publisher (audit,')
    s=rep(s,'- (b) Activation memory: measured on a T4, checkpointed full depth fits wherever top-only fits (0.52·s steps at equal\n  FLOPs, §5.9). Other devices (phones, NPUs) have other kernels and overheads.','- (b) Memory: checkpointed full depth has lower incremental peak allocated memory on the tested T4 configurations (§5.9). End-to-end fit, including persistent state and sketch setup, must be checked per device and configuration.')
    save(p,s)
    bib='# Independent bibliography status after corrections\n\nThe previous author review and the independent audit have different scopes. Unverified means not independently confirmed, not false. Only the missing survey author is corrected here; no missing source evidence is invented.\n\n| Key | Status | Evidence / limit |\n|---|---|---|\n'
    for row in inv:
        status='CORRECT (author list repaired)' if row['key']=='yang2025fedlorasurvey' else row['verdict']
        bib+=f"| {row['key']} | {status} | {row['evidence'].replace('|','/')} |\n"
    save('01_research/bibliography_audit_status.md',bib)
    records=[]
    for row in ledger:
        if row['verdict']=='CORRECT':
            continue
        cid=row['id']
        if cid.startswith('A02'): dest=['02_math/02_failure_modes.md']
        elif cid.startswith('A03'): dest=['02_math/03_chorus.md']
        elif cid.startswith('A04'): dest=['02_math/04_guarantees.md']
        elif cid.startswith('A06'): dest=['02_math/06_early_departure.md']
        elif cid.startswith('A07') or cid in ['R-sequential','R-persistent','R-availability']: dest=['02_math/07_coverage_floor.md']
        elif cid=='AP-cap': dest=['PROJECT_PLAN.md']
        elif cid.startswith('L'): dest=['SUBMISSION.md','01_research/sweep/NOVELTY.md']
        elif cid=='R-bib-author': dest=['01_research/references.bib','01_research/bib_verification.md']
        elif cid.startswith('D-'): dest=['03_design/algorithm_spec.md','SUBMISSION.md']
        elif cid.startswith('N-') or cid.startswith('P-') or cid=='R-prereg-LM2': dest=['WORKLOG.md','SUBMISSION.md']
        else: dest=['SUBMISSION.md']
        if cid=='N-K6': dest+=['02_math/07_coverage_floor.md']
        if cid=='D-api': dest+=['01_research/G_tooling_flower_peft.md']
        status='LIMIT DISCLOSED; EVIDENCE STILL UNVERIFIABLE' if row['verdict']=='UNVERIFIABLE' else 'STATEMENT CORRECTED / SCOPE NARROWED'
        records.append(dict(id=cid,previous_verdict=row['verdict'],status=status,files=dest,corrected_statement=c(cid)))
    (HERE/'correction_status.json').write_text(json.dumps(records,indent=2,ensure_ascii=False),encoding='utf-8')
    report='''# Audit corrections — 2026-10-26

Applied locally to the checkout based on `5bbb1ae2357adb14e6724356566a4c43f96995ca`. No training results were altered and no changes were pushed. The independent audit in the parent directory describes the pre-fix revision; its verdict counts are historical, not a post-fix score.

The theorem and result statements are narrowed to the evidence available. This does not validate previously untested Gaussian/iid/common-covariance effects, independent oracle noise/initialization, PL, linear-tilt dynamics or a deployment threshold for GPT-2. No new GPU experiment or Flower integration test is claimed. D2 underlying gradients, historical run provenance and many bibliography checks remain unavailable.

LM2 X retains its conditional win. M1–M3 and M7 pass; M4–M6 fail. Reach-sketch final-metric wins coexist with one threshold blow-up; checkpointing has three. The analyzer now prints both secondary-arm blow-up counts using the existing preregistered definition.

Validation outputs and a runnable test harness are in `../remediation/`; see `../remediation/verification.md`. Every non-CORRECT finding from the 95-item audit is accounted for below. “Statement corrected” means the assertion was repaired or narrowed; it does not turn an untested empirical assumption into a verified fact.

| Audit ID | Previous verdict | Disposition | Files |
|---|---|---|---|
'''
    for r in records:
        report+=f"| {r['id']} | {r['previous_verdict']} | {r['status']} | "+', '.join('`'+x+'`' for x in r['files'])+' |\n'
    report+='\n## Corrected claim text\n\n'
    for r in records:
        report+='### '+r['id']+'\n\n'+r['corrected_statement']+'\n\n'
    save('AUDIT_FIXES.md',report)
    for p, text in pending.items():
        (SRC/p).write_text(text, encoding='utf-8', newline='\n')
    for p in changes:
        changes[p]['after_sha256']=hashlib.sha256((SRC/p).read_bytes()).hexdigest()
    (HERE/'changes.json').write_text(json.dumps(changes,indent=2),encoding='utf-8')
    print(json.dumps({'changed_files':len(changes),'paths':list(changes)},indent=2))

if __name__ == '__main__':
    finish()
