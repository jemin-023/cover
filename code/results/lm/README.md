# code/results/lm: GPT-2 and TinyLlama campaigns

Each confirmatory campaign has a preregistration (`prereg_<tag>.md`: arms, seeds, rules, written before the runs), its
rows (`<tag>*/` or `<tag>_*.jsonl`, one JSON object per run) and an analysis (`<tag>_analysis.txt`).

| Tag | Question | Outcome |
|---|---|---|
| `lm1`, `lm2` | Does coverage help on a real model, and does clipping stabilise it? | Yes on cross-domain data; clipping needed |
| `lm3`–`lm7` | Longer training, more worlds, departures | Gain holds on typical seeds; some seeds unstable |
| `lm8`, `lm9` | Server trust region | Robust version adopted |
| `lm10` | Does a data-rich client dominate? | No: all primary rules passed |
| `lm11`–`lm13` | Stronger baselines, tuned FedAvg, drop-weak-devices, 20 clients | COVER ahead on 20/20 seeds |
| `scale2`, `scale3` | TinyLlama 1.1B | `scale2` underpowered; `scale3` passed all primary rules |
| `d8`, `d10` | Similar-data gate and secure aggregation | Passed, with one privacy rule failed (see [`docs/RESULTS.md`](../../../docs/RESULTS.md)) |

Other files are development runs, pilots and diagnostics. In the rows, `xent` is the loss at the last round, `base_pc`
the per-client loss of the un-adapted model, `pc` the final per-client loss and `hist` the evaluations during training.
