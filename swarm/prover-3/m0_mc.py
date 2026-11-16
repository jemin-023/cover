"""prover-3: literal Monte-Carlo simulation of the round map of code/lm/fedlora.py::run in model M0.

Written independently of m0_exact.py (no shared helpers except the Inst container): it samples presence, stochastic
rounding, crashes, runs the local SGD loop step by step with sampled noise, forms the path-average report, aggregates
per block over the reporter set with renormalised pi-weights (optionally clipped at c x median report norm, as in
clip_reports), skips blocks with no reporter, and applies the heavy-ball server step. Many independent chains run in
parallel; the estimate is the time-and-chain average of F_pi(th_t) - F* after burn-in, with a standard error from the
between-chain spread of per-chain time averages.
"""
import numpy as np


def simulate(inst, arm, rho=0.7, cost=0.7, lam=1.0, chains=2000, burn=400, rounds=2000, seed=1000, noise="gauss",
             clip=None, lin=False, eta_sched=None, th0=None, record=False, wfun=None):
    rng = np.random.default_rng(seed)
    K, d = inst.K, inst.d
    th = np.tile(inst.thstar if th0 is None else np.asarray(th0, float), (chains, 1)) + 0.0
    rec = []
    m = np.zeros((chains, d))
    chol = [np.linalg.cholesky(inst.Sig[k] + 1e-300 * np.eye(d)) for k in range(K)]
    gmask = [np.isin(np.arange(d), g) for g in inst.groups]
    topmask = np.zeros(d, bool)
    for g in inst.top_groups:
        topmask |= gmask[g]
    allmask = np.ones(d, bool)
    acc = np.zeros(chains)
    tau = float(inst.pi @ inst.s)
    eta0 = inst.eta

    def draw_noise(k, size):
        if noise == "gauss":
            z = rng.standard_normal((size, d))
        else:   # centred, unit-variance uniform: non-Gaussian
            z = (rng.random((size, d)) - 0.5) * np.sqrt(12.0)
        return z @ chol[k].T

    for t in range(burn + rounds):
        eta = eta0 if eta_sched is None else eta_sched[0] / (1 + t / eta_sched[1])
        if record:
            e0 = th - inst.thstar
            rec.append(0.5 * np.einsum("ci,ij,cj->c", e0, inst.Hpi, e0))
        Y = np.zeros((K, chains, d))           # reports (zero where not reported)
        NG = np.zeros((K, chains, inst.G))     # per-group step counts (normalisers)
        for k in range(K):
            s = int(inst.s[k])
            present = rng.random(chains) < inst.p[k]
            u1, u2 = rng.random(chains), rng.random(chains)
            # plan: list of (mask, n) per chain represented by two phases (full n1, top n2)
            if not inst.weak[k]:
                n1 = np.full(chains, s); n2 = np.zeros(chains, int)
            elif arm == "top":
                n1 = np.zeros(chains, int); n2 = np.full(chains, s)
            elif arm == "cover":
                n1 = np.floor(rho * s + u1).astype(int); n2 = np.zeros(chains, int)
            elif arm == "mix":
                n1 = np.floor(rho * s + u1).astype(int)
                n2 = np.floor(max(0.0, 1 - rho / cost) * s + u2).astype(int)
            elif arm == "ts":
                full_round = rng.random(chains) < lam
                n1 = np.where(full_round, np.floor(rho * s + u1).astype(int), 0)
                n2 = np.where(full_round, 0, s)
            tot = n1 + n2
            crash = rng.random(chains) < inst.q[k]
            f = rng.random(chains)
            ex = np.where(crash, np.floor(f * tot).astype(int), tot)      # executed steps
            ex = np.where(present, ex, 0)
            e1 = np.minimum(ex, n1); e2 = ex - e1                           # full steps first, then top steps
            loc = th.copy()
            nmax = int(ex.max()) if chains else 0
            for j in range(nmax):
                act = j < ex
                if not act.any():
                    break
                full = j < e1
                mask = np.where(full[:, None], allmask[None, :], topmask[None, :])
                if lin:
                    g = (th - inst.th[k]) @ inst.H[k].T
                else:
                    g = (loc - inst.th[k]) @ inst.H[k].T
                g = g + draw_noise(k, chains)
                loc = loc - eta * (g * mask) * act[:, None]
            for gi in range(inst.G):
                trained_full = gmask[gi].any() and True
                ng = e1 + (e2 if inst.top_groups.__contains__(gi) else 0)
                NG[k, :, gi] = ng
            with np.errstate(divide="ignore", invalid="ignore"):
                for gi in range(inst.G):
                    ng = NG[k, :, gi]
                    yk = -(loc - th) / (eta * np.maximum(ng, 1))[:, None]
                    Y[k][:, gmask[gi]] = np.where((ng >= 1)[:, None], yk[:, gmask[gi]], 0.0)
        # aggregate per group
        for gi in range(inst.G):
            rep = NG[:, :, gi].T >= 1                                      # chains x K
            any_rep = rep.any(1)
            w = rep * inst.pi[None, :]
            w = w / np.maximum(w.sum(1, keepdims=True), 1e-300)
            if wfun is not None:                                           # metadata-measurable weights (C.3)
                w = wfun(gi, NG[:, :, gi].T.astype(int)) * rep
            Yg = Y[:, :, gmask[gi]]                                        # K x chains x dg
            if clip is not None:
                norms = np.sqrt((Yg ** 2).sum(2)).T                       # chains x K
                nn = np.where(rep, norms, np.nan)
                with np.errstate(all="ignore"):
                    med = np.nanmedian(nn, axis=1)
                cap = clip * med
                fac = np.where(rep, np.minimum(1.0, cap[:, None] / np.maximum(norms, 1e-30)), 0.0)
                w = w * fac
            agg = np.einsum("ck,kcd->cd", w, Yg)
            delta = -eta * tau * agg
            mg = m[:, gmask[gi]]
            new_m = inst.beta * mg + delta
            m[:, gmask[gi]] = np.where(any_rep[:, None], new_m, mg)
            th[:, gmask[gi]] = np.where(any_rep[:, None], th[:, gmask[gi]] + inst.eta_s * new_m, th[:, gmask[gi]])
        if t >= burn:
            e = th - inst.thstar
            acc += 0.5 * np.einsum("ci,ij,cj->c", e, inst.Hpi, e)
    per_chain = acc / rounds
    if record:
        e0 = th - inst.thstar
        rec.append(0.5 * np.einsum("ci,ij,cj->c", e0, inst.Hpi, e0))
        R = np.array(rec)
        return dict(curve=R.mean(1), curve_se=R.std(1, ddof=1) / np.sqrt(chains))
    return dict(mean=per_chain.mean(), se=per_chain.std(ddof=1) / np.sqrt(chains), mean_th=th.mean(0))
