"""THROWAWAY VALIDATION IMPLEMENTATION (not committed)."""
import argparse, json, os, sys
import numpy as np


def main(argv=None):
    ap = argparse.ArgumentParser(prog="python -m cover_fl.compare")
    ap.add_argument("--engine", choices=["inprocess", "flower"], default="flower")
    ap.add_argument("--world", default="X"); ap.add_argument("--arms", nargs="+", default=["FedAvg-n", "COVER-clip"])
    ap.add_argument("--seeds", nargs="+", type=int, default=[100]); ap.add_argument("--T", type=int, default=40)
    ap.add_argument("--eval-every", type=int, default=5); ap.add_argument("--profile", default="full")
    ap.add_argument("--device", default="cpu"); ap.add_argument("--out", required=True)
    a = ap.parse_args(argv)
    from . import core
    from .run import run_one
    rows, curves = [], {}
    for arm in a.arms:
        for s in a.seeds:
            cfg = core.RunConfig(world=a.world, arm=arm, seed=s, T=a.T, eval_every=a.eval_every, profile=a.profile,
                                 device=a.device)
            evs = run_one(cfg, a.engine, os.path.join(a.out, "runs", f"{a.world}_{arm}_s{s}.jsonl"))
            sm = evs[-1]["summary"]
            rows.append(dict(arm=arm, seed=s, **{k: sm[k] for k in ("xent", "worst", "weak", "mixt")}))
            curves.setdefault(arm, []).append([(e["round"], e["eval"]["xent"]) for e in evs[1:-1] if e["eval"]])
    base = a.arms[0]
    by = {(r["arm"], r["seed"]): r for r in rows}
    paired = {}
    for arm in a.arms[1:]:
        d = [by[(arm, s)]["xent"] - by[(base, s)]["xent"] for s in a.seeds]
        paired[arm] = dict(mean_delta_xent=float(np.mean(d)), n=len(d), wins=int(sum(x < 0 for x in d)))
    json.dump(dict(world=a.world, baseline=base, rows=rows, paired=paired), open(os.path.join(a.out, "summary.json"), "w"), indent=1)
    import matplotlib; matplotlib.use("Agg"); import matplotlib.pyplot as plt
    fig, ax = plt.subplots(figsize=(6, 4))
    for arm, cs in curves.items():
        r = [p[0] for p in cs[0]]; m = np.mean([[p[1] for p in c] for c in cs], 0)
        ax.plot(r, m, marker="o", label=arm)
    ax.set_xlabel("round"); ax.set_ylabel("mean held-out CE (nats)"); ax.legend(); ax.set_title(f"world {a.world}")
    fig.tight_layout(); fig.savefig(os.path.join(a.out, "compare.png"), dpi=120)
    return 0


if __name__ == "__main__":
    sys.exit(main())
