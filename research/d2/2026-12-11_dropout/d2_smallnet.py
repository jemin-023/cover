"""D2 (2026-12-11): dropout and churn on the small net. Doc: COVER_NF.md; Lean: Audit/D2NoiseFloor.lean.

Harness = research/d1/2026-12-11_stability/sc_smallnet.py (repo small net, COVER allocation, FedNova-pi with
tau_eff = pi @ TAU, per-layer 2 x median clip, rtr2-r0 trust region, server heavy ball (1.0, 0.5) as GPT-2 SAFE2).
Dropout scenarios (T = 200; event at round 75 = 15/40 of the run, as DR1's round 15 of 40):
  X   base world schedule (availability AVAIL, mid-round crashes MIDDROP)
  CH  churn: every client available 0.5, crash 0.3 (DR1 CH)
  DM  mass departure: clients 0-2 leave for good at round 75 (DR1 DM)
  S8  clients 0-2 out rounds 75-115 (DR1 S8, 8/40 rounds)
  D0  client 0 leaves for good at round 75
  RJ  client 0 out rounds 75-125, then rejoins
Arms:
  SAFE2   deployed COVER server step (COVER-rtr2-r0-clip)
  NF      SAFE2 + noise-floor step (COVER+NF): the round's aggregated per-step report D (after clip) is multiplied by
          c = max(0, 1 - N / ||D||^2), N = sum_k w_k^2 kappa_k^2 v_k / a_k  (v_k = client k's per-step minibatch-noise
          energy at its first step, a_k = local steps done, kappa_k = its clip factor, w_k = renormalised pi).
          N is a sum of per-client scalars, so it is SecAgg-compatible (one extra scalar in the masked sum).
  PM      SAFE2 with the step scaled by the reporters' pi-mass (DR1 ~pm, dropped there; reference only)
  HOLD1   SAFE2 with no gradient step in rounds with <= 1 reporter (DR1 hold1; reference only)
Per run: F = mean pi-uniform test xent of the last 4 evals (every 5 rounds), plain and PP2; blow-up = non-finite or
any eval xent > start + 1.0; spike = max over evals after round 75 (or all evals in CH/X) of xent minus the running
min before it (plain); cmean = mean c over rounds (NF).
usage: python d2_smallnet.py SEED0 NSEEDS OUT.jsonl WORLD SCEN[,SCEN] ARM[,ARM] [LRX]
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
EV = 75


def rtr_accept(un, ref, c):
    cap = c * ref
    if un <= cap:
        return un, False
    return max(cap * cap / un, ref), True


def make_schedule(seed, T, outage, depart, scen):
    if scen == "CH":
        sm.AVAIL = np.full(sm.K, 0.5); sm.MIDDROP = np.full(sm.K, 0.3)
    present, drop, frac = sm.schedule(seed, T, outage, depart)
    if scen == "DM":
        present[EV:, 0:3] = False
    elif scen == "S8":
        present[EV:EV + 40, 0:3] = False
    elif scen == "D0":
        present[EV:, 0] = False
    elif scen == "RJ":
        present[EV:EV + 50, 0] = False
    return present, drop, frac


def run(world, scen, arm, seed, lrx=1.0, T=200, lr0=0.15, decay=60.0, eval_every=5):
    outage, depart = dfc.setup_world(world)
    sm.PI = np.full(sm.K, 1 / sm.K)
    pi = sm.PI
    W0, train, test, _ = sm.make_world(seed)
    rng = np.random.default_rng(seed + 11)
    U, V = sm.core_bases(W0, train, rng)
    core = sm.Core(W0, U, V)
    L, K = sm.L, sm.K
    S = [np.zeros((U[l].shape[1], V[l].shape[1])) for l in range(L)]
    present, drop, frac = make_schedule(seed, T, outage, depart, scen)
    tau_eff = float(pi @ sm.TAU)
    alloc = [max(1, sm.TAU[k] // 2) if (sm.LOWEST[k] > 0 and k not in h.MEMBOUND) else sm.TAU[k] for k in range(K)]
    eta_s, beta = HP
    buf = [np.zeros_like(s) for s in S]
    lr0 = lr0 * lrx
    num = [lr0 * s.copy() for s in S]; den = lr0
    hist_u, cs_all, s2_mem = [], [], None
    x_start = float(np.mean([sm.xent(core.weights(S), *test[k]) for k in range(K)]))
    evals = {"plain": [], "PP2": []}
    dead = False
    for t in range(T):
        lr = lr0 / (1 + t / decay)
        reps, s2s, acts = {}, {}, {}
        for k in range(K):
            if not present[t, k]:
                continue
            steps, low = sm.TAU[k], sm.LOWEST[k]
            if sm.LOWEST[k] > 0 and k not in h.MEMBOUND:
                steps, low = max(1, steps // 2), 0
            if drop[t, k]:
                steps = int(frac[t, k] * steps)
                if steps == 0 or arm == "DROPC":
                    continue
            reps[k], _, s2s[k] = dfc.local(core, S, k, steps, lr, train, rng, None, low)
            acts[k] = steps
            if arm in ("PW", "PWH", "FPW") and steps < alloc[k]:     # plan-normalised partial work: Delta / (lr * alloc)
                reps[k] = {l: y * (steps / alloc[k]) for l, y in reps[k].items()}
            if arm.startswith("PWA") and steps < alloc[k]:     # PWA<alpha>: normalise by max(a, alpha * alloc)
                al = float(arm[3:]) * alloc[k]
                reps[k] = {l: y * (steps / max(steps, al)) for l, y in reps[k].items()}
        if reps:
            ks = sorted(reps)
            w = np.array([pi[k] for k in ks]); mass = float(w.sum()); w = w / mass
            g, rep_min2, noise, sq = [], 0.0, 0.0, 0.0
            for l in range(L):
                kl = [i for i, k in enumerate(ks) if l in reps[k]]
                ys = [reps[ks[i]][l] for i in kl]
                nr = np.array([np.linalg.norm(y) for y in ys])
                cap = KAPPA * float(np.median(nr))
                kap = [min(1.0, cap / max(n_, 1e-30)) for n_ in nr]
                ys = [y * kp for y, kp in zip(ys, kap)]
                rep_min2 += min(float(np.linalg.norm(y)) ** 2 for y in ys)
                wl = w[kl] / w[kl].sum()
                g.append(sum(wk * y for wk, y in zip(wl, ys)))
                sq += sum(wk * float((y ** 2).sum()) for wk, y in zip(wl, ys))
                noise += sum(wk ** 2 * kp ** 2 * s2s[ks[i]][l] * reps[ks[i]][l].size / acts[ks[i]]
                             for wk, kp, i in zip(wl, kap, kl))
            c = 1.0
            d2 = sum(float((x ** 2).sum()) for x in g)
            # reference noise of a complete round: pooled per-step noise energy vbar over the allocated step counts
            vbar = sum(wk * sum(s2s[k][l] * reps[k][l].size for l in reps[k]) for wk, k in zip(w, ks))
            nref = vbar * float(sum(pi[j] ** 2 / alloc[j] for j in range(K)))
            if arm == "NF":
                c = max(0.0, 1.0 - noise / d2) if d2 > 0 else 0.0
            elif arm == "WF":                                    # ratio of Wiener factors, decrease-only
                c = min(1.0, max(0.0, 1.0 - (noise - nref) / d2)) if d2 > 0 else 0.0
            elif arm == "NB":                                    # noise budget: c^2 N <= N_ref
                c = min(1.0, float(np.sqrt(nref / noise))) if noise > 0 else 1.0
            elif arm in ("FPC", "FPW"):                          # finite-population sampling-variance shrink
                sw2 = float((w ** 2).sum())
                if len(ks) >= 2:
                    s2_mem = max(0.0, sq - d2) / (1.0 - sw2)
                var = (1.0 - mass) * sw2 * s2_mem if s2_mem is not None else 0.0
                c = max(0.0, 1.0 - var / d2) if d2 > 0 else 0.0
            elif arm == "PM":
                c = mass
            elif arm in ("HOLD1", "PWH") and len(ks) <= 1:
                c = 0.0
            cs_all.append(c)
            nb = [beta * buf[l] - lr * tau_eff * c * g[l] for l in range(L)]
            un = eta_s * float(np.sqrt(sum(float((x ** 2).sum()) for x in nb)))
            f = 1.0
            ref = float(np.median(hist_u[-TR_WIN:])) if hist_u else eta_s * lr * tau_eff * rep_min2 ** 0.5
            capped = False
            if ref > 0 and un > 0:
                acc, capped = rtr_accept(un, ref, TR_C)
                if capped:
                    f = acc / un
            if un > 0:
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
                    evals[d].append(float(np.mean([sm.xent(Ws, *test[k]) for k in range(K)])))
    out = dict(world=world, scen=scen, arm=arm, seed=seed, lrx=lrx, x0=x_start,
               cmean=float(np.mean(cs_all)) if cs_all else None)
    for d in ("plain", "PP2"):
        xs = np.array(evals[d]) if evals[d] else np.array([np.inf])
        fin = (not dead) and np.all(np.isfinite(xs))
        out[f"F_{d}"] = float(xs[-4:].mean()) if fin else None
        out[f"blow_{d}"] = bool((not fin) or (xs > x_start + 1.0).any())
    xp = np.array(evals["plain"])
    if not dead and len(xp) and np.all(np.isfinite(xp)):
        e0 = 0 if scen in ("X", "CH") else EV // eval_every
        runmin = np.minimum.accumulate(xp)
        out["spike"] = float(max(0.0, max(xp[i] - runmin[i - 1] for i in range(max(1, e0), len(xp)))))
    else:
        out["spike"] = None
    return out


def _job(a):
    return run(*a)


if __name__ == "__main__":
    s0, ns, outp = int(sys.argv[1]), int(sys.argv[2]), sys.argv[3]
    world = sys.argv[4]
    scens = sys.argv[5].split(",")
    arms = sys.argv[6].split(",")
    lrx = float(sys.argv[7]) if len(sys.argv) > 7 else 1.0
    jobs = [(world, sc, a, s, lrx) for sc in scens for s in range(s0, s0 + ns) for a in arms]
    procs = int(os.environ.get("PROCS", "6"))
    with Pool(procs) as p, open(outp, "a") as fo:
        for r in p.imap_unordered(_job, jobs):
            fo.write(json.dumps(r) + "\n"); fo.flush()
    print("done", len(jobs))
