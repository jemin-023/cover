"""Exact-rational check of the DQ2 counterexample (review 2026-11-25 s1.1) and of the 0<eta*h<=1 claims.
Mirrors Lean `Audit.DataQuantity.dq2_counterexample` / `cpath_dq2`."""
from fractions import Fraction as F

def var_wor(c, n, B, s):
    a = len(c)
    Q = sum(x*x for x in c); P = sum(c)**2
    # direct double sum with Cwor
    tot = F(0)
    for i in range(a):
        for j in range(a):
            cw = s*(n-B)/(B*(n-1)) if i == j else -(s/(n-1))
            tot += c[i]*c[j]*cw
    assert tot == s/(n-1)*((n/B)*Q - P)
    return tot, s/B*Q, P/Q   # Var_WOR, Var_WR, a_eff

def cpath(x, a):
    return [(1-x)**(a-1-j)/a for j in range(a)]

wor, wr, aeff = var_wor(cpath(F(3,2), 2), F(6), F(1), F(1))
print("eta*h=3/2, a=2, B=1, n=6, s=1: c =", cpath(F(3,2), 2))
print("  a_eff =", aeff, " Var_WOR =", wor, " Var_WR =", wr, " WOR>WR:", wor > wr)
assert (aeff, wor, wr) == (F(1,5), F(29,80), F(5,16))

# scan: 0<x<=1 => 1<=a_eff<=a and WOR<=WR (whenever n>1, B>=1); x in (1,2): count violations
bad_le1 = bad_gt1 = tot_gt1 = 0
for a in range(1, 9):
    for xn in range(1, 41):
        x = F(xn, 20)            # 0.05 .. 2.0 (x<2)
        if x >= 2: continue
        for (n, B) in [(F(a*B_)+k, F(B_)) for B_ in (1, 2, 5) for k in (0, 3)]:
            if n <= 1: continue
            wor, wr, ae = var_wor(cpath(x, a), n, B, F(1))
            ok = (1 <= ae <= a) and wor <= wr
            if x <= 1 and not ok: bad_le1 += 1
            if x > 1:
                tot_gt1 += 1
                if not ok: bad_gt1 += 1
print("violations for eta*h<=1:", bad_le1, "(must be 0)")
print("violations for 1<eta*h<2: %d of %d" % (bad_gt1, tot_gt1))
assert bad_le1 == 0
