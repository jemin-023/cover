"""M0 instances used by prover-3's checks (seeds >= 1000)."""
import numpy as np
from m0_exact import Inst

GPT2 = dict(pi=np.full(5, 0.2), p=[1, .9, .8, .6, .5], q=[0, .05, .1, .3, .3], s=[40, 20, 10, 4, 2],
            weak=[0, 0, 0, 1, 1])


def rand_psd(rng, d, lo, hi, coupling):
    """random PD matrix with eigenvalues in [lo, hi] and generic (cross-block) eigenvectors when coupling>0."""
    Qm, _ = np.linalg.qr(rng.standard_normal((d, d)))
    Qm = (1 - coupling) * np.eye(d) + coupling * Qm
    Qm, _ = np.linalg.qr(Qm)
    return Qm @ np.diag(rng.uniform(lo, hi, d)) @ Qm.T


def make(seed, dT=1, dB=1, het_H=True, coupling=0.6, tau_top=1.0, tau_low=1.0, sigma=1.0, aniso=False,
         eta=0.02, eta_s=1.0, beta=0.0, base=None, lo=0.5, hi=2.0):
    rng = np.random.default_rng(seed)
    b = dict(GPT2) if base is None else dict(base)
    K, d = len(b["s"]), dT + dB
    H0 = rand_psd(rng, d, lo, hi, coupling)
    H = [rand_psd(rng, d, lo, hi, coupling) if het_H else H0 for _ in range(K)]
    th = rng.standard_normal((K, d))
    th[:, :dT] *= tau_top
    th[:, dT:] *= tau_low
    if aniso:
        Sig = [sigma ** 2 * rand_psd(rng, d, 0.3, 1.7, 0.8) for _ in range(K)]
    else:
        Sig = [sigma ** 2 * np.eye(d) for _ in range(K)]
    groups = [list(range(dT)), list(range(dT, d))]
    return Inst(H, th, Sig, b["pi"], b["p"], b["q"], b["s"], b["weak"], groups, eta, eta_s, beta)
