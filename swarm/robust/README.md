# swarm/robust/ — M0 robustness confirmation of the recommended method (2026-11-22)

**Result (preregistered, fresh seed block 7300, 24 worlds):** C1 = EB-DFC with Prop-W weights (BAWB10) + PP2
deployment is never worse than tuned COVER in 23 of 24 worlds and beats top-only in all 16 X/H worlds. With
heterogeneous curvature (per-client hhet .3/.7, or a common spread inside each block hspread .5/1.0) it is 0.14–0.31×
COVER in X and 0.38–0.63× in H. The one failure is IID with a small step (S1, lr0 = .02): 1.15× COVER, 1.10×
COVER+PP2. By the preregistered rules R1 and R2 therefore FAIL, R3 and R4 PASS: not "confirmed robust".

| Path | What it is |
|---|---|
| `prereg_7300.md` | Decision rules, written before the run |
| `rexp.py` | Driver: `World3` = bsim.World2 + common curvature spread `hspread`; arm `TOP`; tunes on `osim.GRID` |
| `selftest.py` | World3(hspread = 0) ≡ World2; timing |
| `runjobs.sh`, `jobs/` | Parallel job runner; job lists `dev7200.txt` (dev screen), `conf7300.txt` (confirmation) |
| `tab.py`, `rules7300.py` | Table of tuned excesses and ratios; application of the preregistered rules |
| `out/dev7200.out` | Dev screen (block 7200): spread worlds and the invalid hhet = 1.0 worlds (local SGD diverges) |
| `out/conf7300.out`, `out/conf7300_table.txt`, `out/conf7300_rules.txt` | Confirmation run, table, verdict |

Reproduce (under the memory guard):
```
cd swarm/robust
WSEED=7300 ../../tools/memguard.sh -m 4G ./runjobs.sh jobs/conf7300.txt out/conf7300.out 6
python3 tab.py out/conf7300.out; python3 rules7300.py
```
