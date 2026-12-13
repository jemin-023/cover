"""D8 (2026-12-12): COVER+NR, the no-regret step-0 gate, on the repo small net. Doc: COVER_NR.md; Lean: Audit/D8Gate.lean.

Small net, local solver and SAFE2 server are the D1-D3 harness (research/d1/2026-12-11_stability/sc_smallnet.py, code/smallnet.py,
code/kill/dfc_smallnet.local). No tuning: every arm runs the repo default lr0 0.15, decay 60, T 200.
Arms:
  SAFE2  COVER allocation (weak clients 3, 4 run max(1, s//2) full-depth steps), FedNova-pi aggregate (tau_eff = pi @ TAU),
         per-layer 2 x median clip, robust trust region rtr2-r0, server heavy ball (1.0, 0.5): the GPT-2 COVER-rtr2-r0-clip.
  FNC    FedNova-clip: weak clients top-only with their s steps, same aggregate/clip, heavy ball (1.0, 0.5), no trust region.
  FAN    FedAvg-n: weak clients top-only with s steps, n-weighted mean of raw deltas, crashed clients dropped, plain step (1, 0).
  NR     COVER+NR: before round 0 every client computes NB minibatch gradients (core coordinates, all layers) at S = 0 from its
         own RNG stream [seed, 5]; the server forms the cross-fitted ratio R = tau2_low / mu2_low over the layers below the weak
         clients' LOWEST (fedlora.tau2 estimator). R > KAPPA_G -> the run is SAFE2, else FAN. The probe never touches the
         training RNG, so the NR row equals the chosen arm's row exactly (checked by `check`).
Worlds (SPEC = per-client domain shift; weak = clients 3, 4):
  S1  IID (all 0)          A1 all 0.15         A2 all 0.35 (mixed, equal shift everywhere)
  S2  repo default (.35,.35,.35,.35,.8)        W8 weak-unique (.2,.2,.2,.8,.8)       W5 (.2,.2,.2,.5,.5)
Row: world, arm, seed, F_plain, F_PP2 (mean pi-uniform test xent, last 4 evals), blow flags, R, G (weak-gap ratio), gate.
usage: python d8_smallnet.py run SEED0 NSEEDS OUT.jsonl WORLD[,..] ARM[,..]     |   python d8_smallnet.py check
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
HP_COVER = (1.0, 0.5)
NB = 16                 # probe minibatches per client (8 + 8 halves), as fedlora.tau2
KAPPA_G = float(os.environ.get("D8_KAPPA", "1.0"))
SPECS = {"S1": [0.0] * 5, "A1": [0.15] * 5, "A2": [0.35] * 5, "S2": [0.35, 0.35, 0.35, 0.35, 0.8],
         "W8": [0.2, 0.2, 0.2, 0.8, 0.8], "W5": [0.2, 0.2, 0.2, 0.5, 0.5]}


BASE_SEED = int(os.environ.get("D8_BASE", "5999"))     # fixed base network (one pretrained model); -1 = repo make_world(seed)
_W0_CACHE = {}


def make_world_fixed(seed, base_seed=BASE_SEED):
    """sm.make_world with the base teacher T, the common shift, the logit offset and the pretrained student W0 drawn from
    base_seed (one fixed pretrained model, as GPT-2 in the LM runs), and the client shifts and samples drawn from seed.
    base_seed = -1: the repo's make_world(seed) (base net changes with the seed: dev1.jsonl)."""
    if base_seed < 0:
        return sm.make_world(seed)
    L, K, DIMS = sm.L, sm.K, sm.DIMS
    rb = np.random.default_rng(base_seed)
    T = [sm.he(rb, DIMS[l + 1], DIMS[l]) for l in range(L)]

    def lowrank(rng, l, scale, r=2):
        P = rng.normal(size=(DIMS[l + 1], r)) @ rng.normal(size=(r, DIMS[l]))
        return scale * P * np.linalg.norm(T[l]) / np.linalg.norm(P)
    common = [lowrank(rb, l, 0.5) for l in range(L)]
    Xref = rb.normal(size=(20000, DIMS[0]))
    off = -sm.forward(T, Xref)[0][-1].mean(0)
    if base_seed not in _W0_CACHE:
        rbs = np.random.default_rng([base_seed, 1])
        Xb = rbs.normal(size=(20000, DIMS[0]))
        yb = (sm.forward(T, Xb)[0][-1] + off).argmax(1)
        W0 = [sm.he(rbs, DIMS[l + 1], DIMS[l]) for l in range(L)]
        for s in range(6000):
            idx = rbs.integers(0, len(yb), 128)
            _, g = sm.loss_grads(W0, Xb[idx], yb[idx])
            lr = 0.2 if s < 4000 else 0.05
            W0 = [W0[l] - lr * g[l] for l in range(L)]
        _W0_CACHE[base_seed] = W0
    W0 = [w.copy() for w in _W0_CACHE[base_seed]]
    rng = np.random.default_rng(seed)
    teachers = [[T[l] + common[l] + lowrank(rng, l, sm.SPEC[k]) for l in range(L)] for k in range(K)]

    def sample(teacher, n):
        X = rng.normal(size=(n, DIMS[0]))
        return X, (sm.forward(teacher, X)[0][-1] + off).argmax(1)
    train = [sample(teachers[k], sm.N_TRAIN[k]) for k in range(K)]
    test = [sample(teachers[k], 2000) for k in range(K)]
    return W0, train, test, rng


def rtr_accept(un, ref, c):
    cap = c * ref
    if un <= cap:
        return un, False
    return max(cap * cap / un, ref), True


def setup(world):
    out = h.setup("S2")
    sm.SPEC = list(SPECS[world])
    sm.N_TRAIN = np.array([2000, 800, 600, 400, 200]); sm.N_FRAC = sm.N_TRAIN / sm.N_TRAIN.sum()
    return out


def probe(core, S, train, seed, nb=NB):
    """cross-fitted heterogeneity at S: R = tau2_low/mu2_low (all clients), G = ||mu_W - mu_S||^2-hat / mu2_low (weak gap)."""
    rng = np.random.default_rng([seed, 5])
    W = core.weights(S)
    low = list(range(0, min(sm.LOWEST[k] for k in range(sm.K) if sm.LOWEST[k] > 0)))
    H1, H2 = [], []
    for k in range(sm.K):
        X, y = train[k]
        gs = []
        for _ in range(nb):
            idx = rng.integers(0, len(y), sm.BATCH)
            _, g = sm.loss_grads(W, X[idx], y[idx], 0)
            gs.append(np.concatenate([core.grad(g[l], l).ravel() for l in low]))
        G = np.array(gs)
        H1.append(G[: nb // 2].mean(0)); H2.append(G[nb // 2:].mean(0))
    H1, H2 = np.array(H1), np.array(H2)
    D = H1.shape[1]
    c1, c2 = H1 - H1.mean(0), H2 - H2.mean(0)
    tau2 = float((c1 * c2).sum(1).mean() / D)
    mu2 = float(0.25 * ((H1.mean(0) + H2.mean(0)) ** 2).sum() / D)         # fedlora.tau2's mu2 (plug-in)
    mu2x = float((H1.mean(0) * H2.mean(0)).sum() / D)                       # cross-fitted ||mu_bar||^2 (secondary)
    wk = [k for k in range(sm.K) if sm.LOWEST[k] > 0]
    sk = [k for k in range(sm.K) if sm.LOWEST[k] == 0]
    d1 = H1[wk].mean(0) - H1[sk].mean(0); d2 = H2[wk].mean(0) - H2[sk].mean(0)
    gap = float((d1 * d2).sum() / D)
    return dict(R=tau2 / mu2, G=gap / mu2, tau2=tau2, mu2=mu2, mu2x=mu2x)


def run(world, arm, seed, T=200, lr0=0.15, decay=60.0, eval_every=5):
    outage, depart = setup(world)
    sm.PI = np.full(sm.K, 1 / sm.K)
    pi = sm.PI
    W0, train, test, _ = make_world_fixed(seed)
    rng = np.random.default_rng(seed + 11)
    U, V = sm.core_bases(W0, train, rng)
    core = sm.Core(W0, U, V)
    L, K = sm.L, sm.K
    S = [np.zeros((U[l].shape[1], V[l].shape[1])) for l in range(L)]
    pr = probe(core, S, train, seed) if arm in ("NR", "PROBE") else {}
    if arm == "PROBE":
        return dict(world=world, arm=arm, seed=seed, **pr)
    run_arm = arm
    if arm == "NR":
        run_arm = "SAFE2" if pr["R"] > KAPPA_G else "FAN"
    present, drop, frac = sm.schedule(seed, T, outage, depart)
    tau_eff = float(pi @ sm.TAU)
    cover = run_arm == "SAFE2"
    naive = run_arm == "FAN"
    eta_s, beta = (1.0, 0.0) if naive else HP_COVER
    buf = [np.zeros_like(s) for s in S]
    num = [lr0 * s.copy() for s in S]; den = lr0
    hist_u = []
    x_start = float(np.mean([sm.xent(core.weights(S), *test[k]) for k in range(K)]))
    evals = {"plain": [], "PP2": []}
    dead = False
    for t in range(T):
        lr = lr0 / (1 + t / decay)
        reps, acts = {}, {}
        for k in range(K):
            if not present[t, k]:
                continue
            steps, low = sm.TAU[k], sm.LOWEST[k]
            if cover and sm.LOWEST[k] > 0:
                steps, low = max(1, steps // 2), 0
            if drop[t, k]:
                steps = int(frac[t, k] * steps)
                if steps == 0 or naive:
                    continue
            reps[k], _, _ = dfc.local(core, S, k, steps, lr, train, rng, None, low)
            acts[k] = steps
        if reps:
            nb, rep_min2 = [None] * L, 0.0
            upd = []
            for l in range(L):
                ks = [k for k in sorted(reps) if l in reps[k]]
                if not ks:
                    nb[l] = None
                    continue
                if naive:
                    w = sm.N_FRAC[ks] / sm.N_FRAC[ks].sum()
                    nb[l] = sum(wk * (-reps[k][l] * lr * acts[k]) for wk, k in zip(w, ks))
                else:
                    w = pi[ks] / pi[ks].sum()
                    ys = [reps[k][l] for k in ks]
                    nr = np.array([np.linalg.norm(y) for y in ys])
                    cap = KAPPA * float(np.median(nr))
                    ys = [y * min(1.0, cap / max(n_, 1e-30)) for y, n_ in zip(ys, nr)]
                    rep_min2 += min(float(np.linalg.norm(y)) ** 2 for y in ys)
                    gl = sum(wk * y for wk, y in zip(w, ys))
                    nb[l] = beta * buf[l] - lr * tau_eff * gl
                upd.append(l)
            f = 1.0
            if cover:
                un = eta_s * float(np.sqrt(sum(float((nb[l] ** 2).sum()) for l in upd)))
                ref = float(np.median(hist_u[-TR_WIN:])) if hist_u else eta_s * lr * tau_eff * rep_min2 ** 0.5
                capped = False
                if ref > 0 and un > 0:
                    acc, capped = rtr_accept(un, ref, TR_C)
                    if capped:
                        f = acc / un
                hist_u.append(ref if capped else un)
            for l in upd:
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
    out = dict(world=world, arm=arm, seed=seed, base=BASE_SEED, x0=x_start, ran=run_arm, kappa_g=KAPPA_G if arm == "NR" else None, **pr)
    for d in ("plain", "PP2"):
        xs = np.array(evals[d]) if evals[d] else np.array([np.inf])
        fin = (not dead) and np.all(np.isfinite(xs))
        out[f"F_{d}"] = float(xs[-4:].mean()) if fin else None
        out[f"blow_{d}"] = bool((not fin) or (xs > x_start + 1.0).any())
    return out


def _job(a):
    return run(*a)


def check():
    """NR row == chosen arm's row bitwise (probe RNG is separate), on one alike and one heterogeneous world."""
    for world in ("S1", "W8"):
        r = run(world, "NR", 6999, T=20)
        b = run(world, r["ran"], 6999, T=20)
        assert r["F_plain"] == b["F_plain"] and r["F_PP2"] == b["F_PP2"], (world, r, b)
        print(f"check ok: {world} NR ran {r['ran']} (R {r['R']:.3f}) == {b['arm']} bitwise, F {r['F_plain']:.6f}")


if __name__ == "__main__":
    if sys.argv[1] == "check":
        check()
        sys.exit(0)
    s0, ns, outp = int(sys.argv[2]), int(sys.argv[3]), sys.argv[4]
    worlds = sys.argv[5].split(",")
    arms = sys.argv[6].split(",")
    jobs = [(wd, a, s) for wd in worlds for s in range(s0, s0 + ns) for a in arms]
    procs = int(os.environ.get("PROCS", "6"))
    with Pool(procs) as p, open(outp, "a") as fo:
        for r in p.imap_unordered(_job, jobs):
            fo.write(json.dumps(r) + "\n"); fo.flush()
    print("done", len(jobs))
