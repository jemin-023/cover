"""dtoy: dropout probes on the failure-regime toy (research/2026-12-06_failure_regimes/scripts/ftoy.py). [toy only]

run() is ftoy.run (honest SGD path only) with three additions and the same arithmetic otherwise:
  absent  (T, K) bool mask of forced absences, applied after the usual availability / crash draw (paired streams);
  av, md  per-client availability and crash-rate overrides (high-churn fleet);
  trace   per-round F, per-client loss, number of reporters, trust-region cap flag (SAFE2).
check() asserts run() == ftoy.run bitwise on the burst cases ftoy supports.
"""
import os
import sys

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, os.path.join(HERE, "..", "..", "2026-12-06_failure_regimes", "scripts"))
import numpy as np
import ftoy
from ftoy import K, L, D, S, AV, MD, WEAK, TOPB, CR, TAU_EFF, MARKS, F_and_clients

T_DEF = 40


def run(w, arm, seed, hp=(1.0, 0.5), T=T_DEF, lr0=0.3, decay=20.0, noise=0.3, absent=None, av=None, md=None, fix=None):
    """fix (dev candidates, default None = SAFE2 / ftoy arithmetic): "pm" scales block l's server delta by the pi-mass
    of its reporters (1/5 per reporter; = 1 with full participation); "hold1" skips the server step (theta and buffer
    unchanged) in rounds with <= 1 reporter."""
    av = AV if av is None else np.asarray(av)
    md = MD if md is None else np.asarray(md)
    rng = np.random.default_rng([seed, 1])
    present = rng.random((T, K)) < av
    drop, frac = rng.random((T, K)) < md, rng.random((T, K))
    U = np.random.default_rng([seed, 3]).random((T, K))
    if absent is not None:
        present = present & ~absent
    nrng = np.random.default_rng([seed, 5])
    eta_s, beta = hp
    x = np.zeros((L, D))
    buf = np.zeros((L, D))
    F0, _ = F_and_clients(x, w)
    hist_u, marks, blow, Fmax = [], [], False, 0.0
    np.random.default_rng([seed, 9]).normal(0, 1, (L, D))      # ftoy draws tgt_dir here; no stream depends on it
    tr_F, tr_pc, nrep, capf = [], [], [], []
    for t in range(T):
        lr = lr0 / (1 + t / decay)
        Y, R, low = {}, {}, {}
        for k in range(K):
            if not present[t, k]:
                continue
            if k in WEAK and arm in ("COVER", "SAFE2"):
                st, lo = int(CR * S[k] + U[t, k]), 0
            else:
                st, lo = int(S[k]), (TOPB if k in WEAK else 0)
            if drop[t, k]:
                st = int(frac[t, k] * st)
                if st == 0 or arm == "FEDAVG":
                    continue
            if st == 0:
                continue
            xl = x.copy()
            for s in range(st):
                g = w["Hk"][k][:, None] * (xl - w["opt"][k]) + noise * nrng.normal(0, 1, (L, D))
                xl[lo:] -= lr * g[lo:]
            raw = xl - x
            Y[k], R[k], low[k] = -raw / (lr * st), raw, lo
        delta = np.zeros((L, D))
        rep_min2 = 0.0
        for l in range(L):
            ks = [k for k in Y if low[k] <= l]
            if not ks:
                continue
            if arm == "FEDAVG":
                wk = w["n"][ks] / w["n"][ks].sum()
                delta[l] = sum(wi * R[k][l] for wi, k in zip(wk, ks))
            else:
                ys = [Y[k][l] for k in ks]
                nr = np.array([np.linalg.norm(y) for y in ys])
                cap = 2.0 * float(np.median(nr))
                ys = [y * min(1.0, cap / max(ni, 1e-30)) for y, ni in zip(ys, nr)]
                rep_min2 += min(float(np.linalg.norm(y)) ** 2 for y in ys)
                delta[l] = -lr * TAU_EFF * sum(ys) / len(ys)
                if fix == "pm":
                    delta[l] *= len(ks) / K
        if fix == "hold1" and len(Y) <= 1:
            Ft, pct = F_and_clients(x, w)
            tr_F.append(Ft); tr_pc.append(pct); nrep.append(len(Y)); capf.append(False)
            if t + 1 in MARKS:
                marks.append((Ft, pct)); blow |= Ft > F0
            continue
        nb = beta * buf + delta
        f, capped = 1.0, False
        if arm == "SAFE2":
            un = eta_s * float(np.linalg.norm(nb))
            ref = float(np.median(hist_u[-5:])) if hist_u else eta_s * lr * TAU_EFF * rep_min2 ** 0.5
            capped = ref > 0 and un > 2 * ref
            if capped:
                f = max((2 * ref) ** 2 / un, ref) / un
            hist_u.append(ref if capped else un)
        buf = f * nb
        x = x + eta_s * buf
        Ft, pct = F_and_clients(x, w)
        Fmax = max(Fmax, Ft) if np.isfinite(Ft) else np.inf
        tr_F.append(Ft); tr_pc.append(pct); nrep.append(len(Y)); capf.append(bool(capped))
        if t + 1 in MARKS:
            F, pc = F_and_clients(x, w)
            if not np.isfinite(F) or F > 1e8:
                return dict(F=np.inf, pc=np.full(K, np.inf), blow=True, F0=F0, Fmax=np.inf, trF=np.array(tr_F),
                            trpc=np.array(tr_pc), nrep=np.array(nrep), cap=np.array(capf))
            blow |= F > F0
            marks.append((F, pc))
    Fl = np.mean([m[0] for m in marks[-4:]])
    pc = np.mean([m[1] for m in marks[-4:]], 0)
    return dict(F=float(Fl), pc=pc, blow=bool(blow), F0=F0, Fmax=float(Fmax), trF=np.array(tr_F),
                trpc=np.array(tr_pc), nrep=np.array(nrep), cap=np.array(capf))


def window(T, t0, length, clients):
    m = np.zeros((T, K), bool)
    m[t0:t0 + length, clients] = True
    return m


def check(seeds=range(2400, 2405)):
    kw = dict(lr0=0.3, noise=0.3)
    for s in seeds:
        w = ftoy.make_world(s, shared=2.0, low_all=1.0)
        for arm, hp in (("SAFE2", (1.0, 0.5)), ("TOP", (0.3, 0.5)), ("FEDAVG", (1.0, 0.0))):
            for b in (None, (15, 8, [0, 1, 2]), (15, 25, [0])):
                a = ftoy.run(w, arm, s, hp=hp, burst=b, **kw)
                m = None if b is None else window(T_DEF, *b)
                r = run(w, arm, s, hp=hp, absent=m, **kw)
                assert a["F"] == r["F"] and a["Fmax"] == r["Fmax"] and np.array_equal(a["pc"], r["pc"]), (s, arm, b)
    print("dtoy == ftoy bitwise on", len(list(seeds)), "seeds x 3 arms x 3 masks: OK", flush=True)


if __name__ == "__main__":
    check()
