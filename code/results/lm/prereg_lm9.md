# Preregistration LM9 (FROZEN 2026-11-28): a robust server trust region for COVER on GPT-2 small

**STATUS: FROZEN 2026-11-28 (~20:00 IST), before any LM9 run.** Drafted 2026-11-28 ~01:30 IST; the dev table, the arm
decision (by the rule below, fixed before lm9dev was read), the P4 world decision, the md5s and `analyze_lm9.py` were
filled in after the dev kernel `jeminm/iitb-lm9dev` finished and before any of seeds 170–189 was run. The freeze commit
hash is recorded in WORKLOG 2026-11-28 "LM9 frozen". Nothing below may change after that commit.

Framing: the robust trust region is a **COVER** server-side safeguard (COVER+TR). It changes nothing on the client.

## Why (LM8, preregistered, failed P1; WORKLOG 2026-11-27 night)
LM8's `COVER-tr2-clip` (cap |u_t| at 2× the median of the last 5 accepted norms) passed P2/P3 but failed P1 in X (seed
168) and H (seed 159). Both failures are in the warm-up:
1. H 159: round 0 has no reference, and an oversized round-0 step (|u| 2.25; H round-0 norms are 0.6–1.4 on the other
   19 seeds) is accepted and seeds the history. Capped rounds then store the cap 2ρ, so the reference ratchets
   2.2 → 4.5 → 6.7 → 9.0 while the proposals are 13.3 and 14.8 (rounds 1–2, two weak reporters of three / of four).
2. X 168: the reference was clean (ρ = 0.68), but a 6.5× proposal (round 4, two weak reporters of four) was accepted at
   2ρ = 1.36. The mean test loss at round 10 was 3.301 against an untrained 3.277 (D1 by 0.024).

## Safeguard (`code/lm/dc_arms.py`, tokens `-rtr<c>` and `-r0`; spec `03_design/algorithm_spec.md` §3b)
With u = η_s‖β b_{t−1} + Δ_t‖ (as LM8):
- ρ_t = median of the last 5 **stored** entries; at t = 0 (`-r0`) ρ_0 = η_s·lr·τ_eff·sqrt(Σ_l min_k ‖ŷ_{k,l}‖²)
  (per-layer minimum clipped report norm);
- inside (u ≤ cρ_t): accept u and store u; outside: accept a = max((cρ_t)²/u, ρ_t) and store ρ_t; c = 2;
- b_t = (a/u)·n_t, θ_{t+1} = θ_t + η_s b_t.
Lean (`lean/Audit/RobustTR.lean`, standard axioms only, full `lake build Audit` OK): `acc_le_cap`, `acc_le_u`,
`acc_inside`, `acc_ge_min` (no stall), `acc_antitone` (redescending), `stored_le_bound` / `ref_le_bound` (no ratchet; the
median enters as the hypothesis "ρ_t ≤ B whenever all earlier stored entries are ≤ B"), `r0_le_reporter` (round-0 reference
≤ any full reporter's norm). These are algebraic facts about the rule; whether it removes GPT-2 blow-ups is what LM9 tests.
Existing arms are bitwise unchanged (`code/lm/check_lm8.py`, extended: COVER-clip, FedNova-clip,
EBDFC-k0.4-dq-tz-cap2-shat-clip, COVER-tr2-clip, COVER-wu5-clip vs the LM8 dc_arms f4c54ddb; COVER-rtr1000[-r0]-clip ≡
COVER-clip).

## Dev numbers (used seeds, exploratory, NOT evidence for the claims below)
Kaggle `jeminm/iitb-lm9dev`, T4 fp16, T = 40, tag `lm9dev`: seeds H 159, X 168, X 148 (bad), X 130, X 140 (normal); arms
COVER-rtr2-r0-clip, COVER-rtr2-clip, COVER-tr2-clip, COVER-clip, FedNova-clip, FedAvg-n.
| seed | rtr2-r0 | rtr2 | tr2 | COVER-clip | FedNova-clip | FedAvg-n | ρ_0 / u_0 |
|---|---|---|---|---|---|---|---|
| H 159 | 2.7665 | 2.7699 | 2.9606 **D1** | 6.5093 **D1** | 2.7444 | 2.7526 | 0.513 / 2.247 (cap binds) |
| X 168 | 2.8082 | 2.8082 | 2.8097 **D1** | 3.0337 **D1** | 2.9442 | 3.2404 | 0.398 / 0.513 |
| X 148 | 2.8236 | 2.8236 | 2.9741 **D1** | 5.9431 **D1** | 2.9768 | 3.2551 | 0.405 / 0.705 |
| X 130 | 2.8280 | 2.8280 | 2.8403 | 2.8511 | 2.9738 | 3.2515 | 0.397 / 0.732 |
| X 140 | 2.7883 | 2.7883 | 2.8119 | 2.8277 | 2.9506 | 3.2528 **D1** | 0.414 / 0.721 |

F = `xent`, plain rows (`code/results/lm/lm9dev_wk00.jsonl`, `lm9dev_wk10.jsonl`); D1 as defined below (an eval mark
above the untrained round-0 loss). The LM8 values on H 159 reproduce exactly (tr2 2.961, COVER-clip 6.509, FedNova
2.744). `check_lm8.jsonl` (GPU, in the same kernel; `code/results/lm/lm9dev/`): all 11 checks ok (existing arms bitwise
equal to the LM8 dc_arms; `-rtr1000[-r0]` ≡ COVER-clip). Observations: rtr2 and rtr2-r0 are identical on the four X seeds
(u_0 < 2ρ_0, so the round-0 reference never binds) and differ only on H 159, where the round-0 cap takes u_0 = 2.25 down
to ρ_0 = 0.51. Neither robust arm has a D1; their largest eval-mark loss stays ≥ 0.32 nats below the untrained loss on
every seed. FedAvg-n is ~0.44 nats worse than rtr2-r0 in X (4/4) and one of its runs is D1 (X 140); on H 159 it is 0.014
better than rtr2-r0 (FedNova 0.022 better), the known small COVER cost in H.

**Arm decision (rule applied as written):** `COVER-rtr2-r0-clip` has no D1 on the five seeds, and F(rtr2-r0) −
F(tr2) = −0.0123 on X 130 and −0.0236 on X 140 (both ≤ +0.01). **SAFE2 = `COVER-rtr2-r0-clip`.**
Decision rule for the arm (fixed before reading lm9dev): take `COVER-rtr2-r0-clip` if it has no D1 on the five seeds and
is within +0.01 of COVER-tr2-clip on X 130 and X 140; else `COVER-rtr2-clip` under the same test; if neither, LM9 is not
launched and the dev result is logged as negative.

## Code (frozen at the prereg commit)
`code/lm/fedlora_dc.py` (md5 58f75c3274d1f036b9f8a2ad42fd00bc) on the frozen `code/lm/fedlora.py`
(md5 e5e4be071253ae2d732dcbc2b375e8f0); `code/lm/dc_arms.py` (md5 047ac69c5048b6fe4c697c5f7d18bc07, the version the dev
kernel ran). Kernels: `code/lm/kaggle_lm9/` (X then H, jeminm), `code/lm/kaggle_lm9ql/` (L then Q, pandeyysurabhi).
Kaggle dataset `jeminm/iitb-lm-code` holds these versions; the kernels assert the md5s.
T = 40, lr0 0.2, decay 20, sketch "all". Each run writes a plain row and a +PP2 row from one trajectory.

## Design
- **Arms:** SAFE2 = `COVER-rtr2-r0-clip` (picked above); COVER-tr2-clip (LM8 arm); FedNova-clip (smarter
  baseline); **FedAvg-n** (naive n-weighted FedAvg of raw deltas, weak devices top-only, crashed reports dropped; the PS
  stretch-goal comparator, "compare a smarter aggregation strategy against naive averaging").
  COVER-clip is not run (LM7/LM8 have 40 seeds of it); its role is taken by COVER-tr2-clip.
- **Server steps (no retuning):** COVER arms (1.0, 0.5) in every world (`--hp_arm COVER-clip`; in Q and L, which have no lm2t pick, the same (1.0, 0.5) via `--stage tune --hps 1.0,0.5`, as LM7). FedNova-clip at its LM2
  pick: (0.3, 0.5) in X, (1.0, 0.5) in H and S1 (`--tune_tag lm2t`); (1.0, 0.5) in Q and L (pilot, as LM7).
  FedAvg-n (1.0, 0.0): plain averaging, no server momentum (as the DC pilot and LM1e; `--stage tune --hps 1.0,0.0`).
- **Worlds and seeds (fresh; 170+ never used for GPT-2; HANDOFF registry):**
  - primary: X, H, L, seeds 170–189 (n = 20 each);
  - secondary: Q, S1, seeds 170–189 (n = 20 each).
  (Draft had Q primary and L secondary with n = 10; changed before any LM9 run, see "P4 world decision" below.)
- **Machines (each world on one machine type; an arm set is never split across machine types):**
  - Kaggle account jeminm, 2×T4 fp16: X then H (160 runs).
  - Kaggle account pandeyysurabhi (`kaggle-surabhi`), 2×T4 fp16: L then Q (160 runs; the primary world first).
  - d1 RTX A400, bf16: S1 (80 runs).
- **Compute estimate:** LM8 measured ~7 min per run per T4 (120 runs in ~7 h on 2×T4) and ~9 min per run on d1.
  lm9dev measured 383–418 s per run per T4. X+H: 160 runs ≈ 9 h (one kernel, under the 12 h limit); L+Q: 160 runs ≈ 9 h;
  S1: 80 runs ≈ 12 h on d1. Total ≈ 18 Kaggle wall-hours over two accounts plus 12 d1-hours; finishes within ~1 day of
  launch, well before 4 Dec, with room for one rerun of a failed kernel. If a kernel hits the 12 h limit, the missing
  runs are completed by a second kernel on the same machine type with the same seeds and arms (no new seeds).
- **Files:** tag `lm9`, `code/results/lm/lm9_w*.jsonl`. Analysis `code/lm/analyze_lm9.py` (committed with this file; same
  flag code as analyze_lm8.py), output `lm9_analysis.txt`.

## Metric and flags (as LM8)
F = `xent` (π-weighted mean test cross-entropy, mean of the last 4 eval marks), plain rows.
- **D1, blow-up:** the run is non-finite, or at some evaluated round (10, 20, 25, 30, 35, 40) the mean test loss exceeds
  the run's untrained round-0 loss.
- **D2, degraded:** F > (median F of the same arm and world over the seeds) + 0.08.
- A non-finite run counts as F = 10.0.

## Primary rules (all must pass for "adopted")
- **P1-X, P1-H (stability):** SAFE2 has 0 D1 and 0 D2 runs among the 20 seeds in each of X and H.
- **P2-X (keeps COVER's gain over FedNova):** d = F(SAFE2) − F(FedNova-clip), same seed: mean d ≤ −0.10 and one-sided
  exact Wilcoxon p < .05.
- **P3-X, P3-H (no cost vs the LM8 arm where it was fine):** on the seeds where COVER-tr2-clip has neither D1 nor D2,
  mean[F(SAFE2) − F(COVER-tr2-clip)] ≤ +0.01.
- **P4-X, P4-L (beats naive averaging):** d = F(SAFE2) − F(FedAvg-n), same seed: mean d < 0 and one-sided exact Wilcoxon
  p < .05, in each of X and L.
- Every arm complete on all 20 seeds of X, H and L, or the rules of that world FAIL.

**Risk noted at drafting time (from used-seed data, to be weighed before freezing):** in the DC pilot (Q, seeds 100–102)
FedAvg-n and COVER-clip tied (2.765 vs 2.765); in X (LM1e, 10 seeds, older harness) FedAvg-n was 3.291 vs COVER ~2.82,
and in L (pilot) 3.334 vs 2.847. P4-Q may fail even if SAFE2 works. Options before freezing: keep P4-Q as primary and
report a failure honestly, or move Q to secondary and use L (departure) as the second P4 world.

**P4 world decision (made 2026-11-28 before any LM9 run): L is primary for P4; Q moves to secondary (still 20 seeds,
still run, P4-style test reported whatever it shows).** Reasons: (1) the adoption verdict is about the stability
safeguard; tying it to a P4 world where the only prior evidence is an exact tie (Q, 3 seeds) would make "adopted" hinge on
a coin flip unrelated to the safeguard. In Q the clients' data are half mixed (ρ = 0.5) and the π-weighted loss barely
separates weightings (LM7 Q effects ~0.01). (2) L (client 4 leaves at 37.5 % of training) is the PS dropout claim (H5),
a heterogeneity COVER is designed for. Disclosed bias: L was chosen knowing the used-seed pilot favoured COVER there
(3.334 vs 2.847); the test itself is on fresh seeds 170–189. Q's influence question ("quietly dominate") is measured by
the separate influence metric (TODOS 5b), not by F. The lm9dev rows (X only) did not inform this choice beyond
confirming the X gap (FedAvg-n ~0.44 worse, 4/4).

## Secondary (reported, no claim on failure)
- H, S1, Q: SAFE2 − FedAvg-n; SAFE2 − FedNova-clip; D1/D2 of every arm.
- L, Q, S1: P1/P3-style flags.
- SAFE2 − COVER-tr2-clip over all seeds; PP2 rows; how often the trust region binds and ρ_0/u_0 at round 0.

## Verdict wording
All primary rules pass → "The robust trust region removes COVER's early blow-ups on GPT-2, keeps its gain over FedNova,
and beats naive FedAvg in the cross-domain and dropout worlds (preregistered, 20 fresh seeds per world, X/H/L, T4 fp16)".
Q (and S1) results are reported alongside, whatever they show. SAFE2 then becomes the COVER server
default (spec §3b). Any failed rule is reported as a failure, with no re-analysis using other margins.

## Execution note 2026-11-30 (no change to rules, arms, seeds or code)
`jeminm/iitb-lm9` was cancelled after 2 h (X seeds 170-173 and 180-183 complete, 4 arms each). `pandeyysurabhi/iitb-lm9ql` died
at start (news_train.npy missing in that dataset version; 0 rows). Per the rule "rerun missing runs on the same machine type,
no new seeds": `jeminm/iitb-lm9r` (X 174-179, 184-189, then H 170-189; files lm9_wr*) and `jeminm/iitb-lm9lq` (L then Q, seeds
170-189; files lm9_wm*), both T4 fp16, same md5s. S1 finished on d1 (80 runs, complete).
Update 2026-11-30 ~22:10: jeminm had only ~4 GPU-h of weekly quota left, so `iitb-lm9r` / `iitb-lm9lq` were deleted while still
queued (never ran). The completion runs instead on d1 (RTX A400, bf16, as the S1 leg): `code/lm/run_lm9_rest_d1.sh`, tmux `lm9rest`,
order X 174-179/184-189, H, L, Q; rows in lm9_wd0.jsonl. All four arms of a seed run on the same GPU; X therefore mixes T4-fp16
seeds (170-173, 180-183) and A400-bf16 seeds (the rest), which the paired-by-seed tests allow. Reported as a deviation.
