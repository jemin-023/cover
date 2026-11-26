"""analyze_dcpilot.py - read the GPT-2 COVER+DC dev pilot (tag dcp; tuning seeds 100-102; NOT confirmatory).

Per world (each world ran on ONE machine/path/precision, so comparisons are within a world only):
  table of (arm, deploy, server step): n, mean F_pi (xent), worst-client, weak clients (3,4), failed runs (non-finite),
  paired mean difference vs COVER-clip plain at the same server step and vs COVER-clip plain at its best step, with the
  per-seed sign count; PP2 vs plain of the same run; final DC diagnostics (correction rms / raw first-step gradient,
  lambda, tau2/s2, max DQ weight ratio).
  Then the best server step per (arm, deploy) by mean xent over the seeds (the pick rule of fedlora.pick).
usage: .venv-lm/bin/python code/lm/analyze_dcpilot.py [--tag dcp] [--out code/results/lm/dcpilot_analysis.txt]
"""
import os
import sys
import json
import glob
import argparse
from collections import defaultdict
import numpy as np

RES = os.path.abspath(os.path.join(os.path.dirname(os.path.abspath(__file__)), "..", "results", "lm"))
REF = "COVER-clip"


def load(tag):
    rows = []
    for f in sorted(glob.glob(os.path.join(RES, f"{tag}_w*.jsonl"))):
        for line in open(f):
            r = json.loads(line)
            r["_file"] = os.path.basename(f)
            rows.append(r)
    return rows


def fmt_hp(hp):
    return f"({hp[0]:g},{hp[1]:g})"


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--tag", default="dcp")
    ap.add_argument("--out", default=os.path.join(RES, "dcpilot_analysis.txt"))
    args = ap.parse_args()
    rows = load(args.tag)
    lines = []
    P = lines.append
    if not rows:
        print(f"no rows for tag {args.tag} in {RES}")
        return
    # latest row wins for duplicate keys (retries)
    get = {}
    for r in rows:
        get[(r["world"], r["arm"], r["seed"], tuple(r["hp"]))] = r
    worlds = sorted({k[0] for k in get})
    P(f"GPT-2 COVER+DC dev pilot, tag {args.tag}: {len(get)} rows (plain + PP2) from "
      f"{sorted({r['_file'] for r in rows})}. DEV ONLY (tuning seeds), not confirmatory.")
    for w in worlds:
        R = {k: v for k, v in get.items() if k[0] == w}
        eng = sorted({str(v.get("engine", "?")) + ("/R" + str(v.get("batch_R")) if v.get("batch_R") else "")
                      for v in R.values()})
        seeds = sorted({k[2] for k in R})
        P("")
        P("=" * 118)
        P(f"WORLD {w}   seeds {seeds}   path {eng}")
        P(f"{'arm':30s} {'deploy':6s} {'hp':10s} {'n':>2s} {'fail':>4s} {'F_pi':>7s} {'worst':>7s} {'weak':>7s} "
          f"{'d_vs_COVERclip(same hp)':>24s} {'d_vs_best_COVERclip':>21s} {'PP2-plain':>10s}  diag(final)")
        ref_hps = sorted({k[3] for k in R if k[1] == REF})
        ref_mean = {hp: np.mean([R[(w, REF, s, hp)]["xent"] for s in seeds if (w, REF, s, hp) in R]) for hp in ref_hps}
        best_ref = min(ref_mean, key=ref_mean.get) if ref_mean else None
        configs = sorted({(k[1], k[3]) for k in R})
        best = {}
        for arm, hp in configs:
            base = arm.removesuffix("+PP2")
            dep = "PP2" if arm.endswith("+PP2") else "plain"
            rs = [R[(w, arm, s, hp)] for s in seeds if (w, arm, s, hp) in R]
            ok = [r for r in rs if r.get("ok", True) and np.isfinite(r["xent"])]
            nfail = len(rs) - len(ok)
            m = lambda key: np.mean([r[key] for r in ok]) if ok else np.nan          # noqa: E731

            def dvs(hp_ref):
                d = [R[(w, arm, s, hp)]["xent"] - R[(w, REF, s, hp_ref)]["xent"] for s in seeds
                     if (w, arm, s, hp) in R and (w, REF, s, hp_ref) in R
                     and np.isfinite(R[(w, arm, s, hp)]["xent"]) and np.isfinite(R[(w, REF, s, hp_ref)]["xent"])]
                return f"{np.mean(d):+.4f} ({sum(x < 0 for x in d)}/{len(d)})" if d else "-"
            d_same = dvs(hp) if hp in ref_hps else "-"
            d_best = dvs(best_ref) if best_ref else "-"
            pp = "-"
            if dep == "plain":
                dd = [R[(w, arm + "+PP2", s, hp)]["xent"] - R[(w, arm, s, hp)]["xent"] for s in seeds
                      if (w, arm + "+PP2", s, hp) in R and (w, arm, s, hp) in R
                      and np.isfinite(R[(w, arm + "+PP2", s, hp)]["xent"]) and np.isfinite(R[(w, arm, s, hp)]["xent"])]
                pp = f"{np.mean(dd):+.4f}" if dd else "-"
            diag = ""
            dcs = [r.get("dc") or {} for r in ok]
            if dcs and dcs[0].get("corr_rel"):
                fin = lambda key: np.mean([d[key][-1] for d in dcs if d.get(key)])        # noqa: E731
                diag = f"corr {fin('corr_rel'):.3f} lam {fin('lam'):.3f} tau2/s2 {fin('tau2_s2'):.2f}"
                if dcs[0].get("wmax"):
                    diag += f" wmax {fin('wmax'):.3f}"
            P(f"{arm:30s} {dep:6s} {fmt_hp(hp):10s} {len(rs):2d} {nfail:4d} {m('xent'):7.4f} {m('worst'):7.4f} "
              f"{m('weak'):7.4f} {d_same:>24s} {d_best:>21s} {pp:>10s}  {diag}")
            if len(ok) == len(seeds):
                sc = float(np.mean([r["xent"] for r in ok]))
                if (base, dep) not in best or sc < best[(base, dep)][1]:
                    best[(base, dep)] = (hp, sc)
            elif (base, dep) not in best:
                best[(base, dep)] = (None, np.inf)
        P(f"-- best server step per (arm, deploy) by mean F_pi over {len(seeds)} seeds "
          f"(diff vs COVER-clip plain at its best {fmt_hp(best_ref) if best_ref else '-'}):")
        refbest = ref_mean.get(best_ref, np.nan) if best_ref else np.nan
        for (base, dep), (hp, sc) in sorted(best.items(), key=lambda x: x[1][1]):
            P(f"   {base:30s} {dep:6s} {fmt_hp(hp) if hp else 'none complete':12s} F_pi {sc:7.4f}  d {sc - refbest:+.4f}")
    txt = "\n".join(lines)
    print(txt)
    with open(args.out, "w") as f:
        f.write(txt + "\n")
    print(f"\nwritten {args.out}", file=sys.stderr)


if __name__ == "__main__":
    main()
