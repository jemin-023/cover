"""Symbolic checks for B.1: scalar curvature example r = ((1-c^2)/(1+c^2))^2, block inverse (H^{-1})_ll = S^{-1},
Lemma B1.4 loss identity, and the cross-block covariance of H Σ_θ H with block-diagonal Σ_θ."""
import sympy as sp

c = sp.symbols('c', real=True)
H = sp.Matrix([[1, c], [c, 1]])
Sb = H * sp.eye(2) * H
r = 1 - Sb[0, 1] ** 2 / (Sb[0, 0] * Sb[1, 1])
print("r(c) - ((1-c^2)/(1+c^2))^2 =", sp.simplify(r - ((1 - c ** 2) / (1 + c ** 2)) ** 2))

# block inverse with 2x2 blocks, generic symmetric 4x4 (numeric-symbolic: random rationals)
import random
random.seed(1009)
M = sp.Matrix(4, 4, lambda i, j: sp.Rational(random.randint(-5, 5), 3))
Hs = M * M.T + sp.eye(4)
Sll = Hs[:2, :2] - Hs[:2, 2:] * Hs[2:, 2:].inv() * Hs[2:, :2]
print("(H^-1)_ll - S^-1 =", sp.simplify(Hs.inv()[:2, :2] - Sll.inv()))

# loss identity: F(θ) - F* = ½ (Hθ - b)ᵀ H^{-1} (Hθ - b)
th = sp.Matrix(sp.symbols('t0:4'))
b = sp.Matrix(sp.symbols('b0:4'))
F = lambda x: (x.T * Hs * x / 2 - b.T * x)[0]
ts = Hs.inv() * b
print("loss identity residual =", sp.simplify(F(th) - F(ts) - ((Hs * th - b).T * Hs.inv() * (Hs * th - b))[0] / 2))

# cross block of H Σθ H for block-diagonal Σθ
a11, a12, a22, s1, s2 = sp.symbols('h11 h12 h22 s1 s2', real=True)
H2 = sp.Matrix([[a11, a12], [a12, a22]])
St = sp.diag(s1, s2)
print("cross block of HΣH - (h11 s1 h12 + h12 s2 h22) =", sp.simplify((H2 * St * H2)[0, 1] - (a11 * s1 * a12 + a12 * s2 * a22)))
