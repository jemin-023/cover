"""Blow-up (strict D1: any eval mark above untrained mean loss, or non-finite) rate of COVER-clip by machine/precision,
and robustness of the LM7/LM8 X summaries to how blow-ups enter."""
from common import *
CAMPS = [("LM2e X", "lm2e_w*.jsonl", "X"), ("LM3 X", "lm3_w*.jsonl", "X"), ("LM5 X", "lm5_w*.jsonl", "X"),
         ("LM6 X (T=120)", "lm6_w*.jsonl", "X"), ("LM7 X", "lm7_w*.jsonl", "X"), ("LM8 X", "lm8_w*.jsonl", "X"),
         ("LM4 H", "lm4_w*.jsonl", "H"), ("LM6 H", "lm6_w*.jsonl", "H"), ("LM7 H", "lm7_w*.jsonl", "H"), ("LM8 H", "lm8_w*.jsonl", "H"),
         ("LM4 S1", "lm4_w*.jsonl", "S1"), ("LM7 S1", "lm7_w*.jsonl", "S1"),
         ("LM7 Q 130-139", "lm7_w*.jsonl", "Q"), ("LM7 L 130-139", "lm7_w*.jsonl", "L"),
         ("LM7x Q 140-149", "lm7x_w*.jsonl", "Q"), ("LM7x L 140-149", "lm7x_w*.jsonl", "L")]
prec = lambda f: "fp16(T4)" if "_wk" in f else "bf16"
tot = {}
for name, pat, w in CAMPS:
    rows = [r for r in load(pat) if r["world"] == w and r["arm"] == "COVER-clip"]
    byp = {}
    for r in rows:
        byp.setdefault(prec(r["_file"]), []).append(r)
    for p, rr in byp.items():
        bl = sorted(r["seed"] for r in rr if strict_blow(r))
        nf = sorted(r["seed"] for r in rr if r.get("ok") is False or not np.isfinite(r.get("xent", np.inf)))
        mx = [max(np.mean(c) for _, c in r["hist"]) - np.mean(r["base_pc"]) for r in rr if r.get("hist")]
        print(f"{name:16s} {p:9s} n={len(rr):2d} D1 {len(bl):2d} {bl}  nonfinite {len(nf)}  F of D1 seeds {[round(F(r),3) for r in rr if strict_blow(r)]}")
        key = ("X" if w == "X" else "nonX", p)
        a, b = tot.get(key, (0, 0)); tot[key] = (a + len(bl), b + len(rr))
print("\nPooled D1 counts (COVER-clip):", tot)
for wk in ("X", "nonX"):
    a1, n1 = tot.get((wk, "fp16(T4)"), (0, 0)); a2, n2 = tot.get((wk, "bf16"), (0, 0))
    if n1 and n2:
        print(f"  {wk}: fp16 {a1}/{n1} = {a1/n1:.2f}, bf16 {a2}/{n2} = {a2/n2:.2f}; Fisher two-sided p = {stats.fisher_exact([[a1, n1-a1], [a2, n2-a2]])[1]:.3f}")

print("\nHow blow-ups move the X summaries (COVER-clip - FedNova-clip, F_pi):")
for name, pat in [("LM7 X", "lm7_w*.jsonl"), ("LM8 X", "lm8_w*.jsonl")]:
    I = index(load(pat))
    seeds = sorted(s for (w, a, s) in I if w == "X" and a == "COVER-clip" and (w, "FedNova-clip", s) in I)
    d = np.array([F(I[("X", "COVER-clip", s)]) - F(I[("X", "FedNova-clip", s)]) for s in seeds])
    lo, hi = tci(d); blo, bhi = boot(d)
    print(f"  {name}: mean {d.mean():+.4f} t95 [{lo:+.4f},{hi:+.4f}] boot95 [{blo:+.4f},{bhi:+.4f}] median {np.median(d):+.4f} "
          f"HL {hl(d):+.4f} 20%-trimmed {stats.trim_mean(d, .2):+.4f} wins {(d<0).sum()}/{len(d)} Wilcoxon p {wil(d):.2e} sign-test p {stats.binomtest(int((d<0).sum()), len(d), .5, alternative='greater').pvalue:.2e}")
    print(f"     largest deltas: {sorted(np.round(d, 3))[-6:]}  skew {stats.skew(d):.2f} kurtosis {stats.kurtosis(d):.2f}")
    # how well does a t-CI cover with this tail? quick bootstrap-of-t coverage note
