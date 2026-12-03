"""Proposed reporting for heavy-tailed paired deltas: Hodges-Lehmann + Wilcoxon-inverted CI, sign-test CI for the median,
and Clopper-Pearson CI for the blow-up rate. Applied to existing X campaigns (fp16-only pool kept separate from LM3 bf16)."""
from common import *
A, B = "COVER-clip", "FedNova-clip"
def deltas(pat, w):
    I = index(load(pat))
    ss = sorted(s for (ww, a, s) in I if ww == w and a == A and (w, B, s) in I)
    return np.array([F(I[(w, A, s)]) - F(I[(w, B, s)]) for s in ss]), sum(strict_blow(I[(w, A, s)]) for s in ss)
def hl_ci(d, alpha=.05):
    d = np.sort(np.asarray(d)); n = len(d)
    w = np.sort([(d[i] + d[j]) / 2 for i in range(n) for j in range(i, n)])
    # exact Wilcoxon signed-rank critical value via the null distribution
    from itertools import product
    N = n * (n + 1) // 2
    cnt = np.zeros(N + 1); cnt[0] = 1
    for k in range(1, n + 1):
        new = cnt.copy(); new[k:] += cnt[:-k]; cnt = new
    cdf = np.cumsum(cnt) / cnt.sum()
    c = int(np.searchsorted(cdf, alpha / 2, side="right"))   # number of Walsh averages to drop at each end
    return float(np.median(w)), float(w[c]), float(w[len(w) - 1 - c])
def sign_ci(d, alpha=.05):
    d = np.sort(d); n = len(d)
    k = int(stats.binom.ppf(alpha / 2, n, .5))
    while stats.binom.cdf(k, n, .5) > alpha / 2: k -= 1
    return float(np.median(d)), float(d[k]), float(d[n - 1 - k])
def cp(x, n, a=.05):
    lo = stats.beta.ppf(a/2, x, n-x+1) if x > 0 else 0.0; hi = stats.beta.ppf(1-a/2, x+1, n-x) if x < n else 1.0
    return lo, hi
groups = {}
for name, pat, w in [("LM3 X bf16", "lm3_w*.jsonl", "X"), ("LM7 X fp16", "lm7_w*.jsonl", "X"), ("LM8 X fp16", "lm8_w*.jsonl", "X"),
                     ("LM4 H bf16", "lm4_w*.jsonl", "H"), ("LM7 H fp16", "lm7_w*.jsonl", "H"), ("LM8 H fp16", "lm8_w*.jsonl", "H")]:
    d, b = deltas(pat, w); groups[name] = (d, b)
groups["LM7+LM8 X fp16 pooled"] = (np.concatenate([groups["LM7 X fp16"][0], groups["LM8 X fp16"][0]]), groups["LM7 X fp16"][1] + groups["LM8 X fp16"][1])
groups["LM7+LM8 H fp16 pooled"] = (np.concatenate([groups["LM7 H fp16"][0], groups["LM8 H fp16"][0]]), groups["LM7 H fp16"][1] + groups["LM8 H fp16"][1])
for name, (d, b) in groups.items():
    h, hlo, hhi = hl_ci(d); m, mlo, mhi = sign_ci(d); lo, hi = tci(d); blo, bhi = boot(d)
    plo, phi = cp(b, len(d))
    print(f"{name:24s} n={len(d)} mean {d.mean():+.4f} t95 [{lo:+.3f},{hi:+.3f}] boot95 [{blo:+.3f},{bhi:+.3f}] | HL {h:+.4f} [{hlo:+.4f},{hhi:+.4f}] | "
          f"median {m:+.4f} sign-CI [{mlo:+.4f},{mhi:+.4f}] | COVER D1 {b}/{len(d)} CP95 [{plo:.3f},{phi:.3f}]")
print("\nZero-failure rule power: if the true per-seed blow-up rate is p, P(0 of 20) =",
      {p: round((1-p)**20, 3) for p in (0.02, 0.05, 0.10, 0.15, 0.20)}, "; 0/20 gives a one-sided 95% upper bound of",
      round(1 - 0.05 ** (1/20), 3))
