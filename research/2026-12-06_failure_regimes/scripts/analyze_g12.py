"""analyze_g12.py - G1 (weak-only share sweep, worlds Xf25 / Xf50) and G2 (permuted world Xp) dev probes, GPT-2.

Reads code/results/lm/g1dev_*.jsonl and g2dev_*.jsonl (code/lm/fedlora_regimes.py) and, for reference only, LM9's X
rows on the same seeds (other devices: never paired with the new rows). d = F(SAFE2) - F(baseline), F = F_pi = mean
test CE over the 5 clients (plain deployment, and PP2 as a secondary line). Reading rules: prereg_drafts/G1, G2.
  py -3 -I research/2026-12-06_failure_regimes/scripts/analyze_g12.py <repo root>
"""
import glob
import json
import os
import sys

import numpy as np

ROOT = sys.argv[1] if len(sys.argv) > 1 else "."
RES = os.path.join(ROOT, "code", "results", "lm")
SAFE2 = "COVER-rtr2-r0-clip"
DOM = ["news", "wiki", "dialog", "legal", "code"]


def load(tag):
    rows = []
    for f in sorted(glob.glob(os.path.join(RES, f"{tag}_w*.jsonl"))):
        rows += [json.loads(line) for line in open(f)]
    return rows


def table(rows):
    t = {}
    for r in rows:
        t[(r["world"], r["arm"], r["seed"])] = r
    return t


def pairs(t, world, base, seeds, suffix=""):
    out = []
    for s in seeds:
        a, b = t.get((world, SAFE2 + suffix, s)), t.get((world, base + suffix, s))
        if a is None or b is None:
            continue
        if not (a.get("ok", True) and b.get("ok", True)):
            out.append((s, float("nan"), None, None))
            continue
        out.append((s, a["xent"] - b["xent"], np.subtract(a["pc"], b["pc"]), (a, b)))
    return out


def show(title, pr, doms):
    print(title)
    if not pr:
        print("  (no complete pairs yet)")
        return
    for s, d, dpc, ab in pr:
        if dpc is None:
            print(f"  seed {s}: a run failed (non-finite)")
            continue
        per = " ".join(f"{n} {v:+.3f}" for n, v in zip(doms, dpc))
        print(f"  seed {s}: d {d:+.4f}  | per client: {per}")
    ds = np.array([p[1] for p in pr])
    ok = ds[np.isfinite(ds)]
    if len(ok):
        print(f"  mean d {ok.mean():+.4f}; d < -0.05 on {int((ok < -0.05).sum())}/{len(ok)}; "
              f"d < 0 on {int((ok < 0).sum())}/{len(ok)}; d >= 0 on {int((ok >= 0).sum())}/{len(ok)}")


def main():
    seeds = [170, 171, 172]
    g1, g2 = table(load("g1dev")), table(load("g2dev"))
    lm9 = table(load("lm9"))
    print("G1 / G2 dev probes (GPT-2, T = 40, laptop RTX 4050 bf16; dev seeds X 170-172, already used by LM9)\n")
    show("Reference, NOT paired with the new rows (LM9, other device): X, SAFE2 - FedNova-clip",
         pairs(lm9, "X", "FedNova-clip", seeds), DOM)
    for w, share in (("Xf25", 0.75), ("Xf50", 0.5)):
        print()
        show(f"G1 {w} (weak-only share {share}), SAFE2 - FedNova-clip, plain", pairs(g1, w, "FedNova-clip", seeds), DOM)
        show(f"G1 {w}, PP2 deployment (secondary)", pairs(g1, w, "FedNova-clip", seeds, "+PP2"), DOM)
    dp = ["dialog", "legal", "code", "news", "wiki"]
    for base in ("FedNova-clip", "FedAvg-n"):
        print()
        show(f"G2 Xp (weak devices hold news, wiki), SAFE2 - {base}, plain", pairs(g2, "Xp", base, seeds), dp)
    g1b = table(load("g1bdev"))
    if g1b:
        print()
        print("G1 follow-up (g1bdev): FedNova-clip at its H step (1.0, 0.5); rules frozen in WORKLOG 2026-12-07")
        for w, share in (("Xf25", 0.75), ("Xf50", 0.5)):
            print(f"  {w} (share {share}): d* = F(SAFE2) - min over FedNova-clip steps (0.3,0.5) / (1.0,0.5)")
            ds = []
            for s in seeds:
                a, b03, b10 = g1.get((w, SAFE2, s)), g1.get((w, "FedNova-clip", s)), g1b.get((w, "FedNova-clip", s))
                if None in (a, b03, b10):
                    continue
                best = min(b03["xent"], b10["xent"])
                ds.append(a["xent"] - best)
                print(f"    seed {s}: FedNova (0.3,0.5) {b03['xent']:.4f}  (1.0,0.5) {b10['xent']:.4f}  "
                      f"SAFE2 {a['xent']:.4f}  d* {a['xent'] - best:+.4f}")
            if ds:
                ds = np.array(ds)
                print(f"    mean d* {ds.mean():+.4f}; d* < 0 on {int((ds < 0).sum())}/{len(ds)}; "
                      f"d* < -0.05 on {int((ds < -0.05).sum())}/{len(ds)}")
        show("  Xf75 (pure world, share 0.25): SAFE2 - FedNova-clip (1.0, 0.5), plain",
             pairs(g1b, "Xf75", "FedNova-clip", seeds), DOM)
        show("  Xf75, PP2 deployment (secondary)", pairs(g1b, "Xf75", "FedNova-clip", seeds, "+PP2"), DOM)
    print()
    print("Base CE (untrained) and gains, plain, by client:")
    for (w, a, s), r in sorted({**g1, **g2}.items()) + sorted((((w, a + "/g1b", s), r) for (w, a, s), r in g1b.items())):
        if "+PP2" in a or not r.get("ok", True):
            continue
        g = np.subtract(r["pc"], r["base_pc"])
        print(f"  {w:5s} {a:20s} {s}: F {r['xent']:.4f}  base {np.round(r['base_pc'], 3).tolist()}  "
              f"gain {np.round(g, 3).tolist()}  n {r.get('n_train')}  {r.get('secs', 0):.0f}s")


if __name__ == "__main__":
    main()
