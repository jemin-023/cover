"""JAX version of the small-net federated sweep of dfc_smallnet.py (same arms, same protocol, same JSON).

Whole sweeps (seeds x server hyper-parameters x arm options) run as one batched, jitted computation.
Design (see the 2026-11-22 advisor brief):
  * all randomness is replayed on the host in numpy (make_world, sm.schedule, the minibatch stream of the
    numpy run in the exact same call order) and passed to the kernel as arrays; the kernel is deterministic.
  * static shapes: lax.scan over rounds, per-client lax.scan over local steps with a step mask, per-layer
    mask for `lowest`, vmap over clients inside a group.
  * batch axes: outer vmap over seeds (per-seed data unbatched over configs), inner vmap over configs
    (arm options + server hp as numeric parameters).  FedNova (top-only) and the COVER family draw different
    minibatch streams, so they are two jitted calls (families 0 and 1).
  * float64 on CPU reproduces the numpy `run` closely; float32 for GPU speed.
Ported arms: FedNova, COVER, EBDFC[-W][-g<gmin>][-a<age>][-k<r>|-ka[<rho>]] and the data-quantity suffixes of
dfc_smallnet.py (-dq, -dqg, -dqa, -dqn, -dqc<c>, -rr; worlds Q, Q0, QS).  Not ported: -m<r> (MMAE memory) and DIAG.
Equivalence: float64 on CPU reproduces dfc_smallnet.run to ~1e-15 (final xent) over all 200 rounds for
well-conditioned server hyper-parameters (see code/results/dfc/jax_equivalence.txt, test_dfc_jax.py).
CAVEAT - chaotic grid corners: at the stability edge of the server grid, (lr, momentum) = (1.0, 0.9) and (1.0, 0.97), the
iteration amplifies rounding noise exponentially (about x100 per 20 rounds), so two correct implementations (numpy vs JAX,
float32 vs float64, or the same code on two machines) can disagree there and a run can flip between diverged and finite.
Per-run equivalence at those points is undefined; only statistical agreement is.  The model bases come from
smallnet.core_bases, whose null-space gauge was made deterministic on 2026-11-23 (the rank-7 top layer gradient used to
leave an arbitrary 8th singular vector that changed xent by ~1e-2 between machines).
usage: python dfc_jax.py SEED0 NSEEDS OUT.json [worlds...]       env: ARMS, DTYPE (float32|float64), GROUPS (client|padded),
       MAXRUNS (runs per jitted call), PROCS (host processes that build the worlds)
"""
import os
import sys
import json
import time
import functools
os.environ.setdefault("OMP_NUM_THREADS", "1")
os.environ.setdefault("OPENBLAS_NUM_THREADS", "1")
sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)), ".."))
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import numpy as np  # noqa: E402
import jax  # noqa: E402
if os.environ.get("DFC_JAX_X64", "0") == "1" or os.environ.get("DTYPE", "float32") == "float64":
    jax.config.update("jax_enable_x64", True)
import jax.numpy as jnp  # noqa: E402
from jax import lax  # noqa: E402
import smallnet as sm  # noqa: E402
import harness as h  # noqa: E402
import dfc_smallnet as ref  # noqa: E402  (ARMS, DEPLOYS, GRID, GMIN, RH, report; not modified)

DEPLOYS = ref.DEPLOYS
GRID = ref.GRID
GMIN, RH = ref.GMIN, ref.RH
AGE_NONE = 2 ** 30                     # "no ageing": larger than t - last for the -10**9 sentinel
CACHE = os.path.join(os.path.dirname(os.path.abspath(__file__)), "..", "results", "dfc", "worldcache")


# ----------------------------------------------------------------------------- host side
def fam_of(arm):
    return 0 if arm == "FedNova" else 1


def fam_key(arm):
    """(allocation family, rr): the minibatch stream differs between FedNova and the COVER family, and -rr changes the sampler."""
    return (fam_of(arm), "-rr" in arm)


DQ_CODES = {"": 0, "both": 1, "gauge": 2, "data": 3, "cap": 4, "adapt": 5}


def parse_arm(arm):
    """Same string logic as dfc_smallnet.run -> numeric parameters."""
    dfc = arm.startswith("EBDFC")
    baw = arm.startswith("EBDFC-W")
    gmin = float(arm.split("-g")[1].split("-")[0]) if "-g" in arm else GMIN
    age = int(arm.split("-a")[1]) if "-a" in arm else AGE_NONE
    kal = arm.split("-k")[1].split("-")[0] if "-k" in arm else None
    kada = kal is not None and kal.startswith("a")
    kr = 0.0 if (kal is None or kada) else float(kal)
    krho = float(kal[1:]) if (kada and len(kal) > 1) else 0.99
    if "-m" in arm:
        raise NotImplementedError("-m<r> (multiple-model memory) is not ported to JAX")
    dqm = ""
    for tag, mode in (("-dqg", "gauge"), ("-dqa", "adapt"), ("-dqn", "data"), ("-dqc", "cap"), ("-dq", "both")):
        if tag in arm:
            dqm = mode
            break
    dqcap = float(arm.split("-dqc")[1].split("-")[0]) if dqm == "cap" else 1e30     # 1e30 = no cap
    return dict(dfc=dfc, baw=baw, gmin=gmin, age=age, kal=kal is not None, kada=kada, kr=kr, krho=krho,
                dqmode=DQ_CODES[dqm], dqcap=dqcap, tz="-tz" in arm)


def world_tag():
    """Identifies the make_world inputs (SPEC, N_TRAIN) of the current setup; 'std' and 'iid' keep the old file names."""
    spec = tuple(float(x) for x in sm.SPEC)
    n = tuple(int(x) for x in sm.N_TRAIN)
    nd = n == tuple(int(x) for x in ref.N_DEFAULT)
    if nd and spec == tuple(float(x) for x in h.D0["SPEC"]):
        return "std"
    if nd and max(spec) == 0.0:
        return "iid"
    return "S" + "-".join(f"{x:g}" for x in spec) + "_N" + "-".join(map(str, n))


def _mk_world(args):
    seed, spec, n = args
    sm.SPEC = list(spec)
    sm.N_TRAIN = np.array(n)
    W0, train, test, _ = sm.make_world(seed)
    return W0, train, test


_WC = {}


def load_world(seed):
    """make_world(seed) for the current sm.SPEC / sm.N_TRAIN, cached in RAM and on disk."""
    tag = world_tag()
    key = (seed, tag)
    if key in _WC:
        return _WC[key]
    path = os.path.join(CACHE, f"w{seed}_{tag}.npz")
    if os.path.exists(path):
        z = np.load(path)
        W0 = [z[f"W0_{l}"] for l in range(sm.L)]
        train = [(z[f"Xtr_{k}"], z[f"ytr_{k}"]) for k in range(sm.K)]
        test = [(z[f"Xte_{k}"], z[f"yte_{k}"]) for k in range(sm.K)]
    else:
        spec0, n0 = list(sm.SPEC), sm.N_TRAIN.copy()
        W0, train, test = _mk_world((seed, tuple(sm.SPEC), tuple(sm.N_TRAIN)))
        sm.SPEC, sm.N_TRAIN = spec0, n0
        _save_world(path, W0, train, test)
    _WC[key] = (W0, train, test)
    return _WC[key]


def _save_world(path, W0, train, test):
    os.makedirs(CACHE, exist_ok=True)
    d = {f"W0_{l}": W0[l] for l in range(sm.L)}
    for k in range(sm.K):
        d[f"Xtr_{k}"], d[f"ytr_{k}"] = train[k]
        d[f"Xte_{k}"], d[f"yte_{k}"] = test[k]
    tmp = path + f".tmp{os.getpid()}.npz"
    np.savez(tmp, **d)
    os.replace(tmp, path)


def prefetch_worlds(seeds, procs=None):
    """Build (in a process pool) every missing world for `seeds` and put it into the caches."""
    import multiprocessing as mp
    tag = world_tag()
    spec, n = tuple(sm.SPEC), tuple(sm.N_TRAIN)
    todo = [s for s in seeds if (s, tag) not in _WC and not os.path.exists(os.path.join(CACHE, f"w{s}_{tag}.npz"))]
    if todo:
        with mp.get_context('spawn').Pool(min(procs or os.cpu_count(), len(todo))) as pool:
            for s, (W0, train, test) in zip(todo, pool.map(_mk_world, [(s, spec, n) for s in todo])):
                _save_world(os.path.join(CACHE, f"w{s}_{tag}.npz"), W0, train, test)


BASES_VERSION = "v2"     # v2 = deterministic null-space gauge of smallnet.core_bases (2026-11-23); bump if core_bases changes


def get_bases(seed, W0, train):
    """sm.core_bases cached on disk (keyed with BASES_VERSION so caches of an older core_bases cannot be used).
    core_bases is deterministic since the 2026-11-23 gauge fix (the rank-7 top-layer gradient used to leave an arbitrary
    8th column in V[2]); the cache only saves the (cheap) SVD and guards against future changes."""
    path = os.path.join(CACHE, f"b{BASES_VERSION}_{seed}_{world_tag()}_{''.join(map(str, sm.LOWEST))}.npz")
    if os.path.exists(path):
        z = np.load(path)
        return [z[f"U{l}"] for l in range(sm.L)], [z[f"V{l}"] for l in range(sm.L)]
    U, V = sm.core_bases(W0, train, np.random.default_rng(seed + 11))
    os.makedirs(CACHE, exist_ok=True)
    d = {f"U{l}": U[l] for l in range(sm.L)}
    d.update({f"V{l}": V[l] for l in range(sm.L)})
    np.savez(path + f".tmp{os.getpid()}.npz", **d)
    os.replace(path + f".tmp{os.getpid()}.npz", path)
    return U, V


def replay(seed, T, present, drop, frac, fam, ntrain, rr=False):
    """Replay the minibatch stream of dfc_smallnet.run (t-major, client ascending, step ascending)."""
    K = sm.K
    rng = np.random.default_rng(seed + 11)
    rr_rng = np.random.default_rng([seed, 9917])                    # -rr: per-client permutation pointer, shared stream
    # (-rr lowers report noise only for eta*h <= 1: see the -rr note in dfc_smallnet.py and 02_math/10 Lemma DQ2)
    perm, ptr = [None] * K, [0] * K

    def sampler(k):
        n = ntrain[k]
        out = []
        while len(out) < sm.BATCH:
            if perm[k] is None or ptr[k] >= n:
                perm[k] = rr_rng.permutation(n)
                ptr[k] = 0
            take = min(sm.BATCH - len(out), n - ptr[k])
            out.extend(perm[k][ptr[k]:ptr[k] + take])
            ptr[k] += take
        return np.array(out)
    steps = np.zeros((T, K), np.int32)
    low = np.zeros((T, K), np.int32)
    idx = [np.zeros((T, int(sm.TAU[k]), sm.BATCH), np.int16) for k in range(K)]
    for t in range(T):
        for k in range(K):
            if not present[t, k]:
                continue
            st, lw = sm.TAU[k], sm.LOWEST[k]
            if fam == 1 and sm.LOWEST[k] > 0 and k not in h.MEMBOUND:
                st, lw = max(1, st // 2), 0
            if drop[t, k]:
                st = int(frac[t, k] * st)
                if st == 0:
                    continue
            steps[t, k], low[t, k] = st, lw
            for s in range(st):
                idx[k][t, s] = sampler(k) if rr else rng.integers(0, ntrain[k], sm.BATCH)
    lowm = np.arange(sm.L)[None, None, :] >= low[:, :, None]
    return steps, lowm, idx


def build_family(world_outage_depart, seeds, fam, T, groups, dt, rr=False):
    """Stack the per-seed data (numpy) for one allocation family; leading axis = seed."""
    outage, depart = world_outage_depart
    K, L = sm.K, sm.L
    groups = tuple(tuple(g) for g in groups)
    ntrain = [int(n) for n in sm.N_TRAIN]
    NM = max(ntrain)
    rows = []
    for sd in seeds:
        W0, train, test = load_world(sd)
        U, V = get_bases(sd, W0, train)
        present, drop, frac = sm.schedule(sd, T, outage, depart)
        steps, lowm, idxk = replay(sd, T, present, drop, frac, fam, ntrain, rr)
        Xtr = np.zeros((K, NM, sm.DIMS[0])); ytr = np.zeros((K, NM), np.int32)
        for k in range(K):
            Xtr[k, :ntrain[k]], ytr[k, :ntrain[k]] = train[k]
        idxg = []
        for g in groups:
            Ls = max(int(sm.TAU[k]) for k in g)
            a = np.zeros((T, len(g), Ls, sm.BATCH), np.int16)
            for j, k in enumerate(g):
                a[:, j, :idxk[k].shape[1]] = idxk[k]
            idxg.append(a)
        rows.append(dict(W0=tuple(W0), U=tuple(U), V=tuple(V), Xtr=Xtr, ytr=ytr,
                         Xte=np.stack([t[0] for t in test]), yte=np.stack([t[1] for t in test]).astype(np.int32),
                         steps=steps, lowm=lowm, idx=tuple(idxg)))
    data = jax.tree_util.tree_map(lambda *xs: np.stack(xs), *rows)
    return jax.tree_util.tree_map(lambda a: a.astype(dt) if a.dtype == np.float64 else a, data)


def build_cfg(jobs, dt):
    P = [parse_arm(a) for a, _ in jobs]
    f = lambda key, ty: np.array([p[key] for p in P], ty)  # noqa: E731
    return dict(slr=np.array([hp[1] for _, hp in jobs], dt), mom=np.array([hp[2] for _, hp in jobs], dt),
                dfc=f("dfc", bool), baw=f("baw", bool), gmin=f("gmin", dt), age=f("age", np.int32),
                kal=f("kal", bool), kada=f("kada", bool), kr=f("kr", dt), krho=f("krho", dt),
                dqmode=f("dqmode", np.int32), dqcap=f("dqcap", dt), tz=f("tz", bool))


# ----------------------------------------------------------------------------- kernel
def _make_run_one(st):
    (TAU, groups, T, E, n_tail, trace, dname, tau_eff, pi, lr0, ntrain) = st
    dt = jnp.dtype(dname)
    K, L = sm.K, sm.L
    R = sm.RANK
    pi_a = jnp.asarray(np.array(pi), dt)[:, None]               # (K,1)
    nk = jnp.asarray(np.array(ntrain, float), dt)[:, None]      # (K,1) client sample counts (DQ)
    DQE = ref.DQ_EWMA
    DQW = ref.DQ_WARM
    order = [k for g in groups for k in g]
    inv = np.argsort(order)

    def run_one(D, c, glob):
        W0, U, V = D["W0"], D["U"], D["V"]

        def weights(S):
            return [W0[l] + U[l] @ S[l] @ V[l].T for l in range(L)]

        def core_grads(Ws, X, y):
            acts, pre, hc = [X], [], X
            for l in range(L):
                z = hc @ Ws[l].T
                pre.append(z)
                hc = jnp.maximum(z, 0) if l < L - 1 else z
                acts.append(hc)
            z = acts[-1] - acts[-1].max(1, keepdims=True)
            p = jnp.exp(z)
            p = p / p.sum(1, keepdims=True)
            dz = (p - jax.nn.one_hot(y, p.shape[1], dtype=dt)) / X.shape[0]
            g = [None] * L
            for l in range(L - 1, -1, -1):
                g[l] = (dz @ U[l]).T @ (acts[l] @ V[l])           # U^T (dz^T act) V
                if l > 0:
                    dz = (dz @ Ws[l]) * (pre[l - 1] > 0)
            return jnp.stack(g)

        hb = sm.BATCH // 2

        def local_group(members, S, corr, lr, idx_g, steps, lowm):
            Ls = max(int(TAU[k]) for k in members)
            m = np.array(members)

            def one(k, idx_k, steps_k, lowm_k, corr_k):
                def body(cr, a):
                    Sk, z, s2 = cr
                    s, ib = a
                    Ws = weights(Sk)
                    ib = ib.astype(jnp.int32)
                    da = core_grads(Ws, D["Xtr"][k, ib[:hb]], D["ytr"][k, ib[:hb]])
                    db = core_grads(Ws, D["Xtr"][k, ib[hb:]], D["ytr"][k, ib[hb:]])
                    g = 0.5 * (da + db)
                    first = s == 0
                    z = jnp.where(first, g, z)
                    s2 = jnp.where(first, jnp.mean((da - db) ** 2, axis=(1, 2)) / 4, s2)
                    upd = (s < steps_k) & lowm_k
                    Sk = jnp.where(upd[:, None, None], Sk - lr * (g + corr_k), Sk)
                    return (Sk, z, s2), None
                (Sk, z, s2), _ = lax.scan(body, (S, jnp.zeros_like(S), jnp.zeros((L,), dt)),
                                          (jnp.arange(Ls, dtype=jnp.int32), idx_k))
                rep = -(Sk - S) / (lr * jnp.maximum(steps_k, 1).astype(dt))
                return rep, z, s2
            return jax.vmap(one)(m, idx_g, steps[m], lowm[m], corr[m])

        def tau_lam(dh, Vv, nn, vext=None):
            """tau2 (and, if vext is given, the DQ1d population heterogeneity: the same moments with the sample-noise
            variance vext added to the memory variance) from the offsets dh, memory variances Vv and counts nn."""
            seen = nn > 0
            pk = jnp.where(seen, pi_a, 0.0)
            ps = pk.sum(0)
            pk = pk / jnp.where(ps > 0, ps, 1.0)
            dbar = (pk[..., None, None] * dh).sum(0)
            Q = (pk * ((dh - dbar[None]) ** 2).mean((2, 3))).sum(0)
            Vt = (pk * (1 - pk) * jnp.minimum(Vv, 1e3)).sum(0)
            dd = 1 - (pk ** 2).sum(0)
            ok = dd > 1e-9
            den = jnp.where(ok, dd, 1.0)
            tau2 = jnp.where(ok, jnp.maximum((Q - Vt) / den, 0.0), 0.0)
            if vext is None:
                return tau2, seen
            Vt_ = (pk * (1 - pk) * (jnp.minimum(Vv, 1e3) + vext)).sum(0)
            tpop = jnp.where(ok, jnp.maximum((Q - Vt_) / den, 0.0), 0.0)
            return tau2, seen, tpop

        def dq_w(mask, tau2pop, s2bar, t):
            """Target weights (K,L) on the clients in `mask` (K,L) (dfc_smallnet.dqw, one column per layer)."""
            pm = jnp.where(mask, pi_a, 0.0)
            ps = pm.sum(0)
            pn = pm / jnp.where(ps > 0, ps, 1.0)                                   # pi renormalised over mask
            v = sm.BATCH * s2bar / nk
            ok = mask & jnp.isfinite(v)
            pok = jnp.where(ok, pn, 0.0)
            so = pok.sum(0)
            pp = pok / jnp.where(so > 0, so, 1.0)                                  # renormalised over ok (inside dq_weights)
            d = jnp.where(ok, 1.0 / (tau2pop[None] + jnp.where(ok, v, 1.0)), 0.0)
            mu = (1 - (pp * tau2pop[None] * d).sum(0)) / d.sum(0)
            w0 = (pp * tau2pop[None] + mu[None]) * d
            cap = c["dqcap"]
            cp = cap * pp
            within = jnp.where(ok, w0 <= cp + 1e-15, True).all(0)                  # (L,)

            def f(m):
                return jnp.minimum(cp, (pp * tau2pop[None] + m[None]) * d).sum(0)
            hi = lax.fori_loop(0, 60, lambda _, hi: jnp.where(f(hi) < 1, mu + 2 * (hi - mu), hi), mu + 1.0)

            def bis(_, lh):
                lo, hi = lh
                m = 0.5 * (lo + hi)
                less = f(m) < 1
                return jnp.where(less, m, lo), jnp.where(less, hi, m)
            lo, hi = lax.fori_loop(0, 100, bis, (mu, hi))
            wc = jnp.minimum(cp, (pp * tau2pop[None] + hi[None]) * d)
            wc = wc / wc.sum(0)
            wd = jnp.where(within[None], w0, wc)
            wdq = jnp.where(ok, so[None] * wd, pn)
            use = (ok.sum(0) >= 1) & (t >= DQW)
            w = jnp.where(use[None], wdq, pn)
            wdata = jnp.where(mask, nk, 0.0)
            wdata = wdata / wdata.sum(0)
            return jnp.where(c["dqmode"] == 3, wdata, w)

        def round_fn(cr, xs):
            t, lr, es, steps, lowm, idxg = xs
            S, buf, dh, nn, Vv, lam, tau2, last = cr["S"], cr["buf"], cr["dh"], cr["nn"], cr["Vv"], cr["lam"], cr["tau2"], cr["last"]
            s2bar0, tau2pop0 = cr["s2bar"], cr["tau2pop"]
            dqany = c["dqmode"] > 0
            dq_agg = (c["dqmode"] == 1) | (c["dqmode"] == 3) | (c["dqmode"] == 4) | (c["dqmode"] == 5)
            dq_gauge = c["dfc"] & dqany
            tp_mem = dq_gauge & ~c["tz"]                                               # tau2pop from the memory spread (not -tz)
            # ---- correction (state before this round's memory update)
            lae = jnp.where((t - last) <= c["age"], lam, 0.0)
            cbar_pi = sum(pi[j] * lae[j][:, None, None] * dh[j] for j in range(K))     # (L,8,8)
            wg = dq_w(jnp.ones((K, L), bool), tau2pop0, s2bar0, t)                     # DC gauge mean weights (DQ)
            cbar_dq = sum(wg[j][:, None, None] * lae[j][:, None, None] * dh[j] for j in range(K))
            cbar = jnp.where(dq_gauge, cbar_dq, cbar_pi)
            corr = -(lae[:, :, None, None] * dh - cbar[None])                          # (K,L,R,R)
            corr = jnp.where(c["dfc"], corr, 0.0)
            # ---- local runs
            outs = [local_group(g, S, corr, lr, idxg[i], steps, lowm) for i, g in enumerate(groups)]
            reps = jnp.concatenate([o[0] for o in outs])[inv]
            zs = jnp.concatenate([o[1] for o in outs])[inv]
            s2s = jnp.concatenate([o[2] for o in outs])[inv]
            part = (steps > 0)[:, None] & lowm                                         # (K,L)
            stf = jnp.maximum(steps, 1).astype(dt)
            npart = part.sum(0)
            anyl = npart > 0
            s2z = jnp.where(part, s2s, 0.0)
            s2l = s2z.sum(0) / jnp.maximum(npart, 1).astype(dt)                        # (L,)
            # ---- data quantity: per-client s2 EWMA, COVER z-spread moments (before the aggregation of the round)
            s2bar = jnp.where(dqany & part, jnp.where(jnp.isnan(s2bar0), s2s, DQE * s2bar0 + (1 - DQE) * s2s), s2bar0)
            vk = sm.BATCH * s2bar / nk                                                 # (K,L)
            vkz = jnp.where(jnp.isfinite(vk), vk, 0.0)
            pz = jnp.where(part, pi_a, 0.0)
            pz = pz / jnp.where(pz.sum(0) > 0, pz.sum(0), 1.0)
            zm = jnp.where(part[:, :, None, None], zs, 0.0)
            zbar = (pz[:, :, None, None] * zm).sum(0)
            Qz = (pz * ((zm - zbar[None]) ** 2).mean((2, 3))).sum(0)
            nz = (pz * (1 - pz) * (jnp.where(part, s2s, 0.0) + vkz)).sum(0)
            dz = 1 - (pz ** 2).sum(0)
            zinit = cr["zd"] == 0
            zq_n = jnp.where(zinit, Qz, DQE * cr["zq"] + (1 - DQE) * Qz)
            zn_n = jnp.where(zinit, nz, DQE * cr["zn"] + (1 - DQE) * nz)
            zd_n = jnp.where(zinit, dz, DQE * cr["zd"] + (1 - DQE) * dz)
            zupd = (npart >= 2) & dqany & (~c["dfc"] | c["tz"])                    # COVER arms, and EBDFC with -tz
            zq, zn, zd = jnp.where(zupd, zq_n, cr["zq"]), jnp.where(zupd, zn_n, cr["zn"]), jnp.where(zupd, zd_n, cr["zd"])
            tp0 = jnp.where(zupd, jnp.maximum((zq_n - zn_n) / jnp.where(zupd, zd_n, 1.0), 0.0), tau2pop0)
            w_dq = dq_w(part, tp0, s2bar, t)
            lb = (pz * lam).sum(0)                                                     # -dqa: pi-mean shrinkage of the reporters
            w_dq = jnp.where((c["dqmode"] == 5) & c["dfc"], (1 - lb[None]) * w_dq + lb[None] * pz, w_dq)
            # ---- weights
            prn = jnp.where(part, pi_a, 0.0)
            prn_s = prn.sum(0)
            prn = prn / jnp.where(prn_s > 0, prn_s, 1.0)
            res = (1 - lam) ** 2 * tau2[None] + lam ** 2 * jnp.minimum(Vv, 1e3)
            rho2 = (prn * res).sum(0)
            qk = s2l[None] / (stf[:, None] * RH)
            dn = jnp.where(part, 1.0 / (rho2[None] + qk), 0.0)
            half_nu = (1 - (prn * rho2[None] * dn).sum(0)) / dn.sum(0)
            w_baw = (prn * rho2[None] + half_nu[None]) * dn
            w_pi = jnp.where(part, pi_a, 0.0)
            w = jnp.where(c["baw"], w_baw, jnp.where(dq_agg, w_dq, w_pi))
            wsum = w.sum(0)
            g = (w[:, :, None, None] * jnp.where(part[:, :, None, None], reps, 0.0)).sum(0) / jnp.where(anyl, wsum, 1.0)[:, None, None]
            delta = -lr * tau_eff * g
            bufn = c["mom"] * buf + delta
            Sn = S + c["slr"] * bufn
            am = anyl[:, None, None]
            S_new = jnp.where(am, Sn, S)
            buf = jnp.where(am, bufn, buf)
            # ---- memory, non-Kalman path (offsets, empirical-Bayes shrinkage)
            pr = jnp.where(part, pi_a, 0.0)
            chat = (pr[:, :, None, None] * (zs - dh)).sum(0) / jnp.where(pr.sum(0) > 0, pr.sum(0), 1.0)[:, None, None]
            nn1 = nn + part.astype(jnp.int32)
            gain = jnp.maximum(1.0 / jnp.maximum(nn1, 1).astype(dt), c["gmin"])
            VvM = jnp.where(nn1 == 1, s2l[None], (1 - gain) ** 2 * Vv + gain ** 2 * s2l[None])
            dhM = dh + gain[:, :, None, None] * ((zs - chat[None]) - dh)
            dhM = jnp.where(part[:, :, None, None], dhM, dh)
            VvM = jnp.where(part, VvM, Vv)
            lastM = jnp.where(part, t, last)
            tau2M, seenM, tpopM = tau_lam(dhM, VvM, nn1, vkz)
            lamM = jnp.where(seenM, tau2M / (tau2M + VvM), 0.0)
            tau2M = jnp.where(anyl, tau2M, tau2)
            lamM = jnp.where(anyl[None], lamM, lam)
            tpopM = jnp.where(anyl & tp_mem, tpopM, tp0)
            # ---- memory, Kalman path (after the full server step)
            Mt = ((S_new - S) ** 2).sum() / (L * R * R)
            pn = prn
            chatK = (pn[:, :, None, None] * (zs - dh)).sum(0)
            sp2 = (pn ** 2).sum(0)
            dhK, VvK, nnK, lastK = dh, Vv, nn, last
            kap_num, kap_den, kap = cr["kap_num"], cr["kap_den"], cr["kap"]
            e_prev, r_prev, m_prev, Mcum = cr["e_prev"], cr["r_prev"], cr["m_prev"], cr["Mcum"]
            kg = c["dfc"] & c["kal"]
            two = npart >= 2                                     # a lone reporter (e_k = dh_k) carries no information
            for k in range(K):
                p, obs = pn[k], part[k] & two
                e = zs[k] - chatK
                Robs = s2l * (1 - 2 * p + sp2)
                hasprev = nn[k] > 0
                msq = ((e - e_prev[k]) ** 2).mean((1, 2))
                num_n = c["krho"] * kap_num + msq - (Robs + r_prev[k])
                den_n = c["krho"] * kap_den + (Mcum - m_prev[k])
                kap_n = jnp.where(den_n > 0, jnp.maximum(num_n / jnp.where(den_n > 0, den_n, 1.0), 0.0), 0.0)
                doK = obs & c["kada"] & hasprev & kg
                kap_num = jnp.where(doK, num_n, kap_num)
                kap_den = jnp.where(doK, den_n, kap_den)
                kap = jnp.where(doK, kap_n, kap)
                doE = obs & c["kada"] & kg
                e_prev = e_prev.at[k].set(jnp.where(doE[:, None, None], e, e_prev[k]))
                r_prev = r_prev.at[k].set(jnp.where(doE, Robs, r_prev[k]))
                m_prev = m_prev.at[k].set(jnp.where(doE, Mcum, m_prev[k]))
                nk1 = nnK[k] + obs.astype(jnp.int32)
                first = nk1 == 1
                gk = jnp.where(first, 1.0, Vv[k] / jnp.maximum(Vv[k] + Robs, jnp.finfo(dt).tiny))
                Vpost = jnp.where(first, Robs, (1 - gk) * Vv[k])
                dhK = dhK.at[k].set(jnp.where(obs[:, None, None], dh[k] + gk[:, None, None] * (e - dh[k]), dh[k]))
                VvK = VvK.at[k].set(jnp.where(obs, Vpost, Vv[k]))
                nnK = nnK.at[k].set(nk1)
                lastK = lastK.at[k].set(jnp.where(obs, t, last[k]))
            s2last = jnp.where(two, s2l, cr["s2last"])
            q = jnp.where(c["kada"], kap * Mt, c["kr"] * s2last)
            tau2K, seenK, tpopK = tau_lam(dhK, VvK, nnK, vkz)
            VvKp = jnp.where(seenK, VvK + q[None], VvK)
            lamK = jnp.where(seenK, tau2K / (tau2K + VvKp), 0.0)
            anyseen = seenK.any(0)
            tau2K = jnp.where(anyseen, tau2K, tau2)
            tpopK = jnp.where(anyseen & tp_mem, tpopK, tp0)
            VvK = jnp.where(anyseen[None], VvKp, VvK)
            lamK = jnp.where(anyseen[None], lamK, lam)
            # ---- merge the memory paths
            mg = c["dfc"] & ~c["kal"]

            def sel(a_K, a_M, a_old):
                return jnp.where(kg, a_K, jnp.where(mg, a_M, a_old))
            dh = sel(dhK, dhM, dh)
            nn = sel(nnK, nn1, nn)
            Vv = sel(VvK, VvM, Vv)
            lam = sel(lamK, lamM, lam)
            tau2 = sel(tau2K, tau2M, tau2)
            tau2pop = sel(tpopK, tpopM, tp0)
            last = sel(lastK, lastM, last)
            new = dict(S=S_new, buf=buf, dh=dh, nn=nn, Vv=Vv, lam=lam, tau2=tau2, last=last,
                       s2bar=s2bar, tau2pop=tau2pop, zq=zq, zn=zn, zd=zd,
                       kap_num=jnp.where(kg, kap_num, cr["kap_num"]), kap_den=jnp.where(kg, kap_den, cr["kap_den"]),
                       kap=jnp.where(kg, kap, cr["kap"]), e_prev=jnp.where(kg, e_prev, cr["e_prev"]),
                       r_prev=jnp.where(kg, r_prev, cr["r_prev"]), m_prev=jnp.where(kg, m_prev, cr["m_prev"]),
                       Mcum=jnp.where(kg, Mcum + Mt, Mcum), s2last=jnp.where(kg, s2last, cr["s2last"]))
            new["num"] = cr["num"] + es * S_new
            new["den"] = cr["den"] + es
            new["dead"] = cr["dead"] | ~jnp.all(jnp.isfinite(S_new))
            return new, (S_new if trace else jnp.zeros((), dt))

        def evaluate(cr):
            out = []
            for Sx in (cr["S"], cr["num"] / cr["den"]):
                Ws = weights(Sx)

                def per_client(a):
                    X, y = a
                    hc = X
                    for l in range(L):
                        z = hc @ Ws[l].T
                        hc = jnp.maximum(z, 0) if l < L - 1 else z
                    acc = (jnp.argmax(hc, 1) == y).mean()
                    zz = hc - hc.max(1, keepdims=True)
                    p = jnp.exp(zz)
                    p = p / p.sum(1, keepdims=True)
                    py = jnp.take_along_axis(p, y[:, None], 1)[:, 0]
                    return jnp.stack([acc.astype(dt), -jnp.log(py + 1e-12).mean()])
                out.append(lax.map(per_client, (D["Xte"], D["yte"])))                # (K,2)
            return jnp.stack(out)                                                    # (2,K,2)

        z0 = jnp.zeros((L, R, R), dt)
        cr = dict(S=z0, buf=z0, dh=jnp.zeros((K, L, R, R), dt), nn=jnp.zeros((K, L), jnp.int32),
                  Vv=jnp.full((K, L), 1e6, dt), lam=jnp.zeros((K, L), dt), tau2=jnp.zeros((L,), dt),
                  last=jnp.full((K, L), -10 ** 9, jnp.int32), kap_num=jnp.zeros((L,), dt), kap_den=jnp.zeros((L,), dt),
                  kap=jnp.zeros((L,), dt), e_prev=jnp.zeros((K, L, R, R), dt), r_prev=jnp.zeros((K, L), dt),
                  m_prev=jnp.zeros((K, L), dt), Mcum=jnp.zeros((), dt), s2last=jnp.zeros((L,), dt),
                  s2bar=jnp.full((K, L), jnp.nan, dt), tau2pop=jnp.zeros((L,), dt), zq=jnp.zeros((L,), dt),
                  zn=jnp.zeros((L,), dt), zd=jnp.zeros((L,), dt),
                  num=z0, den=jnp.asarray(lr0, dt), dead=jnp.zeros((), bool))
        xs = (jnp.arange(T, dtype=jnp.int32), glob["lr"], glob["es"], D["steps"], D["lowm"], D["idx"])
        T1 = T - n_tail * E
        trs = []
        if T1 > 0:
            cr, y1 = lax.scan(round_fn, cr, jax.tree_util.tree_map(lambda a: a[:T1], xs))
            trs.append(y1)
        xt = jax.tree_util.tree_map(lambda a: a[T1:].reshape((n_tail, E) + a.shape[1:]), xs)

        def block(cr, xb):
            cr, ys = lax.scan(round_fn, cr, xb)
            return cr, (evaluate(cr), ys)
        cr, (evs, y2) = lax.scan(block, cr, xt)
        out = dict(ev=evs, dead=cr["dead"])                                         # ev: (n_tail,2,K,2)
        if trace:
            out["S"] = jnp.concatenate(trs + [y2.reshape((n_tail * E,) + y2.shape[2:])])
        return out
    return run_one


@functools.lru_cache(maxsize=None)
def _get_fn(st):
    run_one = _make_run_one(st)
    return jax.jit(jax.vmap(jax.vmap(run_one, (None, 0, None)), (0, None, None)))


# ----------------------------------------------------------------------------- driver
def run_batch(world, jobs, seeds, T=200, lr0=0.15, decay=60.0, eval_every=5, dtype="float32", groups="client",
              maxruns=2000, trace=False, eval_all=False, raw=False, procs=None, verbose=False):
    """jobs: list of (arm, hp) with hp = ("mom", slr, mom).  Returns {(arm, hp, seed): {deploy: dict | None}}
    (the same dicts as dfc_smallnet.run).  With raw=True also {(arm, hp, seed): dict(ev, dead[, S])}."""
    dt = np.dtype(dtype)
    if dt == np.float64 and not jax.config.jax_enable_x64:
        raise RuntimeError("float64 requested but jax_enable_x64 is off (set DFC_JAX_X64=1 or DTYPE=float64)")
    outd = ref.setup_world(world)                    # harness.setup plus the DQ worlds Q, Q0, QS (also resets N_TRAIN)
    sm.PI = np.full(sm.K, 1 / sm.K)
    pi = sm.PI
    tau_eff = float(pi @ sm.TAU)
    prefetch_worlds(list(seeds), procs)
    grp = tuple((k,) for k in range(sm.K)) if groups == "client" else (tuple(range(sm.K)),)
    n_tail = T // eval_every if eval_all else 4
    lr = np.array([lr0 / (1 + t / decay) for t in range(T)], dt)
    es = np.array([lr0 / (1 + (t + 1) / decay) * (t + 2) ** 2 for t in range(T)], dt)
    glob = dict(lr=jnp.asarray(lr), es=jnp.asarray(es))
    res, rawres = {}, {}
    seeds = list(seeds)
    for fam in sorted({fam_key(j[0]) for j in jobs}):
        fj = [j for j in jobs if fam_key(j[0]) == fam]
        t0 = time.time()
        data = build_family(outd, seeds, fam[0], T, grp, dt, rr=fam[1])
        cfg = build_cfg(fj, dt)
        st = (tuple(int(x) for x in sm.TAU), grp, T, eval_every, n_tail, trace, dt.name, tau_eff,
              tuple(float(x) for x in pi), lr0, tuple(int(x) for x in sm.N_TRAIN))
        fn = _get_fn(st)
        S_, C_ = len(seeds), len(fj)
        ssz = min(S_, maxruns)
        cc = min(C_, max(1, maxruns // ssz))
        outs = {}
        if verbose:
            print(f"  [{world} fam{fam}] host prepass {time.time() - t0:.1f}s  seeds {S_} configs {C_}", flush=True)
        for s0 in range(0, S_, ssz):
            sidx = [min(i, S_ - 1) for i in range(s0, s0 + ssz)]
            dchunk = jax.tree_util.tree_map(lambda a: jnp.asarray(a[sidx]), data)
            for c0 in range(0, C_, cc):
                cidx = [min(i, C_ - 1) for i in range(c0, c0 + cc)]
                cchunk = {k: jnp.asarray(v[cidx]) for k, v in cfg.items()}
                t1 = time.time()
                o = jax.block_until_ready(fn(dchunk, cchunk, glob))
                if verbose:
                    print(f"  [{world} fam{fam}] chunk seeds {s0}+ cfgs {c0}+: {ssz * cc} runs in {time.time() - t1:.1f}s", flush=True)
                o = jax.tree_util.tree_map(np.asarray, o)
                ns, nc = min(ssz, S_ - s0), min(cc, C_ - c0)
                for key, arr in o.items():
                    outs.setdefault(key, np.zeros((S_, C_) + arr.shape[2:], arr.dtype))[s0:s0 + ns, c0:c0 + nc] = arr[:ns, :nc]
        for si, sd in enumerate(seeds):
            for ci, (arm, hp) in enumerate(fj):
                ev = outs["ev"][si, ci]                      # (n_tail, 2, K, 2)
                dead = bool(outs["dead"][si, ci])
                r = {}
                for di, d in enumerate(DEPLOYS):
                    acc, xs = ev[-4:, di, :, 0].astype(np.float64), ev[-4:, di, :, 1].astype(np.float64)
                    if dead or not np.all(np.isfinite(xs)):
                        r[d] = None
                        continue
                    pc = acc.mean(0)
                    r[d] = dict(pc=pc.tolist(), mean=float(pc.mean()), worst=float(pc.min()), mixt=float(pc @ sm.N_FRAC),
                                xent=float(xs.mean()), c4=float(pc[4]), c4x=float(xs[:, 4].mean()))
                res[(arm, hp, sd)] = r
                if raw:
                    rawres[(arm, hp, sd)] = {k: v[si, ci] for k, v in outs.items()}
    return (res, rawres) if raw else res


def main(seed0, nseeds, out, worlds, dtype="float32", **kw):
    ARMS = ref.ARMS
    best, sc, res = {}, {}, {}
    for w in worlds:
        t0 = time.time()
        jobs = [(a, hp) for a in ARMS for hp in GRID]
        r = run_batch(w, jobs, h.TUNE_SEEDS, dtype=dtype, verbose=True, **kw)
        for a in ARMS:
            for hp in GRID:
                for d in DEPLOYS:
                    sc.setdefault((w, a, d, hp), []).extend(
                        np.inf if r[(a, hp, sd)][d] is None else r[(a, hp, sd)][d]["xent"] for sd in h.TUNE_SEEDS)
        for a in ARMS:
            for d in DEPLOYS:
                s = {hp: float(np.mean(sc[(w, a, d, hp)])) for hp in GRID}
                best[(w, a, d)] = min(s, key=s.get)
                print(f"tune {w:4s} {a:8s} {d:5s} -> {best[(w, a, d)]}  xent {s[best[(w, a, d)]]:.4f}", flush=True)
        ev = sorted({(a, best[(w, a, d)]) for a in ARMS for d in DEPLOYS})
        seeds = [seed0 + i for i in range(nseeds)]
        r = run_batch(w, ev, seeds, dtype=dtype, verbose=True, **kw)
        for (a, hp, sd), x in r.items():
            res[(w, a, sd, hp)] = x
        print(f"world {w}: {time.time() - t0:.0f}s", flush=True)
    runs = []
    for w in worlds:
        for a in ARMS:
            for d in DEPLOYS:
                for i in range(nseeds):
                    x = res[(w, a, seed0 + i, best[(w, a, d)])][d]
                    runs.append(dict(world=w, arm=a, deploy=d, seed=seed0 + i, **(x or {})))
    json.dump({"best": {f"{w}|{a}|{d}": list(hp) for (w, a, d), hp in best.items()}, "runs": runs}, open(out, "w"))
    ref.report(runs, worlds, nseeds)


if __name__ == "__main__":
    s0, ns, out = int(sys.argv[1]), int(sys.argv[2]), sys.argv[3]
    worlds = sys.argv[4:] or ["S2", "REV", "S1", "O", "L"]
    if os.environ.get("ARMS"):
        ref.ARMS[:] = os.environ["ARMS"].split(",")
    main(s0, ns, out, worlds, dtype=os.environ.get("DTYPE", "float32"), groups=os.environ.get("GROUPS", "client"),
         maxruns=int(os.environ.get("MAXRUNS", "2000")), procs=int(os.environ.get("PROCS", "0")) or None)
