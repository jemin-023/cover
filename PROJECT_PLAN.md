# PROJECT_PLAN.md

> **Audit note (2026-10-25; `AUDIT (2)/AUDIT/01_math_ledger.md`, AP-cap).** For positive p and γ ≥ 1 the capped weight
> vector c_i = min(κ, λ p_i) is unique, but the multiplier λ need not be (γ = 1). §6/§10.3 apply the cap to each
> reporting set. The small-net harness tested a variant: it caps the population weights once (`harness.py`,
> `cap_weights(N_FRAC, 1.5)`), and FedNova then renormalises over whoever reported. The A5 results (WORKLOG E14,
> WP2b) are for that variant. The worked examples in §13.1 check out.

# Balanced Federated LoRA: Capped, Step-Normalized Aggregation for Weak and Unevenly Provisioned Clients

**Theme:** Efficient AI at Scale
**Problem:** Cheap Fine-Tuning Across Weak, Scattered Devices
**Document status:** Planning only. No code, no repository, no results exist yet.
**Version:** 1.0 (22 Oct 2026)
**Purpose:** (a) Round 1 technical-plan submission reference, (b) implementation blueprint for the five days after Round 1.

---

## 0. How to read this document

Every substantive statement carries one of these tags, so verified facts are never confused with our own ideas.

| Tag | Meaning |
|---|---|
| **[V]** | **Verified** in a source we retrieved and read. Reference given as [R#]. |
| **[D]** | **Derived** by us (our own mathematics or reasoning). Checked by hand, not peer reviewed. |
| **[R]** | **Recommendation**: a design choice we made and can defend. |
| **[A]** | **Assumption**: believed but unverified. Needs checking. |
| **[U]** | **Unresolved**: genuinely open. Listed again in Section 16. |

Two rules govern the whole document:

1. **No result is claimed.** Everything about performance is a *hypothesis* until experiments are run.
2. **No novelty is claimed.** Section 6.5 states exactly what we do and do not claim.

---

## 1. Project title and summary

**Working title:** Balanced Federated LoRA.

**One-paragraph summary.** Several organizations want to adapt one shared small language model using private data that cannot leave their machines. Their machines differ a lot: some hold far more data, some can only run a few training steps per round, and some disappear mid-training. We design and evaluate a *server-side aggregation rule* for federated LoRA fine-tuning that (1) **caps** how much influence any single client can have, and (2) **normalizes** each client's update by how many local steps it actually ran, so weak devices are not silently drowned out. We pair it with FFA-style LoRA (a shared, frozen "A" matrix), which makes averaging mathematically exact and lets us isolate the effect of the weighting rule. We test the rule against standard FedAvg on a text-classification task (AG News, GPT-2 small, 5 simulated clients) under skewed data quantity, skewed labels, unequal compute, and client dropout.

**Elevator pitch for judges (three sentences).**
1. Averaging LoRA adapters naively is inexact, and weighting clients by data size lets one data-rich device dominate.
2. We remove the averaging error with FFA-style LoRA, then test a *capped, step-normalized* weighting rule in a controlled experiment where only the weights differ between arms.
3. We treat the rule as a principled heuristic, state exactly which parts have theory behind them, and pre-commit to success and failure criteria before running anything.

**What the project is not:** a new fine-tuning algorithm, a privacy system, or a claim of state-of-the-art accuracy.

---

## 2. Problem statement and motivation

**Official problem (paraphrased).** Organizations want to specialize a shared model using data stored on multiple machines without moving raw data. Design a lightweight fine-tuning scheme where low-power devices can meaningfully contribute, training stays stable when devices drop out mid-run, and one data-rich device cannot quietly dominate the result.

**Minimum viable requirements.** Simulate 3–5 clients with different data splits and compute budgets; show the shared model converges despite heterogeneity.
**Stretch goals.** Simulate dropout; compare an improved aggregation strategy against naive averaging.

**How our design maps to the three requirements:**

| Requirement | Our response |
|---|---|
| Weak devices contribute | LoRA keeps training and communication small; step normalization stops small step budgets from silently shrinking a client's influence |
| Stable under dropout | Aggregate over whoever reports; cap and weights recomputed each round; dropout is a tested scenario |
| No quiet domination | Per-round cap on each client's weight, defined relative to the number of reporting clients |

---

## 3. Problem analysis and existing approaches

### 3.1 Background in plain language

- **Federated learning (FL).** A server sends the current model to clients. Each trains briefly on its own private data and returns only an *update*. The server combines updates (**aggregation**). This repeats for many **rounds**. Raw data never moves.
- **FedAvg** [R2] is the standard aggregation: a weighted average of client updates, weighted by how much data each client has.
- **LoRA** [R1] freezes the pretrained model and learns a small correction to selected weight matrices as the product of two thin matrices, **B** and **A**. B starts at zero, A starts random. Only A and B are trained and communicated, which is why LoRA suits weak devices.
- **Non-IID data** means different clients have differently distributed data (for example, different topic mixes).
- **Dropout (client dropout)** means a client does not report back in some round. This is unrelated to "dropout" regularization inside neural networks.

### 3.2 Four distinct problems hiding in the problem statement

**P1. Averaging LoRA matrices is inexact.** Clients intend a weight change equal to the product B×A, but FedAvg averages B and A separately. [V] FLoRA reports that standard aggregation on LoRA adapters creates mathematically inaccurate aggregation noise [R4]. [V] FFA-LoRA attributes instability to the same mismatch between joint local training and separate server averaging [R3]. LoRA-FAIR describes the same issue as "average then multiply" versus "multiply then average" [R10].

**P2. Unequal local steps bias FedAvg.** [V] When clients run different numbers of local steps, naive weighted averaging converges to a *mismatched objective*, not the intended one [R7]. [V] In FedAvg a client's effective weight is proportional to its data share times its step count [R7]. Weak clients therefore lose twice: less data share *and* fewer steps.

**P3. Data-size weighting lets one client dominate.** [V] A 2026 preprint studying extreme data imbalance reports that the majority client can receive about 295 times the weight of the smallest client [R9]. (Preprint; peer-review status not verified.)

**P4. Clients drop out.** [V] Flower's strategies hand the aggregation step both results and failures, and have an option controlling whether rounds containing failures are accepted [R18]. We did not find a federated-LoRA paper centered on *client* dropout; FedLoDrop concerns random masking of LoRA parameters, a different concept [R17]. Absence in our search is not proof of absence.

### 3.3 Existing approaches (what is already known)

| Approach | Addresses | Relationship to us |
|---|---|---|
| FedAvg + LoRA | Baseline | Our reference point (with FFA-style LoRA, see 6.1) |
| FFA-LoRA [R3] | P1 | **Used**: freeze A, train/average only B |
| FLoRA [R4], HetLoRA [R5], FlexLoRA [R6] | P1 + heterogeneous ranks | Rank-heterogeneous methods: **out of scope** for MVP |
| FedNova [R7] | P2 | **Used (partly)**: step normalization idea |
| RB-LoRA [R8] | Weights from rank and dataset size | Closest prior work on LoRA weighting; **we do not claim to beat or differ fundamentally** |
| Inverse-size weighting (FedAvgW-style) [R9] | P3 | Related; possible stretch arm |
| q-FFL [R13], AFL [R14], DRFL [R15], loss-based weighting [R16] | Fairness / reweighting | Related literature; q-FedAvg exists in Flower [R18] (stretch baseline) |
| Per-client update clipping in DP-FedAvg [R11] | Bounds one client's influence | Precedent for *bounding influence* (there for privacy) |

---

## 4. Research findings and implications

Each finding states what we learned and what it means for the design.

**F1. LoRA averaging identity** [D]. For any weights summing to 1:

```
(Σ p_i B_i)(Σ p_j A_j) − Σ p_i B_i A_i  =  − Σ_{i<j} p_i p_j (B_i − B_j)(A_i − A_j)
```

Checked on a scalar two-client example (gap = −0.25 both ways). The gap is zero if clients share A (or share B), and grows with how much clients disagree on both. **Implication:** if A is shared and frozen, averaging B is exact for *any* weights. This is the basis for using FFA-style LoRA.

**F2. FFA-LoRA facts and limits** [V][R3]. It freezes the random A and trains only the zero-initialized B, halving communicated parameters. Its experiments used RoBERTa-large (355M) and LLaMA, with 3 clients, plain SGD, 1000 rounds, 10 local steps, a *frozen* classification head, and learning rates searched in a higher range for FFA-LoRA than for LoRA. In its non-private heterogeneity table, FFA-LoRA matched or beat LoRA, with the largest gap under severe heterogeneity (MNLI-matched 85.05 vs 82.03). **Implications:** (a) FFA-LoRA is a reasonable baseline, not obviously handicapped, but it was not validated on GPT-2 small or AG News [A]; (b) its updates live in a fixed subspace set by A, so expressiveness is reduced [V in spirit, quantification unverified]; (c) it needed larger learning rates than LoRA, so learning-rate tuning matters; (d) our budget (tens of rounds) is far smaller than 1000 rounds.

**F3. FedNova assumptions in detail** [V][R7].
- Local update must be a fixed linear combination of that round's gradients (covers SGD, momentum with buffers reset each round, proximal, decayed learning rate). **Adaptive optimizers such as Adam are listed as future work.**
- Normalizer: τ_i for plain SGD; a different closed form for momentum.
- Assumptions: smooth loss, unbiased gradients with bounded variance, bounded client dissimilarity, small learning rate.
- Theory fixes the weights and assumes full participation or sampling designed to be correct in expectation.
- Using any weights w converges to a stationary point of a *w-weighted* objective; using data-share weights recovers the true objective. The gap between objectives is bounded by a chi-square distance between the two weight sets, scaled by client dissimilarity.
- Reported gains (6–9% accuracy) are on CIFAR-10 with a VGG model, not language models.
- Its error bound contains a variance term that grows when clients have few steps.

**Implications:** step normalization is *theory-backed only* for SGD-type solvers with fixed weights; our cap changes the objective deliberately; our dropout is outside the sampling theory; and normalization trades bias for variance (see 13.1).

**F4. Rank-heterogeneous LoRA exists** [V][R4][R5][R6]. **Implication:** we cite it as related work and exclude it from scope.

**F5. Weighting literature is crowded** [V][R8][R9][R13–R16]. **Implication:** no novelty claim for "capping" or "fair weighting" (Section 6.5).

**F6. Optimizer evidence.** [V] Adaptive methods (Adam-type) have been observed to outperform SGD on attention models, with evidence tying this to heavy-tailed gradient noise, shown for BERT pretraining [R12]. [V] FFA-LoRA's own FL results used SGD but with far more rounds than we can afford [R3]. [D] Heavy-tailed noise would also undermine the bounded-variance assumption behind FedNova's guarantees; whether this applies to our fine-tuning setting is unverified [A]. **Implication:** see decision D6.

**F7. Flower** [V][R18]. Flower's FlowerTune example combines Flower Datasets (partitioning), Hugging Face PEFT, and Flower's Simulation Engine to run federated LLM fine-tuning on a single GPU. Flower apps can run in simulation and deployment mode without code changes. Strategies are subclasses of FedAvg (FedOpt and QFedAvg are both FedAvg subclasses); aggregation receives `results` and `failures`; there is a fault-tolerant FedAvg variant with a minimum completion rate; q-FedAvg exists as a fairness-oriented strategy. Public FlowerTune apps pin differing torch/peft versions. **Implications:** we can implement our rule as a custom FedAvg-style strategy; library versions must be recorded; exact API behavior must be checked against the installed version [U].

**F8. PEFT with GPT-2 for classification** [V][R20]. Public adapter configs show GPT-2 with LoRA for sequence classification, targeting attention/MLP projections (`c_attn`, `c_proj`, `c_fc`) and keeping the classification head as a fully trained module. **Not verified:** whether PEFT natively supports freezing A (freezing parameters is standard PyTorch, so we treat it as low risk [A]); GPT-2 has no padding token by default, which classification needs [A, known issue, to verify].

**F9. AG News** [V][R19]. Four balanced classes (World, Sports, Business, Sci/Tech), 30,000 train and 1,900 test examples per class (120,000 train, 7,600 test). **Implication:** the official test set is balanced across classes, which matters for how we define "global accuracy" (see 11.5).

---

## 5. The specific problem and limitation we address

**Gap statement (careful wording).** Within federated LoRA fine-tuning, existing work addresses averaging error, heterogeneous ranks, and some weighting schemes. We did not find, in a bounded literature search, a controlled study that *jointly* evaluates (i) an influence cap defined relative to the number of reporting clients, (ii) step normalization for unequal compute, and (iii) client dropout, **with the averaging error removed by construction** so that only the weights differ. Our search was not exhaustive, so we do not claim this combination is unexplored, only that we could not find it.

**The limitation, stated operationally:** under standard FedAvg, a client's *effective* influence is roughly proportional to (data share × local steps). With one data-rich, compute-rich client this compounds (illustration in Section 10.3).

---

## 6. Proposed solution and justification

### 6.1 Components

1. **FFA-style LoRA** for every experimental arm [R]. A is generated once from a shared seed, frozen, and identical on all clients. Only B (in all adapted layers) and the classification head are trained and communicated.
2. **Capped weights** with cap multiplier γ.
3. **Step normalization** of client updates.

### 6.2 The aggregation rule (mathematical definition)

Notation, for round t. S is the set of clients that report. For client i in S: n_i = training examples, τ_i = local steps actually run, Δ_i = (client's trained trainable parameters) − (global parameters at round start). "Trainable parameters" means B and the classification head. Head and B use the same weights.

**Step 1: data shares.** `p_i = n_i / Σ_{j∈S} n_j`

**Step 2: cap.** Let `κ = γ / |S|` with `γ ≥ 1`. Define

```
c_i = min(λ · p_i , κ),   where λ ≥ 0 is a scale satisfying  Σ_{i∈S} c_i = 1
```

Equivalent iterative description: clip every client above κ to κ, redistribute the removed weight proportionally among unclipped clients, and repeat until nobody exceeds κ (at most |S| passes). Existence: |S|·κ = γ ≥ 1, so a solution always exists, including under dropout. (A *fixed* cap such as "30%" would be infeasible with fewer than 4 reporters, which is why γ is relative.)

For positive p and gamma>=1 the capped weight vector is unique. The multiplier need not be unique when gamma=1. Apply the cap to the specified reporting set; pre-capping the full population and renormalizing later is a different rule.

**Step 3: normalized update.**

```
τ_eff = Σ_{i∈S} c_i · τ_i
θ_{t+1} = θ_t + Σ_{i∈S} c_i · s_i · Δ_i ,   with  s_i = τ_eff / τ_i   (normalized arms)
                                              s_i = 1               (non-normalized arms)
```

This is FedNova's form [R7] with weights c_i. The rescaling by τ_eff keeps the overall step size comparable to FedAvg.

**Arms as special cases** (the same formula covers all):

| Arm | Weights c_i | Scaling s_i |
|---|---|---|
| A1 FedAvg | p_i | 1 |
| A2 Equal weights | 1/\|S\| (γ = 1) | 1 |
| A3 Cap only | capped, γ = 1.5 | 1 |
| A4 Step-norm only | p_i | τ_eff/τ_i, τ_eff = Σ p_i τ_i |
| A5 Cap + step-norm | capped, γ = 1.5 | τ_eff/τ_i, τ_eff = Σ c_i τ_i |

**Well-definedness conditions** [D]: |S| ≥ 1 (if nobody reports, skip the round); n_i > 0; τ_i ≥ 1 for reporters (a client with τ_i = 0 counts as not reporting); γ ≥ 1; weights non-negative and sum to 1. Sanity properties: equal τ_i ⇒ s_i = 1 for all i (normalized arms equal their non-normalized counterparts); γ = 1 ⇒ equal weights; γ = ∞ ⇒ FedAvg weights.

### 6.3 Worked examples of the cap (hand-checked) [D]

| Case | p | γ | κ | Result c |
|---|---|---|---|---|
| Simple | (0.6, 0.1, 0.1, 0.1, 0.1) | 1.5 | 0.3 | (0.3, 0.175, 0.175, 0.175, 0.175) |
| Under dropout (3 reporters) | (0.75, 0.125, 0.125) | 1.5 | 0.5 | (0.5, 0.25, 0.25) |
| Cascade (two passes) | (0.5, 0.26, 0.12, 0.12) | 1.2 | 0.3 | (0.3, 0.3, 0.2, 0.2) |

In the cascade, pass 1 clips 0.5 to 0.3 and rescales the rest to (0.364, 0.168, 0.168); 0.364 now exceeds 0.3, so pass 2 clips it and gives (0.2, 0.2) to the remaining two.

**Six validation properties** (to be checked before any training; see 11.9): (1) weights sum to 1 and lie in [0, κ]; (2) if no client exceeds κ then c = p; (3) order preserved (more data never yields less weight); (4) γ = 1 gives equal weights, γ → ∞ gives FedAvg; (5) unclipped clients keep their original ratios; (6) applying the cap twice changes nothing. The closed form and the iterative procedure must agree.

### 6.4 What is guaranteed and what is a heuristic

| Statement | Status |
|---|---|
| Averaging B under shared frozen A equals averaging full weight updates, for any weights | **[D] exact**, and matches the FFA-LoRA argument [V][R3] |
| Step normalization removes objective inconsistency | **[V] under FedNova's assumptions only**: SGD-type solver, fixed weights, appropriate participation, smoothness, bounded variance |
| Any weight vector converges to a stationary point of that weight vector's own objective | **[V] same assumptions** |
| Capping *improves* any metric | **No guarantee.** Capping changes the objective being optimized. Hypothesis only |
| Step normalization helps under AdamW | **No theory.** Empirical heuristic |
| Rule stable under identity-correlated dropout and per-round varying weights | **Outside the cited theory** |

**The rule is therefore an aggregation heuristic with partial theoretical grounding, not a guaranteed improvement.** Suggested wording: *"We combine a theory-backed correction for unequal local steps with a policy-based cap on client influence, and test empirically whether the combination helps."*

### 6.5 Novelty statement

We make **no novelty claim**. Nearest prior work: RB-LoRA (rank and data-size weighting) [R8], inverse-size weighting for LoRA [R9], FedNova (step normalization) [R7], q-FFL and related fairness methods [R13–R16], and influence bounding via update clipping [R11]. Our contribution is a **controlled empirical study** of one specific combination on FFA-style federated LoRA, with pre-registered success criteria and honest reporting of negative results.

---

## 7. Project objectives and measurable goals

| ID | Objective | Measurable criterion (thresholds provisional [A]) |
|---|---|---|
| O1 | **MVP**: federated LoRA training with 5 heterogeneous clients converges | Global validation loss decreases and plateaus in every core run; final balanced test accuracy within 5 points of the centralized reference in S1 (S2 gap reported, not thresholded) |
| O2 | Quantify dominance under FedAvg | Report each client's effective influence share per round; show it exceeds data share when compute is unequal |
| O3 | Evaluate the proposed rule vs. baselines | Outcome labeled **Win / Trade-off / No benefit / Harm** per pre-registered rules (Section 11.8) |
| O4 | Show behavior under dropout | Stability metrics (Section 11.6) for all arms in cell C3 |
| O5 | Reproducibility | Every core run reproducible from recorded seeds, configuration, and library versions |

---

## 8. Conceptual system architecture

```mermaid
flowchart TB
    subgraph SRV["SERVER - simulated aggregator"]
        G["Global state: frozen shared A0, trainable B, classification head"]
        SCH["Participation schedule: seeded, identical across all arms"]
        WE["Weight engine: data shares, gamma cap, step normalization"]
        AGG["Aggregation: update = sum of c_i * s_i * delta_i"]
        EVAL["Evaluation and logging: per-client accuracy, global accuracy, effective weights"]
    end
    subgraph CLI["SIMULATED CLIENTS - 5 clients, one GPU, run sequentially"]
        C1["Client 1: 60 percent of data, 40 local steps"]
        C2["Client 2: 10 percent of data, 20 steps"]
        C3["Client 3: 10 percent of data, 20 steps"]
        C4["Client 4: 10 percent of data, 10 steps"]
        C5["Client 5: 10 percent of data, 5 steps"]
    end
    G -->|"1. send B and head"| CLI
    SCH -->|"2. who reports this round"| WE
    CLI -->|"3. return delta_i, n_i, tau_i"| WE
    WE --> AGG
    AGG -->|"4. update global state"| G
    G --> EVAL
```

**Round walkthrough (if the diagram does not render).**
1. Server holds the global state: the shared frozen A (same on all clients), the trainable B, and the classification head.
2. The participation schedule (pre-generated from a seed) decides which clients report this round. Dropped clients simply do not report.
3. Each reporting client trains for its own step budget on its own private data and returns its parameter change Δ_i plus two numbers: its data count n_i and its step count τ_i. Raw data never leaves the client.
4. The weight engine computes data shares, applies the cap, and computes the step-normalization factors. The aggregator forms the new global state.
5. After each round the server evaluates the global model (global and per-client views) and logs the effective weights used.

**Framework mapping** [R]: the weight engine and aggregation live in a custom strategy built on Flower's FedAvg abstraction; the schedule and data partitions are framework-independent so a fallback to a plain simulation loop is cheap (Section 9, D5).

---

## 9. Design decisions

Status key: **Confirmed** (approved by the team), **Provisional** (recommended, team approved in principle), **Recommended** (finalized by this plan; may change only if evidence contradicts it), **Unresolved**.

| ID | Decision | Recommendation | Alternatives considered | Reasons | Risks / compatibility | Status |
|---|---|---|---|---|---|---|
| D1 | Contribution | Capped + step-normalized aggregation, treated as a heuristic | Rank-heterogeneous LoRA; dropout-robust method | Narrow, feasible, matches all three requirements, only server weights change | Crowded literature; benefit uncertain | Provisional (team) |
| D2 | LoRA variant | FFA-style for all arms | Plain LoRA; alternating A/B updates | Exact averaging, isolates weighting rule, half the communication | Reduced expressiveness; validated on other models/tasks only; needs larger learning rates; paper froze the head | Provisional (team); plain-LoRA sanity run = stretch |
| D3 | Model | **GPT-2 small (124M)** with classification head | DistilBERT; TinyLlama (1.1B) | Matches the suggested resources; decoder-only LLM family; documented LoRA targets and public GPT-2 classification adapters [R20]; small enough for free GPUs and a laptop GPU [A]; TinyLlama is roughly an order of magnitude larger and not justified in five days | No default pad token; FFA-LoRA not validated on GPT-2 small. **Fallback: DistilBERT** if GPT-2 classification proves unstable | Recommended |
| D4 | Task / data | AG News subset (4 classes), official test set held out for final reporting | SST-2; 20 Newsgroups | Simple, balanced, well documented [R19]; easy metrics | Easy task may hide differences between arms | Recommended |
| D5 | Framework | **Flower simulation with a custom FedAvg-style strategy** | Plain custom simulation loop | Named in the problem; single-GPU simulation and PEFT precedent [R18]; strategies are subclassable; same app can later run in deployment mode [R18]; q-FedAvg available as a baseline | Version churn; simulation engine debugging; beginner learning curve. **Time-boxed fallback:** if the end-to-end federated skeleton does not run by end of Day 1, switch to a plain loop (experiment logic is framework-independent) | Recommended |
| D6 | Local optimizer | **AdamW** (state reset each round) as primary; **SGD with momentum** as a theory-aligned check (stretch) | SGD+momentum primary | Adam-type optimizers outperform SGD on attention models in published evidence [R12]; FFA-LoRA's SGD results used ~1000 rounds, far beyond our budget [R3]; AdamW needs less tuning in a 5-day window | Step normalization becomes an *empirical heuristic* (no FedNova theory); amplification risk (Section 13.1) | Recommended |
| D7 | Number of clients | 5 | 3–4 | Top of the allowed range; room for one dominant client and graded weak clients | Compute | Provisional |
| D8 | Data scenarios | S1 (quantity skew, IID labels), S2 (quantity skew + designed label skew) | Dirichlet-only partition | S1 tests "does the rule do harm when nothing is unfair"; S2 is the stress test where dominance can matter | S2 is engineered and not representative of all federations | Provisional (team) |
| D9 | Weak-device simulation | Fixed per-client **local-step budget** per round, independent of data size: τ = (40, 20, 20, 10, 5) [A] | Fixed local epochs | Separates data richness from compute; fixed epochs would make step count proportional to data size and compound dominance | Steps are a proxy for compute power, not real hardware | Recommended |
| D10 | Baseline | FedAvg (data-share weights) on FFA-style B + head | Plain-LoRA FedAvg; FedProx | Standard, simplest | None | Recommended |
| D11 | Dropout model | D1: each client absent each round with probability 0.3, seeded schedule shared by all arms, at least one reporter per round [A]. Stretch D2: dominant client leaves permanently at the midpoint | Mid-round partial updates | Simple, controlled, comparable across arms | Real dropout is messier; whole-round absence only | Provisional |
| D12 | Cap parameter | γ = 1.5, fixed in advance; sweep is a stretch | Tuning γ on test data | Fixed in advance to avoid tuning to the result; binds only on the dominant client in the main design (κ = 0.3 vs. next-largest share 0.1) | Arbitrary choice; may be too weak or too strong | Recommended |
| D13 | Classification head | Trained and aggregated with the same weights (the head is one matrix, so averaging is exact) | Frozen random head (as in the FFA-LoRA paper) | A trained head is the default in public GPT-2 setups [R20]; avoids depending on a random head | Head receives the same cap/normalization; adds a parameter group to verify | Recommended; frozen head = fallback |
| D14 | Numeric hyperparameters | See Section 11.4 (provisional values) | n/a | Cannot be fixed by research alone | Must be calibrated | **Unresolved [U]** |

---

## 10. Baseline and proposed improvement

### 10.1 Baseline
A1: FedAvg over FFA-style B and head, weights = data shares. Chosen because it is the established reference and the simplest possible.

### 10.2 Proposed improvement
A5: cap (γ = 1.5) plus step normalization, with A2–A4 as ablations that isolate each component. Equal weighting (A2) is included because a skeptic will ask whether the cap is just a complicated way to average equally.

### 10.3 Why both components (illustration) [D]
Data shares p = (0.6, 0.1, 0.1, 0.1, 0.1), steps τ = (40, 20, 20, 10, 5). Under SGD-type accounting, a client's effective influence on the *direction* of training is proportional to (weight × steps):

| Arm | Client 1 (dominant) | Client 2 | Client 3 | Client 4 | Client 5 (weakest) |
|---|---|---|---|---|---|
| A1 FedAvg | 81.4% | 6.8% | 6.8% | 3.4% | 1.7% |
| A2 Equal weights, no normalization | 42.1% | 21.1% | 21.1% | 10.5% | 5.3% |
| A3 Cap only (γ = 1.5) | 55.5% | 16.2% | 16.2% | 8.1% | 4.0% |
| A5 Cap + step-norm | 30.0% | 17.5% | 17.5% | 17.5% | 17.5% |

Reading: capping alone still leaves the dominant client at 55% because it also runs the most steps; step normalization is what makes the *intended* weights the *actual* weights. **Caveat:** this accounting is exact only for SGD-type solvers. For AdamW it is an approximation that we test empirically (diagnostic in 11.7).

---

## 11. Experimental methodology

### 11.1 Questions the experiments answer
- Q1: Does federated FFA-LoRA training converge under heterogeneity? (MVP)
- Q2: How much does the data-rich client dominate under FedAvg?
- Q3: Does the cap reduce dominance without hurting overall quality (S1), and does it help the worst-served client (S2)?
- Q4: Does step normalization help when step budgets differ?
- Q5: Is the combined rule stable under dropout?

### 11.2 Scenarios

| Scenario | Data | Purpose |
|---|---|---|
| **S1** | Sizes 60/10/10/10/10 percent; labels IID (each client roughly uniform over the 4 classes) | **Harmlessness and dominance test.** Since all clients have the same distribution, no one is hurt by dominance, so we expect *no accuracy benefit* from capping. A benefit here would be surprising; a cost is possible |
| **S2** | Same sizes; client 1 concentrated on World/Sports (about 45/45/5/5 percent), clients 2–5 concentrated on Business/Sci-Tech (about 5/5/45/45 percent) [A, provisional proportions] | **Designed stress test.** Dominance can bias the shared model toward the dominant client's classes. Results do not generalize to all federations |

Both scenarios use the compute profile D9 (τ = 40, 20, 20, 10, 5, with the dominant client also the strongest). A *reversed* profile is a stretch.

### 11.3 Mandatory core comparison (kept deliberately small)

**Cells:**
- **C1** = S1 + heterogeneous steps + no dropout
- **C2** = S2 + heterogeneous steps + no dropout
- **C3** = S2 + heterogeneous steps + dropout D1

**Arms (5):** A1 FedAvg, A2 Equal weights, A3 Cap only, A4 Step-norm only, A5 Cap + step-norm.
**Seeds:** 3 per cell and arm (the seed controls A and head initialization, data sampling order, and the dropout schedule; the partition proportions are fixed per scenario).
**Reference:** a centralized FFA-LoRA run on the pooled data of each scenario, 3 seeds each.
**Run count:** 3 cells × 5 arms × 3 seeds = 45 federated runs + 6 centralized = **51 runs**, plus a handful of learning-rate calibration runs. Wall-clock per run is **[U]**; if runs take too long, cut seeds from 3 to 2 before cutting cells.

*Free check:* with equal step budgets, step normalization changes nothing (FedNova reduces to FedAvg), so no "uniform steps" runs are needed; this is verified as a property instead (11.9).

### 11.4 Provisional numeric settings [A / U]

| Item | Provisional value | Note |
|---|---|---|
| Training pool | about 20,000 AG News training examples across 5 clients, plus a held-out balanced validation set (about 4,000) not given to any client | Calibrate for run time |
| Rounds | 20 | |
| Local batch size | 16 | |
| Max sequence length | 128 | |
| LoRA rank r | 8 | FFA-LoRA's setting [R3] |
| Step budgets τ | (40, 20, 20, 10, 5) | |
| Learning rate | Chosen from a small grid on **A1 only**, in cell C2, on the validation set; all other arms inherit it | Conservative: tuning favors the baseline |
| γ | 1.5 | Fixed in advance |

### 11.5 Metrics

**Primary**
- **P1: Worst-client accuracy.** Each client has a local test set: official-test examples sampled to match that client's label proportions (fixed seed). P1 = minimum accuracy of the *global* model across the five local test sets.
- **P2: Global balanced accuracy.** Accuracy on the full official test set (balanced across classes).

**Secondary**
- **Mixture accuracy:** accuracy on test examples sampled in proportion to the pooled training label mix. This is the "pessimistic" view, since it mirrors what the dominant client contributes.
- Mean client accuracy and client accuracy gap (best minus worst).
- **Convergence:** validation-accuracy curve over rounds; area under that curve; rounds to reach 90% of the centralized reference's final validation accuracy [A].
- **Stability:** standard deviation of global validation accuracy over the last five rounds; largest single-round drop.
- **Influence:** each client's *effective influence share* = (c_i · s_i · ‖Δ_i‖) / Σ_j (c_j · s_j · ‖Δ_j‖), per round, plus the maximum share ("dominance index").
- **Communication:** bytes per client per round (identical across arms under FFA-LoRA; reported for completeness, and matters only versus plain LoRA).

**Why two global views.** The official test set is class-balanced, which *favors* any method that reduces the dominant client's pull in S2. The mixture view is the counterweight. We report both and pre-commit to how each is used (11.8).

### 11.6 Controlled variables
Same model weights, same shared A and head initialization (per seed), same partitions, same step budgets, same optimizer and learning rate, same number of rounds, same batch size, same dropout schedule (generated once per seed and reused by every arm), same evaluation sets, same library versions. **Only the weights c_i and scaling s_i differ between arms.**

### 11.7 Diagnostics
- **Norm-versus-steps diagnostic (heuristic check).** Log ‖Δ_i‖ and τ_i for every reporting client and round. Step normalization assumes progress grows roughly linearly with steps. If ‖Δ_i‖ grows much more slowly (noise-dominated regime), dividing by τ_i over-amplifies weak clients (see 13.1). This diagnostic tells us whether the AdamW heuristic is plausible.
- **Weight logging:** record c_i, s_i, τ_eff, and |S_t| every round.
- **Participation record:** realized participation rate per client.

### 11.8 Pre-registered hypotheses and decision rules (thresholds provisional [A])

| ID | Hypothesis | Cell | Outcome rule |
|---|---|---|---|
| H1 | The cap does no material harm when nothing is unfair, while reducing the maximum influence share | C1 | **Harmless** if P2 for A3/A5 is within 1 point of A1 in the mean, and the dominance index drops. **Harm** if P2 falls by more than 1 point. No accuracy *gain* is expected |
| H2 | Capping helps the worst-served client under label skew | C2 | **Win**: P1 of A5 (or A3) exceeds A1 by at least 1 point in all 3 seeds **and** P2 and mixture accuracy each drop by no more than 1 point. **Trade-off**: P1 gain of at least 1 point but a loss of more than 1 point in P2 or mixture accuracy. **No benefit**: P1 gain below 1 point. **Harm**: P1 falls |
| H3 | Step normalization helps when step budgets differ | C2, C3 | A4 vs A1 and A5 vs A3: better area under the validation curve or better P1, consistent in direction across seeds; the norm-versus-steps diagnostic must not contradict the heuristic |
| H4 | The combined rule is no less stable under dropout | C3 | A5 stability metrics no worse than A1's, with 3 seeds shown individually |

**Statistics.** Three seeds do not support significance testing. We report per-seed values, means and standard deviations, and *paired* per-seed differences (the same seed gives the same partitions and dropout schedule for every arm). We use the word "consistent" for same-direction results across all seeds, not "significant."

### 11.9 Validation of components (before any claim)
1. **Cap properties:** the six properties and the three worked examples; closed form and iterative procedure agree; random weight vectors checked.
2. **Equal-steps identity:** with equal τ_i, normalized arms equal their non-normalized counterparts.
3. **Limit cases:** γ = 1 gives equal weights; γ = ∞ gives FedAvg.
4. **FFA exactness:** the aggregated weight update equals the weighted sum of client weight updates (within numerical tolerance) for arbitrary weights.
5. **Dropout schedule:** same seed yields an identical schedule for every arm; at least one reporter per round.
6. **Weight logs:** weights sum to 1 every round; τ_eff consistent with the formula.
7. **Partition audit:** client sizes and label proportions match the scenario tables; no overlap between training data and the official test set.
8. **Reproducibility:** rerunning a seed reproduces results within tolerance (GPU nondeterminism noted).
9. *(Stretch)* **Plain-LoRA cross-term check:** shows the nonzero gap predicted by F1.

### 11.10 Reproducibility requirements
Record seeds (init, data order, dropout schedule), configuration, library and framework versions, model and dataset identifiers, per-round logs, and the exact partition tables. Fixed seeds across arms for paired comparison. Any run excluded from reporting must be listed with a reason.

---

## 12. Expected outcomes (hypotheses, not results)

We have **no results**. Our prior expectations, labeled as hypotheses:

- **C1:** capping costs little or nothing in accuracy; the main visible effect is a lower influence share for the dominant client.
- **C2:** capping is the plausible place for a worst-client gain, possibly with a small loss on the mixture view. This is the single most important test and could easily come out as "Trade-off" or "No benefit."
- **Step normalization:** plausible benefit when step budgets differ; plausible harm (noise amplification) if weak clients' updates are over-scaled.
- **C3:** both rules likely remain trainable; differences in stability are uncertain.

**Every outcome is reportable.** "No benefit" and "Trade-off" are legitimate findings; the project is designed so that a negative result still yields a defensible contribution: a characterization of when capping and normalization do and do not matter, with dominance measurements.

---

## 13. Critical review, risks, limitations, and fallbacks

### 13.1 Where the method could fail (we challenge ourselves)

1. **Capping changes the objective.** It is a policy choice, not an optimization fix [V][R7]. Whether it counts as an "improvement" depends on the metric, which is why the primary and mixture metrics are pre-committed.
2. **S1 cannot show an accuracy benefit.** When every client's data is statistically the same, dominance hurts nobody. S1 is a harmlessness check only. Capping may even slightly hurt by discarding the dominant client's extra statistical value.
3. **S2 is designed to favor fairness metrics.** The balanced test set and the engineered label skew are both favorable to a method that reduces the dominant client's pull. The mixture view and explicit "Trade-off" label counter this, but the limitation remains.
4. **Step normalization trades bias for variance** [D from F3's variance term]. Under an SGD-style noise model, client i's noise contribution to the aggregate is proportional to c_i · τ_eff / √τ_i. For our profile with γ = 1.5: (client 1 → 1.03, client 2 → 0.85, client 3 → 0.85, client 4 → 1.20, client 5 → 1.69) in relative units. The weakest client's noise contribution is about 1.65× the dominant client's. **The weakest client's noisy updates are amplified the most.** A bounded normalization factor (clipping s_i) is a possible refinement (stretch).
5. **AdamW removes the theory.** The normalizer τ_i is a heuristic under adaptive optimizers [V][R7]. The norm-versus-steps diagnostic helps, but cannot prove it.
6. **Dropout correlated with client identity is outside the theory.** Weights recomputed each round mean the effective objective changes from round to round.
7. **FFA-LoRA limits expressiveness** and was not validated on GPT-2 small or AG News. Absolute accuracy may be lower than plain LoRA for every arm.
8. **Simpler alternatives a skeptic will propose:** (a) *equal weighting* (included as A2); (b) *subsampling the dominant client's data* (discards data, rather than down-weighting it; stretch baseline); (c) *q-FedAvg* (fairness-oriented, in Flower; stretch baseline); (d) *inverse-size weighting* [R9] (stretch arm).
9. **Evaluation caveats:** one dataset, one model, five clients, three seeds, simulated compute heterogeneity, no real devices.
10. **Hyperparameter fairness:** tuning on A1 only is conservative but means the proposed arms were never tuned; poor γ or learning-rate fit could hide a real effect.
11. **Easy task:** AG News may be too easy to separate the arms.

### 13.2 Risk and fallback table

| Risk | Likelihood / impact | Fallback |
|---|---|---|
| Flower integration eats time | Medium / high | Plain simulation loop (experiment logic framework-independent); decide by end of Day 1 |
| GPT-2 classification unstable (padding, head) | Medium / medium | Define padding token; if still unstable, switch to DistilBERT |
| FFA-LoRA underperforms badly with small budgets | Low–medium / high | Raise rank; use frozen-head variant as in the paper; as last resort, plain LoRA for all arms with the averaging caveat stated |
| AdamW normalization unstable | Medium / medium | Run the SGD+momentum theory-aligned arm; or report step-norm as non-beneficial |
| Run time too long | Medium / medium | Fewer seeds (3 → 2), fewer rounds, smaller pool; drop γ sweep and all stretch items |
| No arm differences visible | Medium / low | Report as a negative result; emphasize dominance measurements and harmlessness |
| Library version drift | Medium / low | Pin and record versions |
| Memory limits on the laptop GPU (about 6 GB, to be confirmed) | Low–medium / low | Use Colab/Kaggle; smaller batch |

### 13.3 Assumptions (explicit)
Steps are an adequate proxy for compute power [A]; GPT-2 small fits free GPUs and a laptop GPU [A]; the provisional numeric settings are workable [A]; the AdamW normalization heuristic is plausible [A]; per-round independent dropout is a reasonable first model [A].

---

## 14. Scope: Mandatory MVP vs. contribution vs. stretch vs. out of scope

**Mandatory MVP** (satisfies the problem statement)
- 5 simulated clients with different data splits and step budgets; shared FFA-style LoRA model on GPT-2 small; AG News.
- Federated training converges (O1), with a centralized reference.
- Dropout simulated (cell C3).

**Primary contribution** (one improvement)
- Capped (γ = 1.5) + step-normalized aggregation (A5) vs. FedAvg (A1), with ablations A2–A4, across cells C1–C3.

**Stretch goals, ranked by value per cost**
1. γ sweep (about {1, 1.25, 2, 3, ∞}) in C2.
2. Plain-LoRA FedAvg sanity comparison in C2 (shows FFA-LoRA is not a handicapped baseline; checks F1 numerically).
3. SGD+momentum theory-aligned arm in C2 (momentum-specific normalizer, buffers reset each round).
4. Dropout scenario D2: dominant client leaves permanently at the midpoint.
5. Reversed compute profile: dominant client is the weakest.
6. Clipped normalization factor (bounded s_i) to limit noise amplification.
7. Extra baselines: q-FedAvg (Flower), inverse-size weighting, dominant-client subsampling.
8. Leave-one-out influence measurement (expensive: one extra run per client per arm).
9. DistilBERT replication.

**Out of scope:** rank-heterogeneous LoRA; differential privacy and secure aggregation; real devices or deployment; TinyLlama or larger models; generation tasks; personalization; asynchronous FL; communication compression; large hyperparameter searches; mid-round partial updates.

---

## 15. High-level sequence of project phases

### 15.1 Overall phases
1. **Planning and research** (this document). Complete.
2. **Calibration and validation of building blocks** (Day 1).
3. **Baseline federated runs** (Day 2).
4. **Proposed rule and core cells** (Days 3–4).
5. **Analysis, figures, write-up, demonstration** (Day 5).

### 15.2 Round 1 submission map (plan-only judging)
Round 1 is judged on the technical plan, per the team's check of the official site. The submission should lead with: Section 1 (summary), Section 3–4 (problem and research), Section 6 (method and honest guarantee table), Section 8 (architecture diagram), Section 11 (methodology and pre-registered criteria), and Section 13 (critical review). Section 15.3 shows a realistic post-Round-1 plan. **If Round 1 requires a different format or page limit, only presentation changes, not the technical content.**

### 15.3 Five-day implementation roadmap (after Round 1; phases, not code tasks)

| Day | Focus | Done when |
|---|---|---|
| **Day 1: Foundations and calibration** | Confirm environment and record versions. Run an end-to-end federated skeleton with the chosen framework (go/no-go on Flower vs. plain loop by end of day). Generate and audit the S1/S2 partitions. Run the centralized reference and small learning-rate calibration. Validate the cap math and FFA exactness (11.9 items 1–4) | Validation checks pass; framework decision made; centralized reference exists |
| **Day 2: Baseline federated runs** | FedAvg (A1) on S1 and S2 with heterogeneous steps; verify convergence; verify dropout schedule and logging | A1 converges in C1 and C2; logs complete |
| **Day 3: Proposed rule** | Arms A2–A5 on C1 and C2; first full set of seeds; diagnostics | C1 and C2 complete for all arms |
| **Day 4: Dropout and remaining seeds** | Cell C3; complete seeds; interim analysis; start the top stretch item only if on schedule | Core 51 runs complete (or reduced seed count recorded) |
| **Day 5: Analysis and delivery** | Outcome labels per Section 11.8; figures; write-up; demo; buffer for reruns | Results reported honestly with the outcome labels, including negative results |

**Cut order if time is short:** stretch items first, then seeds (3 → 2), then rounds, **never** the validation checks or the harmlessness cell C1.

---

## 16. Unresolved decisions and assumptions

| ID | Item | How it gets resolved |
|---|---|---|
| U1 | Numeric hyperparameters (pool size, rounds, batch size, rank, step budgets, learning rate) | Day 1 calibration; values in 11.4 are provisional |
| U2 | Whether Flower integration is smooth for our version set; exact failure and dropout API behavior | Day 1 go/no-go; fallback is a plain loop |
| U3 | GPT-2 padding-token and classification-head handling; whether PEFT allows freezing A directly | Day 1 integration check |
| U4 | Whether the AdamW normalization heuristic is plausible | Norm-versus-steps diagnostic in core runs |
| U5 | Whether γ = 1.5 is a sensible cap | Stretch γ sweep; pre-specified value kept as the primary result |
| U6 | The 1-point and "90 percent of centralized" thresholds | Provisional conventions; revisit once the centralized reference exists, before looking at arm comparisons |
| U7 | Exact S2 label proportions | Fix and record the table on Day 1 before any arm is run |
| U8 | Per-run wall-clock time on available GPUs | Measured Day 1; drives seed/round cuts |
| U9 | Round 1 formatting details (diagram format, page limits) | Team's check of the submission portal |

---

## 17. References

Tags: **[fetched]** = read in this research session; **[background]** = cited from background knowledge, not re-fetched this session.

- **[R1]** Hu et al., *LoRA: Low-Rank Adaptation of Large Language Models*, arXiv:2106.09685 [background].
- **[R2]** McMahan et al., *Communication-Efficient Learning of Deep Networks from Decentralized Data* (FedAvg), arXiv:1602.05629 [background].
- **[R3]** Sun et al., *Improving LoRA in Privacy-preserving Federated Learning* (FFA-LoRA), ICLR 2024. https://arxiv.org/abs/2403.12313 [fetched]
- **[R4]** Wang et al., *FLoRA: Federated Fine-Tuning Large Language Models with Heterogeneous Low-Rank Adaptations*, NeurIPS 2024. https://arxiv.org/abs/2409.05976 [fetched]
- **[R5]** Cho et al., *Heterogeneous LoRA for Federated Fine-tuning of On-Device Foundation Models* (HetLoRA), EMNLP 2024. https://arxiv.org/abs/2401.06432 [fetched]
- **[R6]** *Federated Fine-tuning of Large Language Models under Heterogeneous Tasks and Client Resources* (FlexLoRA), NeurIPS 2024. https://arxiv.org/abs/2402.11505 [fetched]
- **[R7]** Wang et al., *Tackling the Objective Inconsistency Problem in Heterogeneous Federated Optimization* (FedNova), NeurIPS 2020. https://arxiv.org/abs/2007.07481 [fetched in full]
- **[R8]** *RB-LoRA: Rank-Balanced Aggregation for Low-Rank Adaptation with Federated Fine-Tuning*, EACL 2026 Findings. https://preview.aclanthology.org/ingest-eacl/2026.findings-eacl.88.pdf [fetched, search excerpt]
- **[R9]** *When More Parameters Hurt: Foundation Model Priors Amplify Worst-Client Disparity Under Extreme Federated Heterogeneity*, arXiv:2605.08992 (preprint; peer-review status not verified). https://arxiv.org/pdf/2605.08992 [fetched, search excerpt]
- **[R10]** *LoRA-FAIR: Federated LoRA Fine-Tuning with Aggregation and Initialization Refinement*, arXiv:2411.14961. https://arxiv.org/pdf/2411.14961 [fetched, search excerpt]
- **[R11]** McMahan et al., *Learning Differentially Private Recurrent Language Models*, ICLR 2018. https://arxiv.org/abs/1710.06963 [fetched, search excerpt]
- **[R12]** Zhang et al., *Why are Adaptive Methods Good for Attention Models?*, NeurIPS 2020. https://arxiv.org/abs/1912.03194 [fetched]
- **[R13]** Li et al., *Fair Resource Allocation in Federated Learning* (q-FFL), arXiv:1905.10497 [listed in R7's bibliography; not read].
- **[R14]** Mohri et al., *Agnostic Federated Learning*, arXiv:1902.00146 [listed in R7's bibliography; not read].
- **[R15]** *A Dynamic Reweighting Strategy for Fair Federated Learning* (DRFL). https://par.nsf.gov/servlets/purl/10389399 [fetched, search excerpt]
- **[R16]** *FedLBW: A Loss-Based Weighting Strategy for Federated Learning on Non-IID Data in Wireless Networks*. https://arxiv.org/pdf/2608.07007 [fetched, search excerpt]
- **[R17]** *FedLoDrop: Federated LoRA with Dropout for Generalized LLM Fine-tuning*, arXiv:2510.12078. https://arxiv.org/pdf/2510.12078 [fetched, search excerpt]
- **[R18]** Flower documentation and apps: FlowerTune LLM example https://flower.ai/docs/examples/flowertune-llm.html ; FlowerTune app page https://flower.ai/apps/heart-ai-lab/flowertune-med-jslmedllama ; QFedAvg https://flower.ai/docs/framework/ref-api/flwr.server.strategy.QFedAvg.html ; FaultTolerantFedAvg https://flower.ai/docs/framework/main/fr/ref-api/flwr.server.strategy.FaultTolerantFedAvg.html [fetched, search excerpts; behavior to be verified against installed version]
- **[R19]** AG News: TensorFlow Datasets catalog https://www.tensorflow.org/datasets/catalog/ag_news_subset ; original paper Zhang, Zhao, LeCun, *Character-level Convolutional Networks for Text Classification*, https://arxiv.org/abs/1509.01626 [fetched, catalog excerpt]
- **[R20]** Public GPT-2 sequence-classification LoRA adapter configuration (example): https://huggingface.co/DrishtiSharma/gpt2-hh-rlhf/blob/main/adapter_config.json [fetched, search excerpt; illustrates compatibility only]

---

## Appendix A: Mathematical notes

**A.1 Proof sketch of the LoRA averaging identity [D].** Let Σp_i = 1. Then Σ_i p_i B_i A_i = Σ_i Σ_j p_i p_j B_i A_i. Hence (Σ p_i B_i)(Σ p_j A_j) − Σ p_i B_i A_i = Σ_i Σ_j p_i p_j B_i (A_j − A_i). Symmetrizing over (i, j) gives ½ ΣΣ p_i p_j (B_i − B_j)(A_j − A_i) = −Σ_{i<j} p_i p_j (B_i − B_j)(A_i − A_j). If all clients share A, every factor (A_i − A_j) is zero and the error vanishes, for any weights.

**A.2 Cap: existence and uniqueness [D].** Define f(λ) = Σ_i min(λ p_i, κ). f is continuous and non-decreasing, f(0) = 0, and for large λ every term equals κ, giving f = |S|κ = γ ≥ 1. So a λ with f(λ) = 1 exists. It is unique except in the degenerate case γ = 1, where all c_i equal κ = 1/|S| regardless. The iterative "clip and redistribute" procedure terminates in at most |S| passes, since each pass either finishes or clips at least one more client, and its fixed point has exactly the form c_i = min(λ p_i, κ).

**A.3 Effective-influence accounting under SGD [D].** Under vanilla SGD with τ_i local steps, the update Δ_i is a sum of τ_i gradient steps, so FedAvg's weight on the *per-step direction* is proportional to p_i τ_i [R7]. Normalizing by τ_i and weighting by c_i gives per-step-direction weights equal to c_i, which is the point of Section 10.3.

**A.4 Momentum normalizer [V][R7].** For SGD with momentum ρ and buffers reset each round, the normalizer is ‖a_i‖₁ = [τ_i − ρ(1 − ρ^{τ_i})/(1 − ρ)] / (1 − ρ), not τ_i. This applies only to the SGD+momentum stretch arm.

---

## Appendix B: Glossary

- **Aggregation:** how the server combines client updates.
- **Client dropout:** a client not reporting in a round.
- **Effective influence:** how much a client actually moves the shared model, after weights and step counts.
- **FFA-LoRA:** LoRA with the A matrix frozen and shared; only B is trained.
- **Heuristic:** a sensible rule without a proof that it works.
- **Non-IID:** clients' data distributions differ.
- **Objective inconsistency:** converging to the optimum of the wrong weighted objective.
- **Round:** one cycle of send, local train, return, aggregate.
- **Stationary point:** a point where the model stops improving locally (a minimum or similar).
- **τ (tau):** number of local training steps a client ran in a round.
