"""D4 arm COVER-clip-r<w> (nested rank for weak devices) on the frozen GPT-2 harness code/lm/fedlora.py (not modified).
Weak clients (LOWEST[k] > 0, i.e. the 4- and 2-step devices) run COVER's full-depth steps but train and upload only the
first r_w of the R = 8 columns of every B (A rows are the FFA sketch's singular vectors, leading first). The server
averages each column over the clients that reported it (FedNova-uniform weights renormalised per column), then clips
per block (fedlora.clip_reports, on the masked reports) and applies the same heavy ball. With r_w = R this is exactly
fedlora.run's COVER-clip (tested in test_fedlora_d4.py). Compute is unchanged (< 1 %, Audit.D4.cost_rank_small); weak
upload falls by R / r_w (Audit.D4.up_ratios)."""
import os, sys, time
import numpy as np, torch
sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)), "..", "..", "code", "lm"))
import fedlora as FL
K, L, R = FL.K, FL.L, FL.R


def parse(arm):
    """'COVER-clip-r4' -> ('COVER-clip', 4); other arms -> (arm, R)."""
    if "-r" in arm and arm.rsplit("-r", 1)[1].isdigit():
        base, rw = arm.rsplit("-r", 1)
        return base, int(rw)
    return arm, R


def local_masked(fed, theta, data, steps, lowest, lr, rng, rw):
    """fed.local with the gradient of columns >= rw zeroed (those columns never move and are not reported)."""
    fed.set(theta)
    tr = [b for l in range(lowest, L) for b in fed.B[l]]
    for b in tr:
        b.requires_grad_(True)
    for _ in range(steps):
        idx = rng.integers(0, len(data), FL.BATCH)
        gs = torch.autograd.grad(fed.loss(fed.ids(data[idx])), tr)
        with torch.no_grad():
            for b, g in zip(tr, gs):
                g = g.clone(); g[:, rw:] = 0
                b.sub_(g, alpha=lr / FL.LOSS_SCALE)
    for b in tr:
        b.requires_grad_(False)
    raw = {l: [b.detach() - v for b, v in zip(fed.B[l], theta[l])] for l in range(lowest, L)}
    rep = {l: [-d / (lr * steps) for d in raw[l]] for l in raw}
    return rep, raw


def aggregate_block(ys, ks, cols, tau_eff, lr, clip):
    """One block: ys[i] = 3 report tensors (out_j x R) of client ks[i]; cols[i] = number of leading columns it reported.
    Per-column FedNova-uniform mean (pi uniform), clip per block first. Returns the 3 delta tensors."""
    if clip:
        ys = FL.clip_reports(ys)
    dev = ys[0][0].device
    W = torch.zeros(len(ks), R, device=dev, dtype=ys[0][0].dtype)
    for i, k in enumerate(ks):
        W[i, : cols[i]] = float(FL.PI[k])
    W = W / W.sum(0, keepdim=True).clamp_min(1e-30)               # every column has >= 1 reporter if any full client
    return [-lr * tau_eff * sum(W[i][None, :] * y[j] for i, y in enumerate(ys)) for j in range(3)]


def run(fed, pools, world, arm, seed, hp, T, lr0, decay, eval_every=5, sketch="all"):
    """fedlora.run with the nested-rank option; same schedule, seeds and evaluation."""
    base, rw = parse(arm)
    assert base in ("COVER-clip", "COVER"), arm
    t0 = time.time()
    train, test = FL.make_world(pools, FL.WORLDS[world], seed)
    fed.set_sketch(train, np.random.default_rng([seed, 2]), reach=sketch == "reach")
    srng = np.random.default_rng(seed)
    present = srng.random((T, K)) < FL.AVAIL
    drop, frac = srng.random((T, K)) < FL.MIDDROP, srng.random((T, K))
    U = np.random.default_rng([seed, 3]).random((T, K))
    tau_eff = float(FL.PI @ FL.TAU)
    eta_s, beta = hp
    plain = eta_s == 1.0 and beta == 0.0
    theta, buf = fed.zeros(), fed.zeros()
    ce0, acc0 = fed.evaluate(theta, test)
    hist, steps_log = [], np.zeros((T, K), int)
    for t in range(T):
        lr = lr0 / (1 + t / decay)
        reps, cols = {}, {}
        for k in range(K):
            if not present[t, k]:
                continue
            steps, low = FL.alloc(base, k, t, U)
            if steps == 0:
                continue
            if drop[t, k]:
                steps = int(frac[t, k] * steps)
                if steps == 0:
                    continue
            steps_log[t, k] = steps
            krw = rw if FL.LOWEST[k] > 0 else R
            rng = np.random.default_rng([seed, t, k, 7])
            if krw == R:
                reps[k], _ = fed.local(theta, train[k], steps, low, lr, rng)
            else:
                reps[k], _ = local_masked(fed, theta, train[k], steps, low, lr, rng, krw)
            cols[k] = krw
        for l in range(L):
            ks = [k for k in reps if l in reps[k]]
            if not ks:
                continue
            delta = aggregate_block([reps[k][l] for k in ks], ks, [cols[k] for k in ks], tau_eff, lr,
                                    base.endswith("-clip"))
            for j in range(3):
                if plain:
                    theta[l][j] += delta[j]
                else:
                    buf[l][j] = beta * buf[l][j] + delta[j]
                    theta[l][j] += eta_s * buf[l][j]
        e = t + 1
        if e % eval_every == 0 and (e > T - 4 * eval_every or e % (2 * eval_every) == 0):
            ce, acc = fed.evaluate(theta, test)
            if not np.all(np.isfinite(ce)):
                return None
            hist.append((t, ce, acc))
    ce = np.array([h[1] for h in hist[-4:]]); acc = np.array([h[2] for h in hist[-4:]])
    pc, pa = ce.mean(0), acc.mean(0)
    return dict(world=world, arm=arm, seed=seed, hp=list(hp), T=T, lr0=lr0, decay=decay, sketch=sketch,
                pc=pc.tolist(), pacc=pa.tolist(), xent=float(pc.mean()), worst=float(pc.max()), weak=float(pc[3:].mean()),
                mixt=float(pc @ FL.N_FRAC), acc=float(pa.mean()), worst_acc=float(pa.min()),
                jitter=float(ce.mean(1).std()), base_pc=ce0, base_acc=acc0, steps=steps_log.sum(0).tolist(),
                weak_cols=rw, hist=[(t, c) for t, c, _ in hist], secs=time.time() - t0)
