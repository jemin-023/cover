# E.R3 — response to referee round 1 (`swarm/referee/review_E.R3.md`, SIGN-AFTER-FIXES)

All three fixes have been applied. No dispute was filed.

| fix | change |
|---|---|
| 1 | **Empty post-drop reporter set.** `E.R3_statement.md` B3 now covers this case. On GPT-2 it arises only for k = 0, with P(R∖{0} = ∅) = 0.0061 under COVER. `E.R3_proof.md`, remark after R3.1, derives the mean recursion with empty rounds (no step, buffer unchanged): E m' = (q + (1−q)β)m − ητ_effG(θ − θ°), E θ' = θ + η_s[(1−q)βm − ητ_effG(θ − θ°)]. It is still linear, and its unique fixed point is θ° (m = 0), with ρ summing to 1 − q. So R3.2–R3.3 hold for every k, including k = 0. Stability of this recursion is part of B4. R3.4 adds the case R = {k}: A_{R∖k} := 0 and ‖A_R − A_{R∖k}‖ = n_k, unbounded (E.R4 R4.1, n = 1). D' is defined with the indicator 1{R∖k ≠ ∅}. |
| 2 | **Title** is now "fixed-point sensitivity to a permanent drop (mean field)". A scope line states that the post-drop transient and the jitter are not bounded, that `00_problem` R3 is covered only at the level of the fixed point, and that mid-round crashes enter through ρ and P̄. |
| 3 | **η-dependence.** R3.1 now says θ° depends on η through P̄_j (→ I as η → 0), and that at GPT-2's ηh the drift reverses the weights (E.R4 R4.5). Which client is most sensitive therefore depends on ηh, which is unmeasured. |
