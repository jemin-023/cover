"""Referee, C.4 audit: independent literal Monte Carlo of the M0 round map (written from ALGO_AS_CODED / fedlora
semantics, NOT from pp_engine). Literal local SGD (lin=True: gradient frozen at the round start = M0-lin; lin=False:
exact M0 with local drift), availability p_k, crash q_k (executed steps = floor(f*total), f~U(0,1)), weak clients:
'cover' = floor(rho s + u) full-depth steps, 'top' = s top-only steps, 'ts' = with prob lam a cover round else top.
Server per group: reporter set R_g, direction, Delta = -eta_t tau dir, m <- beta m + Delta, th <- th + eta_s m, group
untouched if R_g empty. Rules: code (pi renormalised over reporters), pp (Probe-and-Predict as in METHOD_DIRECTION_2),
varp (FedVARP: mean of stored memories over capable clients + reporter-weighted fresh-minus-stored), mifa.
Vectorised over N chains. Returns E[F_pi(theta_t)] - F* for t=0..T (per-chain F*).
"""
import numpy as np

RHO = 0.703546
P = np.array([1, .9, .8, .6, .5]); Q = np.array([0, .05, .1, .3, .3]); S = np.array([40, 20, 10, 4, 2])
PI = np.full(5, .2); WEAK = [3, 4]; STRONG = [0, 1, 2]
TAU = float(PI @ S)


def run(H, sample_theta, sig2, arm, rule, T, lr0, decay, eta_s, beta, N, seed, lin=True, lam=1.0, gamma=1.0,
        mem_gamma=1.0):
    """H: (K,2,2) curvature; sample_theta(rng,N) -> (N,K,2); sig2: (2,) per-coordinate step-noise variance.
    group 0 = coord 0 (top), group 1 = coord 1 (lower)."""
    rng = np.random.default_rng(seed)
    K = 5
    TH = sample_theta(rng, N)                                   # (N,K,2)
    Hpi = np.einsum("k,kij->ij", PI, H)
    rhs = np.einsum("k,kij,nkj->ni", PI, H, TH)
    thstar = np.linalg.solve(Hpi, rhs.T).T                      # (N,2)
    def F(th):
        e = th[:, None, :] - TH
        return 0.5 * np.einsum("k,nki,kij,nkj->n", PI, e, H, e)
    Fstar = F(thstar)
    th = np.zeros((N, 2)); m = np.zeros((N, 2))
    capable_low = list(range(5)) if arm in ("cover", "ts") else STRONG
    memY = np.zeros((N, K, 2))                                  # varp/mifa memories
    dmem = np.zeros((N, K))                                     # pp lower offsets (weak)
    out = [np.mean(F(th) - Fstar)]; metric = np.zeros(N)
    sd = np.sqrt(sig2)
    for t in range(T):
        eta = lr0 / (1 + t / decay)
        Y = np.zeros((N, K, 2)); Rep = np.zeros((N, K, 2), bool)
        for k in range(K):
            pres = rng.random(N) < P[k]
            if k in WEAK:
                if arm == "top":
                    probe = np.zeros(N, bool)
                elif arm == "cover":
                    probe = np.ones(N, bool)
                else:
                    probe = rng.random(N) < lam
                af = np.floor(RHO * S[k] + rng.random(N)).astype(int)
                nf = np.where(probe, af, 0); nt = np.where(probe, 0, S[k])
            else:
                nf = np.full(N, S[k]); nt = np.zeros(N, int)
            tot = nf + nt
            crash = rng.random(N) < Q[k]
            j = np.where(crash, np.floor(rng.random(N) * tot).astype(int), tot)
            j = np.where(pres, j, 0)
            ef = np.minimum(nf, j); et = j - ef
            loc = th.copy(); g0 = (th - TH[:, k]) @ H[k].T          # start-point gradient (lin)
            cnt = np.zeros((N, 2))
            for st in range(int(tot.max())):
                full = st < ef; top = (st >= ef) & (st < ef + et)
                act = full | top
                if not act.any():
                    continue
                grad = g0 if lin else (loc - TH[:, k]) @ H[k].T
                xi = rng.standard_normal((N, 2)) * sd
                gr = grad + xi
                mask = np.stack([act, full], 1).astype(float)    # top coord trained if active; lower only if full
                loc = loc - eta * mask * gr
                cnt += mask
            rep = cnt >= 1
            Y[:, k] = np.where(rep, -(loc - th) / (eta * np.maximum(cnt, 1)), 0.0)
            Rep[:, k] = rep
        d = np.zeros((N, 2)); upd = np.zeros((N, 2), bool)
        for g in range(2):
            R = Rep[:, :, g]
            if rule == "code":
                w = R * PI; sw = w.sum(1); upd[:, g] = sw > 0
                d[:, g] = (w * Y[:, :, g]).sum(1) / np.maximum(sw, 1e-300)
            elif rule in ("varp", "mifa"):
                C = list(range(5)) if g == 0 else capable_low
                pc = np.zeros(K); pc[C] = PI[C] / PI[C].sum()
                old = memY[:, :, g]
                new = np.where(R, (1 - mem_gamma) * old + mem_gamma * Y[:, :, g], old) if mem_gamma < 1 else np.where(R, Y[:, :, g], old)
                w = R * PI; sw = w.sum(1); upd[:, g] = sw > 0
                if rule == "mifa":
                    d[:, g] = new @ pc
                else:
                    d[:, g] = old @ pc + (w * (Y[:, :, g] - old)).sum(1) / np.maximum(sw, 1e-300)
                for k in C:
                    memY[:, k, g] = new[:, k]
            elif rule == "pp":
                if g == 0:
                    w = R * PI; sw = w.sum(1); upd[:, g] = sw > 0
                    d[:, g] = (w * Y[:, :, g]).sum(1) / np.maximum(sw, 1e-300)
                else:
                    RS = R.copy(); RS[:, WEAK] = False
                    w = RS * PI; sw = w.sum(1); upd[:, g] = sw > 0
                    ybar = (w * Y[:, :, g]).sum(1) / np.maximum(sw, 1e-300)
                    acc = ybar.copy()
                    for k in WEAK:
                        newd = np.where(R[:, k] & upd[:, g], (1 - gamma) * dmem[:, k] + gamma * (Y[:, k, g] - ybar), dmem[:, k])
                        dmem[:, k] = newd
                        acc = acc + PI[k] * newd
                    d[:, g] = acc
        delta = -eta * TAU * d
        m = np.where(upd, beta * m + delta, m)
        th = np.where(upd, th + eta_s * m, th)
        ex = F(th) - Fstar
        out.append(np.mean(ex))
        if t + 1 in (25, 30, 35, 40):
            metric += ex / 4
    return np.array(out), metric.mean(), metric.std() / np.sqrt(N)
