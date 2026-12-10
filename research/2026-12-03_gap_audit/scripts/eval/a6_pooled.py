"""Pooled views across fresh-seed campaigns (same arms and server steps), and the unreported LM7 Q/L extension."""
from common import *
A, B = "COVER-clip", "FedNova-clip"
def deltas(pat, w, seeds=None, key="xent"):
    I = index(load(pat))
    ss = sorted(s for (ww, a, s) in I if ww == w and a == A and (w, B, s) in I and (seeds is None or s in seeds))
    return ss, np.array([F(I[(w, A, s)], key) - F(I[(w, B, s)], key) for s in ss]), [strict_blow(I[(w, A, s)]) for s in ss]
print("X, COVER-clip(1.0,0.5) - FedNova-clip(0.3,0.5), every fresh confirmatory seed at T=40 (LM3 bf16 d1, LM7/LM8 fp16 T4):")
allD, allB = [], []
for name, pat in [("LM3", "lm3_w*.jsonl"), ("LM7", "lm7_w*.jsonl"), ("LM8", "lm8_w*.jsonl")]:
    ss, d, b = deltas(pat, "X"); allD += list(d); allB += b
    print(f"  {name}: {desc(d)}  D1 {sum(b)}")
d = np.array(allD)
print(f"  pooled 60: {desc(d)}  D1 {sum(allB)}/60  20%-trimmed mean {stats.trim_mean(d,.2):+.4f}")
print(f"  pooled, n-weighted metric: {desc(np.concatenate([deltas(p,'X',key='mixt')[1] for p in ['lm3_w*.jsonl','lm7_w*.jsonl','lm8_w*.jsonl']]))}")
print(f"  P(seed is a COVER loss) = {(d>=0).mean():.3f}; P(loss by > 0.05 nats) = {(d>0.05).mean():.3f}")
print("\nWorld L (departure), COVER-clip - FedNova-clip, both (1.0,0.5), laptop bf16:")
s1, d1, b1 = deltas("lm7_w*.jsonl", "L", range(130, 140)); s2, d2, b2 = deltas("lm7x_w*.jsonl", "L")
print(f"  reported LM7 130-139:  {desc(d1)}")
print(f"  unreported 140-149:    {desc(d2)}")
print(f"  pooled 130-149:        {desc(np.concatenate([d1, d2]))}  D1 COVER {sum(b1)+sum(b2)}/20")
print("\nWorld Q (data-rich), COVER-clip - FedNova-clip:")
s1, d1, b1 = deltas("lm7_w*.jsonl", "Q", range(130, 140)); s2, d2, b2 = deltas("lm7x_w*.jsonl", "Q")
print(f"  reported LM7 130-139:  {desc(d1)}")
print(f"  unreported 140-149:    {desc(d2)}")
print(f"  pooled 130-149:        {desc(np.concatenate([d1, d2]))}  D1 COVER {sum(b1)+sum(b2)}/20")
# PP2 secondary S-Q on the extension seeds
I = index(load("lm7x_w*.jsonl"))
for w in ("Q", "L"):
    ss = sorted(s for (ww, a, s) in I if ww == w and a == "COVER-clip+PP2")
    d = np.array([F(I[(w, "COVER-clip+PP2", s)]) - F(I[(w, "COVER-clip", s)]) for s in ss])
    print(f"  {w} unreported 140-149, PP2 - plain (S-{w} rule): {desc(d)}")
