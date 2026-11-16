"""prover-3 check for claim A2.M0: exact closed forms vs literal Monte Carlo, >= 3 regimes incl. extreme corners.
Run: swarm/venv/bin/python swarm/prover-3/check_A2.py  (output -> swarm/prover-3/A2M0_check_output.txt)"""
import sys, os, time
import numpy as np
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from instances import make, GPT2
from m0_exact import exact, lin_closed_form
from m0_mc import simulate

OUT = os.path.join(os.path.dirname(os.path.abspath(__file__)), "A2M0_check_output.txt")
lines = []


def log(s):
    print(s, flush=True)
    lines.append(s)


corner = dict(GPT2, p=[0.7, .9, .8, .6, .5], q=[0.2, .05, .1, .6, .6])
REGIMES = [
    # name, instance kwargs, arms (arm, kwargs), MC kwargs
    ("R1 d=1+1 het H, coupling, plain step, Gaussian", dict(seed=1001, eta=0.02),
     [("cover", {}), ("top", {})], dict(noise="gauss")),
    ("R2 d=2+2 het H, anisotropic Sig, heavy ball (0.3,0.5), uniform noise", dict(seed=1002, dT=2, dB=2, aniso=True,
     eta=0.015, eta_s=0.3, beta=0.5), [("cover", {}), ("top", {}), ("mix", dict(rho=0.35))], dict(noise="unif")),
    ("R3 corner: client0 absent/crashing (empty blocks), q_weak=.6, rho=.3, beta=.9, eta_s=.1, big drift",
     dict(seed=1003, eta=0.04, eta_s=0.1, beta=0.9, base=corner, hi=3.0), [("cover", dict(rho=0.3)), ("top", {}),
     ("ts", dict(rho=0.3, lam=0.5))], dict(noise="gauss")),
    ("R4 near-unstable plain step (alpha*lmax ~ 1.7), d=1+1", dict(seed=1004, eta=0.05, hi=2.2, lo=1.0),
     [("cover", {}), ("top", {})], dict(noise="gauss")),
]

if __name__ == "__main__":
    log("A2.M0 check: exact stationary E[F_pi - F*] (m0_exact.exact) vs literal MC (m0_mc.simulate)")
    log("columns: arm | rho(E A(x)A) | exact bias2 | exact var | exact total | MC total +- se | z | max|mu-thbar_formula|")
    zs = []
    for name, ik, arms, mk in REGIMES:
        inst = make(**ik)
        log(f"\n{name}: tau_eff={inst.tau:.1f} alpha={inst.alpha:.4f} eta={inst.eta} (eta_s,beta)=({inst.eta_s},{inst.beta})"
            f" lambda(Hpi)={np.round(np.linalg.eigvalsh(inst.Hpi), 3)}")
        for arm, kw in arms:
            t = time.time()
            ex = exact(inst, arm, **kw)
            mc = simulate(inst, arm, chains=2000, burn=400, rounds=1500, seed=1000 + len(zs), **kw, **mk)
            z = (mc["mean"] - ex["excess"]) / mc["se"]
            zs.append(z)
            log(f"  {arm:5s} {kw} | {ex['rho_meansq']:.4f} | {ex['bias2']:.6f} | {ex['var']:.6f} | {ex['excess']:.6f} |"
                f" {mc['mean']:.6f} +- {mc['se']:.6f} | z={z:+.2f} | {np.abs(ex['mu_th'] - ex['thbar_formula']).max():.1e}"
                f" | |mu_m|={np.abs(ex['mu_m']).max():.1e} | {time.time() - t:.0f}s")
    log(f"\nall z: {np.round(zs, 2)}; chi2/df = {np.mean(np.square(zs)):.2f} (expect ~1)")

    # M0-lin closed form (common H) vs exact solver in lin mode (deterministic, should agree to rounding)
    log("\nM0-lin closed form (lin_closed_form) vs exact solver with lin=True, common H (assumption A6 holds):")
    for seed, kw in [(1011, dict(dT=1, dB=1)), (1012, dict(dT=2, dB=3, eta_s=0.3, beta=0.5)),
                     (1013, dict(dT=2, dB=2, aniso=True, eta_s=0.1, beta=0.9))]:
        inst = make(seed, het_H=False, eta=0.02, **kw)
        for arm, ak in [("cover", {}), ("top", {}), ("mix", dict(rho=0.35))]:
            cf = lin_closed_form(inst, arm, **ak)
            ex = exact(inst, arm, lin=True, **ak)
            exd = exact(inst, arm, lin=False, **ak)
            log(f"  seed {seed} {arm:5s}: closed {cf['excess']:.10f} (bias2 {cf['bias2']:.6f}, part {cf['var_part']:.6f},"
                f" noise {cf['var_noise']:.6f}) | exact-lin {ex['excess']:.10f} | rel diff {abs(cf['excess'] / ex['excess'] - 1):.1e}"
                f" | exact-with-drift {exd['excess']:.6f} (drift effect {exd['excess'] / ex['excess'] - 1:+.2%})")
    with open(OUT, "w") as f:
        f.write("\n".join(lines) + "\n")
