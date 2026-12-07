# R7: G1 and G2 on GPT-2 (dev probes, 2026-12-07) [GPT-2 dev rows]

> **Revised after the G1 follow-up (same day).** The first version of this note compared SAFE2 with FedNova-clip at
> X's server step (0.3, 0.5) in every new world. In the Xf worlds FedNova-clip does 0.03–0.05 better at (1.0, 0.5), so
> most of the first version's G1 gains were the baseline's step.
> - Withdrawn: "share 0.75 −0.076, share 0.5 −0.047", "the weak-only share alone does not set the sign", "mixing
>   matters", and the G2 reasoning "Xp is a pure world, so X's step applies".
> - The numbers below compare SAFE2 with the better of FedNova-clip's two steps.

**Setup.**
- Runner `code/lm/fedlora_regimes.py`. Acceptance check ALL OK (`code/results/lm/check_regimes.jsonl`): Xf0 equals X
  bitwise at both the data and the run level.
- Frozen configs in WORKLOG (2026-12-06 night: G1 + G2; 2026-12-07 later: follow-up g1b). T = 40, seeds X 170–172
  (used by LM9: dev, exploratory).
- Steps:
  - SAFE2 (1.0, 0.5);
  - FedNova-clip at (0.3, 0.5) (X's lm2t pick) and, in the follow-up, (1.0, 0.5) (its H pick) on Xf25, Xf50, Xf75;
  - FedAvg-n (1.0, 0.0), untuned.
- Device: laptop RTX 4050, bf16. All arms run on this device. LM9 rows (other devices) appear as reference only.
- Rows `code/results/lm/g1dev_wL0.jsonl`, `g2dev_wL0.jsonl`, `g1bdev_wL0.jsonl`; logs `g12dev_laptop.log`,
  `g1bdev_laptop.log`. Analysis `scripts/analyze_g12.py`, output `scripts/analyze_g12.out`.
- d* = F(SAFE2) − min over FedNova-clip's steps of F(FedNova-clip), F = F_pi (mean test CE over the 5 clients), per seed,
  plain deployment unless stated.

## G1: weak-only share sweep (pure-data worlds Xf25, Xf50, Xf75)

| weak-only share | FedNova-clip (0.3, 0.5) / (1.0, 0.5), mean | d* per seed 170 / 171 / 172 | mean d* | PP2 mean d* |
|---|---|---|---|---|
| 1.0 (X; LM9 preregistered, 20 seeds, other devices; reference, see note) | (0.3, 0.5) only | — | −0.165 (20/20) | — |
| **0.75** (Xf25) | 2.869 / 2.828 | −0.028 / −0.032 / −0.045 | **−0.035** | −0.038 (3/3) |
| **0.5** (Xf50) | 2.840 / 2.803 | +0.001 / −0.008 / −0.024 | **−0.011** | −0.013 (3/3) |
| **0.25** (Xf75) | — / 2.787 | +0.014 / +0.005 / −0.013 | **+0.002** | −0.001 (2/3 < 0) |

- **Note on the anchor.** The share-1.0 point is not like-for-like with the others. It is preregistered, ran on other
  devices, and used a baseline tuned on X with seeds 100–101, where (0.3, 0.5) beat (1.0, 0.5) by 0.008. In Xf25
  (share 0.75) (1.0, 0.5) already beats (0.3, 0.5) by 0.034–0.052. That jump is unexplained and may be a seed effect,
  so whether X's −0.165 also shrinks with a best-step baseline on these seeds is unchecked.
- Where the gain is (share 0.75, plain, mean per domain): legal −0.09, code −0.11. Wiki costs +0.03, and news and dialog
  are within ±0.01. At share 0.5: legal −0.035, code −0.054, wiki +0.03.
- In Xf75 the X-step baseline (0.3, 0.5) was not run. The arm that won at shares 0.75 and 0.5 was used.

**Reading (frozen rules).**
- Share 0.75:
  - The follow-up rule ("the win holds if d* < 0 on 3/3") passes.
  - G1's original rule ("d < −0.05 on 3/3") fails: 0/3.
  - So the sign survives a best-step baseline, but the size (−0.035) is below the bar we set. **Mixed**, leaning to a
    small win.
- Share 0.5: d* < 0 on 2/3, mean −0.011. **Mixed**, about zero.
- Share 0.25: d < 0 on 1/3, mean +0.002. **Mixed**, about zero. Under the frozen rule this does not decide between
  share and mixing. With 3 seeds, Xf75's +0.002 and H/Q's +0.01 cannot be told apart.
- **P1 ("win only at share ≥ ~0.75") is not contradicted.** The win is clear at 1.0, small at 0.75 and gone by 0.5. The
  earlier tension with Q (share 0.47, +0.009) is gone: Xf50 is also about zero.

## G2: weak devices hold news and wiki (world Xp)

| baseline | d per seed 170 / 171 / 172 | mean d |
|---|---|---|
| FedNova-clip **at X's step (0.3, 0.5) only; best step not checked** | −0.060 / −0.081 / −0.086 | −0.076 |
| FedAvg-n (untuned) | −0.121 / −0.131 / −0.121 | −0.124 |

- **The −0.076 is not established.** The first version argued that Xp, a pure world, needs only X's step; Xf25, also
  a pure world, disproves that. A better baseline can only shrink d. So "smaller than in X" survives, but the size does
  not. Three runs (FedNova-clip at (1.0, 0.5) on Xp) would settle it.
- Per domain under SAFE2:
  - News (weak device 3) gains only −0.02 to −0.03 from untrained under every arm: the low-headroom domain.
  - Wiki (device 4, base CE 4.16) gains about −0.24 under SAFE2 against about −0.02 under FedNova-clip at X's step.
- Naive FedAvg-n leaves news and wiki worse than untrained (+0.08 to +0.11), the same failure as in X. Against it,
  SAFE2 gains on news, wiki, code and legal, and costs the data-rich dialog client +0.08 to +0.10.
- **Reading (rule frozen in `prereg_drafts/G2_permuted.md`):** predicted d in [−0.06, 0]; refuted if d < −0.10 on
  3/3. Against the X-step baseline: −0.06 to −0.09, not refuted. Against a best-step baseline: pending.

## Consequences

- **Scope sentence, replacing the PHASE1 / REPORT version:**

  > COVER helps when weak devices hold most of a domain's data: −0.165 (20/20, preregistered) when only they hold it,
  > and a small −0.035 when they hold three quarters (dev, 3/3 seeds). At half or less the gain is about zero (dev).
  > When every client's data mixes all domains it costs ≈ +0.01; with IID data +0.016 to +0.028.

  Leave G2 out of the sentence until its baseline check is run.
- **QX carries the same caveat.** LM10 compared SAFE2 with FedNova-clip at X's step (0.3, 0.5) in QX, not tuned there
  (`prereg_lm10.md` line 46). The Xf runs show that changing client sizes alone moves FedNova-clip's best step, so
  QX's −0.162 (20/20) may be partly the baseline's step. X itself used its tuned pick.
- **Rule for every new world:** compare against the best of FedNova-clip's candidate steps, never a step borrowed from
  another world.
  - This is the second time a borrowed baseline step has made a spurious COVER advantage, after the toy dropout run
    (R3).
- These are dev rows on used seeds. A confirmatory run (fresh seeds, frozen first) is needed before anything here is
  called confirmed.
- **Proposed checks (laptop GPU, dev, about 50 min; not run):**
  - FedNova-clip at (1.0, 0.5) on Xp (3 runs);
  - FedNova-clip at both steps on X, seeds 170–172 (6 runs): is the −0.165 anchor at its best step on these seeds?
