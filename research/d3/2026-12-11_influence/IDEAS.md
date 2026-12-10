# D3 influence control and auditability: candidate ideas (2026-12-11)

Problem (repo evidence): COVER gives every reporter an equal voice (FedNova-pi, pi uniform) on every block, with a
2 x median per-layer norm clip and the rtr2-r0 trust region. That is what stops a data-rich client from dominating
(LM11 QX rho_0 0.298 vs tuned FedAvg-n 2.868). The same equal voice lets one malicious weak client pull harder than under
FedNova-clip: R4 toy (`research/2026-12-06_failure_regimes/regimes/R4_malicious_weak_client.md`) sign flip 20/100
explosive under SAFE2 vs 0; targeted push raw pull 1.92 vs 0.30. The clip bounds norm, not direction. B's panel
measures displacement share, not effect (B report D3). Literature (`KNOWLEDGE.md`): direction defences need a root dataset
(FLTrust) or repeated directions (FoolsGold); IPM (-eps x honest mean) breaks median/Krum; no SecAgg-compatible
direction test that reveals more than pass/fail.

Scoring: p = probability it passes a preregistered small-net test with no-attack cost <= +0.01; effect e on a 0-3 scale
(3 = removes a documented COVER weakness and gives a citable guarantee). Rank by p x e.

| # | Idea | Mechanism | Expected gain | Cost / risk | p | e | p x e |
|---|---|---|---|---|---|---|---|
| 1 | **Anti-consensus guard (COVER+AG)** | After the clip, for each reporter k take the leave-self-out mean m_-k of the other clipped reports; if <y_k, m_-k> < 0, project that component out: y_k <- y_k - (<y_k,m_-k>/\|m_-k\|^2) m_-k. | No single client can push against the others' consensus (its contribution has <w_k y_k', m_-k> >= 0); IPM is zeroed exactly; sign flips lose their anti-consensus part. Identity when reports are pairwise cooperative (zero cost there). Parameter-free. SecAgg form: 1 extra scalar per client + a second masked sum only in rounds where it fires. | Honest non-IID clients with conflicting gradients lose that component (cost); does nothing against an orthogonal fixed-direction push; with 2 reporters m_-k is a single client. | 0.45 | 2.5 | **1.13** |
| 2 | Leave-one-out influence cap (COVER+LOO, D1 #2) | Scale y_k so that \|w_k y_k\| <= rho \|sum_{j!=k} w_j y_j\|. | Bounds every client's relative share, non-vacuous at 2 reporters. | D1 scored 0.60: shrinks the weak client's legitimate far-domain report, COVER's main win. rho to tune. | 0.30 | 2 | 0.60 |
| 3 | Renormalised-LOO deviation cap | Influence with renormalised weights is w_k\|y_k - m_-k\|; cap it at c x median over clients. | Bounds direction and norm together. | Honest heterogeneous deviations are of the same size as an attacker's (factor ~1.5): weak separation. | 0.20 | 1.5 | 0.30 |
| 4 | Public influence certificate (auditability) | Publish per round the bound eta lr tau_eff w_k C_t/(1-beta) on any one client's total displacement (C_t = clip cap; trust region is a 1-Lipschitz radial map). | A Lean-checkable, SecAgg-compatible "maximum pull" number per device for the dashboard. | Holds with the other reports fixed (first order); no training effect, so no small-net gain to test. | 0.8 | 0.8 | 0.64 |
| 5 | Cumulative pull budget | Track sum_t <w_k y_k, unit(Delta_t)>; down-weight a client past pi_k x path length. | Targets persistent fixed-direction pushes. | Honest weak domains also push persistently (that is COVER's gain); threshold arbitrary. | 0.20 | 2 | 0.40 |
| 6 | FLTrust-style ReLU(cos) weights vs leave-self-out mean | w_k <- w_k max(0, cos(y_k, m_-k)). | Strong against flips. | Non-IID orthogonal domains get cos ~ 0 -> weight ~ 0: kills the weak-domain gain. | 0.10 | 2 | 0.20 |
| 7 | Centred clipping around the momentum buffer (D1 #6) | clip(y_k - buf, tau). | Temporal reference. | D1 found the history clip (TRC) adds nothing; tau to tune. | 0.20 | 1.5 | 0.30 |
| 8 | Client-side acceptance test (D1 #4) | Next reporters send loss at the new point; roll back if it rises > z sigma. | Loss-based. | Rollback protocol, on-device extra pass; detects rounds, not clients. | 0.30 | 2 | 0.60 |
| 9 | Self-reported alignment audit scalar | Each client reports c_k = <y_k, Delta_{t-1}> (computable locally, one scalar through SecAgg-free channel) for the panel. | Loss-free alignment audit, SecAgg-compatible. | A liar can misreport; audit only. | 0.6 | 0.6 | 0.36 |
| 10 | NNM before averaging (Allouah 2023) | Average each report with its n-f nearest neighbours. | (f,kappa)-robustness theory. | Pulls heterogeneous honest reports together: weak-domain signal lost; n = 5. | 0.15 | 1.5 | 0.23 |

**Pick: #1 COVER+AG** (1.13). It is the one idea that removes a documented COVER weakness (direction attacks by an
equal-voice weak client) at zero cost in cooperative rounds, needs no parameter and no root dataset (unlike FLTrust),
and has an exact deterministic core for Lean (one-sided influence bound, identity when cooperative, IPM neutralised,
SecAgg identities). Claimed scope: anti-consensus (flip / IPM) attacks. Targeted orthogonal pushes stay bounded only by
the clip and trust region (stated, measured descriptively).

**Runner-up: #4 public influence certificate** (0.64; deterministic, Lean-friendly, gives the dashboard a provable
per-device maximum pull) ahead of #2 / #8 (0.60), which D1 already ranked and set aside.
