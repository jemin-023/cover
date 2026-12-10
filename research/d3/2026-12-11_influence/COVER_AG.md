# COVER+AG: anti-consensus guard (D3 influence control, 2026-12-11)

Part of COVER (server rule added after the clip, before the trust region). Lean: `lean/Audit/D3Guard.lean`.
Status: AG1-AG7 are **[proved]**: `lean/Audit/D3Guard.lean`, 15 theorems, full build 2026-12-11 (log `lean/axioms_2026-12-11_d3.log`, rows in `lean/STATUS.md`); no hypothesis beyond the doc except w >= 0 (AG3 sum form, AG6) and k in S (AG7).

## 1. Problem
COVER weights every reporter equally (FedNova-pi, pi uniform) on every block. The 2 x median clip caps a report's
norm, not its direction, so one weak client can push against everyone else (R4 toy: sign flip 20/100 explosive under
SAFE2, 0 under FedNova-clip). The inner-product-manipulation attack (IPM, Xie et al. 1903.03936: send -eps x honest mean)
is the extreme case; median and Krum do not stop it.

## 2. Rule
Round t, reporters S, renormalised weights w_k > 0 (sum 1), clipped per-step reports y_k (all layers concatenated),
aggregate D = sum_k w_k y_k. Leave-self-out sum r_k = D - w_k y_k = sum_{j != k} w_j y_j.

    guard(y, r) = y - (<y, r> / ||r||^2) r   if <y, r> < 0,     else y.
    D' = sum_k w_k guard(y_k, r_k)            (then trust region and heavy ball as in SAFE2).

Every guard uses the unguarded r_k (one pass, order-free). No parameter. With one reporter r_k = 0 and guard = identity.

## 3. Claims (all deterministic, any real inner-product space)
- **AG1 one-sided influence:** <guard(y, r), r> >= 0; when the guard fires it is exactly 0. So client k's
  contribution w_k guard(y_k, r_k) never points against the other clients' (unguarded) consensus r_k.
- **AG2 no amplification:** ||guard(y, r)|| <= ||y||; so the clip cap still bounds every contribution: ||w_k guard(y_k, r_k)|| <= w_k kappa med.
- **AG3 zero cost when cooperative:** <y, r> >= 0 implies guard(y, r) = y. If all clipped reports have pairwise
  nonnegative inner products, then <y_k, r_k> = sum_{j != k} w_j <y_k, y_j> >= 0 for every k and D' = D (COVER+AG is
  bitwise SAFE2 in such rounds).
- **AG4 IPM neutralised:** guard(-eps r, r) = 0 for eps > 0 (any r).
- **AG5 scale invariance:** guard(y, c r) = guard(y, r) for c > 0, so r_k and the leave-self-out mean r_k/(1 - w_k) give the same rule.
- **AG6 consensus floor:** for w >= 0, <w guard(y, r) + (1 - w) r, r> >= (1 - w) ||r||^2: whatever one client sends,
  the round's step keeps at least the (1 - w) share of progress along the others' consensus.
- **AG7 SecAgg form:** with D revealed by secure aggregation, client k computes locally
  <y_k, r_k> = <y_k, D> - w_k ||y_k||^2 and ||r_k||^2 = ||D||^2 - 2 w_k <y_k, D> + w_k^2 ||y_k||^2,
  hence alpha_k = min(0, <y_k, r_k>)/||r_k||^2, and
  D' = (1 - sum_k w_k alpha_k) D + sum_k w_k^2 alpha_k y_k.
  The server needs only the public scalar sum sum_k w_k alpha_k and one second masked vector sum of w_k^2 alpha_k y_k,
  and only in rounds where some alpha_k != 0 (alpha_k is revealed as 0 / nonzero by whether the second pass runs; the
  server can instead always run it to hide that). No per-client vector is revealed.

## 4. Scope (not claimed)
- An attacker pushing along a direction orthogonal to r_k is not touched (bounded only by AG2 + clip + trust region).
- Honest clients whose clipped report conflicts with the others' (non-IID gradient conflict) lose that component:
  this is the cost, measured on the small net.
- Multi-round dynamics and the effect on loss are empirical (small net).
- AG6 assumes the other reports are unchanged; under the rule they are guarded too (each by AG1).
