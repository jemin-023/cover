"""E18: local SGD + server heavy-ball momentum (FedAvgM-style), the magnitude-preserving alternative to
server Adam that E17 left untested.

buf = beta*buf + delta, step eta_s*buf. (eta_s, beta) tuned per arm on held-out seeds 100-102 by mean uniform
xent, over a grid that includes (1, 0) = no momentum (identical to sgd/sgd), so tuning also decides whether
momentum is used at all. Evaluated on seeds 0-9 and paired against E17's per-seed results
(results/server_adam_e17.json; runs are deterministic, so the pairing is exact).
"""
import os
os.environ.setdefault("OMP_NUM_THREADS", "1")
os.environ.setdefault("OPENBLAS_NUM_THREADS", "1")
import argparse
import json
import re
from multiprocessing import Pool
import numpy as np
from server_adam import job, TUNE_SEEDS

GRID = [(1.0, 0.0)] + [(lr, mom) for mom in (0.5, 0.9) for lr in (0.1, 0.3, 1.0)]
ARMS = [("FedAvgM (FedAvg-n)", "FedAvg-n",   "data"),
        ("A5 cap+stepnorm",    "FedNova-pi", "cap"),
        ("FedNova-unif",       "FedNova-pi", "unif"),
        ("CHORUS pi=unif",     "CHORUS",     "unif"),
        ("CHORUS pi=cap",      "CHORUS",     "cap")]
KEYS = ("mean", "worst", "mixt", "xent", "jitter")


def adam_tuning_scores(path):
    """Best held-out xent per (world, label) from E17's server-Adam tuning printout."""
    out = {}
    for line in open(path):
        m = re.match(r"\s+(\S+)\s+(.+?)\s{2,}(lr .*?)\s+->", line)
        if m:
            out[(m.group(1), m.group(2).strip())] = min(float(v) for v in re.findall(r"lr [\d.]+: ([\d.]+)", m.group(3)))
    return out


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--worlds", default="S2,REV")
    ap.add_argument("--seeds", type=int, default=10)
    ap.add_argument("--T", type=int, default=200)
    ap.add_argument("--e17", default="results/server_adam_e17")
    ap.add_argument("--out", default="results/server_mom_e18.json")
    a = ap.parse_args()
    worlds = a.worlds.split(",")
    with Pool(os.cpu_count()) as pool:
        tune = [(w, m, p, "sgd/mom", sd, hp, a.T) for w in worlds for (_, m, p) in ARMS
                for hp in GRID for sd in TUNE_SEEDS]
        tres = {}
        for args, r in pool.imap_unordered(job, tune):
            tres.setdefault((args[0], args[1], args[2], args[5]), []).append(np.inf if r is None else r["xent"])
        best, best_score = {}, {}
        print("server-momentum tuning (mean uniform xent on held-out seeds 100-102; (eta_s, beta)):")
        for w in worlds:
            for (lab, m, p) in ARMS:
                sc = {hp: np.mean(tres[(w, m, p, hp)]) for hp in GRID}
                best[(w, lab)] = min(sc, key=sc.get)
                best_score[(w, lab)] = sc[best[(w, lab)]]
                print(f"  {w:4s} {lab:20s} " + "  ".join(f"{hp}: {v:.4f}" for hp, v in sc.items())
                      + f"  -> {best[(w, lab)]}")
        ev = [(w, m, p, "sgd/mom", sd, best[(w, lab)], a.T) for w in worlds for (lab, m, p) in ARMS
              for sd in range(a.seeds)]
        res = {}
        for args, r in pool.imap_unordered(job, ev):
            res[(args[0], args[1], args[2], args[3], args[4])] = r
    with open(a.out, "w") as f:
        json.dump({"best": {"|".join(k): list(v) for k, v in best.items()},
                   "runs": [dict(world=k[0], method=k[1], pi=k[2], setup=k[3], seed=k[4],
                                 **({} if r is None else {q: (r[q].tolist() if q == "pc" else float(r[q]))
                                                          for q in r})) for k, r in res.items()]}, f)
    for run in json.load(open(a.e17 + ".json"))["runs"]:
        if "xent" in run:
            res[(run["world"], run["method"], run["pi"], run["setup"], run["seed"])] = run
    adam_sc = adam_tuning_scores(a.e17 + ".txt")
    lookup = {lab: (m, p) for (lab, m, p) in ARMS}
    lookup["FedAdam (FedAvg-n)"] = lookup["FedAvgM (FedAvg-n)"]

    def arm(lab, s):
        m, p = lookup[lab]
        return (m, p, s)

    for w in worlds:
        print(f"\n=== world {w}: {a.seeds} seeds, T={a.T} ===")
        print(f"{'arm':20s} {'setup':9s} {'mean':>6s} {'worst':>6s} {'mixt':>6s} {'xent_u':>7s} {'jitter':>7s}  tuned")
        rows = [(lab, s) for lab in ("FedAvgM (FedAvg-n)", "A5 cap+stepnorm", "FedNova-unif", "CHORUS pi=unif",
                                     "CHORUS pi=cap") for s in ("sgd/sgd", "sgd/adam", "sgd/mom")]
        for lab, s in rows:
            name = "FedAdam (FedAvg-n)" if (lab.startswith("FedAvgM") and s == "sgd/adam") else \
                   ("FedAvg-n" if lab.startswith("FedAvgM") and s == "sgd/sgd" else lab)
            m, p, _ = arm(lab, s)
            R = [res.get((w, m, p, s, sd)) for sd in range(a.seeds)]
            R = [r for r in R if r is not None]
            if not R:
                continue
            v = {k: np.mean([r[k] for r in R]) for k in KEYS}
            tuned = str(best[(w, lab)]) if s == "sgd/mom" else ""
            print(f"{name:20s} {s:9s} {v['mean']:6.3f} {v['worst']:6.3f} {v['mixt']:6.3f} {v['xent']:7.4f} "
                  f"{v['jitter']:7.4f}  {tuned}" + (f"  ({a.seeds - len(R)} diverged)" if len(R) < a.seeds else ""))
        # the baseline's best server optimizer, chosen on held-out seeds (never on the evaluation seeds)
        sel = {}
        for lab in ("FedNova-unif", "A5 cap+stepnorm"):
            sa, sm_ = adam_sc.get((w, lab), np.inf), best_score[(w, lab)]
            sel[lab] = "sgd/adam" if sa < sm_ else "sgd/mom"
            print(f"  held-out selection for {lab}: server Adam {sa:.4f} vs momentum {sm_:.4f} -> {sel[lab]}")
        pairs = [(("CHORUS pi=unif", "sgd/mom"), ("CHORUS pi=unif", "sgd/sgd")),
                 (("CHORUS pi=unif", "sgd/mom"), ("FedNova-unif", "sgd/mom")),
                 (("CHORUS pi=cap", "sgd/mom"), ("A5 cap+stepnorm", "sgd/mom")),
                 (("FedNova-unif", "sgd/mom"), ("FedNova-unif", "sgd/adam")),
                 (("CHORUS pi=unif", "sgd/mom"), ("FedNova-unif", sel["FedNova-unif"])),
                 (("CHORUS pi=cap", "sgd/mom"), ("A5 cap+stepnorm", sel["A5 cap+stepnorm"]))]
        print("paired differences (first − second; mean ± sd; seeds where the first is better):")
        for (x, sx), (y, sy) in pairs:
            kx, ky = arm(x, sx), arm(y, sy)
            line = f"  {x} [{sx}] − {y} [{sy}]:"
            for k, sign in (("worst", 1), ("mixt", 1), ("xent", -1), ("jitter", -1)):
                d = [res[(w,) + kx + (sd,)][k] - res[(w,) + ky + (sd,)][k] for sd in range(a.seeds)
                     if res.get((w,) + kx + (sd,)) is not None and res.get((w,) + ky + (sd,)) is not None]
                line += f"  {k} {np.mean(d):+.4f}±{np.std(d):.4f} ({sum(sign * di > 0 for di in d)}/{len(d)})"
            print(line)


if __name__ == "__main__":
    main()
