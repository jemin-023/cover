# Campaign launchers

Scripts and Kaggle kernel folders that launched the GPU campaigns. They are kept as a record of how each set of stored
rows was produced.

| Pattern | What it launches |
|---|---|
| `kaggle_*` | Kaggle 2×T4 kernels (`kernel.py` + `kernel-metadata.json`) and their push scripts |
| `laptop_*.sh`, `run_*.sh` | Local GPU runs and queues |
| `launch_lm10.sh` | Multi-kernel launch of the influence campaign |

They carry the machine paths, memory limits and Kaggle account names used at the time, so edit those before running.
Each shell script changes to the repository root itself. Preregistrations written earlier refer to these files as
`code/lm/kaggle_*`; they are now in this folder. A few kernel folders stay in `code/lm/` because frozen checksum lists
name them there.
