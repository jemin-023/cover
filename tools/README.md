# tools

| Script | What it does |
|---|---|
| `memguard.sh` | Runs a command and its children in a memory-capped systemd scope (default 5 GB, no swap): `tools/memguard.sh [-m 5G] <command>`. Linux with systemd |
| `verify_math.sh` | Re-runs the numerical checks of the theory and, if set up, the Lean build. `--no-lean` skips Lean |
