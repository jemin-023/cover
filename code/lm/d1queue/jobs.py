"""jobs.py - job list of the d1 GPT-2 queue (2026-12-11), in priority order. Used by queue.sh; also a status tool.

  python code/lm/d1queue/jobs.py status          one line per job: done / failures / pending
  python code/lm/d1queue/jobs.py next            "<id>\t<timeout s>\t<command>" of the next job to run (exit 1: nothing left)
  python code/lm/d1queue/jobs.py fail <id>       record one failure of <id> (persisted in $QRES/failures.json)
  python code/lm/d1queue/jobs.py fsync           fsync every jsonl in $QRES (after each job)

A job is done when every result key it should produce is in its jsonl (read fresh every time, so a restart after a power
cut resumes exactly where the rows end; the runners skip finished keys too, so nothing is written twice). A failed job is
retried once, after every other job has had its first attempt (jobs with 0 failures always come first). One job = one
seed of an item (all arms x scenarios of that seed in one process, so the sketch is shared and a cancelled queue leaves
complete paired seeds).
"""
import json
import os
import sys

LM = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
QRES = os.environ.get("QRES", os.path.join(LM, "..", "results", "lm", "d1queue_2026-12-11"))
PY = os.environ.get("QPY", "python")
QRUN = [PY, os.path.join(LM, "d1queue", "qrun.py")]
SAFE2 = "COVER-rtr2-r0-clip"


def keys_dropout(seed, scens, arms):
    return [(s, a + suf, seed) for s in scens for a in arms for suf in ("", "+PP2")]


JOBS = []
# 1. LM12-E bf16 device check (prereg code/results/lm/prereg_lm12.md, LM12-E; d1 A400), seed-major, 1 run per job
for sd in (238, 239, 240):
    for arm, hp in ((SAFE2, "1.0,0.5"), ("FedNova-clip", "0.3,0.5")):
        JOBS.append(dict(id=f"E_{arm}_{sd}", item=1, timeout=5400, file="lm12e_wD0.jsonl", kind="inf",
                         keys=[("X", arm, sd)],
                         cmd=QRUN + [os.path.join(LM, "fedlora_inf.py"), "run", "--T", "40", "--stage", "tune", "--tag", "lm12e",
                                     "--worlds", "X", "--node", "D", "--hps", hp, "--arms", arm, "--seeds", str(sd)]))
# 2. D2 COVER+PW on GPT-2 (research/d2/2026-12-11_dropout/prereg_pw_gpt2.md), seeds 604-623, 4 runs per job
PW_ARMS = [SAFE2, SAFE2 + "~pw"]
for sd in range(604, 624):
    JOBS.append(dict(id=f"PW_{sd}", item=2, timeout=4 * 3600, file="pwg_wD.jsonl", kind="dropout",
                     keys=keys_dropout(sd, ["X~CH", "X"], PW_ARMS),
                     cmd=QRUN + [os.path.join(LM, "fedlora_dropout.py"), "run", "--plan", "pw", "--arms"] + PW_ARMS +
                     ["--seeds", str(sd), "--tag", "pwg", "--node", "D"]))
# 3. D3 COVER+AG attack probe (research/d3/2026-12-11_influence/prereg_ag_gpt2.md), seeds 281-284, 6 runs per job
AG_ARMS = [SAFE2, SAFE2 + "~ag"]
for sd in range(281, 285):
    JOBS.append(dict(id=f"AG_{sd}", item=3, timeout=6 * 3600, file="agg_wD.jsonl", kind="dropout",
                     keys=keys_dropout(sd, ["X~ipm", "X", "X~flip"], AG_ARMS),
                     cmd=QRUN + [os.path.join(LM, "fedlora_attack.py"), "run", "--seeds", str(sd), "--tag", "agg", "--node", "D"]))
# 4. Filler: D2 second block, seeds 624-649 (same prereg, block B, analysed separately and pooled as stated there)
for sd in range(624, 650):
    JOBS.append(dict(id=f"PWB_{sd}", item=4, timeout=4 * 3600, file="pwg_wD.jsonl", kind="dropout",
                     keys=keys_dropout(sd, ["X~CH", "X"], PW_ARMS),
                     cmd=QRUN + [os.path.join(LM, "fedlora_dropout.py"), "run", "--plan", "pw", "--arms"] + PW_ARMS +
                     ["--seeds", str(sd), "--tag", "pwg", "--node", "D"]))

if os.environ.get("QSMOKE"):   # smoke test of the whole path: one tiny job per item (T = 5, used seed 100)
    sm = []
    for j in (JOBS[0], JOBS[6], JOBS[26]):
        c = [x for x in j["cmd"]]
        if "--T" in c:
            c[c.index("--T") + 1] = "5"
        else:
            c += ["--T", "5"]
        c[c.index("--seeds") + 1] = "100"
        sm.append(dict(j, id="SMOKE_" + j["id"].rsplit("_", 1)[0], cmd=c, timeout=1800,
                       keys=[tuple(k[:2]) + (100,) for k in j["keys"]]))
    JOBS = sm


def have(fname, kind):
    p = os.path.join(QRES, fname)
    out = set()
    if not os.path.exists(p):
        return out
    for line in open(p):
        try:
            r = json.loads(line)
        except json.JSONDecodeError:          # a torn last line after a power cut: ignored (the run is redone)
            continue
        if kind == "inf":
            out.add((r["world"], r["arm"], r["seed"]))
        else:
            out.add((r.get("scen", r["world"]), r["arm"], r["seed"]))
    return out


def failures():
    p = os.path.join(QRES, "failures.json")
    return json.load(open(p)) if os.path.exists(p) else {}


def is_done(j, cache):
    k = (j["file"], j["kind"])
    if k not in cache:
        cache[k] = have(*k)
    return all(tuple(x) in cache[k] for x in j["keys"])


def main():
    cmd = sys.argv[1]
    cache, fl = {}, failures()
    if cmd == "status":
        for j in JOBS:
            print(f"{j['id']:28s} item {j['item']}  {'DONE' if is_done(j, cache) else 'pending'}  failures {fl.get(j['id'], 0)}")
        print(f"done {sum(is_done(j, cache) for j in JOBS)}/{len(JOBS)} jobs")
    elif cmd == "next":
        todo = [j for j in JOBS if not is_done(j, cache)]
        for tier in (0, 1):
            for j in todo:
                if fl.get(j["id"], 0) == tier:
                    print(f"{j['id']}\t{j['timeout']}\t" + " ".join(j["cmd"]))
                    return
        sys.exit(1)
    elif cmd == "fail":
        fl[sys.argv[2]] = fl.get(sys.argv[2], 0) + 1
        p = os.path.join(QRES, "failures.json")
        with open(p + ".tmp", "w") as f:
            json.dump(fl, f)
            f.flush()
            os.fsync(f.fileno())
        os.replace(p + ".tmp", p)
    elif cmd == "fsync":                      # also cuts a torn last line (power cut mid-write) so appends stay valid
        for f in os.listdir(QRES):
            if f.endswith(".jsonl"):
                p = os.path.join(QRES, f)
                data = open(p, "rb").read()
                if data and not data.endswith(b"\n"):
                    keep = data[: data.rfind(b"\n") + 1]
                    with open(p, "r+b") as fh:
                        fh.truncate(len(keep))
                    print(f"cut torn tail of {f}: {len(data) - len(keep)} bytes", flush=True)
                fd = os.open(os.path.join(QRES, f), os.O_RDONLY)
                os.fsync(fd)
                os.close(fd)
        fd = os.open(QRES, os.O_RDONLY)
        os.fsync(fd)
        os.close(fd)


if __name__ == "__main__":
    main()
