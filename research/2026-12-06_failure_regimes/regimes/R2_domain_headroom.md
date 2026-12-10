# R2 (P2): weak devices hold low-headroom domains (permuted budgets / REV)

**Prediction (PHASE1 §5).** If the weak devices held news- or wiki-like data, the gain vs FedNova-clip would shrink from
−0.165 to between −0.06 and 0.

**Evidence** [existing GPT-2 rows] (`scripts/p1_domain_base.out`, X, median over 20 seeds).

| domain | untrained CE | gain, COVER | gain, FedNova-clip |
|---|---|---|---|
| news (strong) | 3.58 | +0.009 | +0.031 |
| legal (weak) | 2.67 | **+0.844** | +0.332 |
| code (weak) | 3.34 | **+0.696** | +0.351 |

- News barely moves under any arm.
- In X the COVER-vs-FedNova difference can only show on the weak domains, so this is a hypothesis, not a finding.
- Two weak domains cannot separate "headroom" from "being on a weak device".

**CPU probe: none has power.** In the toy the domains are exchangeable, so permuting them is the same as changing the
weak domains' offset scale. The gain then follows that scale by construction. No probe was run (R0).

**REV (data-rich client = weakest device).**
- Under COVER the server weights by roughly 1/steps, and FedNova-uniform ignores data size. A data-rich weak device
  would therefore keep its 1/5 voice and get amplified full-depth reports.
- Naive FedAvg-n would weight it by n but scale its raw delta by its few steps, so the two effects partly cancel.
- Small-net precedent (`02_math/05` item 14): step normalisation made the worst client worse in REV.
- Prediction [untested on GPT-2]: COVER's lead over FedAvg-n shrinks sharply in REV. The comparison with FedNova-clip
  turns on whether the weak device's domain is unique (R1).

**Consequence.** GPU probe drafted in `prereg_drafts/G2_permuted.md`: a permuted world (budgets 2/4/10/20/40 over
news…code, so the weak devices hold news and wiki), plus REV.
