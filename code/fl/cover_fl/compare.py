"""CLI: run several arms across seeds and write JSONL streams, summary.json, and compare.png (SPEC.md section 8)."""
import argparse
import json
import os
import sys

import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt  # noqa: E402
import numpy as np  # noqa: E402

from . import core, run  # noqa: E402


def parse(argv=None):
    ap = argparse.ArgumentParser(prog="python -m cover_fl.compare")
    ap.add_argument("--engine", choices=["inprocess", "flower"], default="flower")
    ap.add_argument("--world", default="X")
    ap.add_argument("--arms", nargs="+", default=["FedAvg-n", "COVER-clip"])
    ap.add_argument("--seeds", nargs="+", type=int, default=[100])
    ap.add_argument("--T", type=int, default=40)
    ap.add_argument("--eval-every", type=int, default=5)
    ap.add_argument("--lr0", type=float, default=0.2)
    ap.add_argument("--decay", type=float, default=20.0)
    ap.add_argument("--eta-s", type=float, default=None)
    ap.add_argument("--beta", type=float, default=None)
    ap.add_argument("--profile", default="full")
    ap.add_argument("--device", default="cpu")
    ap.add_argument("--fail", default="")
    ap.add_argument("--out", required=True)
    return ap.parse_args(argv)


def _curve(evs):
    """Extract (rounds, mean_ce) from one event stream, starting at round 0 (base_eval)."""
    xs = [0]
    ys = [float(np.mean(evs[0]["base_eval"]["ce"]))]
    for ev in evs[1:-1]:
        if ev.get("eval") is not None:
            xs.append(int(ev["round"]))
            ys.append(float(ev["eval"]["xent"]))
    return xs, ys


def _build_summary(world, arms, rows):
    baseline = arms[0]
    base_by_seed = {r["seed"]: r["xent"] for r in rows if r["arm"] == baseline}
    paired = {}
    for arm in arms[1:]:
        deltas = [r["xent"] - base_by_seed[r["seed"]] for r in rows if r["arm"] == arm and r["seed"] in base_by_seed]
        paired[arm] = {
            # None (JSON null) when no seed is paired with the baseline: 0.0 would read as "no difference"
            "mean_delta_xent": float(np.mean(deltas)) if deltas else None,
            "n": int(len(deltas)),
            "wins": int(sum(1 for d in deltas if d < 0.0)),
        }
    return {"world": world, "baseline": baseline, "rows": rows, "paired": paired}


def _plot_compare(world, arms, curves_by_arm, out_path):
    fig, ax = plt.subplots(figsize=(7, 4.5))
    for arm in arms:
        curves = curves_by_arm.get(arm, [])
        if not curves:
            continue
        common_rounds = sorted(set.intersection(*(set(xs) for xs, _ in curves)))
        if not common_rounds:
            continue
        mat = np.array([[dict(zip(xs, ys))[r] for r in common_rounds] for xs, ys in curves], dtype=float)
        mean = mat.mean(axis=0)
        line, = ax.plot(common_rounds, mean, marker="o", linewidth=2, markersize=4, label=arm)
        if len(curves) > 1:
            std = mat.std(axis=0)
            ax.fill_between(common_rounds, mean - std, mean + std, color=line.get_color(), alpha=0.15)
    ax.set_title(f"World {world}: Mean held-out CE vs. round")
    ax.set_xlabel("Round")
    ax.set_ylabel("Mean held-out CE (nats/token)")
    ax.grid(True, linestyle="--", alpha=0.4)
    ax.legend()
    fig.tight_layout()
    fig.savefig(out_path, dpi=150)
    plt.close(fig)


def main(argv=None):
    a = parse(argv)
    os.makedirs(a.out, exist_ok=True)
    runs_dir = os.path.join(a.out, "runs")
    os.makedirs(runs_dir, exist_ok=True)

    rows = []
    curves_by_arm = {arm: [] for arm in a.arms}
    all_ok = True

    for arm in a.arms:
        hp = core.resolve_hp(a.world, arm) if (a.eta_s is None or a.beta is None) else (a.eta_s, a.beta)
        eta_s = float(a.eta_s if a.eta_s is not None else hp[0])
        beta = float(a.beta if a.beta is not None else hp[1])
        for seed in a.seeds:
            cfg = core.RunConfig.from_flat(dict(
                world=a.world, arm=arm, seed=seed, T=a.T, lr0=a.lr0, decay=a.decay,
                eval_every=a.eval_every, eta_s=eta_s, beta=beta,
                profile=a.profile, device=a.device, fail=a.fail,
            ))
            jsonl_path = os.path.join(runs_dir, f"{a.world}_{arm}_s{seed}.jsonl")
            evs = run.run_one(cfg, a.engine, jsonl_path)
            all_ok = all_ok and bool(evs[-1]["ok"])
            summ = evs[-1]["summary"]
            rows.append({
                "arm": arm,
                "seed": int(seed),
                "xent": float(summ["xent"]),
                "worst": float(summ.get("worst", float("nan"))),
                "weak": float(summ.get("weak", float("nan"))),
                "mixt": float(summ.get("mixt", float("nan"))),
            })
            curves_by_arm[arm].append(_curve(evs))

    summary = _build_summary(a.world, a.arms, rows)
    with open(os.path.join(a.out, "summary.json"), "w") as f:
        json.dump(summary, f, indent=2)
    _plot_compare(a.world, a.arms, curves_by_arm, os.path.join(a.out, "compare.png"))
    print(json.dumps(summary["paired"]))
    return 0 if all_ok else 1


if __name__ == "__main__":
    sys.exit(main())
