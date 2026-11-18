# C.5 (KOMA) — prior-art flag list (from memory; NO web search done; every item must be checked against the
primary source by the Scribe / prior-art worker before any novelty claim)

KOMA = per-client, per-block server memory of gradient offsets, refreshed with a step-count-dependent Kalman gain
K(n) = n/(n+λ) on the residual y − Ĉ − d (anchor Ĉ = fresh precision-weighted de-offset mean), gauge Σπ d = 0,
direction Ĉ + Σπ d; client side identical to COVER.

| known method (as I recall it) | overlap with KOMA | where KOMA differs (if it does) |
|---|---|---|
| **FedVARP** (Jhunjhunwala, Sharma, Nagarkatti, Joshi, UAI 2022): server keeps each client's latest update y_k; direction = mean of table + Σ_{present} (fresh − stored) | **Exact special case**: λ = 0, π-weights, no anchor = FedVARP (identical exact moments, 1e-30). KOMA's gauge/anchor form is a re-parameterisation of the same control-variate structure | gain < 1 (smoothing) chosen by a stated optimality (Thm C) and depending on the steps actually run; precision weights for the fresh part; residual anchored on the fresh de-offset mean instead of the raw stored update |
| **MIFA** (Gu, Huang, Zhang, Zhang, NeurIPS 2021): average of latest updates of all clients | memory over all clients (same server memory cost) | no correction term, gain 1; KOMA ≠ MIFA for any λ |
| **SAG / SAGA** (Le Roux–Schmidt–Bach 2012; Defazio–Bach–Lacoste-Julien 2014) | table of per-component gradients, SAGA correction | SAGA stores exact component gradients (no noise model); KOMA smooths noisy stochastic reports with a variance-optimal gain. **Flag: "noisy SAGA" / smoothed-table variants may exist (e.g. N-SAGA, Hofmann et al. 2015; "SAGA with stochastic gradients" works) — check** |
| **FedLaAvg** (Yan et al., KDD 2020?) latest-averaging under intermittent availability | same as MIFA-type memory | as for MIFA |
| **FedAU** (Wang & Ji, 2023) online estimation of participation probabilities for aggregation weights | addresses the same participation tilt | FedAU re-weights (no memory); KOMA removes the tilt with memory; Theorem A needs no participation estimate |
| **SCAFFOLD** (Karimireddy et al., ICML 2020): control variates c_k, c; option II c_k ← c_k − c + Δ/(Kη) | server-side table of client gradient estimates; in M0-lin with unit global rate the SCAFFOLD server aggregate equals FedVARP (the local correction c − c_k only shifts the report by a known amount) | SCAFFOLD corrects local steps (drift) and uses gain 1; KOMA is server-only with smoothed gains. **Flag: SCAFFOLD variants with averaged/momentum control variates** |
| **Kalman-filter aggregation in FL** (several papers — names not recalled reliably; e.g. "FedKalman", Kalman-based model fusion) | Kalman filtering of updates | must be checked: if a paper Kalman-filters per-client gradient offsets with a per-report noise ∝ 1/steps, KOMA is not new |
| **STORM / momentum variance reduction** (Cutkosky–Orabona 2019) | recursive smoothing of gradient estimates | STORM uses same-sample gradient differences at two iterates; no per-client memory |
| **FedNova** (Wang et al., NeurIPS 2020) normalisation by steps | step-normalised reports (KOMA inherits them) | no memory |
| **Inverse-variance / step-count weighting** (FedAvg weights by #samples·steps) | KOMA's fresh weights ∝ K(n) ≈ ∝ n for large λ | plain re-weighting without offset correction re-introduces the tilt (this repo's PW/CHORUS lesson) |
| **This repo**: CHORUS (memoryless PW at R = 1), CK (cross-block borrowing), PW-COVER (C.3, rejected), P&P (C.4, rejected) | KOMA's fresh weights resemble PW's step weighting; P&P's offset EMA | KOMA = P&P with (i) memory for ALL clients and blocks, (ii) gauge Σπ d = 0 instead of the strong-client anchor, (iii) noise-dependent gain — the three changes that remove P&P's tilt (C.4-R4) |

Bottom line: KOMA is a **one-parameter smoothing of FedVARP/SAGA-style memory** with a derived gain law. The derived
pieces (Thm C gain n/(n+λ*), precision anchor, Thm A tilt-freeness for any metadata gains, Thm D floor) may be new in
this combination; the structural idea (stale-memory control variate) is not.
