"""prover-3, claim C.4 (Probe-and-Predict) and baselines: generic EXACT moment engine for random-linear server rules.

State s = (x, Theta): x = (theta, m, memory) evolves, Theta = (theta_1..theta_K) is constant. One round is
x' = A_xx x + A_xT Theta + L n (n = report noises) with (A_xx, A_xT, L) a deterministic function of the round's
configuration (every client's executed step sequence; finite, enumerated exactly). A server rule is a function
F(Z, Y, cfg) LINEAR in (Z, Y): Z = full state columns, Y[k] = client k's report columns; it returns x' columns.
Matrices are obtained by evaluating F on basis vectors. Stationary moments conditional on Theta are linear in
S_TT = Theta Theta' (deterministic instance) or E[Theta Theta'] (random-effects average): one solve gives either.

Reports (A2.M0 Lemma 1.1): y_k = G_k (theta - theta_k) + n_k with G_k, Cov(n_k) from the step sequence (exact M0, or
lin=True for M0-lin).
"""
import itertools
import numpy as np
from m0_exact import step_sequences, report_matrices


class Typ(frozenset):
    """report type (set of reported groups) carrying the per-group step counts n."""
    n = None


class Layout:
    def __init__(self, inst, mem_slots):
        """mem_slots: list of (name, size)."""
        self.d, self.K = inst.d, inst.K
        self.mem = {}
        off = 2 * inst.d
        for name, size in mem_slots:
            self.mem[name] = slice(off, off + size)
            off += size
        self.nx = off
        self.nT = inst.K * inst.d
        self.n = self.nx + self.nT

    def theta(self, Z):
        return Z[:self.d]

    def m(self, Z):
        return Z[self.d:2 * self.d]

    def thk(self, Z, k):
        o = self.nx + k * self.d
        return Z[o:o + self.d]


def client_outcomes(inst, k, alloc, lin, **kw):
    """list of (prob, typ, Rk (d x n_full) as function of layout later, V); absent outcome has typ None."""
    out = []
    tot = 0.0
    for pr, ph in step_sequences(inst, k, alloc, **kw):
        typ, Gt, V = report_matrices(inst, k, ph, lin)
        ng = np.zeros(inst.G, int)
        for gs, nn in ph:
            for g in gs:
                ng[g] += nn
        typ = Typ(typ); typ.n = ng
        out.append((pr, typ, Gt[:, :inst.d], V))
        tot += pr
    if tot < 1 - 1e-14:
        out.append((1 - tot, None, None, None))
    return out


def build(inst, rule, lay, alloc, lin=False, STT_list=(), **kw):
    """Exact one-round moment operators for rule F under allocation alloc.
    Returns EA (nx x nx), EAT (nx x nT), EAA (nx^2 x nx^2), EAAT (nx^2 x nx*nT), and per S_TT in STT_list:
    Q[S] = E[A_xT S A_xT'] (nx x nx); EN = E[L V L'] (nx x nx)."""
    d, K, nx, nT, n = inst.d, inst.K, lay.nx, lay.nT, lay.n
    outs = [client_outcomes(inst, k, alloc, lin, **kw) for k in range(K)]
    EA = np.zeros((nx, nx)); EAT = np.zeros((nx, nT)); EAA = np.zeros((nx * nx, nx * nx))
    EAAT = np.zeros((nx * nx, nx * nT)); EN = np.zeros((nx, nx)); Q = [np.zeros((nx, nx)) for _ in STT_list]
    I = np.eye(n)
    for combo in itertools.product(*outs):
        pr = float(np.prod([c[0] for c in combo]))
        if pr <= 0:
            continue
        cfg = {k: combo[k][1] for k in range(K) if combo[k][1] is not None}
        # report matrices on the full state: y_k = G (theta - theta_k)
        Yfull = {}
        for k in cfg:
            G = combo[k][2]
            R = np.zeros((d, n))
            R[:, :d] = G
            R[:, nx + k * d: nx + (k + 1) * d] = -G
            Yfull[k] = R
        A = rule(I, Yfull, cfg)                            # nx x n
        Axx, AxT = A[:, :nx], A[:, nx:]
        EA += pr * Axx; EAT += pr * AxT
        EAA += pr * np.kron(Axx, Axx); EAAT += pr * np.kron(Axx, AxT)
        for i, S in enumerate(STT_list):
            Q[i] += pr * AxT @ S @ AxT.T
        Z0 = np.zeros((n, d))
        for k in cfg:
            Yk = {j: (np.eye(d) if j == k else np.zeros((d, d))) for j in cfg}
            Lk = rule(Z0, Yk, cfg)                          # nx x d
            EN += pr * Lk @ combo[k][3] @ Lk.T
    return dict(EA=EA, EAT=EAT, EAA=EAA, EAAT=EAAT, EN=EN, Q=Q)


def stationary(inst, lay, ops, STT, Qi=0):
    """Stationary excess (bias2, var, total) for Theta-second-moment STT (ops['Q'][Qi] must use the same STT)."""
    d, nx, nT = inst.d, lay.nx, lay.nT
    EA, EAT = ops["EA"], ops["EAT"]
    rho2 = max(abs(np.linalg.eigvals(ops["EAA"])))
    rho1 = max(abs(np.linalg.eigvals(EA)))
    if rho2 >= 1 or rho1 >= 1:
        return dict(bias2=np.inf, var=np.inf, excess=np.inf, rho2=rho2)
    B = np.linalg.solve(np.eye(nx) - EA, EAT)               # E[x | Theta] = B Theta
    SxT = B @ STT
    rhs = (ops["EAAT"] @ SxT.reshape(-1)).reshape(nx, nx)
    rhs = rhs + rhs.T + ops["Q"][Qi] + ops["EN"]
    Sxx = np.linalg.solve(np.eye(nx * nx) - ops["EAA"], rhs.reshape(-1)).reshape(nx, nx)
    Sxx = 0.5 * (Sxx + Sxx.T)
    # theta* = Tst Theta
    Tst = np.linalg.solve(inst.Hpi, np.hstack([inst.pi[k] * inst.H[k] for k in range(inst.K)]))
    C = np.zeros((d, nx + nT)); C[:, :d] = np.eye(d); C[:, nx:] = -Tst
    S = np.block([[Sxx, SxT], [SxT.T, STT]])
    total = 0.5 * np.trace(inst.Hpi @ C @ S @ C.T)
    Cm = B[:d] - Tst                                         # mean error map
    bias2 = 0.5 * np.trace(inst.Hpi @ Cm @ STT @ Cm.T)
    return dict(bias2=bias2, var=total - bias2, excess=total, rho2=rho2)


# ------------------------------------------------------------------ server rules (all linear in (Z, Y))
def _hb(inst, lay, Z, dirs, upd):
    """heavy ball per group with the code's empty-group rule. dirs: d x b direction (aggregated report),
    upd: per-group bool. Returns new (theta, m) rows."""
    th, m = lay.theta(Z).copy(), lay.m(Z).copy()
    for g, idx in enumerate(inst.groups):
        if not upd[g]:
            continue
        delta = -inst.eta * inst.tau * dirs[idx]
        m[idx] = inst.beta * m[idx] + delta
        th[idx] = th[idx] + inst.eta_s * m[idx]
    return th, m


def _reporters(cfg, g):
    return [k for k in sorted(cfg) if g in cfg[k]]


def rule_code(inst, lay, weight_fn=None):
    """COVER / top-only FedNova as coded (weights pi renormalised over reporters), or any metadata weights
    weight_fn(g, Rg, cfg) -> array of weights over Rg."""
    def F(Z, Y, cfg):
        b = Z.shape[1]
        dirs = np.zeros((inst.d, b)); upd = []
        for g, idx in enumerate(inst.groups):
            Rg = _reporters(cfg, g)
            upd.append(bool(Rg))
            if not Rg:
                continue
            w = inst.pi[Rg] / inst.pi[Rg].sum() if weight_fn is None else weight_fn(g, Rg, cfg)
            dirs[idx] = sum(wi * Y[k][idx] for wi, k in zip(w, Rg))
        th, m = _hb(inst, lay, Z, dirs, upd)
        return np.vstack([th, m])
    return F


def rule_pp(inst, lay, gamma, weak, low=1, target=None):
    """Probe-and-Predict. Top groups: code weights over reporters. Lower group `low`: strong reporters' pi-mean
    ybar_S plus sum_w pi_w dhat_w, where dhat_w <- (1-gamma) dhat_w + gamma (y_w,low - ybar_S,low) on rounds where
    weak client w reported the lower group (a probe). Memory slot names 'd<w>'."""
    tgt = inst.pi if target is None else target
    def F(Z, Y, cfg):
        b = Z.shape[1]
        dirs = np.zeros((inst.d, b)); upd = []
        idxL = inst.groups[low]
        new_mem = {}
        for g, idx in enumerate(inst.groups):
            if g != low:
                Rg = _reporters(cfg, g)
                upd.append(bool(Rg))
                if Rg:
                    w = inst.pi[Rg] / inst.pi[Rg].sum()
                    dirs[idx] = sum(wi * Y[k][idx] for wi, k in zip(w, Rg))
                continue
            RS = [k for k in _reporters(cfg, g) if k not in weak]
            upd.append(bool(RS))
            if not RS:
                upd[-1] = False
                for wk in weak:
                    new_mem[wk] = Z[lay.mem[f"d{wk}"]]
                continue
            wS = inst.pi[RS] / inst.pi[RS].sum()
            ybar = sum(wi * Y[k][idx] for wi, k in zip(wS, RS))
            acc = ybar.copy()
            for wk in weak:
                dm = Z[lay.mem[f"d{wk}"]]
                if wk in cfg and g in cfg[wk]:
                    dm = (1 - gamma) * dm + gamma * (Y[wk][idx] - ybar)
                new_mem[wk] = dm
                acc = acc + tgt[wk] * dm
            dirs[idx] = acc
        th, m = _hb(inst, lay, Z, dirs, upd)
        rows = [th, m] + [new_mem[wk] for wk in weak]
        return np.vstack(rows)
    return F


def rule_mifa(inst, lay, capable, varp=False):
    """MIFA (latest-report memory per client and group; direction = pi-mean of memories over capable clients) or
    FedVARP-style (memory mean + reporters' fresh-minus-memory correction with code weights). capable[g] = list of
    clients that can report g. Memory slot names 'y<k>_<g>'."""
    def F(Z, Y, cfg):
        b = Z.shape[1]
        dirs = np.zeros((inst.d, b)); upd = []
        newmem = {}
        for g, idx in enumerate(inst.groups):
            Cg = capable[g]
            Rg = _reporters(cfg, g)
            upd.append(bool(Rg))
            pc = inst.pi[Cg] / inst.pi[Cg].sum()
            old = {k: Z[lay.mem[f"y{k}_{g}"]] for k in Cg}
            new = {k: (Y[k][idx] if k in Rg else old[k]) for k in Cg}
            if not varp:
                dirs[idx] = sum(pi * new[k] for pi, k in zip(pc, Cg))
            elif Rg:
                w = inst.pi[Rg] / inst.pi[Rg].sum()
                dirs[idx] = sum(pi * old[k] for pi, k in zip(pc, Cg)) + sum(wi * (Y[k][idx] - old[k]) for wi, k in zip(w, Rg))
            for k in Cg:
                newmem[(k, g)] = new[k]
        th, m = _hb(inst, lay, Z, dirs, upd)
        rows = [th, m] + [newmem[(k, g)] for g in range(inst.G) for k in capable[g]]
        return np.vstack(rows)
    return F


def mifa_layout(inst, capable):
    return Layout(inst, [(f"y{k}_{g}", len(inst.groups[g])) for g in range(inst.G) for k in capable[g]])


def pp_layout(inst, weak, low=1):
    return Layout(inst, [(f"d{w}", len(inst.groups[low])) for w in weak])


def report_prob(inst, k, alloc, g, **kw):
    """P(client k reports group g) under an allocation."""
    return sum(pr for pr, ph in step_sequences(inst, k, alloc, **kw)
               if any(g in gs and nn > 0 for gs, nn in ph))


def calibrated_weights(inst, alloc, capable, iters=200, **kw):
    """per group multipliers c^g such that E[c_k pi_k 1_k / sum_R c_j pi_j] = pi_k / pi(capable) (participation-
    calibrated normalised weights). Exact enumeration over the 2^K report indicators (independent clients)."""
    K = inst.K
    cs = []
    for g in range(inst.G):
        Cg = capable[g]
        r = np.array([report_prob(inst, k, alloc, g, **kw) if k in Cg else 0.0 for k in range(K)])
        tgt = np.zeros(K); tgt[Cg] = inst.pi[Cg] / inst.pi[Cg].sum()
        c = np.ones(K)
        for _ in range(iters):
            nu = np.zeros(K)
            for bits in itertools.product([0, 1], repeat=K):
                b = np.array(bits)
                if (b * (r > 0)).sum() == 0 or np.any(b[r == 0]):
                    continue
                p = np.prod(np.where(b == 1, r, 1 - r))
                ww = b * c * inst.pi
                nu += p * ww / ww.sum()
            c = c * np.where(nu > 0, tgt / np.maximum(nu, 1e-300), 1.0)
        cs.append(c)
    return cs


# ------------------------------------------------------------------ finite-T transient (model M0-lin)
def quad_ops(inst, rule_maker, lay, alloc, STT_list, **kw):
    """In M0-lin every operator is a polynomial of degree <= 2 in eta (A and L are affine in eta; V does not depend
    on eta), so three exact builds at three eta nodes determine the operators for every eta exactly."""
    from m0_exact import with_eta
    ops = []
    nodes = (0.01, 0.02, 0.03)          # eta = 0 is excluded: the report normalisation divides by eta
    for e in nodes:
        j = with_eta(inst, e)
        ops.append(build(j, rule_maker(j), lay, alloc, lin=True, STT_list=STT_list, **kw))
    a, b, c = nodes

    def at(eta):
        l0 = (eta - b) * (eta - c) / ((a - b) * (a - c))
        l1 = (eta - a) * (eta - c) / ((b - a) * (b - c))
        l2 = (eta - a) * (eta - b) / ((c - a) * (c - b))
        out = {}
        for key in ("EA", "EAT", "EAA", "EAAT", "EN"):
            out[key] = l0 * ops[0][key] + l1 * ops[1][key] + l2 * ops[2][key]
        out["Q"] = [l0 * a + l1 * b + l2 * c for a, b, c in zip(ops[0]["Q"], ops[1]["Q"], ops[2]["Q"])]
        return out
    return at


def transient(inst, lay, at, STT, T, lr0, decay, Qi=0, x0_mean_map=None):
    """Exact E[F_pi(theta_t)] - F* for t = 0..T (M0-lin), eta_t = lr0/(1+t/decay), x_0 = 0 (theta_0 = 0, m_0 = 0,
    memories 0), Theta with second moment STT."""
    d, nx, nT = inst.d, lay.nx, lay.nT
    Tst = np.linalg.solve(inst.Hpi, np.hstack([inst.pi[k] * inst.H[k] for k in range(inst.K)]))
    C = np.zeros((d, nx + nT)); C[:, :d] = np.eye(d); C[:, nx:] = -Tst
    Sxx = np.zeros((nx, nx)); SxT = np.zeros((nx, nT))
    out = []
    for t in range(T + 1):
        S = np.block([[Sxx, SxT], [SxT.T, STT]])
        out.append(0.5 * np.trace(inst.Hpi @ C @ S @ C.T))
        if t == T:
            break
        o = at(lr0 / (1 + t / decay))
        rhs = (o["EAAT"] @ SxT.reshape(-1)).reshape(nx, nx)
        Sxx_new = (o["EAA"] @ Sxx.reshape(-1)).reshape(nx, nx) + rhs + rhs.T + o["Q"][Qi] + o["EN"]
        SxT = o["EA"] @ SxT + o["EAT"] @ STT
        Sxx = 0.5 * (Sxx_new + Sxx_new.T)
    return np.array(out)
