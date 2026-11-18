"""prover-3 C.5 Stage-1 screen (decision rule: C5_decision_rule.md, fixed before these numbers).
Stationary exact excess, exact M0 (drift, primary) and M0-lin (secondary), fixed C.4 server setting for every arm.
Usage: check_C5_screen.py <inst: X|H|S1|ADV3|ADV03> <lin: 0|1>. Output -> C5_screen_<inst>_<M0|lin>.txt"""
import sys, os, re, time
import numpy as np
HERE = os.path.dirname(os.path.abspath(__file__)); sys.path.insert(0, HERE)
from pp_engine import build, stationary, mifa_layout, Layout, rule_code
from c5_rule import rule_c5
from check_C4 import adv_instance, re_instance
C = 0.703546


def prec_fn(lam):
    def wf(g, Rg, cfg):
        n = np.array([float(cfg[k].n[g]) for k in Rg]); w = n / (n + lam)
        return w / w.sum()
    return wf


def main(nm, lin):
    if nm in ("X", "H", "S1"):
        inst, STT, _, _ = re_instance(nm, 0.02, 1.0, 0.5); c4name = f"RE {nm}-like"
    else:
        a = (3.0, .3) if nm == "ADV3" else (.3, .3)
        inst, STT, _, _ = adv_instance(*a); c4name = f"ADVERSARIAL lam0={a[0]} sigma={a[1]}"
    tag = "M0-lin" if lin else "M0 drift"
    out = os.path.join(HERE, f"C5_screen_{nm}_{'lin' if lin else 'M0'}.txt"); lines = []
    def log(s):
        print(s, flush=True); lines.append(s); open(out, "w").write("\n".join(lines) + "\n")
    log(f"== {nm} ({c4name}) [{tag}] eta={inst.eta:.4f} (eta_s,beta)=({inst.eta_s},{inst.beta})")
    cap = [list(range(5)), list(range(5))]; lm = mifa_layout(inst, cap); l0 = Layout(inst, [])
    res = {}
    def rec(key, lay, rule, eps):
        t0 = time.time()
        alloc, kw = ("cover", {}) if eps == 1.0 else ("ts", dict(lam=eps))
        r = stationary(inst, lay, build(inst, rule, lay, alloc, lin=lin, STT_list=[STT], rho=C, **kw), STT)
        res[key] = r
        log(f"   {key:26s} excess {r['excess']:.5f} (bias2 {r['bias2']:.5f}, var {r['var']:.5f}) rho2 {r['rho2']:.4f} ({time.time()-t0:.0f}s)")
    for lam in (2.0, 8.0, 32.0):
        rec(f"COVER-prec lam={lam}", l0, rule_code(inst, l0, prec_fn(lam)), 1.0)
    for lam in (0.5, 2.0, 8.0, 32.0):
        rec(f"KOMA eps=1 lam={lam}", lm, rule_c5(inst, lm, lam, cap), 1.0)
    for lam in (2.0, 8.0):
        rec(f"sFedVARP eps=1 lam={lam}", lm, rule_c5(inst, lm, lam, cap, anchor=False), 1.0)
    rec("KOMA eps=0.35 lam=8.0", lm, rule_c5(inst, lm, 8.0, cap), 0.35)
    base = {}; on = False
    for ln in open(os.path.join(HERE, "C4_check_output.txt")):
        if ln.startswith("=="):
            on = ln.startswith(f"== {c4name} [{tag}] eta={inst.eta:.4f}"); continue
        m = re.match(r"\s+(\S.*?)\s+excess ([0-9.]+) \(bias2 ([0-9.]+)", ln)
        if on and m:
            base[m.group(1)] = float(m.group(2))
    for k, v in res.items():
        if not k.startswith("KOMA"):
            base[k] = v["excess"]
    log("   C.4 arms (same engine/instance/setting): " + "; ".join(f"{k} {v:.5f}" for k, v in sorted(base.items(), key=lambda kv: kv[1])))
    nonor = {k: v for k, v in base.items() if "oracle" not in k}
    bb = min(nonor, key=nonor.get)
    koma = {k: v["excess"] for k, v in res.items() if k.startswith("KOMA")}
    bk = min(koma, key=koma.get)
    log(f"   SCREEN {nm} [{tag}]: best KOMA ({bk}) {koma[bk]:.5f} | comparator {bb} {nonor[bb]:.5f} | ratio {koma[bk]/nonor[bb]:.3f}"
        f" | vs COVER {koma[bk]/base['COVER']:.3f} | vs top-only {koma[bk]/base['top-only']:.3f}")


if __name__ == "__main__":
    main(sys.argv[1], bool(int(sys.argv[2])))
