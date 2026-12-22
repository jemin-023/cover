# Results

Loss is the mean, over clients, of the held-out next-token cross-entropy in nats per token (lower is better). Unless
noted: GPT-2 small (124M), five clients with five text domains (news, wiki, dialogue, legal, code), 40 federated rounds,
paired seeds, one-sided Wilcoxon signed-rank tests with Holm correction, and rules written down before the runs
(the `prereg_*.md` files in [`code/results/lm/`](../code/results/lm)).

"COVER" in these tables is the final method, `COVER-rtr2-r0-clip`: full-depth weak devices, per-block FedNova average,
update clipping, server momentum and the robust trust region.

## 1. COVER against baselines (20 paired seeds)

| Baseline | Baseline loss | COVER loss | COVER better on | Test |
|---|---:|---:|:---:|---|
| FedNova + clipping | 2.988 | 2.820 | 20/20 | `lm11_analysis.txt` |
| TrimmedMean | 3.047 | 2.820 | 20/20 | `lm13x_analysis.txt` |
| MIFA | 3.067 | 2.820 | 20/20 | `lm13x_analysis.txt` |
| FedAdam | 3.073 | 2.820 | 20/20 | `lm13x_analysis.txt` |
| FedProx | 3.081 | 2.820 | 20/20 | `lm13x_analysis.txt` |
| FedAvg, tuned | 3.082 | 2.820 | 20/20 | preregistered, `lm13_analysis.txt` |
| Drop the weak devices | 3.153 | 2.820 | 20/20 | preregistered, `lm11_analysis.txt` |
| FedAvg, untuned | 3.288 | 2.820 | 20/20 | preregistered, `lm11_analysis.txt` |

- FedAvg's tuning was repeated on finer grids (`lm12_analysis.txt`, `lm13_analysis.txt`); COVER stayed ahead on 20/20
  seeds each time, by 0.26 to 0.29 nats.
- TrimmedMean, MIFA, FedAdam and FedProx are shown at the best local learning rate found in an exploratory re-tune. In
  the preregistered comparison at a shared learning rate COVER also beat all four on 20/20 seeds, by 0.23 to 0.27 nats
  (`lm13p2_analysis.txt`). Their tuning grids are small.
- A run where every device does all its steps at full depth, and each round waits for the slowest, reaches about
  0.017 nats lower than COVER. The preregistered non-inferiority margin of 0.02 was narrowly missed (upper 95% bound
  0.0208, `lm12_analysis.txt`).
- Next-token accuracy: COVER 48.8%, FedNova 46.8%, tuned FedAvg 45.7%, untuned FedAvg 42.4%.
- The weak devices' own domains improve by 0.87 (legal) and 0.69 (code) nats over the un-adapted model, against 0.36
  and 0.36 for FedNova. On the worst-off client COVER is only slightly better than FedNova (3.743 against 3.760).

## 2. A data-rich device (preregistered, 20 seeds per world)

One client holds 60% of all data. Its *pull* on the model is its share of the update relative to an equal share
(`lm10_analysis.txt`).

| Method | Pull, same-domain world | Pull, different-domain world |
|---|---:|---:|
| FedAvg | 2.93× | 2.91× |
| FedNova + clipping | 0.59× | 0.41× |
| **COVER** | **0.35×** | **0.29×** |

The preregistered bound was at most 1.25×. In the different-domain world FedAvg diverged above the untrained loss on
every seed while COVER did not. In the same-domain world COVER cost 0.009 nats against FedNova.

## 3. Scale

| Setting | COVER | FedNova | FedAvg | Source |
|---|---:|---:|---:|---|
| TinyLlama 1.1B, 10 seeds, deployed (averaged) model | **2.096** | 2.204 | 2.909 | `scale3_analysis.txt` |
| 20 clients, 5 sampled per round, 10 seeds (COVER's margin) | — | −0.118 | −0.203 (tuned) | `lm12_analysis.txt` |

Both were preregistered and passed all primary rules; on TinyLlama COVER is better than FedNova on 9/10 seeds and than
FedAvg on 10/10. An earlier, smaller TinyLlama run did not pass (`scale2_analysis.txt`): one seed diverged and six seeds
were too few.

## 4. When devices hold similar data

Coverage is meant for devices that differ. When all clients hold the same mix, plain COVER is up to about 0.03 nats
worse than FedAvg (`lm9_analysis.txt`). **COVER+NR** adds a check before round 1: each client computes a few gradients,
and the server runs COVER only if the clients differ enough. On fresh seeds the check chose correctly in 64 of 64
cases, and the run is then identical to the chosen method (preregistered, `d8_analysis.txt`,
[`research/d8`](../research/d8)).

## 5. Privacy

**COVER-SA** runs the method under secure aggregation (20 seeds,
[`research/d10/2026-12-12_privacy`](../research/d10/2026-12-12_privacy)).

| Measurement | Value |
|---|---|
| Extra loss caused by secure aggregation | +0.0003 nats |
| Server's guess of a client's domain, from that client's own update | 98% correct (chance 20%) |
| From one round's secure sum | 28% |
| By differencing sums across rounds | 95% |
| Membership-inference AUC on the released model, largest client | 0.80 (0.91 under FedAvg) |

Secure aggregation hides who sent what within a round. It does not protect against differencing across rounds or
against membership inference on the released model; that needs differential privacy. COVER's small clients are more
exposed than under FedAvg.

## 6. Small-network testbed

On a 3-layer NumPy network with five clients, COVER lowered the target loss in every heterogeneous world, by
0.11–0.16 nats against the strongest tuned baseline (preregistered, 20 seeds). The controls show the gain comes from
coverage, not from extra steps or extra compute. On a 6-layer network the gain grows with how different the clients are
in the lower layers. Details: [technical report](TECHNICAL_REPORT.md), section 5.

## 7. What did not work

| Idea | Outcome |
|---|---|
| CHORUS: empirical-Bayes pooling on the server (first proposal) | A tuned FedNova with momentum ties it and beats it on worst-client accuracy |
| COVER+DC: data-consistency correction | Helped on small networks; did not transfer to GPT-2 |
| Borrowing lower-layer updates across clients | Optimal in theory; no reliable benefit in training |
| Asynchronous aggregation | No gain on the small network (preregistered) |
| COVER+PW, COVER+AG, COVER+SC (dropout, influence and step-size add-ons) | Help in specific stress cases but did not pass all their preregistered rules; optional |
