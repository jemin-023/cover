"""run.py — dev M0 campaign for 02_math/11 (seeds 8100-8199).  Every arm is tuned over the same (eta_s, beta) grid on
tuning worlds/noise (world seed 8110, run seed 8101, S_TUNE samples); the best point is re-run on fresh worlds and
noise (world seed 8111, run seed 8102, S_EVAL samples), which is the number reported.
usage: python run.py <part> [nproc]     part in {main, deadline, smoke}"""
import os
for v in ("OMP_NUM_THREADS", "MKL_NUM_THREADS", "OPENBLAS_NUM_THREADS", "XLA_FLAGS_THREADS"):
    os.environ[v] = "1"
import sys
import json
import time
from multiprocessing import Pool
import numpy as np
import asim
from asim import World

GRID = [(es, be) for be in (0.0, 0.5, 0.8) for es in (0.01, 0.02, 0.035, 0.05, 0.075, 0.1, 0.15, 0.2, 0.3, 0.5,
                                                       0.75, 1.0)]
S_TUNE, S_EVAL = 600, 2000
WSEED_T, RSEED_T, WSEED_E, RSEED_E = 8110, 8101, 8111, 8102
HHET = {"X": 0.0, "H": 0.0, "S1": 0.0, "Xh": 0.5}


def world(wn, S, seed):
    return World(wn.rstrip("h") if wn.endswith("h") and wn != "H" else wn, S, seed, h=0.6, hhet=HHET[wn])


def run_one(args):
    wn, arm, es, be, S, wseed, rseed = args
    wd = world(wn, S, wseed)
    kw = dict(arm["kw"])
    if arm["mode"] == "sync":
        r = asim.run_sync(wd, es, be, rseed, **kw)
    else:
        r = asim.run_async(wd, es, be, rseed, **kw)
    return r


def arms_main():
    A = {"S-COVER": dict(mode="sync", kw=dict(dc=False)),
         "S-DC": dict(mode="sync", kw=dict(dc=True)),
         "S-DCq0": dict(mode="sync", kw=dict(dc=True, q0=0.0))}
    for rule in ("cover", "steps10"):
        A[f"A-pi-{rule}"] = dict(mode="async", kw=dict(rule=rule, w="pi"))
        A[f"A-ht-{rule}"] = dict(mode="async", kw=dict(rule=rule, w="ht"))
        A[f"A-DC-{rule}"] = dict(mode="async", kw=dict(rule=rule, w="pi", dc=True, group="grouped", aware=True))
        A[f"A-DCmix-{rule}"] = dict(mode="async", kw=dict(rule=rule, w="pi", dc=True, group="mixed", aware=True))
        A[f"A-DCq0-{rule}"] = dict(mode="async", kw=dict(rule=rule, w="pi", dc=True, group="grouped", q0=0.0))
        A[f"A-DCht-{rule}"] = dict(mode="async", kw=dict(rule=rule, w="ht", dc=True, group="grouped", q0=0.0))
        A[f"A-DCnaive-{rule}"] = dict(mode="async", kw=dict(rule=rule, w="pi", dc=True, group="grouped", aware=False))
    return A


def arms_deadline():
    A = {}
    for D in (0.5, 1.0, 2.0, 4.0):
        A[f"S-COVER-D{D}"] = dict(mode="sync", kw=dict(dc=False, D=D))
        A[f"S-fill-D{D}"] = dict(mode="sync", kw=dict(dc=False, D=D, fill=True))
        A[f"S-DCfill-D{D}"] = dict(mode="sync", kw=dict(dc=True, D=D, fill=True, q0=0.0))
    return A


def main():
    part = sys.argv[1]
    nproc = int(sys.argv[2]) if len(sys.argv) > 2 else 16
    if part == "smoke":
        A = arms_main()
        t0 = time.time()
        for name in ("S-COVER", "S-DC", "A-pi-steps10", "A-DC-steps10", "A-ht-cover", "A-DCmix-cover"):
            r = run_one(("X", A[name], 0.1, 0.5, 100, 8199, 8199))
            print(name, round(r["metric"], 5), r.get("flushes"), r.get("report_frac"), f"{time.time() - t0:.1f}s",
                  flush=True)
        return
    if part == "main":
        A = arms_main()
        jobs = [(wn, an) for wn in ("X", "H", "S1", "Xh") for an in A
                if not (an.startswith("A-DCnaive") and wn != "Xh")]
    else:
        A = arms_deadline()
        jobs = [(wn, an) for wn in ("X", "H") for an in A]
    out = os.path.join(asim.HERE, "out", f"{part}.jsonl")
    os.makedirs(os.path.dirname(out), exist_ok=True)
    done = set()
    if os.path.exists(out):
        for line in open(out):
            d = json.loads(line)
            done.add((d["world"], d["arm"]))
    with Pool(nproc) as pool:
        for wn, an in jobs:
            if (wn, an) in done:
                continue
            t0 = time.time()
            tasks = [(wn, A[an], es, be, S_TUNE, WSEED_T, RSEED_T) for es, be in GRID]
            res = pool.map(run_one, tasks)
            mets = [r["metric"] for r in res]
            ib = int(np.nanargmin(mets))
            es, be = GRID[ib]
            edge = es in (GRID[0][0], GRID[-1][0])
            ev = pool.map(run_one, [(wn, A[an], es, be, S_EVAL, WSEED_E, RSEED_E)])[0]
            d = dict(world=wn, arm=an, eta_s=es, beta=be, edge=edge, tune_metric=mets[ib], metric=ev["metric"],
                     se=ev["se"], curve=ev["curve"], flushes=ev.get("flushes"), report_frac=ev.get("report_frac"),
                     secs=round(time.time() - t0, 1))
            with open(out, "a") as fh:
                fh.write(json.dumps(d) + "\n")
            print(wn, an, f"{ev['metric']:.5f} ±{ev['se']:.5f}", (es, be), "EDGE" if edge else "",
                  f"{d['secs']}s", flush=True)


if __name__ == "__main__":
    main()
