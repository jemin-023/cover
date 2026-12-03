from common import *
from collections import Counter, defaultdict
import glob
for f in sorted(glob.glob(RES + "/*.jsonl")) + sorted(glob.glob(RES + "/*/*.jsonl")):
    rows = []
    for line in open(f):
        line=line.strip()
        if not line: continue
        try: rows.append(json.loads(line))
        except Exception: pass
    c = Counter((r.get("world"), r.get("arm"), tuple(r.get("hp", [])) if r.get("hp") else None) for r in rows if "arm" in r)
    seeds = sorted(set(r.get("seed") for r in rows if "seed" in r and r.get("seed") is not None))
    print(os.path.relpath(f, RES), len(rows), "seeds", (seeds[0], seeds[-1]) if seeds else None, dict(c) if len(c) < 30 else f"{len(c)} keys")
