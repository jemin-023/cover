"""analyze_lm10.py - applies the rules of code/results/lm/prereg_lm10.md exactly. Reads code/results/lm/lm10_w*.jsonl (plain
rows only; rows with "exclude" = 0 are the leave-one-out runs). Writes code/results/lm/lm10_analysis.txt.
Flag code (D1, D2, F, exact one-sided Wilcoxon) is that of analyze_lm9.py (copied: it has no reusable entry point).
Dominance ratio rho_k = mean_t s_{k,t} / mean_t f_t, f_t = 1/n_t, over rounds with n_t >= 1 and |Delta_t| > 0.
Outcome gain share G_0 = g_0 / sum_k g_k, g_k = base_pc_k - pc_k; undefined (run flagged) if sum_k g_k <= 0.
usage: .venv-lm/bin/python code/lm/analyze_lm10.py [--res DIR]   (DIR: tests only, default code/results/lm)"""
import argparse
import glob
import json
import os
import numpy as np
from scipy.stats import wilcoxon, t as tdist

DEFAULT_RES = os.path.join(os.path.dirname(os.path.abspath(__file__)), "..", "results", "lm")
COVER, NOVA, NAIVE = "COVER-rtr2-r0-clip", "FedNova-clip", "FedAvg-n"
ARMS = (COVER, NOVA, NAIVE)
SEEDS = range(190, 210)         # main, n = 20 per world and arm
LOO_SEEDS = range(190, 200)     # QX leave-one-out, n = 10
WORLDS = ("Q", "QX")
FAIL = 10.0                     # F of a run with non-finite loss
D2_MARGIN = 0.08                # as LM9: degraded = F > median of the same arm and world + 0.08
I2_BOUND = 1.25                 # I2: COVER's rho_0 mean and median <= 1.25
ALPHA = 0.05
K = 5


# ---------------------------------------------------------------- loading
def load(res):
    main, loo = {}, {}
    for f in sorted(glob.glob(os.path.join(res, "lm10_w*.jsonl"))):
        for line in open(f):
            r = json.loads(line)
            if r["arm"].endswith("+PP2"):
                continue
            if r.get("exclude") is None:
                if r["seed"] in SEEDS:
                    main[(r["world"], r["arm"], r["seed"])] = r
            elif r["exclude"] == 0 and r["seed"] in LOO_SEEDS:
                loo[(r["world"], r["arm"], r["seed"])] = r
    return main, loo


def F(r):
    x = r.get("xent")
    return FAIL if (x is None or not np.isfinite(x) or r.get("ok") is False) else float(x)


def blowup(r):
    if r.get("ok") is False or not np.isfinite(r.get("xent", np.inf)):
        return True
    base = float(np.mean(r["base_pc"]))
    return any(float(np.mean(c)) > base for _, c in r["hist"])


# ---------------------------------------------------------------- influence metrics
def valid_rounds(r):
    return [e for e in r.get("inf", []) if e["n_rep"] >= 1 and e["dnorm"] > 0 and any(s is not None for s in e["s"])]


def rho(r, k):
    """rho_k = mean_t s_{k,t} / mean_t f_t over valid rounds; a round where k did not report counts s = 0."""
    ev = valid_rounds(r)
    if not ev:
        return np.nan
    s = np.mean([0.0 if e["s"][k] is None else e["s"][k] for e in ev])
    f = np.mean([1.0 / e["n_rep"] for e in ev])
    return float(s / f)


def cum_share(r, k):
    ev = valid_rounds(r)
    if not ev:
        return np.nan
    num = sum((0.0 if e["s"][k] is None else e["s"][k]) * e["dnorm"] ** 2 for e in ev)
    return float(num / sum(e["dnorm"] ** 2 for e in ev))


def gains(r):
    if "pc" not in r or "base_pc" not in r or r.get("ok") is False:
        return None
    return np.array(r["base_pc"], float) - np.array(r["pc"], float)


def G0(r):
    g = gains(r)
    if g is None or not np.all(np.isfinite(g)) or g.sum() <= 0:
        return None                                     # flagged
    return float(g[0] / g.sum())


def mean_field(r, key, k, agg=np.mean):
    v = [e[key][k] for e in r.get("inf", []) if e[key][k] is not None]
    return float(agg(v)) if v else np.nan


# ---------------------------------------------------------------- tests
def wil(d):
    d = np.asarray(d, float)
    if len(d) == 0:
        return None
    p = wilcoxon(d, alternative="less", method="exact").pvalue if np.any(d != 0) else 1.0
    hw = float(tdist.ppf(.975, len(d) - 1) * d.std(ddof=1) / len(d) ** .5) if len(d) > 1 else np.nan
    return dict(n=len(d), mean=float(d.mean()), med=float(np.median(d)), wins=int((d < 0).sum()), p=float(p),
                ci=(float(d.mean()) - hw, float(d.mean()) + hw))


def fmt(t, padj=None):
    if t is None:
        return "missing"
    s = (f"n={t['n']:2d} mean {t['mean']:+.4f} median {t['med']:+.4f} wins {t['wins']}/{t['n']} "
         f"p(one-sided exact Wilcoxon, <0) {t['p']:.2e}")
    if padj is not None:
        s += f" Holm-adjusted p {padj:.2e}"
    return s + f" 95%CI [{t['ci'][0]:+.4f}, {t['ci'][1]:+.4f}]"


def holm(ps):
    """Holm step-down adjusted p-values (dict name -> p), family size = len(ps)."""
    names = sorted(ps, key=lambda n: ps[n])
    m, out, run = len(ps), {}, 0.0
    for i, n in enumerate(names):
        run = max(run, min(1.0, (m - i) * ps[n]))
        out[n] = run
    return out


def pf(b):
    return "PASS" if b else "FAIL"


def paired_d(R, world, fn, a, b, seeds=SEEDS):
    """d_s = fn(a run) - fn(b run) over seeds where both rows exist; fn returns a float or None (flagged)."""
    out = []
    for s in seeds:
        if (world, a, s) in R and (world, b, s) in R:
            out.append((s, fn(R[(world, a, s)]), fn(R[(world, b, s)])))
    return out


def d_rho(R, world, a, b):
    return [x - y for _, x, y in paired_d(R, world, lambda r: rho(r, 0), a, b)]


def d_G0(R, world, a, b):
    d = []
    for _, x, y in paired_d(R, world, G0, a, b):
        d.append(1.0 if x is None else (-1.0 if y is None else x - y))      # prereg O1 rule
    return d


def d_F(R, world, a, b):
    return [x - y for _, x, y in paired_d(R, world, F, a, b)]


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--res", default=DEFAULT_RES)
    res = ap.parse_args().res
    R, LOO = load(res)
    out = [f"LM10 analysis (prereg_lm10.md); {len(R)} main plain rows, {len(LOO)} leave-one-out rows; seeds "
           f"{SEEDS.start}-{SEEDS.stop - 1} (LOO {LOO_SEEDS.start}-{LOO_SEEDS.stop - 1}).",
           f"COVER = {COVER}; FedNova-clip; naive = {NAIVE}. rho_k = (mean_t s_k) / (mean_t 1/n_t); G_0 = client 0's share of the "
           f"total test-CE gain; D1 = blow-up, D2 = F > arm/world median + {D2_MARGIN}."]
    complete = {}
    for w in WORLDS:
        cnt = {a: sum(1 for s in SEEDS if (w, a, s) in R) for a in ARMS}
        complete[w] = all(c == len(SEEDS) for c in cnt.values())
        out.append(f"\n== world {w}: rows per arm {cnt}; complete (20 seeds x 3 arms): {complete[w]}")
        for a in ARMS:
            rows = {s: R[(w, a, s)] for s in SEEDS if (w, a, s) in R}
            if not rows:
                continue
            fs = [F(r) for r in rows.values()]
            med = float(np.median(fs))
            d1 = sorted(s for s, r in rows.items() if blowup(r))
            d2 = sorted(s for s, r in rows.items() if F(r) > med + D2_MARGIN)
            rh = np.array([rho(r, 0) for r in rows.values()])
            g0 = [G0(r) for r in rows.values()]
            gok = [g for g in g0 if g is not None]
            out.append(f"  {a:20s} median F {med:.4f}  D1 {len(d1)} {d1}  D2 {len(d2)} {d2}  rho_0 mean {np.nanmean(rh):.3f} "
                       f"median {np.nanmedian(rh):.3f} (min {np.nanmin(rh):.3f}, max {np.nanmax(rh):.3f})  "
                       f"G_0 mean {np.mean(gok) if gok else float('nan'):.3f} (flagged runs {len(g0) - len(gok)})")

    # ---------------- primary rules
    raw = {}
    tests = {}
    for name, w, fn, a, b in (("I1-Q", "Q", d_rho, COVER, NAIVE), ("I1-QX", "QX", d_rho, COVER, NAIVE),
                              ("O1-QX", "QX", d_G0, COVER, NAIVE), ("A-QX", "QX", d_F, COVER, NAIVE)):
        t = wil(fn(R, w, a, b))
        tests[name] = (w, t)
        raw[name] = 1.0 if (t is None or not complete[w]) else t["p"]
    adj = holm(raw)
    verdict = {}
    out.append("\n== primary rules (Holm over I1-Q, I1-QX, O1-QX, A-QX at family-wise alpha .05)")
    desc = {"I1-Q": "rho_0(COVER) - rho_0(FedAvg-n)", "I1-QX": "rho_0(COVER) - rho_0(FedAvg-n)",
            "O1-QX": "G_0(COVER) - G_0(FedAvg-n), flagged: COVER +1 / only naive -1", "A-QX": "F(COVER) - F(FedAvg-n)"}
    for name in ("I1-Q", "I1-QX", "O1-QX", "A-QX"):
        w, t = tests[name]
        ok = bool(complete[w] and t is not None and t["mean"] < 0 and adj[name] < ALPHA)
        verdict[name] = ok
        out.append(f"  {name} [{w}] d = {desc[name]}: {fmt(t, adj[name])} -> {pf(ok)}")
    for w in WORLDS:
        rh = np.array([rho(R[(w, COVER, s)], 0) for s in SEEDS if (w, COVER, s) in R])
        ok = bool(complete[w] and len(rh) and np.nanmean(rh) <= I2_BOUND and np.nanmedian(rh) <= I2_BOUND)
        verdict[f"I2-{w}"] = ok
        out.append(f"  I2-{w} (COVER rho_0 mean and median <= {I2_BOUND}): mean {np.nanmean(rh) if len(rh) else float('nan'):.3f} "
                   f"median {np.nanmedian(rh) if len(rh) else float('nan'):.3f} over n={len(rh)} -> {pf(ok)}")
    keys = ("I1-Q", "I1-QX", "I2-Q", "I2-QX", "O1-QX", "A-QX")
    out.append("\nPrimary rules:")
    for k in keys:
        out.append(f"  {k}: {pf(verdict.get(k))}")
    allp = all(verdict.get(k) for k in keys)
    if allp:
        v = ("ALL PRIMARY RULES PASS: On GPT-2 with a data-rich client (2400 of 4000 sequences), COVER keeps that client's "
             "pull on the shared model within 25 % of an equal reporter's share, below naive FedAvg's, does not serve that "
             "client at the others' expense, and beats naive FedAvg in the cross-domain data-rich world (preregistered, 20 "
             "fresh seeds per world, T4 fp16).")
    else:
        failed = [k for k in keys if not verdict.get(k)]
        v = f"NOT ALL PRIMARY RULES PASS (reported as written). Failed: {failed}."
        if all(verdict.get(f"I1-{w}") for w in WORLDS) and not all(verdict.get(f"I2-{w}") for w in WORLDS):
            v += " I2 fails with I1 passing: COVER reduces but does not remove the data-rich client's extra pull."
    out.append(f"VERDICT: {v}")

    # ---------------- secondary
    out.append("\n== secondary (reported, no claim on failure)")
    for w in WORLDS:
        out.append(f"-- world {w}")
        for a in ARMS:
            rhs = [rho(R[(w, a, s)], 0) for s in SEEDS if (w, a, s) in R]
            if rhs:
                out.append(f"  {a:20s} rho_0 vs {I2_BOUND}: mean {np.nanmean(rhs):.3f} median {np.nanmedian(rhs):.3f} -> "
                           f"{'<=' if np.nanmean(rhs) <= I2_BOUND and np.nanmedian(rhs) <= I2_BOUND else '>'} {I2_BOUND}")
        out.append(f"  COVER - FedNova-clip, rho_0 (I1-style): {fmt(wil(d_rho(R, w, COVER, NOVA)))}")
        out.append(f"  COVER - FedNova-clip, G_0 (O1-style):   {fmt(wil(d_G0(R, w, COVER, NOVA)))}")
        out.append(f"  COVER - FedNova-clip, F:                {fmt(wil(d_F(R, w, COVER, NOVA)))}")
        if w == "Q":
            out.append(f"  A-Q  COVER - FedAvg-n, F:               {fmt(wil(d_F(R, w, COVER, NAIVE)))}")
            out.append(f"  O1-Q COVER - FedAvg-n, G_0:             {fmt(wil(d_G0(R, w, COVER, NAIVE)))}")
        for a in ARMS:
            rows = [R[(w, a, s)] for s in SEEDS if (w, a, s) in R]
            if not rows:
                continue
            rk = np.array([[rho(r, k) for k in range(K)] for r in rows])
            cs = np.array([[cum_share(r, k) for k in range(K)] for r in rows])
            sk = np.array([[mean_field(r, "s", k) for k in range(K)] for r in rows])
            wk = np.array([[mean_field(r, "w", k) for k in range(K)] for r in rows])
            ck = np.array([[mean_field(r, "c", k, np.min) for k in range(K)] for r in rows])
            ck_mean = np.array([[mean_field(r, "c", k) for k in range(K)] for r in rows])
            f2 = lambda x: " ".join(f"{v:.3f}" for v in np.nanmean(x, 0))
            out.append(f"  {a}: per client k=0..4 (mean over seeds)  rho_k [{f2(rk)}]  max_k rho_k per run mean {np.nanmean(np.nanmax(rk, 1)):.3f}")
            out.append(f"      mean s_k,t [{f2(sk)}]  cumulative share [{f2(cs)}]  mean w_k [{f2(wk)}]  mean c_k [{f2(ck_mean)}]  min c_k [{f2(ck)}]")
            g = [gains(r) for r in rows]
            gm = np.nanmean([x for x in g if x is not None], 0) if any(x is not None for x in g) else None
            out.append(f"      per-client gain g_k [{' '.join(f'{v:+.3f}' for v in gm) if gm is not None else 'n/a'}]  "
                       f"clients with g_k < 0 (mean per run) {np.mean([int((x < 0).sum()) for x in g if x is not None]):.2f}")
    # X from the LM9 rows (outcome metrics only)
    x9 = {}
    for f in glob.glob(os.path.join(res, "lm9_w*.jsonl")):
        for line in open(f):
            r = json.loads(line)
            if r["world"] == "X" and not r["arm"].endswith("+PP2") and r["seed"] in range(170, 190):
                x9[(r["arm"], r["seed"])] = r
    out.append("-- X, from LM9 rows (seeds 170-189; outcome metrics only, no update shares)")
    for a in (COVER, NOVA, NAIVE):
        rows = [r for (aa, s), r in x9.items() if aa == a]
        if not rows:
            out.append(f"  {a}: no LM9 X rows in {res}")
            continue
        g0 = [G0(r) for r in rows]
        gok = [x for x in g0 if x is not None]
        neg = [int((gains(r) < 0).sum()) for r in rows if gains(r) is not None]
        out.append(f"  {a:20s} n={len(rows)} G_0 mean {np.mean(gok) if gok else float('nan'):.3f} (flagged {len(g0) - len(gok)})  "
                   f"clients with g_k < 0: mean {np.mean(neg):.2f} per run, runs with any {sum(1 for x in neg if x > 0)}")

    # LOO
    out.append("\n-- QX leave-one-out (client 0 excluded), seeds 190-199: dF_LOO = F(excluded) - F(full)")
    dl = {}
    for a in ARMS:
        d = []
        for s in LOO_SEEDS:
            if ("QX", a, s) in LOO and ("QX", a, s) in R:
                d.append((s, F(LOO[("QX", a, s)]) - F(R[("QX", a, s)])))
        dl[a] = dict(d)
        if d:
            v = np.array([x for _, x in d])
            pcd = np.mean([np.array(LOO[("QX", a, s)]["pc"]) - np.array(R[("QX", a, s)]["pc"]) for s, _ in d
                           if "pc" in LOO[("QX", a, s)] and "pc" in R[("QX", a, s)]], 0)
            out.append(f"  {a:20s} n={len(v)} dF_LOO mean {v.mean():+.4f} median {np.median(v):+.4f}  per-client CE change "
                       f"(excluded - full) [{' '.join(f'{x:+.3f}' for x in pcd)}]")
        else:
            out.append(f"  {a}: no LOO rows")
    common = [s for s in LOO_SEEDS if s in dl[COVER] and s in dl[NAIVE]]
    out.append(f"  paired COVER - FedAvg-n in dF_LOO: {fmt(wil([dl[COVER][s] - dl[NAIVE][s] for s in common]))}")
    txt = "\n".join(out)
    print(txt)
    open(os.path.join(res, "lm10_analysis.txt"), "w").write(txt + "\n")


if __name__ == "__main__":
    main()
