"""Small-net validation (numpy only, manual backprop): federated LoRA on a 16-64-64-8 MLP.

World: a random teacher MLP defines the base task; the student is pretrained on it. Each client's
task = teacher + shared low-rank shift + client-specific low-rank shift (client 4: a large,
"unique domain" shift). Federated fine-tuning adapts the student with LoRA-type adapters.

E6a  exactness   : FedIT (average A and B) vs FedEx-LoRA (exact residual) vs exact core, FedAvg weights,
                   homogeneous compute, all clients present, varying local steps.
E6b  heterogeneity: exact core, heterogeneous data/compute/depth/availability/crashes; aggregation rules.
"""
import argparse
import numpy as np
from chorus import ChorusAggregator

DIMS = [16, 64, 64, 8]
L = len(DIMS) - 1
K = 5
N_TRAIN = np.array([2000, 800, 600, 400, 200])
N_FRAC = N_TRAIN / N_TRAIN.sum()
TAU = np.array([40, 20, 10, 4, 2])
LOWEST = [0, 0, 0, 2, 2]                    # weak clients train (and backprop through) the top layer only
AVAIL = np.array([1.0, 0.9, 0.8, 0.6, 0.5])
MIDDROP = np.array([0.0, 0.05, 0.1, 0.3, 0.3])
PI = np.full(K, 1 / K)
BATCH = 32
RANK = 8
SPEC = [0.35, 0.35, 0.35, 0.35, 0.8]         # per-client domain shift (all equal => IID clients)
ADAPTER = "core"                             # "core": dW = U S V^T (S r x r); "ffa": FFA-LoRA dW = B V^T (B m x r)


# ----------------------------------------------------------------------------- model
def he(rng, out, inp):
    return rng.normal(size=(out, inp)) * np.sqrt(2.0 / inp)


def forward(Ws, X):
    acts, pre, h = [X], [], X
    for l in range(L):
        z = h @ Ws[l].T
        pre.append(z)
        h = np.maximum(z, 0) if l < L - 1 else z
        acts.append(h)
    return acts, pre


def loss_grads(Ws, X, y, lowest=0):
    """Cross-entropy and dL/dW_l for l >= lowest (backprop stops at the lowest trained layer)."""
    acts, pre = forward(Ws, X)
    z = acts[-1] - acts[-1].max(1, keepdims=True)
    p = np.exp(z)
    p /= p.sum(1, keepdims=True)
    n = len(y)
    if y.ndim == 2:                              # soft labels (function-space memory / distillation)
        loss = -(y * np.log(p + 1e-12)).sum(1).mean()
        dz = p - y
    else:
        loss = -np.log(p[np.arange(n), y] + 1e-12).mean()
        dz = p
        dz[np.arange(n), y] -= 1
    dz /= n
    grads = [None] * L
    for l in range(L - 1, lowest - 1, -1):
        grads[l] = dz.T @ acts[l]
        if l > lowest:
            dz = (dz @ Ws[l]) * (pre[l - 1] > 0)
    return loss, grads


def accuracy(Ws, X, y):
    return float((forward(Ws, X)[0][-1].argmax(1) == y).mean())


def xent(Ws, X, y):
    return loss_grads(Ws, X, y, lowest=L - 1)[0]


# ----------------------------------------------------------------------------- world
def make_world(seed):
    rng = np.random.default_rng(seed)
    T = [he(rng, DIMS[l + 1], DIMS[l]) for l in range(L)]

    def lowrank(l, scale, r=2):
        P = rng.normal(size=(DIMS[l + 1], r)) @ rng.normal(size=(r, DIMS[l]))
        return scale * P * np.linalg.norm(T[l]) / np.linalg.norm(P)

    common = [lowrank(l, 0.5) for l in range(L)]
    spec = SPEC
    teachers = [[T[l] + common[l] + lowrank(l, spec[k]) for l in range(L)] for k in range(K)]

    # centre the base teacher's logits so its classes are balanced (raw argmax of a random deep
    # ReLU net puts 70-90% of samples in one class); client teachers share the same offset
    Xref = rng.normal(size=(20000, DIMS[0]))
    off = -forward(T, Xref)[0][-1].mean(0)

    def sample(teacher, n):
        X = rng.normal(size=(n, DIMS[0]))
        return X, (forward(teacher, X)[0][-1] + off).argmax(1)

    base = sample(T, 20000)
    train = [sample(teachers[k], N_TRAIN[k]) for k in range(K)]
    test = [sample(teachers[k], 2000) for k in range(K)]
    # pretrain the student on the base task only
    W0 = [he(rng, DIMS[l + 1], DIMS[l]) for l in range(L)]
    Xb, yb = base
    for s in range(6000):
        idx = rng.integers(0, len(yb), 128)
        _, g = loss_grads(W0, Xb[idx], yb[idx])
        lr = 0.2 if s < 4000 else 0.05
        W0 = [W0[l] - lr * g[l] for l in range(L)]
    return W0, train, test, rng


# ----------------------------------------------------------------------------- adapters
class Core:
    """Exactly-linear core: dW_l = U_l S_l V_l^T, U/V fixed orthonormal, S trainable (r x r)."""

    def __init__(self, W0, U, V):
        self.W0, self.U, self.V = W0, U, V

    def weights(self, S):
        return [self.W0[l] + self.U[l] @ S[l] @ self.V[l].T for l in range(L)]

    def grad(self, dW, l):
        return self.U[l].T @ dW @ self.V[l]


def _canon_complement(Q, m, n_null, seed):
    """Deterministic orthonormal basis (m x n_null) of the orthogonal complement of the columns of Q (m x kept)."""
    R = np.random.default_rng(seed).standard_normal((m, n_null))
    for _ in range(2):                                   # project twice (numerical re-orthogonalisation)
        R = R - Q @ (Q.T @ R) if Q.shape[1] else R
    q, r = np.linalg.qr(R)
    return q * np.sign(np.diag(r))                       # fixed signs: diagonal of R positive


def core_bases(W0, train, rng):
    """Federated gradient-SVD init (LoRA-SB style): pi-weighted full gradient at W0, top-r subspaces.
    Weak clients only contribute top-layer gradients (they cannot backprop further).

    2026-11-23 gauge fix: the top-layer gradient has rank <= K_classes - 1 = 7 (softmax gradients sum to zero over the
    classes) but RANK = 8, so the 8th singular vectors are an arbitrary null-space direction that LAPACK picks from
    rounding noise: it changed with thread count and BLAS build and moved xent by ~1e-2 between machines. Singular
    values below 1e-10 * sigma_max are now treated as null and their U/V columns are replaced by a canonical
    orthonormal completion (fixed-seed Gaussian, projected onto the complement of the kept columns, QR with positive
    diagonal of R): the bases are then deterministic up to ~1e-15 for any BLAS/thread setting. Numbers produced before
    this date differ by ~1e-2 xent for that reason."""
    G = [np.zeros_like(W) for W in W0]
    for k in range(K):
        X, y = train[k]
        _, g = loss_grads(W0, X, y, lowest=LOWEST[k])
        for l in range(LOWEST[k], L):
            G[l] += PI[k] * g[l]
    U, V = [], []
    for l in range(L):
        u, sv, vt = np.linalg.svd(G[l], full_matrices=False)
        r = min(RANK, u.shape[1])
        v = vt[:r].T
        u = u[:, :r]
        kept = int((sv[:r] > 1e-10 * sv[0]).sum())
        if kept < r:
            u = np.concatenate([u[:, :kept], _canon_complement(u[:, :kept], u.shape[0], r - kept, 12345 + l)], 1)
            v = np.concatenate([v[:, :kept], _canon_complement(v[:, :kept], v.shape[0], r - kept, 22345 + l)], 1)
        U.append(u if ADAPTER == "core" else np.eye(G[l].shape[0]))   # ffa: S plays the role of B
        V.append(v)
    return U, V


# ----------------------------------------------------------------------------- E6a: exactness
def e6a(seed, tau, rounds=60, lr=0.1, r=4):
    W0, train, test, rng = make_world(seed)
    out = {}
    for method in ["FedIT", "FedEx-LoRA", "Core"]:
        rng_m = np.random.default_rng(seed + 7)
        base = [W.copy() for W in W0]
        A = [rng_m.normal(size=(r, DIMS[l])) / np.sqrt(DIMS[l]) for l in range(L)]
        B = [np.zeros((DIMS[l + 1], r)) for l in range(L)]
        if method == "Core":
            U, V = core_bases(W0, train, rng_m)
            core = Core(W0, U, V)
            S = [np.zeros((U[l].shape[1], V[l].shape[1])) for l in range(L)]
        rel_err = []
        for t in range(rounds):
            locals_ = []
            for k in range(K):
                X, y = train[k]
                if method == "Core":
                    Sk = [s.copy() for s in S]
                    for _ in range(tau):
                        idx = rng_m.integers(0, len(y), BATCH)
                        _, g = loss_grads(core.weights(Sk), X[idx], y[idx])
                        Sk = [Sk[l] - lr * core.grad(g[l], l) for l in range(L)]
                    locals_.append(Sk)
                else:
                    Ak, Bk = [a.copy() for a in A], [b.copy() for b in B]
                    for _ in range(tau):
                        idx = rng_m.integers(0, len(y), BATCH)
                        Ws = [base[l] + Bk[l] @ Ak[l] for l in range(L)]
                        _, g = loss_grads(Ws, X[idx], y[idx])
                        for l in range(L):
                            gB, gA = g[l] @ Ak[l].T, Bk[l].T @ g[l]
                            Bk[l] -= lr * gB
                            Ak[l] -= lr * gA
                    locals_.append((Ak, Bk))
            if method == "Core":
                S = [sum(N_FRAC[k] * locals_[k][l] for k in range(K)) for l in range(L)]
                rel_err.append(0.0)
            else:
                errs, ideal_norm = 0.0, 0.0
                newA, newB = [], []
                for l in range(L):
                    Abar = sum(N_FRAC[k] * locals_[k][0][l] for k in range(K))
                    Bbar = sum(N_FRAC[k] * locals_[k][1][l] for k in range(K))
                    exact = sum(N_FRAC[k] * locals_[k][1][l] @ locals_[k][0][l] for k in range(K))
                    resid = exact - Bbar @ Abar
                    errs += np.sum(resid ** 2)
                    ideal_norm += np.sum((exact - B[l] @ A[l]) ** 2)
                    if method == "FedEx-LoRA":
                        base[l] = base[l] + resid
                    newA.append(Abar)
                    newB.append(Bbar)
                A, B = newA, newB
                rel_err.append(np.sqrt(errs / max(ideal_norm, 1e-300)))
        Ws = core.weights(S) if method == "Core" else [base[l] + B[l] @ A[l] for l in range(L)]
        accs = [accuracy(Ws, *test[k]) for k in range(K)]
        out[method] = (np.mean(accs), np.min(accs), np.mean(rel_err))
    base_acc = np.mean([accuracy(W0, *test[k]) for k in range(K)])
    return out, base_acc


# ----------------------------------------------------------------------------- E6b: heterogeneity
def schedule(seed, T, outage, depart=None):
    rng = np.random.default_rng(seed)
    present = rng.random((T, K)) < AVAIL
    if outage is not None:
        present[outage[0]:outage[1], 4] = False
    if depart is not None:
        present[depart[1]:, depart[0]] = False
    return present, rng.random((T, K)) < MIDDROP, rng.random((T, K))


def local_core(core, S, k, steps, lr, train, rng, curv=False, probes=2, eps=1e-3, lowest=None):
    X, y = train[k]
    lo = LOWEST[k] if lowest is None else lowest
    Sk = [s.copy() for s in S]
    var_acc = np.zeros(L)
    g_start, b0 = None, None
    for s in range(steps):
        idx = rng.integers(0, len(y), BATCH)
        h = BATCH // 2
        _, ga = loss_grads(core.weights(Sk), X[idx[:h]], y[idx[:h]], lo)
        _, gb = loss_grads(core.weights(Sk), X[idx[h:]], y[idx[h:]], lo)
        for l in range(lo, L):
            da, db = core.grad(ga[l], l), core.grad(gb[l], l)
            var_acc[l] += np.sum((da - db) ** 2) / (4 * da.size)
            if s == 0:
                if g_start is None:
                    g_start, b0 = {}, idx
                g_start[l] = 0.5 * (da + db)
            Sk[l] = Sk[l] - lr * 0.5 * (da + db)
    _, gend = loss_grads(core.weights(Sk), X[b0], y[b0], lo)      # secant on minibatch 0
    hhat = {}
    if curv:                                    # Hutchinson diagonal at the start point, same minibatch
        for l in range(lo, L):
            hhat[l] = np.zeros_like(S[l])
        for _ in range(probes):
            z = {l: rng.choice([-1.0, 1.0], size=S[l].shape) for l in range(lo, L)}
            Sp = [S[l] + eps * z[l] if l in z else S[l] for l in range(L)]
            Sm = [S[l] - eps * z[l] if l in z else S[l] for l in range(L)]
            _, gp = loss_grads(core.weights(Sp), X[b0], y[b0], lo)
            _, gm = loss_grads(core.weights(Sm), X[b0], y[b0], lo)
            for l in z:
                hz = (core.grad(gp[l], l) - core.grad(gm[l], l)) / (2 * eps)
                hhat[l] += z[l] * hz / probes
    rep = {}
    for l in range(lo, L):
        dS = (Sk[l] - S[l]).ravel()
        dg = (core.grad(gend[l], l) - g_start[l]).ravel()
        rep[l] = (-dS / (lr * steps), var_acc[l] / steps / steps, float(dg @ dg / max(dS @ dS, 1e-300)))
        if curv:
            res = dg - hhat[l].ravel() * dS
            rep[l] = rep[l] + (hhat[l].ravel(), float(res @ res / max(dS @ dS, 1e-300)))
    return [Sk[l] - S[l] for l in range(L)], rep


def exit_summary(core, S, k, train, rng, steps=150, lr=0.1, probes=4, eps=1e-3):
    """Laplace/EWC-style exit summary: a departing client fine-tunes its own core to near its local
    optimum S*, then reports the gradient and diagonal curvature *at S*, with S* as the memory point.
    The residual r is measured over the whole distance S -> S*, i.e. how far the quadratic model holds."""
    X, y = train[k]
    Sk = [s_.copy() for s_ in S]
    for _ in range(steps):
        idx = rng.integers(0, len(y), BATCH)
        _, g = loss_grads(core.weights(Sk), X[idx], y[idx], LOWEST[k])
        for l in range(LOWEST[k], L):
            Sk[l] = Sk[l] - lr * core.grad(g[l], l)
    _, g_star = loss_grads(core.weights(Sk), X, y, LOWEST[k])
    _, g_zero = loss_grads(core.weights(S), X, y, LOWEST[k])
    h = {l: np.zeros_like(S[l]) for l in range(LOWEST[k], L)}
    for _ in range(probes):
        z = {l: rng.choice([-1.0, 1.0], size=S[l].shape) for l in h}
        Sp = [Sk[l] + eps * z[l] if l in z else Sk[l] for l in range(L)]
        Sm = [Sk[l] - eps * z[l] if l in z else Sk[l] for l in range(L)]
        _, gp = loss_grads(core.weights(Sp), X, y, LOWEST[k])
        _, gm = loss_grads(core.weights(Sm), X, y, LOWEST[k])
        for l in z:
            h[l] += z[l] * (core.grad(gp[l], l) - core.grad(gm[l], l)) / (2 * eps) / probes
    half = len(y) // 2
    _, ga = loss_grads(core.weights(Sk), X[:half], y[:half], LOWEST[k])
    _, gb = loss_grads(core.weights(Sk), X[half:], y[half:], LOWEST[k])
    rep = {}
    for l in h:
        gs = core.grad(g_star[l], l).ravel()
        dS = (Sk[l] - S[l]).ravel()
        dg = gs - core.grad(g_zero[l], l).ravel()
        res = dg - h[l].ravel() * dS
        s2 = float(np.sum((core.grad(ga[l], l) - core.grad(gb[l], l)) ** 2) / (4 * dS.size))
        rep[l] = (gs, s2, float(dg @ dg / max(dS @ dS, 1e-300)), h[l].ravel(),
                  float(res @ res / max(dS @ dS, 1e-300)), Sk[l].ravel())
    return rep


X_REF = np.random.default_rng(12345).normal(size=(1000, DIMS[0]))   # public, unlabeled reference inputs


def softmax_logits(Ws, X):
    z = forward(Ws, X)[0][-1]
    z = z - z.max(1, keepdims=True)
    e = np.exp(z)
    return e / e.sum(1, keepdims=True)


def exit_teacher(core, S, k, train, rng, steps=150, lr=0.1):
    """Departing client: short local fine-tune of its own blocks, then soft labels on the public set."""
    X, y = train[k]
    Sk = [s_.copy() for s_ in S]
    for _ in range(steps):
        idx = rng.integers(0, len(y), BATCH)
        _, g = loss_grads(core.weights(Sk), X[idx], y[idx], LOWEST[k])
        for l in range(LOWEST[k], L):
            Sk[l] = Sk[l] - lr * core.grad(g[l], l)
    return softmax_logits(core.weights(Sk), X_REF)


def virtual_report(core, S, P_ref, rng):
    """Server-side measurement for a departed client: gradient of agreeing with its soft labels."""
    idx = rng.integers(0, len(X_REF), BATCH)
    h = BATCH // 2
    _, ga = loss_grads(core.weights(S), X_REF[idx[:h]], P_ref[idx[:h]])
    _, gb = loss_grads(core.weights(S), X_REF[idx[h:]], P_ref[idx[h:]])
    rep = {}
    for l in range(L):
        da, db = core.grad(ga[l], l).ravel(), core.grad(gb[l], l).ravel()
        rep[l] = (0.5 * (da + db), float(np.sum((da - db) ** 2) / (4 * da.size)), None)
    return rep


def e6b(method, seed, T, outage, depart=None, lr0=0.15, decay=60.0, eval_every=5, server_lr=None,
        server_mom=None, plugin=None, alloc=None):
    """plugin(t, reps, raw, present_row, lr, tau_eff, S) -> per-layer proposed changes (None = no step) replaces
    the built-in aggregators; alloc(t, k, steps) -> (steps, lowest) overrides a client's local work this round."""
    W0, train, test, _ = make_world(seed)
    rng = np.random.default_rng(seed + 11)
    U, V = core_bases(W0, train, rng)
    core = Core(W0, U, V)
    S = [np.zeros((U[l].shape[1], V[l].shape[1])) for l in range(L)]
    shapes = [s.shape for s in S]
    present, drop, frac = schedule(seed, T, outage, depart)
    tau_eff = float(PI @ TAU)
    agg = ChorusAggregator([np.prod(sh) for sh in shapes], PI, use_memory=(method != "CHORUS-noMem"),
                           optimizer_aware=(method != "CHORUS-perRound"),
                           hetero_tau=("het" in method)) if method.startswith("CHORUS") else None
    mem = [[None] * L for _ in range(K)]
    hist = []
    m_s, v_s, n_s = [np.zeros(sh) for sh in shapes], [np.zeros(sh) for sh in shapes], [0] * L

    def step(l, delta, lr, t):
        """Apply a proposed change. With server_lr set, -delta/(lr tau_eff) is a pseudo-gradient for a
        server Adam (FedOpt-style: beta 0.9/0.99, eps 1e-3, same 1/(1+t/decay) schedule). With server_mom
        too, heavy-ball momentum instead (FedAvgM-style): buf = mom*buf + delta, step server_lr*buf."""
        if server_lr is None:
            S[l] = S[l] + delta
            return
        if server_mom is not None:
            m_s[l] = server_mom * m_s[l] + delta
            S[l] = S[l] + server_lr * m_s[l]
            return
        g = -delta / (lr * tau_eff)
        n_s[l] += 1
        m_s[l] = 0.9 * m_s[l] + 0.1 * g
        v_s[l] = 0.99 * v_s[l] + 0.01 * g * g
        mh, vh = m_s[l] / (1 - 0.9 ** n_s[l]), v_s[l] / (1 - 0.99 ** n_s[l])
        S[l] = S[l] - server_lr / (1 + t / decay) * mh / (np.sqrt(vh) + 1e-3)

    for t in range(T):
        lr = lr0 / (1 + t / decay)
        raw, reps = {}, {}
        for k in range(K):
            if not present[t, k]:
                continue
            steps, low = TAU[k], None
            if alloc is not None:
                steps, low = alloc(t, k, steps)
                if steps == 0:                       # alloc may exclude a client (e.g. the no-weak-clients arm)
                    continue
            if drop[t, k]:
                steps = int(frac[t, k] * steps)
                if steps == 0 or method.startswith("FedAvg"):
                    continue
            kw = {} if low is None else {"lowest": low}
            raw[k], reps[k] = local_core(core, S, k, steps, lr, train, rng,
                                         curv=method in ("CHORUS-curv", "CHORUS-exit"), **kw)
        if method == "CHORUS-fs" and depart is not None and t >= depart[1]:
            if t == depart[1]:
                P_ref = exit_teacher(core, S, depart[0], train, rng)       # leaving: label public set
            reps[depart[0]] = virtual_report(core, S, P_ref, rng)         # server speaks for it
        if method == "CHORUS-exit" and depart is not None and t == depart[1]:
            reps[depart[0]] = exit_summary(core, S, depart[0], train, rng)   # leaving: one last summary
        if plugin is not None:
            for l, d in enumerate(plugin(t, reps, raw, present[t], lr, tau_eff, S)):
                if d is not None:
                    step(l, d.reshape(shapes[l]), lr, t)
        elif method.startswith("FedAvg"):
            wts = N_FRAC if method == "FedAvg-n" else PI
            for l in range(L):
                ks = [k for k in raw if l in reps[k]]
                if ks:
                    step(l, sum(wts[k] * raw[k][l] for k in ks) / sum(wts[k] for k in ks), lr, t)
        elif method in ("FedNova-pi", "MIFA-pi"):
            for k, rep in reps.items():
                for l, (y, *_) in rep.items():
                    mem[k][l] = y
            for l in range(L):
                if method == "FedNova-pi":
                    ks = [k for k in reps if l in reps[k]]
                    ys = [reps[k][l][0] for k in ks]
                else:
                    ks = [k for k in range(K) if mem[k][l] is not None]
                    ys = [mem[k][l] for k in ks]
                if ks:
                    g = sum(PI[k] * yk for k, yk in zip(ks, ys)) / PI[ks].sum()
                    step(l, -lr * tau_eff * g.reshape(shapes[l]), lr, t)
        else:
            g, _ = agg.aggregate(reps, [s.ravel() for s in S], eta_eff=lr * tau_eff)
            for l in range(L):
                step(l, -lr * tau_eff * g[l].reshape(shapes[l]), lr, t)
        if t % eval_every == eval_every - 1:
            Ws = core.weights(S)
            hist.append((t, [accuracy(Ws, *test[k]) for k in range(K)],
                         [xent(Ws, *test[k]) for k in range(K)]))
    return hist, np.mean([accuracy(W0, *test[k]) for k in range(K)])


def central_reference(seed, steps=10000, lr=0.1):
    """Oracle: pooled data, pi-weighted mixture, full depth, no dropout (upper reference)."""
    W0, train, test, _ = make_world(seed)
    rng = np.random.default_rng(seed + 13)
    U, V = core_bases(W0, train, rng)
    core = Core(W0, U, V)
    S = [np.zeros((U[l].shape[1], V[l].shape[1])) for l in range(L)]
    for s in range(steps):
        k = rng.choice(K, p=PI)
        X, y = train[k]
        idx = rng.integers(0, len(y), BATCH)
        _, g = loss_grads(core.weights(S), X[idx], y[idx])
        a = lr if s < 7000 else lr / 4
        S = [S[l] - a * core.grad(g[l], l) for l in range(L)]
    Ws = core.weights(S)
    return [accuracy(Ws, *test[k]) for k in range(K)]


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--exp", default="ab")
    ap.add_argument("--seeds", type=int, default=3)
    ap.add_argument("--T", type=int, default=200)
    ap.add_argument("--methods", default="FedAvg-n,FedAvg-unif,FedNova-pi,MIFA-pi,CHORUS")
    ap.add_argument("--scen", default="AO", help="A: random avail, O: c4 outage, L: c4 leaves at round 15")
    args = ap.parse_args()
    if "a" in args.exp:
        print("=== E6a: aggregation exactness (FedAvg weights, homogeneous, all present) ===")
        print(f"{'tau':>4s} {'method':12s} {'mean acc':>9s} {'worst acc':>10s} {'rel. agg. error':>16s}")
        for tau in (5, 20, 50):
            res = {m: [] for m in ["FedIT", "FedEx-LoRA", "Core"]}
            bases = []
            for sd in range(args.seeds):
                out, b = e6a(sd, tau)
                bases.append(b)
                for m in res:
                    res[m].append(out[m])
            for m, v in res.items():
                v = np.array(v)
                print(f"{tau:4d} {m:12s} {v[:,0].mean():9.3f} {v[:,1].mean():10.3f} {v[:,2].mean():16.4f}")
            print(f"     (pretrained base, no fine-tuning: mean acc {np.mean(bases):.3f})")
    if "b" in args.exp:
        methods = args.methods.split(",")
        scen = {"A": ("random availability + crashes", None, None),
                "O": ("+ client 4 offline rounds 60-110", (60, 110), None),
                "L": ("+ weak unique client 4 leaves for good at round 15", None, (4, 15))}
        for key in args.scen:
            name, outage, depart = scen[key]
            print(f"\n=== E6b: heterogeneity, {name} (T={args.T}, seeds={args.seeds}) ===")
            print(f"{'method':12s} {'mean acc':>9s} {'worst':>6s} {'acc c4':>7s} {'mean xent':>10s} "
                  f"{'jitter':>7s} {'c4 outage drop':>15s}   per-client acc")
            cen = np.mean([central_reference(sd) for sd in range(args.seeds)], 0)
            for m in methods:
                R = []
                for sd in range(args.seeds):
                    hist, base = e6b(m, sd, args.T, outage, depart)
                    accs = np.array([h[1] for h in hist])
                    xs = np.array([h[2] for h in hist])
                    tail = accs[-4:]
                    drop_c4 = np.nan
                    if outage:
                        ts_ = np.array([h[0] for h in hist])
                        pre = accs[(ts_ < outage[0]) & (ts_ >= outage[0] - 15), 4].mean()
                        during = accs[(ts_ >= outage[0]) & (ts_ < outage[1]), 4].min()
                        drop_c4 = pre - during
                    R.append((tail.mean(), tail.mean(0).min(), tail[:, 4].mean(), xs[-4:].mean(),
                              xs[-4:].mean(1).std(), drop_c4, tail.mean(0), xs[-4:, 4].mean()))
                pc = np.mean([r[6] for r in R], 0)
                dc = f"{np.nanmean([r[5] for r in R]):15.3f}" if outage else f"{'-':>15s}"
                print(f"{m:12s} {np.mean([r[0] for r in R]):9.3f} {np.mean([r[1] for r in R]):6.3f} "
                      f"{np.mean([r[2] for r in R]):7.3f} [xent c4 {np.mean([r[7] for r in R]):.3f}] {np.mean([r[3] for r in R]):10.4f} "
                      f"{np.mean([r[4] for r in R]):7.4f} {dc}   [" + ", ".join(f"{a:.3f}" for a in pc) + "]")
            print(f"{'central-pi':12s} {cen.mean():9.3f} {cen.min():6.3f} {cen[4]:7.3f}  (oracle reference)   ["
                  + ", ".join(f"{a:.3f}" for a in cen) + "]")


if __name__ == "__main__":
    main()
