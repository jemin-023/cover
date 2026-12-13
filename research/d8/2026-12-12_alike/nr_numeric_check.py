"""nr_numeric_check.py - the probabilistic parts of COVER_NR.md that Lean does not carry (output kept in nr_numeric_check.txt).
(a) unbiasedness of the cross-fitted heterogeneity statistic: E[tauHat] = sum_k ||mu_k - mu_bar||^2 (independent half-means,
    zero-mean noise), while the plug-in sum_k ||h_k - h_bar||^2 is biased upward by the noise; (b) the decision error of the
    gate R > kappa as a function of the true ratio and the noise level (Monte Carlo), and the NR4 margin bound's coverage.
Synthetic Gaussian vectors, K = 5 clients, D = 4000 coordinates, nb = 16 minibatches (8 + 8 halves)."""
import numpy as np

rg = np.random.default_rng(6999)
K, D, nb = 5, 4000, 16
mu_bar = rg.normal(size=D)
dirs = rg.normal(size=(K, D))
dirs -= dirs.mean(0)
dirs /= np.sqrt((dirs ** 2).sum(1).mean())          # sum_k ||d_k||^2 / K = 1


def stat(true_ratio, sigma, reps=400):
    """true_ratio = (1/K) sum_k ||mu_k - mu_bar||^2 / ||mu_bar||^2"""
    mu = mu_bar + np.sqrt(true_ratio * (mu_bar ** 2).sum()) * dirs
    t2_true = ((mu - mu.mean(0)) ** 2).sum(1).mean()
    m2_true = (mu.mean(0) ** 2).sum()
    out = []
    for _ in range(reps):
        G = mu[:, None, :] + sigma * rg.normal(size=(K, nb, D))
        h1, h2 = G[:, : nb // 2].mean(1), G[:, nb // 2:].mean(1)
        c1, c2 = h1 - h1.mean(0), h2 - h2.mean(0)
        th = (c1 * c2).sum(1).mean()
        plug = (((h1 + h2) / 2 - ((h1 + h2) / 2).mean(0)) ** 2).sum(1).mean()
        mh = (0.25 * (h1.mean(0) + h2.mean(0)) ** 2).sum() * 4 / 4
        mh = ((0.5 * (h1.mean(0) + h2.mean(0))) ** 2).sum()
        out.append((th, plug, mh, th / mh))
    o = np.array(out)
    return t2_true, m2_true, o


print("(a) unbiasedness (true tau2 = (1/K) sum ||mu_k - mu_bar||^2; sigma = per-coordinate minibatch noise sd)")
for tr, sg in ((0.0, 3.0), (0.5, 3.0), (2.0, 3.0), (0.5, 8.0)):
    t2, m2, o = stat(tr, sg, reps=200)
    se = o[:, 0].std(ddof=1) / np.sqrt(len(o))
    print(f"  true ratio {tr:.1f} sigma {sg:.0f}: true tau2 {t2:9.1f} | mean cross-fit {o[:, 0].mean():9.1f} (+- {se:.1f}) | "
          f"mean plug-in {o[:, 1].mean():9.1f} (bias {o[:, 1].mean() - t2:+.1f})")
print("(b) gate decision error at kappa = 1.0 (P(open) by true ratio), sigma = 3 and 8")
for sg in (3.0, 8.0):
    for tr in (0.0, 0.25, 0.5, 0.75, 0.9, 1.1, 1.5, 2.0):
        t2, m2, o = stat(tr, sg, reps=200)
        R = o[:, 3]
        print(f"  sigma {sg:.0f} true ratio {tr:4.2f}: R mean {R.mean():.3f} sd {R.std(ddof=1):.3f}  P(open) {np.mean(R > 1.0):.3f}")
print("(c) NR4 margin lemma coverage: whenever |That - T| + kappa |Mhat - M| < |T - kappa M|, the decision is the true one")
viol = 0
tot = 0
for tr in (0.5, 0.9, 1.1, 2.0):
    t2, m2, o = stat(tr, 8.0, reps=200)
    for th, _, mh, r in o:
        if abs(th - t2) + 1.0 * abs(mh - m2) < abs(t2 - m2):
            tot += 1
            viol += (r > 1.0) != (t2 > m2)
print(f"  cases inside the margin: {tot}; wrong decisions among them: {viol} (lemma predicts 0)")
