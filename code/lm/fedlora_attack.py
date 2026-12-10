"""fedlora_attack.py - COVER+AG attack probe on GPT-2 (research/d3/2026-12-11_influence/COVER_AG.md, prereg_ag_gpt2.md).
fedlora.py, fedlora_dc.py and dc_arms.py are imported unchanged (md5 checked by fedlora_dc.check_frozen); this file only
wraps dc_arms.server_round and fedlora.clip_reports for one run_ref call at a time.

World X (rho = 1). Attacker = client 4 (weakest device); it trains honestly, then replaces its report before the clip,
as in d3_smallnet.py:  X~flip  sign-flipped report (-y);  X~ipm  -(0.95 KAPPA med / |m|) m per layer, m = mean of the
honest reporters' reports, med = median honest report norm (passes the 2 x median clip; omniscient attacker);  X  honest.
Arm "COVER-rtr2-r0-clip~ag" = SAFE2 + anti-consensus guard after the clip, all layers concatenated, uniform pi weights:
guard(y_k, r_k) = y_k - (<y_k, r_k>/|r_k|^2) r_k if <y_k, r_k> < 0, r_k = sum_{j != k} y_j (scale-free, AG5).
GPT-2 deviation from the small net: the guard is off in round 0, because SAFE2's -r0 trust-region reference is the minimum
clipped report norm of round 0, read inside dc_arms.server_round after the clip, which a guard could set to 0.
  python code/lm/fedlora_attack.py check                        (CPU: guard identities AG1/AG2/AG4)
  python code/lm/fedlora_attack.py run --seeds 281 --tag agg --node D [--T 40]
"""
import os, sys, json, time, argparse
import numpy as np
import torch

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, HERE)
SAFE2 = "COVER-rtr2-r0-clip"
AG = SAFE2 + "~ag"
ATT = 4
SCENS = ["X~ipm", "X", "X~flip"]       # seed-major: per seed all scenarios x both arms
ARMS = [SAFE2, AG]


def dot(a, b):
    return sum(float((x.double() * y.double()).sum()) for la, lb in zip(a, b) for x, y in zip(la, lb))


def guard_all(Y):
    """Y: per client, list over layers of [3 tensors] (clipped). Returns guarded copies and fire flags."""
    D = [[sum(Y[i][l][j] for i in range(len(Y))) for j in range(3)] for l in range(len(Y[0]))]
    out, fired = [], []
    for y in Y:
        r = [[D[l][j] - y[l][j] for j in range(3)] for l in range(len(y))]
        ip, rr = dot(y, r), dot(r, r)
        if ip < 0 and rr > 0:
            c = ip / rr
            out.append([[y[l][j] - c * r[l][j] for j in range(3)] for l in range(len(y))])
            fired.append(1)
        else:
            out.append(y)
            fired.append(0)
    return out, fired


def install(FD):
    FL, DC = FD.FL, FD.DC
    orig_sr, orig_clip = DC.server_round, FL.clip_reports
    cur = {"attack": None, "ag": False, "pre": None, "fire": [0, 0, 0, 0]}   # fire: honest fired/pairs, att fired/pairs

    def norm(y):
        return sum(float((v.float() ** 2).sum()) for v in y) ** 0.5

    def server_round(arm, st, theta, buf, reps, *a, **kw):
        att = cur["attack"]
        if att and ATT in reps and len(reps) > 1:
            hon = [k for k in reps if k != ATT]
            if att == "flip":
                reps[ATT] = {l: [-v for v in vs] for l, vs in reps[ATT].items()}
            else:
                new = {}
                for l in reps[ATT]:
                    m = [sum(reps[k][l][j] for k in hon) / len(hon) for j in range(3)]
                    med, nm = float(np.median([norm(reps[k][l]) for k in hon])), norm(m)
                    new[l] = [-(0.95 * FL.CLIP_KAPPA * med / nm) * v for v in m] if nm > 0 else [torch.zeros_like(v) for v in m]
                reps[ATT] = new
        cur["pre"] = None
        if cur["ag"] and len(reps) > 1 and arm._tr_hist:          # guard off in round 0 (see docstring)
            ks = list(reps)
            Ls = [l for l in range(FL.L) if any(l in reps[k] for k in ks)]
            assert all(set(reps[k]) == set(Ls) for k in ks), "guard needs every reporter on every layer"
            Y = [[None] * len(Ls) for _ in ks]
            for i, l in enumerate(Ls):
                for c, y in enumerate(orig_clip([reps[k][l] for k in ks])):
                    Y[c][i] = y
            G, fired = guard_all(Y)
            for k, f in zip(ks, fired):
                cur["fire"][2 if k == ATT else 0] += f
                cur["fire"][3 if k == ATT else 1] += 1
            cur["pre"] = {l: [G[c][i] for c in range(len(ks))] for i, l in enumerate(Ls)}
        return orig_sr(arm, st, theta, buf, reps, *a, **kw)

    def clip_reports(ys):
        if cur["pre"] is None:
            return orig_clip(ys)
        lay = cur["order"].pop(0)                       # server_round clips layer by layer, ascending l, reps order
        return cur["pre"][lay]

    def server_round_ordered(arm, st, theta, buf, reps, *a, **kw):
        cur["order"] = [l for l in range(FL.L) if any(l in reps[k] for k in reps)]
        return server_round(arm, st, theta, buf, reps, *a, **kw)

    DC.server_round, FL.clip_reports = server_round_ordered, clip_reports

    def run(fed, pools, scen, arm, seed, T, **kw):
        cur["attack"] = scen.split("~")[1] if "~" in scen else None
        cur["ag"], cur["fire"] = arm == AG, [0, 0, 0, 0]
        try:
            rows = FD.run_ref(fed, pools, "X", SAFE2, seed, (1.0, 0.5), T, FL.CFG["lr0"], FL.CFG["decay"], **kw)
        finally:
            cur["attack"], cur["ag"], cur["pre"] = None, False, None
        for r in rows:
            r["arm"] = r["arm"].replace(SAFE2, arm)
            r["scen"], r["attacker"], r["fire"] = scen, ATT, list(cur["fire"])
        return rows
    return run


def check():
    g = torch.Generator().manual_seed(0)
    Y = [[[torch.randn(4, 3, generator=g) for _ in range(3)] for _ in range(2)] for _ in range(4)]
    r0 = [[sum(Y[i][l][j] for i in range(1, 4)) for j in range(3)] for l in range(2)]
    Y[0] = [[-0.7 * v for v in la] for la in r0]                 # IPM-like report of client 0
    G, fired = guard_all(Y)
    ok = fired[0] == 1 and abs(dot(G[0], r0)) < 1e-6 and max(abs(float(v.abs().max())) for la in G[0] for v in la) < 1e-6  # AG4
    for y, gy in zip(Y, G):
        ok &= dot(gy, gy) <= dot(y, y) + 1e-9                                                                             # AG2
    print(json.dumps(dict(check="guard", fired=fired, ok=bool(ok))), flush=True)
    return ok


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("cmd", choices=["check", "run"])
    ap.add_argument("--seeds", nargs="+", type=int, default=[281])
    ap.add_argument("--scens", nargs="+", default=SCENS, choices=SCENS)
    ap.add_argument("--arms", nargs="+", default=ARMS, choices=ARMS)
    ap.add_argument("--T", type=int, default=40)
    ap.add_argument("--tag", default="agg")
    ap.add_argument("--node", default="D")
    args = ap.parse_args()
    if args.cmd == "check":
        sys.exit(0 if check() else 1)
    import fedlora_dc as FD
    FD.check_frozen()
    FL = FD.FL
    run = install(FD)
    pools = FL.load_pools()
    os.makedirs(FL.RES, exist_ok=True)
    path = os.path.join(FL.RES, f"{args.tag}_w{args.node}.jsonl")
    done = set()
    if os.path.exists(path):
        for line in open(path):
            r = json.loads(line)
            done.add((r["scen"], r["arm"], r["seed"]))
    jobs = [(s, a, sd) for sd in args.seeds for s in args.scens for a in args.arms if (s, a, sd) not in done]
    print(f"{len(jobs)} jobs", flush=True)
    fed = FL.Fed()
    cur_seed, restore = None, None
    with open(path, "a") as out:
        for (s, a, sd) in jobs:
            if sd != cur_seed:                         # one sketch per seed, replayed in every scenario and arm (pairing)
                if restore is not None:
                    restore()
                _, restore = FD.fix_sketch(fed, FL.make_world(pools, 1.0, sd)[0], sd)
                cur_seed = sd
            t0 = time.time()
            rows = run(fed, pools, s, a, sd, args.T)
            for r in rows:
                r["secs_job"] = round(time.time() - t0, 1)
                out.write(json.dumps(r) + "\n")
            out.flush()
            os.fsync(out.fileno())
            p, q = rows
            print(f"{s} {a} seed {sd}: plain {p['xent']:.4f} PP2 {q['xent']:.4f} fire {p['fire']} {time.time() - t0:.0f}s",
                  flush=True)


if __name__ == "__main__":
    main()
