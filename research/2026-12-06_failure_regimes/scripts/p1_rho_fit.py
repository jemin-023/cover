"""Phase 1, exploratory curve fit (not a theory result): how fast does COVER's gain over FedNova-clip vanish as the
own-domain fraction rho falls? Inputs are the LM9 paired means (p1_verify_lm9.out): S1 rho=0, H rho=0.5, X rho=1.
Model g(rho) = c - a * rho**p with c = g(0); three points fix c, a, p exactly, so this is a guess to be tested,
not an estimate with error bars. Usage: py -3 -I p1_rho_fit.py"""
import math
g0, gh, g1 = 0.0158, 0.0123, -0.1654      # COVER-rtr2-r0-clip - FedNova-clip, mean over 20 seeds (S1, H, X)
c, a = g0, g0 - g1
p = math.log((c - gh) / a) / math.log(0.5)
rho_star = (c / a) ** (1 / p)
print(f"c={c:+.4f} a={a:.4f} p={p:.2f}  ->  crossover rho* = {rho_star:.2f}")
for r in (0.6, 0.7, 0.8, 0.9):
    print(f"  predicted gain at rho={r}: {c - a * r ** p:+.4f}")
# sensitivity: same fit with the PP2 deployment means (S1 +0.0068, H +0.0024, X -0.1810)
c2, a2 = 0.0068, 0.0068 + 0.1810
p2 = math.log((c2 - 0.0024) / a2) / math.log(0.5)
print(f"PP2: p={p2:.2f} rho*={(c2 / a2) ** (1 / p2):.2f}")
