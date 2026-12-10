# Lean wishlist from this pass (for Jemin; no Lean toolchain on this machine)

Every item stays **[derived, Lean pending]** until it builds under `lean/Audit/`, with an entry in `Axioms.lean` and a
row in `lean/STATUS.md`.

**Status 2026-12-10 (after the merge into main):** all six items are Lean-checked in `lean/Audit/Dec09.lean` (build 2026-12-09, 356 theorems, standard axioms only; rows in `lean/STATUS.md`, section Dec09). L1 `pythagoras_floor`, `weighted_offset_variance`, `offset_floor` (orthogonality facts replace independence + mean 0); L2 `weak_share_table`; L3 `clip_pull_bound`, `nweight_pull`; L4 `amplification_identity`, `amplification_ratio`; L5 `share_sum_one`; L6 `envelope_pull`, `envelope_attained`, `envelope_numbers` **for equal norms only** (others ≥ c, clipped ≤ κc, orthogonal, equal voices). L6 as written below ("clip envelope pull ≤ nκ²/(κ²+n−1)" for a median clip) is **false**: `envelope_needs_equal_norm` (n = 5, norms (κc,c,c,0,0): 10/3 > 5/2), AUDIT_DISCREPANCIES J01. The table below is kept as written on 2026-12-06.

| id | statement (informal) | Lean shape | hypotheses | numeric part |
|---|---|---|---|---|
| L1 | Coverage-floor algebraic core (Thm 7.1): with independent offsets, the error a coverage-restricted block cannot remove equals Π_out² × the offset variance of uncovered clients, i.e. Gaussian conditioning as a Schur complement | Schur-complement identity on `Matrix`; a quadratic-form minimum | Σ positive definite on the covered blocks | the minimax / independence step stays numeric (`check_07_coverage.txt`) |
| L2 | Weak-only share under `make_world`: share_d = Σ_{k∈W} C_kd / Σ_k C_kd with C_kd = n_k(ρ·1[k=d] + (1−ρ)/5); X gives 1, H gives 0.43 / 0.32 for legal / code | rational arithmetic, `norm_num` | the remainder ±1 block per client is ignored | `scripts/p1_weak_share.out` |
| L3 | Clip direction bound: if a report y_a is capped at κ·median, its contribution to the block step is at most η τ_eff κ·med / m (m = number of reporters), whatever its direction. Under n-weighting without a clip it is (n_a/N)·‖raw_a‖ | norm inequality on a finite sum | m ≥ 1, κ > 0 | toy pull ratio (`p4_attack.out`) is numeric only |
| L4 | Amplification identity A_k = w_k τ_eff / i_k (3 Dec audit #3): the FedNova report times the server scale equals the client's own displacement times A_k | one-line algebra | i_k ≥ 1 | — |
| L5 | Update shares sum to one: Σ_k s_k = 1 for s_k = ⟨w_k u_k, Δ⟩/‖Δ‖² (B report D3) | finite-sum algebra | Δ ≠ 0 | — |
| L6 | Clip envelope pull ≤ nκ²/(κ²+n−1) (3 Dec audit #5) | inequality in n, κ | n ≥ 2, κ ≥ 1 | — |

No new theorem is claimed in this pass. F1 (the weak-only share ordering) is an empirical observation with the
theory's sign, not a derivation.
