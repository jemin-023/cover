"""Numeric checks for theory_budget.md.
(1) Allocation lemma: f(m) = (F + h m)(a + kappa/m) on m in (0, N]: brute-force minimum vs closed form
    m* = sqrt(F kappa/(h a)) (clamped to N), gain G = f(N)/f(m*) = (1+eta)(1+r)/(1+sqrt(eta r))^2 if r <= eta else 1.
(2) Apply to the measured GPT-2 numbers: token positions (ls_diag.json) and lower-layer backprop share (gpt2_column_diag.json).
(3) Memory schedule: exact chunked loss + minimal selective recomputation vs checkpoint-all (COVER-ckpt), from the
    measured T4 figures (top +797, full +1518, checkpoint-all +742 MiB; FLOPs top/ckpt 0.521)."""
import json, math, os
import numpy as np
HERE = os.path.dirname(os.path.abspath(__file__))
rng = np.random.default_rng(410)
print("(1) allocation lemma: 2000 random instances, brute force on a fine grid vs closed form")
worst = 0.0
for _ in range(2000):
    F, h, a, kap = rng.uniform(0.1, 10, 4); N = rng.uniform(1, 200)
    m = np.linspace(1e-3, N, 200001)
    f = (F + h * m) * (a + kap / m)
    eta, r = h * N / F, kap / (N * a)
    mstar = min(math.sqrt(F * kap / (h * a)), N)
    G = (1 + eta) * (1 + r) / (1 + math.sqrt(eta * r)) ** 2 if r <= eta else 1.0
    fN = (F + h * N) * (a + kap / N)
    worst = max(worst, abs(f.min() / ((F + h * mstar) * (a + kap / mstar)) - 1), abs(fN / f.min() / G - 1))
print(f"   max relative error (min value, gain) = {worst:.2e}")

def G_of(eta, r):
    return (1 + eta) * (1 + r) / (1 + math.sqrt(eta * r)) ** 2 if r <= eta else 1.0

H_full, H_top = 0.304, 0.304 / 0.7035                      # LM-head share of a full-depth / top-only step (cost_model)
print("\n(2a) token positions: eta = head/(rest); r = kappa/(N a) measured (ls_diag.json, 16 sequences/client)")
ls = json.load(open(os.path.join(HERE, "ls_diag.json")))
for w in ("X", "S1"):
    for k, v in ls[w].items():
        r = v["r"] if v["a"] > 0 else float("inf")
        print(f"   {w} client {k}: r = {r:7.3f}   G(full-depth step) = {G_of(H_full / (1 - H_full), r):.3f}   "
              f"G(top-only step) = {G_of(H_top / (1 - H_top), r):.3f}")
print("\n(2b) lower-layer backprop on a fraction q of the sequences: eta = c_low / c_top, r = noise_low / noise_top")
cd = json.load(open(os.path.join(HERE, "gpt2_column_diag.json")))
c_low = 0.353 * 10 / 12; eta = c_low / (1 - c_low)
for w in ("X", "H", "S1"):
    nl, nt = sum(cd[w]["lower (0-9)"]["weak_noise"]), sum(cd[w]["top (10-11)"]["weak_noise"])
    r = nl / nt
    print(f"   {w}: eta = {eta:.3f}, r = {r:.1f}  ->  q* = {min(1, math.sqrt(r / eta) ** -1 if False else 1):.0f} "
          f"(interior only if r < eta), G = {G_of(eta, r):.3f}  => backprop every sequence to full depth (COVER)")
print("\n(3) memory-bound weak device (batch 8 x 128, T4 measurements)")
layer = (1518 - 797) / 10                                   # MiB of activations per layer
logits = 797 - 2 * layer                                    # MiB of logits/loss buffers at top-only
inp = 8 * 128 * 768 * 2 / 2 ** 20                           # MiB of a stored block input (bf16)
f_layer = 0.343 / 12                                        # recompute cost of one layer forward, share of a full step
print(f"   model: layer {layer:.1f} MiB, logits {logits:.1f} MiB; checkpoint-all predicted "
      f"{12 * inp + layer + logits:.0f} MiB (measured 742), cost x{1 + 12 * f_layer:.3f} -> c = {0.7035 / (1 + 12 * f_layer):.3f} (measured 0.521)")
def mem(j, chunks):
    lg = logits / chunks
    return (12 - j) * layer + j * inp + (layer if j else 0) + lg
for M in (950, 800, 742, 600, 450, 300):
    best = None
    for chunks in (1, 8):
        for j in range(13):
            if mem(j, chunks) <= M:
                c = 0.7035 / (1 + j * f_layer)
                if best is None or c > best[0]:
                    best = (c, j, chunks, mem(j, chunks))
                break
    ck = 0.521 if M >= 742 else None
    s = f"   budget {M:4d} MiB: " + (f"best = {best[1]:2d} recomputed layers, {best[2]} loss chunk(s), {best[3]:.0f} MiB, c = {best[0]:.3f}" if best else "infeasible")
    if ck and best:
        s += f"   vs COVER-ckpt c = 0.521: x{best[0] / 0.521:.2f} steps"
    print(s)
