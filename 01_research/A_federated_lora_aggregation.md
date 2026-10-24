# A. Federated LoRA aggregation — the "product of averages ≠ average of products" problem

Notation: frozen weight `W₀ ∈ ℝ^{m×n}`, client k's adapter `ΔW_k = B_k A_k` with `B_k ∈ ℝ^{m×r}`,
`A_k ∈ ℝ^{r×n}`, aggregation weights `p_k` (usually `n_k/n`).

Legend: ✔ = read in the paper during this research; ○ = from prior knowledge / abstract only, verify before citing numbers.

---

## The core issue (all papers below react to it)

FedAvg on the factors gives `B̄Ā = (Σp_k B_k)(Σp_k A_k)`, but the ideal update is `Σ p_k B_k A_k`.
**Our identity** (verified numerically to 1e-15, `code/check_identities.py`):

```
Σ_k p_k B_k A_k − B̄ Ā  =  Σ_k p_k (B_k − B̄)(A_k − Ā)      ("factor cross-covariance")
```

So the error is second order in the spread of client updates. It grows with heterogeneity and with
local steps, and it is largest where clients disagree most. FedEx-LoRA reports the same qualitative
trends (larger with more local epochs, smaller in later rounds). See `02_math/02_failure_modes.md`.

---

## FedIT — Zhang et al., ICASSP 2024 (arXiv 2305.05644) ○
- First federated instruction tuning with LoRA: plain FedAvg on A and B separately.
- The de facto baseline ("naive averaging" in the PS). Inexact as above.

## FFA-LoRA — Sun, Li, Li, Ding, ICLR 2024 (arXiv 2403.12313) ✔
- **Freeze A** (random init), train and aggregate **B only** ⇒ `ΔW = B A₀` is linear in B ⇒ exact.
- Motivation: instability under DP; LoRA's product amplifies DP noise. Halves communication.
- Cost: expressivity (row space fixed to span(A₀)). FedEx-LoRA reports FFA-LoRA well below others on
  Llama-3.2-3B commonsense (77.35 vs 85.99 avg).
- **For us:** the simplest exactly-linear choice that works with stock PEFT (set `requires_grad=False` on lora_A).

## FLoRA — Wang et al., NeurIPS 2024 (arXiv 2409.05976) ✔
- **Stacking:** `A = [A_1; …; A_K]` (vertical, `(Σr_k)×n`), `B = [B_1,…,B_K]` (horizontal) ⇒
  `BA = Σ_k B_k A_k` exactly; weights applied to one factor only (`p_k A_k`), not both (that gives `p_k²`).
- Heterogeneous ranks come for free. Experiments: 10 clients, ranks [64,32,16,16,8,8,4,4,4,4].
- Downlink grows with Σr_k; clients re-initialise LoRA each round (loses optimizer momentum).
- Results: TinyLlama/Dolly MMLU 30.80 vs FedIT 16.35 (homogeneous); zero-padding collapses (7.97 vs 29.54).

## FedEx-LoRA — Singhal, Ponkshe, Vepakomma, ACL 2025 (arXiv 2410.09432) ✔
- Average A and B as usual **and** add the residual to the frozen weight:
  `W₀ ← W₀ + (Σp_k B_k A_k − B̄Ā)`, clients restart from `(B̄, Ā)` ⇒ exact.
- Residual has rank ≤ K·r; communication grows with the number of clients; truncated-SVD compression is
  proposed but not evaluated. Only 3 clients, IID splits.
- Llama-3.2-3B commonsense: centralized 86.37, FedEx 85.99, FedIT 83.57, FFA 77.35. GPT-2 E2E BLEU 68.15 vs 67.60.

## LoRA-FAIR — Bian et al., ICCV 2025 (arXiv 2411.14961) ✔(abstract-level)
- Server keeps (Ā, B̄) and solves for a correction ΔB so that (B̄+ΔB)Ā ≈ ideal update, with a regulariser
  keeping B̄+ΔB near B̄. Also addresses client initialisation drift. Vision (ViT, MLP-Mixer) experiments.

## FedSA-LoRA — Guo et al., ICLR 2025 (arXiv 2410.01463) ✔(abstract-level)
- Asymmetry: **A learns general knowledge, B learns client-specific knowledge** ⇒ share only A, keep B local
  (personalisation). Extended to rsLoRA and VeRA.
- Not a shared-model solution; relevant as evidence that the factors play different roles.

## RoLoRA — Chen et al., NeurIPS 2025 (arXiv 2502.01755) ○
- Alternating optimisation: train/aggregate A and B in alternate phases, so each aggregation step is linear
  in the factor being trained. Linear-model analysis shows both factors must be learned.

## Fed-SB — Singhal, Ponkshe et al., 2025 (arXiv 2502.15436) ✔
- **LoRA-SB parameterisation** `ΔW = B R A`, B and A fixed (from a gradient SVD) and shared, only
  `R ∈ ℝ^{r×r}` trained ⇒ averaging R is exact, communication O(r²) independent of K.
- DP benefit: noise on R enters as `B ξ_R A` (no second-order ξ_B ξ_A term).
- Commonsense (Llama-3.2-3B): Fed-SB r=200 78.58 vs FedEx/FLoRA 76.49 vs FedIT 74.02, with ~31× less
  communication than FedEx/FLoRA. Rank-heterogeneous extension via zero-padding R is only lightly tested.
- **For us:** the parameterisation we build on (§1 of `02_math/03`), with depth/rank heterogeneity on top.

## SFed-LoRA — Huang et al., arXiv 2603.08058 (Mar 2026) ✔
- Aggregating N clients changes the effective scale of the update; proposes the scaling `γ = α√(N/r)`
  (rsLoRA × √N) for the setting where B stays local and A is aggregated. Prevents high-rank collapse.
- **For us:** a reminder that the scale of aggregated updates matters; CHORUS's work-normalised
  updates plus an explicit server step `η_s τ_eff` make the scale a chosen quantity rather than a side effect.

## FedPA-LoRA — Jeon et al., arXiv 2608.15381 (Aug 2026) ✔(abstract-level)
- Keeps local factors across rounds, aligns each client's product to a rank-specific global reference,
  aggregates in product space without forming dense matrices. Up to +6.82 GLUE points under heterogeneous ranks.

## Fed-PLoRA — Zhang, Hu, Xu, ICLR 2026 (arXiv 2602.16936) ✔(abstract-level)
- Replaces rank-r LoRA with r parallel rank-1 modules; "Select-N-Fold" folds untrained modules into the
  base before local training ⇒ heterogeneous clients train subsets without init/aggregation noise.

## FedLoDrop — arXiv 2510.12078 (Oct 2025) ○
- Dropout on LoRA rows/columns for generalisation in federated fine-tuning (not client dropout).

---

## Take-aways for our design
1. **Exactness is solved several ways** (freeze a factor, stacking, residual, alternating, fixed-basis
   core). Choose the one that is *linear*, because a linear update space lets us use statistically
   principled aggregation (any linear estimator stays exact). Fed-SB's core is the most compact.
2. **None of these papers handles which clients count and how much** beyond `n_k/n`. They are all
   aggregation-*geometry* fixes, not aggregation-*weighting* fixes. That second half is our gap
   (`gap_analysis.md`).
3. Experiments in this line use 3–25 clients, mostly IID or category-split data, and usually ignore
   participation dynamics.
