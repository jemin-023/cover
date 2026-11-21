import numpy as np
rng = np.random.default_rng(7920)
t = 30
xi = rng.standard_normal((200000, t)); b = np.cumsum(xi, 1) / np.arange(1, t + 1)
for t0 in (1, 3, 15, 30):
    W = t - t0 + 1; kap = t / W**2 * sum((2 * (m - t0) + 1) / m for m in range(t0, t + 1))
    mc = b[:, t0 - 1:].mean(1).var() / b[:, -1].var()
    print(f"t0={t0:2d}: kappa formula {kap:.4f}  MC {mc:.4f}")
print("polynomial weights w_s = s^p on s=1..t: bias inflation kappa_p vs continuum 2(p+1)/(2p+1); noise window fraction vs (2p+1)/(p+1)^2")
for p in (0, 2, 4, 8):
    w = np.arange(1, t + 1) ** float(p); w /= w.sum()
    mc = (b * w).sum(1).var() / b[:, -1].var()
    nf = 1 / (t * (w**2).sum())
    print(f"p={p}: kappa MC {mc:.3f}  continuum {2*(p+1)/(2*p+1):.3f} | noise fraction {nf:.3f}  continuum {(2*p+1)/(p+1)**2:.3f}")
