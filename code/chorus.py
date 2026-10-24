"""CHORUS aggregator: per-client staleness-aware memory + optimizer-aware empirical-Bayes pooling.

Framework-agnostic reference implementation on flat numpy vectors, one vector per parameter
block (e.g. one LoRA core per layer/module). A Flower strategy calls `aggregate()` once per
round with the reports it received and the current global parameters.

Client report, per block it trained:
    y      : work-normalised update (theta_start - theta_end) / (lr * steps)
    sigma2 : per-coordinate variance of y (split-batch estimator / steps; conservative)
    q      : secant curvature ||g(x_end;B) - g(x_start;B)||^2 / ||x_end - x_start||^2 on one
             fixed minibatch B (common random numbers cancel gradient noise)
Blocks a client did not train, and clients that did not report, are simply absent.
Optional second-order summary (curvature-corrected memory), appended to the report tuple:
    h      : diagonal curvature estimate (Hutchinson on the same minibatch), shape (D_b,)
    r      : residual secant ||dg - h*dx||^2 / ||dx||^2: the part of the curvature h does not explain
With (h, r) the memory is extrapolated, m + h*(theta - theta_snap), and staleness variance uses r, not q.
This keeps a departed client's objective represented for much longer (see 02_math/06).

Per (client, block) the server keeps the memory m (last filtered measurement), the parameter
snapshot it was measured at, and two variances at that time:
    P_raw : true error variance of m (used for the between-client variance tau2)
    P_eff : optimizer-weighted variance; measurement noise is scaled by the noise-transmission
            factor c = eta_eff * mu / 2 (zero-mean noise averages out through the optimizer),
            staleness drift q_k * ||theta_now - theta_snap||^2 / D is not (persistent bias).
"""
import numpy as np


class ChorusAggregator:
    def __init__(self, block_sizes, target_weights, use_memory=True, optimizer_aware=True,
                 hetero_tau=False, tau2_ema=0.3, q_ema=0.3, q_default=1.0, c_min=1e-4,
                 var_floor=1e-12):
        self.D = list(block_sizes)
        self.B = len(self.D)
        self.pi = np.asarray(target_weights, dtype=float)
        self.pi = self.pi / self.pi.sum()
        self.K = len(self.pi)
        self.use_memory, self.optimizer_aware = use_memory, optimizer_aware
        # heteroscedastic random effects: per-client uniqueness tau2_k (leave-one-out deviation from the
        # others). A unique client's own memory stays trusted for longer; its pool weight 1/(v+tau2_k)
        # shrinks, so uniqueness protects its own share without buying influence over others.
        self.hetero_tau = hetero_tau
        self.tau2_k = np.full((self.K, len(block_sizes)), np.nan)
        self.tau2_ema, self.q_ema, self.q_default = tau2_ema, q_ema, q_default
        self.c_min, self.floor = c_min, var_floor
        self.m = [[None] * self.B for _ in range(self.K)]
        self.snap = [[None] * self.B for _ in range(self.K)]
        self.P_raw = np.zeros((self.K, self.B))
        self.P_eff = np.zeros((self.K, self.B))
        self.q = np.full((self.K, self.B), np.nan)
        self.h = [[None] * self.B for _ in range(self.K)]
        self.r = np.full((self.K, self.B), np.nan)
        self.tau2 = np.full(self.B, np.nan)

    def _drift(self, k, b, theta_b):
        d = theta_b - self.snap[k][b]
        if self.h[k][b] is not None and np.isfinite(self.r[k, b]):
            coef = self.r[k, b]                                  # only unexplained curvature drifts
        else:
            coef = self.q[k, b] if np.isfinite(self.q[k, b]) else self.q_default
        return coef * (d @ d) / self.D[b]

    def _predict(self, k, b, theta_b):
        """Memory extrapolated to the current parameters (first-order Taylor of the gradient)."""
        if self.h[k][b] is None:
            return self.m[k][b]
        return self.m[k][b] + self.h[k][b] * (theta_b - self.snap[k][b])

    def transmission(self, eta_eff):
        if not self.optimizer_aware or eta_eff is None:
            return np.ones(self.B)
        c = np.empty(self.B)
        for b in range(self.B):
            known = np.isfinite(self.q[:, b])
            mu = (self.pi[known] @ np.sqrt(self.q[known, b]) / self.pi[known].sum()
                  if known.any() else np.sqrt(self.q_default))
            c[b] = eta_eff * mu / 2
        return np.clip(c, self.c_min, 1.0)

    def aggregate(self, reports, theta_blocks, eta_eff=None):
        """reports: {client: {block: (y, sigma2, q)}}; theta_blocks: current global params per block;
        eta_eff: step the server will apply to the returned g_hat. Returns (g_hat per block, diag)."""
        if not self.use_memory:
            self.m = [[None] * self.B for _ in range(self.K)]
        c = self.transmission(eta_eff)
        for k, rep in reports.items():
            for b, tup in rep.items():
                y, s2, q = tup[:3]
                s2 = max(s2, self.floor)
                if q is not None and np.isfinite(q):
                    self.q[k, b] = q if np.isnan(self.q[k, b]) else \
                        (1 - self.q_ema) * self.q[k, b] + self.q_ema * q
                exit_snap = tup[5] if len(tup) >= 6 else None
                if self.m[k][b] is None or exit_snap is not None:
                    # fresh memory; an exit summary is measured at the client's own point (e.g. its
                    # local optimum), so it replaces the memory instead of being fused with it
                    self.m[k][b] = y.copy()
                    self.P_raw[k, b], self.P_eff[k, b] = s2, c[b] * s2
                else:
                    drift = self._drift(k, b, theta_blocks[b])
                    p_raw, p_eff = self.P_raw[k, b] + drift, self.P_eff[k, b] + drift
                    gain = p_eff / (p_eff + c[b] * s2)
                    pred = self._predict(k, b, theta_blocks[b])
                    self.m[k][b] = pred + gain * (y - pred)
                    self.P_eff[k, b] = (1 - gain) * p_eff
                    self.P_raw[k, b] = (1 - gain) ** 2 * p_raw + gain ** 2 * s2
                self.snap[k][b] = (np.asarray(exit_snap, dtype=float).copy() if exit_snap is not None
                                   else theta_blocks[b].copy())
                if exit_snap is not None and len(tup) >= 5:      # exit summary: take h, r as given
                    self.h[k][b] = None
                if len(tup) >= 5 and tup[3] is not None:
                    h_new, r_new = np.asarray(tup[3], dtype=float), float(tup[4])
                    if self.h[k][b] is None:
                        self.h[k][b], self.r[k, b] = h_new.copy(), r_new
                    else:
                        self.h[k][b] = (1 - self.q_ema) * self.h[k][b] + self.q_ema * h_new
                        self.r[k, b] = (1 - self.q_ema) * self.r[k, b] + self.q_ema * r_new
        g_hat, omega = [], np.zeros((self.K, self.B))
        lam_all = np.full((self.K, self.B), np.nan)
        for b in range(self.B):
            J = [k for k in range(self.K) if self.m[k][b] is not None]
            if not J:
                g_hat.append(np.zeros(self.D[b]))
                continue
            Y = np.stack([self._predict(k, b, theta_blocks[b]) for k in J])
            drift = np.array([self._drift(k, b, theta_blocks[b]) for k in J])
            v_raw = np.maximum(self.P_raw[J, b] + drift, self.floor)
            v_eff = np.maximum(self.P_eff[J, b] + drift, self.floor)
            if len(J) >= 2:                                   # DerSimonian-Laird on raw variances
                u = 1 / v_raw
                mu_fe = u @ Y / u.sum()
                Qs = u @ np.sum((Y - mu_fe) ** 2, axis=1) / self.D[b]
                denom = u.sum() - (u ** 2).sum() / u.sum()
                t2_new = max((Qs - (len(J) - 1)) / denom, 0.0)
                self.tau2[b] = t2_new if np.isnan(self.tau2[b]) else \
                    (1 - self.tau2_ema) * self.tau2[b] + self.tau2_ema * t2_new
            t2 = 0.0 if np.isnan(self.tau2[b]) else self.tau2[b]
            t2v = np.full(len(J), t2)
            if self.hetero_tau and len(J) >= 3:
                for i, k in enumerate(J):
                    if k in reports and b in reports[k]:              # update only on fresh reports
                        o = [j for j in range(len(J)) if j != i]
                        prev = np.where(np.isnan(self.tau2_k[J, b]), t2, self.tau2_k[J, b])
                        wo = 1 / (v_raw[o] + prev[o])
                        mu_o = wo @ Y[o] / wo.sum()
                        e = np.sum((Y[i] - mu_o) ** 2) / self.D[b] - v_raw[i] - 1 / wo.sum()
                        e = max(e, self.floor)
                        self.tau2_k[k, b] = e if np.isnan(self.tau2_k[k, b]) else \
                            (1 - self.tau2_ema) * self.tau2_k[k, b] + self.tau2_ema * e
                t2v = np.where(np.isnan(self.tau2_k[J, b]), t2, self.tau2_k[J, b])
            w = 1 / (v_eff + t2v)
            lam = t2v / (t2v + v_eff)
            pi_J = self.pi[J]
            delegated = (pi_J * (1 - lam)).sum() + (1.0 - pi_J.sum())
            om = pi_J * lam + delegated * w / w.sum()
            g_hat.append(om @ Y)
            omega[J, b] = om
            lam_all[J, b] = lam
        return g_hat, {"omega": omega, "lam": lam_all, "tau2": self.tau2.copy(), "tau2_k": self.tau2_k.copy(), "c": c,
                       "q": self.q.copy()}
