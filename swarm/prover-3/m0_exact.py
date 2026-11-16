"""prover-3, claim A2.M0: exact first/second-moment recursion of COVER / top-only FedNova in model M0.

Model M0: F_k(th) = 1/2 (th-th_k)' H_k (th-th_k); a local SGD step on mask m is
    th <- th - eta * P_m (H_k (th - th_k) + xi),  xi iid, mean 0, Cov Sig_k (any distribution).
Coordinates are partitioned into groups (group 0 = top blocks, group 1 = lower blocks, ...). Per-block aggregation in
the code is identical for all blocks of a group (same reporter set), so groups are exact super-blocks.

Round map (code-exact, see swarm/ALGO_AS_CODED.md and code/lm/fedlora.py::run):
    client k reports group g with report y_k (path-average gradient) if it trained g for n_g >= 1 steps;
    R_g = reporters of g; w^g_k = pi_k / sum_{R_g} pi;  Delta_g = -eta tau_eff sum_{R_g} w^g_k P_g y_k;
    if R_g nonempty: m_g <- beta m_g + Delta_g ; th_g <- th_g + eta_s m_g ;  else block g untouched (m and th).
In M0, y_k = G_k (th - th_k) + n_k with G_k = D_k (I - Phi_k)/eta (Phi_k = product of the step matrices
I - eta P_m H_k, D_k = sum_g P_g / n_g over reported groups) and n_k zero-mean noise with covariance V_k.
Everything is an affine map of z = (th, m, 1) with random coefficients; see A2M0_proof.md.

Usage: import and call `exact(inst, arm, ...)`. No randomness here: everything is an exact finite enumeration.
"""
import itertools
import numpy as np


class Inst:
    """An M0 instance. groups: list of index arrays (partition of range(d)); reach[k]: tuple of groups client k can
    train in top-only mode (strong clients: all groups). weak[k]: True if client k is a weak (FLOP-bound) client."""

    def __init__(self, H, th, Sig, pi, p, q, s, weak, groups, eta, eta_s, beta, top_groups=(0,)):
        self.H, self.th, self.Sig = np.asarray(H, float), np.asarray(th, float), np.asarray(Sig, float)
        self.K, self.d = self.th.shape
        self.pi, self.p, self.q = map(lambda v: np.asarray(v, float), (pi, p, q))
        self.s = np.asarray(s, int)
        self.weak = np.asarray(weak, bool)
        self.groups = [np.asarray(g, int) for g in groups]
        self.G = len(self.groups)
        self.top_groups = tuple(top_groups)
        self.eta, self.eta_s, self.beta = float(eta), float(eta_s), float(beta)
        self.tau = float(self.pi @ self.s)                 # tau_eff from FULL budgets, as coded
        self.alpha = self.eta_s * self.eta * self.tau
        self.Pg = [np.diag(np.isin(np.arange(self.d), g).astype(float)) for g in self.groups]
        Hpi = np.einsum("k,kij->ij", self.pi, self.H)
        self.Hpi = Hpi
        self.thstar = np.linalg.solve(Hpi, np.einsum("k,kij,kj->i", self.pi, self.H, self.th))
        self.Fstar = 0.5 * sum(self.pi[k] * (self.th[k] - self.thstar) @ self.H[k] @ (self.th[k] - self.thstar)
                               for k in range(self.K))

    def F(self, th):
        return 0.5 * sum(self.pi[k] * (th - self.th[k]) @ self.H[k] @ (th - self.th[k]) for k in range(self.K))


def _floor_law(x):
    """law of floor(x + u), u ~ U(0,1): list of (value, prob)."""
    m = int(np.floor(x + 1e-12))
    f = x - m
    out = [(m, 1.0 - f)]
    if f > 1e-12:
        out.append((m + 1, f))
    return [(v, pr) for v, pr in out if pr > 0]


def step_sequences(inst, k, arm, rho=0.7, cost=0.7, lam=1.0):
    """All executed step sequences of client k in one round with their probabilities (absent/zero-step outcomes
    are dropped; their probability is implicit). A sequence is a list of (groups_trained_tuple, n_steps) phases.
    arm: 'top'  = top-only FedNova (code arm "FedNova"): weak trains top groups with s_k steps;
         'cover'= COVER: weak trains all groups with floor(rho s_k + u) steps;
         'mix'  = (extension, C.2) weak runs floor(rho s+u) full-depth steps then floor((1-rho/cost) s+u') top steps;
         'ts'   = (extension) time sharing: with prob lam a COVER round, else a top-only round.
    Crash (prob q_k): executed steps = floor(f * total), f ~ U(0,1), i.e. j w.p. 1/total for j = 0..total-1;
    the first j steps of the sequence are executed (phases in order)."""
    allg = tuple(range(inst.G))
    s = int(inst.s[k])
    if not inst.weak[k]:
        plans = [(1.0, [(allg, s)])]
    else:
        top = inst.top_groups
        if arm == "top":
            plans = [(1.0, [(top, s)])]
        elif arm == "cover":
            plans = [(pr, [(allg, a)]) for a, pr in _floor_law(rho * s)]
        elif arm == "mix":
            plans = [(p1 * p2, [(allg, a), (top, b)]) for a, p1 in _floor_law(rho * s)
                     for b, p2 in _floor_law(max(0.0, 1 - rho / cost) * s)]
        elif arm == "ts":
            plans = [(lam * pr, [(allg, a)]) for a, pr in _floor_law(rho * s)] + [((1 - lam), [(top, s)])]
            plans = [pl for pl in plans if pl[0] > 0]
        else:
            raise ValueError(arm)
    out = []
    for pr, phases in plans:
        tot = sum(n for _, n in phases)
        if tot == 0:
            continue
        # no crash
        out.append((inst.p[k] * pr * (1 - inst.q[k]), phases))
        # crash: execute first j steps, j = 0..tot-1 uniformly
        for j in range(1, tot):
            rem, ph = j, []
            for g, n in phases:
                take = min(n, rem)
                if take > 0:
                    ph.append((g, take))
                rem -= take
            out.append((inst.p[k] * pr * inst.q[k] / tot, ph))
    # merge identical sequences
    merged = {}
    for pr, ph in out:
        key = tuple((tuple(g), n) for g, n in ph if n > 0)
        merged[key] = merged.get(key, 0.0) + pr
    return [(pr, [(g, n) for g, n in key]) for key, pr in merged.items() if pr > 0]


def report_matrices(inst, k, phases, lin=False):
    """(type, Gt, V): type = frozenset of reported groups; Gt = [G, -G th_k] (d x (d+1)) so y = Gt (th;1) + n;
    V = Cov(n). lin=True: first-order-in-eta report (gradients evaluated at the round start point; model M0-lin)."""
    d, eta, H, Sig = inst.d, inst.eta, inst.H[k], inst.Sig[k]
    I = np.eye(d)
    Phi = I.copy()                     # e_end = Phi e0 + noise,  e = th - th_k
    C = np.zeros((d, d))               # Cov of the noise part of e_end
    ng = np.zeros(inst.G, int)
    for gs, n in phases:
        Pm = sum(inst.Pg[g] for g in gs)
        A = I - eta * Pm @ H
        for _ in range(n):
            if lin:
                Phi = Phi - eta * Pm @ H
                C = C + eta ** 2 * Pm @ Sig @ Pm
            else:
                Phi = A @ Phi
                C = A @ C @ A.T + eta ** 2 * Pm @ Sig @ Pm
        for g in gs:
            ng[g] += n
    typ = frozenset(g for g in range(inst.G) if ng[g] >= 1)
    Dg = sum(inst.Pg[g] / (eta * ng[g]) for g in typ)
    G = Dg @ (I - Phi)                 # y = -(th_end - th_t)/(eta n_g) on reported groups = G (th_t - th_k) + n
    V = Dg @ C @ Dg
    Gt = np.hstack([G, -(G @ inst.th[k])[:, None]])
    return typ, Gt, V


def client_types(inst, k, arm, lin=False, **kw):
    """dict type -> (prob, E[Gt], E[Gt (x) Gt], E[V]) conditional on that type."""
    acc = {}
    for pr, ph in step_sequences(inst, k, arm, **kw):
        typ, Gt, V = report_matrices(inst, k, ph, lin)
        if typ not in acc:
            acc[typ] = [0.0, 0.0, 0.0, 0.0]
        a = acc[typ]
        a[0] += pr
        a[1] = a[1] + pr * Gt
        a[2] = a[2] + pr * np.kron(Gt, Gt)
        a[3] = a[3] + pr * V
    return {t: (a[0], a[1] / a[0], a[2] / a[0], a[3] / a[0]) for t, a in acc.items()}


def configs(inst, types):
    """Enumerate joint report-type configurations: yields (prob, list of type-or-None per client)."""
    opts = []
    for k in range(inst.K):
        tk = types[k]
        none = 1.0 - sum(v[0] for v in tk.values())
        o = [(None, none)] if none > 1e-15 else []
        o += [(t, v[0]) for t, v in tk.items()]
        opts.append(o)
    for combo in itertools.product(*opts):
        pr = float(np.prod([c[1] for c in combo]))
        if pr > 0:
            yield pr, [c[0] for c in combo]


def weights(inst, cfg):
    """Q[k] (d-vector, diag of Q_k) and E (d-vector, 1 on groups with >=1 reporter) for a configuration."""
    Q = np.zeros((inst.K, inst.d))
    E = np.zeros(inst.d)
    for g in range(inst.G):
        Rg = [k for k in range(inst.K) if cfg[k] is not None and g in cfg[k]]
        if not Rg:
            continue
        E[inst.groups[g]] = 1.0
        tot = inst.pi[Rg].sum()
        for k in Rg:
            Q[k, inst.groups[g]] = inst.pi[k] / tot
    return Q, E


def operator(inst, arm, lin=False, **kw):
    """E[A~ (x) A~] (row-major vec), E[noise], E[A~] and E[M~], E[E_R] for one round at the instance's eta."""
    d, K = inst.d, inst.K
    n = 2 * d + 1
    be, es, eta, tau, al = inst.beta, inst.eta_s, inst.eta, inst.tau, inst.alpha
    types = [client_types(inst, k, arm, lin, **kw) for k in range(K)]
    J = np.zeros((n, d)); J[:d] = al * np.eye(d); J[d:2 * d] = eta * tau * np.eye(d)
    Pt = np.zeros((d + 1, n)); Pt[:d, :d] = np.eye(d); Pt[d, n - 1] = 1.0
    JJ, PP = np.kron(J, J), np.kron(Pt, Pt)
    EAA = np.zeros((n * n, n * n)); EA = np.zeros((n, n)); EN = np.zeros((n, n))
    Mbar_tot = np.zeros((d, d + 1)); Ebar = np.zeros(d)
    for pr, cfg in configs(inst, types):
        Q, E = weights(inst, cfg)
        A0 = np.eye(n)
        A0[:d, d:2 * d] = es * be * np.diag(E)
        A0[d:2 * d, d:2 * d] = np.diag(1 - (1 - be) * E)
        rep = [k for k in range(K) if cfg[k] is not None]
        Mb = sum(Q[k][:, None] * types[k][cfg[k]][1] for k in rep) if rep else np.zeros((d, d + 1))
        EMM = np.zeros((d * d, (d + 1) ** 2))
        for k in rep:
            for j in rep:
                qq = np.kron(Q[k], Q[j])[:, None]
                if k == j:
                    EMM += qq * types[k][cfg[k]][2]
                else:
                    EMM += qq * np.kron(types[k][cfg[k]][1], types[j][cfg[j]][1])
        B = J @ Mb @ Pt
        EAA += pr * (np.kron(A0, A0) - np.kron(A0, B) - np.kron(B, A0) + JJ @ EMM @ PP)
        EA += pr * (A0 - B)
        Vn = sum(Q[k][:, None] * types[k][cfg[k]][3] * Q[k][None, :] for k in rep) if rep else np.zeros((d, d))
        EN += pr * (J @ Vn @ J.T)
        Mbar_tot += pr * Mb; Ebar += pr * E
    return dict(EAA=EAA, EN=EN, EA=EA, Mbar=Mbar_tot, Ebar=Ebar, types=types, n=n)


def exact(inst, arm, lin=False, **kw):
    """Exact stationary first and second moments of (th, m) and the stationary excess loss decomposition."""
    d = inst.d
    op = operator(inst, arm, lin, **kw)
    EAA, EN, EA, Mbar_tot, Ebar, types, n = (op[x] for x in ("EAA", "EN", "EA", "Mbar", "Ebar", "types", "n"))
    # stability: spectral radius of E[A (x) A] restricted to the (th, m) block, and of E[A]
    idx = [i * n + j for i in range(2 * d) for j in range(2 * d)]
    rho2 = max(abs(np.linalg.eigvals(EAA[np.ix_(idx, idx)])))
    rho1 = max(abs(np.linalg.eigvals(EA[:2 * d, :2 * d])))
    # stationary homogeneous second moment: x = EAA x + vec(EN), x[last,last] = 1
    Mx = np.eye(n * n) - EAA
    rhs = EN.reshape(-1).copy()
    last = n * n - 1
    Mx[last] = 0.0; Mx[last, last] = 1.0; rhs[last] = 1.0
    S = np.linalg.solve(Mx, rhs).reshape(n, n)
    S = 0.5 * (S + S.T)
    mu = S[:2 * d, n - 1]
    Cov = S[:2 * d, :2 * d] - np.outer(mu, mu)
    mth, Cth = mu[:d], Cov[:d, :d]
    # closed-form mean fixed point: th_bar = Mbar^{-1} cbar, Mbar = E[M] = sum_k W_k Gbar_k
    thbar = np.linalg.solve(Mbar_tot[:, :d], -Mbar_tot[:, d])
    b = mth - inst.thstar
    bias2 = 0.5 * b @ inst.Hpi @ b
    var = 0.5 * np.trace(inst.Hpi @ Cth)
    return dict(mu_th=mth, mu_m=mu[d:], Cov_th=Cth, thbar_formula=thbar, bias2=bias2, var=var, excess=bias2 + var,
                rho_meansq=rho2, rho_mean=rho1, Ebar=Ebar, types=types)


# ------------------------------------------------------------------ participation moments and M0-lin closed form
def participation(inst, arm, **kw):
    """Exact participation moments (lin types): nu[g] = E w^g, C[g][h] = Cov(w^g, w^h), Vk[g][k] = E[(w^g_k)^2 / n_g,k]
    contribution needed for isotropic noise, P_empty[g]."""
    K, Gn = inst.K, inst.G
    types = [client_types(inst, k, arm, lin=True, **kw) for k in range(K)]
    # per type: E[1/n_g | type] for isotropic noise. Recover from V: lin V = sum_g P_g sigma^2/n_g (Sig isotropic).
    W = []
    probs = []
    for pr, cfg in configs(inst, types):
        Wg = np.zeros((Gn, K))
        for g in range(Gn):
            Rg = [k for k in range(K) if cfg[k] is not None and g in cfg[k]]
            if Rg:
                Wg[g, Rg] = inst.pi[Rg] / inst.pi[Rg].sum()
        W.append(Wg); probs.append(pr)
    W = np.array(W); probs = np.array(probs)
    nu = np.einsum("c,cgk->gk", probs, W)
    Ww = np.einsum("c,cgk,chj->gkhj", probs, W, W) - np.einsum("gk,hj->gkhj", nu, nu)
    Pempty = np.einsum("c,c->", probs, 0 * probs)
    return dict(nu=nu, C=Ww, probs=probs, W=W, types=types)


def lin_closed_form(inst, arm, **kw):
    """Closed form of the stationary excess loss in model M0-lin with COMMON curvature H_k = H (any PD H with
    cross-block terms) and P(R_g empty) = 0 for every group (assumption A6). General noise covariances.
        E F - F* = 1/2 b'Hb + kappa tr(Sig_eps Rinv),  b = H^{-1} sum_g P_g Gam nu^g,  Gam = H (Th - th* 1'),
        Sig_eps = sum_{g,h} P_g Gam C_gh Gam' P_h + E[sum_k Q_k V_k Q_k],
        kappa = alpha (1+beta)/(2(1-beta)),  Rinv = (2(1+beta) I - alpha H)^{-1}."""
    H = inst.H[0]
    assert all(np.allclose(H, Hk) for Hk in inst.H), "lin_closed_form needs common H"
    d, K, al, be = inst.d, inst.K, inst.alpha, inst.beta
    par = participation(inst, arm, **kw)
    Gam = H @ (inst.th - inst.thstar).T                         # d x K gradient offsets at th*
    u = sum(inst.Pg[g] @ Gam @ par["nu"][g] for g in range(inst.G))
    b = np.linalg.solve(H, u)
    bias2 = 0.5 * b @ H @ b
    Sp = sum(inst.Pg[g] @ Gam @ par["C"][g, :, h, :] @ Gam.T @ inst.Pg[h] for g in range(inst.G) for h in range(inst.G))
    # noise part: E[sum_k Q_k V_k Q_k]
    types = par["types"]
    Sn = np.zeros((d, d))
    for pr, cfg in configs(inst, types):
        Q, E = weights(inst, cfg)
        assert E.min() > 0, "assumption A6 violated: some group has no reporter with positive probability"
        for k in range(K):
            if cfg[k] is not None:
                Sn += pr * Q[k][:, None] * types[k][cfg[k]][3] * Q[k][None, :]
    Rinv = np.linalg.inv(2 * (1 + be) * np.eye(d) - al * H)
    kap = al * (1 + be) / (2 * (1 - be))
    var_part = kap * np.trace(Sp @ Rinv)
    var_noise = kap * np.trace(Sn @ Rinv)
    return dict(bias2=bias2, var_part=var_part, var_noise=var_noise, excess=bias2 + var_part + var_noise,
                thbar=inst.thstar + b, nu=par["nu"], Sig_eps=Sp + Sn)


def with_eta(inst, eta, eta_s=None, beta=None):
    import copy
    j = copy.copy(inst)
    j.eta = float(eta)
    if eta_s is not None:
        j.eta_s = float(eta_s)
    if beta is not None:
        j.beta = float(beta)
    j.alpha = j.eta_s * j.eta * j.tau
    return j


def transient(inst, arm, T, lr0, decay, th0=None, lin=False, **kw):
    """Exact E[F_pi(th_t)] - F* for t = 0..T under the code's decaying local rate eta_t = lr0/(1+t/decay)
    (round t uses eta_t), from th_0 = th0 (default 0, as the code's zero-initialised B), m_0 = 0."""
    d = inst.d
    n = 2 * d + 1
    z = np.zeros(n); z[n - 1] = 1.0
    z[:d] = 0.0 if th0 is None else th0
    x = np.outer(z, z).reshape(-1)
    out = []
    def ex(x):
        S = x.reshape(n, n)
        mu = S[:d, n - 1]
        C = S[:d, :d] - np.outer(mu, mu)
        b = mu - inst.thstar
        return 0.5 * b @ inst.Hpi @ b + 0.5 * np.trace(inst.Hpi @ C), 0.5 * b @ inst.Hpi @ b
    out.append(ex(x))
    for t in range(T):
        op = operator(with_eta(inst, lr0 / (1 + t / decay)), arm, lin, **kw)
        x = op["EAA"] @ x + op["EN"].reshape(-1)
        out.append(ex(x))
    return np.array(out)       # columns: excess, bias2-part
