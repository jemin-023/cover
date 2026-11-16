"""prover-1: symbolic/numeric checks of the scalar mean-square (MS) stability condition (D.1, Lemma D2)
and of the discounted AR(2) gain gamma_r (A1.M0 Lemma 5).
Scalar random heavy ball: x_{t+1} = (1+b - alpha A_t) x_t - b x_{t-1}, A_t iid, mean m, variance v.
Claim: MS-stable  <=>  |b|<1, 0 < alpha m < 2(1+b), alpha^2 v (1+b) < alpha m (1-b)(2(1+b) - alpha m)."""
import numpy as np
import sympy as sp

b, al, m, v, z = sp.symbols("beta alpha m v z", real=True)
S1 = 1 + b - al * m                  # E s
S2 = S1 ** 2 + al ** 2 * v           # E s^2
Mmat = sp.Matrix([[S2, -2 * b * S1, b ** 2], [S1, -b, 0], [1, 0, 0]])
cp = sp.factor((z * sp.eye(3) - Mmat).det())
print("char poly of the 3x3 second-moment map:", sp.expand(cp))
# value at z=1 must change sign exactly on the claimed boundary
at1 = sp.factor(cp.subs(z, 1))
claim = sp.factor(al * m * (1 - b) * (2 * (1 + b) - al * m) - al ** 2 * v * (1 + b))
print("p(1) =", at1, "\nclaimed margin =", claim, "\nratio:", sp.simplify(at1 / claim))

# numeric: spectral radius < 1 iff claimed condition, random parameters
rng = np.random.default_rng(1003)
bad = 0
for _ in range(20000):
    bb = rng.uniform(0, 0.99); aa = 1.0; mm = rng.uniform(0.001, 2 * (1 + bb) * 1.2); vv = rng.uniform(0, 3) ** 2
    s1 = 1 + bb - aa * mm; s2 = s1 ** 2 + aa ** 2 * vv
    rad = max(abs(np.linalg.eigvals(np.array([[s2, -2 * bb * s1, bb ** 2], [s1, -bb, 0], [1, 0, 0]]))))
    cond = (0 < aa * mm < 2 * (1 + bb)) and (aa ** 2 * vv * (1 + bb) < aa * mm * (1 - bb) * (2 * (1 + bb) - aa * mm))
    if (rad < 1) != cond and abs(rad - 1) > 1e-9:
        bad += 1
print("numeric MS-condition mismatches in 20000 draws:", bad)

# discounted gain: gamma_r(l) = sum_j r^{-j} g_j^2, g = impulse response of y_{t+1} = s y_t - b y_{t-1} + eps_t
def gam_closed(r, bb, s):
    return r ** 2 * (r + bb) / ((r - bb) * ((r + bb) ** 2 - r * s ** 2))
worst = 0
for _ in range(2000):
    bb = rng.uniform(0, 0.95); s = rng.uniform(-1.9, 1.9) * (1 + bb) / 2 * 1.9 / 1.9
    roots = np.roots([1, -s, bb]); rr = max(abs(roots)) ** 2
    if rr >= 0.999:
        continue
    r = rng.uniform(rr, 1.0) if rr < 1 else None
    h = [1.0, s / np.sqrt(r)]; tot = 1.0 + h[1] ** 2      # h_j = g_j r^{-j/2}
    for j in range(2, 200000):
        h.append(s / np.sqrt(r) * h[-1] - bb / r * h[-2]); tot += h[-1] ** 2
        if j > 50 and h[-1] ** 2 + h[-2] ** 2 < 1e-20:
            break
    worst = max(worst, abs(tot - gam_closed(r, bb, s)) / tot)
print("max rel. error of closed-form discounted gain:", worst)
