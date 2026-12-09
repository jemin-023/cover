# Workstream B: harden COVER's evidence before finals

Scope: directions D3, D5, D6, D7, D9, D11 and D13 of the COVER federated-LoRA project. The question is what B must know and do before the 15 Dec 2026 finals.

The report rests on three sources. The first is five literature notes (`research_notes/COVER workstream B research/`). The second is the project's own CPU re-analysis (`repo_evidence.md`). The third is the script outputs in `scripts/*.out`.

How to read the numbers:
- Every project number is copied from `repo_evidence.md` or a `*.out` file. No new project numbers were computed.
- Literature numbers keep the notes' evidence tag: **[abs]** = abstract only; **[abs+text]** = full text checked; **[search]** = search snippet only.
- "COVER" means `COVER-rtr2-r0-clip` (SAFE2), the arm the evidence supports. It is deployed with or without PP2.
  - "Plain" is the last iterate; "+PP2" is the averaged deployment.
  - The repo computes PP2 from the same run as plain (`code/lm/analyze_dcpilot.py`: "PP2 vs plain of the same run"), so PP2 costs no extra runs below.
- COVER+DC and COVER+DC+PA failed earlier tests. They appear in no proposed run below.
- No GPU run, Kaggle fetch or fresh seed was used. Every GPU item is a **proposal**. Each one needs the team's go-ahead, a preregistration, and fresh seeds from 216 upward.
- Every formula taken from the notes was **[derived, Lean pending]** when this report was written (no Lean toolchain on that machine). On 2026-12-09 the algebraic cores were checked in `lean/Audit/Dec09.lean` (see `lean/STATUS.md`, section "2026-12-09 Dec09"). Each formula below carries its own tag: **[Lean-checked: theorem]** or it stays **[derived, Lean pending]**.

## Executive summary

- **B's job before finals is to make the existing COVER result defensible, not to add method work.** Most of that is CPU work this week. The GPU part is a must-do subset of about **13.6 T4-h**, inside a full P1 plan of **36.1 T4-h** (19.6 T4-h in the lean version). All of it is proposed, not approved.
- **D7 is the biggest exposure: FedAvg-n was never tuned.** It ran at (η_s, β) = (1.0, 0.0) in every campaign. Taking FedAvg-n's best *stored* eval mark (chosen with the test set) still leaves COVER ahead: X −0.345 nats with 20/20 wins, QX −0.374 with 20/20. But that best mark is the first one (round 10) in 18/20 seeds, so real early stopping may recover more: this is **not an upper bound**, and only a tuned, densely evaluated FedAvg-n settles it. The FL literature says untuned baselines are the first thing reviewers attack. A tuned-FedAvg-n run with equal budget is the top GPU item.
- **D6: COVER costs no extra compute, but it is not always time-neutral.** At our round length (D = 3.59 s), the COVER/TOP round-time ratio has a 90th percentile of **1.90**, and P(ratio > 1.10) = **0.34**. At phone-scale rounds (60 s) the 90th percentile is 1.08. This is a model, not a measurement, and the harness's **28× compute spread is a stress case**: the literature reports about one order of magnitude. The deadline-and-drop baseline the problem statement hints at has **never been run on GPT-2**, although its arms exist in code.
- **D3: the dashboard's "pull" flag points at the wrong clients.** Under COVER it flags the two weakest devices in **100 % of runs**, because the median-clip envelope allows pull up to 2.29–2.5. The update share measures where the update goes, not who benefits. Its correlation with per-client gain flips sign across arms and worlds. The literature agrees that geometry scores carry a self-inclusion and norm bias. Only loss-based measures can support "no client quietly dominates".
- **D5: COVER uses the same compute as top-only training on weak devices (733 vs 736 GFLOP per round).** It still costs them in two other ways: **×1.9 activation memory** and **×6 upload per report**, which is **+26 % total upload per run**. No cost has yet been measured on the real Flower/Compose nodes.
- **D11: the effect is large and concentrated.** In world X COVER gives −37.9 % perplexity vs naive FedAvg and −15.5 % vs tuned FedNova, with 20/20 wins each. The gain sits in the weak domains (legal, code). **The worst client (wiki) is not lifted:** in L it is +2.5 % vs FedNova, winning 0/20. There is **no win in the alike worlds** (H, Q, S1). Naive FedAvg ends no better than an untrained model in X, L and QX. That is the clearest picture of "quiet dominance" for judges.
- **D9: no confirmatory scale result exists yet.** SCALE2 (TinyLlama, seeds 210–215) is not fetched. Only two exploratory TinyLlama seeds exist, and in both COVER leads. A TinyLlama run costs about **1.0 T4-h**, so a 20-seed × 3-arm campaign (about 60 T4-h) exceeds one account-week. A 5-client, one-domain-per-client design has precedent (FS-LLM, FedBiOT). Judges who know OpenFedLLM or FlowerTune will still expect 10–20+ clients with partial participation.
- **D13: provenance is weak and some bounds are mislabelled.**
  - Rows carry no device, precision or commit field.
  - Two different files are both named `lm9_wd0.jsonl`.
  - LM1's FedAvg-n pairs straddle two devices.
  - "0/20 → < 13.9 %" is a **one-sided** bound (16.8 % two-sided).
  - 19/20 wins give CP lower bounds of **0.751** (two-sided 95 %) and **0.784** (one-sided 95 %). 18/20 gives **0.683 / 0.717**.
  - 41 uncorrected tests have a familywise error rate of **0.878**.
- **The GPU plan is one shared, fully instrumented fresh-seed campaign.** It turns on dense eval, checkpoints, per-round influence logging and provenance fields together. The same COVER runs then serve D3, D7, D11 and D13.
- **Only formulas tagged [Lean-checked: ...] are proved**, and only in the scope `lean/STATUS.md` states (algebraic core; the Taylor remainder, the near-orthogonality approximation and all measured numbers stay numeric). Every other formula stays [derived, Lean pending].

---

## D3: the influence panel measures parameter displacement, not effect on loss

### Literature

The literature splits influence measures into two families ([Wang et al., arXiv 2009.06192](https://ar5iv.labs.arxiv.org/html/2009.06192) [abs+text]; [CGSV, NeurIPS 2021](https://papers.nips.cc/paper_files/paper/2021/file/8682cc30db9c025ecd3fee433f8ab54c-Paper.pdf) [abs+text]).
- **Utility-based measures** estimate an effect on validation loss or accuracy. Examples: leave-one-out (LOO), the federated Shapley value, GTG-Shapley, Fed-Influence, and first-order In-Run/TracIn scores.
- **Geometry-based measures** use only how updates line up in parameter space. Examples: CGSV cosine, cosine to the aggregate, and projection shares like our s_k.

Only the first family can support a claim about effect on the model's loss. Among geometry scores, CGSV is the only one designed to be norm-free, and only because it rescales every update to a fixed norm before aggregating.

A 2026 paper shows a "self-inclusion bias" directly ([Sendros et al., arXiv 2611.16065](https://arxiv.org/html/2611.16065v1) [abs+text]). When a client is scored against an aggregate that contains its own update, the score grows with the update's norm.
- Their approximation (Eq. 7) is cos(δ_i, δ̄) ≈ ‖δ_i‖/(K‖δ̄‖). It matched measured cosines within 3 %.
- A pure-noise client's mean score rose from 6.1 to 48.8 and overtook honest clients by round 16.
- Their fix is a leave-self-out reference δ̄_{−i}.

Validation practice is mixed.
- Fed-Influence correlates with truly retrained LOO at 0.9857 on a convex problem, falling to 0.6200 on a non-convex non-IID CNN ([Xue et al., arXiv 2012.10936](https://ar5iv.labs.arxiv.org/html/2012.10936) [abs+text]).
- The VLDB 2024 benchmark finds LOO changes under data replication "exhibit high dispersion" ([Chen & Li, PVLDB 17](https://vldb.org/pvldb/vol17/p2077-li.pdf) [abs+text]).
- Shapley values themselves shifted by up to about 50 % of total reward between aggregation strategies ([Geimer et al., arXiv 2405.08044](https://arxiv.org/html/2405.08044v4) [abs+text]).
- So with five clients, no single estimator is ground truth.

Two findings bear directly on our dashboard.
- Wang et al.'s federated Shapley value gives an absent client **0** for that round. That is citable precedent for our analysis definition ("absent rounds count as 0").
- First-order gradient scoring is cheap on GPT-2 small: 70.5 vs 76.2 points/s against plain training ([In-Run Data Shapley, arXiv 2406.11011](https://arxiv.org/html/2406.11011v3) [abs+text]).

No evidence was found that Flower, FATE, FedML, NVFlare or IBM FL show per-client influence in a UI. A live panel is custom work, so it must state its own definitions on screen.

### Our data

`scripts/b1_influence.py` found that the dashboard and the analysis use two different "pull" definitions, and that they disagree on whom to flag:

| world | arm | pull_abs0 (analysis) | pull_rep (dashboard) | flagged by dashboard def | flagged by analysis def |
|---|---|---|---|---|---|
| Q | COVER | .35 .65 .82 .90 .63 | .35 .77 1.10 **2.03 2.05** | clients 3, 4 in **100 %** | client 3 in 5 % |
| Q | FedNova-clip | .59 1.15 1.47 .12 .10 | .59 1.35 1.96 .25 .28 | clients 1, 2 in 95–100 % | client 2 in 85 % |
| Q | FedAvg-n | **2.93** .10 .05 .00 .00 | 2.93 .13 .07 .00 .00 | client 0 in 100 % | client 0 in 100 % |
| QX | COVER | .29 .68 .71 .99 .69 | .29 .79 .95 **2.22 2.25** | clients 3, 4 in **100 %** | client 3 in 15 % |

What the table shows:
- Under the dashboard definition, **every arm flags someone in 20/20 runs**, so the flag does not separate arms.
- Under COVER it flags the weak devices, which hold the least data. The cause is the median-clip envelope, which allows pull up to nκ²/(κ²+n−1) = 2.29–2.5 (gap audit ed403ae). **[Lean-checked, equal-norm case: `Audit.Dec09.envelope_pull`, `envelope_attained`, `envelope_numbers`]**. The bound needs the equal-norm assumption: a median clip alone gives only that half the reports are at least the median, and with norms (κc, c, c, 0, 0) at n = 5, κ = 2 the pull is 10/3 > 5/2 (`Audit.Dec09.envelope_needs_equal_norm`; correction logged in `AUDIT_DISCREPANCIES.md` §J, J01). It is not dominance.

Share does not track benefit. Within a run, the Spearman correlation between cumulative share and per-client gain is:
- +0.90 for COVER;
- −0.55 / +0.60 for FedNova-clip (Q / QX);
- −0.90 / +0.55 for FedAvg-n (Q / QX).

Outcome numbers tell the dominance story directly.
- **QX per-client gains** (nats):
  - FedAvg-n: +.06 +.19 +.25 **−.35 −.37**. Two clients end worse than untrained.
  - COVER: +.004 +.41 +.46 +.85 +.68.
- **QX leave-one-out of client 0** (n = 10):
  - removing it **improves** FedAvg-n by 0.198 nats;
  - under COVER it costs 0.049 nats;
  - under FedNova-clip it costs 0.035 nats.
- **Cumulative share of client 0**: .945 (FedAvg-n), .122 (FedNova-clip), .045 (COVER).

So LOO and share rank client 0 the same way across three arms. That is three points, not a validation. The gap audit also found share ≈ squared-norm share (r = 0.965). The gain share G_k is unstable when the total gain is near zero: QX FedAvg-n gives G = −0.65, −2.13 … 3.64.

The algebra behind this:
- Σ_k s_k = 1, with s_k = (w_k²‖u_k‖² + Σ_{j≠k} w_k w_j⟨u_k,u_j⟩)/‖Δ‖². **[Lean-checked: `Audit.Dec09.share_sum_one`, `share_decomp`; Δ ≠ 0]**
- When updates from different domains are nearly orthogonal, s_k ≈ q_k, the squared-norm share. For exactly orthogonal updates s_k = q_k **[Lean-checked: `Audit.Dec09.share_orthogonal`]**. The near-orthogonal step is an approximation; it needs a numerical check, not Lean.
- For a data-rich client the FedAvg weight therefore enters **squared**.

### Gap

The panel has no loss-based measure. A judge watching it would see COVER's weakest devices marked "over-influential". No validation exists beyond three LOO points. The existing rows hold shares and norms but no checkpoints, so first-order loss attributions cannot be computed after the fact.

### Next actions

**CPU now**
- **Change the primary audit view.** Show per-client test CE against that client's own untrained baseline (gain g_k in nats, with "worse than untrained" in red) and the count of clients below baseline. Show nats, not gain shares.
- **Keep the share panel as a secondary view.** Use the analysis definition (absent = 0, Wang precedent) and label it "share of the update, not of the benefit". Mark the 1.25 line "preregistered threshold (LM10 I2), not derived". If the reported-only pull stays, show it as a separate "pull when present" rate, never as a flag.
- **Add a leave-self-out alignment column** cos(u_k, Δ_{−k}), following Sendros et al.
- **Add logging to the runner** (code only):
  - the per-round first-order attribution φ_{k,t} = −⟨g_val, w_k u_k⟩ on per-domain validation sets, a 5×5 matrix;
  - the second-order residual Σ_k φ_{k,t} − ΔL_val;
  - per-round LOO on reconstructed models, which costs 5 extra forward evaluations per round.
- **State the coalition convention** on the panel.
  - With fixed weights, per-round Shapley_k = a_k + ½b_kk + ½Σ_{j≠k} b_kj, and LOO_k = a_k + ½b_kk + Σ_{j≠k} b_kj. The two coincide at first order.
  - With renormalised weights (what a retrained LOO run does), LOO_k = a_k − (w_k/(1−w_k))Σ_{j≠k} a_j. This can flip sign for the data-rich client.
  - All three formulas are **[Lean-checked: `Audit.Dec09.qgame_loo`, `qgame_shapley`, `qgame_shapley_sum`, `qgame_loo_sum`, `renorm_loo`, `renorm_loo_flip`, `renorm_factor_08`]** for an exactly quadratic loss (`utilL_eq_qgame`); the Taylor remainder o(‖Δ‖²) of a general loss is not formalised. The note's remark "any semivalue equals a_k for an additive game" is proved here only for Shapley and LOO (`first_order_coincide`).
- **Lean cores** (done 2026-12-09, `lean/Audit/Dec09.lean`): Σ s_k = 1 with its decomposition, the quadratic-game Shapley and LOO formulas, first-order additivity, and the renormalised LOO formula.

**GPU proposal**
- Turn φ and per-round-LOO logging on in the shared campaign C1 (no extra runs).
- Retrained LOO on QX (item C3): every client, 3 arms (COVER, FedNova-clip, untuned FedAvg-n), 5 seeds (218–222). That is 3 × 5 × 5 = 75 runs × 0.1 = **7.5 T4-h**. A lean version (clients 0 and 4 only) is 30 runs = **3.0 T4-h**.
- The full runs are reused from C1.
- Exact retrained Shapley (2⁵ = 32 subset runs per seed, about 3.2 T4-h per seed on GPT-2) is P2.

---

## D5: COVER uses the same compute, but more memory and upload

### Literature

The two research communities report different cost metrics.
- **LLM-FL papers** report peak GPU memory, message size and wall-clock, rarely FLOPs.
  - FS-LLM reports GPU memory, message size and computation time ([arXiv 2309.00363](https://arxiv.org/abs/2309.00363) [abs+text]).
  - FedKSeed compares accuracy, communication, memory and computation ([arXiv 2312.06353](https://arxiv.org/abs/2312.06353) [abs+text]).
- **FL-systems papers** headline time-to-accuracy (TTA) in simulated clock time.
  - Oort ([arXiv 2010.06081](https://arxiv.org/abs/2010.06081) [abs+text]).
  - REFL, which calls TTA "a crucial performance metric" ([arXiv 2111.01108](https://arxiv.org/abs/2111.01108) [abs+text]).
  - PAPAYA ([arXiv 2111.04877](https://arxiv.org/abs/2111.04877) [abs+text]).
  - FedScale converts each message to time as traffic_size / client_bandwidth ([arXiv 2105.11367](https://arxiv.org/abs/2105.11367) [abs+text]).

On LoRA's own savings, the LoRA paper reports throughput rising from 32.5 to 43.1 tokens/s per V100, about 25 % faster ([Hu et al., arXiv 2106.09685](https://arxiv.org/abs/2106.09685) [abs+text]). It skips weight gradients for frozen weights, but not the forward pass or activation backprop.

Kaplan's 6N-per-token rule therefore needs adapting ([Kaplan et al., arXiv 2001.08361](https://arxiv.org/abs/2001.08361) [abs+text]).

The nearest published analogue to "weak devices train part of the model" is EmbracingFL ([arXiv 2406.15125](https://arxiv.org/abs/2406.15125) [abs+text]). It defines weak clients as having about 15 % of the memory and reports accuracy close to the all-strong setting.

No FL paper was found that reports measured Joules for LoRA on a GPT-2-size model. The energy method of Qiu et al. is known only from conflicting search summaries ([arXiv 2102.07627](https://arxiv.org/abs/2102.07627) [search]).

### Our data

From `scripts/b2_cost.py` (Tesla T4, fp16 autocast, batch 8 × 128, world Q, T = 40, mean over 20 seeds, clients k = 0..4):

| world Q | FedAvg-n | FedNova-clip | COVER |
|---|---|---|---|
| local steps | 1600 680 292 67 28 | 1600 696 308 77 30 | 1600 696 308 **52 21** |
| depth of weak clients (3, 4) | top-2 | top-2 | **full (12)** |
| compute (TFLOP) | 837 356 153 25 10 (Σ 1381) | 837 364 161 28 11 (Σ 1401) | 837 364 161 27 11 (Σ 1401) |
| peak activation MiB above resident (479) | 1518 ×3, **797** ×2 | same | **1518** ×5 |
| upload per report (MB) | 1.475 ×3, 0.246 ×2 | same | **1.475** ×5 |
| upload per run (MB) | 59 50 43 4.1 3.4 (Σ 160) | 59 53 47 5.4 4.0 (Σ 168) | 59 53 47 **31 22** (Σ **212**) |
| measured run wall time, T4 | 400 s | 404 s | 403 s |

Per step, the bench gives:
- GFLOP: top 366.3, full 523.3, checkpointed 703.6;
- ms: 58.7, 89.8 and 119.5.

What this shows:
- Per round, 2 top-only steps cost 733 GFLOP and 1.41 full steps cost 736 GFLOP. So **COVER uses the same FLOPs on the weak devices by construction.** Measured T4 time is about 4 % higher (4.7 vs 4.5 GPU-s per run for client 3), because top-only steps run faster than their FLOPs predict.
- The wall-clock ratio of top to full steps is 0.654, against a FLOP ratio of 0.700. Report both.
- COVER-B's chunked schedule reaches 804 MiB at full depth on d1 (`research/d4`).

The LLM-FL note gives an analytic check (**[Lean-checked as exact arithmetic: `Audit.Dec09.gpt2_flops`, `gpt2_flops_vs_measured`, `kaplan_cancellation`, `lm_head_fraction`]**; the decomposition into forward / activation backward / recompute is the note's model, and the agreement with the measured numbers is a numerical comparison):
- forward plus activation-gradient backward ≈ 520.5 GFLOP, against 523.3 measured;
- top-2 ≈ 367.5, against 366.3 measured;
- the naive Kaplan figure 6·N_nonemb·T lands near the full-depth value only by coincidence;
- report the decomposition (forward / activation backward / recompute), not "6N".

The repo's analytic MAC model already has a Lean-checked top/full cost ratio in (0.703, 0.704) (`Audit.D4.cost_top_full_ratio`, `lean/STATUS.md`). The note's forward / activation-backward decomposition is not in `lean/STATUS.md`.

### Gap

Missing so far:
- **Real-node measurements.** Nothing has been measured on the real Flower/Compose nodes; this waits on A's PR #17 fields.
- **Download bytes, energy and TTA.** None is reported.
- **COVER-B's lower memory on a T4.** It has not been measured there.

### Next actions

**CPU now**
- **Publish one cost table.** Columns: GFLOP/step (measured and analytic), ms/step (T4 fp16), peak MiB, upload and download per report, steps per round (weak, strong), and TTA.
  - TTA = the first eval mark at which mean CE reaches a stated target, for example FedNova-clip's final CE. It can be computed from existing rows.
  - State hardware, dtype and seed count.
- **Give energy as an estimate.** Use the formula nvidia-smi power × time and name that method.
- **Specify the PR #17 fields** B needs from A: per-client wall time, peak RSS/VRAM, and bytes up and down.

**GPU proposal**
- **Log peak memory and download bytes inside C1.** No extra runs.
- **Time TinyLlama under fp16 autocast (item C6).** One full COVER run, about **1.0 T4-h**, measuring speed and stability. If fp16 is stable and faster, every later TinyLlama budget shrinks.

---

## D6: the deadline-and-drop baseline exists in code but has no rows

### Literature

Device traces agree on roughly an order of magnitude of compute spread.
- FedScale says compute and network "can exhibit order-of-magnitude difference". Its bandwidth spans about 10³–10⁵ kbps ([arXiv 2105.11367](https://arxiv.org/abs/2105.11367) [abs+text]).
- PAPAYA says device compute "differ[s] by an order of magnitude". Its per-client training time spans "more than two orders of magnitude" once data volume is included ([arXiv 2111.04877](https://arxiv.org/abs/2111.04877) [abs+text]).

Google production over-selects **130 %** of the target device count ([Bonawitz et al., arXiv 1902.01046](https://arxiv.org/abs/1902.01046) [abs+text]). Of its sessions, **22 %** completed training but were rejected for reporting late.

PAPAYA gives the cleanest drop-versus-no-drop comparison ([arXiv 2111.04877](https://arxiv.org/abs/2111.04877) [abs+text]).
- Over-selection "drops the slowest clients", and those "often have more training examples".
- Test perplexity rose from 68.38 to 72.97 overall, and from 47.82 to 73.24 for 99th-percentile-data clients (+53 %).
- Time fell from 130.60 h to about 18.3–18.6 h.

Buffered async ([FedBuff, arXiv 2106.06639](https://arxiv.org/abs/2106.06639) [abs+text]) draws delays from a half-normal that matches production. TimelyFL reports that FedBuff can lose final accuracy because fast clients dominate ([arXiv 2304.06947](https://arxiv.org/abs/2304.06947) [abs+text]).

Flower 1.x has real-time timeouts but no virtual clock ([ServerConfig docs](https://flower.ai/docs/framework/ref-api/flwr.server.ServerConfig.html) [search]; [simulation docs](https://flower.ai/docs/framework/how-to-run-simulations.html) [search]). A deadline therefore bites only where containers are genuinely slow.

### Our data

`scripts/b3_wallclock.py` is **a model, not a measurement**. Device speeds come from the harness budgets: 40 / 20 / 10 / 2.81 / 1.41 full-depth steps per deadline D, a **28× spread**, with D = 3.59 s.

| policy | round time | reporters | domains trained at full depth |
|---|---|---|---|
| WAIT-40 | 28.3 × D | 5 | 5 |
| WAIT-10 | 7.1 × D | 5 | 5 |
| WAIT-2 | 1.42 × D | 5 | 5 (strong clients idle 95 % of the deadline) |
| DROP-10 | 1 × D | 3 | news, wiki, dialog (**legal and code lost**) |
| DROP-2 | 1 × D | 4 | code lost |
| TOP (FedNova-clip / FedAvg-n) | 1 × D | 5 | 3 (legal, code top-only) |
| COVER | 1 × D | 5 | **5** |

The bandwidth Monte Carlo draws uplinks from LogUniform[1, 100] Mbit/s, independent of compute:

| D | median ratio COVER/TOP | 90th percentile | P(ratio > 1.10) | upload share of a COVER round |
|---|---|---|---|---|
| 3.59 s | 1.00 | **1.90** | **0.34** | 0.60 |
| 60 s | 1.00 | 1.08 | 0.07 | 0.10 |

In the correlated worst case (weak devices on 1 Mbit/s), the ratio is **2.77×** at D = 3.59 s and 1.16× at D = 60 s. So COVER uses the same compute but is not always time-neutral. With short rounds, its 6× weak-device upload can dominate. The D4 nested-rank variant (r_w = 4, half the upload) is the direct fix.

`fedlora.alloc` already has a `NoWeak` arm (weak clients do 0 steps, i.e. DROP-3). The `full-same` allocation is WAIT-E. Neither has rows.

### Gap

- **The time model is not calibrated.** No measured container times exist to check it against.
- **The 28× spread is not sourced.** It has to be presented as a stress case.
- **Two baselines are missing.** No async baseline exists. The drop and wait baselines have no GPT-2 accuracy rows, so we can say what they cost in time but not what they cost in model quality.

### Next actions

**CPU now**
- **Extend `b3_wallclock.py`** (a model, still labelled as one) with:
  - a sourced compute multiplier, LogUniform[1, 10], at fixed quantiles m = 1, 1.78, 3.16, 5.62, 10, for reproducibility;
  - half-normal per-round jitter with σ swept, since σ itself is unsourced;
  - an event-driven FedBuff simulation with K = 2 or 3 (K = 10 is impossible with 5 clients);
  - a row for the nested-rank (r_w = 4) upload.
- **Write all policies with one per-client time model:** T_i = s_i·t_step·m_i + U_i/BW_i + D_down/BW_i^down + L (a model definition from the notes, not a derivation; its consequences for WAIT-E / DROP-E / COVER round times are **[Lean-checked: `Audit.Dec09.wait_round_time`, `drop_reporter_iff`, `drop_reporters_table`, `wait_table`, `cover_within_deadline`]**).
- **On slides, show both cases.** Use the 28× case labelled "stress case" next to the sourced 10× case.
- **For Flower**, return per-client training and upload time in the reply metrics. That gives a virtual clock. Compare it with Docker container times once PR #17 lands.

**GPU proposal**
- **Run the two straggler arms (item C2).** DROP-3 (`NoWeak`) and WAIT-E (`full-same`) on world X, seeds 218–237. The preregistration must fix E, since what WAIT-E means depends on it. That is 2 arms × 1 world × 20 seeds = 40 runs × 0.1 = **4.0 T4-h** (lean, 10 seeds: **2.0 T4-h**).
- **Reuse COVER from C1** on the same seeds.
- **Report three things:** per-domain CE, which shows the PAPAYA-style subgroup cost on legal and code; per-client inclusion rate; and modelled round time.

---

## D7: tune FedAvg-n before anything else

### Literature

The Field Guide to federated optimisation is explicit ([Wang et al., arXiv 2107.06917](https://arxiv.org/abs/2107.06917) [abs+text]).
- "A server learning rate of 1.0 is not always optimal, even for FedAvg."
- Client and server learning rates should be tuned together, because the good region is often a staircase.
- Report the best and second-best configurations.

Reddi et al. tuned on half-decade log grids. They found τ = 10⁻³ "almost as well" as any other value ([arXiv 2003.00295](https://arxiv.org/abs/2003.00295) [abs+text]).

Under noisy federated evaluation, sophisticated tuners do no better than simple ones ([Kuo et al., arXiv 2212.08930](https://arxiv.org/abs/2212.08930) [search]).

The literature also argues for deferring every other baseline:
- **FedProx ties FedAvg with LoRA.**
  - OpenFedLLM used μ = 0.01. General MT-Bench: FedProx 3.201 vs FedAvg 3.346 ([arXiv 2402.06954](https://arxiv.org/abs/2402.06954) [abs+text]).
  - FedLLM-Bench names "FedAvg and FedProx" the two most effective methods ([arXiv 2406.04845](https://arxiv.org/abs/2406.04845) [abs+text]).
  - Part of FedProx's original gain came from keeping stragglers' partial work (μ = 0) ([arXiv 1812.06127](https://arxiv.org/abs/1812.06127) [abs+text]). Our FedAvg-n already does that.
- **Server-adaptive methods show no consistent gain.** On Fed-Aya, FedAdam scores 4.71 against FedAvg's 4.90 ([FedLLM-Bench](https://arxiv.org/abs/2406.04845) [abs+text]).
- **Trimmed mean and median are degenerate at n ≤ 5 and hurt minority domains.** With zero attackers on non-IID MNIST, coordinate-wise median scored 80.36 % against 98.75 % for averaging ([Karimireddy et al., arXiv 2006.09365](https://arxiv.org/abs/2006.09365) [abs+text]).
- **MIFA was validated only with equal local work** ([arXiv 2106.04159](https://arxiv.org/abs/2106.04159) [abs+text]). In FedAU's benchmark it was roughly level with naive averaging on CIFAR-100: 48.4 vs 48.8 ([arXiv 2306.03401](https://arxiv.org/abs/2306.03401) [abs+text]).
- **Newer federated-LoRA comparators do not vary per-client compute.** This covers FFA-LoRA, FedSVD and Fed-SB ([FedSVD, arXiv 2505.12805](https://arxiv.org/abs/2505.12805) [search]; [FedRot-LoRA, arXiv 2602.23638](https://arxiv.org/abs/2602.23638) [abs+text]). COVER can be framed as orthogonal to them.

### Our data

FedAvg-n ran at (η_s, β) = (1.0, 0.0) with COVER's local lr0 0.2 in every campaign. FedNova-clip was tuned to (0.3 or 1.0, 0.5).

FedAvg-n's test CE **rises after round 10** in X, L and QX. In X the median is 3.164 at round 10 and 3.311 at round 40, against 3.308 untrained.

Best-stored-mark stopping for the baselines; COVER's final CE still wins (`b6_oracle_baselines.out`). These are the best of the **stored marks** (rounds 10, 20, 25, 30, 35, 40), chosen with the test set. FedAvg-n's minimum falls on the **first** mark in 18/20 (X), 17/19 (L) and 18/20 (QX) seeds, so its true early-stopped value may be lower. **This is not an upper bound** on what early stopping or tuning recovers.

| world | COVER − FedAvg-n, final (HL) | COVER − FedAvg-n, oracle-stopped (HL, wins) | COVER − FedNova-clip, oracle (HL, wins) |
|---|---|---|---|
| X | −0.471 | **−0.345, 20/20** | −0.161, 20/20 |
| L | −0.461 | **−0.316, 19/19** | −0.150, 20/20 |
| QX | −0.522 | **−0.374, 20/20** | −0.156, 20/20 |
| H / Q / S1 | +0.006 / +0.005 / +0.027 | +0.012 / +0.011 / +0.033 | +0.021 / +0.016 / +0.025 |

About 70 % of the naive-FedAvg gap survives stopping at the best *stored* mark, but because that mark is at the edge of the eval grid this does not show that "ran too long" is ruled out. Best-mark stopping is not a substitute for tuning the local lr, server step or local steps. In the alike worlds COVER's small cost grows when baselines are stopped at their best.

### Gap

- **No tuned FedAvg-n exists.**
- **No deadline-drop or wait-for-all accuracy rows exist** (shared with D6).
- **COVER's own tuning budget is not disclosed**, so equal-budget tuning cannot yet be shown.

### Next actions

**CPU now**
- **Write the tuning protocol into the preregistration.**
  - FedAvg-n grid: η_l ∈ {η₀·10^−0.5, η₀, η₀·10^0.5} × η_s ∈ {1, 10^0.5}, i.e. 6 configs.
  - Optional seventh config: server momentum 0.9 (FedAvgM), the closest cousin of COVER's heavy-ball server step. It adds 4 runs (+0.4 T4-h), which are not in the totals below.
  - Select on mean held-out validation CE over the last eval marks, never on the test set.
  - Tuning seeds 216–217, disjoint from the confirmatory seeds.
  - Report the best and second-best configurations.
- **Count COVER's own tuned configs and seeds.** Either match the baseline's budget or disclose the difference.
- **Treat a strong-client step cap K_max as a fair FedAvg knob.** Per-client step normalisation is not one, because that is FedNova.
- **For the deferred baselines, prepare implementations and grids only:**
  - FedProx with μ scaled to η·K_strong (the prox term caps strong clients at about 1/(ημ) effective steps via exp(−ημK); **[Lean-checked: `Audit.Dec09.prox_contraction`, `prox_cap`, `prox_saturation`]**);
  - FedAdam with τ checked against the measured median |ΔB| (regime argument **[Lean-checked for the single bias-corrected step m = Δ, v = Δ²: `Audit.Dec09.adam_bounds`, `adam_sgd_regime`, `adam_sign_regime`]**; the multi-round β2 behaviour stays [derived, Lean pending]);
  - MIFA with step normalisation and a staleness cap (memory about 0.9 MB fp32 per client for c_attn-only r = 8 **[Lean-checked: `Audit.Dec09.lora_b_memory`]**; the K_strong/K_weak size ratio and its removal by step normalisation **[Lean-checked: `Audit.Dec09.mifa_normalised`]**; the staleness-cap rule is a design choice, not a derivation);
  - trimmed mean with an n ≤ 2 fallback.

**GPU proposal**
- **C0, tuning:** 6 configs × 2 worlds (X, QX) × 2 seeds (216–217) = 24 runs × 0.1 = **2.4 T4-h**.
- **C1, confirmatory:** 4 arms × 2 worlds (X, QX) × 20 seeds (218–237) = 160 runs × 0.1 = **16.0 T4-h**.
  - The tuned-FedAvg-n arm cannot start until C0 has been analysed. The other three C1 arms can run alongside C0.
  - Arms: COVER-rtr2-r0-clip (evaluated with and without PP2), FedNova-clip, FedAvg-n untuned, FedAvg-n tuned.
  - Lean version, 10 seeds (218–227): **8.0 T4-h**. Its binomial bounds are weaker than the 20-seed ones and were not computed here.
  - Turn on all instrumentation: dense_eval, keep_theta, φ and per-round-LOO logging, peak memory, bytes, and provenance fields.
- **P2:** FedProx, FedAdam, MIFA and trimmed mean, each ≤ 6 configs × 2 tuning seeds × 1 world (1.2 T4-h) plus 10 confirmatory seeds (1.0 T4-h), so about 2.2 T4-h per baseline.

---

## D9: no confirmatory scale result yet; SCALE2 has to be fetched first

### Literature

Standard federated LLM benchmarks use 7B-class models.
- **Participation** is partial: about 10–20 % of 10–750 clients per round. Examples: OpenFedLLM 2/20 ([arXiv 2402.06954](https://arxiv.org/html/2402.06954v1) [abs+text]); FedLLM-Bench 4/38 to 10/747 ([arXiv 2406.04845](https://arxiv.org/html/2406.04845) [abs+text]).
- **Training settings:** 10–30 local steps and LoRA rank 8–32.

FlowerTune (NeurIPS 2025 D&B) is the only benchmark that tests sub-1B models, from SmolLM2-135M upward ([arXiv 2506.02961](https://arxiv.org/html/2506.02961v2) [abs+text]).
- It samples 20 % of clients per round over 15 rounds.
- The choice of aggregation strategy made only marginal differences compared with the choice of base model.
- At 135M, its medical multiple-choice average is 25.04 %, about chance.

Small, full-participation, one-domain-per-client designs do have precedent: FS-LLM with 3/8/9 clients ([arXiv 2309.00363](https://arxiv.org/html/2309.00363v1) [abs+text]) and FedBiOT ([arXiv 2406.17706](https://arxiv.org/html/2406.17706v1) [abs+text]).

On hardware and settings:
- **A T4 cannot run bf16**, because bf16 needs compute capability 8.0 ([NVIDIA forum](https://forums.developer.nvidia.com/t/how-to-set-dtype-for-nvidia-nim-3-8b/352121) [search]).
- **Weight formats:** TinyLlama ships fp32 weights ([HF card](https://huggingface.co/TinyLlama/TinyLlama-1.1B-intermediate-step-1431k-3T) [search]) and Qwen2.5-0.5B ships bf16 ([HF card](https://huggingface.co/Qwen/Qwen2.5-0.5B) [search]). Qwen therefore needs an fp16 overflow smoke test.
- **Learning rates** in the benchmarks are low: 5e-5 → 1e-6 in OpenFedLLM and FlowerTune, 2e-5 in FedLLM-Bench. FS-LLM's grid runs up to 5e-3.
- **Our TinyLlama lr:** the D9 note gives 2e-3 for the TinyLlama rows. This value was not checked against the repo config in this pass.

### Our data

- **TinyLlama exploratory runs** (seeds 100/101; development, not confirmatory). COVER 2.099 / 2.112, FedNova-clip 2.156 / 2.170, FedAvg-n 2.175 / 2.234, untrained 2.354 / 2.352.
- **COVER-clip without the trust region diverges** on seed 101 (3.964).
- **SCALE2** (`code/results/lm/prereg_scale2.md`, seeds 210–215, kernel `alibabawan/iitb-lm-scale2`) is not fetched into the repo. Fetching it needs another person's Kaggle credentials. With n = 6, S-A and S-B pass only at 6/6 wins.
- **Cost:** about 1.0 T4-h per TinyLlama run (≈ 3650 s, 5 clients, T = 30, fp32). A 20-seed × 3-arm campaign is about 60 T4-h, which exceeds free Kaggle quota for one account and week.
- **Scope:** still only 5 clients and 5 domains.

### Gap

- **No confirmatory scale result in the repo.**
- **No partial participation, and no N > 5.**
- **The TinyLlama learning rate has not been swept.**

### Next actions

**CPU now**
- **Fetch SCALE2 and analyse it per `prereg_scale2.md`.** The fetch is not a GPU run, but it needs the credential holder.
- **Build the N = 20 partition.** Split each domain 4 ways as the primary partition. Add Dirichlet α ∈ {0.1, 1} as a sensitivity partition, following FS-LLM's α sweep.
- **Write sequential simulation:** one frozen base model, with clients trained one after another.
- **Keep client sampling identical across arms within a seed** (common random numbers), as the Field Guide recommends.

**GPU proposal** (the arms are always COVER-rtr2-r0-clip, FedNova-clip, FedAvg-n untuned and FedAvg-n tuned):
- **C5, GPT-2 at N = 20 with K = 5 sampled per round, T = 40:** 4 arms × 10 seeds (238–247) × 0.1 = **4.0 T4-h**. Lean, 5 seeds: **2.0 T4-h**.
  - Use the tuned FedAvg-n values from N = 5.
  - Evaluation cost grows with N. The note's +20–30 % estimate is **unmeasured** and is not included in the 0.1 rate.
- **C6, TinyLlama fp16 timing:** about **1.0 T4-h** (see D5).
- **P2, TinyLlama confirmatory extension after SCALE2 is read:** COVER vs FedNova-clip, 6 more seeds (249–254) = 2 × 6 × 1.0 = **12 T4-h**, or 18 T4-h with untuned FedAvg-n added.
- **P2, a learning-rate sweep:** 3 learning rates × 2 arms × 1 seed × 1.0 = 6 T4-h at full length. Any half-length run is an untested cost assumption.
- **P2, a Qwen2.5-0.5B rung:** cost unmeasured; time one round first.

---

## D11: the gain is in the weak domains, and the worst client is not lifted

### Literature

- **Fairness reporting.** q-FFL measures uniformity by the variance of per-device accuracy and reports the worst 10 % and best 10 % of devices ([arXiv 1905.10497](https://ar5iv.labs.arxiv.org/html/1905.10497) [abs+text]).
- **Admitting non-uniform gains.** FedLLM-Bench reports per-language results and notes that FL does not improve every language ([arXiv 2406.04845](https://arxiv.org/html/2406.04845) [abs+text]). That is precedent for saying so openly.
- **Curves.** FlowerTune shows a training-loss-vs-round figure. OpenFedLLM and FedBiOT show none ([FlowerTune](https://arxiv.org/html/2506.02961v2) [abs+text]).
- **Few-run statistics.** With few runs, report interval estimates and score distributions, not bare point estimates ([Agarwal et al., arXiv 2108.13264](https://arxiv.org/abs/2108.13264) [abs+text]).
- **Error bars for paired data.** Paired data need a different error bar from unpaired data ([Nature Methods, "Error bars"](https://www.nature.com/articles/nmeth.2659) [search]).
- **Estimation plots** show every data point plus the effect with its CI ([ACCLab](https://acclab.github.io/robust-statistical-visualization.html) [search]).
- **Bars with error bars** convey uncertainty poorly ([Correll & Gleicher](https://vis.mit.edu/classes/6.859/readings/pdfs/Corell-ErrorBarsConsideredHarmful.pdf) [search]).
- **Task scores at our scale.** Knowledge benchmarks sit near chance for 124M–1.1B models (FlowerTune). Held-out per-domain CE is the defensible primary metric.

### Our data

Final test CE, median over seeds, as perplexity change, last iterate (`b4_eval.out`):

| world | vs naive FedAvg | vs FedNova (tuned) | worst client (wiki) vs FedNova |
|---|---|---|---|
| X | **−37.9 %** ppl (−0.476 nats, 20/20) | **−15.5 %** (20/20) | −1.3 % (15/20) |
| L (client departs) | −37.0 % (19/19) | −16.4 % (20/20) | **+2.5 % (0/20)** |
| QX (data-rich, off-domain) | −41.1 % (20/20) | −15.1 % (20/20) | −1.1 % (13/20) |
| H / Q (mixed) | +0.5 % / +0.4 % | +1.2 % / +0.8 % | +2.1 % / +1.7 % |
| S1 (IID) | +2.5 % | +1.7 % | +1.6 % |

With PP2 deployment, X goes from −32.3 % (vs FedAvg) to −16.3 % (vs FedNova), and the worst client improves on 20/20 (−3.3 %).

What the data show:
- **The gain is concentrated in the weak domains.** In X, legal improves by −0.51 / −1.19 nats and code by −0.34 / −1.02 nats, vs FedNova / vs FedAvg.
- **Naive FedAvg ends no better than an untrained model on average** in X, L and QX: 3.30 vs 3.31 untrained in X, and 3.36 vs 3.32 in QX.
- **Time to quality.** COVER passes FedNova's *final* CE by the first eval mark (round 10) in X, L and QX.
  - Against FedAvg-n the output says round 10 in X, but **round 0** in L and QX. That is because FedAvg-n ends above the untrained model there.
  - With marks this coarse, "by round 10" means "by the first mark".
- **Data limit.** Rows hold 6 eval marks (rounds 10, 20, 25, 30, 35, 40) plus the untrained base, which already serves as the round-0 anchor. (The D11 note says round 0 is missing; it is not.) A curve is therefore 7 points. No checkpoints are saved, so text samples need new runs.
- **Figure already made:** `figures/b4_convergence.svg` shows FedAvg dipping at round 10 and then climbing.

### Gap

- **No dense curves.** A curve has only 7 points.
- **No worst-client curve.**
- **No paired estimation plot.**
- **No per-client before/after view.**
- **No text samples.**
- **No fairness table.**

### Next actions

**CPU now** (from existing rows)
- **The main exhibit: a final per-domain table.**
  - Rows: the 5 domains, then mean, worst and weak.
  - Columns: untrained CE, and each arm's CE with a seed interval.
  - Next to each, ΔCE in nats and the ppl change 1 − exp(ΔCE). The ppl ratio exp(ΔCE) follows from the definition ppl = exp(CE); it is **[Lean-checked: `Audit.Dec09.ppl_ratio`; mean perplexity as the geometric mean: `mean_ppl_geometric`]**.
  - Mean perplexity is exp(mean CE), the geometric mean; say so in the caption.
- **Extend the convergence figure.** Add a worst-client panel and seed bands. Plot at the real marks, with markers on an uneven x-axis.
- **Paired estimation plot per world:** per-seed differences COVER − baseline, the median with the order-statistic CI, a zero line, and a right-hand axis in % ppl.
- **Per-client before/after dot plot,** with weak clients highlighted.
- **Fairness table:** across-client SD, worst client, and the share of clients below baseline.
- **State openly** that COVER does not raise the floor of the hardest domain. The problem statement's phrase is about weak *devices*, and wiki is a mid-compute device.

**GPU proposal**
- **No separate campaign.** Turn on dense_eval and keep_theta in C1.
- **From saved weights, generate 3–5 greedy continuations per domain** from one fixed prompt. Do this for the untrained base, untuned FedAvg-n, tuned FedAvg-n, FedNova-clip and COVER-rtr2-r0-clip.
- **Generation is inference only.** Its cost is not in the 0.1 rate and should be timed.

---

## D13: label the bounds correctly and make every row traceable

### Literature

- **Paired comparisons.** Bouthillier et al. recommend the paired probability of outperforming, P(A>B) ([arXiv 2103.03098](https://arxiv.org/abs/2103.03098) [abs+text]).
  - Call a result significant if the CI lower bound exceeds 0.5, and meaningful against γ = 0.75.
  - Detecting P(A>B) > 0.75 at α = β = 0.05 needs **29** trainings.
- **Wilcoxon's null assumes symmetric differences** ([Dror et al., ACL 2018](https://aclanthology.org/P18-1128/) [abs+text]). Blow-ups break that assumption.
- **Bootstrap with few samples.** "A bootstrap test should not be used with less than 20 samples" ([Colas et al., arXiv 1806.08295](https://arxiv.org/abs/1806.08295) [abs+text]).
- **Multiplicity.** The FDA's 2022 guidance sets the structure: a small primary family, Holm within a family, gatekeeping or fixed-sequence between families, and FWER control across all confirmatory families ([FDA PDF](https://www.fda.gov/media/162416/download) [abs+text]). It never mentions FDR, so BH belongs only to exploratory screening.
- **Determinism.** PyTorch does not guarantee reproducibility across releases or platforms ([PyTorch randomness notes](https://docs.pytorch.org/docs/2.5/notes/randomness.html) [abs+text]).
- **Tooling noise.** Zhuang et al. find substantial noise from tooling alone, including on T4s. Deterministic training overhead reached 746 % ([arXiv 2106.11872](https://arxiv.org/abs/2106.11872) [abs+text]).
- **FL-specific practice.** The Field Guide recommends pseudo-random client sampling shared across arms. That is the project's existing paired design ([arXiv 2107.06917](https://arxiv.org/abs/2107.06917) [abs+text]).
- **Disclosure.** The NeurIPS checklist asks for the factors of variability, how error bars were computed, and compute per run including failed runs ([NeurIPS PaperChecklist](https://neurips.cc/public/guides/PaperChecklist) [abs+text]).

### Our data

The results index (`results_index.csv`, 75 result files) found:
- **Rows carry no device, precision, commit or tag field.** 16 of 75 files have no inferable device, and 22 of 75 have a preregistration.
- **Two different files are both named `lm9_wd0.jsonl`.**
  - `code/results/lm/` holds 160 rows (S1 only), md5 7220ec2a.
  - `research/d1/lm9_res/` holds 574 rows (X, H, L, S1), md5 17348124.
  - `analyze_lm9.py` reads the incomplete one by default.
- **`lm7x_wL0.jsonl` still has no analysis file.**
- **Kaggle fp16 and laptop bf16 differ for the same seed.** X seed 175, SAFE2: 2.907 vs 2.872.
- **Cross-device pairing.** Only LM1 world X (seeds 61–69) mixes devices inside a seed pair: FedAvg-n ran on Kaggle, the other arms elsewhere. Any LM1 "COVER vs FedAvg-n" paired number is cross-device. LM9 X splits seeds between Kaggle (8) and d1 (12), but each seed's arms share a device, so that is a valid stratum.

Binomial checks (`b7_rigour_checks.out`):
- **0/20 blow-ups:** upper bound 0.1391 one-sided 95 % CP, 0.1684 two-sided, 0.1611 Wilson.
- **The order-statistic CI** [x(6), x(15)] covers at 0.9586.
- **19/20 wins:** CP one-sided 95 % lower bound 0.7839; two-sided 95 % CI [0.7513, 0.9987].
- **18/20 wins:** one-sided 0.7174; two-sided [0.6830, 0.9877].
- **11/20 wins:** two-sided upper bound 0.7694. Bouthillier's upper-bound "meaningful" rule is already met at 11/20, so at n = 20 it adds almost nothing.
- **Sign test against Bonferroni over 41 rules (threshold 0.00122):** 18/20 passes (p = 0.00020); 17/20 fails (p = 0.00129).
- **41 independent tests** at 0.05 have a FWER of 0.878.

### Gap

- **Missing provenance fields.**
- **No canonical LM9 file.**
- **The one-sided bound is unlabelled.**
- **No preregistered estimand hierarchy.**
- **No device noise floor.**
- **No paired test for blow-ups.**

### Next actions

**CPU now**
- **Add a new-file runner wrapper** (frozen files untouched). It writes into every row: `device`, `precision`, `git_commit`, `tag`, `prereg_md5`, library versions, and for fp16 the minimum loss scale and skipped steps.
- **Resolve the LM9 duplicate.** Copy the complete set into `code/results/lm/` under a new name, or record which file is canonical.
- **Write the `lm7x` analysis file.**
- **Relabel the bounds.** Write "0/20 → < 13.9 % (one-sided 95 %)". Report wins as P̂(win) with its exact CP interval.
- **Flag LM1 FedAvg-n comparisons** as cross-device.
- **Preregistration template** for C0–C6:
  - Estimands: E1 blow-up rate per arm; E2 P(win) by exact sign test; E3 median paired Δ with [x(6), x(15)].
  - Hodges–Lehmann is a secondary estimate, labelled as the pseudo-median.
  - Blow-ups get an exact McNemar test on discordant pairs.
  - A primary family of ≤ 3 claims with Holm, for example "COVER-rtr2-r0-clip beats tuned FedAvg-n on world X". A gate-kept secondary family. Everything else exploratory, with BH.
  - Preregister which "meaningful" rule is used. "CP lower bound > 0.75" needs 19/20.
- **Run a CPU power simulation** that resamples the observed paired differences. It sizes the 10- vs 20-seed choice without guessing.
- **Analyse by device stratum.** Never pair across devices.

**GPU proposal**
- **C4, noise floor:** COVER and FedNova-clip, world X, 3 seeds (218–220) re-executed once on the same T4 class and once on d1/laptop bf16. That is 2 × 3 × 2 = 12 runs, about **1.2 T4-h** at the T4 rate (half run off-T4).
- **What it buys:** it shows whether a −0.15-nat effect sits far above tooling noise.

---

## Prioritised action list for B

### P0: CPU, this week (5–11 Dec)

1. **Dashboard influence fix (D3).** Per-client gain vs untrained becomes the primary view. Share uses the absent-as-0 definition and is labelled "update, not benefit". The 1.25 line is marked as a preregistered threshold. Add the leave-self-out alignment column.
2. **Provenance wrapper, canonical LM9 file, `lm7x` analysis, bound relabels, LM1 cross-device flag (D13).**
3. **One preregistration covering C0–C6** (B specifies; C owns, per `PS_TEAM_PLAN.md`).
   - Seeds 216 upward: 216–217 tuning, 218–237 confirmatory, 238–247 N = 20, 248 TinyLlama timing, 249–254 reserved for a TinyLlama extension.
   - The estimand hierarchy.
   - The FedAvg-n tuning protocol.
   - Disclosure of COVER's own tuning budget.
4. **Instrument the runner (D3/D5/D6/D11; B specifies, C owns the harness):** FedAvg-n arms need `dense_eval` over rounds 1–15; dense_eval, keep_theta, per-round φ (5×5) with residual, per-round LOO on reconstructed models, peak memory, download bytes, per-client time.
5. **Judge exhibits from existing rows (D11):** per-domain table with ppl change, convergence figure with a worst-client panel, paired estimation plots, per-client before/after plot.
6. **Wall-clock model v2 (D6):** sourced 10× compute spread next to the 28× stress case, half-normal jitter sweep, FedBuff K = 2–3, nested-rank upload row.
7. **Cost table (D5):** TTA from existing marks, download bytes, energy method. Hand A the field list for PR #17.
8. **Power simulation** that resamples observed paired differences (D13).
9. **SCALE2 fetch and analysis (D9).** Needs the credential holder; it is not a GPU run.
10. **N = 20 partition and sequential simulation code (D9).**
11. **Lean cores under `lean/Audit/`** (B lists them; C owns Lean). **Status 2026-12-09: built** in `lean/Audit/Dec09.lean`, with `Axioms.lean` entries and `lean/STATUS.md` rows (standard axioms only):
    - Σ s_k = 1 and its decomposition: `share_sum_one`, `share_decomp`, `share_orthogonal`;
    - quadratic-game Shapley vs LOO: `qgame_loo`, `qgame_shapley`, `qgame_shapley_sum`, `qgame_loo_sum`;
    - renormalised LOO: `renorm_loo`, `renorm_loo_flip`;
    - first-order additivity: `first_order_coincide` (exactly quadratic loss: `utilL_eq_qgame`);
    - the FedProx contraction: `prox_contraction`, `prox_cap`, `prox_saturation`;
    - the LoRA forward / activation-backward FLOP decomposition: `gpt2_flops`, `gpt2_flops_vs_measured`;
    - the median-clip envelope: `envelope_pull` (equal-norm case only; see the correction at the clip-envelope bullet in D3 and `AUDIT_DISCREPANCIES.md` §J).

    Not formalised (numeric or measured): the Taylor remainder of a general loss, the near-orthogonality approximation s_k ≈ q_k, the bandwidth Monte Carlo, and every measured number.

### P1: GPU proposals (each needs go-ahead, preregistration, fresh seeds)

| item | direction | design | runs | T4-h (full) | T4-h (lean) |
|---|---|---|---|---|---|
| C0 | D7 | FedAvg-n tuning: 6 configs × 2 worlds (X, QX) × 2 seeds (216–217) | 24 | 2.4 | 2.4 |
| C1 | D7, D11, D3, D13 | 4 arms (COVER-rtr2-r0-clip ± PP2, FedNova-clip, FedAvg-n untuned, FedAvg-n tuned) × 2 worlds (X, QX) × 20 seeds (218–237; lean 218–227), fully instrumented | 160 (80) | 16.0 | 8.0 |
| C2 | D6, D7 | DROP-3 (`NoWeak`) + WAIT-E (`full-same`) × world X × 20 seeds (lean 10); COVER reused from C1 | 40 (20) | 4.0 | 2.0 |
| C3 | D3 | retrained LOO on QX: 3 arms × 5 clients × 5 seeds (218–222); lean = clients 0 and 4 | 75 (30) | 7.5 | 3.0 |
| C4 | D13 | noise floor: 2 arms × 3 seeds × 2 re-executions (same T4 class; bf16 device) | 12 | 1.2 | 1.2 |
| C5 | D9 | GPT-2 N = 20, K = 5: 4 arms × 10 seeds (238–247; lean 5) | 40 (20) | 4.0 | 2.0 |
| C6 | D5, D9 | TinyLlama fp16-autocast timing and stability: 1 COVER run (seed 248) | 1 | 1.0 | 1.0 |
| **Total P1** | | | | **36.1** | **19.6** |

Notes on the table:
- **The rates are fixed.** 0.1 T4-h per GPT-2 run and 1.0 T4-h per TinyLlama run.
- **Some costs are unmeasured and excluded:** extra evaluation at N = 20 (C5), dense eval and text generation (C1), and any half-length TinyLlama run. Time them before booking.
- **The must-do subset before 15 Dec is C0 + C1 lean + C2 lean + C4 = 13.6 T4-h.** It answers the three critiques judges are most likely to raise: untuned baseline, missing deadline-drop baseline, missing curves and samples. It also sets the noise floor.
- **What waits:** C3, C5 and C6 run if quota allows, otherwise after the finals.
- **Proposed timeline for the subset.** Go-ahead and preregistration by 8 Dec. C0 and the three untuned C1 arms on 8–10 Dec. The tuned-FedAvg-n arm and C2 on 10–12 Dec. Analysis 13–14 Dec.
  - The repo history shows Kaggle kernels stalling or being deleted on quota. A later go-ahead leaves no time to analyse.

### P2: after finals, or if quota is left

- TinyLlama extension: 12–18 T4-h.
- TinyLlama learning-rate sweep: 6 T4-h.
- Qwen2.5-0.5B rung: cost unmeasured.
- Exact retrained Shapley: about 3.2 T4-h per seed on GPT-2.
- FedProx, FedAdam, MIFA, trimmed mean: about 2.2 T4-h each.
- FFA-LoRA / FedSVD comparators.

## Open decisions for the team

1. **Kaggle accounts and quota.** 60 T4-h exceeds one account-week, so even the 13.6 T4-h subset needs an owner. Who runs C0–C2, and on which account? Who holds the credentials to fetch SCALE2?
2. **Seed count for C1 and C2: 20 or 10?** 20 matches every earlier campaign and the bounds above. The 10-seed bounds were not computed; the P0 power simulation should decide.
3. **Which "meaningful" rule goes in the preregistration?** "CP lower bound > 0.75" needs 19/20. Bouthillier's upper-bound rule is met at 11/20 and adds little at n = 20.
4. **Headline deployment: plain COVER or COVER + PP2?** In X, PP2 lifts the worst client vs FedNova on 20/20 (−3.3 %) and widens the gap to FedNova slightly (−16.3 % vs −15.5 %), but narrows the gap to FedAvg (−32.3 % vs −37.9 %).
5. **The dashboard's pull flag: delete it, or keep it as a labelled secondary view?** Which convention for per-round Shapley: fixed weights or renormalised?
6. **COVER's own tuning budget.** Disclose it as is, or match it to the baselines' 6-config budget?
7. **Slide framing of D6.** Show the 28× stress case only, or next to the sourced 10× case? Who owns the D4 nested-rank fix for the upload cost?
8. **The canonical `lm9_wd0.jsonl`,** and whether LM1 cross-device FedAvg-n numbers are dropped from the paper.

## References

**Influence and contribution (D3)**
- Wang, Rausch, Zhang, Jia, Song. Federated Shapley value. [arXiv 2009.06192](https://ar5iv.labs.arxiv.org/html/2009.06192) [abs+text]
- Liu et al. GTG-Shapley. [arXiv 2109.02053](https://ar5iv.labs.arxiv.org/html/2109.02053) [abs+text]
- Xue et al. Fed-Influence. [arXiv 2012.10936](https://ar5iv.labs.arxiv.org/html/2012.10936) [abs+text]
- Xu et al. CGSV, NeurIPS 2021. [paper](https://papers.nips.cc/paper_files/paper/2021/file/8682cc30db9c025ecd3fee433f8ab54c-Paper.pdf) [abs+text]
- Sendros et al. Self-inclusion bias. [arXiv 2611.16065](https://arxiv.org/html/2611.16065v1) [abs+text]
- Chen & Li. Contribution estimation benchmark, PVLDB 17. [PDF](https://vldb.org/pvldb/vol17/p2077-li.pdf) [abs+text]
- Geimer, Fiz, State. Contribution stability across aggregators. [arXiv 2405.08044](https://arxiv.org/html/2405.08044v4) [abs+text]
- Wang, Mittal, Song, Jia. In-Run Data Shapley. [arXiv 2406.11011](https://arxiv.org/html/2406.11011v3) [abs+text]

**Cost, devices and straggler policies (D5, D6)**
- Kaplan et al. Scaling laws. [arXiv 2001.08361](https://arxiv.org/abs/2001.08361) [abs+text]
- Hu et al. LoRA. [arXiv 2106.09685](https://arxiv.org/abs/2106.09685) [abs+text]
- Kuang et al. FS-LLM. [arXiv 2309.00363](https://arxiv.org/abs/2309.00363) [abs+text]
- Qin et al. FedKSeed. [arXiv 2312.06353](https://arxiv.org/abs/2312.06353) [abs+text]
- EmbracingFL. [arXiv 2406.15125](https://arxiv.org/abs/2406.15125) [abs+text]
- Qiu et al. Carbon footprint of FL. [arXiv 2102.07627](https://arxiv.org/abs/2102.07627) [search]
- Lai et al. FedScale. [arXiv 2105.11367](https://arxiv.org/abs/2105.11367) [abs+text]
- Lai et al. Oort. [arXiv 2010.06081](https://arxiv.org/abs/2010.06081) [abs+text]
- Abdelmoniem et al. REFL. [arXiv 2111.01108](https://arxiv.org/abs/2111.01108) [abs+text]
- Huba et al. PAPAYA. [arXiv 2111.04877](https://arxiv.org/abs/2111.04877) [abs+text]
- Nguyen et al. FedBuff. [arXiv 2106.06639](https://arxiv.org/abs/2106.06639) [abs+text]
- Bonawitz et al. Towards FL at scale. [arXiv 1902.01046](https://arxiv.org/abs/1902.01046) [abs+text]
- Zhang et al. TimelyFL. [arXiv 2304.06947](https://arxiv.org/abs/2304.06947) [abs+text]
- Flower docs: [ServerConfig](https://flower.ai/docs/framework/ref-api/flwr.server.ServerConfig.html) [search]; [Simulation](https://flower.ai/docs/framework/how-to-run-simulations.html) [search]

**Baselines (D7)**
- Li et al. FedProx. [arXiv 1812.06127](https://arxiv.org/abs/1812.06127) [abs+text]
- Reddi et al. Adaptive federated optimization. [arXiv 2003.00295](https://arxiv.org/abs/2003.00295) [abs+text]
- Wang et al. A field guide to federated optimization. [arXiv 2107.06917](https://arxiv.org/abs/2107.06917) [abs+text]
- Ye et al. OpenFedLLM. [arXiv 2402.06954](https://arxiv.org/abs/2402.06954) [abs+text]
- Ye et al. FedLLM-Bench. [arXiv 2406.04845](https://arxiv.org/abs/2406.04845) [abs+text]
- Gu et al. MIFA. [arXiv 2106.04159](https://arxiv.org/abs/2106.04159) [abs+text]
- Wang & Ji. FedAU. [arXiv 2306.03401](https://arxiv.org/abs/2306.03401) [abs+text]
- Karimireddy, He, Jaggi. Bucketing / robust aggregation. [arXiv 2006.09365](https://arxiv.org/abs/2006.09365) [abs+text]
- Kuo et al. Noisy evaluation in federated HP tuning. [arXiv 2212.08930](https://arxiv.org/abs/2212.08930) [search]
- FedSVD. [arXiv 2505.12805](https://arxiv.org/abs/2505.12805) [search]
- FedRot-LoRA. [arXiv 2602.23638](https://arxiv.org/abs/2602.23638) [abs+text]

**Scale and evaluation (D9, D11)**
- FlowerTune. [arXiv 2506.02961](https://arxiv.org/html/2506.02961v2) [abs+text]
- FedBiOT. [arXiv 2406.17706](https://arxiv.org/html/2406.17706v1) [abs+text]
- Li et al. q-FFL. [arXiv 1905.10497](https://ar5iv.labs.arxiv.org/html/1905.10497) [abs+text]
- Agarwal et al. Deep RL at the edge of the statistical precipice. [arXiv 2108.13264](https://arxiv.org/abs/2108.13264) [abs+text]
- "Error bars", Nature Methods. [link](https://www.nature.com/articles/nmeth.2659) [search]
- ACCLab estimation plots. [link](https://acclab.github.io/robust-statistical-visualization.html) [search]
- Correll & Gleicher. Error bars considered harmful. [PDF](https://vis.mit.edu/classes/6.859/readings/pdfs/Corell-ErrorBarsConsideredHarmful.pdf) [search]
- Hardware and model cards: [NVIDIA forum on bf16](https://forums.developer.nvidia.com/t/how-to-set-dtype-for-nvidia-nim-3-8b/352121) [search]; [TinyLlama card](https://huggingface.co/TinyLlama/TinyLlama-1.1B-intermediate-step-1431k-3T) [search]; [Qwen2.5-0.5B card](https://huggingface.co/Qwen/Qwen2.5-0.5B) [search]

**Rigour and reproducibility (D13)**
- Bouthillier et al. Accounting for variance in ML benchmarks. [arXiv 2103.03098](https://arxiv.org/abs/2103.03098) [abs+text]
- Dror et al. Hitchhiker's guide to significance testing in NLP, ACL 2018. [P18-1128](https://aclanthology.org/P18-1128/) [abs+text]
- Colas, Sigaud, Oudeyer. How many random seeds? [arXiv 1806.08295](https://arxiv.org/abs/1806.08295) [abs+text]
- FDA. Multiple endpoints in clinical trials (2022). [PDF](https://www.fda.gov/media/162416/download) [abs+text]
- PyTorch reproducibility notes. [docs](https://docs.pytorch.org/docs/2.5/notes/randomness.html) [abs+text]
- Zhuang et al. Randomness in NN training: impact of tooling. [arXiv 2106.11872](https://arxiv.org/abs/2106.11872) [abs+text]
- NeurIPS paper checklist. [link](https://neurips.cc/public/guides/PaperChecklist) [abs+text]

**Project sources** (`research/2026-12-05_b_workstream/`)
- `repo_evidence.md`
- `scripts/b1_influence.out`
- `scripts/b2_cost.out`
- `scripts/b3_wallclock.out`
- `scripts/b4_eval.out`
- `scripts/b6_oracle_baselines.out`
- `scripts/b7_rigour_checks.out`
- `results_index.csv`
- `figures/b4_convergence.svg`
