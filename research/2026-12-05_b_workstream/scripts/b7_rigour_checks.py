"""D13 checks: (1) re-compute the binomial numbers quoted in research_notes/.../d13_rigour.md with scipy;
(2) does any (campaign, world, seed) pair arms that ran on different devices/precisions? (node prefix of the file).
Run: py -3 -I b7_rigour_checks.py <repo root>"""
import json, glob, os, re, sys, collections
import numpy as np
from scipy.stats import beta, binom, binomtest
root = sys.argv[1]
n = 20
print("(1) binomial checks, n = 20")
print("  0/20 Clopper-Pearson upper: one-sided 95%% %.4f, two-sided 95%% %.4f; rule of three %.3f" % (beta.ppf(.95, 1, n), beta.ppf(.975, 1, n), 3 / n))
z = 1.959964; p = 0; w_hi = (p + z * z / (2 * n) + z * np.sqrt(p * (1 - p) / n + z * z / (4 * n * n))) / (1 + z * z / n)
print("  0/20 Wilson upper (two-sided 95%%) %.4f" % w_hi)
print("  order-statistic CI [x(6), x(15)] coverage: %.4f" % (binom.cdf(14, n, .5) - binom.cdf(5, n, .5)))
for k in (19, 18, 11):
    print(f"  {k}/20 wins: CP one-sided 95% lower {beta.ppf(.05, k, n - k + 1):.4f}, two-sided 95% CI [{beta.ppf(.025, k, n - k + 1):.4f}, {beta.ppf(.975, k + 1, n - k):.4f}]")
for k in (17, 18):
    print(f"  sign test {k}/20 one-sided p = {binomtest(k, n, .5, alternative='greater').pvalue:.5f} vs Bonferroni .05/41 = {.05 / 41:.5f}")
print("  FWER of 41 independent tests at .05: %.3f" % (1 - .95 ** 41))
print("\n(2) cross-device pairing: (tag, world, seed) whose arms come from files with different node prefixes")
own = collections.defaultdict(set)
for f in glob.glob(os.path.join(root, "code/results/lm/*.jsonl")) + glob.glob(os.path.join(root, "research/d1/lm9_res/*.jsonl")):
    m = re.match(r"(.+?)_w([A-Za-z]?)\w*\.jsonl$", os.path.basename(f))
    if not m:
        continue
    tag, node = m.group(1), m.group(2)
    if "research" in f and tag == "lm9":
        tag = "lm9(full)"
    for l in open(f):
        try: r = json.loads(l)
        except Exception: continue
        if "arm" in r and "world" in r and "seed" in r:
            own[(tag, r["world"], r["seed"])].add((node, r["arm"].removesuffix("+PP2")))
mixed = {k: v for k, v in own.items() if len({n_ for n_, _ in v}) > 1}
byarm = collections.Counter()
for k, v in mixed.items():
    nodes = collections.defaultdict(set)
    for n_, a in v: nodes[a].add(n_)
    split = any(len(s) > 1 for s in nodes.values())
    byarm[(k[0], k[1], "same arm on 2 devices" if split else "arms on different devices")] += 1
for k, c in sorted(byarm.items()):
    print(f"  {k}: {c} seeds")
if not mixed:
    print("  none")
