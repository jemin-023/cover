# COVER+SC: bounce-back step control (D1 stability, 2026-12-11)

Status: method + algebraic core. Lean status per claim below. Small-net evidence: `prereg_sc_smallnet.md`,
WORKLOG 2026-12-11. GPT-2: nothing written or run (small-net rules not met, §4).

## 1. Why (gap left by SAFE2)
SAFE2 (COVER-rtr2-r0-clip) bounds the LENGTH of each server step relative to recent steps; it cannot see whether the
step size is too large for the local curvature. A sequence of steps of acceptable length can still bounce across a
valley with growing loss (LM9 X 175: late transients; SCALE2 TinyLlama seed 210 diverged under SAFE2). The server
already holds the information to detect this: the next round's aggregated report is a gradient estimate at the new
point. If it has a positive component along the step just taken, the step overshot along its own direction.

## 2. Rule (on top of SAFE2; one scalar of server state)
- Server keeps a step multiplier m (m_0 = 1). The server step is eta_s * m (applied where sg_step applies the warm-up
  factor, so the rtr reference history also scales with m).
- After round t the server stores the applied step u_t (over all updated layers).
- When round t+1 has reporters, form the aggregated clipped report g_{t+1} = sum_k w_k y_hat_k (the quantity whose
  negative is the FedNova delta direction). Bounce statistic cos_t = <g_{t+1}, u_t> / (|g_{t+1}| |u_t|).
- **Decrease (COVER+SC):** if cos_t > c0 then m <- max(m_min, gamma m).
- **Recovery (COVER+SC-R, variant):** if cos_t < -c0 then m <- min(1, m / sqrt(gamma)).
- Defaults (small-net dev): gamma 0.7, c0 see prereg, m_min 0.1.
- Cost: one inner product per round on vectors the server already holds; no extra upload; works with secure
  aggregation because only the aggregate g is used (unlike the per-client clip, cf. D10).
- Prior art: FedHyper (ICLR 2024, arXiv 2310.03156) and hypergradient descent (Baydin et al. 2017) change the server lr
  by the inner product of consecutive pseudo-gradients, two-sided, for speed. COVER+SC is the one-sided safety form:
  it reacts only to an overshoot signature and is bounded; its guarantee (SC4) is the new piece.

## 3. Claims (separable quadratic f = sum_i h_i/2 x_i^2, exact gradients, step u = -alpha grad f(x), x' = x + u,
statistic B = <grad f(x'), u>)
- **SC1 [proved, Lean `Audit.D1Bounce.bounce_identity`]** B = -alpha sum_i h_i^2 (1 - alpha h_i) x_i^2.
  1-D: for alpha, h > 0, x != 0, B > 0 iff alpha h > 1 (`bounce_iff_1d`); B > 0 implies alpha h > 1 for alpha >= 0
  (`bounce_imp`).
- **SC2 (no false alarm) [proved, Lean `no_false_alarm`]** alpha >= 0 and alpha h_i <= 1 for all i => B <= 0. So with
  c0 >= 0 the controller never fires on an exact quadratic in the stable (no-overshoot) regime.
- **SC3 (detection) [proved, Lean `detects_overshoot`, `detects_overshoot_strict`]** alpha >= 0 and alpha h_i >= 1 for
  all i => B >= 0; B > 0 if moreover alpha > 0 and some i has alpha h_i > 1, h_i x_i != 0.
  Not claimed: detection when only SOME directions overshoot (B mixes signs; B > 0 once the overshooting directions
  dominate, e.g. after they have grown).
- **SC4 (decrease-only controller is bounded) [proved, Lean `sc_invariant`, `sc_bounces_le`, `sc_bounded`,
  `sc_N_exists`]** 1-D, h > 0, 0 < gamma < 1, alpha_0 > 0, controller alpha <- gamma alpha on each round with B > 0,
  no floor. Then alpha_t = gamma^{b_t} alpha_0, every counted bounce had alpha h > 1, b_t <= N for any N with
  gamma^N alpha_0 h <= 1 (such N exists), and |x_t| <= max(1, alpha_0 h - 1)^N |x_0| for all t: no divergence for any
  initial step. **Added hypothesis vs the implementation:** no floor m_min (with a floor the bound needs
  m_min alpha_0 h <= 1); threshold c0 = 0 (in 1-D any c0 < 1 is the same test, cos = +-1).
- **SC5 [proved, Lean `no_control_diverges`]** without the controller, |x_t| = |alpha h - 1|^t |x_0| (diverges when
  alpha h > 2).
- Not Lean-checked, numerical only (small net): noisy reports, partial participation, heavy ball, the per-layer clip and
  rtr interplay, the floor m_min, the recovery variant SC-R, and anything about loss on a nonconvex network.

## 4. Small-net result (prereg `prereg_sc_smallnet.md`, fresh seeds 3100-3139, rows `conf_sc.jsonl`, rules `conf_sc_rules.txt`)
Verdict: **NOT ALL PASS** (H2, H4 pass; H1, H3 fail).
- H2 PASS: plain-iterate F better in all 6 cells (median dF -0.029 S2/lrx 1 ... -0.181 REV/lrx 3; wins 31-40/40).
- H4 PASS: last-iterate oscillation 6-11x lower in every cell.
- H1 FAIL: plain blow-ups at lrx 2-3 are cut, not removed (11 vs 19; rule <= 1). SC also had 1 PP2 blow-up (S2 lrx 3)
  where SAFE2 had 0.
- H3 FAIL: deployed PP2 model is worse at the default lr in S2 (+0.035 > +0.03, 1/40 wins), +0.013 in REV lrx 1,
  +0.019 / +0.010 in S2 lrx 2 / 3, better only in REV lrx 2 / 3 (-0.004 / -0.012).
Reading: on the small net COVER+SC behaves like an automatic step decay. It turns the last iterate into a model about as
good as the PP2 average, but the PP2 average of SAFE2 is already that good, and the smaller steps cost the average a
little. The quadratic guarantee (SC4) does not carry over to removing blow-ups in the noisy, heterogeneous,
partial-participation network (fires come from report noise and client-subset changes as much as from overshoot).
Consequence: no GPT-2 preregistration is written (the small-net rules were not met). COVER+SC stays a documented,
Lean-checked option for deployments that must use the last iterate (no averaging), not part of the deployed COVER.
