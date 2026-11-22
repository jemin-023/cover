"""World3 with hspread=0 must equal bsim.World2; TOP arm runs; timing of one grid point."""
import time, numpy as np, rexp, bsim, osim
a = rexp.World3("X", 50, 7200, h=0.6, hhet=0.3, D=16); b = bsim.World2("X", 50, 7200, h=0.6, hhet=0.3, D=16)
assert np.array_equal(a.h, b.h) and np.array_equal(a.th, b.th)
c = rexp.World3("X", 50, 7200, h=0.6, hspread=1.0, D=16)
print("h range per coord (client 0, world 0):", c.h[0, 0].min().round(3), c.h[0, 0].max().round(3))
print("grad-offset var ratio (should be ~1):", np.var(c.h * (c.th - c.th.mean(1, keepdims=True))) / np.var(b.h * (b.th - b.th.mean(1, keepdims=True))))
for arm in ["COVER", "TOP", "BAWB10"]:
    r, kw = rexp.arm(arm); t = time.time()
    out = osim.run(rexp.World3("X", 300, 7200, hspread=1.0, D=16), r, eta_s=0.3, beta=0.5, seed=7201, **kw)
    print(arm, round(out["metric"], 5), "PP2", round(out["pa"][-3][0], 5), f"{time.time()-t:.1f}s")
