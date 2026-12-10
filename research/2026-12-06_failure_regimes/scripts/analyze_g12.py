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
    bchk = load("bchkdev")
    if bchk:
        # keyed by step: FedNova-clip appears at two steps in the same world
        bk = {(r["world"], r["arm"], r["seed"], tuple(r["hp"])): r for r in bchk}
        g2k = {(r["world"], r["arm"], r["seed"], tuple(r["hp"])): r for r in load("g2dev")}
        lm9k = {(r["world"], r["arm"], r["seed"], tuple(r["hp"])): r for r in load("lm9")}
        S03, S10 = (0.3, 0.5), (1.0, 0.5)
        print()
        print("Baseline-step checks (bchkdev); rules frozen in WORKLOG 2026-12-07 (night)")
        print("  G2 Xp: d* = F(SAFE2) - min over FedNova-clip steps (SAFE2 and (0.3,0.5) from g2dev, same device)")
        ds = []
        for s in seeds:
            a, b03, b10 = g2k.get(("Xp", SAFE2, s, S10)), g2k.get(("Xp", "FedNova-clip", s, S03)), \
                bk.get(("Xp", "FedNova-clip", s, S10))
            if None in (a, b03, b10):
                continue
            best = min(b03["xent"], b10["xent"])
            ds.append(a["xent"] - best)
            print(f"    seed {s}: FedNova (0.3,0.5) {b03['xent']:.4f}  (1.0,0.5) {b10['xent']:.4f}  "
                  f"SAFE2 {a['xent']:.4f}  d* {a['xent'] - best:+.4f}  | per client (vs best): "
                  + " ".join(f"{n} {v:+.3f}" for n, v in
                             zip(dp, np.subtract(a["pc"], (b03 if b03["xent"] <= b10["xent"] else b10)["pc"]))))
        if ds:
            ds = np.array(ds)
            print(f"    mean d* {ds.mean():+.4f}; d* < 0 on {int((ds < 0).sum())}/{len(ds)}; "
                  f"d* < -0.10 on {int((ds < -0.10).sum())}/{len(ds)}")
        P = "+PP2"
        dpp = [g2k[("Xp", SAFE2 + P, s, S10)]["xent"] - min(g2k[("Xp", "FedNova-clip" + P, s, S03)]["xent"],
                                                             bk[("Xp", "FedNova-clip" + P, s, S10)]["xent"])
               for s in seeds if ("Xp", "FedNova-clip" + P, s, S10) in bk]
        if dpp:
            print("    PP2 deployment d* per seed " + " / ".join(f"{v:+.4f}" for v in dpp) + f"; mean {np.mean(dpp):+.4f}")
        print("  X: FedNova-clip steps on the laptop; drift vs LM9 (0.3,0.5); X d* = F(LM9 SAFE2) - min(laptop steps)")
        diffs, drifts, dxs = [], [], []
        for s in seeds:
            b03, b10 = bk.get(("X", "FedNova-clip", s, S03)), bk.get(("X", "FedNova-clip", s, S10))
            l03, l9s = lm9k.get(("X", "FedNova-clip", s, S03)), lm9k.get(("X", SAFE2, s, S10))
            if None in (b03, b10):
                continue
            diff = b10["xent"] - b03["xent"]
            diffs.append(diff)
            line = f"    seed {s}: laptop (0.3,0.5) {b03['xent']:.4f}  (1.0,0.5) {b10['xent']:.4f}  (1.0)-(0.3) {diff:+.4f}"
            if l03 is not None:
                drifts.append(b03["xent"] - l03["xent"])
                line += f"  | LM9 (0.3,0.5) {l03['xent']:.4f} drift {drifts[-1]:+.4f}"
            if l9s is not None:
                dxs.append(l9s["xent"] - min(b03["xent"], b10["xent"]))
                line += f"  LM9 SAFE2 {l9s['xent']:.4f} X d* {dxs[-1]:+.4f}"
            print(line)
        if diffs:
            diffs = np.array(diffs)
            print(f"    (1.0,0.5) better by > 0.03 on {int((diffs < -0.03).sum())}/{len(diffs)}; "
                  f"(0.3,0.5) wins or ties (diff >= -0.01) on {int((diffs >= -0.01).sum())}/{len(diffs)}; "
                  f"mean diff {diffs.mean():+.4f}")
        pp = [bk[("X", "FedNova-clip" + P, s, S10)]["xent"] - bk[("X", "FedNova-clip" + P, s, S03)]["xent"]
              for s in seeds if ("X", "FedNova-clip" + P, s, S10) in bk]
        if pp:
            print("    PP2 deployment, X: (1.0)-(0.3) per seed " + " / ".join(f"{v:+.4f}" for v in pp))
        if drifts:
            dr = np.abs(drifts)
            print(f"    |drift| <= 0.01 on {int((dr <= 0.01).sum())}/{len(dr)}; max |drift| {dr.max():.4f}")
        if dxs:
            print(f"    X d* mean {np.mean(dxs):+.4f} (device caveat; LM9 preregistered 20-seed mean -0.165)")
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
