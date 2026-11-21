"""verify.py -- numerical checks of the PROVEN claims in REPORT.md (O2, O2b, O3, O5, O6/R_HB, O9).  Seeds 7900+."""
import numpy as np
rng = np.random.default_rng(7900)
print("== V1 (Prop O2) variance of the de-filtered local-run report vs sigma^2/n_eff, n_eff=(sum u^i)^2/sum u^2i")
for x in (0.045, 0.12, 0.6):
    for a in (1, 2, 3, 10, 40):
        N = 400000; h = 0.6; eta = x / h; e0 = 0.7
        e = np.full(N, e0)
        for j in range(a):
            e = e - eta * (h * e + rng.standard_normal(N))
        ghat = h * (e0 - e) / (1 - (1 - x) ** a)
        u = 1 - x; neff = sum(u**i for i in range(a))**2 / sum(u**(2*i) for i in range(a))
        print(f"  x={x:5.3f} a={a:2d}  mean {ghat.mean():.4f} (target {h*e0:.4f})  var {ghat.var():.5f}  1/neff {1/neff:.5f}  ratio {ghat.var()*neff:.4f}")
print("== V2 (Cor O2b) worst efficiency of sample weights a_k over step sets, vs 8/9")
worst = 1.0
for x in np.linspace(0.005, 0.995, 100):
    u = 1 - x
    S = lambda a: sum(u**i for i in range(a)); Q = lambda a: sum(u**(2*i) for i in range(a))
    for aset in ([1, 40], [1, 2], [1, 3, 10, 20, 40], [1, 1, 1, 1, 400], [1, 400], [2, 3, 5, 8, 13, 21, 34]):
        p = np.array([S(a)**2 / Q(a) for a in aset]); qq = np.array([S(a) for a in aset])
        eff = (1 / p.sum()) / ((qq**2 / p).sum() / qq.sum()**2)
        worst = min(worst, eff)
print(f"  worst efficiency {worst:.4f}  (bound 8/9 = {8/9:.4f})")
print("== V3 (Prop O3) mean fixed point under frozen correction errors: h(theta-theta*) = sum (nu~-pi) eps")
def law(K_case):
    if K_case == "2c":
        return dict(pi=np.array([.5, .5]), p=np.array([1., 1.]), q=np.array([0., 0.]), steps=[lambda r, n: np.full(n, 2), lambda r, n: np.full(n, 1)])
    s = [40, 20, 10]; rho = 0.7035458360522266
    st = [lambda r, n, s_=s_: np.full(n, s_) for s_ in s]
    st += [lambda r, n: np.floor(rho * 4 + r.random(n)).astype(int), lambda r, n: np.floor(rho * 2 + r.random(n)).astype(int)]
    return dict(pi=np.full(5, .2), p=np.array([1, .9, .8, .6, .5]), q=np.array([0, .05, .1, .3, .3]), steps=st)
for case, x in (("2c", 0.3), ("gpt2", 0.045), ("gpt2", 0.12)):
    L = law(case); K = len(L["pi"]); pi = L["pi"]; N = 2_000_000
    a = np.stack([L["steps"][k](rng, N) for k in range(K)], 1)
    crash = rng.random((N, K)) < L["q"]; f = rng.random((N, K))
    a = np.where(crash, np.floor(f * a).astype(int), a); a = np.where(rng.random((N, K)) < L["p"], a, 0)
    R = a > 0; am = np.maximum(a, 1)
    phi = np.where(R, (1 - (1 - x) ** am) / (am * x), 0.0)
    w = pi * R / np.maximum((pi * R).sum(1, keepdims=True), 1e-12)
    Mk = (w * phi).mean(0); nut = Mk / Mk.sum()
    eps = rng.standard_normal(K); eps -= pi @ eps                         # gauge sum pi eps = 0
    pred = (nut - pi) @ eps
    # literal check: noiseless mean recursion with these (R, a) draws, h=1, server step g = sum_R w phi (e - eps_k)
    e = 0.0; tr = []
    for i in range(200000):
        G = 0.05 * (w[i] * phi[i]).sum(); e = e - 0.05 * (w[i] * phi[i] * (e - eps)).sum(); tr.append(e)
    print(f"  {case:4s} x={x}: predicted h e* = {pred:+.5f}   long-run mean of literal chain = {np.mean(tr[20000:]):+.5f}   nu~-pi = {np.round(nut-pi,3)}")
print("== V5 (Lemma O5) pathwise averaging identity sum G_s e_s = -sum zeta_s - B (random gains, heavy ball)")
for beta in (0.0, 0.5, 0.8):
    T = 60; e = np.zeros(T + 2); e[0] = 1.3; em1 = e[0]
    G = 0.3 * rng.random(T + 1) + 0.05; zeta = 0.2 * rng.standard_normal(T + 1)
    prev = e[0]
    for s in range(T + 1):
        nxt = e[s] + beta * (e[s] - (e[s - 1] if s > 0 else e[0])) - G[s] * e[s] - zeta[s]; e[s + 1] = nxt
    t0, t1 = 10, T
    lhs = (G[t0:t1 + 1] * e[t0:t1 + 1]).sum()
    B = (e[t1 + 1] - e[t0]) - beta * (e[t1] - e[t0 - 1])
    print(f"  beta={beta}: residual {lhs + zeta[t0:t1+1].sum() + B:.2e}")
print("== V6 (Prop O6) heavy-ball horizon R_HB = (1-b)(2(1+b)-G)/(G(1+b)): stationary var = (q/G^2)/R_HB")
for G, b in ((0.043, 0.5), (0.3, 0.0), (0.1, 0.8), (1.0, 0.0)):
    N, T = 20000, 3000; e = np.zeros(N); ep = np.zeros(N)
    for s in range(T):
        e, ep = e + b * (e - ep) - G * e - rng.standard_normal(N), e
    pred = (1 / G**2) / ((1 - b) * (2 * (1 + b) - G) / (G * (1 + b)))
    print(f"  G={G} b={b}: MC var {e.var():.3f}  predicted {pred:.3f}")
print("== V7 (Lemma O9) E[clip(s+n)] = kappa s, kappa>0, for spherically symmetric n and a fixed cap c")
for dim in (1, 3, 30):
    s = np.zeros(dim); s[0] = 0.7
    for c in (0.3, 1.0, 3.0):
        n = rng.standard_normal((400000, dim)); v = s + n
        nr = np.linalg.norm(v, axis=1, keepdims=True); fv = v * np.minimum(1, c / nr)
        m = fv.mean(0)
        print(f"  dim={dim:2d} c={c}: kappa = {m[0]/s[0]:.4f}   max |perp| = {np.abs(m[1:]).max() if dim>1 else 0:.4f}")
