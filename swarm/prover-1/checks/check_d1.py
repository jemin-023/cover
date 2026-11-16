"""prover-1 D.1 numerics: scalar common-curvature direction (all clients share eigen-direction v, curvature h; x = eta h),
GPT-2 participation/step law, server as coded. Per round, alpha_t A_t = eta_s tau_eff sum_R w_k phi_{a_k}(x_t),
phi_a(x) = (1-(1-x)^a)/a. Clipped (excursion regime, signal >> noise): phi -> min(phi_k, c med_R phi).
Outputs: (i) exact stationary MS margin at x (eta frozen); (ii) finite-time excursion probability over the coded
T=40 schedule eta_t = eta_0/(1+t/20) (noiseless; e_{-1}=e_0). Seeds >= 1000. Heuristic as to GPT-2 (h unmeasured)."""
import sys, os
import numpy as np
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from law import K, PI, TAU_EFF, configs

C = 2.0
ARMS = {"COVER": ("COVER", range(K), False), "COVER-clip": ("COVER", range(K), True),
        "FedNova-low": ("top", [0, 1, 2], False), "FedNova-low-clip": ("top", [0, 1, 2], True)}


def phi(a, x):
    return (1 - (1 - x) ** a) / a


def table(arm, x):
    lawarm, cl, clip = ARMS[arm]
    ps, As = [], []
    for p, rep in configs(lawarm, cl):
        ps.append(p)
        if not rep:
            As.append(np.nan); continue
        ks = list(rep); piR = sum(PI[k] for k in ks)
        f = np.array([phi(rep[k], x) for k in ks])
        if clip:
            cap = C * np.median(np.abs(f))
            f = np.sign(f) * np.minimum(np.abs(f), cap)
        As.append(TAU_EFF * sum(PI[k] / piR * fk for k, fk in zip(ks, f)))
    return np.array(ps), np.array(As)       # A here = alpha_t A_t / eta_s


def ms_margin(ps, As, eta_s, beta):
    ok = ~np.isnan(As); p = ps[ok] / ps[ok].sum(); a = eta_s * As[ok]   # empty-R rounds: no step (time change)
    m = p @ a; v = p @ (a - m) ** 2
    det_ok = 0 < m < 2 * (1 + beta)
    marg = m * (1 - beta) * (2 * (1 + beta) - m) - v * (1 + beta)
    return m, v, det_ok, marg


def excursion(arm, x0, eta_s, beta, T=40, n=20000, thresh=10.0, seed=1004):
    rng = np.random.default_rng(seed)
    tabs = [table(arm, x0 / (1 + t / 20)) for t in range(T)]
    e_prev = np.ones(n); e = np.ones(n); peak = np.ones(n)
    for t in range(T):
        ps, As = tabs[t]
        idx = rng.choice(len(ps), size=n, p=ps / ps.sum())
        a = eta_s * As[idx]
        step = ~np.isnan(a)
        a = np.where(step, a, 0.0)
        e_new = np.where(step, (1 + beta - a) * e - beta * e_prev, e)
        e_prev = np.where(step, e, e_prev); e = e_new
        peak = np.maximum(peak, np.abs(e))
    return np.mean(peak > thresh), np.median(np.abs(e)), np.mean(np.abs(e) > 1)


if __name__ == "__main__":
    grid = [(1.0, 0.0), (0.3, 0.5), (1.0, 0.5), (0.1, 0.9)]
    print("Stationary MS margin (>0 = MS-stable) at frozen x = eta h; m = E[alpha A], v = Var(alpha A)")
    for x in [0.05, 0.25, 0.5, 1.0, 1.5, 1.9]:
        for arm in ARMS:
            ps, As = table(arm, x)
            row = []
            for es, b in grid:
                m, v, dok, mg = ms_margin(ps, As, es, b)
                row.append(f"({es},{b}): m={m:.2f} v={v:.2f} {'OK' if dok and mg > 0 else 'UNST'}")
            print(f"x={x:<4} {arm:<17}", " | ".join(row))
    print("\nFinite-time excursion over T=40 (eta_t = eta_0/(1+t/20)): P(max_t |e_t|/|e_0| > 10), median |e_T|/|e_0|")
    for x0 in [0.25, 0.5, 1.0, 1.5]:
        for arm in ARMS:
            out = []
            for es, b in grid:
                pex, med, pgrow = excursion(arm, x0, es, b)
                out.append(f"({es},{b}): P={pex:.3f} med={med:.1e}")
            print(f"x0={x0:<4} {arm:<17}", " | ".join(out))
