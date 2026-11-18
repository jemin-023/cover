# Claim E.IMP — a departed client's *client-specific* component cannot be recovered by coverage of the others — statement (revision r1)

Owner: prover-2. Status: **DRAFT-PROOF** (M0, any prior); the Gaussian evaluation IMP.3 is first order in η.
Proof: `E.IMP_proof.md`. Referee response: `E.IMP_response_r1.md`.
Relation to existing text: `02_math/07` §7.6 ("Departure of a unique client… Thm 7.1s does not apply to it as stated:
its reports from before it left are in the history") and `06` §6.1 Remark 6.1 (identifiability). This claim conditions
on those pre-departure reports explicitly.

**What changed in r1 (referee defect 1).** The r0 assumption C2 (the departing client's offset is independent of every
other client's) is **violated by construction in both worlds the claim was meant for**:
- World L: every teacher is T + common + lowrank(spec_k) (`code/smallnet.py` make_world l.86–88). The common shift is
  shared by all clients.
- World X: every b_k = −∇F_k(0) shares the base-model / language component.

The claim is therefore restated for the **client-specific component given the shared part** (C2′). The new IMP.1′
also says exactly what coverage of the others *does* recover: the shared part, and no more.

## Symbol table
| symbol | meaning |
|---|---|
| k, t_dep | the departing client and its departure round (exogenous); it sends nothing at rounds ≥ t_dep |
| F_j(θ) = ½θᵀH_jθ − b_jᵀθ | M0 objectives; b_j gradient offsets (B.1 notation), H_j deterministic and known (granted) |
| ψ, m_k(ψ), ε_k | shared random component, its (known, measurable) contribution to b_k, and the client-specific remainder: b_k = m_k(ψ) + ε_k |
| O_k | rows (blocks) client k's oracle evaluates: all blocks if covered/strong, top blocks if top-only |
| ỹ_{k,s} | client k's s-th pre-departure report minus its known θ-dependent part (Lemma IMP.a): ỹ = V_ab_{k,O} + noise |
| 𝒵_k | σ(ỹ_{k,s}, step counts a_{k,s}, participation times, s < t_dep) |
| 𝒵^ε_k | σ(ỹ_{k,s} − V_{a_s}m_{k,O}(ψ), step counts, times): k's reports with the shared part removed (a function of ε_k, k's noise and k's exogenous variables only) |
| 𝒢_dep | σ(b_{−k}, Ξ_{−k}, 𝒵_k): all other clients' parameters and randomness, granted, plus k's own pre-departure reports |
| Σ^ε_post,k | Cov(ε_k \| 𝒵^ε_k): posterior covariance of the client-specific part from k's own reports |

## Assumptions
- C1 (M0, deterministic known curvature) as B.1 A1; H_π ≻ 0.
- **C2′ (shared + client-specific).** b_k = m_k(ψ) + ε_k (w.l.o.g. E ε_k = 0, the mean absorbed into m_k), and (ε_k, ξ^{(k)}, k's step counts, participation times and
  t_dep) is independent of (ψ, b_{−k}, Ξ_{−k}). The other clients may depend on ψ in any way. r0's C2 is the special
  case m_k ≡ const: no shared component.
- C3 (exogenous departure and participation) t_dep, k's participation times, step counts and k's oracle noise ξ^{(k)}
  are independent of b; the noise enters additively, oracle output = (H_kθ − b_k)_{O_k} + ξ, E[ξ | past, b] = 0.
- C4 (any server rule) iterates and outputs are measurable functions of the history (B.1 A6), at any round, including
  t → ∞ after departure. Other clients may use any allocation (any coverage, any step counts).

## Statements
**IMP.1′ (decomposition and the invariant floor, any prior).** For every server rule, every allocation of the other
clients, every round t (in particular t ≥ t_dep) and every ℋ_t-measurable θ̂:
```
E‖∇F_π(θ̂)‖²  ≥  π_k² E tr Cov(b_k | 𝒢_dep)
             =  π_k² E tr Σ^ε_post,k   +   π_k² E‖ E[b_k | 𝒢_dep ∨ σ(ψ)] − E[b_k | 𝒢_dep] ‖² .
                 (client-specific part)       (shared part)
```
In loss units, E[F_π(θ̂) − F_π*] ≥ ½π_k²E tr(H_π^{-1}Cov(b_k|𝒢_dep)), with the same decomposition.
- The **client-specific term** depends only on k's own prior for ε_k, its step counts, participation times and noise
  before t_dep. It does not depend on anything the other clients do (coverage, step budgets, participation), on later
  rounds, or on the server rule. *No allocation of the others and no amount of later training reduces it.*
- The **shared term** is ≥ 0. It is what the other clients' reports *can* reduce: coverage of the others, more
  rounds, more clients. It vanishes iff the ψ-dependent part of E[b_k | 𝒢_dep ∨ σ(ψ)] is determined by the history.
- Under r0's C2 the shared term is 0, and IMP.1′ reduces to r0's IMP.1.

**IMP.2 (equality).** θ̂ = H_π^{-1}(Σ_{j≠k}π_jb_j + π_kE[b_k | 𝒢_dep]) attains the first line. It is 𝒢_dep-measurable, and
it is approached as the other clients' information accumulates. In M0, with H known, this is "posterior-mean memory
of the departed client, never stale". The extra loss in nonlinear models (06 §6.7) is a model-dependent staleness term
and is not part of this floor.

**IMP.3 (Gaussian evaluation; what each kind of coverage buys).** Take ε_k ~ N(0, Σ) and, **at first order in η**,
each pre-departure report an unbiased observation of b_{k,O_k} with covariance σ²I/a. Let n_k := the total number of
steps client k ran before t_dep. Then Σ^ε_post,k = Σ − Σ_{·O}(Σ_{OO} + (σ²/n_k)I)^{-1}Σ_{O·}.
- *k top-only before departure:* the lower block keeps Σ^ε_post,ℓℓ ⪰ Σ_{ℓ|t} for every n_k. The client-specific floor
  is ≥ π_k² tr Σ_{ℓ|t} forever, whatever the others do.
- *k covered before departure:* Σ^ε_post ⪯ (σ²/n_k)I, so the client-specific floor is ≤ π_k²Dσ²/n_k **(first order in
  η)**. At higher order the report-level noise covariance per round is (Σ_{i<a}A^i)^{-1}(Σ_{j<a}A^{2j})(Σ_{i<a}A^i)^{-1}σ²
  ⪰ σ²I/a, with A = I − ηH_k (see `B.2_statement.md` B.2a). The exact bound uses that covariance.
- *Coverage of the others (shared part).* Additive example, b_j = μ + ε_j for every client j, scalar lower block,
  μ ~ N(0, σ_μ²), ε_j i.i.d. N(0, σ_ε²), k top-only with no cross-block correlation. The lower-block floor is
  π_k²[σ_ε² + Var(μ_ℓ | history)]. Var(μ_ℓ | history) falls from (1/σ_μ² + n_S/σ_ε²)^{-1}, when only the n_S strong
  clients cover the lower block, to at best (1/σ_μ² + (K−1)/σ_ε²)^{-1}, when every other client covers it and its
  offset is learned exactly. The idiosyncratic σ_ε² stays. With K = 5, n_S = 3 and σ_μ² → ∞, the total lower-block
  floor falls from 1.333·π_k²σ_ε² to 1.25·π_k²σ_ε²: coverage of the one other weak client recovers about 6 % here. The
  gain is bounded by the number of clients, not the number of rounds.

**Under C2′, coverage of the departing client itself, while it is present, is the only allocation lever for its
client-specific component.** Coverage of the others acts only on the shared component. For a shared-*domain* client
(another client with the same ε) this is false by the necessity check in the proof.

**IMP.4 (what the coded algorithms do after departure).** FedNova and COVER as coded drop k from the
renormalisation. In M0 (unclipped, E.R3 assumptions) their post-departure mean-field fixed point θ°' is a function of
b_{−k} only. Hence
```
E‖∇F_π(θ°')‖² ≥ π_k² E tr Cov(b_k | b_{−k}) = π_k² [ tr Cov(ε_k) + E tr Cov(m_k(ψ) | b_{−k}) ].
```
The coded algorithms' stationary mean therefore pays the **prior** variance of the client-specific part, while the floor
pays only its posterior, Σ^ε_post. The difference, π_k²E‖E[ε_k | 𝒵^ε_k]‖², is exactly the information client k sent
before leaving, which is the value of memory. The shared part they pay only to the extent b_{−k} leaves ψ uncertain.
This is stated for the stationary *mean* θ°'. The same bound for the stochastic iterate θ_t as t → ∞ also needs
mean-square stability (not proved).

Sketch side channel (addendum item 5): with `sketch="all"` client k's step-0 full-depth gradient enters the frozen A.
Count it as one more pre-departure report in 𝒵_k; the theorem is unchanged and Σ^ε_post shrinks accordingly.

## What this does NOT claim
- Nothing for non-quadratic models. There, pre-departure reports go stale as θ moves (06 Prop 6.2), so the true floor
  is higher.
- No size for the shared term on any real world.
- No claim that memory-based recovery works in practice (06: it failed on the small net).
- No statement comparing COVER with FedNova on the departed client; that is empirical (D1, world L).
- **No GPT-2 evidence of any kind: no departure experiment exists on GPT-2** (world L is small-net only).
- The theory is about the training objective, while every reported metric is held-out CE (addendum item 9), so a
  generalisation link is also missing.

## Empirical status
| assumption | status |
|---|---|
| C1 | model (GPT-2 and the small net are non-quadratic) |
| C2 (r0: no shared component) | **measured-and-violated by construction** in world L (shared `common` teacher shift, `smallnet.make_world` l.86–88) and in world X (shared base-model/language component in every b_k). |
| C2′ (shared + independent client-specific part) | modelling assumption, **untested**. In world L the teacher perturbations lowrank(l, spec_k) are drawn independently per client, with spec_4 = 0.8 against 0.35 for the others and a common scale of 0.5. Whether the *gradient offsets* inherit an additive, independent decomposition (the map from teacher to gradient is nonlinear) is not established. World X: unmeasured. |
| C3 | true by construction in the simulators (participation and crash independent of the data); departure in world L is scheduled, so exogenous |
| first-order report model (IMP.3) | unmeasured |
| world L practical reading | the strong clients (0–2) cover the lower blocks in both arms, so the shared part is learned from them in both. COVER's extra coverage of client 3 adds one more sample of it (IMP.3, last bullet). The client-specific part of client 4 is unrecoverable by any rule after round 15 beyond what its own pre-departure reports carry. |
