# COVER influence certificate (D3 runner-up, 2026-12-11)

Auditability add-on for COVER (no change to training). Lean: `lean/Audit/D3Cert.lean` (open-loop core) +
`lean/Audit/D3Guard.lean` (`guard_norm_le`). All claims below are **[proved]** in the open-loop model stated here.

## Claim
Server heavy ball b_{t+1} = beta b_t + c g_t, step eta b_{t+1}, with c = lr tau_eff >= 0 and 0 <= beta < 1.
Client k's contribution to the round-s aggregate is delta = w_k y_k with ||y_k|| <= kappa med_s (per-layer clip; with
AG the guarded report is no longer, `guard_norm_le`). If client k's round-s report is changed or removed, holding the
other aggregates fixed:
- CERT1 (`hb_eq_before`, `hb_single`): the buffers agree before round s and differ by beta^j c delta at round s+1+j.
- CERT2 (`cert_path`): the total extra buffer path over any horizon is at most c ||delta|| / (1 - beta); the model's
  extra path is eta times that: **max pull of client k from round s <= eta lr tau_eff w_k ||y_k|| / (1 - beta)**.
  All factors are public or SecAgg-safe scalars (w_k, the clip cap kappa med_s), so the dashboard can show this
  per-device bound each round without seeing any report.

## Scope (not claimed)
- Open loop: the other clients' aggregates do not react to the changed model (first-order / per-round view, the same
  convention as B's per-round LOO). Closed-loop dynamics are not bounded.
- The rtr trust region is not modelled (it only shrinks steps; that it is 1-Lipschitz is not formalised).
- Summing over rounds gives a cumulative per-device bound eta lr tau_eff w_k sum_s ||y_{k,s}|| / (1 - beta) under the
  same open-loop convention.
