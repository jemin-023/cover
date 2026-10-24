# Problem statement — Theme 1 "Efficient AI at Scale", Problem 1

## Verbatim

> **Cheap Fine-Tuning Across Weak, Scattered Devices**
>
> **Context:** Organizations often want to specialize a shared model using data that lives on many
> different machines without moving the raw data anywhere.
>
> **Challenge:** Build a lightweight fine-tuning scheme where even low-power devices can meaningfully
> contribute updates to a shared model, training stays stable even when devices drop out mid-run, and
> one data-rich device can't quietly dominate the result.
>
> **Starter resources:** HuggingFace PEFT (LoRA) + an open federated learning framework (e.g. Flower),
> applied to a small open model (GPT-2 or TinyLlama scale).
>
> **Minimum viable:** simulate 3–5 nodes with different data splits and compute budgets; show the
> shared model converges despite the heterogeneity.
>
> **Stretch goals:** simulate node dropout mid-training; compare a smarter aggregation strategy
> against naive averaging.

## Reading of the requirements

| ID | Requirement (PS wording) | Formal reading used in `02_math/` | Where addressed |
|----|--------------------------|-----------------------------------|-----------------|
| R1 | "lightweight fine-tuning" | adapter-only training (LoRA family), tiny uplink, CPU-feasible | `02_math/03` §1 (exactly-linear core) |
| R2 | "low-power devices can **meaningfully** contribute" | a device's objective keeps its constitutional weight π_k even if it runs few steps, trains few layers, or reports noisy/partial updates | `02_math/02` Thm 2, `02_math/04` Prop. 5 |
| R3 | "stable even when devices **drop out mid-run**" | partial work is usable; the aggregate changes little when a device disappears (participation sensitivity) | `02_math/03` §4, `02_math/04` Thm 4 |
| R4 | "one data-rich device can't **quietly** dominate" | (a) influence is explicit and auditable each round; (b) a client's influence has a ceiling independent of its data size | `02_math/02` Thm 2, `02_math/04` Thm 1 |
| R5 | "shared model converges despite heterogeneity" | convergence to a stationary point of the *intended* objective F_π, not a surrogate | `02_math/04` Thm 5 |
| R6 | "compare a smarter aggregation strategy against naive averaging" | FedAvg/FedIT vs FedNova, MIFA, CHORUS (+ ablations) | `WORKLOG.md`, `code/` |

### The word "quietly"
Dominance in FedAvg is not just about the `n_k/n` weight anyone can see. It also comes in through
three channels nobody configured: more local steps, higher availability, and larger update norms.
`02_math/02` shows these multiply, which makes the effective weight roughly quadratic in data share.
"Quiet" dominance means dominance through these unconfigured channels; the fix is to make every
channel explicit.

## Constraints agreed with the user
- No large-model training; validate on toy problems and small nets (numpy). The math is the deliverable.
- Keep `WORKLOG.md` updated with what worked and what didn't.
