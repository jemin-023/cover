# G2 draft: weak devices hold low-headroom domains

- **World "Xp" (permuted).** Budgets, availability and crash rates are reassigned so that the weak devices (budgets 4
  and 2) hold **news** and **wiki**, and the strong devices hold dialog, legal and code.
  - Data sizes follow the device, as in X: 2000/800/600/400/200 by device rank.
  - Test sets: client k = its own domain.
- **Arms:** SAFE2, FedNova-clip, FedAvg-n (untuned; label it so).
  - Server steps pinned to X's picks: SAFE2 (1.0, 0.5), FedNova-clip (0.3, 0.5), FedAvg-n (1.0, 0.0). Not retuned.
  - Devices (budget, availability, crash rate, step rule) stay with the client index; only the domains move.
- **Design:** dev seeds X 170–172. 3 × 3 = 9 runs = 0.9 T4-h.
- **Reading.** Prediction: d(SAFE2 − FedNova-clip) is in [−0.06, 0]. It is refuted if d < −0.10 on 3/3 seeds, i.e. the
  win does not depend on which domains the weak devices hold.
- **Optional REV** (data-rich client = weakest device: sizes 200/400/600/800/2000 against budgets 40/20/10/4/2):
  +9 runs, +0.9 T4-h.
