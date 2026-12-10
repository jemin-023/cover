"""S4: predict the LM10 dominance ratios rho_k for COVER-clip in the FULL GPT-2 profile from the LM8 diagnostic
(diag_X130/X148.json: per round, per layer, reporters' report norms ynorm and clip factors clipf), using the
orthogonal approximation s_k ~ sum_l (w c |y|)^2 / sum_l sum_j (w c |y|)^2 (validated on the Compose recordings, S1).
Also: how the per-client step count sets |y| (|y_k| * steps ~ const => weight ~ 1/steps in saturated directions).
PREDICTION, world X (not QX), used seeds; LM10 itself is pending fetch."""
import json, numpy as np
for f in ("diag_X130", "diag_X148"):
    d = json.load(open(f"D:/iitb/code/results/lm/lm8dev/{f}.json"))
    S = np.zeros(5); Fq = 0.0; Sr = np.zeros(5); Fr = np.zeros(5); nr = np.zeros(5)
    disp = {k: [] for k in range(5)}; ynorm0 = {k: [] for k in range(5)}; cf = {k: [] for k in range(5)}
    for rd in d["rounds"]:
        steps = {c["k"]: c["steps"] for c in rd["clients"]}
        mag = np.zeros(5); rep = set()
        for ly in rd["layers"]:
            ks = ly["ks"]; w = 1.0 / len(ks)
            for k, y, c in zip(ks, ly["ynorm"], ly["clipf"]):
                mag[k] += (w * c * y) ** 2; rep.add(k)
                if ly["l"] < 10:      # lower layers
                    disp[k].append(rd["lr"] * steps[k] * y); ynorm0[k].append(y); cf[k].append(c)
        if not rep: continue
        s = mag / mag.sum(); n = len(rep)
        S += s; Fq += 1.0 / n
        for k in rep: Sr[k] += s[k]; Fr[k] += 1.0 / n; nr[k] += 1
    T = len(d["rounds"])
    print(f"{f} (arm {d['arm']}, F {d.get('xent_row')}):")
    print("  predicted rho_k (LM10 def., absent=0):", np.round(S / Fq, 3))
    print("  predicted pull_k (dashboard, reported rounds):", np.round(Sr / np.maximum(Fr, 1e-12), 3), " rounds reported", nr.astype(int))
    print("  lower layers: median |y_k|", [round(float(np.median(ynorm0[k])), 3) for k in range(5)],
          " median clip c_k", [round(float(np.median(cf[k])), 3) for k in range(5)])
    print("  lower layers: median raw displacement lr*steps*|y_k|", [round(float(np.median(disp[k])), 3) for k in range(5)],
          " (steps 40/20/10/2-3/1-2: |Delta| ~ independent of steps => FedNova weight ~ 1/steps)")
