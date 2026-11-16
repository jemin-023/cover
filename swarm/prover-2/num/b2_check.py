"""prover-2 checks for Claim B.2.
(1) Prop B.2-W: mean-field (stationary-mean) lower-block gradient error of COVER / top-only FedNova as coded,
    M0 with common block-diagonal H, i.i.d. offsets, η → 0: E‖∇_ℓF_π(θ°)‖² = Σ_k (ρ_{k,ℓ} − π_k)² D_ℓ τ²  (Monte Carlo
    over offsets, exact fixed point at small η); bias-only crossover r* = ‖ρ^COVER − π‖² / Σ_W π_k².
(2) B.2a minimax value with known H: plug-in risk = ½ σ² tr(H_π^{-1}) Σ_k π_k²/n_k (MC).
Seed 1017.
"""
import numpy as np

rng = np.random.default_rng(1017)
PI = np.full(5, 0.2)
rho_cover = np.array([0.2982, 0.2557, 0.2171, 0.1359, 0.0932])      # from num/r4_check.out (rounded)
rho_top_low = np.array([0.3921, 0.3304, 0.2775, 0.0, 0.0])
W = [3, 4]
for name, rho in (("COVER", rho_cover), ("top-only lower", rho_top_low)):
    print(f"{name}: ‖ρ−π‖² = {((rho - PI) ** 2).sum():.5f}")
rstar = ((rho_cover - PI) ** 2).sum() / (PI[W] ** 2).sum()
print(f"bias-only crossover r* = ‖ρ^COVER − π‖²/Σ_W π_k² = {rstar:.4f}")

# MC: block-diagonal common H, lower dim Dl, top dim Dt; exact mean-field fixed point at tiny η (P̄ ≈ I)
Dl, Dt, N = 3, 2, 200000
A = rng.normal(size=(Dl, Dl)); Hl = A @ A.T / Dl + np.eye(Dl)
tau2 = 0.7
b = rng.normal(size=(N, 5, Dl)) * np.sqrt(tau2) + 0.3                # i.i.d. offsets, common mean 0.3
for name, rho in (("COVER", rho_cover / rho_cover.sum()), ("top-only lower", rho_top_low / rho_top_low.sum())):
    th_fix = np.einsum('k,nkd->nd', rho, b) @ np.linalg.inv(Hl).T       # θ°_ℓ = Hl^{-1} Σ ρ_k b_k (block-diag H)
    g = th_fix @ Hl.T - np.einsum('k,nkd->nd', PI, b)
    print(f"  {name}: MC E‖∇_ℓF_π(θ°)‖² = {(g ** 2).sum(1).mean():.5f} vs formula "
          f"{((rho - PI) ** 2).sum() * Dl * tau2:.5f}")

# (2) minimax plug-in risk
D, K, sigma = 4, 5, 0.7
M = rng.normal(size=(D, D)); Hpi = M @ M.T / D + 0.5 * np.eye(D)
n = np.array([40, 20, 10, 3, 1])
bk = rng.normal(size=(K, D))
reps = 100000
est = bk[None] + sigma * rng.normal(size=(reps, K, D)) / np.sqrt(n)[None, :, None]
err = np.einsum('k,rkd->rd', PI, est - bk[None])                       # b̂_π − b_π
risk = 0.5 * np.einsum('rd,de,re->r', err, np.linalg.inv(Hpi), err).mean()
print(f"(2) plug-in risk MC {risk:.6f} vs ½σ² tr(H^-1) Σπ²/n = {0.5 * sigma ** 2 * np.trace(np.linalg.inv(Hpi)) * (PI ** 2 / n).sum():.6f}")
