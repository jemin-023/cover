# Direction 3 (Conductor, after C.4 REJECTED and C.5/KOMA failed its pre-registered screen) — "measure the headroom, then derive"

Evidence so far (exact M0 with local drift is the binding model; M0-lin is invalid at ηhs ≈ 3–5):
- At the operating regime (T = 40, ηhs ≈ 3–5) fairly tuned COVER is strong; stale-memory methods (MIFA/FedVARP-style)
  are the worst arms under drift (review_C.4.md).
- At a small step (η = .02, ηhs ≈ 0.8) the precision-gain family — weights/gains K(n) = n/(n+λ) on the steps actually
  run — beats COVER 1.4–5× and top-only in all five instances, whether used on fresh reports (COVER-prec, no memory) or
  on a smoothed FedVARP memory (sFedVARP). KOMA's anchor adds nothing. (prover-3 C5_check_output.txt)
- So the open question is quantitative: how much room is there between fairly tuned COVER at the operating regime and
  (a) the information floor (prover-2), (b) the best rule in a broad implementable linear family (exact optimisation)?

Plan
1. Headroom (prover-2): floor for the observed information structure in exact M0 with drift vs fairly tuned COVER and
   top-only at T = 40, ηhs 3–5. If COVER is within ~1.2× of the floor in the operating regime, no method can matter much
   there; the method target moves to the regime where headroom exists, stated honestly.
2. Family optimum (prover-3): in exact M0 at T = 40 and stationary, at the operating regime, numerically optimise a broad
   linear server-rule family — per-(block, steps-run) report weights, memory gain per steps-run (0 = memoryless),
   participation correction, server (η_s, β) — with every baseline tuned on the same interior grid. Read off the
   structure of the optimum; derive it as a theorem only if it is stable across instances and step sizes.
3. Stability (prover-1): whether the precision-gain weights remove the 1–2-step amplification (D.1) — a guarantee COVER
   lacks — and the staleness × drift term that kills memory at large ηhs.
Kill criterion: if the family optimum beats fairly tuned COVER/top-only by < 10 % at the operating regime on the
instances that matter (X, H, S1), report "no new method beyond step-aware weighting; headroom is X %" as the result.
