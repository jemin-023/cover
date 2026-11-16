# Referee: verification of `swarm/ALGO_AS_CODED.md` against the code (@ a4d4cbc)

Checked line by line against `code/lm/fedlora.py` (`run` 280–347, `alloc` 267–277, `Fed.local` 199–219,
`clip_reports` 259–264, constants 41–75, 541), `code/lm/analyze_lm2.py`, `code/harness.py`, `code/smallnet.py`
(`e6b`, `local_core`, `core_bases`, `schedule`), `code/kill/k12_arms.py`, `code/kill/confirm_c2.py`, and the result
files `code/results/lm/lm2e_w*.jsonl`, `lm2s_w*.jsonl`, `code/results/confirm_c{1,2}.json`.
Exact numbers below come from `swarm/referee/scripts/eff_weights.py` (exact enumeration, no sampling).

## 1. Confirmed (ALGO_AS_CODED is correct on these)

| Item | Code | Status |
|---|---|---|
| K=5, L=12, block = 3 LoRA-B matrices of a layer, A frozen | 41, 127–137 | confirmed |
| π uniform, TAU=(40,20,10,4,2), LOWEST=(0,0,0,10,10), AVAIL, MIDDROP, BATCH=8, T=40, lr0=.2, decay=20 | 41–55 | confirmed |
| MOM_GRID {(1,0),(.3,.5),(1,.5),(.1,.9)} | 53 | confirmed |
| presence iid Bernoulli(p_k) per (t,k); crash Bernoulli(q_k); f~U(0,1); u~U(0,1) | 286–288 | confirmed |
| weak COVER a_k = int(ρ s_k + u) (floor, positive), trains all blocks (low=0) | 276–277 | confirmed |
| top-only "FedNova": weak client (s_k, LOWEST) | 272–273 | confirmed |
| crash: a ← int(f·a); skipped if 0 (also FedAvg-n skips crashed) | 304–307 | confirmed |
| report y = −(θ_end − θ_t)/(η_t a_k) per trained block, a_k = steps actually run | 217–218 | confirmed |
| per-block reporter set, weights π_k/Σ_{R_l}π, clip at 2·np.median, Frobenius over the 3 matrices | 312–324, 259–264 | confirmed |
| Δ_l = −η_t τ_eff Σ w_k ỹ_k, τ_eff = π·TAU = 15.2 from full budgets | 289, 324 | confirmed |
| heavy ball m←βm+Δ, θ←θ+η_s m; (1,0) applies Δ directly (identical) | 325–330 | confirmed |
| metric: mean of the last 4 evals | 331–339 | confirmed (evals after rounds 25,30,35,40) |

## 2. Discrepancies / omissions in ALGO_AS_CODED

D1. **ρ value.** `C_RATIO = C_RATIO_MACS` (line 541) = **0.703546** (analytic MAC ratio, `macs_per_token`), *not* the
    measured T4 ratio 0.6999 quoted in SWARM_PROMPT §1/§2. ALGO_AS_CODED gives no value. Theory must use 0.7035.
    Resulting step laws (before crashes): client 3 (s=4): a∈{2,3}, P(3)=0.8142; client 4 (s=2): a∈{1,2}, P(2)=0.4071.
    COVER-ckpt uses C_RATIO_CKPT = 0.521 (separate arm).
D2. **FFA sketch (A init) is part of the algorithm and of the information structure.** A_l = top-8 left singular
    vectors of the π-weighted base-weight gradient at B=0 on 8 sketch sequences per client (`set_sketch`).
    LM2 primary (lm2e, M1–M5) used `sketch="all"`: **weak clients' full-depth gradients enter the lower-block A of BOTH
    arms, including top-only FedNova.** So the "top-only never sees weak lower-block information" premise of Track B is
    false for the LM2 primary comparison (a one-shot, rank-8, step-0 leak). Only lm2s (M7, `sketch="reach"`, X only)
    matches the top-only information structure. Small net: `core_bases` is always "reach"-like (weak clients contribute
    only top-layer gradients).
D3. **Blow-up definition.** `analyze_lm2.blowups`: a run counts as a blow-up if *any recorded eval* (rounds
    10,20,25,30,35,40) has F_π above that seed's pretrained F_π, or the run returned non-finite. LM2's single COVER-clip
    blow-up (X, seed 75) is a **transient**: round-10 F_π = 5.83 vs base 3.30, recovered to F_π 3.19 at the end, and it
    is *included* in the M1 mean. It is not divergence. A Track-D theorem about divergence (spectral radius > 1 for all
    t) does not describe this event; the event is a finite-time excursion at large η_t early in training.
D4. **Participation is arm-dependent.** Crash truncation floor(f·a) kills a 1-step report w.p. 1 and a 2-step report
    w.p. 1/2. Exact P(report) for client 3/4: COVER 0.5344/0.3805, top-only 0.5550/0.4250. The two arms share the
    random numbers but **not** the participation law.
D5. **Common random numbers.** present/drop/frac (seed), U (`[seed,3]`), and minibatch indices (`[seed,t,k,7]`) are
    shared across arms; the first min(a) minibatches of client k in round t coincide across arms. Paired-difference
    variance claims must account for this positive coupling.
D6. **LM2 comparisons.** Primary M1 is COVER-clip vs FedNova-**clip**; M2 vs unclipped FedNova. Tuned (η_s,β):
    X COVER-clip (1,.5) vs FedNova(-clip) (.3,.5); H and S1 all (1,.5). The experiment compares **separately tuned**
    arms (min over a 4-point grid on seeds 100,101), not equal server steps.
D7. Training uses bf16 autocast (fp32 CE), eval fp32/TF32; LoRA scaling α/r = 1; no dropout; minibatches drawn with
    replacement from the client's finite train set (client 4: 200 sequences). The metric is *held-out* CE, so theory
    about the training objective needs a generalisation link (or must be stated for the population risk).
D8. Heavy-ball buffer is updated only for blocks with ≥1 reporter (stale momentum is not applied on empty rounds).
    Irrelevant on GPT-2/small-net worlds (client 0: p=1, q=0, always reports every block) but matters for a general
    partial-participation theorem.

## 3. Small-net "COVER" is a different algorithm

Small-net COVER = arm **"FedNova+deep"** (`k12_arms.deep`, used by C1/C2), not the LM code:

| Feature | GPT-2 (`fedlora.py`) | small net (`smallnet.e6b` + `k12_arms`) |
|---|---|---|
| depth / reach | 12 blocks, weak reach top 2 | 3 layers, weak reach top 1 (LOWEST=2) |
| adapter | FFA-LoRA: B trained, A frozen (sketch) | "core" U S Vᵀ, U,V fixed from gradient SVD, S (8×8) trained |
| weak steps | floor(0.7035 s + u), stochastic rounding | **max(1, s//2)** deterministic: a=2 (s=4), a=1 (s=2); ρ = 1/2 exactly |
| clipping | "-clip" arms (LM2) | **none** (C1/C2 FedNova+deep is unclipped) |
| aggregation | FedNova-uniform per block, renormalised over reporters | same (FedNova-pi, π unif) |
| server | heavy ball, 4-point grid | 7 heavy-ball configs **+ 5 server-Adam configs** (G = MOM+ADAM); C1/C2 picks were all heavy ball |
| T, lr | 40, 0.2/(1+t/20) | 200, 0.15/(1+t/60) |
| batch | 8 seq × 128 tok | 32 (two halves of 16) |
| worlds | X/H/S1 (data mixing ρ_world) | S2/REV/S1/O/L/M (REV swaps which clients are weak) |
| divergence | eval F_π > base, or non-finite | exception or non-finite in last 4 evals → None |

So C1/C2 (small net) evidence is evidence for **unclipped, ρ=1/2, deterministic, 3-layer core-adapter** COVER. Any
claim "explained on both small net and GPT-2" must use the right algorithm per testbed. Clip-level predictions (c)
have no small-net evidence at all.

## 4. Modelling subtleties a proof can get wrong (each is a check I will run on every draft)

S1. **Effective weights ≠ π (objective inconsistency of the renormalised reporter mean).** Exact
    E[1{k∈R_l}/|R_l|]:
    - COVER, every block: (0.298, 0.256, 0.217, 0.136, 0.093)
    - top-only, top blocks: (0.292, 0.251, 0.213, 0.140, 0.104); lower blocks: (0.392, 0.330, 0.278, 0, 0)
    With reports independent of R_l given θ_t (true without clipping), the expected update is −η τ_eff Σ w̄_k ȳ_k, so
    COVER's mean field targets F_w̄, **not F_π**. Any "COVER converges to argmin F_π" statement for the code as written is
    false unless it carries a bias term ∝ ‖w̄ − π‖·(heterogeneity) or is restated for F_w̄. Clipping makes the weights
    data-dependent on top of this. (Uniform π with renormalisation is not an unbiased estimator of the π-mean.)
S2. **Local drift operator.** In M0, an a-step report is y = M_k(a)(θ − θ_k) + noise with
    M_k(a) = (ηa)⁻¹ (I − (I − ηH_k)^a). The mean-field fixed point solves Σ w̄_k E[M_k(a_k)](θ − θ_k) = 0, which equals
    argmin F_π only if all H_k are equal (or a_k ≡ 1). COVER changes a_k for weak clients, hence changes the fixed point;
    a proof using "y = ∇F_k(θ_t) + noise" ignores drift and the fixed-point shift.
S3. **Amplification factor.** The server applies η τ_eff w_k y_k = (τ_eff/a_k)·w_k·(client's own displacement). For a
    1-step report this is 15.2 × a single-minibatch gradient step with *unsaturated* curvature (M(1)=H), while a
    40-step report has M(40) saturating at (ηa)⁻¹ on stiff directions. The instability lever is τ_eff/a_k with a_k small,
    not "15×" in general. Exact E[τ_eff/a | report]: COVER client 3: 6.91, client 4: **12.35** (P(a=1 | report)=0.626);
    top-only client 3: 5.14, client 4: 8.94 (and only on the top 2 blocks).
S4. **Jensen on stochastic rounding.** E a_k = ρ s_k does not give E[1/a_k] = 1/(ρ s_k); variance terms σ²/a_k and the
    amplification τ_eff/a_k must be averaged over the actual law of a_k (including crash truncation), e.g. above.
S5. **Clip is void for |R_l| ≤ 2** (cap = 2·median ≥ max for n=1; = n₁+n₂ for n=2). |R_l|=3: binds only if
    n_max > 2·n_mid. |R_l|=4 (even): cap = n_(2)+n_(3). Under top-only, lower blocks have |R_l| ≤ 3, so FedNova-clip's
    lower blocks are clipped only when clients 0,1,2 all report. A proof must not assume the clip is active, and a
    "bounded influence" bound (R4) cannot rely on clipping when |R_l| ≤ 2.
S6. **Per-block clipping** rescales each block of a client's report by a different factor: the report's direction is
    preserved within a block, not across blocks. With cross-block curvature this changes the effective preconditioner.
S7. **Heavy-ball effective step.** Gradient-unit step = η_s η_t τ_eff; at t=0 with (1,.5): 3.04 per round, long-run
    gain 1/(1−β) = 2. Quadratic heavy-ball stability needs 0 < η_eff λ < 2(1+β) for every λ of the *random* per-round
    operator Σ w_k τ_eff M_k(a_k) — not of E[...] (random products; mean-stability ≠ a.s. stability).
S8. **Finite horizon, decaying lr.** T=40, η_t falls 0.2 → 0.068, metric = average over rounds 25–40, losses still
    decreasing at round 40 (e.g. lm2e X seed 75). A stationary (t→∞) analysis such as Prop 7.5 is at best a heuristic
    for this regime; claims must be finite-T, or show the transient is negligible on GPT-2 inputs.
S9. **Arm-dependent participation** (D4) and **separately tuned server steps** (D6): a crossover theorem comparing the
    two arms at the same (η_s, β) and the same participation law is not the experiment.
S10. **Information structure** (D2): sketch="all" leaks weak-client lower-block gradient subspace (at B=0) into the
    top-only arm's A. Track B lower bounds for the LM2 primary comparison must condition on A (the sketch) as observed
    side information, or be stated only for sketch="reach".
S11. **Always-present anchor client.** Client 0 (p=1, q=0, 40 steps) is in every R_l; |R_l| ≥ 1 always. Theorems
    assuming p_k < 1 for all k, or treating R_l as possibly empty, are fine but loose; theorems needing |R_l| ≥ 3 for
    the clip do not hold w.p. 1 (top-only lower blocks: P(|R|=1) = 0.021).
S12. **Held-out metric, finite data, bf16** (D7): a theorem on E F_π(θ_T) for population F_k does not equal the
    reported held-out CE; client 4 (200 train sequences) sees ≈1 epoch under COVER (24 steps × 8 over 40 rounds).
S13. **Even median** is the mean of the two middle norms (numpy), not a selected order statistic; tail bounds of the
    form "cap ≥ 2 × the k-th order statistic" must use the right statistic.
S14. **Momentum buffer and empty blocks** (D8): fine here, but any general theorem should state the convention.
