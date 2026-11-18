"""Shared setup for the C.3 falsification (falsifier).  GPT-2 participation law, L=12 blocks of d=1 (10 lower, 2 top)."""
import numpy as np
from m0_sim import make_world, GPT2
from pw_cover import omega_table, nu_star, pw_weights, uniform_w, stepprop_w, J, R_HB
from exact_lin import excess

RHO = GPT2["rho"]
# measured per-coordinate inputs (inputs.md, tau_start.jsonl means) x 1e5:  (t2_low, s2_low, t2_top, s2_top)
WORLDS = {"X": (1.241, 1.273, 0.245, 0.102), "H": (0.310, 1.394, 0.0572, 0.1234), "S1": (0.0188, 1.490, 0.0008, 0.1344)}


def base_world(seed=1700, L=12, d=1):
    return make_world(seed=seed, L=L, d=d, top_k=2, gamma=0.0, sigma=1.0)


def rules_for(w, alloc, t2, s2, R, kinds=("uniform", "pw", "debias", "stepprop")):
    """dict name -> rule(N, g).  t2, s2: dict g -> per-coordinate value used by the SERVER (may be mis-specified)."""
    nus = {}
    for g in ("T", "B"):
        P, N = omega_table(w, alloc, g, RHO)
        nus[("pw", g)] = nu_star(P, N, t2[g], s2[g], R, w.pi)
        nus[("debias", g)] = nu_star(P, N, t2[g], s2[g] * 1e-12, R, w.pi)
    out = {}
    if "uniform" in kinds:
        out["uniform"] = lambda N, g: uniform_w(N, w.pi)
    if "pw" in kinds:
        out["pw"] = lambda N, g: pw_weights(N, nus[("pw", g)], t2[g], s2[g], R, w.pi)
    if "debias" in kinds:
        out["debias"] = lambda N, g: pw_weights(N, nus[("debias", g)], t2[g], s2[g] * 1e-12, R, w.pi)
    if "stepprop" in kinds:
        out["stepprop"] = lambda N, g: stepprop_w(N)
    return out


def J_pred(w, alloc, rule, t2, s2, R, ncoord, h=1.0):
    """prover's RE-averaged prediction sum_g ncoord_g J_g / (2 h R)  (my reading of C3 (i) normalisation)."""
    tot = 0.0
    for g in ("T", "B"):
        P, N = omega_table(w, alloc, g, RHO)
        tot += ncoord[g] * J(P, N, rule(N, g), t2[g], s2[g], R, w.pi)
    return tot / (2 * h * R)


def re_draw(w, t2c, rng, H):
    """RE offsets: zeta_k ~ N(0, diag t2c), gamma = zeta - pi.zeta, th_k = H^-1 gamma_k.  t2c (P,)."""
    Z = rng.standard_normal((w.K, len(t2c))) * np.sqrt(t2c)
    G = Z - w.pi @ Z
    return np.linalg.solve(H, G.T).T


ARMS = [("COVER", "COVER", "uniform"), ("top-only", "top", "uniform"), ("PW-COVER", "COVER", "pw"),
        ("PW-top", "top", "pw"), ("debias-COVER", "COVER", "debias"), ("debias-top", "top", "debias"),
        ("stepprop-COVER", "COVER", "stepprop"), ("stepprop-top", "top", "stepprop")]
