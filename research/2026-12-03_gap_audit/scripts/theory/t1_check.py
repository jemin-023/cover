"""Check 08 T1 numbers on the GPT-2 law (constants copied from code/lm/fedlora.py), and plug in the measured
GPT-2 phi_emp (code/results/lm/curvature_X_seed100.jsonl). Also: T1 with client-specific Hessians (A1 violated)."""
import json, numpy as np
TAU = np.array([40, 20, 10, 4, 2]); AVAIL = np.array([1.0, .9, .8, .6, .5]); MIDDROP = np.array([0, .05, .1, .3, .3])
LOWEST = [0, 0, 0, 10, 10]; K = 5; PI = np.full(K, .2)
def macs(full, seq=128, d=768, vocab=50257, k=2, L=12, R=8):
    lin = 12*d*d; fl = lin + 2*seq*d + R*(3*d+d+d+d+d+4*d); bl = lin + 4*seq*d + 2*R*(3*d+d+d+d+d+4*d)
    fwd = L*fl + d*vocab; return fwd + d*vocab + (L if full else k)*bl
C = macs(False)/macs(True); print(f"C_RATIO (analytic MACs) = {C:.4f}")
rng = np.random.default_rng(1)
N = 400000
def draw_steps(arm):
    pres = rng.random((N, K)) < AVAIL; drop = rng.random((N, K)) < MIDDROP; frac = rng.random((N, K)); U = rng.random((N, K))
    s = np.tile(TAU, (N, 1)).astype(float)
    if arm == "COVER":
        for k in (3, 4): s[:, k] = np.floor(C*TAU[k] + U[:, k])
    a = np.where(drop, np.floor(frac*s), s); a = np.where(pres, a, 0).astype(int)
    return a
def phi(a, x): return np.where(a > 0, (1-(1-x)**np.maximum(a, 1))/(np.maximum(a, 1)*x), 0.0)
for arm in ("COVER", "FedNova(top-only)"):
    a = draw_steps("COVER" if arm == "COVER" else "FN")
    R = a > 0; piR = (R*PI).sum(1)
    nu = np.where(R, PI/np.where(piR > 0, piR, 1)[:, None], 0).mean(0)
    print(f"\n[{arm}] nu = {np.round(nu,3)}  sum nu = {nu.sum():.4f}   (doc 08: .298 .256 .217 .136 .093)")
    for x in (0.12,):
        ph = np.array([phi(a[R[:, k], k], x).mean() for k in range(K)])
        om = nu*ph/np.sum(nu*ph)
        print(f"  x=eta*h={x}: phibar = {np.round(ph,2)}  omega = {np.round(om,2)}   (doc: phibar .21 .40 .62 .91 .98; omega .12 .20 .26 .24 .18)")
# measured GPT-2 phi_emp (start, round-0 lr; mid point too)
recs = [json.loads(l) for l in open(r"D:/iitb/code/results/lm/curvature_X_seed100.jsonl")]
a = draw_steps("FN"); R = a > 0; piR = (R*PI).sum(1)
nu = np.where(R, PI/np.where(piR > 0, piR, 1)[:, None], 0).mean(0)
for pt in ("start", "mid"):
    for tag in ("r0", "r20"):
        ph = np.array([[r[f"phi_emp_{tag}"] for r in recs if r["point"] == pt and r["client"] == k][0] for k in range(K)])
        lrh = np.array([[r["lr0"]*r["h_g"]*(1 if tag == "r0" else .5) for r in recs if r["point"] == pt and r["client"] == k][0] for k in range(K)])
        om = nu*ph/np.sum(nu*ph)
        print(f"GPT-2 {pt:5s} {tag}: phi_emp={np.round(ph,3)} lr*h_g={np.round(lrh,2)}  ->'phenomenological' omega (FedNova law) = {np.round(om,3)}")
print("  (T1 premise 0<eta*h<2 violated wherever lr*h_g > 2; negative phi_emp has no T1 meaning)")
# T1 with client-specific curvature: 1-D quadratic clients F_k = h_k/2 (x - t_k)^2, FedNova-uniform, mean dynamics
print("\n[T1 with heterogeneous h_k (A1 violated), noiseless mean recursion, GPT-2 participation/step law, eta=0.02]")
t = np.array([1.0, -0.5, 0.3, 2.0, -1.5]); eta = 0.02
a = draw_steps("COVER")[:20000]
for hk in (np.full(5, 3.0), np.array([3, 3, 3, 3, 3.])*np.array([.5, .75, 1, 1.5, 2]), np.array([.25, 4.3, 7.1, 69, 56])):
    # exact mean fixed point: sum_k E[1{k in R} pi_k/pi(R) phi_{a_k}(eta h_k) h_k] (x - t_k) = 0
    R = a > 0; piR = (R*PI).sum(1)
    w = np.zeros(K)
    for k in range(K):
        x = eta*hk[k]
        w[k] = np.mean(np.where(R[:, k], PI[k]/np.where(piR > 0, piR, 1)*phi(a[:, k], x), 0))*hk[k]
    xstar_true = (w*t).sum()/w.sum()
    hbar = hk.mean(); nuk = np.where(R, PI/np.where(piR > 0, piR, 1)[:, None], 0).mean(0)
    ph = np.array([phi(a[R[:, k], k], eta*hbar).mean() for k in range(K)])
    om = nuk*ph/np.sum(nuk*ph)
    stable = np.all(eta*hk < 2)
    print(f" h_k={hk}: true weights {np.round(w/w.sum(),3)}; T1(common h=mean) {np.round(om,3)}; x* true {xstar_true:.3f} vs T1 {(om*t).sum():.3f}; argmin F_pi {(hk*t).sum()/hk.sum():.3f}; eta*h<2: {stable}")
