# D2 dropout and churn: candidate COVER safeguards (ideation, 2026-12-11)

Input: `KNOWLEDGE.md` (web pass, 2 raw-note files) and DR1 (`research/2026-12-09_dropout/REPORT.md`). Baseline = SAFE2
(COVER-rtr2-r0-clip) + PP2. Open GPT-2 gaps: **CH churn** (plain iterate above untrained loss 2/4 seeds, PP2 dF +0.056,
excursions with 2-4 reporters), **DM mass departure** (1/4 seeds, ≤ 1 reporter rounds). Constraint from DR1 R5: no-event
(world X) PP2 cost must stay ≤ +0.01 (`~pm` failed this, +0.015). Effect 0-3; p = probability it works on the small
net and transfers to GPT-2. Dev column = small-net dev probe, seeds 4000-4009 (S2, 10 seeds), done after ranking to
pick between close candidates.

| # | Idea (COVER+ name) | Mechanism | Expected gain | Cost / risk | p | e | p×e | Dev (S2) |
|---|---|---|---|---|---|---|---|---|
| 1 | **Plan-normalised partial work (COVER+PW)** | Client normalises its displacement by allocated τ_k, not completed a_k: crashed reports are not extrapolated linearly to τ_eff | Removes the crashed-report overshoot (Lean PW3a/b: overshoot ≥ τ·lr·h; GPT-2 lr·h large) = DR1's churn hypothesis | Client-side, 1 line, SecAgg-neutral; bitwise SAFE2 without crashes. Bias toward complete reporters (PW4); X cost where strong clients crash (REV) | 0.45 | 3 | **1.35** | CH blow 3 vs 6 (REV 1 vs 6), X +0.003 (REV +0.010) |
| 2 | Quorum-aware trust region (COVER+QT) | Do not update the trust-region reference from rounds whose reporter π-mass < 0.5 | Stops the TR reference from growing ×2 every few low-quorum rounds (DR1 DM mechanism) | Only DM; does not touch CH | 0.30 | 1.5 | 0.45 | not run |
| 3 | Finite-population sampling-variance shrink (COVER+FPC) | c = (1 − (1−mass)·Σw²·s²/‖D‖²)₊, s² = between-client dispersion from aggregate Σw‖d‖² (SecAgg scalar); exactly 1 at full participation | Damps few-reporter disagreement rounds | Acts every partial round | 0.20 | 2 | 0.40 | CH 3 vs 6, but X PP2 +0.015 (fails R5-type bar) |
| 4 | π-mass step (`~pm`, DR1) | step × reporters' π-mass | CH fixed in toy and small net | Already dropped on GPT-2 (X +0.015) | 0.15 | 2 | 0.30 | CH 0 vs 6, X +0.005 |
| 5 | MIFA-style memory for crashed/absent clients | reuse the client's last complete report | fills missing mass | not SecAgg-compatible; stale-memory failure known (COVER+DC L world, CHORUS C11) | 0.15 | 2 | 0.30 | not run |
| 6 | hold1 (DR1) | no gradient step with ≤ 1 reporter | DM plain spikes | S8 PP2 +0.156 (outages stall training); no CH gain | 0.15 | 1.5 | 0.23 | CH 6 vs 6; DM plain −0.38 |
| 7 | Noise budget (COVER+NB) | c = min(1, √(N_ref/N)), N = Σw²v/a minibatch noise energy | caps per-round noise at a complete round's | CH not noise-driven | 0.10 | 2 | 0.20 | CH 5 vs 6 |
| 8 | Wiener ratio (COVER+WF) | c = 1 − (N − N_ref)/‖D‖² (ratio of Wiener factors), decrease-only | shrinks only excess noise | as 7 | 0.10 | 2 | 0.20 | CH 7 vs 6 |
| 9 | Noise floor (COVER+NF) | c = (1 − N/‖D‖²)₊ (positive-part James-Stein) | per-round MSE-optimal | ignores averaging across rounds; shrinks every round | 0.05 | 2 | 0.10 | X PP2 +0.15 |
| 10 | Drop crashed reports (DROPC) | discard partial work | no amplification at all | loses mass, CH worse | 0.05 | 1 | 0.05 | CH 7 vs 6 |
| 11 | Rejoin warm restart (staleness discount, FedAsync-like) | down-weight a returning client's first report | smoother RJ | RJ already fine on GPT-2 | 0.20 | 0.5 | 0.10 | not run |

**Pick: #1 COVER+PW** (Lean-checked, `COVER_PW.md`). **Runner-up: #2 COVER+QT** (different scenario, DM), used
only if PW fails its small-net prereg (one retry allowed).

**Outcome (2026-12-11):** PW prereg NOT ALL PASS (H1 23 vs 40 blow-ups, needed ≤ 20; H2-H4 pass). Runner-up QT was
dev-probed first (seeds 4000-4009, S2 + REV, X/CH/DM/S8; one-line patch: skip `hist_u.append` when reporter π-mass
< 0.5; rows `dev8_*.jsonl`): no effect on DM (S2 PP2 +0.004, REV +0.007, REV plain DM blow-ups 1 vs 0) or CH (6 vs 6,
5 vs 6). Its Lean + confirmatory retry was therefore not spent (a predicted fail); the patch is not in the frozen
`d2_smallnet.py`.
