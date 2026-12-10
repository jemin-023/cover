# G4 draft: one malicious weak client vs SAFE2

- **Toy result (R4):** a sign-flipping or targeted weak client gets 6.3× the raw pull under SAFE2 compared
  with FedNova-clip. Scaling is caught by the clip. FedAvg-n is immune (5 % weight).
- **World:** X. Client 4 (code) is the attacker.
  - `flip`: reports −y.
  - `target`: reports 3× its honest norm along a fixed random unit direction, over the blocks it trains.
- **Arms:** SAFE2 and FedNova-clip × {none, flip, target}. Dev seeds 170–172. 2 × 3 × 3 = 18 runs = 1.8 T4-h.
- **Reading:**
  - the honest clients' mean CE (clients 0–3), paired against the same arm with no attack;
  - pull along the target direction in parameter space.
  - The toy predicts SAFE2 loses more than FedNova-clip under flip and target.
- **Scope note:** this tests the threat model, not the PS. The PS asks about honest data-rich dominance, not Byzantine
  clients.
