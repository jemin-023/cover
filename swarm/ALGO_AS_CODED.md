# COVER as coded (Conductor's extraction from `code/lm/fedlora.py` @ a4d4cbc; `run`, `alloc`, `local`, `clip_reports`)

Verify against the code yourself; report any discrepancy in `swarm/disputes/`. Symbols follow SWARM_PROMPT §2
(ρ = weak-device step ratio, c = clip level; the code calls ρ `C_RATIO` and c `CLIP_KAPPA`).

GPT-2 constants: K=5 clients, L=12 blocks (block = the 3 LoRA-B matrices of a layer; A frozen), π = uniform 1/K,
step budgets s = TAU = (40,20,10,4,2), weak clients = {3,4} with LOWEST = L−2 (top-only arms reach only the top 2
blocks), availability p = (1,.9,.8,.6,.5), mid-round crash prob q = (0,.05,.1,.3,.3), batch 8, T=40 rounds,
local lr η_t = lr0/(1+t/decay), lr0=0.2, decay=20. (η_s, β) tuned on grid {(1,0),(.3,.5),(1,.5),(.1,.9)}.

Round t, server state θ_t (all blocks) and momentum buffer m_t (zero-initialised):
1. Client k is present w.p. p_k (independent). Steps a_k: strong, or any client in top-only FedNova: a_k = s_k.
   Weak client under COVER: a_k = ⌊ρ·s_k + u⌋, u ~ U(0,1) (stochastic rounding, E a_k = ρ s_k), trains ALL blocks.
   Top-only FedNova: weak client trains only blocks ≥ LOWEST with s_k steps. If a_k = 0 the client is skipped.
   With prob q_k the client crashes mid-round: a_k ← ⌊f·a_k⌋, f ~ U(0,1); skipped if 0; otherwise it still reports.
2. Local: a_k plain SGD steps from θ_t at rate η_t on its trained blocks (minibatch gradients).
   Report per trained block l: y_{k,l} = −(θ^{(k)}_{l,end} − θ_{t,l}) / (η_t a_k) = mean stochastic gradient along the local path.
3. Per block l separately: R_l = set of clients that reported block l this round (skip block if empty).
   Weights w_k = π_k / Σ_{j∈R_l} π_j (uniform over reporters). Clip ("-clip" arms): n_k = ‖y_{k,l}‖ (Frobenius over the
   whole block), cap = c·median_{j∈R_l} n_j with c = 2 (numpy median: mean of the two middle values when |R_l| is even),
   ỹ_{k,l} = y_{k,l}·min(1, cap/n_k).
   Δ_l = −η_t · τ_eff · Σ_{k∈R_l} w_k ỹ_{k,l},  τ_eff = Σ_k π_k s_k (= 15.2 on GPT-2; computed from the FULL budgets s,
   not from steps actually run and not from present clients).
4. Heavy ball per block: m_l ← β m_l + Δ_l ; θ_l ← θ_l + η_s m_l.  (η_s=1, β=0 is the plain step.)

Consequences worth checking (not yet claims): a client that ran a_k steps contributes its *average* gradient scaled by
τ_eff regardless of a_k, so a 1–2-step report is weighted like 15.2 steps (the "≈15×" amplification) and carries
single-minibatch-level noise. With |R_l| ≤ 2 the cap c·median ≥ max norm when c = 2, so the clip never binds.
Lower blocks under top-only have R_l ⊆ strong clients only; under COVER all present clients.
Metric: F_π = uniform mean over clients of held-out cross-entropy, mean of last 4 evals.

## Addendum 2026-11-17 04:35 (after referee `swarm/referee/algo_check.md` and the falsifier's dispute note; both confirm the extraction above)
Binding corrections and additions; full detail in `swarm/referee/algo_check.md`.
1. ρ in the code is C_RATIO = 0.703546 (analytic MAC ratio), not the measured 0.6999. Weak step laws before crashes:
   client 3 (s=4): a ∈ {2,3}, P(3)=0.8142; client 4 (s=2): a ∈ {1,2}, P(2)=0.4071.
2. A block with no reporter gets NO momentum step that round (buffer does not coast). Irrelevant on GPT-2 (client 0
   always reports every block) but must be modelled in a general partial-participation theorem.
3. The local lr cancels in the server step: Δ_l = τ_eff Σ_k w_k · (clip factor)_k · raw_{k,l}/a_k. The effective server
   step is η_t τ_eff η_s.
4. Participation law is arm-dependent (crash truncation kills a 1-step report always, a 2-step report w.p. 1/2):
   P(report) for clients 3/4 = 0.5344/0.3805 under COVER, 0.5550/0.4250 under top-only.
5. INFORMATION STRUCTURE: the FFA sketch (frozen A) is built from a step-0 gradient. LM2 primary runs used
   sketch="all": weak clients' full-depth gradients enter the lower-block A of BOTH arms, top-only included (a one-shot
   rank-8 leak). Only the lm2s runs (sketch="reach", world X) match a strict top-only information structure.
6. The observed "blow-up" (LM2, X, seed 75) is a TRANSIENT excursion: an eval above the pretrained loss at round 10,
   recovered by the end. It is not divergence. Training is T = 40 rounds with decaying η_t, so finite-time behaviour
   matters as much as stationary behaviour.
7. LM2 arms are separately tuned on a 4-point (η_s, β) grid: X COVER-clip (1,.5) vs FedNova-clip (.3,.5); H, S1 all (1,.5).
8. The small-net "COVER" (C1/C2) is a different algorithm: unclipped, ρ = 1/2 with deterministic a = max(1, s//2),
   3 layers, core adapter, T = 200. Clip-level claims have no small-net evidence.
9. Metric is held-out CE; theory on the training objective needs a generalisation link or a population-risk statement.
