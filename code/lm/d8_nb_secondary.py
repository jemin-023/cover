"""d8_nb_secondary.py - [exploratory, secondary in prereg_nr_gpt2.md] gate decisions with a cheaper probe: recompute R from the saved
Gram matrices d8gram_<world>_<seed>.npy using only the first m of the 16 minibatches per client (m = 8, 4; halves m/2 + m/2).
usage: python code/lm/d8_nb_secondary.py <dir with d8gram_*.npy>"""
import glob
import os
import sys
import numpy as np

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import d8_run as D8     # noqa: E402

K, NB = 5, 16
d = sys.argv[1]
res = {}
for f in sorted(glob.glob(os.path.join(d, "d8gram_*.npy"))):
    _, w, s = os.path.basename(f)[:-4].split("_")
    g = np.load(f)
    for m in (16, 8, 4):
        idx = [k * NB + i for k in range(K) for i in range(m)]
        st = D8.stats_from_gram(g[:, idx][:, :, idx], K, m)
        res.setdefault((w, m), []).append((int(s), st["R"]))
for (w, m), v in sorted(res.items()):
    R = np.array([x[1] for x in v])
    print(f"{w:3s} nb {m:2d}: n {len(R):3d} R min {R.min():.3f} median {np.median(R):.3f} max {R.max():.3f}  open (R > 1) {int((R > 1).sum())}/{len(R)}")
