# AUDIT_DISCREPANCIES — verification of every proof and claim

> **Fix pass, 2026-11-22 (second session).** Every A and C item and the claim-level part of B03/B05 has been fixed in
> the source documents; see **§G** at the end for what was changed where. B01, B02, B04 (ledger/process/dangling-link
> items) and C03 (missing `.out` files) were not touched. Sections A–F below are kept as the original log.

Started 2026-11-22. Rule of the first (audit) pass: **no source file was edited**. Every discrepancy, however small, is noted here and
left as found. New files created by the audit: this file, `audit/` (numeric re-checks), `lean/` (Lean 4 + Mathlib
formalisation). Severity: **H** = false or unsupported statement; **M** = proof gap / missing hypothesis that changes what
is proved / status contradiction; **L** = typo, rounding, cosmetic, dangling reference.

Method: (1) every theorem/lemma/proposition/corollary in `02_math/01–08`, `swarm/optim/theory.md`, `swarm/bayes/REPORT.md`
was re-derived by hand step by step; (2) every closed-form number was recomputed (`audit/numeric_checks_1.py`); (3)
quoted numbers were compared with the result files; (4) pure-math statements were then formalised in Lean 4 (status per theorem, hypotheses added and counterexample `example`s in `lean/STATUS.md`).

Sections: A (math), B (status/consistency), C (optimizer notes / tex), D (checked and consistent), E (coverage and what was NOT verified).

## A. Mathematical discrepancies

| ID | Where | Sev | Discrepancy |
|---|---|---|---|
| A01 | `02_math/08_consistency_and_DFC.md` §4 (lines ~205–210), "Why the residual second moment is the right target" | M | The fixed-point formula `θ° − θ* = −H⁻¹(ΣM_k)⁻¹ΣM_k r_k` and `Σ_kω_k r_k = (1−λ)Σω_kδ_k − λΣω_kε_k` omit the gauge term. The correction actually sent is the gauge-free `v_k = λδ̂_k − Σπ_jλδ̂_j`, so the residual is `r_k − Σ_jπ_j r_j`, and `θ°−θ* = −H⁻¹Σ_k(ν̃_k−π_k) r_k`. With the text's formula and λ=0 one gets `θ°−θ* = −Σω_kδ_k = Σω_kθ_k − θ_ref`, which is wrong unless θ_ref = Σπθ_k (θ_ref is "any fixed" point by T2). The correct statement is O3 of `swarm/optim/theory.md`, which therefore contradicts 08 §4. Also "T is COVER's tilt term from T1b" only matches the centred form `Σ(ω−π)r`. |
| A02 | `08` Cor. T1c (lines ~118–122); same sentence in `updates/…tex` T1c | L | Wording only. The doc argues with "two curvatures x₁ ≠ x₂" and then says the ratio condition "fails whenever the step laws differ". At two curvatures that is not true in general (two different laws can give equal ratios at a given pair); it is true for the example used (a deterministic 1-step vs a deterministic 40-step client). The intended conclusion does hold for equality on an *interval* of curvatures: each φ_a is a polynomial of degree a−1 with φ_a(0)=1, so the φ_a are linearly independent, and equality ω=π on an interval forces identical conditional step laws (the same polynomial argument as O7). The doc's implication chain is proved in Lean (`Misc.t1c_ratio`); the interval version is hand-checked. (Context only, not a claim of the doc: φ_a is not monotone on (0,2) for odd a ≥ 3, e.g. φ₃(1.5)=0.25 < φ₃(1.9)=0.303; the doc only uses φ₄₀, which is decreasing.) |
| A03 | `08` §0 item 2, Cor. T1a, `swarm/optim/theory.md` O8(a) step 3 | L | `ν_k = E[1{k∈R}π_k/π(R)]` (08 line 89) sums to P(R≠∅) ≤ 1, not 1 in general. O8 step 3 uses "Σν_k = 1". It holds on the GPT-2 law only because client 0 always reports (p₀=1, q₀=0), which is never stated; the quoted ν=(.298,.256,.217,.136,.093) sums to exactly 1.000. |
| A04 | `08` Lemma T3 (lines ~194–200) | L–M | "second moment (1−λ)²τ² + λ²V_k" requires E δ_k = 0 (centred offsets). δ_k is defined (T2) as `H(θ_ref−θ_k)`, which has a gauge-dependent non-zero mean; "between-client offset variance τ²" is not the same as its second moment. Hypothesis missing. |
| A05 | `02_math/02_failure_modes.md` Cor. 2a (line 50–51) | L | "A client with 60 % of the data among four with 10 % each": 60+4×10 = 100 %, i.e. five clients in total (the numbers 0.90, 0.9506, ρ=0.762 are the five-client values; recomputed OK). |
| A06 | `02` Prop. 4 (line 94–101) | L | Identity needs `P_{S∖{j}} > 0`; "S∖{j} nonempty" is not enough when p∈Δ_K may have zero entries. |
| A07 | `04_guarantees.md` Thm 3(a) proof (line 50–52) | L | The displayed chain "summing absolute values over k gives ≤ Σπ_k(1−λ_k) + Λ ≤ 2Λ" sums only over J; the absent clients' terms (|ω_k−π_k| = π_k for k∉J) are missing from the chain. The conclusion ‖ω−π‖₁ ≤ 2Λ is true (Lean: see L-list), the written chain is incomplete. |
| A08 | `04` Thm 5 table (line ~102) | L | "FedAvg-n (example of 02 Cor. 2a) χ̄² = 3.52": 3.52 is the value for the *half-available* variant with uniform π (recomputed 3.521). For Cor. 2a's headline case (q≡1, w̃=0.90) it is 3.0625. Unlabelled. |
| A09 | `02_math/07_coverage_floor.md` Prop. 7.5 statement (line 268–279) | L | Statement says only `0 < αh < 2(1+β)`; stability also needs `|β|<1` (given only in the proof). |
| A10 | `07` Remark 7.1b (line ~130) | L | "squared error ≈ 1e-30 against the static floor 0.5" is not reproduced by any retained script. Check [7] (`code/results/check_07_coverage.txt`) reports −1.4e-17 against floor 0.1111 for its own (ρ=1, c=0.5, π=1/3) instance; the 1e-30 value exists only in WORKLOG (1.6e-30). |
| A11 | `swarm/optim/REPORT.md` §3 O2 row; `theory.md` O2 (c) | M | REPORT states `n_eff ≤ min(a, (2−x)/x)` for all x; `theory.md` proves the cap `(2−x)/x` only for x∈(0,1]. For x∈(1,2) it is false: x=1.5, a=3, n_eff = 0.4286 > (2−x)/x = 0.3333 (recomputed). |
| A12 | `theory.md` O9 proof step 10 (lines 416–419) | L | The event `{‖n‖ < min(σ_s, c, |c−σ_s|)/2}` is empty (probability 0) when c = ‖s‖, so the strict positivity κ>0 is not established at c = σ_s. Step 1–2 (reflection fixing s) also needs d ≥ 2 (d=1 is trivial but not mentioned). |
| A13 | `theory.md` O6(c) (lines 336–340) | L | The formula with `max(0,·)` imposes ω_k ≥ 0, which is not among the stated constraints; "μ the unique root" is not guaranteed since Σω(μ) is only non-decreasing; feasibility κ·K ≥ 1 is not stated. |
| A14 | `theory.md` O7 (lines 346–363) | L | Statement covers local heavy-ball/Nesterov, but step 3 (exact degree = a, non-zero leading coefficient) is shown only for plain SGD; for momentum only "degree ≤ a" is argued. (The claim itself is true for heavy ball: leading coefficient (−η)^a.) |
| A15 | `theory.md` (M4) vs O5/O6 | L | Notation clash: in (M4) `η_s` is the *server* learning rate and `η_t` the local one; in O5/O6 `η_s` is the *local* rate at round s and `η^{srv}` the server rate. "Polynomial-decay weights" (O5c header) names weights ∝ s^p that *increase* in s. |
| A16 | `theory.md` O2b Remark (line 129) | L | "t_k ranges over a factor of about 80 at x=.045 (a=1 to a=40)": recomputed φQ/S² ratio is 67.5 (74.8 at x=.12). |
| A17 | `08` §2.3 table (line 141) vs §0 item 2 / §6 base table | L | The same-named configuration (X, h=0.6, T=40, tuned) gives COVER = 0.0149 in §2.3 and the §0 item 2 "0.0096 of tuned COVER's 0.0144"; re-running shows the difference is the simulator size: `t1.py` uses `World(·,2000,5000)` → 0.0149, `t3_X.out` (§6 base) → 0.01443. "64 %" (0.0096/0.0149) and "two thirds" (0.0096/0.0144 = 67 %) therefore mix the two. |
| A18 | `08` §0 item 4 (line 45) | M | "S1: … 1.14–1.34× top-only". Table (line 284–288), EB-DFC(π) column vs top-only: 1.14, 1.34, 1.26, **0.99**, 1.19, so the range is 0.99–1.34. The row S1 h_het=.7 beats top-only. |
| A19 | `swarm/optim/REPORT.md` §3 O3 row vs `theory.md` O3 header vs outputs | L | REPORT: "V3 and verify_o3b.py: 7/7 cases"; theory.md: "6/6"; `out/verify_o3b.out` has 6 cases, `out/verify.out` V3 has 3 more. |
| A20 | `swarm/optim/out/verify.out` V3 (gpt2 x=0.12) | L | predicted +0.00551 vs chain +0.00428 (22 % off). The docs call this MC noise and cite verify_o3b (which is consistent), but the retained V3 line itself does not show "within 1–2 se". |
| A21 | `swarm/optim/REPORT.md` §0 item 2 vs §E.3/E.4 | L | "except the incumbent at X h=.2 (+1 %)": E.3 gives .33 → .34 (+3 %), E.4 gives 1.019 (+1.9 %). |
| A22 | `swarm/bayes/REPORT.md` A.0(a) | L | "L0: 0.4508 = 0.36 + 0.09" (sum is 0.45; the left side is a Monte-Carlo value). |

## B. Status / consistency discrepancies

| ID | Where | Sev | Discrepancy |
|---|---|---|---|
| B01 | `PROOF_PACKAGE/ASSUMPTIONS.md`, `NOT_PROVED.md`, `NOVELTY.md` vs `02_math`, `swarm/optim/theory.md`, `swarm/bayes/REPORT.md` | M | PROOF_PACKAGE says "No claim is ACCEPTED yet" and all three ledgers are empty skeletons, while the math files tag dozens of statements [proved]/PROVEN. |
| B02 | `PROOF_PACKAGE/verify/verify.sh` | M | Output is `verify: 0 checks run, all passed` (no `check_*.py` files exist). A vacuous pass message, not evidence. |
| B03 | `ROUND1/ROUND1_ABSTRACT.md` §3 R4, `SUBMISSION.md` lines 65, 97, `03_design/algorithm_spec.md` §6, `ROUND1/COVER_Round1_Submission_v4.pdf` §4 R3 | M | All still assert "uniform π and step normalisation remove the data and step channels" (the PDF says "step multipliers"). `08` §1 row 6 / `updates/…session_update.tex` state this is wrong at the fixed point (T1: only first order in ηh; the availability tilt is untouched). The clipping half of the same sentence ("caps any one device") is repeated in the abstract `.md` and `SUBMISSION.md` line 65 but corrected in the two PDFs ("inactive with one or two reporters"): see B05. |
| B05 | `ROUND1/ROUND1_ABSTRACT.md` vs `ROUND1/COVER_Round1_Submission_v4.pdf` / `Trust_the_Gradient/*.pdf` | L | The `.md` abstract says "clipping each report at twice the median norm caps any one device"; both PDFs say it limits large norms but is not an influence ceiling (inactive with ≤ 2 reporters). The `.md` is stale relative to the PDFs. |
| B04 | Dangling references (files deleted in commit c83c03e or never committed) | L | `AUDIT (2)/` (07 line 16; `01_research/sweep/NOVELTY.md`; `01_research/bib_verification.md`; WORKLOG), `swarm/claims.json`, `swarm/STATE.md`, `swarm/referee/*` (08 line 220, bayes REPORT line 72 `review_C.4`), `swarm/disputes/`, `SWARM_PROMPT`, `GOAL_UPDATE.md`, `METHOD_DIRECTION_*`, "Lemma B1.1"/"Thm B.1" (bayes REPORT; not defined in this repo), "sweep logs in `01_research/sweep/`" (only NOVELTY.md remains). `swarm/prereg/` exists but is empty. |

## C. Findings from the written proofs outside `02_math/` (tex and optimizer notes)

| ID | Where | Sev | Discrepancy |
|---|---|---|---|
| C01 | `updates/2026-11-21_session_update.tex` §5 "O5b/O5c (why polynomial weights, re-derived)" (lines 219–228) vs `swarm/optim/theory.md` O5b/O5c | L–M | The tex derives the factor `(p+1)/(p+½) = 2(p+1)/(2p+1)` as the ratio of *average standard deviation* `∫s^{p−½}/∫s^p` to the final standard deviation, and says "uniform averaging doubles the drifting bias". theory.md defines κ as a *variance* inflation `Var(avg b)/Var(b_t)` from `Cov(b_s,b_u)=ς²/max(s,u)`, which gives the same closed form only after the double integral. The two quantities differ (if errors were perfectly correlated, as the std-averaging calculation assumes, p=0 would give a variance factor of 4, not 2). The final numbers agree; the stated derivation in the tex does not compute what theory.md proves. |
| C02 | `updates/…tex` §0 item 5, `swarm/optim/REPORT.md` §0 item 1 | L | "EB-DFC within 1.8–2.9× of the floor": consistent with REPORT §E.2 (dev seeds), but handcalc's own table (`swarm/optim/handcalc.md` H2, which is the source of the tex's O4 line) gives 1.9 / 1.9 / 3.3 for EB-DFC and 1.8 / 1.6 / 1.7 for Prop W. Different seed blocks quoted for the same claim. |

## D. Items that were checked and found consistent (so the check is on file)

Recomputed with `audit/numeric_checks_1.py`, the `code/results/check_*.txt` files, hand algebra, or Lean:
Cor 2a (0.90, 0.9506, ρ=0.762, 1.58×, 4.75×, exact rationals in `lean/Audit/Misc.lean`); contraction ratio 0.44 (0.4395);
Thm 1 example 0.333; §8 payload 12,288 floats / 49,152 B; 368,640×4 B = 1.47 MB; 5.05× heterogeneity ratio; φ̄/ω table of
T1a; Prop 7.5 numbers (19, 19.67, 19.95; .33→.40); Prop 7.3 R* (both forms); Prop 7.4 formulas (hand + Lean); DL variance
formula (03 §6); `E Q` formula in the tex; O2 `n_eff` closed form and hand case; O2b hand case (.992 at u=.5), worst case
0.9161 ≥ 8/9 (grid 0.9323); O3 hand case; O4 closed forms and handcalc H1–H3, H5–H7 arithmetic; O5b κ(1,30)=1.8668;
O5c table (1.2, .556, …); Remark 7.1b numbers 0.067/0.111/0.040 against `check_07_coverage.txt` [7]; 04 verified-checks
numbers (3.52, 0.84, 0.83, 0.263<0.274<0.312, 2.5e-15); LM1/LM2 headline numbers in `code/results/lm/*analysis.txt`
(−0.116, 9/10, Wilcoxon .042, t p .013, −0.037, per-client diffs); `r4_weights.txt` numbers; algorithm_spec GFLOP ratios.
No discrepancy found in those.

## E. Coverage — what was and was not verified

Verified step by step (hand + numbers; Lean where the content is deterministic algebra, see `lean/STATUS.md`, 45
theorems at the time (145 at the 2026-11-25 rebuild), only the three standard axioms): all numbered results of `02_math/01–08`, `swarm/optim/theory.md` (O1–O9, Lemma 0),
`swarm/bayes/REPORT.md` (A0–A7, B1, N1/N2, G, W), the proof sketch of Thm 5, the tex session update, ROUND1 abstract,
the two Round-1 PDFs (theory sections), `03_design/algorithm_spec.md`, `README.md`.

**Not** verified (stated plainly): the ~1,600-line `WORKLOG.md` experiment record beyond the headline numbers quoted in
`SUBMISSION.md`/README; the empirical tables of `SUBMISSION.md` §5 (only spot-checked against `code/results`); the
literature claims in `01_research/` (`priorart_2026-11-21.md`, `sweep/NOVELTY.md`, `references.bib`: no network access to
the cited papers was used); `ARCHITECTURE.md`; external citations (Donahue–Kleinberg, Belkin–Hsu–Xu, FedNova/FedLin
theorem numbers, DerSimonian–Kacker Eq. 2.3, Kulinskaya et al.) were taken as stated; probabilistic theorems
(posterior formulas, Gaussian minimax, Wishart moments, Thm 7.1/7.1s/7.1′/7.2 information arguments) were re-derived by
hand but not machine-checked; all Monte-Carlo and training results are empirical and were not re-run.

## F. Evidence-file cross-checks done after the first pass

- `08` §6 robustness table (all 17 rows × 3 columns EB-DFC(π) / RE weights / SCAFFOLD.5, both ratios): matches `swarm/conductor2/t9.out` exactly. The RE-weights arm there is `make_ebdfc(0.05,"dlraw")`.
- `08` §6 base table: COVER/top-only/equal-steps/SCAFFOLD(λ=1)/SCAFFOLD best-λ/DFC λ=1/EB-DFC/EB-DFC+RE all match `t3_*`–`t8_*`, `t10_*.out` (RE row = `dlraw` arm: .00643/.00624/.00260). Note: `t7_*.out` also contains a different arm `EB-DFC dl` (X .0084, H .0073, S1 .0028); the doc's "random-effects weights" row uses `dlraw`.
- `08` §2 "Numerical check" table: reproduced by re-running `swarm/conductor2/check_tilt2.py` (predicted/MC 0.00653/0.00649, 0.01935/0.01896, 0.01295/0.01260, top-only 0.18440/0.18093). **No `.out` file for it is retained** (nor for `t0/t1/t2`, nor for `check_tilt.py`): reproducible only by re-running (C03 below).
- `swarm/optim/REPORT.md` E.4 vs `prereg_7100.md`: applying the written rules to the E.4 numbers gives C1 PASS (3/3 base ≤ .97; max base .960 ≤ 1.02; stress max 1.019 ≤ 1.03), C2 PASS (3/3 ≤ .97; max 1.003 ≤ 1.02), S1 non-regret met for C1 (.49, .86), not met for C2 at h=.2 (1.10): as the report states. The rule's edge clause is applied (cells flagged provisional).
- `swarm/bayes/` evidence files named in its REPORT (`exp1_base.out`, `exp1_fresh6100.out`, `exp1_rob_cross.out`, `exp1_weights.out`, `exp1_gate_baw.out`, `exp1_baw_rob.out`, `diag_*.out`, `checks_*.out`) all exist.

| ID | Where | Sev | Discrepancy |
|---|---|---|---|
| C03 | `02_math/08` §2 numeric table (cites `check_tilt2.py`) and §2.3 table (cites `t1.py`, `t2.py`) | L | No retained output files (only scripts; none for `t0/t1/t2/check_tilt*`). Re-running reproduces them: `check_tilt2.py` gives 0.00653/0.00649, 0.01935/0.01896, 0.01295/0.01260, top-only 0.18440/0.18093; `t1.py` (X) gives COVER .0149, noiseless .0115, noiseless+full-participation .0106, oracle full-s noiseless+full-part .0100; `t2.py` gives equal-step cases 0.00000 and step counts (40,20,10,4,2) 0.00960. All match the doc. The only issue is that the outputs were not kept. |
| C04 | `ARCHITECTURE.md` lines 202–212 | L | "weak devices' domains improve by 0.16–0.30 nats" (LM1 X, no clipping: per-client diffs −0.30/−0.155 in `lm1_X_analysis.txt`) is placed next to "strong devices' domains lose 0.03–0.05 nats" (LM2, with clipping, SUBMISSION line 40). The LM1 strong-domain loss is 0.06–0.14; LM2's weak-domain gain is −0.34 (`lm2_analysis.txt` M3). The two numbers come from different runs. |

## G. Fix pass (2026-11-22) — what was changed

None of the discrepancies made a main result false. The two places where a written formula or bound was wrong (A01, A11)
and the places where the proof used an unstated hypothesis (A03, A04, A06, A09, A12, A13) were repaired by correcting
the formula or adding the hypothesis; the corrected statements are the ones the Lean files already prove.

| ID | Fix (file → change) |
|---|---|
| A01 | `08` §4: the aggregate argument now uses the gauge-centred residual and O3's form θ°−θ* = −H⁻¹Σ_k(ν̃_k−π_k)r_k with ν̃_k = (ΣM_j)⁻¹M_k; the excess is (1−λ)²T + λ²E_ε with T = (1/2h)Σ(ν̃−π)²τ² (= T1b at λ=0) and E_ε = (1/2h)Σ(ν̃−π)²V_k. The gauge θ_ref drops out because Σ(ν̃−π)=0. Matches `Optim2.gauge_identity`. |
| A02 | `08` Cor. T1c and tex T1c: split into (i) two curvatures — fails for the 1-step vs 40-step example, not for every pair of laws; (ii) an interval of curvatures — forces identical conditional step laws (polynomial/degree argument written out). |
| A03 | `08` T1 statement and T1a: Σν = P(R≠∅), = 1 on the GPT-2 law because client 0 always reports; ω → ν/Σν. `theory.md` O8(a): fixed point Σνθ/Σν. |
| A04 | `08` Lemma T3: centred-offset hypothesis E δ_k = 0 stated, with the gauge θ_ref = c that makes it hold in the random-effects model, and the caveat that unequal λ_k do not cancel a common component (O3 Remark 1). |
| A05 | `02` Cor. 2a: "five clients, one with 60 %, four with 10 % each". |
| A06 | `02` Prop. 4 and the sentence after it: hypothesis P_{S∖{j}} > 0. |
| A07 | `04` Thm 3(a) proof: absent clients' terms Σ_{k∉J}π_k added to the chain. |
| A08 | `04` Thm 5 table: 3.06 (all present, w̃₀ = .90) and 3.52 (half-available), both with uniform π. |
| A09 | `07` Prop. 7.5 statement: |β| < 1 added. |
| A10 | `07` Remark 7.1b: 1.6e-30 attributed to the WORKLOG reproduction; retained check [7] (−1.4e-17 vs 0.111) cited. |
| A11 | `swarm/optim/REPORT.md` O2 row: cap (2−x)/x restricted to x ∈ (0,1], counterexample x=1.5, a=3 given. |
| A12 | `theory.md` O9 step 10: replaced by a continuity argument (pair sum P continuous, P(0) = 2min(σ_s,c)σ_s > 0, P ≥ 0), valid for every c > 0 including c = σ_s; d = 1 noted in step 2. |
| A13 | `theory.md` O6(c): 0 ≤ ω_k stated as a constraint; m_k+v_k > 0 and Kκ ≥ 1 assumed; root existence shown; μ may be non-unique, ω is unique. |
| A14 | `theory.md` O7 step 3: exact degree a shown for heavy ball (leading coeff. (−η)^a) and Nesterov ((−η)(−η(1+β))^{a−1}); checked numerically for a ≤ 8. |
| A15 | `theory.md` (M4) and O1, O5: server rate renamed η^{srv} throughout (stray η_s^{srv} typo fixed); O5c header "polynomially increasing weights". REPORT §0 item 2 likewise. |
| A16 | `theory.md` O2b Remark: "about 67 (75 at x = .12)". |
| A17 | `08` §0 item 2 and §2.3: both quote 0.0096/0.0149 = 64 % from the same simulator size; the 0.0144 base-table value is labelled. |
| A18 | `08` §0 item 4: "0.99–1.34× top-only". |
| A19/A20 | `theory.md` O3 header and REPORT O3 row: 6/6 (`verify_o3b.py`) + 3 V3 cases, with the 22 %-off single chain stated and not called re-run. |
| A21 | REPORT §0 item 2: "+3 % (E.3), +1.9 % (E.4)". |
| A22 | bayes REPORT A.0(a): "Monte-Carlo 0.4508 ≈ 0.36 + 0.09 = 0.45". |
| C01 | tex O5b/O5c: derivation replaced by the covariance (variance-inflation) calculation of theory.md; note on why the std-averaging shortcut is a different quantity; "doubles the variance of the drifting bias term". PDF rebuilt (tectonic, 5 pages as before). |
| C02 | REPORT §0 item 1 and tex O4: seed block named (dev seeds 7000) and handcalc H2's 1.9/1.9/3.3 cited. |
| B03/B05 | `ROUND1/ROUND1_ABSTRACT.md`, `SUBMISSION.md` R4, `03_design/algorithm_spec.md` R4: "step normalisation removes the step channel" → "to first order in ηh only" with a dated correction note citing T1; abstract's "caps any one device" corrected. The submitted PDFs (`ROUND1/*.pdf`, `Trust_the_Gradient/*.pdf`) were **not** changed. |

Not fixed: B01 (empty PROOF_PACKAGE ledgers), B02 (vacuous `verify.sh` pass), B04 (dangling references), C03 (no
retained `.out` for `check_tilt*`, `t0–t2`), C04 (ARCHITECTURE.md mixes LM1/LM2 numbers).
Lean check of the fix pass: every mathematical change above is formalised in `lean/Audit/Fixes1–3.lean`
(29 theorems, standard axioms only; table in `lean/STATUS.md`), including the new arguments A02(ii), A12, A13, A14
and C01. Only A10, A15, A19, A20, C02 (citations/notation) have nothing to formalise.

## H. Independent review (2026-11-25) — findings and fixes
Nine clean-context reviewers (`lean/REVIEW_2026-11-25.md`). No Lean theorem was false; the items below are doc errors or
Lean citations that did not support the doc.

| ID | Where | Sev | Discrepancy → fix |
|---|---|---|---|
| R01 | `02_math/10_data_quantity.md` Lemma DQ2 | M | Claimed `a_eff=(Σc)²/Σc² ∈ [1,a]` and `Var_WOR ≤ Var_WR` under 0<ηh<2. False for 1<ηh<2 (c_j=(1−ηh)^{a−1−j}/a alternates in sign): a=2, B=1, n=6, ηh=3/2 gives c=(−1/4,1/2), a_eff=1/5, Var_WOR=29/80 σ̂² > Var_WR=5/16 σ̂². Lean `wor_le_wr` was right (assumes c≥0) but the doc never stated it. **Fixed:** claims restricted to ηh≤1 (`cpath_dq2`), counterexample stated (`dq2_counterexample`); identity, factorised form and a_eff≤a hold for all ηh. |
| R02 | `02_math/10_data_quantity.md` R4 | M | Cited `client_risk_iid`, which was the tautology `0·x+y=y`. **Fixed:** `client_risk` instantiates `client_decomp` + `second_moment`; `client_risk_iid` is its τ²=0 case. |
| R03 | `02_math/10` DQ1, (v) | L | "minimised uniquely" and "w*_k decreasing in v_k" were cited to Lean that proved only minimality and a cross-client comparison. **Fixed:** `dq_unique`, `dq_mono_own`. |
| R04 | `02_math/06` Prop 6.3 | L | Lean `protected_radius` needs `P ≥ 0` (P=−10τ², s=0 breaks the ⇔); doc and STATUS omitted it. **Fixed** in both. |
| R05 | `02_math/09` | L | K*≈0.538 cited to a Lean theorem proving only K*>½; "iff ≥ 2 reporters" proved one way; "bias exactly q" (only before truncation); K4 "unbiased" (ratio of expectations only); τ̂² "Lean-verified" (independence encoded as diagonal C). **Fixed:** `ReviewDrift.k05_*`, `one_sub_sq_*`, `gainfloor_V_tendsto`; wording corrected. |
| R06 | `swarm/optim/REPORT.md` O2 row, theory O2(c), A11 | L | "For x ∈ (1,2) the cap n_eff ≤ (2−x)/x fails" is true only for odd a: n_eff−(2−x)/x = −2(2−x)u^a/(x(1+u^a)) > 0 iff u^a < 0. At x=1.5: a=2 → 0.20, a=4 → 0.29 (both ≤ 1/3); a=3 → 3/7. **Fixed** in REPORT and theory; Lean `ReviewOptim.cap_fails_iff_odd`. `Fixes1.a11_cap_fails` (a=3) was already correct. |
| R07 | theory O2b, O5b, O6, O7, O9; 07 Prop 7.5; 04 Thm 5; 03 Cor 3.2, Lemma 5.1; 08 T3 | L | Lean citations covered less than the text implied. **Fixed:** new Lean (`O2b_efficiency`, `kappa_eq_one_iff`, `propW_*`, `hb_variance_of_yw`, `thm5_chain`) and explicit scope labels; probabilistic steps marked [derived, Lean pending]. |
| R08 | `swarm/optim/theory.md` O8(a′), tex T1a/T3 | L | ‖ν−π‖² should use ν/Σν (equal only on the GPT-2 law); tex not updated for A03/A04. **Fixed.** |

## H2. 02_math/12_strategic_clients.md vs lean/Audit/Strategic.lean (logged 2026-11-26)
The Lean statements add premises that the doc does not state explicitly. Until the doc is updated, read the doc
items with these premises:
- S0a `clip_displacement_cover`: |y| ≤ C (the clip bound is binding on the report).
- S6/S7 `clip_displacement`: |y| ≤ C and |β| ≤ B.
- S2 `capture_threshold`: Q ≤ p_a(1−p_a)V_a.
- S4 `cap_gain`: w_a ≤ c·p_a (the cap holds for the attacker's weight; the doc says "none").
- S9 `gate_deterrence`: 1 − π/ω ≤ q (the detection probability is at least this level).
Action: add these premises to the doc statements at the next edit of 02_math/12.

## I. Status claims vs `lean/STATUS.md` (logged 2026-11-28, claims pass before the midway report)
Under the `agent.md` rule (from 2026-11-22) only Lean-checked claims may be called proved. A judging-panel review found
docs that called hand-proved items "proved" or "Lean-verified". Fixed on 2026-11-28 as follows:
- `README.md` (status block): "Theory, Lean-verified: coverage floor (`02_math/07`), tilt theorem T1". `lean/STATUS.md`
  lists 7.1(a)(b), 7.1s, 7.1′, 7.2, 7.4's risk formula, 7.6 and T1's mean recursion as **not formalised**; only
  `Misc.sq_sum_ge` (Cor 7.1a), `Misc.borrow_iff`/`borrow_factor` (7.4 consequence), Props 7.3/7.5 and
  `Misc.t1_fixed_point` are in Lean. Now: "derived, Lean pending" for the floor and T1's recursion; algebraic cores named.
- `SUBMISSION.md` §4 theorem tags and §6 claims table: "[proved]" (hand proofs) relabelled "[derived, Lean pending]",
  except Props 7.3 + 7.5 ("proved in Lean", theorems named). Claims-table rows 1, 2 (`02_math/02` Thm 2, Cor 2d) have no
  Lean row and are now "derived, Lean pending".
- `updates/2026-12-01_midway_report.md`: "coverage lower bound ... all proved in Lean" → algebraic cores only; also
  removed "converges in all worlds" (contradicted by LM7/LM8 blow-ups) and stated that LM8's trust region was not adopted.
- `ROUND2/COVER_Submission_v5.tex`: marked SUPERSEDED (its line "Every algebraic step of Theorems 1–3 ... is proved in
  Lean" is accurate only for the algebraic steps; Theorem 3 is COVER+DC, which was dropped).
Open gap (cannot be closed in Mathlib at reasonable cost, per `agent.md`): the probabilistic parts of Thm 7.1/7.1s/7.1′
(independence, Gaussian minimax, conditioning) stay hand-checked + numerically checked (`check_07_coverage.txt`, [1a]–[7]).

## J. Derivations of 2026-12-05 .. 07 vs `lean/Audit/Dec09.lean` (logged 2026-12-09)
Docs: `research/2026-12-05_b_workstream/*` (B), the gap audit of 2026-12-03 (branch `research/gap-audit-2026-12-03`),
`research/2026-12-06_failure_regimes/*` (branch `research/failure-regimes-2026-12-06`), `code/results/lm/prereg_lm11.md`,
`prereg_lm12.md`. Lean statements add the premises below; wrong doc statements are corrected as noted.

| ID | Where | Sev | Discrepancy -> fix |
|---|---|---|---|
| J01 | B report D3 ("median-clip envelope allows pull up to nκ²/(κ²+n−1) = 2.29–2.5"), gap audit M3, `lean_wishlist.md` L6 | M | The bound holds only for the **equal-norm** case (gap audit wording: "equal-norm envelope"): the other `n−1` reports have norm ≥ c, the clipped one ≤ κc, updates orthogonal, equal voices. A median clip alone gives only that half the reports are ≥ the median: norms (κc, c, c, 0, 0) at n = 5, κ = 2 give pull 10/3 > 5/2 (`Dec09.envelope_needs_equal_norm`). **Fixed** in the B report (equal-norm tag and caveat); the gap-audit and wishlist texts live on their branches and need the same wording at merge. The 2.29 / 2.5 numbers are the equal-norm values (`envelope_numbers`). |
| J02 | gap audit M3 ("reaching 1.25 needs κ ≈ 1.16") | L | Exact: κ² = 4/3 (n = 5, κ ≈ 1.155) or κ² = 15/11 (n = 4, κ ≈ 1.168) (`envelope_numbers`). 1.16 is between the two; M0's κ = 1.15 sits at the n = 5 value. Wording only; fix on the gap-audit branch. |
| J03 | B note `d5_d6_cost_wallclock.md` (FLOP check) | L | "full-depth + **one** recomputed block forward (173.9 + 4.8) ≈ 699 GFLOP": 173.9 GFLOP is the matmul forward of **all 12** blocks (12 × 14.49); one block is 14.5. The 699 figure is right (`Dec09.gpt2_flops`, `ckptStep` recomputes all blocks). **Fixed** (wording). |
| J04 | B report D6 table ("WAIT-40 28.3 × D") | L | `E / r_min` with the printed speeds 1.41 is 28.37 (`Dec09.wait_table`: in (28.3, 28.4)); the script's 28.32× includes its 3.61 s vs 3.59 s round overhead. Rounded/truncated numbers, no change of conclusion. |
| J05 | B note D3 ("LOO and Shapley coincide at first order; any semivalue equals a_k for an additive game") | L | Lean proves Shapley and LOO for the quadratic game (`qgame_shapley`, `qgame_loo`, `first_order_coincide`); the "any semivalue" statement is not proved (not needed). `b` must be symmetric (true for a symmetric Hessian, `attrB_symm`); the Taylor remainder of a non-quadratic loss is outside the Lean statement. |
| J06 | B note D3 (`s_k ≈ q_k`) | L | Lean proves `s_k = q_k` for **exactly** orthogonal updates (`share_orthogonal`); the near-orthogonal approximation (r = 0.965 / 0.97 on GPT-2 rows) is numeric only. Doc already says "approximation". |
| J07 | B note D3 (renormalised LOO) | L | Needs `Σ_j w_j = 1` and `w_k < 1` (doc: implicit). The sign-flip condition is now explicit: `Σ_{j≠k} a_j > (1−w_k)a_k/w_k` (`renorm_loo_flip`). |
| J08 | B note D7 (FedProx "saturates near ‖∇f‖/μ") | L | Lean: `‖e_K‖ ≤ ‖g‖/μ` for constant gradient and `ημ ≤ 1` (an upper bound, equality only as K → ∞); `(1−ημ)^K ≤ exp(−ημK)` needs `ημ ≤ 1` too. Consistent with the doc's use; the doc's "≈" is an inequality. |
| J09 | B note D7 (FedAdam regimes) | L | Lean covers the first bias-corrected step (`m = Δ`, `v = Δ²`); the multi-round behaviour with β2 = 0.99 and a non-bias-corrected `v` is not formalised and stays [derived, Lean pending]. |
| J10 | `lean_wishlist.md` L1, 02_math/07 Thm 7.1′ | L | Lean's Schur-complement floor (`schur_trace_floor`) needs `D = Σ_{O_kO_k}` invertible (doc: pseudo-inverse) and positive semidefinite; Thm 7.1(a) is proved from the two orthogonality facts that independence + mean 0 give (`offset_floor`). The Gaussian minimax step of 7.1(b), Gaussian conditioning and the through-training argument remain hand-checked + numeric. |
| J11 | prereg LM11 / LM12 ("PASS needs about 16/20 wins", "9–10 of 10") | L | These are the **sign-test** thresholds under Holm over 3 (`sign_test_facts`); the preregistered one-sided exact Wilcoxon test can pass with fewer wins when the shifts are large (the prereg says "or a large paired shift"). No change to the rules. |
| J12 | owner-a `D6_RESOURCE_AND_STRAGGLER_PLAN.md`, `D10_PRIVACY_AND_ISOLATION_DESIGN.md`, midway report 2026-12-07, regimes R0-R7, `register.csv` | - | Inventories, protocols and measured/simulated numbers (arithmetic on measured inputs, e.g. 614 528 B per shard, "pull 0.3× vs 2.9×"): no derivation to formalise. Their only closed forms (clip envelope, update amplification `A_k = w_kτ_eff/i_k`, weak-only share, SecAgg/DP facts in `02_math/13`) are covered by `Dec09.envelope_pull`, `amplification_identity`, `weak_share_table` and `Audit.Privacy`. |
