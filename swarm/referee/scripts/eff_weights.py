"""Exact effective aggregation weights E[1{k in R_l} / |R_l|] and E[a_k | report] for fedlora.py as coded.
Enumerates independent per-client report events (presence p_k, crash q_k with floor(f*a), stochastic rounding)."""
import itertools, numpy as np
TAU = np.array([40, 20, 10, 4, 2]); P = np.array([1, .9, .8, .6, .5]); Q = np.array([0, .05, .1, .3, .3])
RHO = 0.7035458360522266

def step_dist(k, cover):
    s = TAU[k]
    if k < 3 or not cover:
        base = {s: 1.0}
    else:
        x = RHO * s; lo = int(np.floor(x)); fr = x - lo
        base = {lo: 1 - fr, lo + 1: fr}
    out = {}
    for a, pa in base.items():           # no crash
        out[a] = out.get(a, 0) + pa * (1 - Q[k])
        for j in range(a):                # crash: floor(f*a)=j w.p. 1/a
            out[j] = out.get(j, 0) + pa * Q[k] / a
    out.pop(0, None)
    return {a: P[k] * v for a, v in out.items()}   # unnormalised: P(report with a steps)

for cover in (True, False):
    d = [step_dist(k, cover) for k in range(5)]
    rep = np.array([sum(x.values()) for x in d])
    for blk, members in (("top", range(5)), ("lower", range(5) if cover else range(3))):
        members = list(members)
        w = np.zeros(5); en = 0
        for z in itertools.product([0, 1], repeat=len(members)):
            pr = np.prod([rep[k] if zi else 1 - rep[k] for k, zi in zip(members, z)])
            n = sum(z)
            if n == 0: en += pr; continue
            for k, zi in zip(members, z):
                if zi: w[k] += pr / n
        print(f"{'COVER' if cover else 'top-only'} {blk:5s} P(report)={np.round(rep,4)}  E[w_k]={np.round(w,4)} sum={w.sum():.4f} P(empty)={en:.2e}")
    for k in (3, 4):
        tot = sum(d[k].values()); ea = sum(a * v for a, v in d[k].items()) / tot
        print(f"   client {k}: P(report)={tot:.4f}  steps|report dist={ {a: round(v/tot,4) for a,v in sorted(d[k].items())} }  E[a|rep]={ea:.3f}  amplification tau_eff/a: {15.2/ea:.2f} (E[15.2/a]={sum(15.2/a*v for a,v in d[k].items())/tot:.2f})")
