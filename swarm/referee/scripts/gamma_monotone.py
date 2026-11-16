"""Is gamma(sigma) = <E P_C(mu+sigma xi), mu>/|mu|^2 monotone in sigma (fixed cap C, Gaussian xi)? (E.R4 Lemma R4.6 reading)"""
import numpy as np
rng = np.random.default_rng(1020)
for D, C, mu_n in [(1, 1.0, 1.0), (1, 0.5, 1.0), (2, 1.2, 1.0), (10, 1.5, 1.0), (100, 3.0, 1.0), (1, 2.0, 1.0)]:
    mu = np.zeros(D); mu[0] = mu_n
    out = []
    for s in [0.01, 0.1, 0.3, 0.6, 1.0, 2.0, 5.0]:
        y = mu + s * rng.normal(size=(200000, D))
        n = np.linalg.norm(y, axis=1)
        p = y * np.minimum(1, C / n)[:, None]
        out.append((s, p[:, 0].mean() / mu_n))
    g = [x[1] for x in out]
    print(f"D={D} C={C}: " + " ".join(f"s={s}:{v:.3f}" for s, v in out), " monotone" if all(np.diff(g) <= 2e-3) else " NOT monotone")
