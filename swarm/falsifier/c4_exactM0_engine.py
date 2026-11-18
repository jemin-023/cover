"""cross-check of MY exact-M0 MC against prover-3's pp_engine.build(lin=False), one build per eta_t (40 builds).
Usage: c4_exactM0_engine.py <inst> <arm COVER|top> <eta_s> <beta>"""
import sys, os
import numpy as np
H = os.path.dirname(os.path.abspath(__file__)); sys.path.insert(0, os.path.join(H, "../prover-3"))
from m0_exact import Inst, with_eta
from pp_engine import Layout, build, rule_code
from check_C4_mc import get_instance
name, arm, es, be = sys.argv[1], sys.argv[2], float(sys.argv[3]), float(sys.argv[4])
inst0, STT, lr0, _ = get_instance(name)
inst = Inst(inst0.H, inst0.th, inst0.Sig, inst0.pi, inst0.p, inst0.q, inst0.s, inst0.weak, inst0.groups, 0.2, es, be)
lay = Layout(inst, [])
alloc = {"COVER": "cover", "top": "top"}[arm]
d, nx, nT = inst.d, lay.nx, lay.nT
Tst = np.linalg.solve(inst.Hpi, np.hstack([inst.pi[k] * inst.H[k] for k in range(inst.K)]))
C = np.zeros((d, nx + nT)); C[:, :d] = np.eye(d); C[:, nx:] = -Tst
Sxx = np.zeros((nx, nx)); SxT = np.zeros((nx, nT)); vals = []
for t in range(41):
    S = np.block([[Sxx, SxT], [SxT.T, STT]])
    if t in (25, 30, 35, 40): vals.append(0.5 * np.trace(inst.Hpi @ C @ S @ C.T))
    if t == 40: break
    j = with_eta(inst, lr0 / (1 + t / 20))
    o = build(j, rule_code(j, lay), lay, alloc, lin=False, STT_list=[STT], rho=0.703546)
    rhs = (o["EAAT"] @ SxT.reshape(-1)).reshape(nx, nx)
    Sxx = (o["EAA"] @ Sxx.reshape(-1)).reshape(nx, nx) + rhs + rhs.T + o["Q"][0] + o["EN"]
    SxT = o["EA"] @ SxT + o["EAT"] @ STT; Sxx = 0.5 * (Sxx + Sxx.T)
print(f"engine exact M0 {name} {arm} ({es},{be}): {np.mean(vals):.6f}", flush=True)
