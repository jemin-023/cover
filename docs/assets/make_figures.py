"""Draw the README figures from the stored result rows in code/results/lm/ (no model or GPU needed).

    pip install numpy matplotlib
    python docs/assets/make_figures.py

Writes <name>_light.png and <name>_dark.png next to this file and prints every plotted number.
"""
import glob
import json
import os

import matplotlib

matplotlib.use("Agg")
import matplotlib.pyplot as plt
import numpy as np

HERE = os.path.dirname(os.path.abspath(__file__))
RES = os.path.join(HERE, "..", "..", "code", "results", "lm")

COVER = "COVER-rtr2-r0-clip"
DOMAINS = ["News", "Wiki", "Dialogue", "Legal\n(weak device)", "Code\n(weak device)"]

THEMES = {
    "light": dict(bg="#ffffff", ink="#1f2328", muted="#59636e", grid="#e4e7eb", base="#8b939c",
                  cover="#257de0", nova="#f47230", avg="#00b894", other="#b4bac2"),
    "dark": dict(bg="#0d1117", ink="#e6edf3", muted="#9198a1", grid="#262c36", base="#767e88",
                 cover="#338ced", nova="#e76624", avg="#00a888", other="#4b535d"),
}


def rows(folder, tag, arm, seeds, lr0=None):
    """Plain-deployment rows of one arm in world X, one per seed, in seed order."""
    out = {}
    for path in sorted(glob.glob(os.path.join(RES, folder, tag + "_w*.jsonl"))):
        with open(path) as fh:
            for line in fh:
                r = json.loads(line)
                if (r.get("arm") == arm and r.get("world") == "X" and r.get("seed") in seeds
                        and (lr0 is None or r.get("lr0") == lr0)):
                    out[r["seed"]] = r
    missing = sorted(set(seeds) - set(out))
    if missing:
        raise SystemExit(f"{folder}/{tag} {arm}: missing seeds {missing}")
    return [out[s] for s in sorted(out)]


def curve(rs):
    """Median over seeds of the mean-over-clients test loss, at the untrained model and every stored evaluation."""
    rounds = [0] + [h[0] + 1 for h in rs[0]["hist"]]
    ys = [[np.mean(r["base_pc"])] + [np.mean(h[1]) for h in r["hist"]] for r in rs]
    return rounds, np.median(ys, axis=0)


def style(ax, t):
    ax.set_facecolor(t["bg"])
    for side in ("top", "right"):
        ax.spines[side].set_visible(False)
    for side in ("left", "bottom"):
        ax.spines[side].set_color(t["grid"])
    ax.tick_params(colors=t["muted"], length=0, labelsize=10)
    ax.set_axisbelow(True)


def save(fig, name, mode, t):
    fig.savefig(os.path.join(HERE, f"{name}_{mode}.png"), dpi=200, facecolor=t["bg"],
                bbox_inches="tight", pad_inches=0.15)
    plt.close(fig)


def load():
    gpt, tiny = list(range(238, 258)), list(range(271, 281))
    g = {
        "COVER": rows("lm11", "lm11", COVER, gpt),
        "FedNova + clipping": rows("lm11", "lm11", "FedNova-clip", gpt),
        "TrimMean": rows("lm13x/k2", "lm13xf", "TrimMean", gpt, 0.00632),
        "MIFA": rows("lm13x/k1", "lm13xf", "MIFA", gpt, 0.00632),
        "FedAdam": rows("lm13x/k2", "lm13xf", "FedAdam-tau0.01", gpt, 0.00632),
        "FedProx": rows("lm13x/k1", "lm13xf", "FedProx-mu0.1", gpt, 0.00632),
        "FedAvg (tuned)": rows("lm13", "lm13t", "FedAvg-n", gpt, 0.00632),
        "FedAvg (untuned)": rows("lm11", "lm11", "FedAvg-n", gpt),
    }
    ty = {
        "COVER": rows("scale3", "scale3X", COVER, tiny),
        "FedNova + clipping": rows("scale3", "scale3X", "FedNova-clip", tiny),
        "FedAvg": rows("scale3", "scale3X", "FedAvg-n", tiny),
    }
    return g, ty


def training_curves(g, ty, mode, t):
    fig, axes = plt.subplots(1, 2, figsize=(11, 4.2))
    panels = [
        (axes[0], "GPT-2 small (124M)  ·  20 seeds",
         [("COVER", g["COVER"], t["cover"]), ("FedNova + clipping", g["FedNova + clipping"], t["nova"]),
          ("FedAvg (tuned)", g["FedAvg (tuned)"], t["avg"])]),
        (axes[1], "TinyLlama (1.1B)  ·  10 seeds",
         [("COVER", ty["COVER"], t["cover"]), ("FedNova + clipping", ty["FedNova + clipping"], t["nova"]),
          ("FedAvg", ty["FedAvg"], t["avg"])]),
    ]
    for ax, title, series in panels:
        style(ax, t)
        ax.grid(axis="y", color=t["grid"], lw=1)
        for label, rs, color in series:
            x, y = curve(rs)
            ax.plot(x, y, color=color, lw=2.4 if label == "COVER" else 2, marker="o", ms=6,
                    mec=t["bg"], mew=1.2, label=label.replace(" (tuned)", ""),
                    zorder=4 if label == "COVER" else 3, clip_on=False)
            ax.annotate(f"{y[-1]:.2f}", (x[-1], y[-1]), xytext=(8, 0), textcoords="offset points",
                        va="center", fontsize=10, color=t["ink"], weight="bold" if label == "COVER" else "normal",
                        annotation_clip=False)
            print(mode, "curve", title, label, x, np.round(y, 3))
        ax.set_title(title, color=t["ink"], fontsize=12, loc="left", pad=10)
        ax.set_xlabel("federated round", color=t["muted"], fontsize=10)
        ax.set_xlim(0, x[-1])
    axes[0].set_ylabel("held-out loss, nats/token (lower is better)", color=t["muted"], fontsize=10)
    handles, labels = axes[0].get_legend_handles_labels()
    fig.legend(handles, labels, loc="upper center", ncol=3, frameon=False, labelcolor=t["ink"], fontsize=11,
               bbox_to_anchor=(0.5, 1.07))
    fig.tight_layout(w_pad=4)
    save(fig, "training_curves", mode, t)


def improvement(g, mode, t):
    base = np.mean([np.mean(r["base_pc"]) for r in g["COVER"]])
    gain = {k: base - np.mean([r["xent"] for r in rs]) for k, rs in g.items()}
    names = sorted(gain, key=gain.get)
    fig, ax = plt.subplots(figsize=(9, 4.3))
    style(ax, t)
    ax.spines["bottom"].set_visible(False)
    ax.grid(axis="x", color=t["grid"], lw=1)
    ax.barh(names, [gain[n] for n in names], height=0.62,
            color=[t["cover"] if n == "COVER" else t["other"] for n in names])
    for i, n in enumerate(names):
        ax.text(gain[n] + 0.006, i, f"{gain[n]:.2f}", va="center", fontsize=10, color=t["ink"],
                weight="bold" if n == "COVER" else "normal")
        print(mode, "improvement", n, round(float(gain[n]), 4), "final", round(float(base - gain[n]), 4))
    for lab in ax.get_yticklabels():
        lab.set_color(t["ink"])
        lab.set_fontsize(10.5)
        if lab.get_text() == "COVER":
            lab.set_weight("bold")
    ax.set_xlim(0, max(gain.values()) * 1.1)
    ax.set_xlabel("loss reduction over the un-adapted model, nats/token (higher is better)",
                  color=t["muted"], fontsize=10)
    save(fig, "improvement", mode, t)


def per_domain(g, mode, t):
    arms = [("COVER", t["cover"]), ("FedNova + clipping", t["nova"]), ("FedAvg (tuned)", t["avg"])]
    fig, ax = plt.subplots(figsize=(11, 4.2))
    style(ax, t)
    ax.spines["left"].set_visible(False)
    ax.grid(axis="y", color=t["grid"], lw=1)
    width = 0.26
    for j, (name, color) in enumerate(arms):
        rs = g[name]
        gain = np.mean([np.subtract(r["base_pc"], r["pc"]) for r in rs], axis=0)
        xs = np.arange(5) + (j - 1) * width
        ax.bar(xs, gain, width=width - 0.025, color=color, label=name.replace(" (tuned)", ""))
        for x, v in zip(xs, gain):
            ax.text(x, v + (0.012 if v >= 0 else -0.012), f"{v:.2f}", ha="center",
                    va="bottom" if v >= 0 else "top", fontsize=9, color=t["ink"],
                    weight="bold" if name == "COVER" else "normal")
        print(mode, "per_domain", name, np.round(gain, 3))
    ax.axhline(0, color=t["base"], lw=1)
    ax.set_xticks(range(5), DOMAINS, color=t["ink"], fontsize=10.5)
    ax.set_ylabel("loss reduction over the un-adapted model\n(higher is better)", color=t["muted"], fontsize=10)
    ax.legend(loc="upper left", ncol=3, frameon=False, labelcolor=t["ink"], fontsize=11)
    ax.margins(y=0.16)
    save(fig, "per_domain", mode, t)


def main():
    plt.rcParams["font.family"] = "DejaVu Sans"
    g, ty = load()
    for mode, t in THEMES.items():
        training_curves(g, ty, mode, t)
        improvement(g, mode, t)
        per_domain(g, mode, t)


if __name__ == "__main__":
    main()
