"""Phase 1 check: untrained (base) CE per domain and how much each arm moves it, LM9 world X (client k = domain k).
Shows where the X gain lives and whether it tracks how far each domain is from GPT-2's pretraining (base CE).
Usage: py -3 -I scripts/p1_domain_base.py <repo root>"""
import glob, json, os, sys
import numpy as np
root = sys.argv[1] if len(sys.argv) > 1 else "."
rows = [json.loads(l) for f in glob.glob(os.path.join(root, "research/d1/lm9_res/lm9_w*.jsonl"))
        for l in open(f, encoding="utf-8") if l.strip()]
D = ["news", "wiki", "dialog", "legal", "code"]
for w in ["X", "QX"] if any(r["world"] == "QX" for r in rows) else ["X"]:
    sel = lambda a: [r for r in rows if r["world"] == w and r["arm"] == a]
    base = np.median([r["base_pc"] for r in sel("FedNova-clip")], 0)
    print(f"== world {w}: base CE per domain (median over seeds)")
    print("   " + "  ".join(f"{d}:{b:.3f}" for d, b in zip(D, base)))
    for a in ["COVER-rtr2-r0-clip", "FedNova-clip", "FedAvg-n"]:
        g = np.median([np.array(r["base_pc"]) - np.array(r["pc"]) for r in sel(a)], 0)
        print(f"   gain vs base {a:20s} " + "  ".join(f"{d}:{x:+.3f}" for d, x in zip(D, g)))
