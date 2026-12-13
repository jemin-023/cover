"""CPU dry-run rows for analyze_sa_gpt2.py: tiny world (lm13_run.tiny_world), T = 5, dev seeds 100-101, small candidate counts."""
import json, os, sys
sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)), "..", "..", "..", "..", "code", "lm"))
import torch
import d10_run as D
import lm13_run as M13
import fedlora as FL
torch.set_num_threads(4)
D.ATT_ROUNDS, D.N_MEM, D.N_NON, D.N_BMEM, D.N_G = (0, 4), 4, 4, 2, 6
fed = FL.Fed(dev="cpu", amp=False, compile_model=False)
undo, pools = M13.tiny_world(fed)
out = open(sys.argv[1], "w")
for sd in (100, 101):
    for arm, hp in (("COVER-rtr2-r0-clip", (1.0, 0.5)), ("FedAvg-n", (1.0, 0.0)), ("COVER-SA", (1.0, 0.5))):
        rows = D.run_one(fed, pools, "X", arm, sd, hp, 5, 0.2, 20.0, attack=arm != "COVER-SA")
        if arm == "COVER-SA":
            rows[0]["sa"]["overlap"] = [1.0] * 36          # tiny world replaces the sketch by a no-op: placeholder for the schema
        for r in rows:
            out.write(json.dumps(r) + "\n")
        out.flush()
        print(arm, sd, rows[0]["xent"], flush=True)
undo()
