"""prover-3, claims C.1 / C.2: random-effects closed form of the stationary excess loss in M0-lin and the crossover.

Model (M0-lin-RE): common curvature H (PD, any cross-block coupling), isotropic per-group noise Sig = sum_g s2_g P_g,
gradient offsets at th*: gamma_k = H (th_k - th*) = zeta_k - sum_j pi_j zeta_j with zeta_k iid, mean 0,
Cov(zeta_k) = sum_g t2_g P_g (per-coordinate heterogeneity t2_g of group g). Then (A2M0 Thm 2 + Lemma RE):

  E_zeta E_stat[F - F*] = sum_g t2_g [ 1/2 ||nu^g - pi||^2 tr(P_g H^-1) + kappa trC^g tr(P_g Rinv) ]
                          + kappa sum_g s2_g V^g tr(P_g Rinv)
  nu^g = E w^g,  trC^g = sum_k Var(w^g_k),  V^g = E sum_k (w^g_k)^2 / n_{g,k},
  kappa = alpha(1+beta)/(2(1-beta)),  Rinv = (2(1+beta) I - alpha H)^-1.
For H = h I on every coordinate and D_b coordinates per block, dividing by D_b kappa tr-normaliser gives
  Delta / (D_b * kappa / (2(1+beta) - alpha h)) = sum_l t2_l [R_HB d||nu-pi||^2_g(l) + d trC_g(l)] + s2_l dV_g(l),
  R_HB = (1-beta)(2(1+beta) - alpha h) / (alpha h (1+beta))   (Prop 7.5's horizon).
"""
import sys, os
import numpy as np
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from m0_exact import step_sequences, configs, client_types, Inst


def inv_steps(inst, k, arm, **kw):
    """type -> E[1/n_g | type] per group (zero for unreported groups)."""
    acc = {}
    for pr, ph in step_sequences(inst, k, arm, **kw):
        ng = np.zeros(inst.G)
        for gs, n in ph:
            for g in gs:
                ng[g] += n
        typ = frozenset(g for g in range(inst.G) if ng[g] >= 1)
        a = acc.setdefault(typ, [0.0, np.zeros(inst.G)])
        a[0] += pr
        a[1] += pr * np.where(ng >= 1, 1.0 / np.maximum(ng, 1), 0.0)
    return {t: (v[0], v[1] / v[0]) for t, v in acc.items()}


def part_moments(inst, arm, **kw):
    """nu[g,k], trC[g], V[g], Pempty[g] exactly (finite enumeration)."""
    K, Gn = inst.K, inst.G
    inv = [inv_steps(inst, k, arm, **kw) for k in range(K)]
    types = [{t: (v[0], None, None, None) for t, v in inv[k].items()} for k in range(K)]
    nu = np.zeros((Gn, K)); Ew2 = np.zeros((Gn, K)); V = np.zeros(Gn); Pe = np.zeros(Gn)
    for pr, cfg in configs(inst, types):
        for g in range(Gn):
            Rg = [k for k in range(K) if cfg[k] is not None and g in cfg[k]]
            if not Rg:
                Pe[g] += pr
                continue
            w = inst.pi[Rg] / inst.pi[Rg].sum()
            nu[g, Rg] += pr * w
            Ew2[g, Rg] += pr * w ** 2
            V[g] += pr * sum(wi ** 2 * inv[k][cfg[k]][1][g] for wi, k in zip(w, Rg))
    trC = (Ew2 - nu ** 2).sum(1)
    return dict(nu=nu, trC=trC, V=V, Pempty=Pe, bias=((nu - inst.pi) ** 2).sum(1))


def re_excess(inst, arm, t2, s2, H, **kw):
    """RE closed form for a general common H (groups = inst.groups)."""
    pm = part_moments(inst, arm, **kw)
    al, be = inst.alpha, inst.beta
    d = H.shape[0]
    Hi = np.linalg.inv(H)
    Rinv = np.linalg.inv(2 * (1 + be) * np.eye(d) - al * H)
    kap = al * (1 + be) / (2 * (1 - be))
    tot = 0.0
    parts = {}
    for g in range(inst.G):
        tg, rg = np.trace(inst.Pg[g] @ Hi), np.trace(inst.Pg[g] @ Rinv)
        bias = t2[g] * 0.5 * pm["bias"][g] * tg
        part = t2[g] * kap * pm["trC"][g] * rg
        noise = kap * s2[g] * pm["V"][g] * rg
        parts[g] = (bias, part, noise)
        tot += bias + part + noise
    return tot, parts, pm


def R_HB(alpha_h, beta):
    return (1 - beta) * (2 * (1 + beta) - alpha_h) / (alpha_h * (1 + beta))
