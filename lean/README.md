# lean: machine-checked proofs

The mathematics behind COVER, formalised in **Lean 4.36.0 with Mathlib v4.36.0**. A result is called proved in this
repository only if it builds here using the three standard axioms (`propext`, `Classical.choice`, `Quot.sound`), with no
`sorry`, `admit`, extra `axiom` or `native_decide`.

| File | What it is |
|---|---|
| `Audit/` | 32 modules, about 7,900 lines |
| `Audit.lean` | Root import |
| `Audit/Axioms.lean` | `#print axioms` for every main theorem (430+) |
| [`STATUS.md`](STATUS.md) | Which document claim each theorem proves, and every extra hypothesis the Lean statement adds |
| `axioms_*.log` | Saved outputs of the axiom audit |

```bash
cd lean
```

```bash
lake exe cache get
```

```bash
lake build Audit
```

```bash
lake env lean Audit/Axioms.lean
```

**Scope.** What is checked is the algebraic and deterministic core. Probabilistic steps that Mathlib cannot reasonably
express (laws of total variance, Gaussian minimax, stationary SGD chains, Monte Carlo statements) are checked by hand and
numerically, and are labelled **[derived, Lean pending]**. The newest modules were built one by one and have not yet been
part of a full `lake build Audit`; `STATUS.md` says which.
