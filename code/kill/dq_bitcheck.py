"""Bit-identity check for the DQ edit of dfc_smallnet.py (2026-11-23): run a fixed list of old arms and dump the full
result dicts. usage: python dq_bitcheck.py OUT.json ; compare two dumps with  python dq_bitcheck.py --cmp A.json B.json"""
import os, sys, json
os.environ.setdefault("OMP_NUM_THREADS", "1"); os.environ.setdefault("OPENBLAS_NUM_THREADS", "1")
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from multiprocessing import Pool
JOBS = [(w, a, s, ("mom", 0.3, 0.5)) for w in ("S2", "L") for s in (0,)
        for a in ("FedNova", "COVER", "EBDFC", "EBDFC-W-g0.5", "EBDFC-k0.4", "EBDFC-a10", "EBDFC-m0.4")]


def job(a):
    import dfc_smallnet as d
    return list(a[:3]), d._job(a)[1]


if __name__ == "__main__":
    if sys.argv[1] == "--cmp":
        A, B = json.load(open(sys.argv[2])), json.load(open(sys.argv[3]))
        bad = [x[0] for x, y in zip(A, B) if json.dumps(x, sort_keys=True) != json.dumps(y, sort_keys=True)]
        print("identical" if not bad and len(A) == len(B) else f"DIFFER: {bad}")
    else:
        with Pool(len(JOBS)) as p:
            json.dump(p.map(job, JOBS), open(sys.argv[1], "w"))
        print("done", len(JOBS))
