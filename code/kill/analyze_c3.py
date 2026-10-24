"""C3 analysis (pre-registered H9): deep-ckpt vs FedNova on seeds 50-59, plus deep-ckpt vs deep (descriptive)."""
import os
import sys
sys.path.insert(0, os.path.dirname(__file__))
from analyze import load, paired, wins, line

R, best = load(os.path.join(os.path.dirname(__file__), "..", "results", "confirm_c3_ckpt.json"))
S = range(10)
print("tuned:", best)
ok = True
for w in ("S2", "REV", "O", "L"):
    x, m = paired(R, w, "deep-ckpt", "FedNova", "xent", S), paired(R, w, "deep-ckpt", "FedNova", "mixt", S)
    c = x.mean() < 0 and wins(x, "xent") >= 8 and m.mean() >= -0.005
    ok &= c
    print(f"  {w:4s} deep-ckpt - FedNova: F_pi {line(x, 'xent')}  mixt {line(m, 'mixt')}  worst "
          f"{line(paired(R, w, 'deep-ckpt', 'FedNova', 'worst', S), 'worst')}  -> {'met' if c else 'NOT met'}")
    print(f"       deep - FedNova: F_pi {line(paired(R, w, 'FedNova+deep', 'FedNova', 'xent', S), 'xent')};  "
          f"deep-ckpt - deep: F_pi {line(paired(R, w, 'deep-ckpt', 'FedNova+deep', 'xent', S), 'xent')}  worst "
          f"{line(paired(R, w, 'deep-ckpt', 'FedNova+deep', 'worst', S), 'worst')}")
for k in ("worst", "mean"):
    x = paired(R, "S1", "deep-ckpt", "FedNova", k, S)
    ok &= abs(x.mean()) <= 0.01
    print(f"  S1 {k} {line(x, k)}")
print(f"  H9: {'MET -> WIN' if ok else 'NOT MET'}")
