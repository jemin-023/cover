"""async_smallnet.py - research direction #1 (02_math/11_async_wallclock.md) on the small net (2026-11-27).

Synchronous vs buffered-asynchronous (FedBuff-style) COVER and COVER+DC on the 16-64-64-8 small net (exact-core
adapters, code/smallnet.py), under ONE wall-clock device model (port of swarm/async/asim.py, hypotheses W1-W3 of 11):
- Allocation: COVER for every arm (weak clients run s//2 full-depth steps, as dfc_smallnet.py): steps (40,20,10,2,1).
- Speed V_k = COVER steps per time unit, so a COVER job lasts ~1 time unit on every device. A job of a steps lasts
  a/V_k * J + COMM, J ~ Gamma(4)/4 (CV 0.5), COMM = 0.1. Crash w.p. MIDDROP_k: a <- floor(f a), duration f * dur.
- Sync: per round, presence ~ Bern(AVAIL_k); the round lasts max over present jobs + COMM (1 + COMM if nobody).
- Async: clients run jobs back to back; after each job, w.p. 1 - AVAIL_k the client is offline for Exp(1) time units.
  Each job downloads the current server version and the DC correction (frozen for the job). The server flushes on
  every M = 3 non-empty reports: per layer g = sum pi_k y_k / sum pi_k over the buffer (COVER's pi weights), then the
  same server step as sync: delta = -lr tau_eff g, heavy ball (eta_s, beta). lr(t) = lr0/(1 + t/decay), t in time units
  (a job uses lr at its start, a flush uses lr at the flush).
- COVER+DC (-q<r>): drift-aware Kalman offset memory of 02_math/09 as dfc_smallnet.py "-k<r>" (q = r * s2 per TIME
  UNIT, continuous ageing), EB shrinkage lam = tau2/(tau2 + V), gauge-free correction. Sync pools the round's z's;
  async pools z's by DOWNLOAD version (11 Lemma C1, "grouped"): when a version has 2 reports both are updated, every
  later report of that version is updated against the running pooled centre (asim.py). Naive Kalman gain (11 C2 was
  negative). A lone reporter is never used.
- Departure (world L): client 4 starts no job after time DEPART_T = 15 (small-net L: departs at round 15).
Worlds (small-net stand-ins for M0's X/H/S1/L): X = S2 (every client's data shifted, client 4 unique), H = S2 with every
domain shift halved, S1 = IID, L = X + client 4 departs. Budget B = 200 time units (the small net's 200-round protocol in
nominal job units). Metric: uniform mean test xent of the server model at wall times 185/190/195/200 (plain iterate,
no PP2). Curve: same at every 5 time units (t_hit).
usage: python async_smallnet.py tune|eval ...   (see main)
"""
import os
import sys
import json
import heapq
os.environ.setdefault("OMP_NUM_THREADS", "1")
os.environ.setdefault("OPENBLAS_NUM_THREADS", "1")
sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)), ".."))
from multiprocessing import Pool  # noqa: E402
import numpy as np  # noqa: E402
import smallnet as sm  # noqa: E402
import dfc_smallnet as dfc  # noqa: E402

WMAP = {"X": ("S2", 1.0), "H": ("S2", 0.5), "S1": ("S1", 1.0), "L": ("L", 1.0)}
ARMS = ["S-COVER", "A-COVER", "S-DC0.4", "A-DC0.4", "S-DC0", "A-DC0"]
COMM, JSHAPE, M, B, DEPART_T = 0.1, 4.0, 3, 200.0, 15.0
EV = np.arange(5, int(B) + 1, 5).astype(float)
LAST4 = EV[-4:]
GRID = [(1.0, 0.0)] + [(es, be) for be in (0.5, 0.9) for es in (0.01, 0.03, 0.1, 0.3, 1.0)]
TUNE_SEEDS = (100, 101, 102)


def setup(wn):
    base, sc = WMAP[wn]
    _, depart = dfc.setup_world(base)
    sm.SPEC = [s * sc for s in sm.SPEC]
    sm.PI = np.full(sm.K, 1 / sm.K)
    return depart is not None


def cover_alloc():
    st = np.array([max(1, sm.TAU[k] // 2) if sm.LOWEST[k] > 0 else sm.TAU[k] for k in range(sm.K)])
    return st.astype(int)


class Mem:
    """Kalman offset memory per (client, layer) with continuous ageing (dfc_smallnet -k<r>, q per time unit)."""

    def __init__(self, shapes, kr, pi):
        K, L = sm.K, sm.L
        self.kr, self.pi = kr, pi
        self.dh = [[np.zeros(s) for s in shapes] for _ in range(K)]
        self.nn = np.zeros((K, L)); self.V = np.full((K, L), 1e6)
        self.tau2 = np.zeros(L); self.s2last = np.zeros(L)

    def update(self, l, k, e, Robs):
        self.nn[k, l] += 1
        if self.nn[k, l] == 1:
            gain, Vp = 1.0, Robs
        else:
            gain = self.V[k, l] / max(self.V[k, l] + Robs, 1e-300); Vp = (1 - gain) * self.V[k, l]
        self.dh[k][l] = self.dh[k][l] + gain * (e - self.dh[k][l])
        self.V[k, l] = Vp

    def retau(self, l):
        seen = [k for k in range(sm.K) if self.nn[k, l] > 0]
        if not seen:
            return
        pk = np.array([self.pi[k] for k in seen]); pk = pk / pk.sum()
        dbar = sum(p * self.dh[k][l] for p, k in zip(pk, seen))
        Q = float(sum(p * np.mean((self.dh[k][l] - dbar) ** 2) for p, k in zip(pk, seen)))
        Vt = float(sum(p * (1 - p) * min(self.V[k, l], 1e3) for p, k in zip(pk, seen)))
        dd = 1 - float((pk ** 2).sum())
        self.tau2[l] = max((Q - Vt) / dd, 0.0) if dd > 1e-9 else 0.0

    def age(self, dt):
        if dt > 0:
            seen = self.nn > 0
            self.V = np.where(seen, self.V + self.kr * self.s2last[None, :] * dt, self.V)

    def corr(self):
        """corr[k][l] = -(lam_k dh_k - sum_j pi_j lam_j dh_j) (added to the local gradient)."""
        lam = np.where(self.nn > 0, self.tau2[None, :] / (self.tau2[None, :] + self.V), 0.0)
        cbar = [sum(self.pi[j] * lam[j, l] * self.dh[j][l] for j in range(sm.K)) for l in range(sm.L)]
        return [[-(lam[k, l] * self.dh[k][l] - cbar[l]) for l in range(sm.L)] for k in range(sm.K)], lam

    def pool_update(self, group):
        """sync round: group = [(k, z{l}, s2{l})], all at the same server point (>= 2 reporters per layer)."""
        for l in range(sm.L):
            g = [(k, z[l], s2[l]) for k, z, s2 in group if l in z]
            if len(g) < 2:
                continue
            s2l = float(np.mean([x[2] for x in g])); self.s2last[l] = s2l
            pn = np.array([self.pi[k] for k, _, _ in g]); pn = pn / pn.sum()
            chat = sum(p * (z - self.dh[k][l]) for p, (k, z, _) in zip(pn, g))
            sp2 = float((pn ** 2).sum())
            for p, (k, z, _) in zip(pn, g):
                self.update(l, k, z - chat, s2l * (1 - 2 * p + sp2))
            self.retau(l)


def evaluate(core, S, test):
    Ws = core.weights(S)
    xs = [sm.xent(Ws, *test[k]) for k in range(sm.K)]
    return float(np.mean(xs)), xs


def server_step(S, buf, ys, ks, lr, tau_eff, hp, pi):
    es, be = hp
    plain = es == 1.0 and be == 0.0
    for l in range(sm.L):
        kk = [i for i, k in enumerate(ks) if l in ys[i]]
        if not kk:
            continue
        w = np.array([pi[ks[i]] for i in kk])
        g = sum(wi * ys[i][l] for wi, i in zip(w, kk)) / w.sum()
        delta = -lr * tau_eff * g
        if plain:
            S[l] = S[l] + delta
        else:
            buf[l] = be * buf[l] + delta
            S[l] = S[l] + es * buf[l]


def run(wn, arm, seed, hp, lr0=0.15, decay=60.0, curve=True):
    depart = setup(wn)
    pi = sm.PI
    K, L = sm.K, sm.L
    W0, train, test, _ = sm.make_world(seed)
    rng = np.random.default_rng(seed + 11)                     # local minibatches (as dfc_smallnet)
    U, Vb = sm.core_bases(W0, train, rng)
    core = sm.Core(W0, U, Vb)
    S = [np.zeros((U[l].shape[1], Vb[l].shape[1])) for l in range(L)]
    buf = [np.zeros_like(s) for s in S]
    srng = np.random.default_rng([seed, 13])                   # device / schedule stream
    acov = cover_alloc(); speed = acov.astype(float)
    tau_eff = float(pi @ sm.TAU)
    asyn = arm.startswith("A")
    Mb = int(arm.split("-")[0][1:] or M) if asyn else M          # "A<M>-...": buffer size M (default 3)
    dc = "-DC" in arm
    mem = Mem([s.shape for s in S], float(arm.split("DC")[1]), pi) if dc else None
    lr_at = lambda t: lr0 / (1 + t / decay)
    rec = {}

    def record(t_from, t_to):
        for e in EV:
            if t_from <= e < t_to and e not in rec:
                if curve or e in LAST4:
                    m, xs = evaluate(core, S, test)
                    if not np.isfinite(m):
                        m = float("inf")
                    rec[e] = (m, xs)

    def job(k, t):
        a = int(acov[k])
        J = srng.gamma(JSHAPE, 1 / JSHAPE)
        dur = a / speed[k] * J
        if srng.random() < sm.MIDDROP[k]:
            f = srng.random()
            a, dur = int(np.floor(f * a)), f * dur
        return a, dur
    nflush, nrep, frac = 0, np.zeros(K), None
    if not asyn:
        t = 0.0
        while t < B:
            lr = lr_at(t)
            pres = srng.random(K) < sm.AVAIL
            if depart and t >= DEPART_T:
                pres[4] = False
            jobs = [job(k, t) for k in range(K)]
            rt = (max([jobs[k][1] for k in range(K) if pres[k]], default=1.0)) + COMM
            corr = mem.corr()[0] if dc else None
            ys, ks, group = [], [], []
            for k in range(K):
                a = jobs[k][0]
                if not pres[k] or a == 0:
                    continue
                rep, z, s2 = dfc.local(core, S, k, a, lr, train, rng, corr[k] if dc else None, 0)
                ys.append(rep); ks.append(k); group.append((k, z, s2)); nrep[k] += 1
            record(t, t + rt)
            if ks:
                server_step(S, buf, ys, ks, lr, tau_eff, hp, pi); nflush += 1
                if dc:
                    mem.pool_update(group)
            if dc:
                mem.age(rt)
            if not all(np.all(np.isfinite(s)) for s in S) or max(np.abs(s).max() for s in S) > 1e6:
                break
            t += rt
        record(t, B + 1)
    else:
        ev = []                                                # (time, seq, kind, k, version, payload)
        cnt = [0]
        ver = 0
        groups = {}                                            # version -> [(k, z - dh at arrival, z, s2)]
        bys, bks = [], []
        tlast = 0.0

        def push(t, kind, k, v, payload):
            cnt[0] += 1
            heapq.heappush(ev, (t, cnt[0], kind, k, v, payload))

        def start(k, t):
            if depart and k == 4 and t >= DEPART_T:
                return
            a, dur = job(k, t)
            payload = None
            if a > 0:
                corr = mem.corr()[0][k] if dc else None
                payload = dfc.local(core, S, k, a, lr_at(t), train, rng, corr, 0)
            push(t + dur + COMM, "arr", k, ver, payload)
        for k in range(K):
            start(k, 0.0)
        diverged = False
        while ev and not diverged:
            ta, _, kind, k, v0, payload = heapq.heappop(ev)
            if ta >= B:
                break
            record(tlast, ta)
            if dc:
                mem.age(ta - tlast)
            tlast = ta
            if kind == "start":
                start(k, ta)
                continue
            if payload is not None:
                rep, z, s2 = payload
                nrep[k] += 1
                bys.append(rep); bks.append(k)
                if dc:                                         # version-grouped offset pooling (11 C1)
                    g = groups.setdefault(v0, [])
                    g.append((k, {l: z[l] - mem.dh[k][l] for l in z}, z, s2))
                    if len(g) >= 2:
                        for l in range(L):
                            gl = [x for x in g if l in x[2]]
                            if len(gl) < 2:
                                continue
                            pn = np.array([pi[x[0]] for x in gl]); pn = pn / pn.sum()
                            chat = sum(p * x[1][l] for p, x in zip(pn, gl))
                            s2l = float(np.mean([x[3][l] for x in gl])); mem.s2last[l] = s2l
                            sp2 = float((pn ** 2).sum())
                            todo = range(len(gl)) if len(gl) == 2 else [len(gl) - 1]
                            for i in todo:
                                kk, _, zz, _ = gl[i]
                                mem.update(l, kk, zz[l] - chat, s2l * (1 - 2 * pn[i] + sp2))
                            mem.retau(l)
                if len(bks) >= Mb:
                    server_step(S, buf, bys, bks, lr_at(ta), tau_eff, hp, pi)
                    bys, bks = [], []
                    ver += 1; nflush += 1
                    groups = {vv: gg for vv, gg in groups.items() if vv >= ver - 64}
                    diverged = not all(np.all(np.isfinite(s)) for s in S) or max(np.abs(s).max() for s in S) > 1e6
            if srng.random() > sm.AVAIL[k]:                    # offline gap before the next job
                push(ta + srng.exponential(1.0), "start", k, -1, None)
            else:
                start(k, ta)
        record(tlast, B + 1)
    for e in EV:
        if e not in rec and (curve or e in LAST4):
            rec[e] = (float("inf"), [float("inf")] * K)
    met = float(np.mean([rec[e][0] for e in LAST4]))
    pc = np.mean([rec[e][1] for e in LAST4], 0)
    return dict(world=wn, arm=arm, seed=seed, hp=list(hp), metric=met if np.isfinite(met) else None,
                pc=pc.tolist(), worst=float(pc.max()), flushes=nflush, report_frac=(nrep / max(nrep.sum(), 1)).tolist(),
                curve=[rec[e][0] for e in EV] if curve else None)


def _job(a):
    try:
        with np.errstate(over="ignore", invalid="ignore", divide="ignore"):
            return run(*a)
    except (FloatingPointError, np.linalg.LinAlgError, ValueError, OverflowError) as ex:
        return dict(world=a[0], arm=a[1], seed=a[2], hp=list(a[3]), metric=None, error=str(ex))


def pool_map(jobs, out, procs):
    done = set()
    if os.path.exists(out):
        for line in open(out):
            r = json.loads(line); done.add((r["world"], r["arm"], r["seed"], tuple(r["hp"])))
    todo = [j for j in jobs if (j[0], j[1], j[2], tuple(j[3])) not in done]
    with Pool(procs) as pool, open(out, "a") as f:
        for r in pool.imap_unordered(_job, todo):
            f.write(json.dumps(r) + "\n"); f.flush()


def best_hp(tune_file):
    sc = {}
    for line in open(tune_file):
        r = json.loads(line)
        sc.setdefault((r["world"], r["arm"], tuple(r["hp"])), []).append(np.inf if r["metric"] is None else r["metric"])
    best = {}
    for (w, a, hp), v in sc.items():
        m = float(np.mean(v))
        if (w, a) not in best or m < best[(w, a)][1]:
            best[(w, a)] = (hp, m)
    return best


if __name__ == "__main__":
    mode = sys.argv[1]
    procs = int(os.environ.get("PROCS", "4"))
    worlds = os.environ.get("WORLDS", "X H S1 L").split()
    arms = os.environ.get("ARMS", ",".join(ARMS)).split(",")
    if mode == "tune":                                         # tune OUT
        jobs = [(w, a, sd, hp, 0.15, 60.0, False) for w in worlds for a in arms for hp in GRID for sd in TUNE_SEEDS]
        pool_map(jobs, sys.argv[2], procs)
    elif mode == "eval":                                       # eval TUNE_FILE SEED0 NSEEDS OUT
        best = best_hp(sys.argv[2])
        s0, ns = int(sys.argv[3]), int(sys.argv[4])
        for (w, a), (hp, m) in sorted(best.items()):
            edge = hp[0] in (0.01, 1.0) and hp != (1.0, 0.0) or hp[1] == 0.9
            print(f"tuned {w:3s} {a:8s} hp {hp} tune-metric {m:.4f}" + ("  [edge]" if edge else ""), flush=True)
        jobs = [(w, a, sd, best[(w, a)][0]) for w in worlds for a in arms for sd in range(s0, s0 + ns) if (w, a) in best]
        pool_map(jobs, sys.argv[5], procs)
    elif mode == "one":                                        # one WORLD ARM SEED ES BE
        print(json.dumps(run(sys.argv[2], sys.argv[3], int(sys.argv[4]), (float(sys.argv[5]), float(sys.argv[6])))))
