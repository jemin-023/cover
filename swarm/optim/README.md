# swarm/optim/ — an optimizer fitted to COVER (2026-11-21)

**Result:** the recommended optimizer is EB-DFC with Prop-W weights and a heavy-ball server, deployed through
polynomial iterate averaging (PP2): θ̄_t ∝ Σ η_s (s+1)² θ_s.
- On fresh seeds it beats the bayes incumbent by 4 / 6 / 12 % (X / H / S1).
- Against tuned COVER it reaches 0.35 / 0.68 / 0.49×.
- It is within 1.5–1.7× of a proven sample floor (O4).
- M0 simulator only; GPT-2 is not yet run.

Start with `REPORT.md`.

| Path | What it is |
|---|---|
| `REPORT.md` | Verdict, algorithm spec, theorem table, predicted gains, preregistered tests, evidence, self-check log, prior art |
| `theory.md` | Full statements and line-by-line proofs, O1–O9 (plus O5b, O5c) |
| `handcalc.md`, `selfcheck.md` | Hand calculations made before compute; special-case checks and corrections |
| `priorart.md` | Prior-art table (from memory; [unverified] entries need a primary-source check) |
| `prereg_7100.md` | Decision rule for the fresh-seed confirmation, written before the run |
| `osim.py` | Simulator: bsim/qsim plus averaging deployment modes, oracle-Bayes floor, oracle-DFC and un-filter arms |
| `exp.py`, `runjobs.sh`, `tab.py` | Tune one arm per job on the 60-point (η_s, β) grid; run a job list in parallel; tabulate |
| `selftest.py` | Checks that osim reproduces bsim to 1e-12 |
| `verify.py`, `verify_o3b.py`, `verify_o5b.py`, `floor.py` | Numerical checks of the PROVEN claims |
| `jobs/` | Job lists: base, r2 (robustness), r3 (averaging modes), 7100 (fresh seeds) |
| `out/` | All outputs (`fresh7100.out` = the confirmation run) |

Reproduce a round, under the memory guard:

```
cd swarm/optim
WSEED=7100 ../../tools/memguard.sh -m 4G ./runjobs.sh jobs/jobs_7100.txt out/fresh7100.out 10
python3 tab.py out/fresh7100.out
```

`runjobs.sh` uses `swarm/venv/bin/python`, which is local and not committed; any Python 3 with numpy works.
