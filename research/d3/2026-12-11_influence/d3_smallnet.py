"""D3 (2026-12-11): anti-consensus guard (COVER+AG) on the small net. Doc: COVER_AG.md; Lean: Audit/D3Guard.lean.

Harness = research/d1/2026-12-11_stability/sc_smallnet.py (repo small net, COVER allocation, FedNova-pi with
tau_eff = pi @ TAU, per-layer 2 x median clip, rtr2-r0 trust region, server heavy ball (1.0, 0.5) as GPT-2 SAFE2).
Arms:
  SAFE2   deployed COVER server step (COVER-rtr2-r0-clip)
  AG      SAFE2 + anti-consensus guard: after the clip, each reporter's clipped report y_k (all layers concatenated) is
          tested against r_k = sum_{j != k} w_j y_j (unguarded); if <y_k, r_k> < 0 the component along r_k is removed.
  AG<c>   tolerant guard: fires only if cos(y_k, r_k) < -c (then the same full projection). AG = AG0.
Attacks by client 4 (the weakest device; it trains honestly, then replaces its report before the clip):
  none    no attack
  flip    sign-flipped report (-y)
  ipm     clip-aware inner-product manipulation: -c x (w-mean of the other reporters' raw reports), per layer, with norm
          0.95 x KAPPA x median of the honest reports' norms (passes the clip); omniscient attacker
  target  fixed random unit direction per layer (seeded by seed + 777), norm 3 x its honest report norm (as R4)
Per run: F = mean test xent of the last 4 evals (every 5 rounds), plain and PP2, over all clients (F_*) and over the
honest clients 0-3 (H_*); blow-up = non-finite or any eval uniform xent > start + 1.0; fire = fraction of
(round, reporter) pairs where the guard fired (AG), fire4 = same for client 4 only.
usage: python d3_smallnet.py SEED0 NSEEDS OUT.jsonl WORLD[,WORLD] ATTACK[,ATTACK] [ARM,ARM]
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
ATT = 4
HONEST = [0, 1, 2, 3]


def rtr_accept(un, ref, c):
    cap = c * ref
    if un <= cap:
        return un, False
    return max(cap * cap / un, ref), True


def guard_round(ys, w, c0=0.0):
    """ys: list (reporters) of lists (layers) of arrays. Returns guarded ys and per-reporter fired flags."""
    flat = [np.concatenate([x.ravel() for x in y]) for y in ys]
    D = sum(wk * f for wk, f in zip(w, flat))
    out, fired = [], []
    for wk, y, f in zip(w, ys, flat):
        r = D - wk * f
        ip, rn2 = float(f @ r), float(r @ r)
        if rn2 > 0 and ip < -c0 * np.sqrt(rn2) * float(np.linalg.norm(f)):
            a = ip / rn2
            sizes = [x.size for x in y]
            rs = np.split(r, np.cumsum(sizes)[:-1])
            out.append([x - a * rl.reshape(x.shape) for x, rl in zip(y, rs)])
            fired.append(True)
        else:
            out.append(y); fired.append(False)
    return out, fired


def run(world, arm, seed, attack="none", T=200, lr0=0.15, decay=60.0, eval_every=5):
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
    num = [lr0 * s.copy() for s in S]; den = lr0
    trng = np.random.default_rng(seed + 777)
    tdir = []
    for s in S:
        d = trng.standard_normal(s.shape); tdir.append(d / np.linalg.norm(d))
    hist_u = []
    nfire = npairs = nfire4 = npairs4 = 0
    x_start = float(np.mean([sm.xent(core.weights(S), *test[k]) for k in range(K)]))
    evals = {"plain": [], "PP2": []}
    hev = {"plain": [], "PP2": []}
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
            if attack != "none" and ATT in reps:
                honest = [k for k in ks if k != ATT]
                y = reps[ATT]
                if attack == "flip":
                    reps[ATT] = [-x for x in y]
                elif attack == "target":
                    reps[ATT] = [3.0 * np.linalg.norm(x) * d for x, d in zip(y, tdir)]
                elif attack == "ipm" and honest:
                    new = []
                    for l in range(L):
                        m = sum(reps[k][l] for k in honest) / len(honest)
                        med = float(np.median([np.linalg.norm(reps[k][l]) for k in honest]))
                        nm = np.linalg.norm(m)
                        new.append(-(0.95 * KAPPA * med / nm) * m if nm > 0 else np.zeros_like(m))
                    reps[ATT] = new
            w = np.array([pi[k] for k in ks]); w = w / w.sum()
            ysl = []
            rep_min2 = 0.0
            clipped = {k: [None] * L for k in ks}
            for l in range(L):
                ys = [reps[k][l] for k in ks]
                nr = np.array([np.linalg.norm(y) for y in ys])
                cap = KAPPA * float(np.median(nr))
                ys = [y * min(1.0, cap / max(n_, 1e-30)) for y, n_ in zip(ys, nr)]
                rep_min2 += min(float(np.linalg.norm(y)) ** 2 for y in ys)
                for k, y in zip(ks, ys):
                    y = np.asarray(y, dtype=float)
                    clipped[k][l] = y if y.shape == S[l].shape else np.full(S[l].shape, float(y))  # local() may return 0.0
            ysl = [clipped[k] for k in ks]
            if arm.startswith("AG") and len(ks) > 1:
                ysl, fired = guard_round(ysl, w, float(arm[2:]) if len(arm) > 2 else 0.0)
                nfire += sum(fired); npairs += len(ks)
                if ATT in ks:
                    nfire4 += fired[ks.index(ATT)]; npairs4 += 1
            nb = []
            for l in range(L):
                gl = sum(wk * y[l] for wk, y in zip(w, ysl))
                nb.append(beta * buf[l] - lr * tau_eff * gl)
            un = eta_s * float(np.sqrt(sum(float((x ** 2).sum()) for x in nb)))
            f = 1.0
            ref = float(np.median(hist_u[-TR_WIN:])) if hist_u else eta_s * lr * tau_eff * rep_min2 ** 0.5
            capped = False
            if ref > 0 and un > 0:
                acc, capped = rtr_accept(un, ref, TR_C)
                if capped:
                    f = acc / un
            hist_u.append(ref if capped else un)
            for l in range(L):
                buf[l] = f * nb[l]
                S[l] = S[l] + eta_s * buf[l]
        if not all(np.all(np.isfinite(s)) for s in S):
            dead = True
            break
        es = lr0 / (1 + (t + 1) / decay) * (t + 2) ** 2
        num = [num[l] + es * S[l] for l in range(L)]; den += es
        if t % eval_every == eval_every - 1:
            for d, SS in (("plain", S), ("PP2", [num[l] / den for l in range(L)])):
                Ws = core.weights(SS)
                with np.errstate(all="ignore"):
                    xs = [sm.xent(Ws, *test[k]) for k in range(K)]
                evals[d].append(float(np.mean(xs)))
                hev[d].append(float(np.mean([xs[k] for k in HONEST])))
    out = dict(world=world, arm=arm, seed=seed, attack=attack, x0=x_start,
               fire=(nfire / npairs if npairs else 0.0), fire4=(nfire4 / npairs4 if npairs4 else 0.0))
    for d in ("plain", "PP2"):
        xs = np.array(evals[d]) if evals[d] else np.array([np.inf])
        hs = np.array(hev[d]) if hev[d] else np.array([np.inf])
        fin = (not dead) and np.all(np.isfinite(xs))
        out[f"F_{d}"] = float(xs[-4:].mean()) if fin else None
        out[f"H_{d}"] = float(hs[-4:].mean()) if fin else None
        out[f"blow_{d}"] = bool((not fin) or (xs > x_start + 1.0).any())
    return out


def _job(a):
    return run(a[0], a[1], a[2], attack=a[3])


if __name__ == "__main__":
    s0, ns, outp = int(sys.argv[1]), int(sys.argv[2]), sys.argv[3]
    worlds = sys.argv[4].split(",")
    attacks = sys.argv[5].split(",")
    arms = sys.argv[6].split(",") if len(sys.argv) > 6 else ["SAFE2", "AG"]
    jobs = [(wd, a, s, at) for wd in worlds for at in attacks for s in range(s0, s0 + ns) for a in arms]
    procs = int(os.environ.get("PROCS", "6"))
    with Pool(procs) as p, open(outp, "a") as fo:
        for r in p.imap_unordered(_job, jobs):
            fo.write(json.dumps(r) + "\n"); fo.flush()
    print("done", len(jobs))
