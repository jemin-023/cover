# R7: G1 and G2 on GPT-2 (dev probes, 2026-12-07) [GPT-2 dev rows]

> **Revised after the G1 follow-up (same day).** The first version of this note compared SAFE2 with FedNova-clip at
> X's server step (0.3, 0.5) in every new world. In the Xf worlds FedNova-clip does 0.03–0.05 better at (1.0, 0.5), so
> most of the first version's G1 gains were the baseline's step.
> - Withdrawn: "share 0.75 −0.076, share 0.5 −0.047", "the weak-only share alone does not set the sign", "mixing
>   matters", and the G2 reasoning "Xp is a pure world, so X's step applies".
> - The numbers below compare SAFE2 with the better of FedNova-clip's two steps.
>
> **Updated after the baseline-step checks (same night, 9 runs, `bchkdev`).** G2 now has a best-step baseline
> (−0.052, 3/3), and the X anchor is confirmed at its best step on seeds 170–172.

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
- Rows `code/results/lm/g1dev_wL0.jsonl`, `g2dev_wL0.jsonl`, `g1bdev_wL0.jsonl`, `bchkdev_wL0.jsonl`; logs
  `g12dev_laptop.log`, `g1bdev_laptop.log`, `bchkdev_laptop.log` (all exit 0, no failed run). Analysis `scripts/analyze_g12.py`, output `scripts/analyze_g12.out`.
- d* = F(SAFE2) − min over FedNova-clip's steps of F(FedNova-clip), F = F_pi (mean test CE over the 5 clients), per seed,
  plain deployment unless stated.

## G1: weak-only share sweep (pure-data worlds Xf25, Xf50, Xf75)

| weak-only share | FedNova-clip (0.3, 0.5) / (1.0, 0.5), mean | d* per seed 170 / 171 / 172 | mean d* | PP2 mean d* |
|---|---|---|---|---|
| 1.0 (X; LM9 preregistered, 20 seeds, other devices; see note) | 2.996 / 3.007 (laptop, seeds 170–172) | −0.170 / −0.191 / −0.198 | −0.165 (20/20); −0.186 on 170–172 | — |
| **0.75** (Xf25) | 2.869 / 2.828 | −0.028 / −0.032 / −0.045 | **−0.035** | −0.038 (3/3) |
| **0.5** (Xf50) | 2.840 / 2.803 | +0.001 / −0.008 / −0.024 | **−0.011** | −0.013 (3/3) |
| **0.25** (Xf75) | — / 2.787 | +0.014 / +0.005 / −0.013 | **+0.002** | −0.001 (2/3 < 0) |

- **Note on the anchor (checked).** On the laptop, seeds 170–172, FedNova-clip at (0.3, 0.5) beats (1.0, 0.5) on X by
  0.017 / 0.010 / 0.006 (3/3). So X's tuned step is also the best step on these seeds, and the −0.165 is not a step
  effect (frozen rule: "anchor stands"). This is plain deployment. Under PP2, FedNova-clip's better step on X is
  (1.0, 0.5), by 0.007 / 0.018 / 0.007: still within the 0.01 tie bound on 2/3, so the anchor stands there too, but
  narrowly.
  - Device drift: the laptop's (0.3, 0.5) rows sit +0.003 / +0.007 / +0.003 above LM9's on the same seeds, inside the
    frozen 0.01 bound. So the share-1.0 d* on these seeds pairs LM9's SAFE2 with the laptop's best FedNova-clip step:
    −0.186 mean. This pairing crosses devices, so read it as ±0.01.
  - Same seeds, so the jump in FedNova-clip's best step between X ((0.3, 0.5) by 0.01) and Xf25 ((1.0, 0.5) by 0.03–0.05)
    is a world effect, not a seed effect. Moving a quarter of the weak devices' data to the strong clients changes
    which server step suits FedNova-clip.
  - The drop from share 1.0 (−0.19 on these seeds) to 0.75 (−0.035) is therefore steep and real on these seeds (dev).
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
- **P1 ("win only at share ≥ ~0.75") is not contradicted.** The win is clear at 1.0, small at 0.75 and gone by 0.5.
  It is better stated as "the win is large only when weak devices hold all of a domain's data": most of it is lost by
  share 0.75. The
  earlier tension with Q (share 0.47, +0.009) is gone: Xf50 is also about zero.

## G2: weak devices hold news and wiki (world Xp)

| baseline | d per seed 170 / 171 / 172 | mean d |
|---|---|---|
| FedNova-clip, **best of (0.3, 0.5) and (1.0, 0.5)** (here (1.0, 0.5) on every seed) | −0.037 / −0.063 / −0.056 | **−0.052** |
| same, PP2 deployment (secondary) | −0.039 / −0.071 / −0.064 | −0.058 |
| FedNova-clip at X's step (0.3, 0.5) only (first pass; superseded) | −0.060 / −0.081 / −0.086 | −0.076 |
| FedAvg-n (untuned) | −0.121 / −0.131 / −0.121 | −0.124 |

- FedNova-clip at (1.0, 0.5) beats (0.3, 0.5) on Xp by 0.018–0.030 (every seed), as in the Xf worlds. The best-step
  baseline cuts the gain by about a third, but SAFE2 still wins on 3/3 seeds.
- Per domain, change from untrained (plain):
  | arm | dialog | legal | code | news (weak, dev. 3) | wiki (weak, dev. 4) |
  |---|---|---|---|---|---|
  | SAFE2 | −0.44 to −0.45 | −1.00 to −1.02 | −0.92 to −0.98 | −0.02 to −0.03 | −0.22 to −0.26 |
  | FedNova-clip (1.0, 0.5) | −0.47 to −0.48 | −1.00 to −1.03 | −0.92 to −0.98 | **+0.05 to +0.06** | −0.00 to −0.05 |
  | FedNova-clip (0.3, 0.5) | −0.42 to −0.43 | −0.95 to −0.97 | −0.89 to −0.92 | +0.00 to +0.01 | −0.01 to −0.03 |
  | FedAvg-n | −0.53 to −0.55 | −0.94 to −0.96 | −0.70 to −0.80 | +0.09 to +0.11 | +0.08 to +0.09 |
- So SAFE2's win on Xp is wiki (−0.18 to −0.26 vs the best baseline) and keeping news from ending worse than untrained
  (−0.07 to −0.09 vs the best baseline). The best baseline step buys the strong clients a little (dialog +0.02 to
  +0.03 against SAFE2) by leaving the weak domains behind.
- News has little headroom (SAFE2 gains only −0.02 to −0.03 from untrained). The smaller win than in
  X is consistent with the headroom story: one of the two weak domains has almost nothing to gain.
- **Reading (rule frozen in `prereg_drafts/G2_permuted.md` and WORKLOG 2026-12-07 night):** predicted d in [−0.06, 0];
  refuted if d* < −0.10 on 3/3. Best-step d* = −0.052: the mean is inside the band, 1/3 seeds (171, −0.063) is
  slightly below −0.06, and the refutation bar (−0.10) is not approached (0/3): **not refuted**, prediction holds (dev). As said before launch, "not refuted" was the likely outcome once the baseline could only improve; the
  informative number is the size, −0.052, about a third of X's.

## Consequences

- **Scope sentence, replacing the PHASE1 / REPORT version:**

  > COVER helps when weak devices hold most of a domain's data: −0.165 (20/20, preregistered) when only they hold it,
  > and a small −0.035 when they hold three quarters (dev, 3/3 seeds). At half or less the gain is about zero (dev).
  > When the weak devices' domains are easy ones (news, wiki) the win is smaller: −0.052 (dev, 3/3).
  > When every client's data mixes all domains it costs ≈ +0.01; with IID data +0.016 to +0.028.
- **QX carries the same caveat.** LM10 compared SAFE2 with FedNova-clip at X's step (0.3, 0.5) in QX, not tuned there
  (`prereg_lm10.md` line 46). The Xf runs show that changing client sizes alone moves FedNova-clip's best step, so
  QX's −0.162 (20/20) may be partly the baseline's step. X itself used its tuned pick.
- **Rule for every new world:** compare against the best of FedNova-clip's candidate steps, never a step borrowed from
  another world.
  - This is the second time a borrowed baseline step has made a spurious COVER advantage, after the toy dropout run
    (R3).
- These are dev rows on used seeds. A confirmatory run (fresh seeds, frozen first) is needed before anything here is
  called confirmed.
- **Baseline-step checks: done** (9 runs, `bchkdev`, frozen in WORKLOG 2026-12-07 night): G2 −0.052 against the best
  step; X anchor at its best step on 170–172. Still open: QX with a tuned baseline (LM10's −0.162).
