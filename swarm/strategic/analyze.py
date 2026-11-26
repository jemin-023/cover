"""analyze.py OUTDIR -> tables: attacker effective weight (low block), F_pi and F_-a ratios vs the arm's honest run,
gate flag rates; honest cost of each defence.  Seeds: 8200 (tuned) and 8210 (out-of-sample)."""
import sys, json, collections
out = sys.argv[1]
R = [json.loads(l) for l in open(f"{out}/eval.jsonl")]
T = [json.loads(l) for l in open(f"{out}/tune8200.jsonl")]
ARMS = ["COVER", "COVER-CLIP", "DC", "DC-GATE", "DC-SAFE", "DC-DQ", "DC-DQC2", "DC-DQ-GATE", "DC-DQ-SAFE"]
ATT = ["none", "nlie", "nslie", "scale5", "step1", "rate", "ybias", "zbias", "zfree", "fake3", "fakes1", "fakes3", "uniq4"]
D = {(r["world"], r["arm"], r["attacker"], r["attack"], r["seed"]): r for r in R}
print("tuned points (8200):", " ".join(f'{t["world"]}/{t["arm"]}:({t["es"]},{t["be"]}){"E" if t["edge"] else ""}' for t in T))
ab = {"COVER": "COV", "COVER-CLIP": "CCLIP", "DC": "DC", "DC-GATE": "DCgate", "DC-SAFE": "DCsafe", "DC-DQ": "DQ",
      "DC-DQC2": "DQc2", "DC-DQ-GATE": "DQgate", "DC-DQ-SAFE": "DQsafe"}
for seed in (8200, 8210):
    for w in ("X", "H", "S1"):
        print(f"\n=== world {w}, seed {seed}: honest F_pi per arm (x COVER) ===")
        base = D[(w, "COVER", 0, "none", seed)]["F"]
        print("  " + "  ".join(f'{ab[a]} {D[(w, a, 0, "none", seed)]["F"]:.5f} ({D[(w, a, 0, "none", seed)]["F"]/base:.2f})' for a in ARMS))
        for ai in (0, 3):
            for key, lab in (("om", "attacker effective weight om_low (pi = .2)"), ("F", "F_pi / honest F_pi (same arm)"),
                             ("Fh", "F_-a (honest-only objective) / honest")):
                print(f"-- attacker {ai}: {lab}")
                print("  attack  " + "".join(f"{ab[a]:>8}" for a in ARMS))
                for att in ATT:
                    row = []
                    for a in ARMS:
                        r = D.get((w, a, ai, att, seed)); h = D.get((w, a, ai, "none", seed))
                        if r is None:
                            row.append("     -  "); continue
                        v = r["om"]["low"] if key == "om" else r[key] / h[key]
                        row.append(f"{v:8.3f}")
                    print(f"  {att:7s}" + "".join(row))
            print(f"-- attacker {ai}: gate flags, attacker fy/fc (honest max fy/fc) for DC-GATE; DC ledger C att/hon_max")
            for att in ATT:
                g = D.get((w, "DC-GATE", ai, att, seed)); d = D.get((w, "DC", ai, att, seed))
                print(f"  {att:7s} gate fy {g['flags'].get('fy',0):.2f} fc {g['flags'].get('fc',0):.2f} "
                      f"(hon {g['flags_hon'].get('fy_hon',0):.2f}/{g['flags_hon'].get('fc_hon',0):.2f})   "
                      f"DC ledger C {d['C']['att']:.2f}/{d['C']['hon_max']:.2f}  M {d['M']['att']:.3f}/{d['M']['hon_max']:.3f}  "
                      f"W {d['W']['att']:.3f}/{d['W']['hon_max']:.3f}")
