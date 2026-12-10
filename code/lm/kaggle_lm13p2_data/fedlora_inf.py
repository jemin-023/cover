"""fedlora_inf.py - per-client influence ledger on top of the frozen reference path (LM10, prereg_lm10.md).

Wraps `dc_arms.server_round` (module attribute, restored in `finally`) and calls `fedlora_dc.run_ref` unchanged. Before
each server step the wrapper computes, in float64 on CPU copies (the training tensors are never touched, no RNG is
drawn), the quantities of code/fl/SPEC.md section 6.1 from the reports the server step is about to aggregate:
  w_{k,l}  the weight server_round uses: pi_k / pi(R_l) (COVER, FedNova-clip), N_FRAC_k / N_FRAC(R_l) (FedAvg-n)
  c_{k,l}  fedlora.clip_reports factor min(1, kappa median_k |y_kl| / |y_kl|); 1.0 for FedAvg-n and unclipped arms
  C_k      concat_l w_{k,l} c_{k,l} rep_{k,l} (rep = the report y, or the raw delta for FedAvg-n)
  Delta    sum_k C_k;   s_k = <C_k, Delta> / |Delta|^2   (reporters' shares sum to 1)
The common factor -lr tau_eff of the non-naive arms is dropped, as in SPEC 6.1. Rows get the key "inf" (one dict per
round: t, n_rep, s[5] (null for non-reporters), w[5] (mean over the client's layers), c[5] (min over layers), dnorm
= |Delta|) and "exclude" (None or the excluded client).

--exclude K sets FL.AVAIL[K] = 0 for the run (restored in `finally`). run_ref draws present = rng.random((T,K)) < AVAIL,
so every random draw (presence, crashes, fractions, U, sketch, A) is unchanged and only client K's presence changes.

DQ/DFC arms (st is not None) are not supported. CLI = fedlora_dc.py run, plus --exclude K:
  python code/lm/fedlora_inf.py run --stage tune --arms COVER-rtr2-r0-clip --worlds QX --seeds 190 --hps 1.0,0.5 --T 40 --tag lm10
"""
import os
import sys
import json
import argparse
import subprocess
import numpy as np
import torch

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, HERE)
import fedlora as FL                                   # noqa: E402
import dc_arms as DC                                   # noqa: E402
import fedlora_dc as FD                                # noqa: E402

K = FL.K


def _flat64(ts):
    """three tensors -> one float64 CPU vector"""
    return torch.cat([t.detach().reshape(-1).double().cpu() for t in ts])


def influence(arm, reps, raws, pi=None, n_frac=None, kappa=None):
    """Influence of one server round (SPEC 6.1). arm needs .naive and .clip; reps/raws: {k: {l: [3 tensors]}}.
    Returns dict: n_rep, s (list of K, None for non-reporters), w, c, dnorm, num (K inner products), d2 (|Delta|^2),
    delta_l ({l: Delta_l float64}, used by check_inf only).
    pi, n_frac, kappa default to FL.PI, FL.N_FRAC (read now: setup_world changes it), FL.CLIP_KAPPA."""
    pi = FL.PI if pi is None else pi
    n_frac = FL.N_FRAC if n_frac is None else n_frac
    kappa = FL.CLIP_KAPPA if kappa is None else kappa
    src = raws if arm.naive else reps
    layers = sorted({l for k in src for l in src[k]})
    wsum, wcnt, cmin = np.zeros(K), np.zeros(K), np.ones(K)
    contrib = {}                                              # (k, l) -> float64 vector w c rep
    dl = {}                                                   # l -> Delta_l
    reporters = set()
    for l in layers:
        ks = [k for k in src if l in src[k]]
        if not ks:
            continue
        base = n_frac if arm.naive else pi
        w = np.asarray(base, float)[ks] / float(np.asarray(base, float)[ks].sum())
        ys = [_flat64(src[k][l]) for k in ks]
        if arm.clip and not arm.naive:
            norms = [float((y ** 2).sum()) ** 0.5 for y in ys]
            cap = kappa * float(np.median(norms))
            c = [min(1.0, cap / max(n, 1e-30)) for n in norms]
        else:
            c = [1.0] * len(ks)
        tot = torch.zeros_like(ys[0])
        for k, wi, ci, y in zip(ks, w, c, ys):
            v = float(wi) * float(ci) * y
            contrib[(k, l)] = v
            tot = tot + v
            wsum[k] += float(wi)
            wcnt[k] += 1
            cmin[k] = min(cmin[k], float(ci))
            reporters.add(k)
        dl[l] = tot
    d2 = float(sum((v ** 2).sum() for v in dl.values()))
    num = np.zeros(K)
    for (k, l), v in contrib.items():
        num[k] += float((v * dl[l]).sum())
    s = [None] * K
    if d2 > 0:
        for k in reporters:
            s[k] = float(num[k] / d2)
    return dict(n_rep=len(reporters), s=s,
                w=[float(wsum[k] / wcnt[k]) if wcnt[k] else None for k in range(K)],
                c=[float(cmin[k]) if wcnt[k] else None for k in range(K)],
                dnorm=d2 ** 0.5, num=num.tolist(), d2=d2, delta_l=dl)


class Ledger:
    """Context manager: replaces dc_arms.server_round by the wrapper (restored on exit) and collects the per-round
    influence records. probe(t, info, theta_before, theta_after, lr, tau_eff, arm) is an optional test callback; with a
    probe the wrapper also clones theta before the step (CPU, float64)."""

    def __init__(self, probe=None):
        self.log, self.probe, self._orig = [], probe, None

    def __enter__(self):
        self._orig = DC.server_round
        orig, led = self._orig, self

        def wrapped(arm, st, theta, buf, reps, zs, s2s, lr, t, hp, tau_eff, raws=None):
            if st is not None:
                raise NotImplementedError("fedlora_inf: DQ/DFC arms (st is not None) are not supported")
            info = influence(arm, reps, raws)
            before = None
            if led.probe is not None:
                before = [[v.detach().double().cpu().clone() for v in th] for th in theta]
            out = orig(arm, st, theta, buf, reps, zs, s2s, lr, t, hp, tau_eff, raws=raws)
            if led.probe is not None:
                after = [[v.detach().double().cpu() for v in th] for th in theta]
                led.probe(t, info, before, after, lr, tau_eff, arm, reps, raws)
            led.log.append(dict(t=t, n_rep=info["n_rep"], s=info["s"], w=info["w"], c=info["c"], dnorm=info["dnorm"]))
            return out
        DC.server_round = wrapped
        return self

    def __exit__(self, *exc):
        DC.server_round = self._orig
        return False


def run_inf(fed, pools, world, arm_name, seed, hp, T, lr0, decay, exclude=None, probe=None, **kw):
    """fedlora_dc.run_ref with the influence ledger (and optionally client `exclude` absent). Returns the two rows."""
    saved = FL.AVAIL
    if exclude is not None:
        av = np.array(saved, dtype=float).copy()
        av[exclude] = 0.0
        FL.AVAIL = av
    led = Ledger(probe)
    try:
        with led:
            rows = FD.run_ref(fed, pools, world, arm_name, seed, hp, T, lr0, decay, **kw)
    finally:
        FL.AVAIL = saved
    for r in rows:
        r["inf"] = led.log
        r["exclude"] = exclude
    return rows


def done_keys(tag):
    ks = set()
    for f in os.listdir(FL.RES) if os.path.isdir(FL.RES) else []:
        if f.startswith(tag + "_w") and f.endswith(".jsonl"):
            for line in open(os.path.join(FL.RES, f)):
                r = json.loads(line)
                ks.add((FL.key((r["world"], r["arm"], r["seed"], tuple(r["hp"]))), r.get("exclude")))
    return ks


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("cmd", choices=["run"])
    ap.add_argument("--stage", choices=["tune", "eval"], default="tune")
    ap.add_argument("--arms", nargs="+", default=["COVER-clip"])
    ap.add_argument("--worlds", nargs="+", default=["QX"])
    ap.add_argument("--seeds", nargs="+", type=int, default=[100])
    ap.add_argument("--hps", nargs="+", default=None)
    ap.add_argument("--lr0", type=float, default=FL.CFG["lr0"])
    ap.add_argument("--T", type=int, default=FL.CFG["T"])
    ap.add_argument("--decay", type=float, default=FL.CFG["decay"])
    ap.add_argument("--tag", default="lm10")
    ap.add_argument("--tune_tag", default=None)
    ap.add_argument("--hp_arm", default=None)
    ap.add_argument("--sketch", choices=["all", "reach"], default="all")
    ap.add_argument("--node", default="")
    ap.add_argument("--exclude", type=int, default=None, help="client that never trains or reports (LOO)")
    ap.add_argument("--workers", type=int, default=1)
    ap.add_argument("--worker", type=int, default=-1)
    args = ap.parse_args()
    FD.check_frozen()
    os.makedirs(FL.RES, exist_ok=True)
    if args.worker < 0 and args.workers > 1:
        ps = [subprocess.Popen([sys.executable, __file__] + sys.argv[1:] + ["--worker", str(i)])
              for i in range(args.workers)]
        sys.exit(max(p.wait() for p in ps))
    pools = FL.load_pools()
    wid, nw = max(args.worker, 0), args.workers
    done = done_keys(args.tag)
    out = open(os.path.join(FL.RES, f"{args.tag}_w{args.node}{wid}.jsonl"), "a")
    J = [j for i, j in enumerate(FD.jobs(args)) if i % nw == wid and (FL.key(j), args.exclude) not in done]
    fed = FL.Fed()
    for (w, a, sd, hp) in J:
        rows = run_inf(fed, pools, w, a, sd, hp, args.T, args.lr0, args.decay, exclude=args.exclude, sketch=args.sketch)
        for r in rows:
            out.write(json.dumps(r) + "\n")
        out.flush()
        p, q = rows
        s0 = [e["s"][0] for e in p["inf"] if e["s"][0] is not None]
        print(f"[w{wid}] {w} {a} seed {sd} hp {hp} exclude {args.exclude}: plain {p['xent']:.4f} PP2 {q['xent']:.4f}  "
              f"{p.get('secs', 0):.0f}s  mean s0 {np.mean(s0) if s0 else float('nan'):.3f}", flush=True)


if __name__ == "__main__":
    main()
