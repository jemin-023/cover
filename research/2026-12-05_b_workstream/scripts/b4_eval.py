"""D11: judge-readable evaluation from existing rows (no new runs).
Sources: LM9 (worlds X, H, L, S1; research/d1/lm9_res/*.jsonl, seeds 170-189) and LM10 main (Q, QX; seeds 190-209).
Curve points: round 0 = base_pc (untrained), then the stored eval marks (rounds 9, 19, 24, 29, 34, 39). No denser data exist.
Outputs: per world and arm, median [IQR] of the domain-mean CE at each mark; final per-domain CE and perplexity; worst-client CE;
paired differences vs FedAvg-n and FedNova-clip in nats and as % perplexity change (exp(d) - 1); first mark at which COVER's
median reaches the other arm's final median. Figure: figures/b4_convergence.png.
Run: py -3 -I b4_eval.py <repo root>"""
import json, glob, os, sys
import numpy as np
root = sys.argv[1]
OUT = os.path.join(root, "research/2026-12-05_b_workstream/figures")
def load(pats):
    rows = {}
    for p in pats:
        for f in glob.glob(os.path.join(root, p)):
            for l in open(f):
                r = json.loads(l)
                if r.get("exclude") is not None or "hist" not in r:
                    continue
                rows[(r["world"], r["arm"], r["seed"])] = r
    return rows
R = load(["research/d1/lm9_res/lm9_w*.jsonl", "code/results/lm/lm10_w*.jsonl"])
ARMS = ["FedAvg-n", "FedNova-clip", "COVER-rtr2-r0-clip"]
LAB = {"FedAvg-n": "naive FedAvg (untuned)", "FedNova-clip": "FedNova (tuned)", "COVER-rtr2-r0-clip": "COVER"}
WORLDS = ["X", "H", "L", "S1", "Q", "QX"]
DOM = ["news", "wiki", "dialog", "legal", "code"]
def curve(r):
    pts = [(0, float(np.mean(r["base_pc"])))] + [(t + 1, float(np.mean(pc))) for t, pc in r["hist"]]
    return pts
def q(a):
    return np.percentile(a, [25, 50, 75])
summary = {}
for w in WORLDS:
    print(f"\n=== world {w}")
    for arm in ARMS + [a + "+PP2" for a in ARMS]:
        rs = [R[k] for k in sorted(R) if k[0] == w and k[1] == arm]
        if not rs:
            continue
        seeds = [r["seed"] for r in rs]
        F = np.array([r["xent"] if np.isfinite(r["xent"]) else 10.0 for r in rs])
        pc = np.array([r["pc"] for r in rs]); base = np.array([r["base_pc"] for r in rs])
        worst = pc.max(1); weak = pc[:, 3:].mean(1)
        summary[(w, arm)] = dict(seeds=seeds, F=dict(zip(seeds, F)), worst=dict(zip(seeds, worst)), pc=dict(zip(seeds, pc)),
                                 curves=[curve(r) for r in rs] if "PP2" not in arm else None)
        line = f"  {arm:26s} n={len(rs):2d} final mean-CE median {np.median(F):.3f} [IQR {q(F)[0]:.3f}-{q(F)[2]:.3f}]  ppl {np.exp(np.median(F)):.1f}"
        line += f"  worst-client CE {np.median(worst):.3f}  weak(3,4) CE {np.median(weak):.3f}"
        line += f"  per-domain median CE {np.round(np.median(pc, 0), 3)} (untrained {np.round(np.median(base, 0), 3)})"
        print(line)
        if "PP2" not in arm:
            marks = np.array([[p[1] for p in curve(r)] for r in rs]); ts = [p[0] for p in curve(rs[0])]
            print(f"  {'':26s} median mean-CE by round {dict(zip(ts, np.round(np.median(marks, 0), 3)))}")
    for ref in ("FedAvg-n", "FedNova-clip"):
        for dep in ("", "+PP2"):
            a, b = summary.get((w, "COVER-rtr2-r0-clip" + dep)), summary.get((w, ref + dep))
            if not a or not b:
                continue
            common = sorted(set(a["seeds"]) & set(b["seeds"]))
            d = np.array([a["F"][s] - b["F"][s] for s in common])
            dw = np.array([a["worst"][s] - b["worst"][s] for s in common])
            dpd = np.array([a["pc"][s] - b["pc"][s] for s in common])
            print(f"  COVER{dep} - {ref}{dep}: n={len(d)} median d {np.median(d):+.3f} nats = {100 * (np.exp(np.median(d)) - 1):+.1f}% perplexity;"
                  f" wins {(d < 0).sum()}/{len(d)}; worst-client median d {np.median(dw):+.3f} ({100 * (np.exp(np.median(dw)) - 1):+.1f}%), wins {(dw < 0).sum()}/{len(d)};"
                  f" per-domain median d {np.round(np.median(dpd, 0), 3)}")
    a = summary.get((w, "COVER-rtr2-r0-clip"))
    for ref in ("FedAvg-n", "FedNova-clip"):
        b = summary.get((w, ref))
        if a and b:
            target = np.median(list(b["F"].values()))
            med = np.median(np.array([[p[1] for p in c] for c in a["curves"]]), 0); ts = [p[0] for p in a["curves"][0]]
            hit = [t for t, m in zip(ts, med) if m <= target]
            print(f"  time-to-quality: COVER median reaches {ref}'s final median ({target:.3f}) at round {hit[0] if hit else 'never (<=40)'}")
# figure (hand-written SVG: matplotlib is not usable on this machine, Pillow missing)
col = {"FedAvg-n": "#b8860b", "FedNova-clip": "#4c72b0", "COVER-rtr2-r0-clip": "#2a9d55"}
PW, PH, M = 330, 230, 46
svg = [f'<svg xmlns="http://www.w3.org/2000/svg" width="{3 * PW + 20}" height="{2 * PH + 90}" font-family="sans-serif" font-size="11">',
       '<rect width="100%" height="100%" fill="white"/>',
       f'<text x="10" y="18" font-size="13">Test cross-entropy (mean of 5 domains, nats) vs round. Line = median over seeds, band = IQR. Round 0 = untrained.</text>']
for i, w in enumerate(WORLDS):
    ox, oy = 10 + (i % 3) * PW, 30 + (i // 3) * PH
    ys = []
    for arm in ARMS:
        s_ = summary.get((w, arm))
        if s_:
            ys += [p[1] for c in s_["curves"] for p in c]
    lo_, hi_ = np.percentile(ys, 1), np.percentile(ys, 99)
    pad = (hi_ - lo_) * .08; lo_, hi_ = lo_ - pad, hi_ + pad
    X = lambda t: ox + M + (t / 40) * (PW - M - 12)
    Y = lambda v: oy + 18 + (hi_ - v) / (hi_ - lo_) * (PH - 58)
    svg.append(f'<text x="{ox + M}" y="{oy + 12}" font-weight="bold">world {w}</text>')
    svg.append(f'<rect x="{ox + M}" y="{oy + 18}" width="{PW - M - 12}" height="{PH - 58}" fill="none" stroke="#999"/>')
    for v in np.linspace(lo_, hi_, 5)[1:-1]:
        svg.append(f'<text x="{ox + 4}" y="{Y(v) + 4:.1f}" fill="#555">{v:.2f}</text><line x1="{ox + M}" x2="{ox + PW - 12}" y1="{Y(v):.1f}" y2="{Y(v):.1f}" stroke="#eee"/>')
    for t in (0, 10, 20, 30, 40):
        svg.append(f'<text x="{X(t) - 6:.1f}" y="{oy + PH - 26}" fill="#555">{t}</text>')
    for j, arm in enumerate(ARMS):
        s_ = summary.get((w, arm))
        if not s_:
            continue
        m = np.array([[p[1] for p in c] for c in s_["curves"]]); ts = [p[0] for p in s_["curves"][0]]
        lo, me, hi = np.percentile(m, [25, 50, 75], axis=0)
        band = " ".join(f"{X(t):.1f},{Y(v):.1f}" for t, v in zip(ts, hi)) + " " + " ".join(f"{X(t):.1f},{Y(v):.1f}" for t, v in zip(ts[::-1], lo[::-1]))
        svg.append(f'<polygon points="{band}" fill="{col[arm]}" fill-opacity="0.2" stroke="none"/>')
        svg.append(f'<polyline points="{" ".join(f"{X(t):.1f},{Y(v):.1f}" for t, v in zip(ts, me))}" fill="none" stroke="{col[arm]}" stroke-width="2"/>')
        for t, v in zip(ts, me):
            svg.append(f'<circle cx="{X(t):.1f}" cy="{Y(v):.1f}" r="2.5" fill="{col[arm]}"/>')
        if i == 0:
            svg.append(f'<rect x="{10 + j * 220}" y="{2 * PH + 50}" width="14" height="4" fill="{col[arm]}"/><text x="{28 + j * 220}" y="{2 * PH + 56}">{LAB[arm]}</text>')
    svg.append(f'<text x="{ox + PW / 2 - 10}" y="{oy + PH - 12}" fill="#555">round</text>')
svg.append('</svg>')
open(os.path.join(OUT, "b4_convergence.svg"), "w").write(chr(10).join(svg))
print(chr(10) + "figure written: research/2026-12-05_b_workstream/figures/b4_convergence.svg")
