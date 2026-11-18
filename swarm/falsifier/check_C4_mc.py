"""falsifier: independent Monte Carlo reproduction of prover-3's C.4 T=40 headline (check_C4_T40.py / pp_engine.py).

Only the INSTANCE builders are imported from prover-3 (re_instance_h, adv_instance). Everything else -- client
participation / rounding / crash draws, literal per-step local SGD, the four server rules (COVER, top-only FedNova,
FedVARP-COVER, Probe-and-Predict), heavy ball with the code's empty-group rule, the metric -- is written here.

Model: lin=True  -> M0-lin (each local step's gradient is evaluated at the ROUND-START point, fresh noise per step;
                    this is the model of prover-3's numbers).
       lin=False -> exact M0 (true local SGD, gradient at the current local iterate). Side information only.
Random-effects instances (X): Theta = stacked client minimisers ~ N(0, STT) drawn per run (E F depends on Theta only
through its second moment, so a Gaussian draw is exact in expectation). ADV3: Theta deterministic.
Metric per run: mean of 0.5 (th_t - th*)' Hpi (th_t - th*) over t = 25,30,35,40; report mean +- SE over runs.

Usage: check_C4_mc.py <inst X|ADV3> <arm> <eta_s> <beta> <N> <seed> [lin=1] [gamma] [lam]
Appends one JSON line to check_C4_mc.jsonl.
"""
import sys, os, json, time
import numpy as np
HERE = os.path.dirname(os.path.abspath(__file__))
P3 = os.path.join(HERE, "../prover-3")
sys.path.insert(0, P3)
from check_C4_T40 import re_instance_h          # noqa: E402  (instance builder only)
from check_C4 import adv_instance               # noqa: E402  (instance builder only)

RHO = 0.703546
WEAK = np.array([False, False, False, True, True])
TS = (25, 30, 35, 40)


def get_instance(name):
    if name == "X":
        inst, STT, _, _ = re_instance_h("X", 0.6)
        lr0 = 0.2
    elif name == "ADV3":
        inst, STT, _, _ = adv_instance(3.0, 0.3)
        lr0 = 0.19 / 15.2 / np.mean([inst.H[k][0, 0] for k in range(5)]) * 3
    else:
        raise ValueError(name)
    return inst, STT, lr0, name == "X"


def plan(rng, N, s, weak, alloc, lam):
    """steps n (N,) and full-depth flag (N,) before presence/crash."""
    if not weak:
        return np.full(N, s), np.ones(N, bool)
    a_cov = np.floor(RHO * s + rng.random(N)).astype(int)
    if alloc == "cover":
        return a_cov, np.ones(N, bool)
    if alloc == "top":
        return np.full(N, s), np.zeros(N, bool)
    if alloc == "ts":
        full = rng.random(N) < lam
        return np.where(full, a_cov, s), full
    raise ValueError(alloc)


def run(name, arm, eta_s, beta, N, seed, lin=True, gamma=0.25, lam=1.0, chunk=20000):
    inst, STT, lr0, random_theta = get_instance(name)
    K, d = 5, 2
    H = np.array(inst.H); Sig = np.array(inst.Sig); pi = np.array(inst.pi)
    p, q, s = np.array(inst.p), np.array(inst.q), np.array(inst.s)
    tau = float(pi @ s)
    Hpi = np.einsum("k,kij->ij", pi, H)
    Tst = np.linalg.solve(Hpi, np.hstack([pi[k] * H[k] for k in range(K)]))     # th* = Tst Theta
    Lsig = np.array([np.linalg.cholesky(Sig[k]) for k in range(K)])
    alloc = {"COVER": "cover", "top": "top", "FedVARP-COVER": "cover", "PP": "ts"}[arm]
    rng = np.random.default_rng(seed)
    vals = []
    for c0 in range(0, N, chunk):
        n = min(chunk, N - c0)
        if random_theta:
            Theta = rng.multivariate_normal(np.zeros(K * d), STT, size=n)          # (n, K*d)
        else:
            Theta = np.tile(np.asarray(inst.th).reshape(-1), (n, 1))
        thk = Theta.reshape(n, K, d)
        thstar = Theta @ Tst.T
        th = np.zeros((n, d)); m = np.zeros((n, d))
        mem = np.zeros((n, K, d))          # FedVARP: last report per client/coord; PP: dhat_w (coord 1)
        acc = np.zeros(n)

        def exc():
            e = th - thstar
            return 0.5 * np.einsum("ni,ij,nj->n", e, Hpi, e)
        for t in range(41):
            if t in TS:
                acc += exc() / len(TS)
            if t == 40:
                break
            eta = lr0 / (1 + t / 20)
            Y = np.zeros((n, K, d)); R = np.zeros((n, K, d), bool)
            for k in range(K):
                a, full = plan(rng, n, int(s[k]), bool(WEAK[k]), alloc, lam)
                pres = rng.random(n) < p[k]
                crash = rng.random(n) < q[k]
                a = np.where(crash, np.floor(rng.random(n) * a).astype(int), a)
                a = np.where(pres, a, 0)
                mask = np.ones((n, d)); mask[:, 1] = full                         # coord 0 = top group
                e0 = th - thk[:, k]
                e = e0.copy()
                for i in range(int(a.max()) if a.size else 0):
                    act = (i < a)[:, None]
                    xi = rng.standard_normal((n, d)) @ Lsig[k].T
                    base = e0 if lin else e
                    g = base @ H[k].T + xi
                    e = e - act * eta * mask * g
                ok = a > 0
                with np.errstate(invalid="ignore", divide="ignore"):
                    y = -(e - e0) / (eta * np.maximum(a, 1)[:, None])
                Y[:, k] = y
                R[:, k, 0] = ok
                R[:, k, 1] = ok & full
            dirs = np.zeros((n, d)); upd = R.any(1)                               # (n, d)
            if arm in ("COVER", "top"):
                w = R * pi[None, :, None]
                w = w / np.maximum(w.sum(1, keepdims=True), 1e-300)
                dirs = (w * Y).sum(1)
            elif arm == "FedVARP-COVER":
                w = R * pi[None, :, None]
                w = w / np.maximum(w.sum(1, keepdims=True), 1e-300)
                dirs = (pi[None, :, None] * mem).sum(1) + (w * (Y - mem)).sum(1)
                mem = np.where(R, Y, mem)
            elif arm == "PP":
                w = R[:, :, 0] * pi
                w = w / np.maximum(w.sum(1, keepdims=True), 1e-300)
                dirs[:, 0] = (w * Y[:, :, 0]).sum(1)
                RS = R[:, :, 1] & ~WEAK[None, :]
                upd[:, 1] = RS.any(1)
                wS = RS * pi
                wS = wS / np.maximum(wS.sum(1, keepdims=True), 1e-300)
                ybar = (wS * Y[:, :, 1]).sum(1)
                accd = ybar.copy()
                for wk in np.where(WEAK)[0]:
                    probe = R[:, wk, 1] & upd[:, 1]
                    dm = np.where(probe, (1 - gamma) * mem[:, wk, 1] + gamma * (Y[:, wk, 1] - ybar), mem[:, wk, 1])
                    mem[:, wk, 1] = dm
                    accd = accd + pi[wk] * dm
                dirs[:, 1] = accd
            dirs = np.where(upd, dirs, 0.0)
            delta = -eta * tau * dirs
            m = np.where(upd, beta * m + delta, m)
            th = np.where(upd, th + eta_s * m, th)
        vals.append(acc)
    v = np.concatenate(vals)
    return float(v.mean()), float(v.std(ddof=1) / np.sqrt(len(v)))


if __name__ == "__main__":
    a = sys.argv[1:]
    name, arm, es, be, N, seed = a[0], a[1], float(a[2]), float(a[3]), int(a[4]), int(a[5])
    lin = bool(int(a[6])) if len(a) > 6 else True
    gamma = float(a[7]) if len(a) > 7 else 0.25
    lam = float(a[8]) if len(a) > 8 else 1.0
    t0 = time.time()
    mu, se = run(name, arm, es, be, N, seed, lin, gamma, lam)
    rec = dict(inst=name, arm=arm, eta_s=es, beta=be, N=N, seed=seed, lin=lin, gamma=gamma, lam=lam, mean=mu, se=se,
               secs=round(time.time() - t0, 1))
    print(json.dumps(rec), flush=True)
    with open(os.path.join(HERE, "check_C4_mc.jsonl"), "a") as f:
        f.write(json.dumps(rec) + "\n")
