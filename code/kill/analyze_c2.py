"""C2 analysis, exactly as pre-registered in WORKLOG (2026-10-24). Reads results/confirm_c2.json (seed index 0-19 =
evaluation seeds 20-39). Prints H1r, H1-20, H1-comb, controls K-a/K-b/K-c and the stop-and-ask triggers X1/X2."""
import os
import sys
import numpy as np
sys.path.insert(0, os.path.dirname(__file__))
from analyze import load, paired, wins, t_one_sided, sign_p, line

HET = ("S2", "REV", "O", "L")
R, best = load(os.path.join(os.path.dirname(__file__), "..", "results", "confirm_c2.json"))
S10, S20 = range(10), range(20)
print("tuned server optimizers:", {k: v for k, v in best.items()})


def comb(a, b, seeds=S20, key="xent"):
    """Per-seed mean over the four heterogeneous worlds of the paired difference a - b."""
    return np.mean([paired(R, w, a, b, key, seeds) for w in HET], 0)


print("\n== H1r (seeds 20-29): deep - FedNova")
ok = True
for w in HET:
    x, m = paired(R, w, "FedNova+deep", "FedNova", "xent", S10), paired(R, w, "FedNova+deep", "FedNova", "mixt", S10)
    c = x.mean() < 0 and wins(x, "xent") >= 8 and m.mean() >= -0.005
    ok &= c
    print(f"  {w:4s} F_pi {line(x, 'xent')}  mixt {line(m, 'mixt')}  worst "
          f"{line(paired(R, w, 'FedNova+deep', 'FedNova', 'worst', S10), 'worst')}  -> {'met' if c else 'NOT met'}")
for k in ("worst", "mean"):
    x = paired(R, "S1", "FedNova+deep", "FedNova", k, S10)
    c = abs(x.mean()) <= 0.01
    ok &= c
    print(f"  S1   {k} {line(x, k)} -> {'harmless' if c else 'NOT harmless'}")
print(f"  H1r: {'MET' if ok else 'NOT MET'}")

print("\n== H1-20 (seeds 20-39): deep - FedNova, >= 15/20 per world")
ok20 = True
for w in HET + ("S1",):
    x = paired(R, w, "FedNova+deep", "FedNova", "xent", S20)
    c = x.mean() < 0 and wins(x, "xent") >= 15
    if w != "S1":
        ok20 &= c
    print(f"  {w:4s} F_pi {line(x, 'xent')}  sign p {sign_p(wins(x, 'xent'), 20):.4f}"
          f"  mixt {line(paired(R, w, 'FedNova+deep', 'FedNova', 'mixt', S20), 'mixt')}"
          f"  worst {line(paired(R, w, 'FedNova+deep', 'FedNova', 'worst', S20), 'worst')}"
          + ("" if w == "S1" else f"  -> {'met' if c else 'NOT met'}"))
print(f"  H1-20: {'MET' if ok20 else 'NOT MET'}")

x = comb("FedNova+deep", "FedNova")
k = int(np.sum(x < 0))
okc = k >= 16 and t_one_sided(x) < 0.01
print(f"\n== H1-comb: per-seed cross-world mean {x.mean():+.4f} ± {x.std(ddof=1):.4f}, {k}/20 negative, "
      f"sign p {sign_p(k, 20):.5f}, t p {t_one_sided(x):.2e} -> {'MET' if okc else 'NOT MET'}")

res = {}
for name, ctrl in (("K-a deep - top-half", "top-half"), ("K-b deep - top-double", "top-double")):
    allw = True
    print(f"\n== {name}")
    for w in HET:
        d = paired(R, w, "FedNova+deep", ctrl, "xent", S20)
        allw &= d.mean() < 0
        print(f"  {w:4s} F_pi {line(d, 'xent')}  worst {line(paired(R, w, 'FedNova+deep', ctrl, 'worst', S20), 'worst')}"
              f"  mixt {line(paired(R, w, 'FedNova+deep', ctrl, 'mixt', S20), 'mixt')}")
    c = comb("FedNova+deep", ctrl)
    kk = int(np.sum(c < 0))
    res[name] = allw and kk >= 16
    print(f"  combined {c.mean():+.4f} ± {c.std(ddof=1):.4f} {kk}/20, t p {t_one_sided(c):.2e} -> "
          f"{'MET' if res[name] else 'NOT MET'}")

print("\n== K-c (descriptive)")
for a, b in (("full-same", "FedNova+deep"), ("top-double", "FedNova"), ("top-half", "FedNova"), ("full-same", "FedNova")):
    print(f"  {a} - {b}: " + "  ".join(f"{w} {line(paired(R, w, a, b, 'xent', S20), 'xent')}" for w in HET + ("S1",)))
    c = comb(a, b)
    print(f"      combined {c.mean():+.4f} ± {c.std(ddof=1):.4f} ({int(np.sum(c < 0))}/20 lower)")

gain_deep = -comb("FedNova+deep", "FedNova").mean()
gain_half = -comb("top-half", "FedNova").mean()
dbl_vs_deep = comb("top-double", "FedNova+deep").mean()
x1, x2 = gain_half >= 0.8 * gain_deep, dbl_vs_deep <= 0
print(f"\n== stop-and-ask triggers: X1 top-half reaches {gain_half / gain_deep:.0%} of deep's pooled gain "
      f"({gain_half:+.4f} vs {gain_deep:+.4f}) -> {'TRIGGERED' if x1 else 'not triggered'};  X2 top-double - deep pooled "
      f"{dbl_vs_deep:+.4f} -> {'TRIGGERED' if x2 else 'not triggered'}")

label = ("WIN" if ok and okc and all(res.values()) else
         "NARROW MISS" if okc and all(res.values()) else "see criteria")
print(f"\n== LABEL (pre-registered rule): {label}")
print("\n== per-client cross-entropy, deep - FedNova, mean over 20 seeds (clients 0-4)")
for w in HET + ("S1",):
    pc = np.array([np.array(R[(w, 'FedNova+deep', s)]['pcx']) - np.array(R[(w, 'FedNova', s)]['pcx']) for s in S20])
    print(f"  {w:4s} " + " ".join(f"{v:+.3f}" for v in pc.mean(0)))
