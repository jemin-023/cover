# Failure-regime research, Phase 1: verification, merged weakness list, predictions (2026-12-06)

Follows `research/OPUS_GAP_RESEARCH_PROMPT.md`. Branch `research/failure-regimes-2026-12-06` (from
`research/b-workstream-2026-12-05`). CPU only: numpy/scipy on Windows, no torch, no Lean, no memguard (Linux-only).
No GPU run, no fetch, no fresh seed. Scripts and kept outputs are in `scripts/`. Rerun any of them with
`py -3 -I scripts/<name>.py .` from the repo root (`p1_rho_fit.py` and `p1_weak_share.py` take no argument).

Scope tags: **[existing GPT-2 rows]** = recomputed from LM9/LM10 rows; **[untested on GPT-2]** = prediction only.

---

## 1. What changed since the earlier audits (3 Dec gap audit P0, 5 Dec workstream B P0)

| Item | Status 6 Dec | Evidence |
|---|---|---|
| README / midway headline rewrite (pooled X mean, D1 table, "~0 at 120" for IID) | **open** | `README.md:39` still leads with −0.145 (19/20, LM3); midway line 28 still says "(H, IID) … ~0 at 120" (LM6 has no S1) |
| LM7 Q/L extension analysis (`lm7x_wL0.jsonl`) | **open** | no `lm7x` analysis file in `code/results/lm/` |
| R4 wording ("removes FedAvg's dominance, at a cost to the data-rich client") | **open** | `SUBMISSION.md:90` still gives a per-block objective weight 0.30 as the R4 evidence |
| [proved] tags on hand proofs | **open** | `02_math/07` 2 tags, `02_math/08` 7 tags |
| Novelty statement + FedRA / FLAME / LoRA-GA citations | **partly** | FedRA is in `01_research/` notes and `references.bib`; no deck exists to carry the statement |
| Dashboard pull definition | **open** | `origin/dashboard/v1:code/fl/dashboard/static/store.js:72-91` averages over reported rounds only, the definition that flags COVER's weak clients in 100 % of runs |
| M4: SAFE2 (rtr2-r0) in Flower | **open** | no `rtr`/trust-region code in `origin/main:code/fl/cover_fl/` |
| Own-shard mounts in Compose | **open** | `origin/main:code/fl/docker/Dockerfile.cpu:30` copies every `code/lm/data/*.npy` into the image |
| LM9 fetched and read | **done** (D1, 4 Dec) | `research/d1/lm9_res/lm9_analysis.txt` |
| LM9 missing FedAvg-n L seed; canonical LM9 file | **open** | L FedAvg-n n = 19; two different `lm9_wd0.jsonl` files |
| SCALE2 fetch + `analyze_scale2.py` | **open** | no `scale2*` rows in `code/results/lm/` |
| Tuned FedAvg-n; deadline-drop baselines | **open** | no rows |
| Provenance fields in rows | **open** | rows have no device / precision / commit field |
| Convergence figure | **partly** | `research/2026-12-05_b_workstream/figures/b4_convergence.svg`, 7 points per curve |
| Flower PR state (#15, #17), issue #4 | **not re-checked** | `gh` is not installed on this machine; last known state is `PS_COVERAGE_REVIEW.md` (4 Dec) |

## 2. Snapshot numbers re-checked against the rows [existing GPT-2 rows]

`scripts/p1_verify_lm9.out` recomputes every LM9 number in the prompt's snapshot from the 638 rows (0 duplicate keys).
All of them match `research/d1/lm9_res/lm9_analysis.txt`. Additions and corrections:

- **P1-L (secondary) also fails**, for the same reason as P4-L: world L is incomplete (one FedAvg-n seed). SAFE2 itself
  has D1 0 and D2 0 in L.
- **The X gain is entirely in the two weak clients.** Per-client SAFE2 − FedNova-clip, median over 20 seeds:
  news +0.020 (wins 1/20), wiki −0.014 (15/20), dialog +0.003 (5/20), legal −0.514 (20/20), code −0.342 (20/20).
  So the strong news client is slightly *worse* under COVER on 19/20 seeds (3 Dec audit #3, now confirmed on LM9).
- **Cost when devices are alike, exact LM9 numbers** (mean, wins out of 20):

  | world | vs FedNova-clip | vs FedAvg-n | with PP2: vs FedNova-clip+PP2 | with PP2: vs FedAvg-n+PP2 |
  |---|---|---|---|---|
  | H | +0.012 (1) | +0.007 (5) | +0.002 (3) | **−0.005 (17)** |
  | S1 | +0.016 (1) | **+0.028 (0)** | +0.007 (1) | +0.016 (0) |

  These PP2 pairs are **post hoc and exploratory** (many pairs computed after the fact; LM9's prereg makes PP2
  secondary only). Read that way, PP2 roughly halves the alike-world cost. In S1, untuned FedAvg-n is the best arm:
  more steps on strong clients help when data are IID.
- **Worst client.** In L, wiki is +0.025 vs FedNova-clip with 0/20 wins, and +0.036 with PP2 (1/20).

## 3. New Phase-1 findings

**F1 (main finding). The win needs a domain whose training data sits mostly on weak devices**

> Update 2026-12-07: G1 on GPT-2 (`regimes/R7_G1_G2_gpt2_dev.md`), against the better of FedNova-clip's two steps,
> supports F1. In pure-data worlds: share 0.75 −0.035 (3/3 dev seeds), 0.5 −0.011 (2/3), 0.25 +0.002.
> - QX's −0.162 used X's baseline step, untuned in QX.
> - A first G1 analysis at X's step only (−0.076 / −0.047) is withdrawn.
> The text below is the 6 Dec record.
[existing GPT-2 rows] (`scripts/p1_weak_share.out`). `make_world` draws the mixture part of each client's data from
all five domains. So in H and Q the strong full-depth clients already hold much of the legal and code data.

| world | share of legal+code data held only by weak devices | COVER − FedNova-clip (mean F_π) |
|---|---|---|
| X (ρ = 1) | 1.00 | **−0.165** (20/20) |
| QX (ρ = 1, data-rich client 0) | 1.00 | **−0.162** (20/20) |
| Q (ρ = .5, data-rich client 0) | 0.47 | +0.009 (1/20) |
| H (ρ = .5) | 0.38 (legal .43, code .32) | +0.012 (1/20) |
| S1 (IID) | 0.15 | +0.016 (1/20) |

- The win needs a domain whose data lives mostly on weak devices. Below about half, COVER pays its step cost and
  gains nothing.
- This is the coverage-floor theory's own quantity: the data a block can learn only from uncovered clients.
- Read this way, H/Q/S1 are a **correct sign prediction of the theory**, not only a loss (supports W10's
  theory-to-experiment link).
- **Confound:** H and Q also change the test sets to 50 % own domain + 50 % mixture. That dilutes any weak-domain gain
  in F_π. A clean test varies the weak-only share while keeping X's test sets (P1 below).
- The world grid has no point between 0.47 and 1.0, so where the crossover sits is unknown.
- *Footnote:* an earlier version of this note fitted g = c − aρ^p over X/H/S1 (`scripts/p1_rho_fit.out`, ρ* ≈ 0.65).
  ρ changes the training split and the test split together, so that fit is withdrawn as a mechanism. It is kept only
  as a record.

**F2 (hypothesis, not a result). The size of the win may depend on the headroom of the weak devices' domains**
[existing GPT-2 rows] (`scripts/p1_domain_base.out`, world X, median over 20 seeds). In X, COVER and FedNova-clip can
differ only on the weak-device domains, since the other clients train at full depth in both arms. So "the gain is at
the weak devices" holds by construction. What the table adds is that the gain does not follow the untrained CE.

| domain (device) | untrained CE | gain, COVER | gain, FedNova-clip | gain, FedAvg-n |
|---|---|---|---|---|
| news (strongest, 2000 blocks) | 3.579 | +0.009 | +0.031 | +0.055 |
| wiki | 4.171 | +0.411 | +0.401 | +0.322 |
| dialog | 2.787 | +0.470 | +0.471 | +0.335 |
| legal (weak) | **2.667** (easiest) | **+0.844** | +0.332 | −0.361 |
| code (weak) | 3.338 | **+0.696** | +0.351 | −0.297 |

- Legal has the *lowest* untrained CE, yet the largest gain. News barely moves under any arm, even with 40 local steps
  and the most data.
- With only two weak domains this is a hypothesis: the size of the win could depend on how much the weak devices'
  domains still have to learn at full depth. If weak devices held low-headroom data (like news here), the win could be
  small. P2 below tests it.

## 4. Merged weakness list (3 Dec audit + 28 Nov panel + 5 Dec B + D1/D4 + this pass)

Type A = evidence weakness, B = method weakness. Sev H/M/L as in the 3 Dec audit.

| id | weakness | type | sev | status |
|---|---|---|---|---|
| W1 | The win needs a domain whose data lives mostly on weak devices: 100 % weak-only share wins (X, QX), 15–47 % does not (S1, H, Q); nothing tested in between (F1) | B | H | open, new |
| W2 | Win size may depend on which domains the weak devices hold (F2, hypothesis); world design rank-aligns data, steps, availability, crashes; no REV/permuted world on GPT-2 | A+B | H | open |
| W3 | Naive FedAvg-n never tuned; most of the gap to it is aggregation (FedNova closes ~2/3) | A | H | open |
| W4 | Alike-world cost +0.012…+0.028 at T = 40; S1 never run at T = 120; midway says "~0 at 120" for IID | A+B | M | open; PP2 halves it (§2) |
| W5 | Strong clients slightly worse under COVER (news 1/20 wins in X); data-rich client gains ~0 (QX G_0 ≈ 0.001); weights ∝ 1/steps (A_k = w_k·τ_eff/i_k) | B | H | open |
| W6 | Worst client (wiki) not lifted: L +0.025, 0/20 | B | M | open |
| W7 | Residual instability: P1-X fails (seed 175, late transient); clip vacuous with ≤ 2 reporters; strong-client absence never tested (client 0 availability = 1.0) | B | H | open |
| W8 | LM9 incomplete (1 FedAvg-n L seed); Q leg never ran; two `lm9_wd0.jsonl` | A | M | open |
| W9 | Influence metric: share ≈ squared-norm share; dashboard flags COVER's weak clients; no loss-based influence; G_0 ill-conditioned | A | H | open |
| W10 | Theory–experiment gap: floor Thm 7.1 Lean pending; separability test has no power; T1 premises fail on GPT-2; [proved] tags remain | A | H | open |
| W11 | Novelty: depth-as-dominance is FedRA prior art; no FedRA-style random-layer baseline | A | H | open |
| W12 | Weak-device cost: upload ×6 per report, activation memory ×1.9; round time not neutral for short rounds; 28× spread unsourced | B | M | open; D4 r4 and COVER-B are candidate fixes |
| W13 | Scale: N = 5 only, full participation; TinyLlama 2 dev seeds; SCALE2 unfetched; TinyLlama lr unswept | A | M | open |
| W14 | Rigour: no provenance fields; fp16 vs bf16 differ on the same seed; ~41 rules without global multiplicity control; one-sided bounds unlabelled; README headline is the best of three COVER-clip campaigns (pooled pre-SAFE2 mean −0.015, 11/60 blow-ups). SAFE2 addresses the blow-ups on 20 seeds (LM9 X −0.165, 20/20, 0 D1); what remains is the best-of-campaigns framing and the P1-X degraded run | A | M | partly addressed by LM9 |
| W15 | Hyperparameters: COVER server step an edge pick (2 seeds); lr0 from a FedNova-only pilot; COVER's own tuning budget undisclosed | A | M | open |
| W16 | Security: no attack test against SAFE2; weak devices now reach all 12 blocks; DQ attack work was for DQ arms only | B | M | open |
| W17 | Privacy: shards baked into every image; no leakage measurement on LoRA-B; median clip needs per-client norms, unclear with SecAgg | A+B | M | open |
| W18 | Demo: SAFE2 not in Flower (M4); dropout-rejoin PR CI red; weak demo devices round to 0 steps in ~30 % of rounds; no stage script | A | H | open (not research) |
| W19 | Unanalysed data: `lm7x` (Q PP2 claim does not replicate per the 3 Dec audit) | A | M | open |
| W20 | Local optimiser: SGD only; deployments use AdamW; earlier work says Adam erases update magnitudes | B | M | untested |

## 5. Top 5 regime predictions (written before any test)

Every prediction below is **[untested on GPT-2]**. Probes come in Phase 2.

| # | Regime | Prediction (COVER vs best baseline) | Mechanism | Confidence | Cheapest decisive test |
|---|---|---|---|---|---|
| P1 | **Weak-device domains partly held by strong clients** (weak-only share between 0.5 and 1; also Dirichlet / N = 20 splits, where a domain is spread over many clients) | A win only when the weak-only share is high (best guess ≥ 0.75); tie or loss below | Floor theory: a block loses only the data that uncovered clients alone hold. Once strong full-depth clients hold most of a domain, coverage adds little, and COVER's fewer weak steps still cost | medium | GPT-2 world X with a fraction f ∈ {0.25, 0.5} of the legal/code train blocks moved to strong clients, **X's test sets kept**, SAFE2 vs FedNova-clip, 3 used seeds: about 1.2 T4-h. CPU first: M0 with the same split |
| P2 | **Weak devices hold low-headroom domains** (permute budgets: news/wiki on the weak devices) | Gain vs FedNova-clip shrinks from −0.165 to between −0.06 and 0; the alike-world cost can appear | F2 hypothesis: the gain tracks the full-depth headroom of the weak devices' domains; news has almost none | medium | GPT-2 permuted world, 3 arms, 3 used seeds: about 0.9 T4-h. CPU first: the M0 / small-net REV world |
| P3 | **Strong clients drop out** (clients 0–2 absent for a burst; demo "kill a strong node") | SAFE2 gets degraded runs well above 0/20, and more than FedNova-clip | Rounds with only weak reporters: the 2×median clip is vacuous at ≤ 2 reporters; weak 1–2-step reports have the largest per-step norms and are amplified by 1/i_k; the trust region caps the norm, not the direction | medium-high (direction), low (rate) | Toy first (`research/d1/toy_trc.py` already reproduces the blow-up pattern) with forced strong-absence bursts; then the Flower demo profile on CPU |
| P4 | **One malicious weak client** (scaled or sign-flipped report at the clip bound) | Hurts COVER more than FedNova-clip; bounded by the clip and trust region, not neutralised | Full depth gives the weak client all 12 blocks (6× the parameters) at uniform weight; the clip envelope lets it pull up to ~2.3–2.5× an equal share | medium-high (direction), low (size) | M0 strategic harness (`swarm/strategic/`) with a SAFE2 server: CPU, about an hour |
| P5 | **Local AdamW instead of SGD** | COVER's X gain shrinks by at least half; fewer blow-ups | Adam's first steps are sign-like, so 1–2-step weak reports carry little magnitude information; FedNova normalisation by steps then mis-scales them | low | Small net with local AdamW (`code/smallnet.py`): CPU. GPT-2 only if the small net shows a clear effect |

Predicted to be harmless, so it is not in the top five: the **sourced 10× compute spread**. With 10× the weak devices
do more full-depth steps, while top-only weak devices still never touch the lower blocks. The prediction is that the
win holds and blow-up risk falls; the 28× spread threatens the time claim, not the accuracy claim.

## 6. What Phase 2 would do, and what it needs from you

- **CPU, no approval needed:** P2 and P4 on M0 / small net; P3 on the toy; P1's shape on M0; P5 on the small net;
  the `lm7x` analysis (W19); a resampling power check for 3-seed GPU probes. Every result is tagged [M0 only],
  [small net only] or [toy only], and no GPT-2 claim is made from them.
- **GPU, needs your go-ahead:** P1 and P2 probes, about 2.1 T4-h together on used seeds (dev, not confirmatory).
  They change what judges hear about where COVER works.
- **Seeds:** none claimed. The 216+ block is double-booked by D1 (216–235) and workstream B (216–254). For this work
  I propose GPT-2 **500–549** and toy **2000–2999**, pending your decision.
