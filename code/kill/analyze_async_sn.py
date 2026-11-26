"""analyze_async_sn.py - applies the rules of code/results/async/prereg_async_sn.md to an eval file of async_smallnet.py.
usage: python analyze_async_sn.py EVAL.jsonl [Q] [AP]   Q = the frozen DC memory (default 0.4), AP = the frozen async
arm prefix (default "A" = buffer M = 3; "A5" = M = 5)
Prints per world: mean metric (uniform test xent at wall time 185-200), paired diffs, t_hit; then P1/P2/P3 verdicts."""
import sys
import json
import numpy as np

B = 200.0
EV = np.arange(5, 201, 5).astype(float)


def t_hit(curve, target):
    c = np.asarray(curve, float)
    for i in range(len(c)):
        if c[i] <= target:
            if i == 0:
                return EV[0]
            x0, x1, y0, y1 = EV[i - 1], EV[i], c[i - 1], c[i]
            return float(x0 + (x1 - x0) * (y0 - target) / (y0 - y1)) if y0 != y1 else float(x1)
    return float("inf")


def main(path, q="0.4", ap="A"):
    R = [json.loads(x) for x in open(path)]
    get = {(r["world"], r["arm"], r["seed"]): r for r in R}
    worlds = [w for w in ("X", "H", "S1", "L") if any(r["world"] == w for r in R)]
    arms = [a for a in ["S-COVER", "A-COVER", "A5-COVER", "S-DC0.4", "A-DC0.4", "A5-DC0.4", "S-DC0", "A-DC0", "A5-DC0"]
            if any(r["arm"] == a for r in R)]
    seeds = sorted({r["seed"] for r in R})
    out = [f"async arm prefix {ap}; file {path}; seeds {seeds[0]}-{seeds[-1]} (n={len(seeds)}); frozen DC memory q = {q}; budget B = {B:.0f}"]
    res = {}
    INF = 99.0                                     # a diverged run counts as xent 99 (always loses its pair)
    val = lambda w, a, s: (get[(w, a, s)]["metric"] if get.get((w, a, s)) and get[(w, a, s)]["metric"] is not None
                           else INF)
    for w in worlds:
        ref = np.array([val(w, "S-COVER", s) for s in seeds])
        curves = {}
        for a in arms:
            cs = [get[(w, a, s)]["curve"] for s in seeds if get.get((w, a, s)) and get[(w, a, s)].get("curve")]
            if cs:
                curves[a] = np.mean(np.where(np.isfinite(np.array(cs, float)), np.array(cs, float), INF), 0)
        target = float(np.mean(ref))
        out.append(f"\n== world {w}: target for t_hit = mean S-COVER metric {target:.4f}")
        out.append(f"{'arm':9s} {'mean':>7s} {'d vs S-COVER':>13s} {'wins':>6s} {'ratio':>6s} {'t_hit':>6s} {'div':>4s}")
        for a in arms:
            v = np.array([val(w, a, s) for s in seeds])
            d = v - ref
            th = t_hit(curves[a], target) if a in curves else float("nan")
            res[(w, a)] = dict(v=v, th=th)
            out.append(f"{a:9s} {v.mean():7.4f} {d.mean():+13.4f} {int((d < 0).sum()):3d}/{len(d):<2d} "
                       f"{v.mean() / ref.mean():6.3f} {th:6.1f} {int((v >= INF).sum()):4d}")
    n = len(seeds)
    need = int(np.ceil(0.75 * n))
    A, Sd = f"{ap}-DC{q}", f"S-DC{q}"
    out.append(f"\n== preregistered rules (n = {n} seeds; P1 needs >= {need}/{n} paired wins AND mean diff < 0)")
    ok = {}
    for w in ("X", "H"):
        if (w, A) in res:
            d = res[(w, A)]["v"] - res[(w, Sd)]["v"]
            ok[f"P1-{w}"] = bool((d < 0).sum() >= need and d.mean() < 0)
            out.append(f"P1 {w}: {A} - {Sd} mean {d.mean():+.4f}, wins {(d < 0).sum()}/{n} -> "
                       f"{'PASS' if ok[f'P1-{w}'] else 'FAIL'}")
    for w in ("S1", "L"):
        if (w, A) in res:
            d = res[(w, A)]["v"] - res[(w, "S-COVER")]["v"]
            ok[f"P2-{w}"] = bool(d.mean() <= 0.01)
            out.append(f"P2 {w}: {A} - S-COVER mean {d.mean():+.4f} (margin +0.010; ratio "
                       f"{res[(w, A)]['v'].mean() / res[(w, 'S-COVER')]['v'].mean():.4f}) -> "
                       f"{'PASS' if ok[f'P2-{w}'] else 'FAIL'}")
    if ("X", A) in res:
        th = res[("X", A)]["th"]
        ok["P3-X"] = bool(th <= 0.8 * B)
        out.append(f"P3 X: t_hit({A}) = {th:.1f} vs 0.8 B = {0.8 * B:.0f} -> {'PASS' if ok['P3-X'] else 'FAIL'}")
    out.append(f"\nOVERALL: {'PASS' if ok and all(ok.values()) else 'FAIL'} ({sum(ok.values())}/{len(ok)} rules)")
    print("\n".join(out))


if __name__ == "__main__":
    main(sys.argv[1], sys.argv[2] if len(sys.argv) > 2 else "0.4", sys.argv[3] if len(sys.argv) > 3 else "A")
