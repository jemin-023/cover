"""D4 nested-rank smoke (prereg_d4_draft.md stage 1, DEV seeds 400-402; no claim from it). Resumable: skips finished keys.
Usage: python run_smoke.py OUT.jsonl world:arm:seed [...]"""
import json, os, sys, time
import torch
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import fedlora_d4 as D
FL = D.FL
out = sys.argv[1]
jobs = [j.split(":") for j in sys.argv[2:]]
done = set()
if os.path.exists(out):
    for l in open(out):
        r = json.loads(l); done.add((r["world"], r["arm"], r["seed"]))
fed = FL.Fed(dev="cuda", amp=True)
pools = FL.load_pools()
for w, arm, s in jobs:
    if (w, arm, int(s)) in done:
        continue
    t0 = time.time()
    r = D.run(fed, pools, w, arm, int(s), (1.0, 0.5), 40, 0.2, 20.0, eval_every=5)
    if r is None:
        r = dict(world=w, arm=arm, seed=int(s), nan=True)
    r["host"] = os.uname().nodename; r["gpu"] = torch.cuda.get_device_name()
    with open(out, "a") as f:
        f.write(json.dumps(r) + "\n")
    print(f"[{time.strftime('%F %T')}] {w} {arm} {s}: F={r.get('xent')} weak={r.get('weak')} ({time.time() - t0:.0f} s)", flush=True)
