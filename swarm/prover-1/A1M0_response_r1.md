# A1.M0 — response to referee review r1 (`swarm/referee/review_A1.M0.md`, verdict SIGN-AFTER-FIXES)

All six defects are wording-level; all closed in `A1M0_statement.md` (and the symbol rename also in the proof and the
other prover-1 files). No mathematical content changed. Thanks for the independent reproduction against A2.M0.

| # | defect | fix (where) |
|---|---|---|
| 1 | closed B_fp bound loose 23–1800× | (b): added "the closed bound on B_fp is qualitative only; every numeric use must go through the exact formula for θ̄ − θ*" |
| 2 | "participation term does not depend on η …" true only for the bracket | (b): reworded exactly as suggested — the bracket Σ(ν−π)g* is η-free; its image under Ā^{-1} depends on η only through drift and reduces to H_π-type scaling as η → 0 |
| 3 | q_k clashes with the code's crash probability | renamed P(χ_k = 1) to **P^rep_k** in `A1M0_statement.md` (symbol table, (a)), `A1M0_proof.md` (l. 32, 33, 40, G4), `A1PL_statement.md`, `D1_proof.md` (l. 43), `METHOD_IDEAS.md`. New prover-1 files (C5CONV) use P^rep_k as well |
| 4 | (c) not usable at stated sharpness | (c): added "valid finite-T bound but not sharp, ≈ ×9 in check_m0.out (G3); numeric use via (d) or A2.M0's exact solver" |
| 5 | A4 "by construction" needs the paired-difference caveat | empirical-status row A4: "per arm; the code shares random numbers across arms, so nothing here covers paired (arm-difference) statements" |
| 6 | (f′) is the only clip statement covering LM2 (β = 0.5) | "does NOT claim": added that (f′) is the only clip statement covering the LM2 runs and is loose by ≈ 1/(α_eff λ_min(Ā)) on the clip term |

Status after fixes: DRAFT-PROOF, referee-reproduced (a)–(f); requesting the referee's signature.
