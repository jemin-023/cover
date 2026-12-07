# Where COVER fails, and what to do about it (Phases 1–2, 2026-12-06; G1/G2 GPT-2 dev probes 2026-12-07)

Follows `research/OPUS_GAP_RESEARCH_PROMPT.md`. Phase 1 (verification, the merged list of 20 weaknesses, predictions)
is in `PHASE1.md`. Phase 2 was CPU only, plus the approved GPT-2 dev probes G1 + G2 (`regimes/R7`):
- GPU: 21 GPT-2 runs on the laptop RTX 4050 (bf16), used seeds 170–172, no fresh GPT-2 seed, no fetch;
- toy seeds 2000–2399 (the proposed toy block);
- no Lean toolchain or memguard on this machine.

Scope tags: [existing GPT-2 rows], [GPT-2 dev rows] (3 used seeds, laptop bf16), [toy only], [untested on GPT-2].

## Executive summary

1. **COVER wins only when weak devices hold most of a domain's data** [existing GPT-2 rows + GPT-2 dev rows].
   - Weak-only share 1.0: X −0.165 vs FedNova-clip, 20/20. QX −0.162, 20/20, but that baseline used X's step,
     untuned in QX (R7).
   - G1, pure-data worlds, against the better of FedNova-clip's two steps (R7):
     - share 0.75: −0.035 (3/3 dev seeds, below the −0.05 bar we set);
     - share 0.5: −0.011 (2/3);
     - share 0.25: +0.002 (1/3).
   - Mixed worlds H, Q (share 0.38–0.47): +0.01, a loss.
   - "Weak devices meaningfully contribute" holds when they hold data that strong devices mostly lack.
   - G2 (weak devices on easier domains, news and wiki): −0.052 against the better of FedNova-clip's two steps (dev,
     3/3), about a third of X's gain. The win is wiki, plus keeping news from ending worse than untrained.
   - The X anchor holds at its best step: on seeds 170–172 X's tuned step (0.3, 0.5) beats (1.0, 0.5) on 3/3, and
     the anchor's d* there is −0.186 (cross-device, drift ≤ 0.007).
   - A first G1 analysis compared SAFE2 with FedNova-clip at X's step in every world, and reported −0.076 at share 0.75
     and −0.047 at 0.5. That analysis is withdrawn.
2. **Under COVER the strong client does slightly worse:** news +0.020 vs FedNova-clip, 1/20 wins (LM9 X). The X gain is
   entirely in the two weak domains [existing GPT-2 rows].
3. **Strong-client dropout: SAFE2 ties FedNova-clip on short outages, and has a heavier tail on long weak-only
   stretches** [toy only]. Server steps as deployed on GPT-2.
   - 3-round loss of clients 0–2: explosive 1/100 vs 0/100.
   - 8 rounds: q90 +71 % vs +21 %.
   - COVER-clip without the trust region explodes on 90/100 with full budgets, but only 2/100 with the demo budgets
     (8/4/2/1/1).
   - The demo still runs COVER-clip: dry-run a strong-node kill on the demo profile before the finals, or land M4
     first.
4. **Equal voice cuts both ways** [toy only]. A malicious weak client that sign-flips or pushes a direction gets
   6.3× the raw pull under SAFE2 compared with FedNova-clip, and causes 20/100 explosive runs (FedNova-clip 0/100). The clip
   catches pure scaling. Naive FedAvg-n is immune (the weak client has 5 % of the weight). COVER's threat model must be
   stated: honest-but-weak devices.
5. **Local AdamW cuts the gain by about 30 %** [toy only, grid-edge caveat]. COVER is specified with local SGD; say so.
6. **The README's PP2-in-Q claim does not replicate** [existing GPT-2 rows]. "−0.0098, 10/10" becomes +0.0073, 5/10 on
   seeds 140–149, and HL −0.006, 15/20 pooled. COVER-clip in L: 5/20 blow-ups (that arm is superseded by SAFE2).
7. **Two predictions were partly wrong, two held (dev), and two first analyses were withdrawn**, and the report says so:
   - P1 (win only at share ≥ ~0.75) holds on the best-step baseline (R7);
   - P2 (gain in [−0.06, 0] on easier domains) holds: −0.052 against the best-step baseline (R7, dev);
   - under strong dropout SAFE2 is not worse on median or on short outages, only in the tail of long weak-only
     stretches;
   - Adam shrinks the gain by about 30 %, not by half.
   - Twice a baseline run at a borrowed server step made SAFE2 look better than it is. The toy dropout run's "most
     stable arm" claim (R3) and the first G1 analysis (R7) are both withdrawn.
   - New rule: in every new world, compare against the best of the baseline's candidate steps.
8. **The toy could not answer the data-split questions** (it shows a gain in H, where GPT-2 shows a cost), so P1 and P2
   went to GPT-2: G1 + G2 dev probes, a 12-run baseline follow-up and 9 baseline-step checks, 42 runs on the laptop
   GPU (R7). They are dev
   rows on used seeds: enough for the deck's scope sentence, not a confirmed claim.
9. **Most 3 Dec audit doc fixes are still open:**
   - the README headline;
   - the midway "~0 at 120" claim for IID;
   - the [proved] tags;
   - the dashboard pull flag;
   - shards baked into the Docker images.

   These are cheap and visible to judges.

## Failure-regime map

| regime | COVER (SAFE2) vs best baseline | evidence | confidence |
|---|---|---|---|
| weak devices hold unique domains (X, QX, L) | **wins** (−0.16 to −0.18, 20/20) | GPT-2, preregistered | high |
| weak-domain data mostly on strong devices (H, Q) | **loses** slightly (+0.009…+0.012) | GPT-2 | high |
| IID (S1) | **loses** (+0.016 vs FedNova, +0.028 vs FedAvg-n); PP2 halves it | GPT-2 (PP2 post hoc) | high |
| weak-only share 0.75 (pure data) | small win (−0.035, 3/3, best-step baseline) | GPT-2 dev (G1) | medium |
| weak-only share 0.5 (pure data) | ≈ 0 (−0.011, 2/3), mixed | GPT-2 dev (G1) | medium |
| weak-only share 0.25 (pure data) | ≈ 0 (+0.002, 1/3), mixed | GPT-2 dev (G1) | medium |
| weak devices hold easier domains (news, wiki) | smaller win: −0.052 (3/3, best-step baseline); −0.124 vs FedAvg-n | GPT-2 dev (G2) | medium |
| data-rich client = weakest device (REV) | predicted lead over FedAvg-n shrinks sharply | small-net precedent | low |
| strong-client dropout burst | ties FedNova-clip on short outages; heavier tail on long weak-only stretches | toy | medium |
| one malicious weak client | **more exposed** than FedNova-clip / FedAvg-n (direction attacks) | toy | medium |
| local AdamW | gain ~30 % smaller | toy | low |
| 10× (sourced) instead of 28× compute spread | predicted win holds; time claim improves | reasoning only | medium |
| N ≥ 20, partial participation, Dirichlet splits | predicted to behave like H (cost) unless a domain stays weak-held | follows from W1 | medium |
| long horizon, S1 at T = 120 | unknown (H's cost fades by T = 120; S1 never run) | LM6 H only | — |
| bandwidth-bound short rounds | slower rounds (×6 upload per weak report) | B report D6 model | medium |
| memory-bound weak devices | full depth may not fit; COVER-B schedule is the fix | D4 measured on d1 | medium |

## Ranked register

`register.csv` has 20 rows. The top 10:

| # | item | type | fix | when |
|---|---|---|---|---|
| 1 | W1 win needs weak devices to hold most of a domain | B | deck scope statement (R7) | before finals |
| 2 | demo arm (COVER-clip) is the most fragile arm under a strong-node kill | A+B | dry-run on the demo profile; M4 if it lands | before finals |
| 3 | naive FedAvg-n untuned | A | B's C0 tuning + tuned arm | before finals |
| 4 | malicious weak client leverage | B | state threat model; G4 after finals | deck now |
| 5 | strong / data-rich client slightly worse | B | reword R4 claim | before finals |
| 6 | dashboard pull flag | A | absent = 0 definition + gain-vs-untrained view | before finals |
| 7 | PP2-in-Q claim does not replicate | A | README 50–51 → pooled numbers | before finals |
| 8 | alike-world cost | B | disclose; deploy with PP2 | before finals |
| 9 | worst client not lifted | B | disclose; worst-client panel | before finals |
| 10 | borrowed baseline steps in new worlds (QX) | A | best-step baseline (Xp, X done); QX recheck | before finals |

## Fix plan

**Before the finals, CPU only** (hours, no approval needed beyond normal review):
1. Deck and README scope sentence: "COVER helps when weak devices hold most of a domain's data: −0.165 (20/20,
   preregistered) when only they hold it, and a small −0.035 when they hold three quarters (dev, 3/3 seeds). At half or
   less the gain is about zero (dev). When the weak devices' domains are easy ones (news, wiki) the win is smaller:
   −0.052 (dev, 3/3). When every client's data mixes all domains it costs ≈ +0.01; with IID data +0.016 to +0.028."
2. README 50–51: the pooled lm7x numbers (R6). The midway report and SUBMISSION: the same rewrites as the 3 Dec audit P0.
3. Reword R4 (dominance): "removes naive FedAvg's dominance (weak domains no longer end worse than untrained), at a small
   cost to the strong client (+0.02 on news) and with no gain for the data-rich client."
4. Threat-model line: honest-but-weak devices. Direction attacks are bounded by the clip and trust region, not
   neutralised.
5. Demo: dry-run a strong-node kill on the demo profile before the finals. If it wobbles and M4 has not landed, kill
   a weak node on stage instead.
6. Dashboard: change the pull definition and add the gain-vs-untrained panel (B report D3).

**Before the finals, GPU:**
- G1 + G2, the 12-run follow-up and the 9 baseline-step checks (Xp, X): **done** (R7).
- Still open: QX with a tuned baseline (FedNova-clip at (1.0, 0.5) in QX) for LM10's −0.162; needs your go-ahead.
- B's C0 tuning (2.4 T4-h) if quota allows.

**After the finals:**
- G3 and G4;
- N = 20 with partial participation;
- S1 at T = 120;
- GPT-2 AdamW;
- D4's nested-rank upload fix;
- a centred-clip defence;
- the Lean cores in `lean_wishlist.md`.

## Open decisions for the team

1. QX tuned-baseline recheck (FedNova-clip at (1.0, 0.5) in QX, a few dev runs on the laptop GPU): run it before the
   finals, or disclose that QX's −0.162 used X's step?
2. Seeds: settle the 216+ double-booking (D1 vs B). The proposed blocks for this work are GPT-2 500–549 and toy 2000–2999
   (2000–2399 used here, dev).
3. Live demo: kill a weak node only, or wait for M4?
4. Headline deployment: plain SAFE2 or SAFE2+PP2? PP2 halves the alike-world cost (post hoc).

## Files

`PHASE1.md` · `regimes/R0`–`R7` · `register.csv` · `prereg_drafts/` (G1–G4, not frozen) · `lean_wishlist.md` ·
`judge_QA.md` · `scripts/` (every script with its `.out`; rerun with `py -3 -I scripts/<name>.py`, and pass the repo
root to the p1_* and p2_lm7x scripts).
