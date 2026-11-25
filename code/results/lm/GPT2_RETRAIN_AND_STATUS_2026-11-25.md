# GPT-2: what the 2026-11-25 math changes mean for trained runs, and how far GPT-2 is behind

Written 2026-11-25 after the Lean review and fixes (`lean/REVIEW_2026-11-25.md`, `AUDIT_DISCREPANCIES.md` §H).
Code conformance with the corrected math: `code/check_review_2026_11_25.py` → `code/results/check_review_2026_11_25.txt`
(19/19 PASS).

## 1. Retraining list — runs already trained whose section changed

**None of the trained GPT-2 runs need retraining because of the 2026-11-25 changes.** No GPT-2 code was changed:
`code/lm/fedlora.py` md5 is still `e5e4be071253ae2d732dcbc2b375e8f0`, and `fedlora_fast.py` / `run_fast.py` are
unchanged. `fedlora.py` implements only the following, and none of these formulas changed:
- COVER: equal-compute full-depth steps for weak clients.
- FedNova-uniform aggregation of y = Δ/(lr·steps).
- Report clipping at 2× the median.
- Heavy-ball server step (η_s, β), tuned per world, not derived from theory.
- Minibatches sampled with replacement.

| 2026-11-25 change | Used by trained GPT-2 runs? | Retrain? | Note for the future GPT-2 campaign |
|---|---|---|---|
| 10 Lemma DQ2: WOR ≤ WR and a_eff ∈ [1,a] only for ηh ≤ 1 | No. GPT-2 never ran `-rr`; `fedlora.py` samples with replacement (`rng.integers`) | No | **Important.** On GPT-2, per-step lr·h along the gradient is 0.7–14 for clients 1–4 and lr·λ_max reaches 90 (`curvature_X_seed100`). That is mostly the regime ηh > 1, where DQ2 gives **no** guarantee. A GPT-2 `-rr` arm must be preregistered as empirical, with no predicted gain. |
| 10 R4 `client_risk` (was a tautology), `dq_unique`, `dq_mono_own` | No. DQ never ran on GPT-2 | No | The formulas the DQ arm would use are unchanged (`dq_weights` = w*, check A1–A5). |
| A11: n_eff cap fails for x∈(1,2) only for odd a | No. `fedlora.py` uses FedNova normalisation, no n_eff weighting | No | GPT-2 has clients with lr·h ∈ (1,2) (client 2 at the start, 1.41): there the cap fails for odd step counts (check F1). Weak clients' steps are drawn with stochastic rounding, so odd counts occur. |
| 09 `-k0.5` gain = (√185−5)/16 ≈ 0.538, not 0.5 | No. Kalman memory never ran on GPT-2 | No | For a port: q = r·s², R = s²(1−2p_k+Σp²). The gain depends on R, so `-k0.4` ≠ any fixed `-g` gain (check D1). |
| 09 τ̂² "bias exactly q" holds before truncation only; τ̂² independence = diagonal C | No | No | The code truncates at 0 (`max(...,0)`), which makes τ̂² biased upward (check B2). Expected; it only changes the wording. |
| 06 Prop 6.3 needs P ≥ 0 | No. Early departure not on GPT-2 | No | — |
| 08 T1a / theory O8(a′): fixed point ν/Σν (was ν) | Only through `curvature.py`'s φ prediction, which does not use ν | No | In the GPT-2 setup client 0 has availability 1 and mid-drop 0, so P(no reporter) = 0 and Σν = 1: the old and corrected forms coincide. |
| O2b ≥ 8/9, O5b κ=1 iff W=1, Prop W minimiser, YW ⇒ R_HB, Thm 5 chain | No. None is used by `fedlora.py` | No | Prop W (`baw`) code weights are the proved unique minimiser (check C1). |
| Scope labels (03, 04, 07, 08, 09, 10, theory) | No | No | — |

**Small net (not GPT-2), for completeness.** The dev-only `-rr` results (`code/results/dq/dev_dq*`, seeds 0–4) stay valid
as measurements. Do not attribute them to the DQ2 guarantee unless ηh ≤ 1 holds there.

**Rule from now on.** Whenever a formula that `fedlora.py` / `fedlora_fast.py` implements changes, add a row here
listing the result files (`code/results/lm/*.jsonl`) and seeds that must be re-run.

## 2. GPT-2 results so far (about 470 training runs, about 40 GPU-h, all frozen `fedlora.py`)

| Exp | World(s) | Seeds | Result |
|---|---|---|---|
| LM1 (no clip) | X, H, S1 | 60–69 | X: COVER −0.037 F_π (9/10, n.s.), weak −0.23; H, S1: COVER **+0.044** worse (0/10) |
| LM2 (clip, preregistered) | X, H, S1 | 70–79 | X WIN (M1 −0.116, 9/10); H/S1 regret ≈ +0.024 (M4 FAIL); 1 blow-up in X (M5 FAIL); reach sketch −0.142 (10/10) |
| **LM3** (preregistered) | X | 80–99 | **PASS**: −0.145 F_π (19/20, p 1.9e-6), weak −0.387 (20/20), 0 blow-ups |
| **LM5** (preregistered) | X, reach sketch | 80–99 | **PASS**: −0.151 (20/20) |
| **LM4** no-regret (preregistered) | H, S1 | 80–99 | **FAIL**: +0.0255 (H), +0.0241 (S1), 0/20 each |
| LM6 T=120 (preregistered) | X 110–121, H 110–117 | — | **Queued on d1 since 2026-11-24 15:45 IST** (~18–20 h). Results and analysis script not in the repo yet; this container cannot reach d1. |
| Engine check Part A | X | 80–99 | Same d1 queue; fp32 test FAILED the CE bar 2/4, so the engine is NOT verified |
| Diagnostics (exploratory) | X | 60, 61, 100 | Separability: top layers predict 83–92 % of lower-layer offsets within a domain and about 0 for a new domain (Thm 7.1s premise fails). Curvature: T1 φ prediction fails (lr·h ≫ 1). |

Current GPT-2 claim: COVER-clip gains about 0.15 nats when devices differ (X) and costs about 0.025 when they do not (H, S1).

## 3. How far GPT-2 is behind the research

On GPT-2 only the **Round-1 method (COVER-clip vs FedNova-clip)** has been tested. Everything developed since is
absent on GPT-2:

| Method / claim (current research) | Small net / M0 status | GPT-2 |
|---|---|---|
| COVER-clip | done | **done** (LM1–LM5), LM6 pending |
| COVER+DC (EB-DFC, `02_math/08`) | strong on M0; small-net preregistered retest reserved (seeds 120–139 unused) | **not implemented** |
| Drift-aware memory `-k0.4` (`02_math/09`) | safe everywhere, small gain | **not implemented** |
| COVER+DQ, COVER+DC+DQ (`02_math/10`) | preregistered: R1 PASS (quantity skew), R2/R3 FAIL (unique-domain worlds) | **not implemented**. GPT-2 has the quantity skew DQ targets (2000/800/600/400/200 blocks) |
| PP2 deployment | part of the small-net arms | **not implemented** |
| `-rr` (DQ2) | dev only | not implemented; DQ2 guarantee does not apply at GPT-2's ηh (see §1) |
| Prop W / PA (theory O4–O6) | M0 only | not implemented |
| Theorem checks: T1 tilt, 7.1s/7.1′ floor | — | exploratory only (3 seeds); no preregistered check |

**Remaining steps** (from `TODOS.md` items 1–2 and `HANDOFF.md` §4). Times are estimates: the T4 speed-up is extrapolated, not measured.
1. Copy back LM6 + Part A from d1; write the two analysis scripts applying `prereg_lm6.md` exactly. ~2 h.
2. Engine: Part A verdict. If it fails, fix the engine (or fall back to `fedlora.py`, ~21 runs/h on 2×T4). 0.5–2 days.
3. T4 profile (≤ 30 min), then port COVER+DC (k0.4), COVER-dq, COVER+DC+DQ and PP2 into `fedlora_fast.py`, each with an
   equivalence test against the small-net spec. ~2–3 days.
4. Preregister the campaign (X/H/S1 × 4–5 arms × 25–30 paired seeds ≈ 500 runs, seeds 122+ for X, 118+ for H, fresh for S1).
   Tag before running. ~0.5 day.
5. Run: ~9–10 h with the engine on 2×T4 (projected) or ~23 h without it; plus Kaggle queue risk (it stalled 4.5 h on 11-23).
6. Preregistered tilt and floor checks (TODOS 2.1–2.2). ~1–2 days.

**Distance.** About 5–8 working days of engineering plus 1–2 days of GPU time before GPT-2 reflects the current methods.
The deadline is 2026-12-15, 20 days from now. LM6 is the only GPT-2 result that can land before then without new code.
