# D13: Statistical rigour and reproducibility for few-seed, heavy-tailed ML experiments with blow-ups (federated learning focus)

Research date: 2026-12-05. Tags: **[abs]** means only the abstract or landing page was read. **[abs+text]** means the full text was extracted (pdftotext) and grepped, and the claim was checked against it. **[search]** means the claim rests on a web-search summary and was not checked against the primary text. **computed** means an exact binomial calculation done in this session with awk for n = 20. These are numerical checks, not Lean-verified, and need Lean-pending labels if they move into a REPORT, paper or deck (agent.md rule).

---

## Q1. Statistics with few seeds: what the canonical papers recommend and which paired tests suit heavy-tailed data

### Takeaway
The few-seed literature agrees on four points. Report interval estimates rather than point estimates or bare p-values. Use robust location (IQM or median-type) or distributional summaries, since means are fragile under outliers. Use paired designs with seeds shared across arms. Treat bootstrap CIs with suspicion below about 20 samples. For 20 paired seeds with one-sided blow-ups, the assumption-light primary is the sign test or win proportion (= Bouthillier's paired P(A>B)) with an exact binomial CI. The order-statistic CI for the median difference goes with it. Hodges–Lehmann/Wilcoxon should be secondary, because it assumes symmetric paired differences, and blow-ups break that assumption.

### Cited Findings
**Agarwal et al. 2021, "Deep RL at the edge of the statistical precipice" (NeurIPS 2021 Outstanding Paper; arXiv 2108.13264)**
- Problem: aggregate scores reported as point estimates ignore the uncertainty from a few runs. 3–10 runs per task are typical in deep RL. The paper offers three tools that are "easily applicable with 3–10 runs per task" — [arXiv 2108.13264](https://arxiv.org/abs/2108.13264) [abs+text]
- Table 1 recommendations: (i) interval estimates via **stratified bootstrap CIs**; (ii) **performance profiles** (score distributions) instead of tables; (iii) the **IQM** as the aggregate, plus average **probability of improvement** and **optimality gap** — [arXiv 2108.13264](https://arxiv.org/abs/2108.13264) [abs+text]
- Stratified bootstrap: runs are resampled with replacement *independently within each task*, the statistic is recomputed, and the process is repeated. The **percentile** method gave the best coverage among basic, BC, BCa and percentile (Fig. 6). "With 3 runs, bootstrap CIs underestimate the true 95% CIs and might require a larger nominal coverage rate" — [arXiv 2108.13264](https://arxiv.org/abs/2108.13264) [abs+text]
- Resample counts: 50,000 for aggregate metrics, 2,000 for pointwise bands and probability of improvement (App. A) — [arXiv 2108.13264](https://arxiv.org/abs/2108.13264) [abs+text]; same values in the [rliable README](https://github.com/google-research/rliable) [abs]. The rliable repo was archived (read-only) on 15 Oct 2025 — [rliable](https://github.com/google-research/rliable) [abs]
- IQM is the "25% trimmed mean": it drops the bottom and top 25% of runs and averages the middle 50%. It is robust to outliers yet more statistically efficient than the median — [arXiv 2108.13264](https://arxiv.org/abs/2108.13264) [abs+text]
- **Probability of improvement** P(X>Y) = (1/M) Σ_m P(X_m > Y_m). For task m with N and K runs it is computed with the **Mann–Whitney U-statistic**: P(X_m>Y_m) = (1/NK) Σ_i Σ_j S(x_i, y_j), where S = 1 if x>y, ½ if tied, 0 otherwise. This is an *unpaired* estimator. "Unlike IQM and optimality gap, this metric does not account for the size of improvement." It counts as significant if the CI excludes 0.5 and as "meaningful" if the upper CI exceeds 0.75, following Bouthillier — [arXiv 2108.13264](https://arxiv.org/abs/2108.13264) [abs+text]
- The paper explicitly recommends CIs and effect sizes and avoiding dichotomous significance tests (p < 0.05) — [arXiv 2108.13264](https://arxiv.org/abs/2108.13264) [abs+text]
- On Atari 100k, folk wisdom says "20 or 30 runs are enough". The CI on the sample median suggests 50–100 runs are needed, while IQM needs far fewer runs to detect a given lift — [arXiv 2108.13264](https://arxiv.org/abs/2108.13264) [abs+text]

**Bouthillier et al. 2021, "Accounting for variance in ML benchmarks" (MLSys 2021 per the arXiv comment; arXiv 2103.03098)**
- Variance from data sampling, initialization and hyperparameter choice changes results markedly. Randomizing *more* sources of variation (not only init) brings a cheap, biased estimator closer to the ideal one, at 51× lower compute — [arXiv 2103.03098](https://arxiv.org/abs/2103.03098) [abs+text]
- Init-only seeding, the dominant practice, helps the standard error little. Randomizing all non-HPO sources ("FixHOptEst(k,All)") is by far the best cheap estimator. They also measured "numerical noise" with 200 runs at fixed seeds, because one pipeline could not be made bit-reproducible — [arXiv 2103.03098](https://arxiv.org/abs/2103.03098) [abs+text]
- **Decision rule: probability of outperforming.** P(A>B) is "the proportion of successes R_A,i > R_B,i" over **paired** runs. Conclude that A is better only if the result is **significant** (CI lower bound > 0.5) **and meaningful** (CI upper bound > γ). The recommended γ = 0.75, "robust across all case studies". CI by **non-parametric percentile bootstrap** over pairs (K resamples, take the α/2 and 1−α/2 percentiles). The test builds on the Mann–Whitney test (Perme & Manevski 2019) — [arXiv 2103.03098](https://arxiv.org/abs/2103.03098) [abs+text]
- Sample size: to detect P(A>B) > 0.75 with α = β = 0.05 needs **29** trainings (Fig. C.1). Detecting P(A>B) < 0.6 is "unpractical" (more than 500 trainings) — [arXiv 2103.03098](https://arxiv.org/abs/2103.03098) [abs+text]
- "Pairing is optional but is highly recommended to increase statistical power". Pairing means the same seed for A and B in each pair, covering every source of variation — [arXiv 2103.03098](https://arxiv.org/abs/2103.03098) [abs+text]
- Footnote caveat: the percentile bootstrap "should generally be good for distributions of P(A>B) … below 0.95" — [arXiv 2103.03098](https://arxiv.org/abs/2103.03098) [abs+text]
- In simulation, the average-difference comparison was very conservative (false positives under 5%, false negatives around 90%). P(A>B) gave about 5% FP and about 30% FN even with the cheap biased estimator — [arXiv 2103.03098](https://arxiv.org/abs/2103.03098) [abs+text]
- Recommendations (§5 / conclusion): (1) randomize as many sources of variation as possible; (2) prefer multiple random splits to a fixed test set; (3) account for variance when concluding; (4) "highlight not only the best-performing procedure, but also all those within the significance bounds" — [arXiv 2103.03098](https://arxiv.org/abs/2103.03098) [abs+text]

**Dror et al. 2018, "The Hitchhiker's guide to testing statistical significance in NLP" (ACL 2018, DOI 10.18653/v1/P18-1128)**
- Decision tree: if the test statistic's distribution is known (e.g., normal, checked with Shapiro–Wilk or KS), use a parametric test (paired t). If not and the data are small, use a sampling-free non-parametric test (sign, Wilcoxon signed-rank). If not and the data are large, use bootstrap or randomization (permutation) — [ACL P18-1128](https://aclanthology.org/P18-1128/) [abs+text]
- Sign test: tests equal medians of matched pairs. It assumes only i.i.d. pairs and a continuous difference distribution, and it ignores the magnitude of differences — [ACL P18-1128](https://aclanthology.org/P18-1128/) [abs+text]
- Wilcoxon signed-rank: **"Its null hypothesis is that the differences follow a symmetric distribution around zero"**; it uses ranks of |differences|, so it has more power than the sign test — [ACL P18-1128](https://aclanthology.org/P18-1128/) [abs+text]
- The paired bootstrap "is less effective for small test sets", since it assumes the sample represents the population — [ACL P18-1128](https://aclanthology.org/P18-1128/) [abs+text]
- Survey: most ACL 2017 papers that tested significance used Student's t-test, often where its assumptions fail — [ACL P18-1128](https://aclanthology.org/P18-1128/) [abs+text]

**Dror, Shlomov & Reichart 2019, "Deep Dominance" (ACL 2019, P19-1266)**
- DNN comparison should compare *score distributions* across seeds and hyperparameters, not single scores. The paper proposes the **Almost Stochastic Order (ASO)** test (del Barrio et al. 2018). The violation index ε_W2 lies in [0, 1], and A is declared better if min ε < 0.5. Smaller ε means closer to full stochastic dominance (ε = 0) — [ACL P19-1266](https://aclanthology.org/P19-1266.pdf) [abs+text]
- It reviews the Reimers & Gurevych criterion P(X_A ≥ X_B) > 0.5 and finds it lacking. In worked examples ASO separated models where a Mann–Whitney U-test was insignificant (p = 0.46) — [ACL P19-1266](https://aclanthology.org/P19-1266.pdf) [abs+text]

**Colas, Sigaud & Oudeyer 2018, "How many random seeds?" (arXiv 1806.08295)**
- Tutorial on power analysis for Welch's t-test and the bootstrap CI test. It recommends Welch over the equal-variance t-test — [arXiv 1806.08295](https://arxiv.org/abs/1806.08295) [abs+text]
- Empirically, with N < 10 the bootstrap test's real false-positive rate (around 10%) was double the nominal 5%. **"A bootstrap test should not be used with less than 20 samples."** The t-test slightly under-states Type-I error on non-normal (bimodal) data — [arXiv 1806.08295](https://arxiv.org/abs/1806.08295) [abs+text]
- Pilot-study SDs from n = 5 under-estimate σ, which leads to an under-estimated N; in their example N = 7 instead of 17. Choose N "systematically larger than what the power analysis prescribes" and set α < 0.05 — [arXiv 1806.08295](https://arxiv.org/abs/1806.08295) [abs+text]
- Notes that the FWER grows with the number of experiments and recommends Bonferroni for multiple comparisons — [arXiv 1806.08295](https://arxiv.org/abs/1806.08295) [abs+text]

**Henderson et al. 2018, "Deep RL that matters" (AAAI 2018; arXiv 1709.06560)**
- 10 runs of the same configuration, split into two groups of 5 seeds, gave learning curves that differed significantly (TRPO HalfCheetah: t = −9.09, p = 0.0016). Some papers reported top-N trials — [arXiv 1709.06560](https://arxiv.org/abs/1709.06560) [abs+text]
- Proposes bootstrap CIs (10k resamples, pivotal method), bootstrap power analysis (apply a lift such as ×1.25 and count the share of significant resamples), 2-sample t and KS tests. The "most important step" is to report all hyperparameters, implementation details, setup and evaluation method for baselines *and* new methods. Baselines should match their original reported results — [arXiv 1709.06560](https://arxiv.org/abs/1709.06560) [abs+text]

### Inferences
- **The project's "wins 19/20" is exactly Bouthillier's paired P(A>B) estimator.** Report it as P̂ = 0.95 with an exact CI rather than as a bare count. Computed: Clopper–Pearson 95% two-sided CI for 19/20 has lower bound **0.751** (Wilson [0.764, 0.991]). That clears the 0.5 significance bar. For 18/20 the CP lower bound is 0.683, and for 16/20 it is 0.563. Note that n = 20 is below Bouthillier's recommended n = 29 for γ = 0.75 at α = β = 0.05, so a non-rejection is weak evidence of no effect.
- **Bouthillier's "meaningful" bound is lenient at n = 20.** His rule is: significant if the CI *lower* bound > 0.5, and meaningful if the CI *upper* bound > γ. Computed with two-sided 95% CP: the upper bound for 11/20 is 0.769, which exceeds 0.75, and for 10/20 it is 0.728. So at n = 20 the meaningfulness condition holds from 11/20 wins and adds almost nothing beyond significance, which needs about 15/20. A stricter rule, CP **lower** bound > γ = 0.75, is met by 19/20 (0.751) but not by 18/20 (0.683). Preregister which version is used.
- **The t-interval should not be primary.** With kurtosis around 14 and *one-sided* blow-ups, the paired differences are right-skewed. The mean is pulled toward blow-ups, and t coverage is poor in skewed small samples (Colas found t under-states Type-I error on non-normal data). The estimand "mean paired difference" also mixes two phenomena (see Q2).
- **Wilcoxon/HL assumptions.** Wilcoxon's null and the distribution-free validity of the HL (Walsh-average) CI assume differences symmetric about their centre (Dror 2018). Under skewed differences, HL estimates the *pseudo-median*, and its CI is not a CI for the median. Keep HL as a robust secondary location estimate and label it as the pseudo-median.
- **Assumption-light primary location CI: order-statistic CI for the median paired difference.** Computed for n = 20: [x(6), x(15)] has exact coverage **95.86%** ([x(5), x(16)] 98.8%; [x(7), x(14)] 88.5%). It needs only independent pairs and a continuous distribution, which matches the sign-test assumptions.
- **Bootstrap with n = 20** sits at Colas's minimum of 20. Use the percentile method (Agarwal Fig. 6) and say that coverage may be below nominal. Prefer exact binomial or permutation methods for the primary decision.
- **IQM of paired differences** (a 25% trimmed mean, dropping 5 pairs at each end for n = 20) is a reasonable secondary aggregate that follows Agarwal. With n = 20 it drops up to 5 blow-ups, so report it next to the blow-up count, never alone.
- **Exact sign-test p-values for n = 20 (computed, one-sided):** 15/20 → 0.0207; 16/20 → 0.0059; 17/20 → 0.00129; 18/20 → 2.0e-4; 19/20 → 2.0e-5; 20/20 → 9.5e-7. The exact Wilcoxon minimum two-sided p is 1.9e-6.

### Gaps
- Ulmer et al.'s "deep-significance" package recommends an ASO threshold (often quoted as ε < 0.2). This was not fetched, so treat it as unverified.
- Primary statistical references for the HL estimator / Walsh-average CI (Hodges & Lehmann 1963) and for the coverage of the order-statistic median CI were not fetched. The claims above come from textbook knowledge plus the computed binomial coverage.
- No paper found in this session quantifies few-seed CI coverage *specifically* for kurtosis-14 paired differences. A project-specific simulation (resampling the observed differences) would close this.

---

## Q2. Reporting failures and blow-ups jointly with location

### Takeaway
No ML methods paper read here gives a canonical "failure plus location" protocol. Good practice combines established pieces. (a) Preregister a blow-up definition. (b) Report the blow-up rate per arm with exact or Wilson intervals, and because the design is paired, report the **discordant pairs** too. (c) Report location on all pairs with robust methods (median/sign), and on non-blow-up pairs only as a labelled secondary. (d) Optionally use a composite or rank-based outcome in which a blow-up is the worst outcome. Large-LLM papers report divergences narratively, as logbooks, restart counts and interventions, rather than as rates with CIs.

### Cited Findings
- Brown, Cai & DasGupta 2001 (Statistical Science, DOI 10.1214/ss/1009213286) say the Wald interval's coverage is erratic. They recommend **Wilson or equal-tailed Jeffreys for small n (≤ 40)** and Agresti–Coull for larger n — [doi.org/10.1214/ss/1009213286](https://www.doi.org/10.1214/SS/1009213286) [search]; [Project Euclid PDF](https://projecteuclid.org/download/pdf_1/euclid.ss/1009213286) [search]
- Clopper–Pearson's "ultra-conservatism" and width is attributed to Agresti & Coull 1998 — [PMC7531056](https://pmc.ncbi.nlm.nih.gov/articles/PMC7531056) [search]
- Agarwal et al. recommend performance profiles (the full score distribution with bootstrap bands) because benchmark scores are often "heavy-tailed, multimodal, or possess outliers", and point or interval estimates of mean or median "paint an incomplete picture" — [arXiv 2108.13264](https://arxiv.org/abs/2108.13264) [abs+text]
- Henderson et al. flag reporting top-N of several trials as a misleading practice — [arXiv 1709.06560](https://arxiv.org/abs/1709.06560) [abs+text]
- LLM practice: the OPT-175B paper released a training **logbook**. Secondary summaries report about 35 manual and 70+ automatic restarts over about 2 months, divergences correlated with the fp16 dynamic loss scalar collapsing to 0 and final-layer activation-norm spikes, and gradient clipping lowered from 1.0 to 0.3 — [arXiv 2205.01068](https://arxiv.org/abs/2205.01068) [search]; [summary](https://glennklockwood.com/garden/OPT-175B) [search]. A blog's "70+ loss spikes" figure conflicts with these restart counts, so it is unreliable [search].
- Wortsman et al. 2023 reproduce large-scale Transformer instabilities (attention-logit growth, output-logit divergence) in **small** models at high learning rates. They measure stability as **learning-rate sensitivity** of the final loss rather than a divergence rate, and show that qk-layernorm and z-loss mitigate these instabilities — [arXiv 2309.14322](https://arxiv.org/abs/2309.14322) [abs+text]

### Inferences
- **The 13.9% figure is one-sided.** Computed for 0/20: the one-sided 95% Clopper–Pearson upper bound is **13.9%**, the *two-sided* 95% CP upper bound is **16.8%**, Wilson (two-sided) gives **16.1%**, and the rule-of-three gives 15%. "0/20 → rate < 13.9%" is correct only if labelled "one-sided 95% upper bound". For 1/20 the two-sided CP upper bound is 24.9%.
- **Blow-ups form a paired binary outcome.** Per world, report the 2×2 table (A blows up? × B blows up?) on the shared seeds. Compare arms with an **exact McNemar test** on the discordant pairs, not two independent CP intervals. The comparison reduces to a binomial test on b/(b+c), and with few events it has little power. Say so, and give the CP interval for each arm's marginal rate.
- **Conditional effect is secondary.** "Effect given neither arm blew up" conditions on a post-treatment event. It changes the population and can be biased if an arm's blow-ups remove its worst seeds. Label it as such, and also give the unconditional robust effect on all 20 pairs.
- **Composite or rank options.** (i) Define a capped outcome, min(Δ, cap), with a preregistered cap. (ii) Use a "blow-up = worst rank" rule and run the sign or Wilcoxon test on the ranks. The sign test already treats a blow-up as one loss regardless of size, which suits heavy tails. (iii) A win-ratio style hierarchy (first: did either arm blow up? then: loss difference). This mirrors clinical-trial hierarchical composites (the "win ratio" of Pocock et al. 2012, *European Heart Journal*; not fetched or verified this session).
- A **performance-profile plot** of the 20 paired differences per world (ECDF with the blow-up threshold marked) shows both phenomena at once and follows Agarwal's recommendation.

### Gaps
- No ML or RL methods paper read this session prescribes a joint failure-rate plus effect estimand. The recommendations above adapt clinical and biostatistics practice.
- The exact OPT-175B restart counts were not checked against §2.5 of the paper. The figures come from a search summary.
- No source was found on how FL papers report divergent runs or client blow-ups.

---

## Q3. Multiplicity: Holm vs BH vs gatekeeping for many preregistered rules

### Takeaway
Clinical-trial practice, as codified by the FDA 2022 guidance, maps directly onto the campaign setting. Put the claims you would cite as confirmatory into a **small primary family**. Control FWER across all confirmatory families together, using Holm within a family and **gatekeeping or fixed-sequence** between families. Label everything else exploratory, and use BH-FDR only there. With 20 paired seeds, a consistent effect (≥ 18/20 wins) survives even a Bonferroni correction over 41 rules, so strict FWER control costs little for strong effects.

### Cited Findings
- FDA "Multiple Endpoints in Clinical Trials", final guidance, Oct 2022, finalizing the 2017 draft — [FDA guidance page](https://www.fda.gov/regulatory-information/search-fda-guidance-documents/multiple-endpoints-clinical-trials) [search]; [FDA PDF](https://www.fda.gov/media/162416/download) [abs+text]
- Secondary endpoints: "Positive results on the secondary endpoints can be interpretable if there is first a demonstration of a treatment effect on the primary endpoint family … The overall Type I error rate should control for the primary and secondary endpoint families all together." The guidance also advises limiting the number of secondary endpoints — [FDA PDF](https://www.fda.gov/media/162416/download) [abs+text]
- Methods listed in the appendix: Bonferroni, Holm, Hochberg, prospective alpha allocation, fixed-sequence, fallback, gatekeeping, truncated Holm/Hochberg for parallel gatekeeping, and graphical approaches. Bonferroni and Holm are "assumption-free". Hochberg is more powerful than Holm but needs distributional assumptions. The FDA text contains **no** mention of FDR or Benjamini–Hochberg (computed grep count 0) — [FDA PDF](https://www.fda.gov/media/162416/download) [abs+text]
- **Fixed-sequence:** endpoints are tested in a prespecified order, each at full α, and testing stops at the first failure. "If a hypothesis in the sequence is not rejected, statistical significance cannot be achieved for the endpoints planned for the subsequent hypotheses, even if they have extremely small p-values" (their example: p = 0.59 then p = 0.001 means the second is not significant) — [FDA PDF](https://www.fda.gov/media/162416/download) [abs+text]
- **Gatekeeping** (Dmitrienko et al. 2008): hierarchically ordered families, usually primary then secondary. Serial gatekeeping: if all primaries succeed, the secondary family is tested at full α by any prespecified FWER method within the family (e.g., Holm). Parallel and tree-structured variants exist — [FDA PDF](https://www.fda.gov/media/162416/download) [abs+text]
- Benjamini & Hochberg 1995 (JRSS-B 57(1):289–300, DOI 10.1111/j.2517-6161.1995.tb02031.x): FDR is the expected share of false rejections among rejections. It equals FWER when all nulls are true and is smaller otherwise, giving more power. The step-up rule p(i) ≤ q·i/m was proved under independence. Benjamini–Yekutieli 2001 covers arbitrary dependence at lower power — [Wikipedia: FDR](https://en.wikipedia.org/wiki/False_discovery_rate) [search]; [TAU record](https://cris.tau.ac.il/en/publications/controlling-the-false-discovery-rate-a-practical-and-powerful-app-2/) [search]
- Colas et al. recommend Bonferroni when running N_E experiments — [arXiv 1806.08295](https://arxiv.org/abs/1806.08295) [abs+text]. Bouthillier notes that Dror et al. 2017's "improves on all datasets" rule controls multiplicity well for few datasets, while Demšar's Wilcoxon/Friedman approach has little power at 3–5 datasets — [arXiv 2103.03098](https://arxiv.org/abs/2103.03098) [abs+text]

### Inferences
- **Mapping to campaigns.** Primary family: the 1–3 claims the paper or submission rests on, e.g., "COVER+DC beats baseline on world W". Use Holm within it. Secondary family (gate-kept): tested only if the primary family succeeds, with Holm within. Fixed-sequence suits naturally ordered claims, e.g., "non-inferiority, then superiority" or "small scale, then larger scale". Exploratory: everything else (most of the ~41 rules), reported with unadjusted p-values and BH q-values, and labelled exploratory. Make the family structure part of the preregistration.
- **Uncorrected, 41 independent tests at α = 0.05 give FWER 1 − 0.95^41 ≈ 0.88** (computed). Holm *within* each campaign does not control error across campaigns. If any claim is pooled across campaigns, the error budget has to be pooled too, or claims must be restricted to within-campaign families declared in advance.
- **Power cost is small for consistent effects** (computed). The Bonferroni threshold for 41 rules is 0.05/41 = 0.00122. A one-sided sign test needs **≥ 18/20** wins (p = 2.0e-4); 17/20 gives p = 0.00129 and just fails. 19/20 (p = 2.0e-5) passes easily. 16/20 (p = 0.0059) passes only within a small family, e.g., Holm with m ≤ 8.
- BH suits screening many exploratory rules. It is not suitable for the claims a paper headlines, which regulators and reviewers expect under FWER control.

### Gaps
- Dmitrienko & Tamhane gatekeeping papers and Bretz et al. graphical procedures (2009) were not fetched. Their details above come only from the FDA appendix.
- No ML-specific paper was found that applies clinical gatekeeping to benchmark campaigns. The mapping is an inference.

---

## Q4. Preregistration in ML: venues, contents, deviations

### Takeaway
ML preregistration exists mainly as the NeurIPS 2020–2021 workshops (protocol-only submissions, results after acceptance) and a few templates. Psychology gives the best guidance on reporting deviations: say what changed, why and when, and whether the change came before or after seeing data.

### Cited Findings
- NeurIPS 2020 workshop "The pre-registration experiment: an alternative publication model for machine learning research". Papers were submitted as an experimental protocol without results and reviewed on motivation and design; results came after acceptance. It was a pilot following a smaller computer-vision trial and was motivated by life-sciences preregistration — [NeurIPS 2020 workshop](https://neurips.cc/virtual/2020/workshop/16158) [search]
- NeurIPS 2021 follow-up, "The pre-registration workshop", proposed a full preregistration review cycle for ML — [NeurIPS 2021 workshop](https://neurips.cc/virtual/2021/workshop/21885) [search]
- Hofman, Chatzimparmpas, Sharma, Watts & Hullman 2023, "Pre-registration for Predictive Modeling" (arXiv 2311.18807): a lightweight preregistration template for predictive ML studies, plus a qualitative study of ML researchers using it — [arXiv 2311.18807](https://arxiv.org/abs/2311.18807) [search]
- Deviation reporting: a guide in *Advances in Methods and Practices in Psychological Science* proposes a standard deviation-reporting template (type, reason and timing of each deviation), informed by a survey of 34 journal editors — [AMPPS](https://www.psychologicalscience.org/journals/ampps/25152459231213802/) [search]. A KU Leuven audit of 23 preregistered *Psychological Science* papers found that all but two deviated and only one fully disclosed its deviations — [APS Observer](https://www.psychologicalscience.org/observer/methods-preregistration-deviations) [search]
- Bouthillier et al. say the decision threshold should be fixed independently of the data (γ "needs to be defined by community standards") — [arXiv 2103.03098](https://arxiv.org/abs/2103.03098) [abs+text]

### Inferences
- A campaign preregistration should contain at least: hypotheses, each with its **estimand** (paired median difference, blow-up rate, P(win)); primary, secondary and exploratory families and the multiplicity method; the **blow-up definition** and handling rule; seeds (from the registry), worlds and arms; the stopping rule and N; tests and CI methods (exact, bootstrap resamples, one- or two-sided); device and precision allocation; exclusion and rerun rules (what counts as a crashed run versus a blow-up, and whether crashed runs are rerun with the same seed); the code hash; and what result would count as failure of the hypothesis.
- Deviation log per campaign: date; preregistration section affected; old → new; reason; **before or after any outcome was seen**; impact (re-analysis with the original plan reported side by side). Report every deviation in the paper's appendix. The md5-frozen code hash plus a timestamped preregistration file supports this.

### Gaps
- The proceedings or papers from the NeurIPS preregistration workshops (e.g., a PMLR volume) and the organizers' write-up were not located. The 2023 template's contents (arXiv 2311.18807) were not read past the search summary.
- No information was found on whether NeurIPS or ICML ran preregistration tracks after 2021.

---

## Q5. Reproducibility checklists and provenance tooling

### Takeaway
Venues expect: stated sources of variability; how error bars were computed (SD vs SEM, 1σ vs 2σ, no symmetric bars on asymmetric distributions); compute per run, including failed runs; exact commands and environment; and training details including how hyperparameters were chosen. A results index that maps each number to its preregistration, commit, device and precision meets these expectations at low cost.

### Cited Findings
- Pineau et al. (arXiv 2003.12206, JMLR): the NeurIPS 2019 reproducibility program had three components: a code submission policy, a community-wide reproducibility challenge, and the ML Reproducibility Checklist — [arXiv 2003.12206](https://arxiv.org/abs/2003.12206) [abs]
- NeurIPS paper checklist, current page — [NeurIPS PaperChecklist](https://neurips.cc/public/guides/PaperChecklist) [abs+text]:
  - *Statistical significance*: report error bars, CIs or tests for main claims; state the **factors of variability** captured (split, initialization, random draws); explain the calculation method and assumptions. "It is OK to report 1-sigma error bars, but one should state it"; 2σ is preferred; state SD vs SEM; avoid symmetric error bars that produce impossible values for asymmetric distributions.
  - *Compute*: hardware type, memory, storage; compute for each run; whether the full project (including preliminary or failed experiments) used more compute.
  - *Reproducibility*: "some reasonable avenue for reproducibility" is required. Code with "exact commands and environment" is expected where central. Training details include data splits, hyperparameters "and how they were chosen".
- Papers with Code ML Code Completeness Checklist: (1) dependencies, (2) training code, (3) evaluation code, (4) pre-trained models, (5) a README with a results table and the precise commands to reproduce them. NeurIPS 2019 repos with all 5 had the highest GitHub stars (median 196, mean 2,664) — [paperswithcode/releasing-research-code](https://github.com/paperswithcode/releasing-research-code) [abs+text]
- Henderson: the most important step is reporting all hyperparameters, implementation details, setup and evaluation for both baselines and the new method — [arXiv 1709.06560](https://arxiv.org/abs/1709.06560) [abs+text]
- FLamby's own checklist answers point to the code and per-dataset hyperparameter grids as the reproducibility evidence — [arXiv 2210.04620](https://arxiv.org/abs/2210.04620) [abs+text]

### Inferences
- MLflow (run params, metrics, artifacts), DVC (data and pipeline versioning via git), Weights & Biases Artifacts (lineage-tracked artifacts) and Sacred (config, seed, host and git-hash capture per run) all automate parts of provenance. These descriptions come from general knowledge; the tools' docs were not fetched this session. For a team using Kaggle plus local GPUs with md5-frozen code, an **append-only results index** (CSV/JSONL in git), with one row per run and a hash of each result file, gives most of the benefit at no cost. It also works offline on Kaggle. Its schema is in Q8.

### Gaps
- Pineau et al.'s findings (e.g., how code-availability rates changed) were not read past the abstract.
- The ML Reproducibility Challenge (MLRC) current format (2023–2026, TMLR / ReScience partnership) was not checked.
- The provenance tools' documentation (MLflow, DVC, W&B, Sacred) was not fetched.

---

## Q6. Hardware nondeterminism (fp16 vs bf16, GPU model)

### Takeaway
Bit-reproducibility across GPU models, precisions, library versions or CPU/GPU is not guaranteed and should not be claimed. Training is chaotic: one-bit perturbations lead to different final models. Tooling noise mainly affects per-example predictions and subgroups, though it can be comparable to seed noise. Treat device × precision as a **blocking factor**. Keep both arms of a pair on the same device and precision, report per device, and measure a same-seed cross-device noise floor.

### Cited Findings
- PyTorch: "Completely reproducible results are not guaranteed across PyTorch releases, individual commits, or different platforms", and results "may not be reproducible between CPU and GPU executions, even when using identical seeds." Controls: `torch.use_deterministic_algorithms(True)` (raises an error on nondeterministic ops without a deterministic alternative); `torch.backends.cudnn.benchmark = False` (deterministic algorithm selection); `cudnn.deterministic` (convolutions only); the `CUBLAS_WORKSPACE_CONFIG` env var for CUDA ≥ 10.2, set "according to CUDA documentation" (the page did not give a value in the fetched version); DataLoader `worker_init_fn` (seed_worker) plus a seeded `torch.Generator` — [PyTorch randomness notes, v2.5 docs](https://docs.pytorch.org/docs/2.5/notes/randomness.html) [abs+text]. The stable URL redirects to the 2.15 docs, which were not read.
- Summers & Dinneen 2021 (ICML; arXiv 2103.04514): all sources of nondeterminism have *similar* effects on model diversity, because training as a whole is unstable: "even one-bit changes in initial parameters result in models converging to vastly different values." They propose accelerated ensembling and test-time augmentation to reduce run-to-run variance — [arXiv 2103.04514](https://arxiv.org/abs/2103.04514) [abs+text]
- Zhuang et al. 2021/22, "Randomness in neural network training: characterizing the impact of tooling" (arXiv 2106.11872). Experiments on P100, V100, RTX5000 and **T4** GPUs. Implementation noise (parallel execution, cuDNN, hardware) alone is substantial. "Non-determinism must be controlled at all levels of the technical stack or is not worth controlling at all." Top-line metrics differ little, but **predictive churn** and subgroup performance are much more sensitive. Deterministic training overhead reached up to **746%, 241% and 196%** on different GPU architectures — [arXiv 2106.11872](https://arxiv.org/abs/2106.11872) [abs+text]
- Bouthillier: one pipeline could not be made bit-reproducible, so they measured "numerical noise" with 200 runs at fixed seeds. It was one of the variance components they plotted alongside the seeded sources — [arXiv 2103.03098](https://arxiv.org/abs/2103.03098) [abs+text]
- Wortsman et al.: instabilities depend on learning rate and logit growth. OPT reports divergences tied to the fp16 dynamic loss scale collapsing — [arXiv 2309.14322](https://arxiv.org/abs/2309.14322) [abs+text]; [arXiv 2205.01068](https://arxiv.org/abs/2205.01068) [search]

### Inferences
- **Pair within device.** If both arms of a seed always run on the same device and precision, device effects that are additive on the loss cancel in the paired difference. If a pair can straddle T4-fp16 and A400/4050-bf16, device noise and possible device × arm interaction enter the difference directly. That breaks the pairing, and blow-ups may be device-specific: fp16 loss-scaling collapse has no counterpart in bf16. **Check the existing campaigns for straddled pairs.**
- **Analysis.** Treat device/precision as a block (stratum). Report each world per device, and pool with a stratified sign or permutation test (permute signs within strata) or a stratified bootstrap (resample seeds within device; this is Agarwal's stratification applied to devices). Test for a device × arm interaction (does the effect or blow-up rate differ by device?) as a preregistered secondary.
- **Noise floor.** Rerun a few seeds (e.g., 3) per arm on both device classes and once more on the same device. Report |same seed, other device| and |same seed, same device| differences next to the effect size, as in Bouthillier's numerical-noise component. This shows whether −0.15 nats is far above tooling noise.
- **Blow-ups and fp16.** Log the loss-scale history and the counts of overflowed or skipped steps for fp16 runs. A blow-up on T4-fp16 that does not reproduce on bf16 is a numerics event, not a method event. Preregister how such cases are classified.
- Do not claim bit-reproducibility. Claim "re-execution from the frozen code hash on the same device class reproduces the result to within X". Record library versions (torch, CUDA, cuDNN, transformers) for each run, since PyTorch makes no guarantee across releases.

### Gaps
- No source found quantifies fp16-vs-bf16 *same-seed* divergence for GPT-2-scale fine-tuning. That needs a project measurement.
- The Ada-generation A400/RTX 4050 versus Turing T4 differences specifically (e.g., TF32 defaults) were not researched.

---

## Q7. FL-specific reproducibility and unfair baseline tuning

### Takeaway
FL benchmarks were created largely because of irreproducible, non-standard setups: synthetic partitions, custom implementations and diverse protocols. FL adds sources of randomness (client sampling and availability, local data order) that should be fixed per seed and shared across arms. That is the project's existing design, and the FL "field guide" explicitly recommends it. Baselines must get the same tuning effort (both client and server learning rates). Even benchmark papers often run only 1–5 repetitions.

### Cited Findings
- Wang et al. 2021, "A Field Guide to Federated Optimization" (arXiv 2107.06917): "Learning rate tuning is important both for finding optimal operating points of a new algorithm, and for generating fair comparisons between algorithms … a server learning rate of 1.0 is not always optimal, even for FedAvg … we strongly recommend tuning both learning rates." Under "Isolate sources of randomness": client sampling can significantly affect the model, so "we recommend using pseudo-random client sampling in simulations to see how algorithms behave with the same sequence of sampled clients", vary that seed, and plot the mean and variance across trials — [arXiv 2107.06917](https://arxiv.org/abs/2107.06917) [abs+text]
- Kuo et al., "On noisy evaluation in federated hyperparameter tuning" (arXiv 2212.08930): client subsampling, data and systems heterogeneity, and privacy add noise to HP evaluation. "Even small amounts of noise" can reduce state-of-the-art tuning methods to the level of naive baselines. They propose public proxy data to improve the evaluation signal — [arXiv 2212.08930](https://arxiv.org/abs/2212.08930) [abs+text]
- FLamby (arXiv 2210.04620, cross-silo, 2–50 clients): gives guidelines "to compare FL strategies in a fair and reproducible manner". ML hyperparameters are tuned on pooled data. FL-strategy HPs are grid-searched per strategy (client LR {1e-5…1.0}, server LR {1e-3…10}). 5 independent runs, but only **1** for Fed-LIDC-IDRI because of about 70 h per training — [arXiv 2210.04620](https://arxiv.org/abs/2210.04620) [abs+text]
- pFL-Bench (arXiv 2206.03655): the motivation is "non-standardized datasets and implementations" and "diverse evaluation protocols". For fairness it tunes all methods on validation sets in containerized environments, but runs only **3 repetitions** per optimal config: 13,000 runs, 112 GPU-days — [arXiv 2206.03655](https://arxiv.org/abs/2206.03655) [abs+text]
- FedScale (arXiv 2105.11367): realistic datasets plus a runtime with **client availability and system traces**. Earlier suites (e.g., LEAF) relied on synthetic partitions of conventional datasets — [arXiv 2105.11367](https://arxiv.org/abs/2105.11367) [abs+text]
- LEAF (arXiv 1812.01097): datasets, statistical and systems metrics, and reference implementations "to facilitate reproducibility". It reports per-device accuracy distributions (median, 10th–90th percentiles), not just means — [arXiv 1812.01097](https://arxiv.org/abs/1812.01097) [abs+text]
- FedLLM-Bench (arXiv 2406.04845): realistic FedLLM datasets (38–747 clients), 8 methods, 6 metrics. Instruction tuning uses Llama2-7B with a single fixed LR of 2e-5 for all methods. A text search of the paper found no mention of random seeds or repeated runs — [arXiv 2406.04845](https://arxiv.org/abs/2406.04845) [abs+text]

### Inferences
- The project's design, with the same seed giving the same data order and client availability across arms, is exactly the field guide's recommendation. Cite it as such. It is stronger than most FL benchmarks, which use 1–5 repetitions, and it is the reason a paired analysis is valid.
- **Baseline fairness disclosure** should state: the tuning budget per arm (number of configs and seeds used for tuning), *which* HPs were tuned per arm (client LR, server LR, local steps), that tuning seeds are disjoint from confirmatory seeds, and whether any arm inherited HPs tuned for another. Given Kuo et al., tuning-time evaluation noise in FL can make tuning comparisons unreliable, so report the tuning procedure itself.
- A FedLLM-style comparison that uses one fixed LR for all methods and does not mention seeds is the "unfair or uncertain baseline" pattern reviewers now criticise. Equal per-arm tuning plus 20 paired seeds is a clear advantage.

### Gaps
- No quantitative meta-study of baseline-tuning unfairness in FL papers was found. This session did not check whether one exists, e.g., an FL analogue of Melis et al. 2018 for LMs.
- FedScale's and LEAF's own seed and repetition protocols were not checked in detail.

---

## Q8. Recommended reporting protocol and results-index schema (20 paired seeds, heavy tails, blow-ups)

### Takeaway
Separate the estimands. Use exact, assumption-light inference for confirmatory claims and robust or bootstrap summaries for description. Control error across a declared hierarchy of claims. Block on device. Make every reported number traceable to a preregistration, commit and device through an append-only index.

### Cited Findings
- Supporting sources: paired seeds and P(A>B) with γ = 0.75 [Bouthillier](https://arxiv.org/abs/2103.03098) [abs+text]; CIs over p-values, IQM, performance profiles and percentile stratified bootstrap [Agarwal](https://arxiv.org/abs/2108.13264) [abs+text]; Wilcoxon symmetry assumption and the test-choice tree [Dror 2018](https://aclanthology.org/P18-1128/) [abs+text]; bootstrap only for n ≥ 20 and α < 0.05 [Colas](https://arxiv.org/abs/1806.08295) [abs+text]; primary/secondary families, gatekeeping and fixed-sequence [FDA 2022](https://www.fda.gov/media/162416/download) [abs+text]; Wilson or Jeffreys for small-n proportions [Brown et al. 2001](https://www.doi.org/10.1214/SS/1009213286) [search]; error-bar, variability-factor and compute disclosure [NeurIPS checklist](https://neurips.cc/public/guides/PaperChecklist) [abs+text]; no cross-platform determinism [PyTorch](https://docs.pytorch.org/docs/2.5/notes/randomness.html) [abs+text]; tooling noise [Zhuang](https://arxiv.org/abs/2106.11872) [abs+text]; shared client-sampling seeds and tuning both LRs [FL field guide](https://arxiv.org/abs/2107.06917) [abs+text].

### Inferences
**Recommended protocol (12 bullets)**
1. **Preregister estimands, not just tests.** For each world: (E1) blow-up rate per arm; (E2) P(win) = Pr(Δ < 0) over paired seeds; (E3) median paired Δ on all pairs. Give the blow-up definition (e.g., Δ or final loss > preregistered threshold, or a NaN/Inf) and the crash and rerun policy.
2. **Primary confirmatory test is the exact one-sided sign test** on the 20 pairs (blow-ups count as losses whatever their size). Report P̂(win) with an exact Clopper–Pearson (or Wilson) 95% CI. Declare "meaningful" against a preregistered γ (Bouthillier's 0.75 is a defensible default). Prefer **CP lower bound > γ**, which needs 19/20 at γ = 0.75. That is stricter than Bouthillier's upper-bound rule, which does not bind at n = 20 because 11/20 already passes. Note that n = 20 is below Bouthillier's n = 29 for that γ.
3. **Location: median paired Δ with the exact order-statistic CI [x(6), x(15)]** (95.9% coverage for n = 20). Secondary: HL pseudo-median with the Wilcoxon CI, labelled as assuming symmetry. Secondary: IQM of Δ with a percentile bootstrap CI (≥ 10k resamples), with a note that coverage at n = 20 is approximate. **Drop the paired t-interval** or keep it only as a labelled sensitivity analysis.
4. **Blow-ups: report the paired 2×2 table** per world, the exact McNemar test on discordant pairs, and each arm's rate with a two-sided 95% Clopper–Pearson (or Wilson/Jeffreys) interval. Always label one- vs two-sided: 0/20 gives 13.9% one-sided and 16.8% two-sided CP.
5. **Conditional effect** (pairs where neither arm blew up): report it as a labelled secondary, together with the number of pairs excluded per arm. Never report it alone.
6. **Show the distribution.** Give a strip plot or ECDF (performance profile) of all 20 paired Δ per world with the blow-up threshold marked, plus a per-seed table in the appendix. No symmetric ± error bars on skewed quantities (NeurIPS checklist).
7. **Multiplicity hierarchy, declared in the preregistration.** Primary family (≤ 3 headline claims, Holm within). Then a gate-kept secondary family (Holm within, tested only if all primaries pass). Fixed-sequence for naturally ordered claims. Everything else is exploratory, with BH q-values and the label "exploratory". Report the full count of rules evaluated (about 41) and FWER control across confirmatory families.
8. **Device as a block.** Both arms of a seed run on the same device class and precision. Analysis is stratified by device (sign-flip permutation within strata, or stratified bootstrap). Report per-device results and a device × arm interaction check. Classify fp16-only blow-ups separately (log the loss scale and skipped steps).
9. **Measure a numerical-noise floor.** Rerun about 3 seeds × arms on the other device class and on the same device. Report the same-seed spread next to the effect size. Do not claim bit-reproducibility. Claim reproduction from the frozen hash on the same device class within a stated tolerance.
10. **Seeds and tuning hygiene.** Confirmatory seeds come fresh from the registry and are disjoint from tuning seeds. Give equal, documented tuning budgets per arm, including client *and* server LR (FL field guide). Disclose any arm that reuses another arm's HPs.
11. **Deviation log.** Every change after preregistration gets a date, section, old → new, reason, before or after any outcome was seen, and a side-by-side re-analysis under the original plan. Publish it in the appendix.
12. **Compute and failure accounting.** Report GPU-hours per run and in total, *including* crashed, blown-up and rerun jobs. Report library versions (torch/CUDA/cuDNN/transformers) and precision per run (NeurIPS compute item). Every number in the paper links to a results-index row.

**Minimal results-index schema** (one row per run, an append-only JSONL/CSV in git; a "comparison" view derived from it)
- `run_id` (unique), `campaign_id`, `prereg_id` + `prereg_sha256` (hash of the frozen preregistration file), `prereg_section` (the hypothesis or rule the run serves)
- `world`, `arm`, `seed`, `seed_registry_ref` (registry entry or line), `pair_key` (= world + seed, which links arms)
- `code_commit` (git hash), `code_md5` (frozen-code hash), `config_sha256`, `entrypoint_cmd`
- `device_class` (T4/A400/RTX4050), `host` (kaggle/local; no personal account names), `precision` (fp16/bf16/fp32), `deterministic_flags` (use_deterministic_algorithms, cudnn.benchmark, CUBLAS_WORKSPACE_CONFIG), `lib_versions` (torch, CUDA, cuDNN, transformers, python)
- `started_utc`, `finished_utc`, `gpu_hours`, `status` (ok / blowup / crash / rerun_of:<run_id>)
- `primary_metric_name`, `primary_metric_value`, `blowup_flag` + `blowup_rule_version`, `nan_inf_flag`, `fp16_skipped_steps` / `loss_scale_min` (when fp16)
- `result_file_path`, `result_file_sha256`, `log_file_path`
- `confirmatory_or_exploratory`, `deviation_ref` (link to a deviation-log entry, or null), `notes`

### Gaps
- The protocol combines the cited sources with standard biostatistics. No single source prescribes it in full. The order-statistic CI, McNemar and win-ratio pieces rely on textbook knowledge not fetched in this session.
- The power of this protocol at the project's actual effect distribution (most pairs about −0.15, occasional +1) should be checked by simulation that resamples the observed paired differences. That simulation was not done here.
