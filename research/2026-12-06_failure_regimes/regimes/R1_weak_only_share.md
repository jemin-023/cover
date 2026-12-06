# R1 (P1): weak-device domains partly held by strong clients

**Prediction (PHASE1 §5, before testing).** A win only when the weak-only share is high (best guess ≥ 0.75); tie or
loss below.

**Evidence** [existing GPT-2 rows] (`scripts/p1_weak_share.out`). Weak-only share of legal+code data against
SAFE2 − FedNova-clip:

| world | weak-only share | SAFE2 − FedNova-clip |
|---|---|---|
| X | 1.00 | −0.165 |
| QX | 1.00 | −0.162 |
| Q | 0.47 | +0.009 |
| H | 0.38 | +0.012 |
| S1 | 0.15 | +0.016 |

The ordering matches the coverage-floor theory's sign: a block loses only the data that uncovered clients alone hold.

**CPU probe: none has power.**
- The toy overstates coverage (R0). At a share of 0.38 it still shows a gain (ratio 1.06), where GPT-2 shows a cost.
- So a toy crossover would sit *below* GPT-2's, and that is uninformative: we already know GPT-2 has no gain at
  0.38–0.47.
- No toy sweep was run. A probe that cannot detect the effect is not worth its output (the lesson of the D2
  separability check).

**Verdict.**
- Untested on GPT-2 between 0.47 and 1.0.
- The prediction stands. It is the most important open scope question for the PS: real organisations rarely have one
  domain living only on the weakest devices.

**Consequence.**
- GPU probe drafted in `prereg_drafts/G1_weak_share.md`: X with a fraction f of the legal/code blocks moved to strong
  clients, X's test sets kept.
- Until then, the deck should state the scope: "COVER helps when some domain's data lives mostly on weak devices. When
  strong devices hold most of every domain, it costs ≈ +0.01–0.02 nats."
