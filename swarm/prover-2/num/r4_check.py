"""prover-2 checks for Claim E.R4 (clipped FedNova-uniform aggregator as coded in fedlora.clip_reports / run).

Part 1 (exact, enumeration): GPT-2 participation law (ALGO_AS_CODED addendum items 1, 4): per-round report
probabilities, P(|R_l| <= 2) (clip cannot bind), participation shares rho_k = pi_k E[I_k / sum_{j in R} pi_j] and
normalised mean-field objective weights, for COVER (all blocks) and top-only FedNova (top / lower blocks).
Part 2 (adversarial random search, seed 1011): single-client contribution bound w_k c M_hi, sensitivity bounds,
n <= 2 unboundedness, coalition breakdown at m >= ceil(n/2).
Part 3: clip shrinkage E[P_C(mu + xi)] = gamma mu, gamma <= 1 (spherical noise, fixed cap), Monte Carlo.
"""
import itertools
import numpy as np

K = 5
PI = np.full(K, 0.2)
AVAIL = np.array([1.0, 0.9, 0.8, 0.6, 0.5])
MIDDROP = np.array([0.0, 0.05, 0.1, 0.3, 0.3])
TAU = np.array([40, 20, 10, 4, 2])
C_RATIO = 0.703546


def step_law(k, arm):
    """Distribution of steps a_k before crash."""
    s = TAU[k]
    if k < 3 or arm == "top":
        return {int(s): 1.0}
    x = C_RATIO * s
    lo = int(np.floor(x))
    return {lo: 1 - (x - lo), lo + 1: x - lo}


def report_prob(k, arm):
    """P(client k reports) = avail * (1 - q * P(int(f*a) == 0)), f ~ U(0,1): int(f a) = 0 iff f < 1/a."""
    pz = sum(p * min(1.0, 1.0 / a) for a, p in step_law(k, arm).items() if a > 0)
    return AVAIL[k] * (1 - MIDDROP[k] * pz)


def shares(p, members):
    """rho_k = pi_k E[I_k / sum_{j in R} pi_j], R = reporters among `members`; and P(|R| <= 2), P(R empty)."""
    rho = np.zeros(K)
    p_le2 = p_empty = 0.0
    for pat in itertools.product([0, 1], repeat=len(members)):
        pr = np.prod([p[m] if b else 1 - p[m] for m, b in zip(members, pat)])
        R = [m for m, b in zip(members, pat) if b]
        if len(R) <= 2:
            p_le2 += pr
        if not R:
            p_empty += pr
            continue
        for m in R:
            rho[m] += pr * PI[m] / PI[R].sum()
    return rho, p_le2, p_empty


print("Part 1: GPT-2 participation law")
for arm in ("cover", "top"):
    p = np.array([report_prob(k, arm) for k in range(K)])
    print(f" arm={arm}: P(report) = {np.round(p, 4)}")
    blocks = {"all blocks": list(range(K))} if arm == "cover" else {"top blocks": list(range(K)), "lower blocks": [0, 1, 2]}
    for name, mem in blocks.items():
        rho, le2, emp = shares(p, mem)
        print(f"   {name}: P(|R|<=2) = {le2:.4f}, P(R empty) = {emp:.4f}; rho = {np.round(rho, 4)}; "
              f"normalised objective weights rho/sum = {np.round(rho / rho.sum(), 4)} (target pi = 0.2 each)")
    if arm == "cover":
        for k in (3, 4):
            law = step_law(k, arm)
            # steps given reporting (crash truncation int(f a), f~U(0,1)) -> law of reported steps
            rep = {}
            for a, pa in law.items():
                rep[a] = rep.get(a, 0) + pa * (1 - MIDDROP[k])
                for j in range(1, a):           # int(f a) = j w.p. 1/a
                    rep[j] = rep.get(j, 0) + pa * MIDDROP[k] / a
            Z = sum(rep.values())
            Ea = sum(a * q for a, q in rep.items()) / Z
            Einv = sum(q / a for a, q in rep.items()) / Z
            print(f"   client {k}: reported-step law {({a: round(q / Z, 4) for a, q in sorted(rep.items())})}, "
                  f"E[a]E[1/a] = {Ea * Einv:.4f} (variance factor removed by expected-step normalisation, I3)")

print("\nPart 2: clip influence, adversarial random search")
rng = np.random.default_rng(1011)
c = 2.0


def clip_agg(ys, w, c):
    nrm = np.linalg.norm(ys, axis=1)
    cap = c * np.median(nrm)
    f = np.minimum(1.0, cap / np.maximum(nrm, 1e-30))
    return (w[:, None] * f[:, None] * ys).sum(0), f


def m_hi_lo(others):
    o = np.sort(others)
    n = len(o) + 1
    if n == 1:
        return np.inf, 0.0
    if n == 2:
        return np.inf, o[0] / 2
    if n % 2 == 1:
        q = (n - 1) // 2
        return o[q], o[q - 1]                       # (q+1)-th and q-th smallest of the 2q others (1-based)
    q = n // 2
    return (o[q - 1] + o[q]) / 2, (o[q - 2] + o[q - 1]) / 2


worst_own, worst_sens_lo, worst_sens_hi = 0.0, np.inf, 0.0
for trial in range(20000):
    n = int(rng.integers(3, 8))
    Dm = int(rng.integers(1, 4))
    ys = rng.normal(size=(n, Dm)) * rng.lognormal(0, 1.5, size=(n, 1))
    pis = rng.dirichlet(np.ones(n))
    w = pis / pis.sum()
    k = 0
    others = np.linalg.norm(ys[1:], axis=1)
    Mhi, Mlo = m_hi_lo(others)
    best_own, best_sens = 0.0, 0.0
    cands = [rng.normal(size=Dm) * 10 ** rng.uniform(-3, 4) for _ in range(30)]
    aggs = []
    for y in cands:
        ys[0] = y
        A, f = clip_agg(ys, w, c)
        best_own = max(best_own, w[0] * f[0] * np.linalg.norm(y))
        aggs.append(A)
    for i in range(len(aggs)):
        for j in range(i):
            best_sens = max(best_sens, np.linalg.norm(aggs[i] - aggs[j]))
    worst_own = max(worst_own, best_own / (w[0] * c * Mhi))
    hi = 2 * w[0] * c * Mhi + (1 - w[0]) * c * (Mhi - Mlo)
    worst_sens_hi = max(worst_sens_hi, best_sens / hi)
    # attained lower bound: y = +L u and -L u with L huge
    u = rng.normal(size=Dm)
    u /= np.linalg.norm(u)
    ys[0] = 1e9 * u
    A1, _ = clip_agg(ys, w, c)
    ys[0] = -1e9 * u
    A2, _ = clip_agg(ys, w, c)
    worst_sens_lo = min(worst_sens_lo, np.linalg.norm(A1 - A2) / (2 * w[0] * c * Mhi))
print(f" n>=3: max over search of own/(w_k c M_hi) = {worst_own:.6f} (bound 1); "
      f"max sens/upper bound = {worst_sens_hi:.6f} (<=1); min over trials of (±L u) sens/(2 w_k c M_hi) = {worst_sens_lo:.6f} (=1: attained)")
for n in (1, 2):
    ys = rng.normal(size=(n, 3))
    w = np.full(n, 1 / n)
    vals = []
    for L in (1e1, 1e3, 1e6):
        ys[0] = L * np.array([1.0, 0, 0])
        A, f = clip_agg(ys, w, c)
        vals.append(np.linalg.norm(A))
    print(f" n={n}: |aggregate| as client 0's norm -> 1e1,1e3,1e6: {np.round(vals, 1)} (unbounded; clip factor {f[0]:.3f})")
# n=2 with c<2: still unbounded
ys = np.array([[1e6, 0.0], [0.0, 1.0]])
A, f = clip_agg(ys, np.array([.5, .5]), 0.5)
print(f" n=2, c=0.5: |aggregate| with norm 1e6 = {np.linalg.norm(A):.1f} (cap = c(x+m)/2 grows with x)")
# coalition
for n in (3, 4, 5, 6, 7):
    res = []
    for m in range(1, n):
        ys = rng.normal(size=(n, 2))
        w = np.full(n, 1 / n)
        ys[:m] = 1e8 * np.array([1.0, 0.0])
        A, _ = clip_agg(ys, w, c)
        res.append((m, f"{np.linalg.norm(A):.2e}"))
    print(f" n={n}: coalition size m -> |aggregate| with coalition norms 1e8: {res}; breakdown predicted at m >= {int(np.ceil(n / 2))}")

print("\nPart 3: clip shrinkage gamma = <E P_C(mu+xi), mu>/|mu|^2 (spherical Gaussian xi, fixed cap C)")
for D, s, C in [(1, 1.0, 1.0), (10, 0.3, 1.0), (100, 0.2, 2.0), (100, 0.05, 2.0), (1000, 0.1, 2.0), (10, 3.0, 5.0)]:
    mu = np.zeros(D)
    mu[0] = 1.0
    xi = rng.normal(size=(200000, D)) * s
    y = mu + xi
    nr = np.linalg.norm(y, axis=1)
    P = y * np.minimum(1, C / nr)[:, None]
    m = P.mean(0)
    print(f"  D={D:5d} sigma={s} C={C}: gamma = {m[0]:.4f}, |orthogonal part| = {np.linalg.norm(m[1:]):.4f} "
          f"(E|y| = {nr.mean():.2f})")
