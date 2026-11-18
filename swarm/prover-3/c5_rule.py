"""prover-3, claim C.5: Kalman-gain offset memory aggregation ("KOMA", working name).

Server state per block g and per capable client k: an offset memory d_{k,g} (lower-block size for g = B, top size for
g = T; total K x d floats, the same as MIFA / FedVARP / SCAFFOLD's server table).

Round t, block g, reporters R_g with steps n_{g,k} (the code's reported step count):
    gain     K_k = n_k / (n_k + lam)                         (steady-state Kalman gain, prior var sigma^2/lam)
    weights  w_k = K_k / sum_{j in R_g} K_j      ('prec')   or pi_k / sum pi_j ('pi')
    anchor   C   = sum_{k in R_g} w_k (y_k - d_k)            (fresh de-offset common-gradient estimate)
    step dir D   = C + sum_{k capable} pi~_k d_k              (pi~ = pi renormalised over capable clients)
    memory   d_k <- d_k + K_k (y_k - C - d_k)   for k in R_g  (anchor=True)
             d_k <- d_k + K_k (y_k - d_k)                      (anchor=False: smoothed FedVARP)
    gauge    d   <- d - sum pi~_k d_k            (anchor=True only; D and the residuals are invariant to it)
Heavy ball and the empty-block rule are the code's (_hb). lam = 0, wmode='pi', anchor=False is FedVARP exactly
(checked in check_C5.py)."""
import numpy as np
from pp_engine import _hb, _reporters


def rule_c5(inst, lay, lam, capable, anchor=True, wmode="prec"):
    def F(Z, Y, cfg):
        b = Z.shape[1]
        dirs = np.zeros((inst.d, b)); upd = []
        newmem = {}
        for g, idx in enumerate(inst.groups):
            Cg = capable[g]
            Rg = _reporters(cfg, g)
            upd.append(bool(Rg))
            pc = inst.pi[Cg] / inst.pi[Cg].sum()
            old = {k: Z[lay.mem[f"y{k}_{g}"]] for k in Cg}
            new = dict(old)
            if Rg:
                n = np.array([float(cfg[k].n[g]) for k in Rg])
                Kg = n / (n + lam)
                w = Kg / Kg.sum() if wmode == "prec" else inst.pi[Rg] / inst.pi[Rg].sum()
                Chat = sum(wi * (Y[k][idx] - old[k]) for wi, k in zip(w, Rg))
                dirs[idx] = Chat + sum(p * old[k] for p, k in zip(pc, Cg))
                for Ki, k in zip(Kg, Rg):
                    res = Y[k][idx] - old[k] - (Chat if anchor else 0.0)
                    new[k] = old[k] + Ki * res
                if anchor:
                    mbar = sum(p * new[k] for p, k in zip(pc, Cg))
                    new = {k: new[k] - mbar for k in Cg}
            for k in Cg:
                newmem[(k, g)] = new[k]
        th, m = _hb(inst, lay, Z, dirs, upd)
        rows = [th, m] + [newmem[(k, g)] for g in range(inst.G) for k in capable[g]]
        return np.vstack(rows)
    return F


def kalman_lambda(probs, steps, q_over_s2, tol=1e-14):
    """Theorem C5-C: unique root lam* > 0 of  sum_a P(report, a) a/(a+lam) = lam * q/sigma^2  (bisection).
    probs[i] = P(client reports the block with steps[i] steps) (absent mass excluded)."""
    probs, steps = np.asarray(probs, float), np.asarray(steps, float)
    f = lambda lam: (probs * steps / (steps + lam)).sum() - lam * q_over_s2
    lo, hi = 0.0, 1.0
    while f(hi) > 0:
        hi *= 2
    while hi - lo > tol * max(1.0, hi):
        mid = 0.5 * (lo + hi)
        lo, hi = (mid, hi) if f(mid) > 0 else (lo, mid)
    return 0.5 * (lo + hi)
