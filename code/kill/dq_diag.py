"""Data-quantity diagnostic on the small net (2026-11-23, 02_math/10 §1): how large is the train-sample noise of each
client's empirical gradient compared with the true between-client heterogeneity?

For worlds S2 / S1 / REV (REV changes compute only, so it equals S2 here) and seeds 0..2, at two points theta:
  theta_0 = 0 (start of fine-tuning) and theta_c (2000 steps of central pi-mixture SGD on the training data),
per core layer l, per client k:
  g_emp_k = mean per-sample gradient over the client's n_k training samples (what COVER+DC's offsets converge to),
  g_pop_k = mean per-sample gradient over the client's 2000 test samples (proxy for the population gradient),
  sig2_k  = per-sample gradient variance (mean over coordinates, training set),
  v_k     = sig2_k / n_k (predicted sample-noise variance of g_emp_k, per coordinate),
  check   = mean_c (g_emp_k - g_pop_k)^2  vs  v_k + sig2_test_k / 2000 (validates the sample-noise model),
  tau2    = DerSimonian-Kacker pooled spread of g_pop across clients (true heterogeneity, test-noise removed),
  tau2emp = the same for g_emp, de-biased only for... nothing (what EB-DFC's tau-hat targets once V -> 0),
  alpha_k = tau2/(tau2+v_k), w*_k (02_math/10 Thm DQ1), and the predicted sample-noise excess ratio E(pi)/E(w*).
usage: python dq_diag.py OUT.txt
"""
import os
import sys
os.environ.setdefault("OMP_NUM_THREADS", "1")
os.environ.setdefault("OPENBLAS_NUM_THREADS", "1")
sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)), ".."))
import numpy as np  # noqa: E402
import smallnet as sm  # noqa: E402
import harness as h  # noqa: E402


def per_sample_core_grads(core, S, X, y):
    """Per-sample core gradients, list over layers of arrays (n, r*r)."""
    W = core.weights(S)
    acts, pre = sm.forward(W, X)
    z = acts[-1] - acts[-1].max(1, keepdims=True)
    p = np.exp(z); p /= p.sum(1, keepdims=True)
    dz = p.copy(); dz[np.arange(len(y)), y] -= 1
    out = [None] * sm.L
    for l in range(sm.L - 1, -1, -1):
        a = dz @ core.U[l]; b = acts[l] @ core.V[l]
        out[l] = np.einsum("ni,nj->nij", a, b).reshape(len(y), -1)
        if l > 0:
            dz = (dz @ W[l]) * (pre[l - 1] > 0)
    return out


def wstar(pi, tau2, v):
    d = 1.0 / (tau2 + v)
    mu = (1 - float((pi * tau2 * d).sum())) / d.sum()
    return (pi * tau2 + mu) * d


def central(core, S, train, rng, steps=2000, lr=0.1):
    S = [s.copy() for s in S]
    for _ in range(steps):
        k = rng.integers(sm.K)
        X, y = train[k]
        idx = rng.integers(0, len(y), sm.BATCH)
        _, g = sm.loss_grads(core.weights(S), X[idx], y[idx])
        S = [S[l] - lr * core.grad(g[l], l) for l in range(sm.L)]
    return S


def main(out):
    lines = []
    pr = lambda s: (print(s, flush=True), lines.append(s))
    pi = np.full(sm.K, 1 / sm.K)
    for world in ("S2", "S1"):
        h.setup(world)
        for seed in range(3):
            W0, train, test, _ = sm.make_world(seed)
            rng = np.random.default_rng(seed + 11)
            U, V = sm.core_bases(W0, train, rng)
            core = sm.Core(W0, U, V)
            S0 = [np.zeros((U[l].shape[1], V[l].shape[1])) for l in range(sm.L)]
            Sc = central(core, S0, train, np.random.default_rng(seed + 99))
            for tag, S in (("theta0", S0), ("thetac", Sc)):
                gtr = [per_sample_core_grads(core, S, *train[k]) for k in range(sm.K)]
                gte = [per_sample_core_grads(core, S, *test[k]) for k in range(sm.K)]
                for l in range(sm.L):
                    ge = np.array([gtr[k][l].mean(0) for k in range(sm.K)])
                    gp = np.array([gte[k][l].mean(0) for k in range(sm.K)])
                    s2 = np.array([gtr[k][l].var(0).mean() for k in range(sm.K)])
                    s2t = np.array([gte[k][l].var(0).mean() for k in range(sm.K)])
                    v = s2 / sm.N_TRAIN
                    chk = ((ge - gp) ** 2).mean(1)
                    pred = v + s2t / 2000
                    dd = 1 - (pi ** 2).sum()
                    Qp = float((pi * ((gp - pi @ gp) ** 2).mean(1)).sum())
                    tau2 = max((Qp - float((pi * (1 - pi) * s2t / 2000).sum())) / dd, 0.0)
                    Qe = float((pi * ((ge - pi @ ge) ** 2).mean(1)).sum())
                    tau2e = Qe / dd
                    tau2e_db = max((Qe - float((pi * (1 - pi) * v).sum())) / dd, 0.0)
                    w = wstar(pi, tau2, v)
                    Epi = float((pi ** 2 * v).sum()); Ew = float(((w - pi) ** 2 * tau2 + w ** 2 * v).sum())
                    pr(f"{world} seed {seed} {tag} layer {l}: tau2 {tau2:.3e}  tau2emp {tau2e:.3e} (debiased "
                       f"{tau2e_db:.3e})  v/tau2 [" + (" ".join(f"{x:.3f}" for x in v / tau2) if tau2 > 0 else "—") + "]")
                    pr("    check |g_emp-g_pop|^2 / (v + s2t/2000) = [" + " ".join(f"{a / b:.2f}" for a, b in
                                                                             zip(chk, pred)) + "]"
                       + "  w* = [" + " ".join(f"{x:.3f}" for x in w) + f"]  E(pi)/E(w*) = {Epi / max(Ew, 1e-300):.3f}"
                       + (f"  E(pi)/tau2 = {Epi / tau2:.4f}" if tau2 > 0 else "  E(pi)/tau2 = —"))
    open(out, "w").write("\n".join(lines) + "\n")


if __name__ == "__main__":
    main(sys.argv[1])
