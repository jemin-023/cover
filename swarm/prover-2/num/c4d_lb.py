"""prover-2, claim C4d (Theorem C4d-1): Bayes lower bound for the memory information structure, on prover-3's
instances (X/H/S1 at h = 0.6, ADV3, ADV03; `prover-3/check_C4_T40.py`, `check_C4.py`).

Lower bound at round t (any server rule measurable w.r.t. all reports of rounds < t, the participation/step metadata,
the curvatures H_k and the prior):
    LB(t) = E_omega[ 1/2 tr(H_pi T* Cov(Theta | N(t)) T*^T) ],
    Cov(Theta | N) = S - S A^T L^{1/2} (I + L^{1/2} A S A^T L^{1/2})^{-1} L^{1/2} A S,
    A = blockdiag(H_k), L = diag(N_{k,g(i)}(t) / Sigma_{k,ii}),  S = E[Theta Theta^T] (the engine's S_TT).
Valid for every arm's exact value because the arms are linear rules whose risk depends on Theta only through S_TT
(so their value equals their Bayes risk under Theta ~ N(0, S_TT)), and exact-M0 reports carry no more information
than M0-lin reports (Lemma C4d-L1).  Jensen form: N(t) -> E N(t) = t * abar (a lower bound on LB(t)).
Seeds: 3001 (MC over omega).
Usage: c4d_lb.py  -> c4d_lb.out (flushed line by line)."""
import os, sys, json, time
import numpy as np
HERE = os.path.dirname(os.path.abspath(__file__))
P3 = os.path.join(HERE, "../../prover-3")
sys.path.insert(0, P3)
from m0_exact import step_sequences, Inst          # noqa: E402
from check_C4 import adv_instance                   # noqa: E402
from check_C4_T40 import re_instance_h              # noqa: E402

C = 0.703546
OUT = os.path.join(HERE, "c4d_lb.out")
lines = []


def log(s):
    print(s, flush=True); lines.append(s); open(OUT, "w").write("\n".join(lines) + "\n")


def step_law(inst, k, alloc, **kw):
    """list of (prob, n_g vector) for one round of client k; the absent / zero-step mass is included with n = 0."""
    out, tot = [], 0.0
    for pr, ph in step_sequences(inst, k, alloc, rho=C, **kw):
        n = np.zeros(inst.G)
        for gs, nn in ph:
            for g in gs:
                n[g] += nn
        out.append((pr, n)); tot += pr
    if tot < 1 - 1e-14:
        out.append((1 - tot, np.zeros(inst.G)))
    return out


def setup(inst, S):
    K, d = inst.K, inst.d
    A = np.zeros((K * d, K * d))
    for k in range(K):
        A[k * d:(k + 1) * d, k * d:(k + 1) * d] = inst.H[k]
    Tst = np.linalg.solve(inst.Hpi, np.hstack([inst.pi[k] * inst.H[k] for k in range(K)]))
    gidx = np.zeros(d, int)
    for g, idx in enumerate(inst.groups):
        gidx[idx] = g
    sig = np.array([[inst.Sig[k][i, i] for i in range(d)] for k in range(K)])     # diagonal noise assumed
    for k in range(K):
        assert np.allclose(inst.Sig[k], np.diag(np.diag(inst.Sig[k]))), "block-diagonal (diagonal) noise assumed"
    ASA = A @ S @ A.T
    SA = S @ A.T
    return A, Tst, gidx, sig, ASA, SA


def risk_batch(inst, S, pre, N):
    """N: (B, K, G) cumulative steps -> (B,) Bayes risks."""
    A, Tst, gidx, sig, ASA, SA = pre
    K, d = inst.K, inst.d
    B = N.shape[0]
    lam = (N[:, :, gidx] / sig[None]).reshape(B, K * d)          # precision per Theta-coordinate observation
    r = np.sqrt(lam)
    M = np.eye(K * d)[None] + r[:, :, None] * ASA[None] * r[:, None, :]
    X = np.linalg.solve(M, (r[:, :, None] * SA.T[None]))           # (B, Kd, Kd): M^{-1} L^{1/2} A S
    Cov = S[None] - np.einsum("ij,bjk->bik", SA * 1.0, r[:, :, None] * X)
    W = Tst @ Cov @ Tst.T if False else np.einsum("ij,bjk,lk->bil", Tst, Cov, Tst)
    return 0.5 * np.einsum("ij,bji->b", inst.Hpi, W)


def lb_curves(inst, S, alloc, T=40, nmc=20000, seed=3001, **kw):
    laws = [step_law(inst, k, alloc, **kw) for k in range(inst.K)]
    abar = np.array([sum(p * n for p, n in L) for L in laws])     # (K, G) expected steps per round
    pre = setup(inst, S)
    ts = np.arange(T + 1)
    jensen = risk_batch(inst, S, pre, ts[:, None, None] * abar[None])
    rng = np.random.default_rng(seed)
    N = np.zeros((nmc, inst.K, inst.G))
    exact = [risk_batch(inst, S, pre, N).mean()]
    se = [0.0]
    for t in range(1, T + 1):
        for k, L in enumerate(laws):
            pr = np.array([p for p, _ in L]); nv = np.array([n for _, n in L])
            idx = rng.choice(len(L), size=nmc, p=pr / pr.sum())
            N[:, k, :] += nv[idx]
        rr = risk_batch(inst, S, pre, N)
        exact.append(rr.mean()); se.append(rr.std() / np.sqrt(nmc))
    return np.array(jensen), np.array(exact), np.array(se), abar


def asym_const(inst, abar):
    """lim_T T * LB(T) = 1/2 sum_{k,g} pi_k^2 sum_{i in g} Sigma_k,ii (H_pi^{-1}... in b-units): computed in
    gradient-offset units b_k = H_k theta_k: 1/2 tr(H_pi^{-1} Cov(b_pi)), Cov(b_pi) per coordinate
    sum_k pi_k^2 Sigma_k,ii / abar_{k,g(i)}."""
    Hinv = np.linalg.inv(inst.Hpi)
    tot = 0.0
    for g, idx in enumerate(inst.groups):
        for i in idx:
            v = sum(inst.pi[k] ** 2 * inst.Sig[k][i, i] / abar[k, g] for k in range(inst.K) if abar[k, g] > 0)
            tot += 0.5 * Hinv[i, i] * v
    return tot


if __name__ == "__main__":
    log("prover-2 C4d-1: Bayes lower bound (memory information structure), prover-3's T=40 instances. "
        "LB(t) exact = MC over participation (seed 3001, 20000 draws); Jensen = closed form with E N(t).")
    log("metric = mean over t in {25,30,35,40}, as in prover-3's T=40 tables.")
    res = {}
    for name in ["X", "H", "S1", "ADV3", "ADV03"]:
        if name in ("X", "H", "S1"):
            inst, STT, t2, s2 = re_instance_h(name, 0.6)
        else:
            inst, STT, t2, s2 = adv_instance(3.0 if name == "ADV3" else 0.3, 0.3)
        for alloc, kw, tag in [("cover", {}, "COVER-alloc"), ("top", {}, "top-alloc"),
                               ("ts", dict(lam=0.5), "ts(0.5)"), ("ts", dict(lam=0.25), "ts(0.25)"),
                               ("ts", dict(lam=0.1), "ts(0.1)")]:
            t0 = time.time()
            jen, ex, se, abar = lb_curves(inst, STT, alloc, **kw)
            m = lambda v: v[[25, 30, 35, 40]].mean()
            res[(name, tag)] = dict(jensen=m(jen), exact=m(ex), se=m(se), F0=ex[0], ex40=ex[40],
                                    asym=asym_const(inst, abar) if (abar > 0).all() else np.inf)
            log(f"{name:5s} {tag:12s} LB(t=0)={ex[0]:.5f}  LB_exact[25..40]={m(ex):.6f} (se {m(se):.1e})  "
                f"LB_Jensen={m(jen):.6f}  LB_exact(40)={ex[40]:.6f}  lim T*LB={res[(name, tag)]['asym']:.5f}  "
                f"abar(k,g)={np.round(abar, 3).tolist()} ({time.time() - t0:.0f}s)")
    json.dump({f"{a}|{b}": v for (a, b), v in res.items()}, open(os.path.join(HERE, "c4d_lb.json"), "w"), indent=1)
