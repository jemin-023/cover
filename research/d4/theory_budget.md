# COVER-B: budget-exact weak devices (D4, part of COVER)

**One-line idea.** A weak device has three budgets: compute, memory and upload. COVER already spends compute on depth.
COVER-B spends **memory** exactly (chunked loss plus the minimum number of recomputed layers) and **upload** by
information (nested rank). An allocation lemma shows that COVER's way of spending compute (every sequence, every
token, full depth) is already optimal on GPT-2. Every claim below comes with its check.

**Intuition (for the stage).** A training step has a fixed part that the device pays whatever it learns: the forward
pass and the 50k-word output layer, 65 % of a step. It also has a variable part that buys precision. If you skimp on the
variable part you save little and lose a lot. If the fixed part has a cheaper exact form, take it.
- Compute: skimping on depth or tokens would save at most 30 %, and the measured noise says it costs more than that
  (lemma §1). So weak devices keep full depth on every token, as COVER does.
- Memory: the output layer's 50k-way table is 653 of the 797 MiB a top-only step needs. Computing the loss in chunks is
  exact and removes that peak. The freed memory buys back full depth, so the device no longer needs to recompute all
  12 layers (§2).
- Upload: the leading LoRA directions carry almost all of a weak device's information, so send those (§3, `theory.md`).

## 1. Allocation lemma ("never pay a fixed cost twice")

Setting. A device spends a budget B on units (sequences) that each cost F + h·m. Here m ∈ (0, N] is how much of an
optional part it buys per unit: loss positions, or sequences that backprop to the lower layers. The variance of its
report is (a + κ/m)/n with n = B/(F + h·m) units, where a > 0 is the part that more units remove and κ the part that more
m removes. So the budget-normalised variance is f(m) = (F + h m)(a + κ/m)/B.

**Lemma A1 [Lean: `Audit.D4B.alloc_lower_bound`, `alloc_attained`].** For F, h, a, κ > 0 and m > 0,
f(m)·B ≥ Fa + hκ + 2√(Fhaκ), with equality iff m = m* = √(Fκ/(ha)).

**Lemma A2 (gain) [Lean: `gain_identity`, `gain_ge_one`, `gain_eq_one_iff`, `interior_iff`].** Write η = hN/F (cost of
the optional part when all of it is bought, relative to the fixed part) and r = κ/(Na) (its noise share). Then
m* ≤ N iff r ≤ η, and the best possible saving against buying everything is
G = f(N)/f(m*) = (1+η)(1+r)/(1+√(ηr))² ≥ 1 (Cauchy–Schwarz), with G = 1 iff r = η. If r ≥ η, buying everything is
optimal (G = 1). The gain is at most 1 + η = 1/(1 − share of the optional part).

Intuition: subsample only what is both expensive (η large) **and** redundant (r small).

Measured on GPT-2 (CPU, no training, seed 400; `alloc_check.out`):

| optional part | η | measured r | verdict |
|---|---|---|---|
| loss positions (LM-head share of the step) | 0.44 full depth / 0.76 top-only | X: 4.3–11 (∞ for both weak clients); S1: 0.53–2.3 | G = 1.000 for all 10 client × world cases at full depth (1.008 for one top-only case): tokens are not redundant, so compute the loss on all of them |
| lower-layer backprop per sequence | 0.42 | X 79, H 79, S1 52 (noise lower/top layers, weak clients) | G = 1: every sequence goes to full depth, as COVER does |

The finite-population variance law behind r (κ estimated from disjoint position subsets of size 32 and 8) agrees
within the noise for most clients (`ls_diag.out`, ratio κ(8)/κ(32) 0.8–1.2 in 7 of 10 cases).

## 2. Exact memory schedule for memory-bound weak devices

Model, from the T4 measurements at batch 8 × 128 (C54): top-only +797 MiB, full depth +1518, checkpoint-all +742.
That gives 72.1 MiB per layer and 652.8 MiB for the logits and loss buffers. A checkpointed layer keeps only its input
(1.5 MiB) and costs one more layer forward (2.86 % of a step).
- **Validation of the model:** it predicts checkpoint-all at 743 MiB (measured 742) and step ratio c = 0.524
  (measured 0.521).
- **Schedule:** compute the loss in 8 position chunks (exact; the logits peak falls by 8×) and recompute only the j
  smallest number of layers that fits the budget M. The memory is (12 − j)·72.1 + 1.5 j + 72.1·[j > 0] + 652.8/8 MiB.

| device memory budget | layers recomputed | full-depth step ratio c | vs COVER-ckpt (c = 0.521, 742 MiB) |
|---|---|---|---|
| 950 MiB | 0 | 0.704 (= COVER) | 1.35× steps |
| 742–800 MiB | 4 | 0.631 | **1.21× steps, same memory** |
| 600 MiB | 6 | 0.601 | COVER-ckpt infeasible |
| 300 MiB | 11 | 0.535 | COVER-ckpt infeasible |

The arithmetic of training is unchanged: chunked loss and recomputation give the same gradients up to float summation
order. So COVER-B on a memory-bound device is COVER with more steps. LM2's M6 blow-ups were on the shortest bursts
(⌊0.521 s + u⌋ steps, mostly 1 for s = 2). At c = 0.631 the mean step count for s = 2 rises from 1.04 to 1.26.
[Lean: `mem_model_ckpt`, `mem_budget_742`, `steps_gain` are the arithmetic; the memory figures are measurements and
the schedule's real peak still has to be measured on a GPU.]

## 3. Upload (from `theory.md`)

Nested rank r_w = 4 halves the weak device's upload (`Audit.D4.up_ratios`) and keeps 93 % of its lower-layer
heterogeneity energy (X and H). That is a proxy, so a GPU test is needed (`prereg_d4_draft.md`).

## 4. Ideas tested and dropped (with the reason)

- **Loss on a random subset of token positions** (saves up to 30–43 % of a step): measured r ≫ η, so G = 1 (§1).
- **Second-moment FFA sketch** (A from Σπ_k G_kG_kᵀ instead of the summed gradient), meant to keep directions that
  cancel in the sum: on held-out batches it captures what the current sketch captures (weak clients 0.906 vs 0.903 of
  gradient energy; random A 0.009). The current sketch already holds 90 % of each weak client's gradient
  (`sketch_diag.out`).
- **Same-round shrinkage of weak reports**: tried before as CHORUS / pooling, and it caused a persistent bias against
  noisy clients (WORKLOG). Not repeated.
- **Capping the strong clients' local steps to save compute**: the T1 + stability model says strong saturation is what
  keeps the sharp directions stable (κ = x·τ_eff·Σπφ rises past the heavy-ball bound 2(1+β) with a cap of 10 at
  x = 1.4). Left to D1.
- **Depth rotation / HetLoRA rank for compute**: < 42 % and < 1 % possible gain (cost model, `theory.md` §1).

## 5. What is Lean-verified, numerically checked, or still open

- Lean (`lean/Audit/D4B.lean`): lemmas A1 and A2 and the memory arithmetic.
- Numerically checked: A1 and A2 against brute force on 2000 random instances (max relative error 6e-6); the memory
  model against 2 measured T4 points.
- Open: the real peak memory of the schedule on a GPU (one profiling run), and whether nested rank keeps accuracy
  (GPU smoke test).
