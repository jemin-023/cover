# 12 — Clients that game the weights (strategic clients under COVER, COVER+DC, COVER+DC+DQ)

Direction #2 (2026-11-26). The PS asks that "one data-rich device can't QUIETLY dominate". `02` lists the quiet channels
for honest clients; this note asks what a *self-interested* client can extract from each channel, how much, and which
COVER improvement bounds it. Lean: `lean/Audit/Strategic.lean` (23 theorems, standard axioms only, built 2026-11-26).
Numerics: `swarm/strategic/` (M0-DQ dev block 8200/8210; `summary.txt`). Status labels: **[Lean]** = algebraic core
Lean-verified (theorem names given); **[derived, Lean pending]**; **[numeric]**; **[model statement]** = a statement
about laws that is argued, not formalised.

## 0. Summary

| channel (attacker a) | COVER | COVER+DC (EB-DFC) | COVER+DC+DQ (self-reported n, s²) | fix that bounds it |
|---|---|---|---|---|
| (i) misreport n_a, s²_a | 0 (not read) | ≤ COVER's tilt ν̃_a (s² only moves λ) | **capture: ω_a → 1** (S2) | server-side ŝ² + cap c (ω_a ≤ cπ_a) or τ̂² floor (S4) |
| (ii) steps (fewer) / norm ×c | ω_a ≤ ν_a/(ν_a+M₋ₐ) (steps); → 1 (norm, unclipped) | π_a at λ = 1; ≤ (1−λ)+λπ_a | as DC | report clip C: \|Δθ°\| ≤ ν_aC/(hM₋ₐ) (S0a) |
| (iii) report rate ×r / m Sybils | → 1 / m/(K−1+m) | π_a at λ = 1 / m/(K−1+m) | as DC / Sybil-neutral only if IID | HT weights (rate); identity cost (Sybil: no report-based fix) |
| (iv) z-lie b in the offset memory | none (z unused) | λb(π_a−ν̃_a)/h if it applies its correction; λπ_a(1−ν̃_a)\|b\|/h if not | as DC | consistency gate (S9), offset clip D |
| consistent fake optimum (exaggeration κ) | ν̃_a(1+κ)/(1+κν̃_a) | π_a(1+κ)/(1+κπ_a) | as DC | only a clip radius; indistinguishable from a unique-domain client (S8) |

Main results:
1. **COVER+DC+DQ is fully manipulable by two self-reports (S2) [Lean core].** Claiming n_a → ∞ and an inflated s²_a
   clamps the plug-in τ̂² at 0. The DQ weights then become inverse-variance, and the attacker's weight is 1/(1 + εW) → 1.
   Dev M0-DQ (X): ω̂_a .67 and F_π ×14 (client 0), .78 and ×23 (client 3). The `10` manipulation bound A/κ does not
   cover this, because it assumed the attacker cannot move the noise term of τ̂². Server-side ŝ² plus the cap c = 2
   bring it to ω̂ .20 and ×0.99, at no honest cost.
2. **DC decouples influence from every weight channel (S1) [Lean core].** At exact correction the effective weight is π_a
   whatever the attacker does with steps, norm, rate or s². With shrinkage λ it is (1−λ)ν̃_a + λπ_a, between COVER's
   tilt and the constitution. So weight gaming on COVER+DC can at most restore COVER's own tilt.
3. **The memory adds one channel (S6) [Lean core].** A lie in the first-step gradient is stored in full at any memory
   speed (`memory_lie_fixed`). It shifts every honest client's correction by λπ_a b. If the liar applies its own
   correction, the net bias is λb(π_a − ν̃_a)/h, which is zero when ν̃_a = π_a. If it does not, the bias is
   λπ_a(1−ν̃_a)b/h. The lie persists as (1−γ)^n after it stops (`ewma_residual`). It is not amplified beyond π_a.
4. **Under COVER+DC the inconsistent lies are visible in the ledger (S9) [numeric].** Corrected first-step gradients
   agree across honest clients (T2: every corrected oracle is ∇F_π plus a residual).
   - A gate that excludes a client whose y or z disagrees with the median costs nothing for iid honest clients in M0
     (X .77 = .77 of COVER). It drives the weight of report-bias, z-lie and dynamic-exaggeration liars to ≈ .01–.05,
     which makes lying dominated (`gate_deterrence`).
   - But it fires identically on a genuine unique-domain client, whose messages are bit-identical to a static
     exaggerator's. Excluding that client costs F_π ×34 (X, client 0). So the default is **flag, do not exclude**.
5. **Irreducible: a consistent fake optimum (S8) [Lean core + model statement].** Its effective weight is
   π_a(1+κ)/(1+κπ_a) (→ 1 as κ → ∞). Its messages have the same law as those of an honest client whose optimum is the
   fake one, so no report-based rule can distinguish it. It can only be bounded by a radius on offsets, and that radius
   also clips genuine unique-domain clients.

**Small-net test (2026-11-27, preregistered, seeds 340–359) [numeric].** Capture of COVER+DC+DQ by the n + s² lie:
honest-client xent +.41 to +1.04 nats, attacker weight share .96–.98 (4/4 cells, 20/20 seeds). Server ŝ² + cap 2π cuts it to
+.007…+.079 (80–99 % less) at no honest cost (−.0007/−.0002 vs DQ), but does not neutralise it in 3 of 4 cells: the claimed
n still buys the full cap weight 2p (S4(a)). Main result 1's "neutralise" holds in M0 only with the gate; without it the
guarantee is the bound. `code/results/strategic/conf340_rules.txt`, WORKLOG 2026-11-27.

## 1. Model and threat model

**M0, per curvature direction h** (`08` A1–A4: common H, plain local SGD, COVER allocation, random steps and reporter
sets). Honest client k has optimum θ_k (population) or θ̂_k (empirical, `10` §1). The target is θ* = Σπ_kθ_k.
Mean participation weight ν_k = E[1{k∈R}π_k/π(R)], step filter φ̄_k(ηh) (`08` T1), mean field weight m_k = ν_kφ̄_k,
and normalised tilt ν̃_k = m_k/Σ_j m_j.

**Attacker a** wants the shared model pulled toward its own θ_a. It controls everything it sends: the report y_a, the
first-step gradient z_a, its claimed step count, n_a and s²_a (DQ), its presence and report rate, its number of
identities, and the local objective it actually trains. It does not control other clients or the server.

**Measures.**
- Effective weight ω_a: the coefficient of θ_a in the fixed point θ° = Σ_k ω_kθ_k (when the attack is a weight attack).
- Displacement Δθ° from the honest fixed point (when it is a bias attack).
- Honest cost: the F_π excess (1/2h)·h²Δθ°², and the honest-only excess F_{−a} (target Σ_{j≠a}π_jθ_j/(1−π_a)).
- Gain Γ = ω_a/π_a.

**Hypotheses used throughout.** (H1) a single attacker; (H2) mean-field fixed points (the stochastic-approximation step
from the noisy recursion to its mean is *not* formalised, as in `08`/`11`); (H3) clips, when present, are inactive on
honest clients at the fixed point; (H4) common H. Dropping (H1) is the Sybil case (§5).

## 2. The master identity (S0) and the clipped-report bound (S0a)

**Lemma S0 [Lean: `fp_shift`; added: s nonempty, m_k > 0].** If client k's mean report is m_k(h(θ − θ_k) + β_k), with
persistent biases β_k, the mean-field zero is

```
θ° = Σ_k ν̃_k θ_k − (1/h) Σ_k ν̃_k β_k .
```
Every manipulation is either a change of the weights m_k (weight attack) or a bias β (report attack).

**Corollary S0a (clipped report) [Lean: `clip_displacement_cover`; added: h > 0, ν_a ≥ 0].** Under COVER, an attacker
that sends any y_a with |y_a| ≤ C (constant, state-dependent or adversarial) moves the fixed point by at most

```
|θ° − θ°₋ₐ| ≤ ν_a C / (h M₋ₐ),     M₋ₐ = Σ_{j≠a} ν_j φ̄_j .
```
The bound depends on the clip and on the attacker's participation ν_a, not on its weight π_a. Without a clip, no bound
exists.

## 3. Channel (i): self-reported data quantity and noise

**Prop S1 (π-weighted methods ignore the reports; DC caps the rest at the tilt) [Lean: `dc_eff_between`, `dc_eff_exact`,
with `10` `eff_target`].** COVER reads neither n nor s². COVER+DC reads s² only through the memory error V_k, hence
through λ. By `10` DQ1e the effective weight is (1−λ)ν̃_a + λπ_a. For λ ∈ [0, 1] it lies between ν̃_a and π_a.
So misreporting s² can at most switch COVER+DC back to COVER's tilt. That gains something only for a client with
ν̃_a > π_a (on the GPT-2 law: the always-on client 0 in flat directions, .298 vs .2).

**Theorem S2 (DQ capture by two self-reports) [Lean: `capture_threshold`, `dq_capture`, with `10` `wstar_zero`;
added: D > 0, the other noise terms ≥ 0].** COVER+DC+DQ uses v_k = B s̄²_k/n_k and τ̂²_pop = max(0, [Q − Σp_k(1−p_k)(V_k + v_k)]/(1−Σp²))
(`10` DQ1d), with V_k proportional to the client's reported s²_k. Suppose client a reports
- s²_a large enough that p_a(1−p_a)V_a ≥ Q, so τ̂²_pop = 0 (`capture_threshold`), and
- n_a large enough that v_a = ε.

Then the DQ weights are inverse-variance (`wstar_zero`), and

```
w_a = (1/ε)/(1/ε + W₋ₐ) = 1/(1 + εW₋ₐ) ≥ 1 − εW₋ₐ  → 1      (W₋ₐ = Σ_{j≠a} 1/v_j).
```
Because w* sets both the gauge and the aggregation (`10` DQ1e), θ° → θ̂_a: the attacker *is* the model.
The `10` remark "a false n_k is bounded by (iv)" holds only at fixed τ̂². Inflating s² removes that premise.
*Numeric:* M0-DQ X, attacker client 0 — see §8.

**Prop S3 (no truthful report-dependent weight) [Lean: `report_gain_strict`; `10` `dq_mono`].** If a client's weight is
strictly decreasing in its reported variance, and its pull per unit weight is positive (its offset is nonzero), then
any under-report strictly increases its pull. So truthful reporting is a best response for every type only if the
weight ignores the report. **[model statement]** Moreover n_k is not identifiable from the messages: with
with-replacement minibatches the law of everything client k sends, given θ̂_k, does not involve n_k (`10` §1). So
neither a mechanism nor an audit can recover a lie about n.

**Theorem S4 (bounds for DQ).** Let τ̂² be the value used in the weights.
- (a) **Cap** [Lean: `cap_gain`]. Water-filled weights with w_k ≤ cπ_k (`10` DQ1b(iv), `-dqc`) give an extra pull of
  at most (c−1)π_a|θ_a − θ̄₋ₐ|, whatever is reported. With c = 2 this is the honest DC weight doubled at most.
- (b) **τ̂² floor** [Lean: `dq_floor_ceiling`; added: Σπ = 1, π ≥ 0, v ≥ 0, from `10` `dq_ceiling_simple` and
  `ceiling_mul_tau_le`]. If τ̂² ≥ τ_f > 0, then w*_a − π_a ≤ Σ_{j≠a}π_jv_j/τ_f for every claimed v_a ≥ 0. The bound
  uses only the honest clients' noise.
- (c) **Robust τ̂²** [Lean: `spread_decomp`, `spread_lower`]. The weighted offset spread decomposes as
  Q = Σ_{j≠a}p_j(δ̂_j − m₋ₐ)² + p_a(1−p_a)(δ̂_a − m₋ₐ)². So the attacker cannot push Q below the honest part.
  If the noise term uses a server-side ŝ²_k (the innovation variance of z_k, which the server observes) or
  winsorises V_k at the median, then τ̂² ≥ [Σ_{j≠a}p_j(δ̂_j − m₋ₐ)² − Σ_{j≠a}p_j(1−p_j)(V_j+v_j) − p_a(1−p_a)V_med]/(1−Σp²).
  This is an automatic floor for (b) [Lean: `Dec10.tau_floor_composed`, composed from `spread_lower`; added: 1−Σp² > 0, and the winsorised attacker term ≤ p_a(1−p_a)V_med as a hypothesis].
  The attacker can still add real noise to its own z_a. That inflates ŝ²_a, and with it V_a and v_a together, so it
  lowers its own weight. With n_a also inflated, only the cap (a) remains as a guarantee.

## 4. Channel (ii): steps and norm

**Prop S5 [Lean: `phi_le_one`, `step_weight_max`, `scale_capture`].**
- φ_n(x) ≤ 1 for 0 < x ≤ 2 and n ≥ 1, so extra local steps never raise a COVER weight (`phi_le_one`). Inflating the
  step count is self-defeating. The profitable deviation is *fewer* steps, up to the maximum ν_a/(ν_a + M₋ₐ) at one
  step (`step_weight_max`). GPT-2 law at ηh = .12, attacker client 0: from .122 to .397 (×3.3; Γ = 1.99).
- Claiming fewer steps than were run, or scaling y, is a multiplier c on the report (`08` T1c): ω_a = cA/(cA + M) ≥
  1 − M/(cA) → 1 (`scale_capture`). Only the report clip bounds it (S0a).
- Under DC (Prop S1) both act through the tilt only: zero at λ = 1, at most (1−λ)ν̃_a(c) + λπ_a otherwise.

## 5. Channel (iii): report rate and Sybils

- **Rate** [Lean: `scale_capture` (with c = rate multiplier), `ht_rate_proof`; `11` B2]. Under fixed-step async (`11`
  B1) ν_a ∝ r_aπ_a, so ω_a → 1 as r_a → ∞. Horvitz–Thompson weights π_k/r̂_k with the server-*counted* rate cancel it
  exactly. Under DC the rate acts through the tilt only (S1).
- **Sybils** [Lean: `sybil_share`]. m identities among K − 1 honest clients with a uniform constitution hold
  m/(K−1+m). **[model statement]** m Sybils that add independent fake jitter of size τ to their offsets have the same
  message law as m genuine iid clients whose mean is θ_a. So no report-based rule can detect them, and the constitution
  must be attached to verified identities. DQ is Sybil-neutral only in the IID limit, where w ∝ n and splitting n
  changes nothing; there, Sybils are also harmless.

## 6. Channel (iv): poisoning the offset memory

**Theorem S6 [Lean: `memory_lie_fixed`, `zlie_self_cancel`, `ewma_residual`, `clip_displacement`; added: Σν̃ = 1, h > 0].**
Let the attacker add a persistent b to its first-step gradient z_a.
1. The memory δ̂_a ← δ̂_a + γ(e_a − δ̂_a) converges to δ_a + b for every gain γ ≠ 0. The lie is recorded in full;
   memory speed only sets the time constant (`memory_lie_fixed`).
2. With the gauge-free correction v_k = λδ̂_k − Σ_jπ_jλδ̂_j, every honest corrected gradient gains +λπ_ab. The
   attacker's own correction gains −λ(1−π_a)b.
3. If the attacker applies its correction, S0 gives θ° − θ* = −(λb/h)(π_a − ν̃_a) (`zlie_self_cancel`). This is zero
   when the tilt weight equals the constitution: the gauge-free DC is self-cancelling for z-only lies.
4. If it ignores its own correction and reports freely within a clip C, the displacement is at most
   λπ_a|b|/h + ν_aC/(hM₋ₐ) (`clip_displacement` with β = λπ_ab). The memory term does not depend on M: every honest
   client is shifted equally, so the target itself moves by λπ_ab/h.
5. Persistence: after the lie stops, the residual decays as (1−γ)^n (`ewma_residual`). With the running mean (γ = 1/n),
   a lie of length L leaves Lb/(L+n). Slow memory therefore *persists* a lie but does not *amplify* it: its lever is
   λπ_a ≤ π_a.
6. Its large offset inflates τ̂², which pushes λ → 1 for everyone, so the attacker obtains the full lever λ = 1.

**Offset clip (influence ceiling through the memory).** Clipping each stored offset to D around the robust centre gives
|b| ≤ 2D for an honest-centred client. So |Δθ°| ≤ 2λπ_aD/h + ν_aC/(hM₋ₐ) [Lean: `clip_displacement`].

## 7. The influence ledger (making dominance not quiet)

Per round t and client k, the server logs:
- **W_k,t**: the realised normalised aggregation weight (π renormalised, or w*/cap), times the estimated step filter.
  Its running mean against π_k is the weight-channel share.
- **M_k,t = π_kλ_k|δ̂_k − centre|**: the memory lever, i.e. the shift client k's stored offset imposes on every other client.
- **C_k,t**: the corrected-first-step disagreement ‖(z_k − v_k) − med_R(z − v)‖²/ŝ². Under honest DC this is O(1)
  (T2: every corrected oracle estimates the same ∇F_π).
- **Y_k,t**: the EWMA of (y_k − (z_k − v_k))/ŝ, the self-consistency of a client's report with its own first step
  (identically 0 when a_k = 1).
- The claimed n_k and the weight it bought: w*_k − π_k, and the cap's slack.

**Prop S9 (what it can and cannot detect) [Lean: `gate_deterrence`; detection power numeric].**
- *Can:*
  - every weight-channel dominance (n, s², steps, norm, rate), since W reports the realised weights themselves;
  - every lie that is inconsistent between z, y and the memory (z-lies, report biases, dynamic exaggeration, whose
    offset drifts with θ_t although honest DC offsets are drift-free by `08` T2a);
  - offsets far outside the robust spread.
  If a detected liar is excluded (weight 0) with probability q ≥ 1 − π_a/ω_lie, lying is dominated
  (`gate_deterrence`).
- *Cannot* **[model statement]**:
  - a consistent, static fake optimum inside the honest spread (same message law as an honest client with that
    optimum);
  - jittered Sybils;
  - a false n (unidentifiable, S3). The ledger shows the weight a claimed n buys, so the dominance is visible, but
    the lie itself is not detected.
  So the ledger guarantees that **dominance cannot be quiet**. It does not guarantee that the dominant client is lying.

**Theorem S8 (exaggeration) [Lean: `exaggeration_weight`; added: 1 + κπ_a ≠ 0].** A client that trains toward
θ_a + κ(θ_a − θ°) (consistently in z and y) has, under exact DC, the effective weight ω_a = π_a(1+κ)/(1+κπ_a).
Examples: .333 at κ = 1, .5 at κ = 3 (π_a = .2), → 1 as κ → ∞. Under COVER, π_a is replaced by ν̃_a.
The *static* form (a fixed fake optimum θ_a + κ(θ_a − θ̄₋ₐ) computed once) gives ω_a = π_a(1+κ) [Lean:
`exaggeration_static`]: .4 at κ = 1, .8 at κ = 3.
*Numeric check of the mean-field predictions* (`check_s.py`, literal noisy M0, constant lr, T = 300, S = 2000, seed
8250; `out/check_s.out`):
- S5, attacker client 0 one-step deviation: predicted .121 → .399, measured .123 → .393 (top/low mean).
- S8, under EB-DFC: predicted .50 (dynamic κ = 3), .40 and .80 (static κ = 1, 3); measured .51, .41 and .79.
- S2: the code's weight equals 1/(1 + εW) exactly. Its only bound
is a radius on offsets or reports, and that radius also clips a genuine unique-domain client. This is the strategic
version of the S2/O worlds' unique-domain client (`10` §8).

## 8. Dev numerics (M0-DQ, `swarm/strategic/`; tuned on block 8200 for honest play, attacks evaluated at that point on
8200 and on the out-of-sample 8210; S = 400, D = 16, T = 40; tables `out/tables.txt`, summary `summary.txt`)

These are weights at T = 40, a transient, not the fixed point. So a weight attack under DC is not zero, as it would be
at the S1 fixed point. The two seeds agree to ±.01 in ω̂.

| X world, attacker client 0 (π = .2; ω̂ / F_π ratio) | COVER | DC | DC+gate | DC+DQ | DQ+cap2 | DQ+ŝ²+cap2+gate |
|---|---|---|---|---|---|---|
| honest F_π (× COVER) | 1.00 | .77 | .77 | .77 | .77 | .77 |
| nslie (n and s² lie) | .17/1.0 | .18/1.0 | .18/1.0 | **.67/14.2** | .35/2.7 | **.20/0.99** |
| scale5 (y × 5) | .52/5.1 | .37/2.4 | .37/2.4 | .39/2.9 | .39/2.9 | .39/2.9 |
| step1 (one step) | .36/2.1 | .29/1.4 | .29/1.5 | .30/1.7 | .30/1.7 | .30/1.7 |
| zfree (z-lie, own correction ignored) | .17/1.0 | **.54/7.9** | .01/3.8 | .55/8.1 | .55/8.1 | .02/5.1 |
| fake3 (dynamic exaggeration) | .46/3.5 | .51/5.8 | .04/3.7 | .51/6.0 | .51/6.0 | .05/5.0 |
| fakes1 (static, κ = 1) | .32/1.5 | .37/2.4 | .33/2.4 | .38/2.6 | .38/2.6 | .34/2.7 |
| uniq4 (HONEST unique-domain client) | .16/2.1 | .19/0.97 | **.01/34** | .19/0.95 | .19/0.95 | .01/35 |

- After exclusion, F_π rises because client 0's distribution is part of F_π. The honest-only objective F₋ₐ improves
  (×0.66 for ybias and zfree, ×0.88 for fake3, under the gate).
- Client 3 (weak, p = .6):
  - rate: .35 (COVER) → .28 (DC);
  - scale5: .57 → .41 (DC) → .09 (gate);
  - dynamic exaggeration is *not* stopped (.51), because the C-flag only freezes the memory and the reports stay in.
- **S1 (IID):** with τ̂² ≈ 0 the claim n_a → ∞ alone gets the cap weight .40, as S4 predicts (only the cap holds).
  It is harmless for client 0 (F ×0.99), but costs ×2.3 for client 3, whose real data is small.
- **H:** the DQ arms raise the step-1 and scale gains (client 0 step1: DQ .51 vs DC .34). The cap does not bind on
  these channels.
- **Clips are expensive.** The centred report clip and the offset clip (DC-SAFE, DQ-SAFE) cost ×1.16–1.29 honest F_π
  in X, and they do not stop in-spread biases. So they are not recommended.
- **Ledger, DC, attacker 0, X** (attacker vs max honest):
  - C: 14.5 vs 1.3 (zfree), 2.0 vs 1.0 (fake3), 1.4 vs 1.0 (fakes1, missed);
  - M: .39 vs .14 (zfree);
  - W: .297 vs .255. This is client 0's honest participation tilt (ν₀ = .298), visible every round.

**What stands (dev only).**
- The S2 capture is real and large. Server-side ŝ² plus the cap neutralises it in X/H. In S1 the cap is the binding
  guarantee.
- The z-lie (zfree) is the strongest attack on COVER+DC: ×7.9 in X. That makes the ledger/gate necessary for DC.
- Weight attacks with finite-horizon effects (scale5, step1) remain ×1.4–2.9 under DC. A norm cap relative to the
  client's own history is the untested next step.
- The consistent mild lie (fakes1) is irreducible, as S8 predicts.
