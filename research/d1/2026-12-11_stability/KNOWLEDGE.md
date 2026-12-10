# D1 stability knowledge (2026-12-11)

Compiled from `raw_notes.md` in this folder. Numbers are as recorded there. Nothing here is Lean-verified beyond the Lean names cited.

## 1. COVER stability state

- Aggregation: pi weights; per-layer report clip at kappa*median (kappa 2) (`fedlora.clip_reports`); FedNova delta (divide by a_k, multiply by tau_eff); server heavy ball (eta_s 1.0, beta 0.5).
- FedNova amplification: weak clients run 1-3 full-depth steps; strong local runs saturate (lr*h*s = 2-55 on GPT-2). A short report amplified by ~tau_eff overshoots (LM8 mechanism).
- In-round clip at kappa*median is vacuous with <= 2 reporters (Lean `TrustRegion.clip_two_vacuous`).
- LM8 trust region `-tr<c>`: |eta buf| <= c*median(last 5 accepted norms). Failure modes: ratchet (accepted norm stored and grows), unprotected round 0, warm-up failures.
- LM9 robust TR `-rtr2-r0` (SAFE2 = COVER-rtr2-r0-clip): stored entry = ref if capped (no ratchet; Lean `RobustTR.stored_le_bound`); redescending accepted norm max((c rho)^2/|u|, rho); round-0 reference from per-layer minimum clipped report norm; buffer rescaled with the step.
- LM9: SAFE2 0 blow-ups (D1) in 80 runs. P1-X FAIL by one D2 (X 175: F 2.907 vs median 2.8195). TR binds at rounds 27 and 30 (|u| 0.77 and 1.25 vs cap 0.48); weak client 3 CE 1.86 -> 2.67.
- The TR keeps the direction of the overshooting report, which dominates the direction.
- Post-hoc PP2 (polynomial averaging, weights eta_s (s+1)^2) removes the D2 tail (X tail 0.087 -> 0.027). Residual instability is last-iterate oscillation, not divergence.
- SAFE2+PP2 prereg (seeds 216-235, X/H/L): PASS, 0 blow-ups / 60, 0 degraded / 60.
- TRC (temporal reference clip, 2026-12-04): Lean L1-L4 (`D1Trc.lean`). Toy prereg FAIL T3 (blow-ups 7 -> 1, not 0). GPT-2 smoke: plain-iterate gain -0.007 (5/5), none after PP2 (+0.005). Binds in >= 3-reporter rounds (acts as a general extra clip, not where designed). Verdict: not worth GPU.
- SCALE2 TinyLlama-1.1B: SAFE2 diverged on 1/6 seeds (seed 210, F 3.692 vs ~2.10, above base 2.340); FedAvg-n diverged on seed 214 (6.93). SCALE3 (seeds 271-280) running.
- FedAvg-n flagged D1 on X 17/20 and L 15/19 (naive baseline is unstable).
- J01: clip envelope n k^2/(k^2+n-1) holds only for equal report norms.

## 2. Failure channels

| channel | evidence | safeguard that addresses it | residual gap |
|---|---|---|---|
| FedNova amplification of short reports | weak clients 1-3 steps, amplified by tau_eff; LM8 overshoot | LM8/LM9 trust region on buffer norm | TR caps norm, not the report's share of direction |
| Vacuous in-round clip with <= 2 reporters | Lean `TrustRegion.clip_two_vacuous`; J01 equal-norm limit | none in-round; TR is cross-round | no clip that bites with 2 reporters |
| Trust region keeps direction of overshooting report | LM9 X 175 trace: TR binds at rounds 27, 30 (|u| 0.77, 1.25 vs cap 0.48); client 3 CE 1.86 -> 2.67 | rescales step, keeps direction | direction still dominated by the bad report |
| Momentum carries spiked direction | heavy ball beta 0.5; rtr rescales buffer with f, bad direction persists ~2 rounds at half weight | buffer rescale in SAFE2 | no buffer reset on a capped round (untested) |
| Last-iterate oscillation | X tail 0.087 after SAFE2; PP2 gives 0.027 | PP2 polynomial averaging (post-hoc) | PP2 is post-hoc; not a training-time guard |
| TinyLlama divergence | SAFE2 seed 210 F 3.692 vs ~2.10 (base 2.340); FedAvg-n seed 214 at 6.93 | SAFE2 (GPT-2 only so far) | cause open: different TR or smaller lr0 not tested |

## 3. Literature levers

- Adaptive clipping (Andrew et al., NeurIPS 2021, arXiv 1905.03871): clip tracks a target quantile of norms online. Mechanism: C <- C exp(-eta_C (b - gamma)). Applicability: med. The cross-round version is TRC, already tried and rejected.
- ARC, Adaptive Robust Clipping (Allouah et al., ICLR 2025, arXiv 2405.14432): clip the k largest inputs to the (k+1)-th largest norm. Applicability: high. Not vacuous with 2 reporters, which is the vacuous-clip channel.
- Centered clipping (Karimireddy, He, Jaggi, ICML 2021, arXiv 2012.10333): v <- v + mean(clip(x_i - v, tau)) around the previous aggregate. Applicability: med. Gives a clip reference that is not the in-round median.
- Centered clipping interpolation (Gorbunov et al., arXiv 2106.11257): tau interpolates mean and geometric median. Applicability: low. Built for adversaries.
- Byzantine momentum evasion (Ozfatura et al., arXiv 2208.09894): momentum-aware attack on centered clipping. Applicability: low. Adversarial; not benign instability.
- SPAM (Huang et al., ICLR 2025, arXiv 2501.06842): spike-aware clip plus periodic momentum reset. Applicability: high for the momentum channel. Reset on a capped round has no FL counterpart in the results found.
- LLM spike handling (PaLM arXiv 2204.02311; K2-V2 arXiv 2512.06201; LING arXiv 2503.05139): rolling-median z-score; skip or roll back the update. Applicability: med. Server-side analog would reject a round when a client-reported loss spikes.
- CARE-FL (arXiv 2611.06169): accept a trial global update only if a validation drop is below a threshold, else a scaled fallback. Applicability: low-med. COVER's PS has no validation data.
- SLVR (arXiv 2502.08055): client-side validation of the candidate before commit. Applicability: med. Would replace the missing server-side acceptance test.
- FedExP (Jhunjhunwala, Wang, Joshi, ICLR 2023, arXiv 2301.09604): adaptive server step from client dispersion. Applicability: low. It extrapolates on disagreement, the opposite of a stability aim; its agreement statistic may still be a usable signal.
- Painless FL line search (arXiv 2408.17145): Armijo-type server line search. Applicability: low. Needs extra evaluations.
- FedShuffle (arXiv 2204.13169): alternative normalisation to FedNova that keeps objective weights. Applicability: med. Targets the same amplification of short reports.
- FedNova (Wang et al., 2020; no arXiv id in notes): step normalisation, the source of the amplification. Applicability: med, as a diagnosis rather than a fix.
- FedProx (Li et al., 2020; no arXiv id in notes): proximal term limits local drift. Applicability: low. Acts on strong clients' saturated runs, not weak clients' 1-3 steps.
- FedAvgM sensitivity (HVAC study, arXiv 2405.00389): server lr and momentum sensitivity. Applicability: low. Supporting evidence only.
- Clipped heavy-ball analysis (arXiv 2609.12119): convergence of clipped noisy heavy ball. Applicability: low. Generic theory.
- FedHyper (Wang, Wang, Li, ICLR 2024, arXiv 2310.03156): server lr changed by the inner product of consecutive pseudo-gradients (hypergradient descent, Baydin et al. 2017). Applicability: high. A decrease-only variant detects overshoot from reports the server already has (added by hand after compile).

## 4. Gaps

- No loss-based acceptance test: the PS has no validation data, and no NaN rollback beyond the `np.isfinite(ce)` crash check (`fedlora.py` ~line 334).
- TinyLlama divergence (seed 210) is open; a different TR or smaller lr0 is untested.
- Momentum reset on a capped round (SPAM idea) is untested in COVER.
- No paper found combines a server trust region with direction control (norm control only) under partial participation.
- Leave-one-out or influence-bounded aggregation (cap each report's share of the aggregate, not its own norm) appears only implicitly in ARC and centered clipping.
- J01 clip envelope holds only for equal report norms.
- TRC is not worth GPU; its helpful clip effect is not where it was designed to act.
- Residual D2 tail is removed only post-hoc by PP2; no training-time fix for last-iterate oscillation.
