"""strategic_smallnet.py - research direction #2 (02_math/12_strategic_clients.md) on the small net (2026-11-27).

A trimmed copy of dfc_smallnet.run (Kalman memory "-k<r>", DQ "-dq-tz", same RNG streams; with no attack and no new
suffix it reproduces dfc_smallnet.run exactly, checked by `check`) plus:
  -cap<c>   DQ weights water-filled under w_k <= c p_k (12 Thm S4(a); dfc_smallnet's -dqc<c> bisection, same weights)
  -shat     the server ignores the self-reported s2_k: every s2 the server uses (s2bar -> v_k, the z-spread noise term,
            the Kalman Robs / q) is the common per-layer s2-hat = median of the round's reported s2 over >= 3 reporters
            (else the previous value, else the minimum report). Same rule as code/lm/dc_arms.py -shat.
Attacks (one strategic client a, 12 §3), self-reports only; the attacker trains honestly:
  nlie   reports n_a = 1e9   (v_a = B s2bar_a / n_a -> ~0)
  nslie  nlie + reports s2_a x 1e4 (inflates the tau2 noise term -> tau2-hat = 0 -> inverse-variance capture, Thm S2)
  zfree  (exploratory, 12 §6 channel iv) the attacker ignores its own DC correction and sends the exaggerated first-step
         gradient z_a <- z_a + 3 (z_a - zbar_others) (zbar_others = pi-mean of the other reporters' z this round, oracle
         worst case): a lie in the offset memory; its y is honest (uncorrected local SGD).
Measures per run: uniform test xent (F_pi stand-in, last 4 evals, plain iterate), honest-only xent (mean over k != a),
attacker's own xent, and the attacker's realised aggregation share W_a (mean over rounds and layers of w_a / sum w over
rounds where a reported) and its max weight ratio w_a / p_a.
usage: strategic_smallnet.py check | tune OUT | eval TUNE SEED0 NSEEDS OUT        env WORLDS, ARMS, PROCS
"""
import os
import sys
import json
os.environ.setdefault("OMP_NUM_THREADS", "1")
os.environ.setdefault("OPENBLAS_NUM_THREADS", "1")
sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)), ".."))
from multiprocessing import Pool  # noqa: E402
import numpy as np  # noqa: E402
import smallnet as sm  # noqa: E402
import harness as h  # noqa: E402
import dfc_smallnet as dfc  # noqa: E402

ARMS = ["EBDFC-k0.4", "EBDFC-k0.4-dq-tz", "EBDFC-k0.4-dq-tz-cap2-shat"]
ATT = [("none", None), ("nslie", 0), ("nslie", 3), ("nlie", 0), ("nlie", 3)]
GRID = h.MOM_GRID
TUNE_SEEDS = h.TUNE_SEEDS


def run(world, arm, seed, hp, attack="none", a_idx=None, T=200, lr0=0.15, decay=60.0, eval_every=5):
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
    _, slr, mom = hp
    plain_step = slr == 1.0 and mom == 0.0
    buf = [np.zeros_like(s) for s in S]
    toks = arm.split("-")
    cap = next((float(t[3:]) for t in toks if t.startswith("cap")), None)
    shat_on = "shat" in toks
    base = "-".join(t for t in toks if not t.startswith("cap") and t != "shat")
    dfcon = base.startswith("EBDFC")
    assert dfcon and "-k" in base
    kr = float(base.split("-k")[1].split("-")[0])
    dq = "-dq" in base
    assert not dq or "-tz" in base
    assert base in (f"EBDFC-k{base.split('-k')[1].split('-')[0]}", f"EBDFC-k{base.split('-k')[1].split('-')[0]}-dq-tz"), arm
    s2last = np.zeros(L)
    dh = [[np.zeros_like(S[l]) for l in range(L)] for _ in range(K)]
    nn = np.zeros((K, L)); Vv = np.full((K, L), 1e6); lam = np.zeros((K, L)); tau2 = np.zeros(L)
    nk = sm.N_TRAIN.astype(float)
    if attack in ("nlie", "nslie"):
        nk[a_idx] = 1e9
    s2bar = np.full((K, L), np.nan); tau2pop = np.zeros(L)
    zq = np.zeros(L); zn = np.zeros(L); zd = np.zeros(L)
    shat = np.full(L, np.nan)
    led_w, led_n, wratio = 0.0, 0, 0.0

    def vk(l):
        return sm.BATCH * s2bar[:, l] / nk

    def dqw(ks, l):
        ks = list(ks)
        v = vk(l)[ks]
        ok = np.isfinite(v)
        p = np.array([pi[k] for k in ks]); p = p / p.sum()
        if ok.sum() < 1 or t < dfc.DQ_WARM:
            return p
        w = p.copy()
        w[ok] = p[ok].sum() * dfc.dq_weights(p[ok], tau2pop[l], v[ok], cap)
        return w

    hist = []
    for t in range(T):
        lr = lr0 / (1 + t / decay)
        if dq:
            wg = [dqw(range(K), l) for l in range(L)]
            cbar = [sum(wg[l][j] * lam[j, l] * dh[j][l] for j in range(K)) for l in range(L)]
        else:
            cbar = [sum(pi[j] * lam[j, l] * dh[j][l] for j in range(K)) for l in range(L)]
        corr = [[-(lam[k, l] * dh[k][l] - cbar[l]) for l in range(L)] for k in range(K)]
        reps, zs, s2s = {}, {}, {}
        kobs = {}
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
            reps[k], zs[k], s2s[k] = dfc.local(core, S, k, steps, lr, train, rng,
                                               None if (attack == "zfree" and k == a_idx) else corr[k], low)
        if attack == "zfree" and a_idx in zs and len(zs) >= 2:
            oth = [k for k in zs if k != a_idx]
            po = np.array([pi[k] for k in oth]); po = po / po.sum()
            zs[a_idx] = {l: zs[a_idx][l] + 3.0 * (zs[a_idx][l] - sum(p_ * zs[k][l] for p_, k in zip(po, oth)))
                         for l in zs[a_idx]}
        if attack == "nslie" and a_idx in s2s:
            s2s[a_idx] = {l: v * 1e4 for l, v in s2s[a_idx].items()}
        if shat_on:                                              # server-side common s2-hat per layer
            for l in range(L):
                ks = [k for k in s2s if l in s2s[k]]
                if not ks:
                    continue
                vals = np.array([s2s[k][l] for k in ks])
                if len(ks) >= 3:
                    shat[l] = float(np.median(vals))
                elif not np.isfinite(shat[l]):
                    shat[l] = float(vals.min())
            s2s = {k: {l: float(shat[l]) for l in s2s[k]} for k in s2s}
        if dq:
            for k in reps:
                for l in s2s[k]:
                    s2bar[k, l] = s2s[k][l] if np.isnan(s2bar[k, l]) else \
                        dfc.DQ_EWMA * s2bar[k, l] + (1 - dfc.DQ_EWMA) * s2s[k][l]
            for l in range(L):
                ks = [k for k in reps if l in reps[k]]
                if len(ks) < 2:
                    continue
                p = np.array([pi[k] for k in ks]); p = p / p.sum()
                zbar = sum(pk_ * zs[k][l] for pk_, k in zip(p, ks))
                Qz = float(sum(pk_ * np.mean((zs[k][l] - zbar) ** 2) for pk_, k in zip(p, ks)))
                nz = float(sum(pk_ * (1 - pk_) * (s2s[k][l] + vk(l)[k]) for pk_, k in zip(p, ks)))
                dz = 1 - float((p ** 2).sum())
                if zd[l] == 0:
                    zq[l], zn[l], zd[l] = Qz, nz, dz
                else:
                    zq[l] = dfc.DQ_EWMA * zq[l] + (1 - dfc.DQ_EWMA) * Qz
                    zn[l] = dfc.DQ_EWMA * zn[l] + (1 - dfc.DQ_EWMA) * nz
                    zd[l] = dfc.DQ_EWMA * zd[l] + (1 - dfc.DQ_EWMA) * dz
                tau2pop[l] = max((zq[l] - zn[l]) / zd[l], 0.0)
        for l in range(L):
            ks = [k for k in reps if l in reps[k]]
            if not ks:
                continue
            w = dqw(ks, l) if dq else np.array([pi[k] for k in ks])
            if a_idx is not None and a_idx in ks:
                i = ks.index(a_idx)
                led_w += float(w[i] / w.sum()); led_n += 1
                pn = np.array([pi[k] for k in ks]); pn = pn / pn.sum()
                wratio = max(wratio, float(w[i] / w.sum() / pn[i]))
            g = sum(wk * reps[k][l] for wk, k in zip(w, ks)) / w.sum()
            delta = -lr * tau_eff * g
            if plain_step:
                S[l] = S[l] + delta
            else:
                buf[l] = mom * buf[l] + delta
                S[l] = S[l] + slr * buf[l]
            kobs[l] = (ks, {k: zs[k][l] for k in ks}, np.mean([s2s[k][l] for k in ks]))
        for l in range(L):                                       # Kalman memory (dfc_smallnet -k<r>)
            if l in kobs and len(kobs[l][0]) >= 2:
                ks, zl, s2l = kobs[l]
                s2last[l] = s2l
                pr = np.array([pi[k] for k in ks]); pn = pr / pr.sum()
                chat = sum(p * (zl[k] - dh[k][l]) for p, k in zip(pn, ks))
                sp2 = float((pn ** 2).sum())
                for p, k in zip(pn, ks):
                    e = zl[k] - chat
                    Robs = s2l * (1 - 2 * p + sp2)
                    nn[k, l] += 1
                    if nn[k, l] == 1:
                        gain, Vpost = 1.0, Robs
                    else:
                        gain = Vv[k, l] / max(Vv[k, l] + Robs, 1e-300); Vpost = (1 - gain) * Vv[k, l]
                    dh[k][l] = dh[k][l] + gain * (e - dh[k][l])
                    Vv[k, l] = Vpost
            seen = [k for k in range(K) if nn[k, l] > 0]
            if not seen:
                continue
            q = kr * s2last[l]
            pk = np.array([pi[k] for k in seen]); pk = pk / pk.sum()
            dbar = sum(p * dh[k][l] for p, k in zip(pk, seen))
            Q = float(sum(p * np.mean((dh[k][l] - dbar) ** 2) for p, k in zip(pk, seen)))
            Vt = float(sum(p * (1 - p) * min(Vv[k, l], 1e3) for p, k in zip(pk, seen)))
            dd = 1 - float((pk ** 2).sum())
            tau2[l] = max((Q - Vt) / dd, 0.0) if dd > 1e-9 else 0.0
            for k in seen:
                Vv[k, l] += q
                lam[k, l] = tau2[l] / (tau2[l] + Vv[k, l])
        if t % eval_every == eval_every - 1:
            Ws = core.weights(S)
            hist.append([sm.xent(Ws, *test[k]) for k in range(K)])
    xs = np.array(hist[-4:])
    if not np.all(np.isfinite(xs)):
        return dict(world=world, arm=arm, seed=seed, hp=list(hp), attack=attack, att=a_idx, xent=None)
    pc = xs.mean(0)
    hon = [k for k in range(K) if k != a_idx]
    return dict(world=world, arm=arm, seed=seed, hp=list(hp), attack=attack, att=a_idx, xent=float(pc.mean()),
                hon=float(pc[hon].mean()), own=float(pc[a_idx]) if a_idx is not None else None, pc=pc.tolist(),
                W=led_w / max(led_n, 1) if a_idx is not None else None, wratio=wratio if a_idx is not None else None)


def _job(a):
    try:
        with np.errstate(over="ignore", invalid="ignore", divide="ignore"):
            return run(*a)
    except (FloatingPointError, np.linalg.LinAlgError, ValueError) as ex:
        return dict(world=a[0], arm=a[1], seed=a[2], hp=list(a[3]), attack=a[4], att=a[5], xent=None, error=str(ex))


def kkey(r):
    return (r["world"], r["arm"], r["seed"], tuple(r["hp"]), r["attack"], r["att"])


def pool_map(jobs, out, procs):
    done = set()
    if os.path.exists(out):
        done = {kkey(json.loads(x)) for x in open(out)}
    todo = [j for j in jobs if (j[0], j[1], j[2], tuple(j[3]), j[4], j[5]) not in done]
    with Pool(procs) as pool, open(out, "a") as f:
        for r in pool.imap_unordered(_job, todo):
            f.write(json.dumps(r) + "\n"); f.flush()


def best_hp(tune_file):
    sc = {}
    for line in open(tune_file):
        r = json.loads(line)
        sc.setdefault((r["world"], r["arm"], tuple(r["hp"])), []).append(np.inf if r["xent"] is None else r["xent"])
    best = {}
    for (w, a, hp), v in sc.items():
        m = float(np.mean(v))
        if (w, a) not in best or m < best[(w, a)][1]:
            best[(w, a)] = (hp, m)
    return best


if __name__ == "__main__":
    mode = sys.argv[1]
    procs = int(os.environ.get("PROCS", "3"))
    worlds = os.environ.get("WORLDS", "S2 Q").split()
    arms = os.environ.get("ARMS", ",".join(ARMS)).split(",")
    if mode == "check":                                          # reproduces dfc_smallnet.run (no attack, old arms)
        for a in ("EBDFC-k0.4", "EBDFC-k0.4-dq-tz"):
            r1 = dfc.run("Q", a, 330, ("mom", 0.3, 0.5), T=40)["plain"]["xent"]
            r2 = run("Q", a, 330, ("mom", 0.3, 0.5), T=40)["xent"]
            print(a, r1, r2, "SAME (|d| < 1e-12; summation order of the mean)" if abs(r1 - r2) < 1e-12 else "DIFFERENT", flush=True)
    elif mode == "tune":
        jobs = [(w, a, sd, hp, "none", None) for w in worlds for a in arms for hp in GRID for sd in TUNE_SEEDS]
        pool_map(jobs, sys.argv[2], procs)
    elif mode == "zfree":                                      # exploratory: zfree ATTACK_FILE TUNE SEED0 NSEEDS OUT
        best = best_hp(sys.argv[2])
        s0, ns = int(sys.argv[3]), int(sys.argv[4])
        jobs = [(w, a, sd, best[(w, a)][0], att, ai) for w in worlds for a in arms for sd in range(s0, s0 + ns)
                for att, ai in (("none", None), ("zfree", 0), ("zfree", 3)) if (w, a) in best]
        pool_map(jobs, sys.argv[5], procs)
    elif mode == "eval":
        best = best_hp(sys.argv[2])
        s0, ns = int(sys.argv[3]), int(sys.argv[4])
        for (w, a), (hp, m) in sorted(best.items()):
            print(f"tuned {w:3s} {a:28s} hp {hp} tune-xent {m:.4f}", flush=True)
        jobs = [(w, a, sd, best[(w, a)][0], att, ai) for w in worlds for a in arms for sd in range(s0, s0 + ns)
                for att, ai in ATT if (w, a) in best]
        pool_map(jobs, sys.argv[5], procs)
