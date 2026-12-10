# Finals checklist (written Tue 9 Dec 2026; finals Mon 15 Dec). Owners: A = Surabhi, B = Tarun, C = Jemin

Status comes from the repo, the branches and the Kaggle accounts as of 9 Dec, not from asking A or B. Tick items yourselves and correct anything that is wrong.

**Hard dates (revised: work runs to Sat 13).** Fri 11 noon: last GPU launch (kernels take 3-5 h plus queue time). Sat 13 noon: last fetch and last analysis. Sat 13 evening: code freeze, tag, deck and report final. Sun 14: timed dress rehearsal (all three, offline), USB, Q&A. Mon 15: finals.

## 0. The floor: a working demo (PS_TEAM_PLAN floor rule was due TODAY, Tue 9 evening)
It is NOT met: M4, own-shard mounts and `demo.sh` are absent at HEAD. Rule: C pauses research and joins A until this is green.

- [ ] **M4** (A, C helps): COVER-rtr2-r0-clip + PP2 in `cover_fl`; `tests/test_m4_final.py` green; in-process result equals the Flower result. Today it is COVER-clip without a trust region, which is the most fragile arm when strong nodes are killed. Due Thu 11 at the latest (was Wed 10).
- [ ] **Own-shard mounts in Compose** (A): each container sees only its own shard. Needed for the "data never leaves the device" claim. Due Wed 10.
- [ ] **`demo.sh`** (A): one offline command: 5 nodes, COVER vs FedAvg-n, kill a node, rejoin. Due Wed 10; dry run Thu 11.
- [ ] **Live dropout check** (A): `dropout_check.py` against current main (never run on it), plus the Compose monitoring harness smoke test (A3). Needs a CPU Docker image rebuild from latest main: A asked for authorisation, so Jemin must say yes (check disk first, see risks).
- [ ] **Fallback recordings** (A runs, B launches the GPU part): X, L, QX x 2 arms x 3 seeds, replayable (~2 T4-h). Due Thu 11 evening.
- [ ] Merge A's PR #18 (draft, research docs only) after review. Do not let it block code.

## A: Surabhi
- [ ] Everything in section 0.
- [ ] Per-node wall time and RAM under container CPU limits (feeds D5/D6).
- [ ] D10: state the shard-isolation design and its limit (clip needs per-client norms, which conflicts with SecAgg). Report the sketch finding honestly: `client_sketch` (226 MB per client at init) is the most exposed surface (update-alignment AUC 1.000 on the tiny model).
- [ ] Code freeze and tag Sat 13 evening; images and recordings on USB Sun 14 (two copies). Demo must be green by Thu 11 (not Wed) so Fri-Sat is bug-fixing and rehearsal only.
- [ ] Live-kill test of the 3-minute demo script, including "what if a laptop dies on stage" (fallback recordings).

## B: Tarun
- [ ] **Dashboard**: merge `dashboard/v1` (still unmerged); switch the pull flag to the absent-rounds = 0 definition and make per-client gain vs the untrained model the primary view (today it flags COVER's weak devices in 100 % of Q/QX runs); wire it to `demo.sh`. Freeze Sat 13.
- [ ] **Cost numbers fixed**: upload accounting must count `rep` and `raw` (about 2x the "+26 %") and the 226 MB sketch at init. Per-report memory x1.9 and upload x6 stay.
- [ ] **Convergence figure**: loss vs round, perplexity framing, from LM12-D dense curves (3 seeds, X) once fetched; FedAvg-n shown at its tuned lr0 (0.02), not the untuned one.
- [ ] **Results table + index** (LM3-LM12, SCALE2, LM13) with provenance (device, precision, commit, prereg md5). One canonical `lm9_wd0.jsonl`.
- [ ] **Fix stale text** in the B docs and the deck: "never tuned" (now tuned, edge at lr0 0.02), SCALE2 "unread" (failed its rules), LM9 L "incomplete" (complete), seed table (used: 0-270, next fresh seed 271), README PP2-in-Q claim (R6).
- [ ] **Experiment operations**: launch and fetch kernels with C; keep the quota ledger for the 3 Kaggle accounts (~30 GPU-h per account per week, 2 sessions at a time).
- [ ] Failure-regimes: with C, decide whether G1/G2 get a confirmatory run (needs a prereg and fresh seeds from 271, not 500-549). If not, the deck states them as dev probes.

## C: Jemin
**GPT-2 runs (status 9 Dec)**
- [x] LM12-A/B/D fetched and read: tuned FedAvg-n (lr0 0.02), COVER wins -0.267 X, -0.288 QX, 20/20. WAIT-E non-inferiority FAIL (upper CI +0.0208 vs +0.02).
- [x] C5 (N = 20, K = 5; 50 runs; kernel `iiitpune/iitb-lm12c`). Fetched and read 10 Dec: **ALL PASS** (C5a vs FedNova-clip -0.118, C5b vs tuned FedAvg-n -0.203, C5c vs NoWeak -0.304; 10/10 each, Holm p 2.9e-3).
- [x] LM13-A (lower-lr0 FedAvg-n grid; `pandeyysurabhi/iitb-lm13a`). Fetched and read 10 Dec: winner moved to lr0 0.00632, eta_s 3.1623 (X F 3.0765, QX 3.0985); rerun **B1pp X -0.261, B2pp QX -0.263, 20/20, PASS**. Caveat: eta_s 3.1623 is the upper edge of a 2-point eta_s grid, so "tuned FedAvg-n" = best of a 6 x 2 grid, eta_s optimum not established.
- [ ] LM12-E bf16 device check: **do not run on the laptop GPU** (the user's rule, 10 Dec). Laptop attempt stopped at 4/6 runs (rows kept, not analysed; `prereg_lm12.md` amendment). Kaggle T4 lacks bf16, so it can't stand in. Runs only if d1 comes back online; otherwise it's dropped and the deck says so.
- [x] P2 baselines FedProx / FedAdam / MIFA / trimmed mean (`alibabawan/iitb-lm13p2`, 124 runs). Fetched and read 10 Dec: **COVER beats all 4 in X, 20/20 each, Holm p 3.8e-6** (d -0.267 / -0.257 / -0.253 / -0.230); QX 5/5 each (descriptive). Small grids (2-6 configs), local lr0 inherited.
- [ ] **SCALE3 TinyLlama-1.1B: IN PROGRESS, claimed by Tarun, do not relaunch or duplicate.** Prereg `code/results/lm/prereg_scale3.md` frozen 10 Dec, seeds 271-280, 30 runs. Kernels `iiitpune/iitb-scale3` (seeds 279-280, COMPLETE), `alibabawan/iitb-scale3` (275-278, running) and `pandeyysurabhi/iitb-scale3` (271-274, running; done ~04:00 11 Dec). Tarun's agent fetches, runs `code/lm/analyze_scale3.py`, logs and pushes. Early look (not the test): COVER PP2 below both baselines on seeds 279-280.
- [ ] Optional if GPU is available: G1/G2 confirmatory, G3/G4 (toy-backed, 5.1 T4-h), AdamW probe (~1 T4-h). All need a frozen prereg first. Next fresh GPT-2/TinyLlama seed **281**. Note that alibabawan and pandeyysurabhi each have 2 sessions in use until about 04:00 11 Dec.

**Lean (agent.md rule)**
- [x] Unmerged 25 Nov review merged (commit 7fe063c) and 66 new theorems for the Dec 5-7 derivations added in `lean/Audit/Dec09.lean` (commit 7c53b89). Verified 9 Dec by re-running `lake build Audit`: exit 0, 5784 jobs; 356 theorems, no `sorry`/`admit`/`axiom`/`native_decide`; 355 on the three standard axioms, `lora_b_memory` on `propext` only. Log: `lean/axioms_2026-12-09.log`.
- [ ] Spot-check 3-4 of the new Dec09 theorems against their doc statements (the added premises are logged in `STATUS.md` and `AUDIT_DISCREPANCIES.md` section J, J01-J12).
- [ ] Doc fix to carry over (J01): the clip envelope n*kappa^2/(kappa^2+n-1) holds only for equal report norms (counterexample: norms (2c, c, c, 0, 0), pull 10/3 > 5/2). Fixed in the B report; the gap-audit and failure-regimes `lean_wishlist.md` wording on B's branches still needs it. Do not put the unqualified envelope on a slide.
- [ ] Still [derived, Lean pending] (stay labelled on slides): Taylor remainder / s_k ~ q_k approximation, FedAdam multi-round beta2 argument, Gaussian minimax of Thm 7.1(b), bandwidth Monte Carlo, Clopper-Pearson two-sided and Wilson values.
- [x] 10 Dec (Tarun): 3 more pending items proved in `lean/Audit/Dec10.lean` (gap-audit two-world bound, 12 S4(c) composed tau floor, 13 P7c arithmetic); full build on a Kaggle CPU kernel: exit 0, 5786 jobs, 364 theorems, standard axioms only, no sorry (log `lean/axioms_2026-12-10.log`). Merged docs re-tagged against Dec09 (J01 equal-norm wording applied in gap audit + wishlist).
- [ ] Final `lean/STATUS.md` check Sat 13 morning (only if new derivations appear, e.g. from P2 or C5 analysis).

**Records**
- [ ] WORKLOG entries for LM12 results, the C5 amendment, LM13-A, d1 status (nothing logged after 7 Dec 19:20).
- [ ] Commit (as jemin-023, no Claude trailers): LM11/LM12 files, scripts, preregs, FINALS_CHECKLIST, compiled research. Merge A's and B's branches; push only when you say so.

**Deck, report, Q&A**
- [ ] Deck v1 Wed 10, v2 Fri 12, final Sat 13: one slide per PS phrase; results; Lean scope; team slide.
- [ ] Honest negatives on slides: LM9 P1-X FAIL, SCALE2 FAIL (1 of 6 seeds diverged), WAIT-E B4 FAIL, COVER needs weak devices to hold most of a domain's data (win -0.165 at share 1.0, about 0 at 0.5), small cost when devices are alike (+0.01 to +0.03), worst client (wiki) not lifted, wire cost and sketch leak.
- [ ] Wording rule: claims on slides are Lean-checked, preregistered-and-passed, or labelled exploratory. "Beats tuned FedAvg-n" = lr0 0.02 chosen on a grid; C5 and P2 not yet read.
- [ ] Report PDF Sat 13 (rule 4: no arXiv or other publication before finals). Update `judge_QA.md` with the new results.
- [ ] Q&A rehearsal Sun 14: privacy, cost, tuned baselines, why drop-weak and wait baselines lose or tie.

## Cross-team
- [ ] Wed 10 evening check-in (15 min): is the floor green? If not, all three work only on the demo.
- [ ] Sun 14 dress rehearsal: offline laptop, timed, someone other than the presenter runs the kill/rejoin.
- [ ] Decide who presents what and who handles judges' Q&A on each of A / B / C topics.

## Risks
- Laptop disk is 98 % full (~5 GB free): Docker image rebuilds, recordings and the USB copy may not fit; clear space first.
- d1 offline; only three Kaggle accounts with weekly quotas. Anything launched after Fri 11 noon may not return in time.
- Kaggle kernels can sit queued for hours (lm12b waited more than 1 h).
- No new GPT-2 claim without a frozen prereg; a late result that is not preregistered goes on the slide as exploratory.
