"""COVER-clip at the tuned (1.0,0.5) vs the smaller (1.0,0.0), DC pilot tuning seeds 100-102 (dev data only)."""
from common import *
rows = load("dcp_w*.jsonl")
I = {}
for r in rows:
    I[(r["world"], r["arm"], tuple(r["hp"]), r["seed"])] = r
for w in ("X", "H", "S1", "Q", "L"):
    for hp in [(1.0, 0.5), (1.0, 0.0)]:
        rr = [I[k] for k in sorted(I) if k[0] == w and k[1] == "COVER-clip" and k[2] == hp]
        if rr:
            print(f"{w} COVER-clip {hp}: F {[round(F(r),4) for r in rr]} mean {np.mean([F(r) for r in rr]):.4f} D1 {[r['seed'] for r in rr if strict_blow(r)]}"
                  f" max eval-mark minus base {[round(max(np.mean(c) for _,c in r['hist'])-np.mean(r['base_pc']),3) for r in rr]}")
    fn = [I[k] for k in sorted(I) if k[0] == w and k[1] == "FedNova-clip"]
    if fn: print(f"{w} FedNova-clip {fn[0]['hp']}: mean {np.mean([F(r) for r in fn]):.4f}")
