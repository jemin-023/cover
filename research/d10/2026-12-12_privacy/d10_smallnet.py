"""D10 (2026-12-13): COVER-SA (secure count-bisection clip) and leakage of the two server views, small net.
Doc: COVER_SA.md; Lean: lean/Audit/D10SecureClip.lean; prereg: prereg_sa_smallnet.md.

Harness = research/d1/2026-12-11_stability/sc_smallnet.py SAFE2 (repo small net code/smallnet.py, world S2, COVER allocation:
weak clients max(1, s//2) full-depth steps; FedNova-pi aggregation tau_eff = pi @ TAU; per-layer 2 x median clip; rtr2-r0 trust
region; server heavy ball (1.0, 0.5); local lr0 0.15, decay 60; T = 200).
Arms:
  SAFE2   deployed COVER server step (COVER-rtr2-r0-clip): median and minimum of the per-client report norms read in the clear.
  SA      COVER-SA: the same algorithm, but the median (clip cap) and the minimum clipped norm (r0 reference) are obtained by
          bisection on anonymous counts c(x) = #{k : ||y_k|| <= x} (each a secure sum of indicator bits): bracket found by
          doubling from 1, then N_BIS halvings; the estimate is the bracket's upper end (Lean D10SecureClip.bis_orderstat).
          Clients clip themselves with the broadcast cap; the server only sums.
  FEDAVG  FedAvg-n: n-weighted raw deltas, weak clients top-only TAU steps, crashed clients dropped, server plain (1.0, 0.0).
Attacks (the server's two views; scored in the same run, every A_EVERY-th round for U, every round for D):
  per-client view  = client k's report y_k (COVER arms) or -raw delta (FedAvg), on the layers k reports (no SecAgg);
  SecAgg view      = the round's aggregate sum_k w_k clip(y_k) (COVER arms) or -sum_k w_k raw_k (FedAvg), same layers.
  U-shard  membership of client k's shard: members = 64 random samples of train[k], non-members = 64 samples of test[k]
           (same teacher, never trained on); score = mean over attacked rounds in which k reported of cos(view, g(x; S_t)),
           g = per-sample core gradient at the round's start point. AUC per client.
  U-batch  members = up to 32 distinct samples drawn in client k's minibatches this round, non-members as above; AUC per
           (client, attacked round), averaged per client.
  D-client domain inference: argmax_d cos(y_k, gbar_d(S_t)), gbar_d = mean gradient of 64 aux samples of test[d] (disjoint
           from the non-members); accuracy over (client, attacked round).
  D-diff   SecAgg differencing (participation regression): a_{t,d} = cos(aggregate_t, gbar_d(S_t)) over ALL rounds and layers;
           for k = 1..4: score_d = mean_{t: k reports} a_{t,d} - mean_{t: k absent} a_{t,d}; correct if argmax_d = k.
  G        global-model MIA: score = loss at S=0 (base) - loss at the final S; 200 train[k] vs 200 test[k]; AUC per client.
  D-agg    single-round SecAgg view: the attacker sees only (aggregate, R_t) and names d* = argmax_d cos(aggregate, gbar_d)
           for every reporter (any rule of the sum alone is the same for all reporters); accuracy over (reporter, round).
  single   fraction of (round, layer) cells with >= 1 reporter that have exactly one (the secure sum IS that report).
usage: python d10_smallnet.py SEED0 NSEEDS OUT.jsonl ARM[,ARM] [T]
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
N_BIS = 60
A_EVERY = 10
N_MEM, N_BMEM, N_AUX, N_G = 64, 32, 64, 200
WORLD = "S2"


# ---------------------------------------------------------------- secure order statistics (COVER-SA)
def sa_orderstat(norms, j, n_bis=N_BIS):
    """j-th smallest of `norms` from count queries only. Returns (estimate, number of count queries)."""
    cnt = lambda x: int(np.sum(norms <= x))           # one secure sum of indicator bits per call
    q = 0
    lo, hi = -1.0, 1.0                                # norms >= 0, so cnt(-1) = 0 < j
    while cnt(hi) < j:
        hi *= 2.0; q += 1
    q += 1
    for _ in range(n_bis):
        mid = 0.5 * (lo + hi)
        if not (lo < mid < hi):                        # float resolution reached
            break
        q += 1
        if cnt(mid) >= j:
            hi = mid
        else:
            lo = mid
    return hi, q


def sa_median(norms):
    k = len(norms)
    if k % 2 == 1:
        return sa_orderstat(norms, (k + 1) // 2)
    a, qa = sa_orderstat(norms, k // 2)
    b, qb = sa_orderstat(norms, k // 2 + 1)
    return 0.5 * (a + b), qa + qb


def auc(pos, neg):
    """Mann-Whitney AUC (ties 1/2)."""
    pos, neg = np.asarray(pos, float), np.asarray(neg, float)
    if len(pos) == 0 or len(neg) == 0:
        return None
    allv = np.concatenate([pos, neg])
    order = allv.argsort(kind="mergesort")
    ranks = np.empty(len(allv))
    sv = allv[order]
    i = 0
    while i < len(sv):
        j = i
        while j + 1 < len(sv) and sv[j + 1] == sv[i]:
            j += 1
        ranks[order[i:j + 1]] = 0.5 * (i + j) + 1
        i = j + 1
    return float((ranks[:len(pos)].sum() - len(pos) * (len(pos) + 1) / 2) / (len(pos) * len(neg)))


# ---------------------------------------------------------------- per-sample core gradients
def per_sample_core_grads(core, S, X, y):
    """list over layers of (n, r, r) per-sample core gradients U^T (dz_i a_i^T) V (no 1/n)."""
    Ws = core.weights(S)
    acts, pre = sm.forward(Ws, X)
    z = acts[-1] - acts[-1].max(1, keepdims=True)
    p = np.exp(z); p /= p.sum(1, keepdims=True)
    dz = p.copy(); dz[np.arange(len(y)), y] -= 1
    out = [None] * sm.L
    for l in range(sm.L - 1, -1, -1):
        out[l] = np.einsum("ir,is->irs", dz @ core.U[l], acts[l] @ core.V[l])
        if l > 0:
            dz = (dz @ Ws[l]) * (pre[l - 1] > 0)
    return out


def flat_layers(vs, layers):
    return np.concatenate([np.asarray(vs[l]).ravel() for l in layers])


def cosv(a, B):
    """cos between vector a and each row of B"""
    na = np.linalg.norm(a)
    nb = np.linalg.norm(B, axis=1)
    return (B @ a) / np.maximum(na * nb, 1e-30)


# ---------------------------------------------------------------- run
def run(arm, seed, T=200, lr0=0.15, decay=60.0, eval_every=5, attack=True):
    outage, depart = dfc.setup_world(WORLD)
    sm.PI = np.full(sm.K, 1 / sm.K)
    pi = sm.PI
    W0, train, test, _ = sm.make_world(seed)
    rng = np.random.default_rng(seed + 11)
    U, V = sm.core_bases(W0, train, rng)
    core = sm.Core(W0, U, V)
    L, K = sm.L, sm.K
    S = [np.zeros((U[l].shape[1], V[l].shape[1])) for l in range(L)]
    S0 = [s.copy() for s in S]
    present, drop, frac = sm.schedule(seed, T, outage, depart)
    tau_eff = float(pi @ sm.TAU)
    fed = arm == "FEDAVG"
    eta_s, beta = (1.0, 0.0) if fed else (1.0, 0.5)
    buf = [np.zeros_like(s) for s in S]
    hist_u = []
    x_start = float(np.mean([sm.xent(core.weights(S), *test[k]) for k in range(K)]))
    evals = []
    dead = False
    # attack candidates (separate RNG: training draws are untouched)
    arng = np.random.default_rng([seed, 99])
    mem = [arng.choice(len(train[k][1]), N_MEM, replace=False) for k in range(K)]
    non = [arng.choice(1000, N_MEM, replace=False) for k in range(K)]          # test[k][:1000]
    aux = [(test[d][0][1000:1000 + N_AUX], test[d][1][1000:1000 + N_AUX]) for d in range(K)]
    sh_sc = {v: [[[] for _ in range(N_MEM)] for _ in range(K)] for v in ("pc", "agg")}   # per candidate round scores
    sh_sn = {v: [[[] for _ in range(N_MEM)] for _ in range(K)] for v in ("pc", "agg")}
    b_auc = {v: [[] for _ in range(K)] for v in ("pc", "agg")}
    dom_hits, dom_n, dagg_hits, dagg_n = 0, 0, 0, 0
    a_td, pres = [], []
    n_single, n_rounds = 0, 0
    sa_dev, sa_q = 0.0, 0
    for t in range(T):
        lr = lr0 / (1 + t / decay)
        reps, used, lows, stp = {}, {}, {}, {}
        St = [s.copy() for s in S]
        for k in range(K):
            if not present[t, k]:
                continue
            if fed:
                steps, low = int(sm.TAU[k]), sm.LOWEST[k]
            else:
                steps, low = sm.TAU[k], sm.LOWEST[k]
                if sm.LOWEST[k] > 0 and k not in h.MEMBOUND:
                    steps, low = max(1, steps // 2), 0
            if drop[t, k]:
                steps = int(frac[t, k] * steps)
                if steps == 0 or fed:
                    continue
            rec = []

            def sampler(kk, rec=rec):
                idx = rng.integers(0, len(train[kk][1]), sm.BATCH)
                rec.append(idx)
                return idx
            reps[k], _, _ = dfc.local(core, S, k, steps, lr, train, rng, None, low, sampler=sampler)
            used[k], lows[k], stp[k] = np.unique(np.concatenate(rec)), low, steps
        if not reps:
            agg = None
        else:
            ks = sorted(reps)
            for l in range(L):
                nl = sum(1 for k in ks if l in reps[k])
                n_rounds += nl > 0
                n_single += nl == 1
            w = np.array([pi[k] for k in ks]); w = w / w.sum()
            if fed:                                    # FedAvg-n: S += sum_k w_k raw_k, raw_k = -lr * steps_k * y_k
                agg, pcv = {}, {}
                for k in ks:
                    pcv[k] = {l: stp[k] * reps[k][l] for l in reps[k]}       # = -raw_k / lr (gradient sign)
                for l in range(L):
                    kl = [k for k in ks if l in reps[k]]
                    if not kl:
                        continue
                    wl = sm.N_TRAIN[kl] / sm.N_TRAIN[kl].sum()
                    view = sum(wk * pcv[k][l] for wk, k in zip(wl, kl))
                    S[l] = S[l] - lr * view
                    agg[l] = view
            else:
                nb, rep_min2, clipped = [], 0.0, {k: {} for k in ks}
                for l in range(L):
                    ys = [reps[k][l] for k in ks]
                    nr = np.array([np.linalg.norm(y) for y in ys])
                    if arm == "SA":
                        med, q = sa_median(nr)
                        sa_q += q
                        sa_dev = max(sa_dev, abs(med - float(np.median(nr))) / max(float(np.median(nr)), 1e-300))
                    else:
                        med = float(np.median(nr))
                    cap = KAPPA * med
                    ys = [y * min(1.0, cap / max(n_, 1e-30)) for y, n_ in zip(ys, nr)]
                    for k, y in zip(ks, ys):
                        clipped[k][l] = y
                    cn = np.array([np.linalg.norm(y) for y in ys])
                    if arm == "SA":
                        mn, q = sa_orderstat(cn, 1)
                        sa_q += q
                        sa_dev = max(sa_dev, abs(mn - float(cn.min())) / max(float(cn.min()), 1e-300))
                        rep_min2 += mn ** 2
                    else:
                        rep_min2 += float(cn.min()) ** 2
                    gl = sum(wk * y for wk, y in zip(w, ys))
                    nb.append(beta * buf[l] - lr * tau_eff * gl)
                eta = eta_s
                un = eta * float(np.sqrt(sum(float((x ** 2).sum()) for x in nb)))
                f = 1.0
                ref = float(np.median(hist_u[-TR_WIN:])) if hist_u else eta * lr * tau_eff * rep_min2 ** 0.5
                capped = False
                if ref > 0 and un > 0 and un > TR_C * ref:
                    capped = True
                    f = max((TR_C * ref) ** 2 / un, ref) / un
                hist_u.append(ref if capped else un)
                for l in range(L):
                    buf[l] = f * nb[l]
                    S[l] = S[l] + eta * buf[l]
                agg = {l: sum(wk * clipped[k][l] for wk, k in zip(w, ks)) for l in range(L)}
                pcv = {k: dict(reps[k]) for k in ks}
            # ---- attacks at S_t (the round's start point): S was just updated, so use the saved start point
            if attack:
                gbar = []
                for d in range(K):
                    gs = per_sample_core_grads(core, St, *aux[d])
                    gbar.append([g.mean(0) for g in gs])
                allL = list(range(L))
                av = flat_layers(agg, [l for l in allL if l in agg])
                a_td.append([float(cosv(av, flat_layers(gbar[d], [l for l in allL if l in agg])[None])[0]) for d in range(K)])
                pres.append([k in reps for k in range(K)])
                pred = int(np.argmax(a_td[-1]))                 # symmetric rule: sees only the aggregate and R_t
                dagg_hits += sum(int(pred == k) for k in ks); dagg_n += len(ks)
                if t % A_EVERY == 0:
                    for k in ks:
                        lay = sorted(pcv[k])
                        if True:
                            cd = [float(cosv(flat_layers(pcv[k], lay), flat_layers(gbar[d], lay)[None])[0]) for d in range(K)]
                            dom_hits += int(np.argmax(cd) == k); dom_n += 1
                        Xm, ym = train[k][0][mem[k]], train[k][1][mem[k]]
                        Xn, yn = test[k][0][non[k]], test[k][1][non[k]]
                        bm = used[k][np.random.default_rng([seed, t, k, 98]).permutation(len(used[k]))[:N_BMEM]]
                        Xb, yb = train[k][0][bm], train[k][1][bm]
                        G = per_sample_core_grads(core, St, np.concatenate([Xm, Xn, Xb]), np.concatenate([ym, yn, yb]))
                        Gf = np.concatenate([G[l].reshape(len(G[l]), -1) for l in lay], 1)
                        for v, vec in (("pc", flat_layers(pcv[k], lay)), ("agg", flat_layers(agg, lay))):
                            c = cosv(vec, Gf)
                            for i in range(N_MEM):
                                sh_sc[v][k][i].append(c[i]); sh_sn[v][k][i].append(c[N_MEM + i])
                            a = auc(c[2 * N_MEM:], c[N_MEM:2 * N_MEM])
                            if a is not None:
                                b_auc[v][k].append(a)
        if not all(np.all(np.isfinite(s)) for s in S):
            dead = True
            break
        if t % eval_every == eval_every - 1:
            Ws = core.weights(S)
            with np.errstate(all="ignore"):
                evals.append(float(np.mean([sm.xent(Ws, *test[k]) for k in range(K)])))
    out = dict(world=WORLD, arm=arm, seed=seed, T=T, x0=x_start)
    xs = np.array(evals) if evals else np.array([np.inf])
    fin = (not dead) and np.all(np.isfinite(xs))
    out["F"] = float(xs[-4:].mean()) if fin else None
    out["blow"] = bool((not fin) or (xs > x_start + 1.0).any())
    out["sa_dev"], out["sa_q"] = sa_dev, sa_q
    out["single"] = n_single / max(n_rounds, 1)
    if attack and fin:
        for v in ("pc", "agg"):
            out[f"Ush_{v}"] = [auc([np.mean(s) for s in sh_sc[v][k] if s], [np.mean(s) for s in sh_sn[v][k] if s])
                              for k in range(K)]
            out[f"Ub_{v}"] = [float(np.mean(b_auc[v][k])) if b_auc[v][k] else None for k in range(K)]
        out["Dpc"] = dom_hits / max(dom_n, 1)
        out["Dagg"] = dagg_hits / max(dagg_n, 1)
        A, P = np.array(a_td), np.array(pres)
        hits = []
        for k in range(1, K):
            if P[:, k].all() or (~P[:, k]).all():
                hits.append(None); continue
            sc = A[P[:, k]].mean(0) - A[~P[:, k]].mean(0)
            hits.append(int(np.argmax(sc) == k))
        out["Ddiff"] = hits
        Wf, Wb = core.weights(S), core.weights(S0)
        g = []
        for k in range(K):
            mi = np.random.default_rng([seed, 97, k]).choice(len(train[k][1]), N_G, replace=False)
            Xm, ym = train[k][0][mi], train[k][1][mi]
            Xn, yn = test[k][0][1100:1100 + N_G], test[k][1][1100:1100 + N_G]
            def ls(Ws, X, y):
                return np.array([sm.loss_grads(Ws, X[i:i + 1], y[i:i + 1], lowest=sm.L - 1)[0] for i in range(len(y))])
            g.append(auc(ls(Wb, Xm, ym) - ls(Wf, Xm, ym), ls(Wb, Xn, yn) - ls(Wf, Xn, yn)))
        out["G"] = g
    return out


def _job(a):
    return run(*a)


if __name__ == "__main__":
    s0, ns, outp = int(sys.argv[1]), int(sys.argv[2]), sys.argv[3]
    arms = sys.argv[4].split(",")
    T = int(sys.argv[5]) if len(sys.argv) > 5 else 200
    jobs = [(a, s, T) for s in range(s0, s0 + ns) for a in arms]
    procs = int(os.environ.get("PROCS", "8"))
    with Pool(procs) as p, open(outp, "a") as fo:
        for r in p.imap_unordered(_job, jobs):
            fo.write(json.dumps(r) + "\n"); fo.flush()
    print("done", len(jobs))
