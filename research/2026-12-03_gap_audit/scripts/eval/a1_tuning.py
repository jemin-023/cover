from common import *
from collections import defaultdict
for tag in ["lm1t", "lm2t"]:
    rows = load(tag + "_w*.jsonl")
    d = defaultdict(list)
    for r in rows:
        d[(r["world"], r["arm"], tuple(r["hp"]))].append((r["seed"], r.get("xent"), r.get("ok", True), r["_file"]))
    print("=====", tag, len(rows), "rows")
    for k in sorted(d):
        v = d[k]
        xs = [x for _, x, ok, _ in v]
        print(k, "n=%d" % len(v), "seeds", sorted(s for s, *_ in v), "mean %.4f" % np.mean(xs), [round(x, 4) for x in xs], set(f for *_, f in v))
