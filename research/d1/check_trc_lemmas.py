"""Numeric check of D1_TRC.md L1-L5 on random inputs (L1-L4 also Lean: Audit.D1Trc; L5 numeric only)."""
import numpy as np
rng = np.random.default_rng(0); bad = {k: 0 for k in ("L1a", "L1b", "L1c", "L2", "L3", "L4a", "L4b", "L4c", "L5")}
N = 200000
for _ in range(N):
    kap = rng.uniform(0, 4); med, ref = rng.exponential(1, 2); B = ref + rng.exponential(1)
    cap = min(kap * med, kap * ref); st = min(med, kap * ref)
    bad["L1a"] += cap > kap * med + 1e-12; bad["L1b"] += cap > kap * ref + 1e-12
    if med <= ref: bad["L1c"] += abs(cap - kap * med) > 1e-12
    n = rng.exponential(1) + 1e-9; bad["L2"] += min(1, cap / n) * n > cap + 1e-12
    a, b = sorted(rng.exponential(1, 2)); k2 = 2.0; r2 = rng.exponential(.5)
    if k2 * r2 < b:
        bad["L3"] += not (b <= k2 * (a + b) / 2 + 1e-12 and min(1, min(k2 * (a + b) / 2, k2 * r2) / b) < 1)
    bad["L4a"] += st > med + 1e-12; bad["L4b"] += st > kap * ref + 1e-12; bad["L4c"] += st > kap * B + 1e-12
    # L5: window of m >= 2 history entries <= B plus one arbitrary med: numpy median <= B
    m = rng.integers(2, 6); H = list(rng.uniform(0, B, m)); bad["L5"] += np.median(H + [rng.exponential(50)]) > B + 1e-12
print("random cases:", N, "violations:", bad)
