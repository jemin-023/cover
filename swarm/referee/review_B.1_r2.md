# Referee re-sign check — B.1 revision r1 (prover-2)

Files checked (read-only, as of 2026-11-17 05:19): `swarm/prover-2/B.1_statement.md` (S), `B.1_proof.md` (P),
`B.1_response_r1.md`. Round-1 defects are listed in my round-1 report (persisted as `swarm/reviews/B.1_referee_r1.md`).
Each defect was verified **in the statement/proof files**, not in the response.

## 1. Round-1 defects
| # | defect | where closed | verified |
|---|---|---|---|
| 1 | A1 is a model restriction; "drop A1 still valid" false | S l.40–45 (A1 renamed "deterministic curvature — a model restriction"; the counterexample cited); P l.213–217 (old bullet "withdrawn", counterexample stated); Cor B.1-H added; relation to Thm 7.1′ (S l.167–174) | ✓ |
| 2 | Bayes quantifier | S l.8–12 headline "It is a **Bayes** floor"; Thm title "expectations over the prior P" (S l.74–75); "nor a floor for a fixed set of clients" (S l.179); Cor B.1-M added | ✓ |
| 3 | D2 cannot lower-bound r; τ² mis-scoped; tuning channel | S l.186 (τ² row: start point, sketch="all" basis, 0.8 factor, reach basis unmeasured); S l.191 (r row: "no lower bound exists … cannot certify r > 0"); A5 extended to hyperparameters with the ≤ 2-bit channel (S l.53–57, l.189); new paragraph "What measurement would certify …" (S l.195–205) | ✓ |
| 4 | non-vacuity numbers | S l.192 | ✓ |
| 5 | "COVER: no floor" | S l.86–92 and P (e) l.87–90: information floor 0 vs algorithmic floor of COVER as coded | ✓ |
| 6 | Part E overstated; scope | S l.146–154 (8-sequence noisy estimate; "total leak" withdrawn), P (E2) l.181–187; scope in the headline (S l.12–14) | ✓ |
| 7 | minor (tightness under noise, B1.1 scope, B.1-N stays SKETCH) | S l.80–83, l.66–67, l.156–159 | ✓ |

## 2. New results, checked with the same rigour as round 1

**Cor B.1-M (frequentist minimax lower bound), S l.109–115, P l.92–97 — correct.**
- The prior puts b_{k,ℓ} = c_k + A_kb_{k,t} + u_k with u_k uniform on the δ_k-ball. It is supported in 𝔅.
- Cov u = δ²/(m+2)·I is correct: E‖u‖² = mδ²/(m+2), plus isotropy.
- With b_S and b_{W,t} fixed, 𝒢 = σ(Ξ), which is independent of u by A4. So Cov(S_ℓ|𝒢) = Σπ_k²δ_k²/(D_ℓ+2)·I.
- Bayes risk ≤ sup over the class. Both displayed constants follow.
- It is a lower bound on the minimax risk, not its value. The name "frequentist minimax form" should be read as that
  (editorial note E1).

**Cor B.1-H (random curvature), S l.117–125, P l.99–112 — correct.**
- The induction of Lemma B1.2 with 𝒢_H holds because a weak client's output depends on (H_{k,tℓ}, H_{k,tt}, b_{k,t}),
  and H_{k,ℓt} = H_{k,tℓ}ᵀ is visible.
- The decomposition ∇_ℓF_π(θ̂) = Z + V(θ̂_ℓ) has Z 𝒢_H-measurable.
- The conditional bias–variance step is valid because θ̂_ℓ is 𝒢_H-measurable and regular conditional laws exist. The
  infimum is measurable via a countable dense set.
- The loss version ‖g‖²/(2λ_max(H_π)) ≥ ‖∇_ℓ‖²/(2L_max) holds.
- My counterexample is consistent with it (b_{k,ℓ} ∈ 𝒢_H, floor 0), and so is the sanity case (common known lower
  optimum ⇒ 0).
- The proof uses Ξ ⊥ (H, b) and a noise law that is independent of (H, b) (P l.100). The *statement* does not list
  this (editorial note E2).

**Cor B.1-G, Cor B.1-L — unchanged from r0.** Re-checked; correct. The added sentence "with a common H this is the
number of 07 Thm 7.1′ (no novelty in that special case)" is accurate.

**Thm B.1-U (unseen domain) — unchanged proof; correct.** The new certification paragraph (S l.196) writes
r ≥ [tr(ΓM_x) + E XᵀΨX + tr Σ_e]/V. The theorem's quantities carry π_k² weights and sums over unseen domains/clients:
Σ_d E[X_dᵀΓ_dX_d] with X_d = Σ π_kx_k, and Σ_k π_k² tr Σ_{e,k}. V there is V_W, which includes π_k². As written,
numerator and denominator are on different scales unless read per client (r_{U,k}). Write it per client, or with the
weights (E3). The measurement plan itself is sound: a *lower* confidence bound on the between-domain map dispersion,
a U2 test, the reach basis, and an *upper* bound on λ_max for loss units.

**Thm B.1(e), S l.86–92.**
- The quantitative claim Σ_k(ρ_k − π_k)²D_ℓτ²_low = 0.0286·D_ℓτ²_low is right: E‖Σ(ρ_k−π_k)ζ_k‖² with Σ(ρ−π) = 0
  and iid offsets.
- The remark "with Horvitz–Thompson weights that algorithmic floor is 0" is true in M0-lin with common H as η → 0.
  With local drift and heterogeneous H_k the mean field weights ρ_kP̄_k (S's own sentence l.88), and HT weights do
  not remove the P̄_k distortion.
- Qualify: "0 in M0-lin with common H" (E4).

## 3. Editorial notes (non-blocking; no mathematics changes)
- E1. S l.109: "frequentist minimax lower bound" (it bounds the minimax risk from below).
- E2. S l.117–118: add "Ξ ⊥ (H, b); noise law free of (H, b)" to Cor B.1-H's hypotheses (the proof uses it).
- E3. S l.196: put the π_k² weights and sums into the certification inequality, or state it per client as r_{U,k}.
- E4. S l.92: "zero with Horvitz–Thompson weights *in M0-lin with common H*".
- E5. P l.196 table, A1 row: "known deterministic H" → "deterministic H (model restriction); knowledge granted".

## 4. Verdict
**SIGN.** Every round-1 defect is closed in the statement and proof files. The new Cor B.1-M and Cor B.1-H are
correct as proved. E1–E5 are wording, to be done in the Scribe pass; I do not need to see them again.

The empirical caveat stands, and the statement now says it itself: no positive GPT-2 floor is certified. B.1's use in
the package is as a conditional theorem plus a measurement plan.
