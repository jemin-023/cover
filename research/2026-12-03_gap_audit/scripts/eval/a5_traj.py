"""Learning-curve checks from `hist` (eval marks): is T=40 converged? Does the H/S1 cost shrink with T?"""
from common import *
def curve(r):
    return {t + 1: float(np.mean(c)) for t, c in r["hist"]}
A, B = "COVER-clip", "FedNova-clip"
print("Mean F_pi-style loss (uniform mean over clients) at each eval mark, by arm; non-D1 runs only")
for name, pat, w in [("LM3", "lm3_w*.jsonl", "X"), ("LM4", "lm4_w*.jsonl", "H"), ("LM4", "lm4_w*.jsonl", "S1"),
                     ("LM6", "lm6_w*.jsonl", "X"), ("LM6", "lm6_w*.jsonl", "H")]:
    I = index(load(pat))
    seeds = sorted(s for (ww, a, s) in I if ww == w and a == A and (w, B, s) in I)
    ok = [s for s in seeds if not strict_blow(I[(w, A, s)]) and not strict_blow(I[(w, B, s)])]
    ca = [curve(I[(w, A, s)]) for s in ok]; cb = [curve(I[(w, B, s)]) for s in ok]
    marks = sorted(ca[0])
    print(f"=== {name} {w} n={len(ok)} (non-D1 pairs)  marks {marks}")
    print("   COVER  " + " ".join(f"{m}:{np.mean([c[m] for c in ca]):.4f}" for m in marks))
    print("   FedNova" + " ".join(f"{m}:{np.mean([c[m] for c in cb]):.4f}" for m in marks))
    dd = {m: np.array([a[m] - b[m] for a, b in zip(ca, cb)]) for m in marks}
    print("   Delta  " + " ".join(f"{m}:{dd[m].mean():+.4f}({(dd[m]<0).sum()}/{len(ok)})" for m in marks))
    last = marks[-4:]
    for lab, cc in (("COVER", ca), ("FedNova", cb)):
        sl = [np.polyfit(last, [c[m] for m in last], 1)[0] * 10 for c in cc]
        print(f"   {lab:7s} slope over last 4 marks: {np.mean(sl):+.4f} nats per 10 rounds (sd {np.std(sl):.4f})")
# within-LM6: the paired delta at round 40 vs round 120 on the same seeds (lr schedule lr0/(1+t/20) does not depend on T)
print("\nLM6 (T=120): paired Delta at the round-40 mark vs the F_pi window (rounds 105-120), same seeds")
I = index(load("lm6_w*.jsonl"))
for w in ("X", "H"):
    seeds = sorted(s for (ww, a, s) in I if ww == w and a == A)
    d40 = np.array([curve(I[(w, A, s)])[40] - curve(I[(w, B, s)])[40] for s in seeds])
    dF = np.array([F(I[(w, A, s)]) - F(I[(w, B, s)]) for s in seeds])
    print(f"  {w}: Delta@40 {desc(d40)}\n      Delta F(T=120) {desc(dF)}")
