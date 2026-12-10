# D1 stability: candidate COVER safeguards (ideation, 2026-12-11)

Input: `KNOWLEDGE.md`. Baseline = SAFE2 (COVER-rtr2-r0-clip) deployed with PP2, which already passed its stability prereg
(0/60 blow-ups, 0/60 degraded). So the gain can only come from the remaining gaps: (i) the TinyLlama divergence (1/6),
(ii) the plain-iterate D2 tail and oscillation (X 175), (iii) margin at a larger lr (robustness to a mistuned lr0 / new
model). Effect is scored 0-3 (3 = closes a gap that is now on a slide as a negative); p = probability that it works on
the small net AND transfers to GPT-2 without a median cost > 0.01 nats. Expected gain = p x effect.

| # | Idea (COVER+ name) | Mechanism | Expected gain | Cost / risk | p | effect | p x e |
|---|---|---|---|---|---|---|---|
| 1 | **Bounce-back step control (COVER+SC)** | After round t the next round's aggregated report g_{t+1} (gradient-like, already sent) is compared with the last server step u_t. cos(g_{t+1}, u_t) > c0 means the step overshot along its own direction (on a quadratic: iff eta h > 1). Then the server step multiplier m <- max(m_min, gamma m); decrease-only. One scalar, no extra communication, SecAgg-compatible (aggregate only). | Removes the "lr too large" divergence channel (TinyLlama seed 210, larger lr0) that the norm-only trust region cannot see: rtr bounds each step's length, but a sequence of bounded steps can still oscillate with growing loss. Catches X 175-type late transients. | ~20 lines in sg_step. Risk: noisy statistic under partial participation gives false alarms -> m ratchets down -> slower training (median cost). Prior art: FedHyper (two-sided hypergradient lr), so novelty is the decrease-only safety form + Lean bound. | 0.40 | 3 | **1.20** |
| 2 | Leave-one-out influence cap (COVER+LOO) | Cap each report's share of the aggregate: scale y_k so that ||w_k y_k|| <= rho ||sum_{j != k} w_j y_j||. Non-vacuous with 2 reporters, controls DIRECTION (the TR gap). | Fixes the "TR keeps the bad direction" channel and the 2-reporter vacuous clip. | Cheap. Risk: with 1-2 reporters in X the weak client's legit far-domain report is the signal; capping it shrinks COVER's main win (-0.165 needs weak data). Interacts with FedNova weights. | 0.30 | 2 | 0.60 |
| 3 | Momentum reset on a capped round (COVER+MR, SPAM-style) | When rtr binds, set buf <- accepted step only (drop beta*buf history), so a spiked direction does not persist. | Shorter transients after a bind. | 3 lines. rtr already rescales buf by f, so the residual effect is small (beta 0.5). | 0.45 | 1 | 0.45 |
| 4 | Client-side acceptance test (COVER+AT, SLVR/SlowFed analog) | Next round's reporters send their loss at the new point (already computed for eval in sim). If the pi-mean loss rises by > z sigma, roll back to theta_t and halve the step. | Direct loss-based guard; catches what norm guards miss. | One round of latency per reject; loss noise under partial participation (different reporters each round); a real deployment must compute the loss on device (extra forward pass). Rollback discards a round of client work. | 0.30 | 2 | 0.60 |
| 5 | ARC order-statistic clip (COVER+ARC) | Clip the largest report to the 2nd-largest norm (k = 1). Non-vacuous with 2 reporters. | Fixes the vacuous-clip channel. | With 2 reporters it equalises norms, i.e. throws away the strong-vs-weak norm difference; TRC (same target channel) gave no PP2 gain. | 0.20 | 1 | 0.20 |
| 6 | Centered clipping around the momentum buffer (COVER+CC) | Clip each report's deviation from the previous aggregate direction at tau. | Temporal reference for direction; robust to one overshooting report. | Tau to tune; under client heterogeneity a weak client's report is legitimately far from the buffer (same risk as #2); TRC-like history clip already failed to add value. | 0.20 | 1.5 | 0.30 |
| 7 | Layer-wise trust region (COVER+LTR) | rtr per layer block instead of one global norm. | Localises a spike to its layer; others keep full step. | More references to warm up (round 0 per layer); more binds -> more median cost; does not touch direction within a block. | 0.25 | 1 | 0.25 |
| 8 | Agreement-gated server step (COVER+AG, inverse FedExP) | eta_t = eta_s min(1, ||mean y||^2 / mean ||y||^2 x c): shrink the step when reports disagree. | Damps few-reporter disagreement rounds. | In X the reports disagree by design (heterogeneous domains); would shrink every round -> slower, like a smaller eta_s, which was already tuned. | 0.15 | 1 | 0.15 |
| 9 | Spike-triggered PP2 restart (COVER+PA-r) | Restart / trim the PP2 average when a loss spike is flagged. | Protects the deployed average from a late blow-up. | PP2 already removes the tail (0 degraded in 60); the (s+1)^2 weights already discount early iterates. | 0.30 | 0.5 | 0.15 |
| 10 | FedNova amplification cap (COVER+AC) | Cap tau_eff / a_k (the amplification of short weak reports) at A_max. | Attacks the LM8 root cause directly. | It is COVER's core reallocation (equal-compute FedNova weighting); capping it reintroduces objective inconsistency (FedNova's purpose) and moves the fixed point (Lean T1 tilt). | 0.20 | 1.5 | 0.30 |
| 11 | Geometric-median / trimmed aggregation | Replace the pi-mean by RFA / trimmed mean. | Outlier-robust. | LM13-P2: trimmed mean lost to COVER by 0.230 nats in X (20/20); robust estimators drop the weak devices' signal. | 0.05 | 1 | 0.05 |

## Pick
- **Best: #1 Bounce-back step control (COVER+SC)**, expected gain 1.20. It is the only candidate aimed at the open
  divergence channel (lr too large for the model: TinyLlama, larger lr0), it needs no extra communication and no
  per-client statistics (works under secure aggregation, unlike the clip, cf. D10), and its core is a clean
  deterministic statement (Lean-able): on a quadratic, the detection statistic is positive iff the step overshoots, and
  a decrease-only multiplier bounds the iterates whatever the initial step.
- **Runner-up: #2 Leave-one-out influence cap** (0.60, tied with #4 on p x e; #2 preferred because it costs no
  round-trip latency and has a deterministic core: the capped aggregate's direction is within a computable angle of the
  leave-one-out aggregate).
- Dropped for now: #4 needs a real on-device loss pass and a rollback protocol (bigger change for the demo stack).

## Outcome (2026-12-11)
#1 COVER+SC: Lean PASS (`Audit.D1Bounce`, 11 theorems). Small-net prereg NOT ALL PASS: plain iterate and oscillation better, deployed PP2 not improved, blow-ups cut 19 to 11 but not removed (`COVER_SC.md` §4). Runner-up #2 not started.
