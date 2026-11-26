"""fedlora_dc.py - COVER+DC, COVER+DC+DQ and the PP2 deployment on GPT-2 small (FFA-LoRA, fedlora.py protocol).

Two execution paths, ONE server logic (code/lm/dc_arms.py):
  reference (default)  one run at a time on the frozen code/lm/fedlora.py (imported, never edited; md5 checked):
                       make_world, Fed (model, sketch, Fed.local, evaluate), alloc, clip_reports. Baseline arms
                       (COVER-clip, FedNova-clip) train with Fed.local, i.e. the code path of fedlora.run.
  --engine fast        up to R runs of one (world, family) in lockstep on the batched engine code/lm/fedlora_fast.py
                       (verified against fedlora.py by the preregistered Part A check, lm6_analysis.txt).
Arms (dc_arms.Arm): COVER-clip, FedNova-clip, FedAvg-n (naive n-weighted averaging of raw deltas) (baselines); EBDFC-k0.4-clip = COVER+DC (drift-aware memory q = 0.4 s2);
  EBDFC-k0.4-dq-tz-clip = COVER+DC+DQ; COVER-dq-clip = COVER+DQ; other -k<r> values for the memory knob.
DC/DQ arms use the COVER step allocation, the same RNG streams as COVER (paired), and a first local step computed as two
half-batch means of the SAME minibatch (gives z_k and s2_k; equal to the full-batch mean in exact arithmetic).
Every run is evaluated twice from the same trajectory: the plain iterate (row arm=<arm>, deploy=plain) and the PP2
average (row arm=<arm>+PP2, deploy=PP2; evaluated at the last 4 eval marks only, which is all the metric uses).
Worlds: X, H, S1 (fedlora.py) and Q / QX (data-rich client 0), L (client 4 departs) - see WSPEC.
Rows have the fedlora.py format (+ deploy, dc diagnostics), files <tag>_w<node><wid>.jsonl in code/results/lm/.

  python code/lm/fedlora_dc.py run --stage tune --arms EBDFC-k0.4-clip --worlds X --seeds 100 101 102 --hps 1.0,0.5 \\
      --T 40 --tag dcp --node d [--engine fast --R 4]
  python code/lm/fedlora_dc.py equiv --arms COVER-clip FedNova-clip --T 10   (reference-dc vs fedlora.run, shared A)
  python code/lm/fedlora_dc.py equiv_fast --arms COVER-clip EBDFC-k0.4-clip --seeds 100 101 102 --T 15  (engine vs ref)
  python code/lm/fedlora_dc.py profile --R 1 4 8 --T 4            (engine timing per R; one process per GPU)
"""
import os
import sys
import json
import time
import argparse
import hashlib
import subprocess
import numpy as np
import torch

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, HERE)
import fedlora as FL                                   # noqa: E402
import dc_arms as DC                                   # noqa: E402

FL_MD5 = "e5e4be071253ae2d732dcbc2b375e8f0"
L, K, BATCH, PI = FL.L, FL.K, FL.BATCH, FL.PI
N_DEFAULT = FL.N_TRAIN.copy()
# Worlds: X/H/S1 exactly as fedlora.py. New (problem statement), same compute budgets / availability as fedlora.py:
#   Q   data-rich: client 0 (a strong device: 40 steps, full depth) holds 60 % of the data, n = 2400/400/400/400/400
#       (shares .6/.1/.1/.1/.1), rho = 0.5 (H mixing). QX: the same with rho = 1 (X mixing).
#   L   permanent departure: X (rho = 1, every client's data unique) and weak client 4 (code) leaves for good at round
#       int(0.375 T) (= 15 at T = 40, the small-net world L's departure round); it stays in the F_pi metric.
WSPEC = {"X": dict(rho=1.0), "H": dict(rho=0.5), "S1": dict(rho=0.0),
         "Q": dict(rho=0.5, n=[2400, 400, 400, 400, 400]), "QX": dict(rho=1.0, n=[2400, 400, 400, 400, 400]),
         "L": dict(rho=1.0, depart=(4, 0.375))}


def setup_world(world):
    """Sets fedlora's N_TRAIN / N_FRAC for this world (make_world, FedAvg-n weights, mixt metric, DQ n_k read them)
    and returns (rho, depart). X/H/S1 restore fedlora.py's values exactly."""
    w = WSPEC[world]
    FL.N_TRAIN = np.array(w.get("n", N_DEFAULT), dtype=N_DEFAULT.dtype)
    FL.N_FRAC = FL.N_TRAIN / FL.N_TRAIN.sum()
    return w["rho"], w.get("depart")


def apply_depart(present, depart, T):
    if depart is not None:
        present[int(depart[1] * T):, depart[0]] = False
    return present


def check_frozen():
    md5 = hashlib.md5(open(os.path.join(HERE, "fedlora.py"), "rb").read()).hexdigest()
    assert md5 == FL_MD5, f"fedlora.py md5 {md5} is not the frozen version"


def eval_marks(T, eval_every=5):
    """fedlora.run's eval rule; returns (marks, last4) as sets of rounds e = t+1."""
    m = [e for e in range(1, T + 1) if e % eval_every == 0 and (e > T - 4 * eval_every or e % (2 * eval_every) == 0)]
    return set(m), set(m[-4:])


def summarize(world, arm, seed, hp, T, lr0, decay, sketch, hist, ce0, acc0, steps_log, secs, extra):
    ce = np.array([h[1] for h in hist[-4:]])
    acc = np.array([h[2] for h in hist[-4:]])
    pc, pa = ce.mean(0), acc.mean(0)
    out = dict(world=world, arm=arm, seed=seed, hp=list(hp), T=T, lr0=lr0, decay=decay, sketch=sketch,
               pc=pc.tolist(), pacc=pa.tolist(), xent=float(pc.mean()), worst=float(pc.max()),
               weak=float(pc[3:].mean()), mixt=float(pc @ FL.N_FRAC), acc=float(pa.mean()), worst_acc=float(pa.min()),
               jitter=float(ce.mean(1).std()), base_pc=list(ce0), base_acc=list(acc0), steps=steps_log.sum(0).tolist(),
               hist=[(t, c) for t, c, _ in hist], secs=secs)
    out.update(extra)
    return out


def failed(world, arm, seed, hp, **kw):
    return dict(world=world, arm=arm, seed=seed, hp=list(hp), ok=False, xent=float("inf"), **kw)


# ================================================================ reference path (frozen fedlora.py)
def local_ref(fed, theta, data, steps, lowest, lr, rng, corr):
    """fedlora.Fed.local (plain SGD on B of layers >= lowest, same RNG draws), except: step 0's gradient is the mean of
    the two half-batch gradients of the same minibatch (-> z_l, s2_l), and every step uses g + corr_l (corr: per-layer
    flat tensors or None). Returns (reports, raw deltas, z, s2) in Fed.local's format."""
    LS = FL.LOSS_SCALE
    fed.set(theta)
    tr = [b for l in range(lowest, L) for b in fed.B[l]]
    shapes = [[b.shape for b in fed.B[l]] for l in range(L)]
    cs = None if corr is None else [b for l in range(lowest, L) for b in DC.split_like(corr[l], shapes[l])]
    for b in tr:
        b.requires_grad_(True)
    z, s2, hb = {}, {}, BATCH // 2
    for s in range(steps):
        idx = rng.integers(0, len(data), BATCH)
        if s == 0:
            ga = torch.autograd.grad(fed.loss(fed.ids(data[idx[:hb]])), tr)
            gb = torch.autograd.grad(fed.loss(fed.ids(data[idx[hb:]])), tr)
            gs = [0.5 * (a + b) for a, b in zip(ga, gb)]
            for i, l in enumerate(range(lowest, L)):
                za, zb = DC.flat(ga[3 * i: 3 * i + 3]) / LS, DC.flat(gb[3 * i: 3 * i + 3]) / LS
                z[l] = 0.5 * (za + zb)
                s2[l] = float(((za - zb) ** 2).mean()) / 4
        else:
            gs = torch.autograd.grad(fed.loss(fed.ids(data[idx])), tr)
        with torch.no_grad():
            for i, (b, g) in enumerate(zip(tr, gs)):
                b.sub_(g, alpha=lr / LS)
                if cs is not None:
                    b.sub_(cs[i], alpha=lr)
    for b in tr:
        b.requires_grad_(False)
    raw = {l: [b.detach() - v for b, v in zip(fed.B[l], theta[l])] for l in range(lowest, L)}
    rep = {l: [-d / (lr * steps) for d in raw[l]] for l in raw}
    return rep, raw, z, s2


def run_ref(fed, pools, world, arm_name, seed, hp, T, lr0, decay, eval_every=5, keep_theta=False, sketch="all"):
    """fedlora.run with the dc_arms server logic and the PP2 deployment. Returns [plain row, PP2 row]."""
    t0 = time.time()
    arm = DC.Arm(arm_name)
    rho, depart = setup_world(world)
    train, test = FL.make_world(pools, rho, seed)
    fed.set_sketch(train, np.random.default_rng([seed, 2]), reach=sketch == "reach")
    srng = np.random.default_rng(seed)
    present = srng.random((T, K)) < FL.AVAIL
    drop, frac = srng.random((T, K)) < FL.MIDDROP, srng.random((T, K))
    present = apply_depart(present, depart, T)
    U = np.random.default_rng([seed, 3]).random((T, K))
    tau_eff = float(PI @ FL.TAU)
    theta, buf = fed.zeros(), fed.zeros()
    st = DC.DCState(arm, fed.D, fed.dev) if arm.needs_z else None
    pp = DC.PP2(theta, lr0)
    marks, last4 = eval_marks(T, eval_every)
    te = time.time()
    ce0, acc0 = fed.evaluate(theta, test)
    t_eval, n_eval, t_setup = time.time() - te, 1, te - t0
    hist, hist_pp, steps_log = [], [], np.zeros((T, K), int)
    for t in range(T):
        lr = lr0 / (1 + t / decay)
        corr = st.corrections(t) if st is not None else None
        reps, raws, zs, s2s = {}, {}, {}, {}
        for k in range(K):
            if not present[t, k]:
                continue
            steps, low = FL.alloc(arm.alloc_arm, k, t, U)
            if steps == 0:
                continue
            if drop[t, k]:
                steps = int(frac[t, k] * steps)
                if steps == 0 or arm.naive:
                    continue
            steps_log[t, k] = steps
            rng = np.random.default_rng([seed, t, k, 7])
            if arm.needs_z:
                reps[k], raws[k], zs[k], s2s[k] = local_ref(fed, theta, train[k], steps, low, lr, rng,
                                                      corr[k] if corr is not None else None)
            else:
                reps[k], raws[k] = fed.local(theta, train[k], steps, low, lr, rng)
        with torch.no_grad():
            DC.server_round(arm, st, theta, buf, reps, zs, s2s, lr, t, hp, tau_eff, raws=raws)
            pp.update(theta, t, lr0, decay)
        e = t + 1
        if e in marks:
            te = time.time()
            ce, acc = fed.evaluate(theta, test)
            n_eval += 1
            if not np.all(np.isfinite(ce)):
                return [failed(world, arm_name, seed, hp, deploy="plain"),
                        failed(world, arm_name + "+PP2", seed, hp, deploy="PP2")]
            hist.append((t, ce, acc))
            if e in last4:
                cp, ap = fed.evaluate(pp.theta(), test)
                hist_pp.append((t, cp, ap))
                n_eval += 1
            t_eval += time.time() - te
    secs = time.time() - t0
    dc = st.diag if st is not None else {}
    tm = dict(setup=t_setup, round=(secs - t_setup - t_eval) / T, eval=t_eval / n_eval)
    rows = [summarize(world, arm_name, seed, hp, T, lr0, decay, sketch, hist, ce0, acc0, steps_log, secs,
                      dict(deploy="plain", engine="ref", dc=dc, timing=tm))]
    if all(np.all(np.isfinite(h[1])) for h in hist_pp):
        rows.append(summarize(world, arm_name + "+PP2", seed, hp, T, lr0, decay, sketch, hist_pp, ce0, acc0,
                              steps_log, secs, dict(deploy="PP2", engine="ref")))
    else:
        rows.append(failed(world, arm_name + "+PP2", seed, hp, deploy="PP2"))
    if keep_theta:
        rows[0]["_theta"] = [[v.detach().float().cpu().numpy() for v in th] for th in theta]
    return rows


# ================================================================ engine path (fedlora_fast.py, R runs in lockstep)
def _loss_nb(eng, ids, A, Bm, Rn):
    """Engine.loss for a minibatch of nb = ids.shape[1] sequences per run (half batches of step 0)."""
    from torch.utils.checkpoint import checkpoint
    FF = sys.modules["fedlora_fast"]
    nb = ids.shape[1]
    h = eng.hidden(eng.Pt, ids, A, Bm, Rn, eng.dt).view(Rn, nb, FF.SEQ, FF.D)[:, :, :-1].reshape(Rn, -1, FF.D)
    tgt = ids[:, :, 1:].reshape(Rn, -1)
    return sum(checkpoint(eng._ce, h[r], tgt[r], eng.Pt["wte_dt"], eng.dt, use_reentrant=False)
               for r in range(Rn)) * eng.scale


def local_fast(eng, Theta, A, low, lr, steps, data, rngs, corr, need_z):
    """Engine.local (lockstep, ragged steps masked, same RNG draws) plus the DC first step / correction as local_ref.
    corr: per (l, j) stacks (R, out, r) or None. Returns Bloc, z[r]{l: flat}, s2[r]{l: float}."""
    Rn = len(steps)
    Bloc = [[t.clone() for t in Theta[l]] for l in range(L)]
    tr = [b for l in range(low, L) for b in Bloc[l]]
    cs = None if corr is None else [c for l in range(low, L) for c in corr[l]]
    for b in tr:
        b.requires_grad_(True)
    z, s2 = [dict() for _ in range(Rn)], [dict() for _ in range(Rn)]
    hb = BATCH // 2
    for j in range(int(steps.max())):
        act = steps > j
        ids = np.empty((Rn, BATCH, FL.SEQ), np.int64)
        for r in range(Rn):
            if act[r]:
                ids[r] = data[r][rngs[r].integers(0, len(data[r]), BATCH)]
            else:
                ids[r] = data[r][:BATCH]
        idt = torch.from_numpy(ids).to(eng.dev)
        if j == 0 and need_z:
            ga = torch.autograd.grad(_loss_nb(eng, idt[:, :hb], A, Bloc, Rn), tr)
            gb = torch.autograd.grad(_loss_nb(eng, idt[:, hb:], A, Bloc, Rn), tr)
            gs = [0.5 * (a + b) for a, b in zip(ga, gb)]
            for i, l in enumerate(range(low, L)):
                za = torch.cat([g.reshape(Rn, -1) for g in ga[3 * i: 3 * i + 3]], 1).float() / eng.scale
                zb = torch.cat([g.reshape(Rn, -1) for g in gb[3 * i: 3 * i + 3]], 1).float() / eng.scale
                zl = 0.5 * (za + zb)
                s2l = (((za - zb) ** 2).mean(1) / 4).tolist()
                for r in range(Rn):
                    if act[r]:
                        z[r][l], s2[r][l] = zl[r], s2l[r]
        else:
            gs = torch.autograd.grad(eng.loss(idt, A, Bloc, Rn), tr)
        mask = torch.from_numpy(act.astype(np.float32)).to(eng.dev).view(Rn, 1, 1)
        with torch.no_grad():
            for i, (b, g) in enumerate(zip(tr, gs)):
                b.sub_(g * mask, alpha=lr / eng.scale)
                if cs is not None:
                    b.sub_(cs[i] * mask, alpha=lr)
    for b in tr:
        b.requires_grad_(False)
    return Bloc, z, s2


def family(arm_name):
    """engine batches must share `lowest` per client: FedNova-type arms vs COVER-type arms (incl. all DC/DQ arms)."""
    return "FedNova" if DC.Arm(arm_name).alloc_arm.removesuffix("-clip") in ("FedNova", "FedAvg-n") else "COVER"


def run_fast(eng, fed, pools, world, members, T, lr0, decay, eval_every=5, sketch="all", fixedA=None, timing=None):
    """Independent runs in lockstep on the batched engine (fedlora_fast.run_batch + dc_arms).
    members: list of (arm, seed, hp), one world, one `family` (common `lowest`); arms and server steps may differ
    (the server step is per run). Runs with the same seed share one sketch A (computed once) and draw the same
    minibatches (same RNG streams, as the reference). If any member needs z, every member's first local step is the
    mean of the two half-batch gradients (equal to the full-batch gradient in exact arithmetic).
    fixedA: optional {seed: A (in, r) list} to share the sketch with reference runs (equivalence check).
    Returns rows, 2 per member (plain, PP2)."""
    import fedlora_fast as FF
    t0, Rn, dev = time.time(), len(members), eng.dev
    arms = [DC.Arm(m[0]) for m in members]
    seeds = [m[1] for m in members]
    hps = [tuple(m[2]) for m in members]
    assert len({family(m[0]) for m in members}) == 1, "one family (common lowest) per batch"
    rho, depart = setup_world(world)
    W = {s: FL.make_world(pools, rho, s) for s in sorted(set(seeds))}
    train, test = [W[s][0] for s in seeds], [W[s][1] for s in seeds]
    Aseed = {s: (fixedA[s] if fixedA else FF.sketch_A(fed, W[s][0], s, sketch == "reach")) for s in W}
    A32 = [[torch.stack([Aseed[s][l][j] for s in seeds]) for j in range(3)] for l in range(L)]
    Adt = [[a.to(eng.dt) for a in A32[l]] for l in range(L)]
    present, drop, frac, U = [], [], [], []
    for s in seeds:
        srng = np.random.default_rng(s)
        present.append(apply_depart(srng.random((T, K)) < FL.AVAIL, depart, T))
        drop.append(srng.random((T, K)) < FL.MIDDROP)
        frac.append(srng.random((T, K)))
        U.append(np.random.default_rng([s, 3]).random((T, K)))
    tau_eff = float(PI @ FL.TAU)
    Theta, buf = eng.zeros(Rn), eng.zeros(Rn)
    dims = [sum(FF.OUT) * FL.R for _ in range(L)]
    shp = [(FF.OUT[j], FL.R) for j in range(3)]
    sts = [DC.DCState(a, dims, dev) if a.needs_z else None for a in arms]
    any_z, any_dc = any(a.needs_z for a in arms), any(a.dfc for a in arms)
    zero_c = [torch.zeros(s, device=dev) for s in shp]
    pp = DC.PP2(Theta, lr0)
    marks, last4 = eval_marks(T, eval_every)
    te = time.time()
    ce0, acc0 = eng.evaluate(Theta, A32, test)
    t_eval, n_eval = time.time() - te, 1
    t_setup = te - t0
    hist, hist_pp = [[] for _ in range(Rn)], [[] for _ in range(Rn)]
    steps_log = [np.zeros((T, K), int) for _ in range(Rn)]
    dead = np.zeros(Rn, bool)
    t_rounds = 0.0
    for t in range(T):
        tr0 = time.time()
        lr = lr0 / (1 + t / decay)
        corr = [st.corrections(t) if st is not None else None for st in sts]
        reps, zs, s2s = [dict() for _ in range(Rn)], [dict() for _ in range(Rn)], [dict() for _ in range(Rn)]
        raws = [dict() for _ in range(Rn)]
        for k in range(K):
            steps, lows = np.zeros(Rn, int), np.zeros(Rn, int)
            for r in range(Rn):
                if not present[r][t, k] or dead[r]:
                    continue
                st_, low = FL.alloc(arms[r].alloc_arm, k, t, U[r])
                if st_ == 0:
                    continue
                if drop[r][t, k]:
                    st_ = int(frac[r][t, k] * st_)
                    if st_ == 0 or arms[r].naive:
                        continue
                steps[r], lows[r] = st_, low
                steps_log[r][t, k] = st_
            if steps.max() == 0:
                continue
            low = int(lows[steps > 0][0])
            assert np.all(lows[steps > 0] == low), "one family per batch: `lowest` must agree across runs"
            rngs = [np.random.default_rng([seeds[r], t, k, 7]) if steps[r] > 0 else None for r in range(Rn)]
            cst = None
            if any_dc:
                cst = [[torch.stack([DC.split_like(corr[r][k][l], shp)[j] if corr[r] is not None else zero_c[j]
                                     for r in range(Rn)]) for j in range(3)] for l in range(L)]
            Bloc, z, s2 = local_fast(eng, Theta, Adt, low, lr, steps, [train[r][k] for r in range(Rn)], rngs, cst,
                                     any_z)
            with torch.no_grad():
                for r in range(Rn):
                    if steps[r] > 0:
                        reps[r][k] = {l: [-(Bloc[l][j][r] - Theta[l][j][r]) / (lr * int(steps[r])) for j in range(3)]
                                      for l in range(low, L)}
                        if arms[r].naive:
                            raws[r][k] = {l: [Bloc[l][j][r] - Theta[l][j][r] for j in range(3)] for l in range(low, L)}
                        if arms[r].needs_z:
                            zs[r][k], s2s[r][k] = z[r], s2[r]
        with torch.no_grad():
            for r in range(Rn):
                th = [[Theta[l][j][r] for j in range(3)] for l in range(L)]
                bu = [[buf[l][j][r] for j in range(3)] for l in range(L)]
                DC.server_round(arms[r], sts[r], th, bu, reps[r], zs[r], s2s[r], lr, t, hps[r], tau_eff, raws=raws[r])
            pp.update(Theta, t, lr0, decay)
        t_rounds += time.time() - tr0
        e = t + 1
        if e in marks:
            te = time.time()
            ce, acc = eng.evaluate(Theta, A32, test)
            dead |= ~np.isfinite(ce).all(1)
            for r in range(Rn):
                hist[r].append((t, ce[r].tolist(), acc[r].tolist()))
            n_eval += 1
            if e in last4:
                cp, ap = eng.evaluate(pp.theta(), A32, test)
                for r in range(Rn):
                    hist_pp[r].append((t, cp[r].tolist(), ap[r].tolist()))
                n_eval += 1
            t_eval += time.time() - te
    secs = (time.time() - t0) / Rn
    tm = dict(setup=t_setup, round=t_rounds / T, eval=t_eval / n_eval, Rn=Rn,
              peak_gb=torch.cuda.max_memory_allocated() / 2 ** 30)
    if timing is not None:
        timing.update(tm)
    out = []
    for r, (a, s, hp) in enumerate(members):
        if dead[r]:
            out += [failed(world, a, s, hp, deploy="plain", engine="fast"),
                    failed(world, a + "+PP2", s, hp, deploy="PP2", engine="fast")]
            continue
        extra = dict(engine="fast", batch_R=Rn)
        dc = sts[r].diag if sts[r] is not None else {}
        out.append(summarize(world, a, s, hp, T, lr0, decay, sketch, hist[r], ce0[r].tolist(), acc0[r].tolist(),
                             steps_log[r], secs, dict(deploy="plain", dc=dc, timing=tm, **extra)))
        if all(np.all(np.isfinite(h[1])) for h in hist_pp[r]):
            out.append(summarize(world, a + "+PP2", s, hp, T, lr0, decay, sketch, hist_pp[r], ce0[r].tolist(),
                                 acc0[r].tolist(), steps_log[r], secs, dict(deploy="PP2", **extra)))
        else:
            out.append(failed(world, a + "+PP2", s, hp, deploy="PP2", engine="fast"))
    return out


# ================================================================ helpers for the checks
def fix_sketch(fed, train, seed, sketch="all"):
    """Run the reference sketch once, then make fed.set_sketch replay that A (the sketch SVD is not reproducible
    between calls, WORKLOG 2026-11-24). Returns (A in engine layout (in, r), restore function)."""
    fed.set_sketch(train, np.random.default_rng([seed, 2]), reach=sketch == "reach")
    A0 = [[a.detach().clone() for a in fed.A[l]] for l in range(L)]

    def replay(*a, **kw):
        fed.set(fed.zeros())
        with torch.no_grad():
            for l in range(L):
                for a_, v in zip(fed.A[l], A0[l]):
                    a_.copy_(v)
    fed.set_sketch = replay
    return [[a.T.contiguous().clone() for a in A0[l]] for l in range(L)], lambda: fed.__dict__.pop("set_sketch", None)


def theta_rel(a, b):
    num = sum(float(np.sum((x - y) ** 2)) for xa, ya in zip(a, b) for x, y in zip(xa, ya))
    den = sum(float(np.sum(x ** 2)) for xa in a for x in xa)
    return (num / max(den, 1e-30)) ** 0.5


def parse_hps(hps):
    return [tuple(float(x) for x in h.split(",")) for h in hps]


def jobs(args):
    picks = FL.pick(args.tune_tag) if args.stage == "eval" else {}
    J = []
    for w in args.worlds:
        for a in args.arms:
            if args.stage == "tune":
                grid = parse_hps(args.hps) if args.hps else [tuple(h) for h in FL.MOM_GRID]
            else:
                grid = [tuple(picks[f"{w}|{args.hp_arm or a}"])]
            for hp in grid:
                for sd in args.seeds:
                    J.append((w, a, sd, hp))
    return J


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("cmd", choices=["run", "equiv", "equiv_fast", "profile"])
    ap.add_argument("--stage", choices=["tune", "eval"], default="tune")
    ap.add_argument("--arms", nargs="+", default=["COVER-clip", "EBDFC-k0.4-clip"])
    ap.add_argument("--worlds", nargs="+", default=["X"])
    ap.add_argument("--seeds", nargs="+", type=int, default=[100])
    ap.add_argument("--hps", nargs="+", default=None, help="tune stage: server (eta_s,beta) grid, e.g. 1.0,0.5 1.0,0.0")
    ap.add_argument("--lr0", type=float, default=FL.CFG["lr0"])
    ap.add_argument("--T", type=int, default=FL.CFG["T"])
    ap.add_argument("--decay", type=float, default=FL.CFG["decay"])
    ap.add_argument("--tag", default="dcdev")
    ap.add_argument("--tune_tag", default=None)
    ap.add_argument("--hp_arm", default=None)
    ap.add_argument("--sketch", choices=["all", "reach"], default="all")
    ap.add_argument("--node", default="")
    ap.add_argument("--workers", type=int, default=1)
    ap.add_argument("--worker", type=int, default=-1)
    ap.add_argument("--engine", choices=["ref", "fast"], default="ref")
    ap.add_argument("--R", nargs="+", type=int, default=[1], help="engine: runs per batch (profile: list)")
    args = ap.parse_args()
    check_frozen()
    os.makedirs(FL.RES, exist_ok=True)
    if args.cmd == "run" and args.worker < 0 and args.workers > 1:
        ps = [subprocess.Popen([sys.executable, __file__] + sys.argv[1:] + ["--worker", str(i)])
              for i in range(args.workers)]
        sys.exit(max(p.wait() for p in ps))
    pools = FL.load_pools()
    hp0 = parse_hps(args.hps)[0] if args.hps else (1.0, 0.5)

    if args.cmd == "equiv":                     # reference-dc vs frozen fedlora.run, same sketch A, plus ref-vs-ref
        fed = FL.Fed()
        f = open(os.path.join(FL.RES, f"equiv_{args.tag}.jsonl"), "a")
        for w in args.worlds:
            for sd in args.seeds:
                for a in args.arms:
                    _, restore = fix_sketch(fed, FL.make_world(pools, setup_world(w)[0], sd)[0], sd, args.sketch)
                    r1 = FL.run(fed, pools, w, a, sd, hp0, args.T, args.lr0, args.decay, keep_theta=True)
                    r2 = run_ref(fed, pools, w, a, sd, hp0, args.T, args.lr0, args.decay, keep_theta=True)[0]
                    r3 = FL.run(fed, pools, w, a, sd, hp0, args.T, args.lr0, args.decay, keep_theta=True)
                    restore()
                    # fedlora.run keeps theta in half precision; round run_ref's the same way before comparing
                    th1, th2, th3 = ([[np.asarray(x).astype(np.float16).astype(np.float32) for x in l_]
                                      for l_ in r.pop("_theta")] for r in (r1, r2, r3))
                    rec = dict(world=w, seed=sd, arm=a, hp=list(hp0), T=args.T, xent_fl=r1["xent"], xent_dc=r2["xent"],
                               xent_fl2=r3["xent"], d_dc=r2["xent"] - r1["xent"], d_ctrl=r3["xent"] - r1["xent"],
                               dpc_dc=float(np.max(np.abs(np.subtract(r2["pc"], r1["pc"])))),
                               dpc_ctrl=float(np.max(np.abs(np.subtract(r3["pc"], r1["pc"])))),
                               theta_dc=theta_rel(th1, th2), theta_ctrl=theta_rel(th1, th3),
                               steps_eq=r1["steps"] == r2["steps"])
                    f.write(json.dumps(rec) + "\n")
                    f.flush()
                    print(json.dumps(rec), flush=True)
        return

    if args.cmd in ("equiv_fast", "profile") or args.engine == "fast":
        import fedlora_fast as FF
        fed = FL.Fed(compile_model=False)       # sketch (and the reference runs of equiv_fast)
        eng = FF.Engine()

    if args.cmd == "profile":                   # engine timing per R on this GPU (T short; per-round and per-eval cost)
        f = open(os.path.join(FL.RES, f"profile_{args.tag}.jsonl"), "a")
        for a in args.arms:
            for Rn in args.R:
                torch.cuda.empty_cache()
                torch.cuda.reset_peak_memory_stats()
                tm = {}
                try:
                    rows = run_fast(eng, fed, pools, args.worlds[0], [(a, 100 + i, hp0) for i in range(Rn)], args.T,
                                    args.lr0, args.decay, timing=tm)
                except torch.cuda.OutOfMemoryError:
                    print(f"profile {a} R={Rn}: OOM", flush=True)
                    f.write(json.dumps(dict(arm=a, R=Rn, oom=True)) + "\n")
                    break
                nev = len(eval_marks(40)[0]) + 4 + 1
                per_run40 = (tm["setup"] + 40 * tm["round"] + nev * tm["eval"]) / Rn
                tm.update(arm=a, R=Rn, T=args.T, s_per_run_T40=per_run40, runs_per_hour=3600 / per_run40,
                          finite=all(r.get("ok", True) for r in rows))
                f.write(json.dumps(tm) + "\n")
                f.flush()
                print("profile " + json.dumps(tm), flush=True)
        return

    if args.cmd == "equiv_fast":                # engine-dc vs reference-dc, same A per seed, same process
        f = open(os.path.join(FL.RES, f"equivfast_{args.tag}.jsonl"), "a")
        for w in args.worlds:
            Afix, ref = {}, {}
            for sd in args.seeds:
                Afix[sd], restore = fix_sketch(fed, FL.make_world(pools, setup_world(w)[0], sd)[0], sd, args.sketch)
                for a in args.arms:
                    ref[(a, sd)] = run_ref(fed, pools, w, a, sd, hp0, args.T, args.lr0, args.decay)
                restore()
            fast = []
            for fam in sorted({family(a) for a in args.arms}):    # one mixed batch per family, as the pilot runs
                mem = [(a, sd, hp0) for a in args.arms if family(a) == fam for sd in args.seeds]
                fast += run_fast(eng, fed, pools, w, mem, args.T, args.lr0, args.decay, fixedA=Afix)
            for (a, sd), rows in ref.items():
                for rr in rows:
                    rf = [x for x in fast if x["seed"] == sd and x["arm"] == rr["arm"]][0]
                    rec = dict(world=w, seed=sd, arm=rr["arm"], hp=list(hp0), T=args.T, xent_ref=rr["xent"],
                               xent_fast=rf["xent"], d=rf["xent"] - rr["xent"],
                               dpc=float(np.max(np.abs(np.subtract(rf.get("pc", [np.inf] * K), rr.get("pc", [0] * K))))),
                               steps_eq=rf.get("steps") == rr.get("steps"), batch_R=rf.get("batch_R"),
                               dc_ref=rr.get("dc"), dc_fast=rf.get("dc"))
                    f.write(json.dumps(rec) + "\n")
                    f.flush()
                    print(json.dumps({k: v for k, v in rec.items() if not k.startswith("dc_")}), flush=True)
        return

    # ---- run (tune / eval), resumable, fedlora.py file conventions
    wid, nw = max(args.worker, 0), args.workers
    done = FL.done_keys(args.tag)
    out = open(os.path.join(FL.RES, f"{args.tag}_w{args.node}{wid}.jsonl"), "a")
    J = [j for i, j in enumerate(jobs(args)) if i % nw == wid and FL.key(j) not in done]
    if args.engine == "ref":
        fed = FL.Fed()
        for (w, a, sd, hp) in J:
            rows = run_ref(fed, pools, w, a, sd, hp, args.T, args.lr0, args.decay, sketch=args.sketch)
            for r in rows:
                out.write(json.dumps(r) + "\n")
            out.flush()
            p, q = rows
            print(f"[w{wid}] {w} {a} seed {sd} hp {hp}: plain {p['xent']:.4f} PP2 {q['xent']:.4f}  "
                  f"{p.get('secs', 0):.0f}s" + (f"  corr_rel {p['dc']['corr_rel'][-1]:.3f} lam {p['dc']['lam'][-1]:.3f}"
                                               if p.get("dc", {}).get("corr_rel") else ""), flush=True)
    else:
        Rn = args.R[0]
        groups = {}
        for (w, a, sd, hp) in J:                 # batch = one (world, family), up to R runs of any arms / hps
            groups.setdefault((w, family(a)), []).append((a, sd, hp))
        for (w, fam), mem in groups.items():
            for i in range(0, len(mem), Rn):
                t0 = time.time()
                rows = run_fast(eng, fed, pools, w, mem[i: i + Rn], args.T, args.lr0, args.decay, sketch=args.sketch)
                for r in rows:
                    out.write(json.dumps(r) + "\n")
                out.flush()
                print(f"[w{wid}] {w} {fam} batch of {len(mem[i: i + Rn])}: " +
                      " ".join(f"{r['arm']}/{r['seed']}/{r['hp'][1]}:{r['xent']:.4f}" for r in rows) +
                      f"  {time.time() - t0:.0f}s", flush=True)

if __name__ == "__main__":
    main()
