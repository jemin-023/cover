# R7: G1 and G2 on GPT-2 (dev probes, 2026-12-07) [GPT-2 dev rows]

**Setup.**
- Runner `code/lm/fedlora_regimes.py`. Acceptance check ALL OK (`code/results/lm/check_regimes.jsonl`): Xf0 equals X
  bitwise at both the data and the run level.
- Frozen config in WORKLOG (2026-12-06, night). T = 40, seeds X 170–172 (used by LM9: dev, exploratory).
- Server steps pinned to X's picks: SAFE2 (1.0, 0.5), FedNova-clip (0.3, 0.5), FedAvg-n (1.0, 0.0).
- Device: laptop RTX 4050, bf16. All arms run on this device. LM9 rows (other devices) appear as reference only.
- Rows `code/results/lm/g1dev_wL0.jsonl`, `g2dev_wL0.jsonl`; log `g12dev_laptop.log`.
- Analysis `scripts/analyze_g12.py`, output `scripts/analyze_g12.out`.
- d = F(SAFE2) − F(baseline), F = F_pi (mean test CE over the 5 clients), plain deployment unless stated.

## G1: weak-only share sweep (worlds Xf25, Xf50)

| weak-only share | d per seed 170 / 171 / 172 | mean d | d < −0.05 | d < 0 | PP2 mean d |
|---|---|---|---|---|---|
| 1.0 (X, LM9 preregistered, 20 seeds, other devices; reference) | (seeds 170–172: −0.166 / −0.184 / −0.195) | −0.165 | — | 20/20 | — |
| **0.75** (Xf25) | −0.062 / −0.070 / −0.097 | **−0.076** | 3/3 | 3/3 | −0.087 (3/3) |
| **0.5** (Xf50) | −0.035 / −0.047 / −0.060 | **−0.047** | 1/3 | 3/3 | −0.059 (3/3) |

- The gain sits in the two weak domains: legal −0.16 to −0.20 and code −0.13 to −0.22 at share 0.75; legal about −0.10
  and code −0.07 to −0.15 at share 0.5. News still costs +0.01 to +0.02 on two of three seeds.
- **Reading (rules frozen in `prereg_drafts/G1_weak_share.md`):**
  - Share 0.75: "win at share ≥ ~0.75" holds (d < −0.05 on 3/3).
  - Share 0.5: mixed under the strict rule (d < −0.05 on 1/3), but d < 0 on 3/3. "Win only at ≥ 0.75" is not refuted
    by the rule. "COVER needs a nearly weak-only domain" (d ≥ 0 on 3/3) is **not supported**.
- Within worlds where every client's data is pure, the gain shrinks with the share (−0.165 → −0.076 → −0.047 for
  shares 1.0 → 0.75 → 0.5) and is still negative at 0.5. Below 0.5 it has not been measured in pure worlds.
- **Baseline-step caveat (checked on lm2t, CPU).** FedNova-clip is pinned at X's step (0.3, 0.5). In X the other steps
  are within 0.008. In H, FedNova-clip at (0.3, 0.5) is 0.033–0.036 worse than at its own H pick (1.0, 0.5) (seeds 100,
  101). Xf50 lies between X and H, so up to about 0.035 of the share-0.5 gain (−0.047) may come from the baseline's
  step, and the share-0.75 gain (−0.076) somewhat less. The share-0.5 win is therefore **not established**. Rerunning
  FedNova-clip at (1.0, 0.5) on Xf25 and Xf50 settles it (6 runs, not yet run).

**Tension with F1 (PHASE1).** World Q has weak-only share 0.47 for legal and code and costs +0.009 (LM9, 20 seeds),
while Xf50 at share 0.5 gains −0.047 (3/3). The weak-only share alone does not predict the sign.
- What differs: in H and Q (rho = 0.5) every client's training data *and* test set mix all five domains, so the weak
  devices' full-depth steps train on half-foreign data and their domain is spread thinly. In Xf the weak devices keep
  pure domain data.
- Device and seeds also differ (LM9 rows vs this laptop), so this is a contrast between worlds, not a paired one.
- Q against Xf50 could also be a sharp sign change near share 0.5. Mixing and share have not been separated. A pure
  world at share 0.25 (Xf75, data check passed, not run) separates them: d < 0 there points to mixing, d ≥ 0 to share.
- **Working hypothesis [GPT-2 dev rows, not tested directly]:** COVER gains when the weak devices hold a
  *concentrated* domain that the strong devices hold little of. The gain scales with how much of that domain only
  they hold, and mixing the weak devices' own data erodes it. A rho sweep at fixed share would test this.

## G2: weak devices hold news and wiki (world Xp)

| baseline | d per seed 170 / 171 / 172 | mean d |
|---|---|---|
| FedNova-clip | −0.060 / −0.081 / −0.086 | **−0.076** |
| FedAvg-n (untuned) | −0.121 / −0.131 / −0.121 | −0.124 |

- Xp is a pure world (rho = 1), so X's FedNova-clip step is the relevant pick; the H caveat of G1 does not apply.
- Per domain under SAFE2: news (weak device 3) gains only −0.02 to −0.03 from untrained, under every arm: the
  low-headroom domain. Wiki (device 4, base CE 4.16) gains about −0.24 under SAFE2 against about −0.02 under
  FedNova-clip. The G2 win is wiki.
- Naive FedAvg-n leaves news and wiki worse than untrained (+0.08 to +0.11), the same failure as in X. Against it,
  SAFE2 gains on news, wiki, code and legal, and costs the data-rich dialog client +0.08 to +0.10.
- **Reading (rule frozen in `prereg_drafts/G2_permuted.md`):** predicted d in [−0.06, 0]; refuted if d < −0.10 on
  3/3. Observed −0.06 to −0.09: **not refuted, but outside the predicted band**. The win does depend on which domains
  the weak devices hold (−0.08 here vs −0.165 in X), but the prediction underestimated it: one of the two weak domains
  (wiki) still has a lot of headroom.

## Consequences

- **Scope sentence, replacing the PHASE1 / REPORT version:** "COVER helps when some domain's data is concentrated on
  weak devices: −0.165 (20/20) when only they hold it, and about −0.08 when they hold three quarters of it (dev,
  3 seeds; at least −0.04 if the baseline's step is off by its full H gap). The gain is smaller when that domain has little left to learn. When every client's data mixes all domains
  (H, Q) it costs ≈ +0.01; with IID data +0.016 to +0.028." Share 0.5 stays out of the sentence until the baseline-step
  check is run.
- These are dev rows on used seeds. A confirmatory run (fresh seeds, frozen first) would be needed before any of this
  is called confirmed. The best candidates are share 0.5 (does d < 0 hold on 10 seeds?) and a rho sweep at share 0.5.
- Not retuned: FedNova-clip at X's step in every new world. Its X spread over server steps is 0.008 nats (lm2t), small
  next to the X-like gaps but not in H (0.035, see the caveat above).
