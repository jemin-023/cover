"""WP6 / idea I4 (cheap kill test): does sending Adam's preconditioner let the server undo local Adam, and does any
pooling gain then reappear against FedNova + EMA momentum?

Toy (K8-style, linear-Gaussian): client k's per-sample gradient is mu_t + b_k + noise of variance v_k (very unequal:
v = .1, .3, 1, 3, 10, per coordinate), D = 50 coordinates, mu_t a slow random walk. Each round a client runs s = 5 local
Adam steps from reset state (beta 0.9/0.999, eps 1e-8, lr eta) on a fixed point (the toy gradient does not depend on
theta, so the round's target is mu_t + sum pi_k b_k). Reported:
  adam   : Delta_k = -eta sum_s mhat_s / (sqrt(vhat_s) + eps)           (what FedAvg/FedNova see under local Adam)
  unprec : Delta_k * sqrt(vhat_S) / (eta s)   with the client's final vhat sent along (I4's "un-precondition")
  sgd    : the plain mean of the s minibatch gradients (the information SGD would have carried)
Server estimators (all + EMA over rounds, beta tuned per estimator on a grid): FedNova-style pi-mean; inverse-variance
(fixed-effects) pooling with the client's split-batch variance. Metric: MSE to the round's target, ratio to the best.
"""
import numpy as np

rng = np.random.default_rng(13)
K, D, s, T, eta = 5, 50, 5, 3000, 0.01
v = np.array([0.1, 0.3, 1.0, 3.0, 10.0])
pi = np.full(K, 1 / K)
b = rng.normal(0, 0.3, size=(K, D))


def client(mu, k):
    g = mu + b[k] + rng.normal(0, np.sqrt(v[k]), size=(s, D))
    m = np.zeros(D)
    vv = np.zeros(D)
    delta = np.zeros(D)
    for i in range(s):
        m = 0.9 * m + 0.1 * g[i]
        vv = 0.999 * vv + 0.001 * g[i] ** 2
        mh, vh = m / (1 - 0.9 ** (i + 1)), vv / (1 - 0.999 ** (i + 1))
        delta -= eta * mh / (np.sqrt(vh) + 1e-8)
    var = np.mean((g[: s // 2].mean(0) - g[s // 2:].mean(0)) ** 2) / 4 * 2      # split-sample variance of the mean
    return dict(adam=-delta / (eta * s), unprec=-delta * np.sqrt(vh) / (eta * s), sgd=g.mean(0), var=max(var, 1e-12))


mu = np.zeros(D)
rep = []
targets = []
for t in range(T):
    mu = mu + rng.normal(0, 0.01, size=D)
    rep.append([client(mu, k) for k in range(K)])
    targets.append(mu + pi @ b)
targets = np.array(targets)
cos = np.mean([[np.dot(r[k]["unprec"], r[k]["sgd"]) / np.linalg.norm(r[k]["unprec"]) / np.linalg.norm(r[k]["sgd"])
                for k in range(K)] for r in rep], 0)
rel = np.mean([[np.sum((r[k]["unprec"] - r[k]["sgd"]) ** 2) / np.sum(r[k]["sgd"] ** 2) for k in range(K)] for r in rep], 0)
print("reconstruction of the SGD mean gradient from (Adam update, final vhat), per client:")
print("  cosine " + " ".join(f"{c:.3f}" for c in cos) + "   relative sq. error " + " ".join(f"{x:.3f}" for x in rel))
print("  adam-update cosine with sgd mean: " + " ".join(
    f"{np.mean([np.dot(r[k]['adam'], r[k]['sgd']) / np.linalg.norm(r[k]['adam']) / np.linalg.norm(r[k]['sgd']) for r in rep]):.3f}"
    for k in range(K)))

out = {}
for src in ("adam", "unprec", "sgd"):
    Y = np.array([[r[k][src] for k in range(K)] for r in rep])                 # T x K x D
    V = np.array([[r[k]["var"] for k in range(K)] for r in rep])                # T x K
    # an Adam update is scale-free: put it on the target's scale with the best single scalar (favours "adam")
    tau2 = 0.09                                                                  # oracle offset variance (best case)
    W = 1 / (tau2 + V)
    lam = tau2 / (tau2 + V)
    ybar = np.einsum("tk,tkd->td", W / W.sum(1, keepdims=True), Y)
    eb = np.einsum("tk,tkd->td", np.tile(pi, (T, 1)) * lam, Y) + \
        (pi * (1 - lam)).sum(1, keepdims=True) * ybar                           # sum_k pi_k (lam_k y_k + (1-lam_k) ybar)
    for name, w in (("FedNova pi-mean", np.tile(pi, (T, 1))), ("inverse-variance", 1 / V), ("EB shrinkage", None)):
        g = eb if w is None else np.einsum("tk,tkd->td", w / w.sum(1, keepdims=True), Y)
        best = np.inf
        for beta in (0.0, 0.5, 0.8, 0.9, 0.95, 0.98):
            e = np.zeros(D)
            est = np.zeros_like(g)
            for t in range(T):
                e = beta * e + (1 - beta) * g[t]
                est[t] = e
            c = 1.0 if src != "adam" else float(np.sum(est[200:] * targets[200:]) / np.sum(est[200:] ** 2))
            best = min(best, float(np.mean(np.sum((c * est[200:] - targets[200:]) ** 2, 1))))
        out[(src, name)] = best
ref = min(out.values())
print("\nMSE to the round's target (+EMA, beta tuned), ratio to the best cell:")
for (src, name), m in out.items():
    print(f"  {src:7s} {name:17s} {m:.4f}  ({m / ref:.2f}x)")
