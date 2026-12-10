"""D1 (2026-12-11): bounce-back step control (COVER+SC) on the small net. Doc: COVER_SC.md; Lean: Audit/D1Bounce.lean.

Small net, worlds and local solver are the repo's (code/smallnet.py, code/harness.py, code/kill/dfc_smallnet.local).
Arms (all: COVER allocation = weak clients run s//2 full-depth steps, FedNova-pi aggregation with tau_eff = pi @ TAU,
server heavy ball (eta_s, beta) = (1.0, 0.5) as GPT-2 SAFE2, no tuning):
  CLIP     COVER-clip: per layer, each report capped at 2 x the round's median report norm (fedlora.clip_reports).
  SAFE2    + robust trust region rtr2-r0 (dc_arms.sg_step logic, global over layers; round-0 reference from the
           per-layer minimum clipped report norm).
  SAFE2SC  + bounce-back step control: the server keeps m (start 1). When round t+1 has reporters, its aggregated
           clipped report g (gradient direction, all layers) is compared with the last applied server step u_t:
           cos(g, u_t) > C0 => m <- max(M_MIN, GAMMA m). Decrease-only. The server step is eta_s * m (like a warm-up
           factor in sg_step, so the rtr history also shrinks with m).
  SAFE2SCR SAFE2SC plus recovery: cos(g, u_t) < -C0 (undershoot: the next gradient still points along the step) =>
           m <- min(1, m / sqrt(GAMMA)). Recovery factor 1/sqrt(GAMMA) <= 2 (Lean condition, COVER_SC.md SC6).
Stress: local lr0 multiplied by LRX (1 = the repo default 0.15; larger = mistuned / larger model surrogate).
Per run: F = mean pi-uniform test xent of the last 4 evals (every 5 rounds), plain and PP2 deployment; blow-up =
non-finite xent or any eval xent > xent at the start + 1.0; osc = std of the plain xent over the last 10 evals;
fires = number of SC decreases; m_final.
usage: python sc_smallnet.py SEED0 NSEEDS OUT.jsonl WORLD[,WORLD] LRX[,LRX] [ARM,ARM] [GAMMA C0 M_MIN]
"""
import os
import sys
import json
os.environ.setdefault("OMP_NUM_THREADS", "1")
os.environ.setdefault("OPENBLAS_NUM_THREADS", "1")
HERE = os.path.dirname(os.path.abspath(__file__))
CODE = os.path.join(HERE, "..", "..", "..", "code")
sys.path.insert(0, CODE)
sys.path.insert(0, os.path.join(CODE, "kill"))
from multiprocessing import Pool  # noqa: E402
import numpy as np  # noqa: E402
import smallnet as sm  # noqa: E402
import harness as h  # noqa: E402
import dfc_smallnet as dfc  # noqa: E402

KAPPA, TR_C, TR_WIN = 2.0, 2.0, 5
HP = (1.0, 0.5)
GAMMA, C0, M_MIN = 0.7, 0.1, 0.1


def rtr_accept(un, ref, c):
    cap = c * ref
    if un <= cap:
        return un, False
    return max(cap * cap / un, ref), True


def run(world, arm, seed, lrx=1.0, T=200, lr0=0.15, decay=60.0, eval_every=5, gamma=None, c0=None, m_min=None):
    gamma = GAMMA if gamma is None else gamma
    c0 = C0 if c0 is None else c0
    m_min = M_MIN if m_min is None else m_min
    outage, depart = dfc.setup_world(world)
    sm.PI = np.full(sm.K, 1 / sm.K)
    pi = sm.PI
    W0, train, test, _ = sm.make_world(seed)
    rng = np.random.default_rng(seed + 11)
    U, V = sm.core_bases(W0, train, rng)
    core = sm.Core(W0, U, V)
    L, K = sm.L, sm.K
    S = [np.zeros((U[l].shape[1], V[l].shape[1])) for l in range(L)]
    present, drop, frac = sm.schedule(seed, T, outage, depart)
    tau_eff = float(pi @ sm.TAU)
    eta_s, beta = HP
    buf = [np.zeros_like(s) for s in S]
    lr0 = lr0 * lrx
    num = [lr0 * s.copy() for s in S]; den = lr0
    rtr = arm in ("SAFE2", "SAFE2SC")
    sc = arm in ("SAFE2SC", "SAFE2SCR")
    rec = arm == "SAFE2SCR"
    hist_u, m, fires, u_last = [], 1.0, 0, None
    x_start = float(np.mean([sm.xent(core.weights(S), *test[k]) for k in range(K)]))
    evals = {"plain": [], "PP2": []}
    dead = False
    for t in range(T):
        lr = lr0 / (1 + t / decay)
        reps = {}
        for k in range(K):
            if not present[t, k]:
                continue
            steps, low = sm.TAU[k], sm.LOWEST[k]
            if sm.LOWEST[k] > 0 and k not in h.MEMBOUND:
                steps, low = max(1, steps // 2), 0
            if drop[t, k]:
                steps = int(frac[t, k] * steps)
                if steps == 0:
                    continue
            reps[k], _, _ = dfc.local(core, S, k, steps, lr, train, rng, None, low)
        if reps:
            ks = sorted(reps)
            w = np.array([pi[k] for k in ks]); w = w / w.sum()
            g, nb, rep_min2 = [], [], 0.0
            for l in range(L):
                ys = [reps[k][l] for k in ks]
                nr = np.array([np.linalg.norm(y) for y in ys])
                cap = KAPPA * float(np.median(nr))
                ys = [y * min(1.0, cap / max(n_, 1e-30)) for y, n_ in zip(ys, nr)]
                rep_min2 += min(float(np.linalg.norm(y)) ** 2 for y in ys)
                gl = sum(wk * y for wk, y in zip(w, ys))
                g.append(gl)
                nb.append(beta * buf[l] - lr * tau_eff * gl)
            if sc and u_last is not None:                       # bounce test: this round's report vs last step
                gv = np.concatenate([x.ravel() for x in g])
                ng, nu = np.linalg.norm(gv), np.linalg.norm(u_last)
                cs = float(gv @ u_last) / (ng * nu) if (ng > 0 and nu > 0) else 0.0
                if cs > c0:
                    m = max(m_min, gamma * m); fires += 1
                elif rec and cs < -c0:                          # SCR: undershoot round -> recover (cap 1)
                    m = min(1.0, m / np.sqrt(gamma))
            eta = eta_s * m
            un = eta * float(np.sqrt(sum(float((x ** 2).sum()) for x in nb)))
            f = 1.0
            if rtr:
                ref = float(np.median(hist_u[-TR_WIN:])) if hist_u else eta * lr * tau_eff * rep_min2 ** 0.5
                capped = False
                if ref > 0 and un > 0:
                    acc, capped = rtr_accept(un, ref, TR_C)
                    if capped:
                        f = acc / un
                hist_u.append(ref if capped else un)
            ul = []
            for l in range(L):
                buf[l] = f * nb[l]
                step = eta * buf[l]
                S[l] = S[l] + step
                ul.append(step.ravel())
            u_last = np.concatenate(ul)
        if not all(np.all(np.isfinite(s)) for s in S):
            dead = True
            break
        es = lr0 / (1 + (t + 1) / decay) * (t + 2) ** 2
        num = [num[l] + es * S[l] for l in range(L)]; den += es
        if t % eval_every == eval_every - 1:
            for d, SS in (("plain", S), ("PP2", [num[l] / den for l in range(L)])):
                Ws = core.weights(SS)
                with np.errstate(all="ignore"):
                    evals[d].append(float(np.mean([sm.xent(Ws, *test[k]) for k in range(K)])))
    out = dict(world=world, arm=arm, seed=seed, lrx=lrx, gamma=gamma, c0=c0, m_min=m_min, x0=x_start,
               fires=fires, m_final=m)
    for d in ("plain", "PP2"):
        xs = np.array(evals[d]) if evals[d] else np.array([np.inf])
        fin = (not dead) and np.all(np.isfinite(xs))
        out[f"F_{d}"] = float(xs[-4:].mean()) if fin else None
        out[f"blow_{d}"] = bool((not fin) or (xs > x_start + 1.0).any())
    xp = np.array(evals["plain"])
    out["osc"] = float(np.std(xp[-10:])) if (not dead and len(xp) >= 10 and np.all(np.isfinite(xp[-10:]))) else None
    return out


def _job(a):
    return run(*a[:4], gamma=a[4], c0=a[5], m_min=a[6])


if __name__ == "__main__":
    s0, ns, outp = int(sys.argv[1]), int(sys.argv[2]), sys.argv[3]
    worlds = sys.argv[4].split(",")
    lrxs = [float(x) for x in sys.argv[5].split(",")]
    arms = sys.argv[6].split(",") if len(sys.argv) > 6 else ["CLIP", "SAFE2", "SAFE2SC"]
    g, c, mm = (float(x) for x in sys.argv[7:10]) if len(sys.argv) > 9 else (GAMMA, C0, M_MIN)
    jobs = [(wd, a, s, x, g, c, mm) for wd in worlds for x in lrxs for s in range(s0, s0 + ns) for a in arms]
    procs = int(os.environ.get("PROCS", "6"))
    with Pool(procs) as p, open(outp, "a") as fo:
        for r in p.imap_unordered(_job, jobs):
            fo.write(json.dumps(r) + "\n"); fo.flush()
    print("done", len(jobs))
