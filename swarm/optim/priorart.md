> **Superseded by the primary-source check `01_research/priorart_2026-11-21.md`.** This from-memory list missed
> FedLin, FedShuffle and FedAU, and overstated Charles & Konečný (one common K for all clients).

# Prior-art check (optimizer track), from the author's own knowledge — no search tools used (lead's instruction)

Citations marked **[unverified]** are ones where I am unsure of the venue, year or exact content. The lead should
check them before any external use. "Overlap" says what the paper already covers of our claims.

| work | what it does | overlap with this track | what remains ours |
|---|---|---|---|
| Polyak & Juditsky 1992 (SIAM J. Control Optim.); Ruppert 1988 (tech. report) | iterate averaging gives the optimal asymptotic covariance for any step ∝ t^{-α}, α∈(1/2,1) | the mechanism of O5 / PA | the finite-T identity for heavy ball with *random* gains (O5), its composition with DFC (O5a), and the T=40 evidence |
| Bach & Moulines 2013 (NeurIPS) "Non-strongly-convex smooth stochastic approximation with convergence rate O(1/n)" | constant-step averaged SGD on least squares; variance term independent of conditioning | same "noise term does not depend on the step" fact | federated setting, random reporter sets, saturation filter |
| Jain, Kakade, Kidambi, Netrapalli, Sidford 2018 (JMLR) "Parallelizing SGD for least squares … tail averaging" | tail (suffix) averaging analysis | suffix averaging | – |
| Shamir & Zhang 2013 (ICML) "Stochastic gradient descent for non-smooth optimization: convergence results and optimal averaging schemes" **[unverified exact weights]**; Lacoste-Julien, Schmidt, Bach 2012 (arXiv) weighted averaging ∝ t | polynomial-decay / increasing-weight averaging fixes uniform averaging's sensitivity to early iterates | **PP2's weighting family is known** | the drifting-control-variate-bias reason (O5b) and κ_p = 2(p+1)/(2p+1) trade-off (O5c) in this setting |
| Izmailov et al. 2018 (UAI) SWA | stochastic weight averaging in deep nets | deployed averaged weights | – |
| Caldarola, Caputo, Ciccone 2022 (ECCV) "Improving generalization in federated learning by seeking flat minima" | FedSAM + server-side SWA | **server-side SWA in FL is not new** | the PA weights ∝ η_s from the identity, burn-in rule, DFC composition, exact theory |
| Wang, Liu, Liang, Joshi, Poor 2020 (NeurIPS) FedNova | normalised averaging removes objective inconsistency to first order | T1/O7 quantify what remains | exact factorised fixed point (08 T1), polynomial-degree obstruction (O7) |
| Charles & Konečný 2021 (AISTATS) "Convergence and accuracy trade-offs in federated learning and meta-learning" (arXiv 2020: "On the outsized importance of learning rates in local update methods") **[unverified title details]** | local-update methods on quadratics converge to a surrogate whose minimiser depends on lr and number of local steps | **close to T1's curvature tilt** (deterministic participation) | random participation × random step law factorisation ν_kφ̄_k, T1c/O7 impossibility, O3 gauge identity |
| Malinovsky, Kovalev, Gasanov, Condat, Richtárik 2020 (ICML) "From local SGD to local fixed-point methods" | fixed points of local methods | general fixed-point view | – |
| Pathak & Wainwright 2020 (NeurIPS) FedSplit | FedAvg/FedProx fixed points are not stationary points of the global problem | inconsistency result | – |
| Karimireddy et al. 2020 (ICML) SCAFFOLD | control variates c − c_i | EB-DFC's correction (08) | O1 (gain freedom incl. per-client lr), O3 (bias = Σ(ν̃−π)e), O6 (weights from dynamics) |
| Acar et al. 2021 (ICLR) FedDyn; Zhang et al. 2021 (IEEE TSP) FedPD **[unverified venue]**; Mitra et al. 2021 (NeurIPS) FedLin; Mishchenko et al. 2022 (ICML) ProxSkip/Scaffnew | drift correction by dual variables / control variates, linear convergence | consistency under heterogeneity (DFC's goal) | none of them treat random step counts + reporter renormalisation exactly, or the memory-error gauge |
| Hsu, Qi, Brown 2019 (arXiv) FedAvgM; Reddi et al. 2021 (ICLR) FedAdam/FedYogi/FedAdagrad | server momentum / adaptive server steps | our baseline server (heavy ball) is FedAvgM | in-repo E17: server Adam hurts EB-type estimators; not adopted |
| Jhunjhunwala, Wang, Joshi 2023 (ICLR) FedExP | extrapolated server step from ‖Σy‖² vs Σ‖y‖² (POCS) | server step adaptation (direction 1 family) | – (FedExP adapts the step to client disagreement; we found the noise-optimal answer is averaging, not a bigger instantaneous step) |
| Gu et al. 2021 (NeurIPS) MIFA; Jhunjhunwala et al. 2022 (UAI) FedVARP; Wang & Ji 2023 FedAU **[unverified venue]** | memory of stale updates / participation-aware weights | participation tilt ν | O8(b) HT de-filtering (conditional), O3 |
| Horvitz & Thompson 1952 (JASA) | inverse-probability weighting | O8(b) | – |
| Kish 1965 *Survey Sampling* | effective sample size (Σw)²/Σw² | **O2's n_eff is Kish's ESS of the weights (1−ηh)^i** | its use as the information content of a saturated local run and the 8/9 Kantorovich corollary (O2b) — I know of no FL paper stating it **[unverified absence]** |
| Kantorovich inequality / Pólya–Szegő | (Σpt)²/(Σp Σpt²) ≥ 4mM/(m+M)² | O2b's proof tool | – |
| Woodworth, Patel, Srebro 2020 (NeurIPS) "Minibatch vs local SGD for heterogeneous distributed learning"; Woodworth et al. 2020 (ICML) "Is local SGD better than minibatch SGD?" | upper/lower bounds; minibatch SGD often dominates local SGD on quadratics | consistent with O2 (saturation wastes samples in single-curvature quadratics) | O4 is a Bayes floor for a fixed *sample allocation* with random effects, not an oracle-complexity bound |
| DerSimonian & Laird 1986 (Control. Clin. Trials); Morris 1983 (JASA) | random-effects meta-analysis, EB shrinkage | the bayes track's Prop W / τ̂² | O6 derives Prop W's horizon from the server dynamics |
| Chen, Wu, Hong 2020 (NeurIPS) "Understanding gradient clipping in private SGD: a geometric perspective" | clipping bias vanishes for symmetric gradient-noise distributions | **O9's lemma is essentially their symmetry argument** | the application: clipping is fixed-point-neutral under DFC but not under COVER |
| Robbins & Monro 1951; Kalman 1960 | stochastic approximation, optimal 1/t gains; RLS | the "RLS server" remark | – |

**Bottom line on novelty.**
- PA itself (server iterate averaging), the clipping symmetry lemma and Kish ESS are known tools.
- What is plausibly new, pending a primary-source search:
  - (a) O3, the gauge identity linking SCAFFOLD-type correction errors to the effective-weight deviation (and
    containing FedNova's tilt as λ=0);
  - (b) O6, the derivation of the bias-aware weights' horizon from the heavy-ball/averaging dynamics, with
    participation and saturation factors;
  - (c) O4 numbers as a headroom certificate for this allocation;
  - (d) O7's polynomial-degree impossibility for per-client learning-rate fixes, which is simple and may be folklore
    near Charles & Konečný.
- None of this should be called novel before the search.
