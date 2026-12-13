# D10 (privacy) agent log, 2026-12-12/13 (local time IST)

- Sat 23:18 read CLAUDE.md, agent.md, AGENT_BRIEF_D8_D10, KAGGLE_LEDGER. Lean WSL setup still running (status: "still running").
- 23:20 read research/d10/D10_FINAL_RESEARCH_REPORT.md (A1/A2 numbers), 02_math/13_privacy_secagg.md, code/lm/fedlora.py,
  dc_arms.py (server_round, sg_step), fedlora_dc.run_ref, lm13_run.py (patch pattern), make_d7x.py, kaggle_lm13p2/kernel.py,
  small-net harness research/d1/2026-12-11_stability/sc_smallnet.py, code/smallnet.py, code/kill/dfc_smallnet.local.
- 23:25 created this folder. Spawned the Haiku literature agent (general-purpose, model haiku, effort medium), brief = questions (a)-(e).
- 23:30 literature agent done: README.md, 34 sources, 23 verified by fetch. Spot-checked 3 claims against my own knowledge of
  the papers (Halko et al. Thm 1.1 bound [1 + 4 sqrt(k+p)/(p-1) sqrt(min(m,n))] sigma_{k+1}; Andrew et al. eta_C = 0.2,
  sigma_b = m/20, geometric update; LiRA Table I CIFAR-10 8.4% TPR at 0.1% FPR): all three consistent; nothing looked off, so no
  second Haiku call. Gap: no fetched theorem for a secure median from indicator sums (Giskard 2606.19129 snippet only).
- 23:40 pip install --user transformers==5.20.2 peft==0.21.2 (py3.14) for CPU-only checks (no GPU use on the laptop).
- 23:45 advisor review of the plan (see IDEAS.md): primary MIA = shard-level (members from the client's shard, non-members from the
  same domain's test pool), batch-level secondary; score per-client view AND SecAgg-sum view in the same run; r0 min-norm is a
  second per-client-norm dependency; weak clients under COVER send full-depth 1-batch updates (two-sided COVER vs FedAvg-n).
- 23:35 d10_smallnet.py written on the sc_smallnet SAFE2 harness; check: SAFE2 F identical to sc_smallnet.run (seed 7000), attack
  instrumentation neutral, SA (count bisection) F identical. Dev 7000-7009 (dev1.jsonl): Dpc 0.855, Dagg 0.263, Ddiff 0.925,
  membership near chance except weak clients' batch level (~0.58-0.60).
- 23:46 prereg_sa_smallnet.md + rules_sa.py frozen (frozen_md5.txt), confirmatory seeds 7100-7139 launched.
- 23:47 Lean: D10SecureClip.lean written (18 theorems). WSL Mathlib cache download stalled at 38% (log unchanged 35 min) ->
  Kaggle CPU fallback: code/lean_kaggle_d10 (builds only Audit.D10SecureClip + #print axioms), dataset iiitpune/iitb-d10-lean-src
  (first `datasets create` calls returned SSL EOF but the dataset was created), kernel iiitpune/iitb-d10-lean pushed 23:55.
- 23:55 small-net confirmatory: ALL PRIMARY H1-H5 PASS (conf_sa_rules.txt): H1 max |dF| 0; H2 Dpc 0.892; H3 Dagg 0.264 (drop
  0.629); H4 Ddiff 0.944 (160 pairs); H5 weak-client batch MIA 0.584 -> 0.566, p 2.8e-9. Descriptive: COVER weak clients'
  per-client batch MIA 0.573/0.595 vs FedAvg-n 0.524/0.550; FedAvg-n single-reporter cells 3.4% vs COVER 0.7%.
- 00:00-00:28 (13 Dec) pre-push checks: CPU tiny world: COVER attack hook neutral (xent 3.01296 on/off); range finder on real
  GPT-2 seed 100: overlap mean 0.983, worst layer 0.913 (checks/rfcheck_cpu.txt); S attack path runs (checks/
  sketch_attack_check.txt); analysis dry-run (checks/dryrun_analysis_synthSA.txt) found 2 bugs, fixed before freeze: G1 not
  recorded when < 2 paired seeds; failed COVER-SA runs were excluded instead of failing G1 (prereg says they fail). COVER-SA
  tiny-world row == COVER row (3.3545374832754065). Advisor: smoke COVER-SA without --attack, single-GPU fallback, one command
  per (arm, seed) interleaved -> make_d10.py patched.
- 00:28 frozen_md5_gpt2.txt written; 00:30 pushed pandeyysurabhi/iitb-d10-k1 (341-350), iiitpune/iitb-d10-k2 (351-360).
- Lean via Kaggle CPU: v1 noncomputable + shadowed `hi` + parse errors; v2 `Matrix.transpose_sum` unknown; v3 only `rf_power`
  left (rw sum_comm pattern). v4 (Finset induction) staged; push refused (would be a 2nd extra kernel on iiitpune, ledger rule 1).
  WSL Mathlib cache still stalled at 3492/9117. -> Lean pending.
- 03:17 k1 COMPLETE (30/30 runs, smoke ok, 2 GPUs). Rows -> code/results/lm/d10/. Frozen analysis on k1 only (interim, n 10):
  G1-G6 PASS (G1 +0.0004, UB +0.0024), G7 FAIL (global MIA client 0 0.801). k2 still QUEUED. interim_k1_analysis.txt.
- 03:25 Lean v4 pushed as pandeyysurabhi/iitb-d10-lean (k1 done -> rule 1 allows one extra kernel there).
- 03:40 Lean v4 rc 0, 18 theorems, standard axioms only; Audit.lean/Axioms.lean/STATUS.md appended; SA1-SA7 -> [proved, Lean].
