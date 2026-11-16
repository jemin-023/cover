# Falsifier check of swarm/ALGO_AS_CODED.md against code/lm/fedlora.py @ a4d4cbc (2026-11-17)

Verdict: the extraction is correct. Two omissions worth stating in every theorem's model section (not errors):

1. **Empty block ⇒ no momentum step.** In `run`, `if not ks: continue` skips both `buf[l] = β buf[l] + Δ` and
   `θ[l] += η_s buf[l]`; the buffer does not coast. Harmless for GPT-2 constants (client 0 has p=1, q=0, s=40 and
   reaches every block, so R_l ≠ ∅ always), but a general-participation theorem must model it (it makes the heavy-ball
   map depend on the event {R_l ≠ ∅}). `m0_sim.py` implements it as coded.
2. **The local lr cancels in the server step.** Δ_l = −η_t τ_eff Σ w ỹ with y = −raw/(η_t a) gives
   Δ_l = τ_eff Σ_k w_k · c_k · raw_{k,l}/a_k (c_k the clip factor): η_t enters only through the local path. So a
   "server step size" statement must use η_t τ_eff η_s as the effective step.
3. ρ in the code is `C_RATIO = C_RATIO_MACS = 0.70355` (analytic), not the measured 0.6999.
