# HANDOFF — start here (written 2026-11-23, end of session; overwrite at the end of each session)

The binding rules are in `agent.md`: every derivation is Lean-verified before it is called proved; memguard; WORKLOG;
fresh seeds; COVER framing. The results log is `WORKLOG.md` (newest first) and the long-range work list is
`NEXT_STEPS.md`. Deadline: venue / hackathon 2026-12-15.

## 0. RUNNING OVERNIGHT (started 2026-11-23 02:17 IST): LM3 on d1, the first official large-scale GPT-2 run
- **What:** preregistered `code/results/lm/prereg_lm3.md` (commit 863f4ea, pushed before the run): COVER-clip vs
  FedNova-clip, GPT-2 small, world X, seeds 80–99, LM2 tuned hp (`--tune_tag lm2t`), bf16 on d1's A400.
  - Expected ~3 runs/h, so ~19–20 seed pairs in the 12.5 h cap.
- **Launcher:** `code/lm/run_lm3.sh` in tmux session `lm3` on d1. It runs seed by seed, is resumable, retries with
  FEDLORA_COMPILE=0 on failure, and stops at the cap.
- **Outputs (local on d1):** `~/iitb/code/results/lm/lm3_wd0.jsonl` (one JSON line per run) and the log
  `~/iitb/code/results/lm/lm3_d1.log`.
- **Next session:**
  1. `ssh d1 'tmux ls; tail ~/iitb/code/results/lm/lm3_d1.log'`.
  2. Copy back with `ssh d1 'cd ~/iitb && tar czf - code/results/lm/lm3_*' | tar xzf -`.
  3. Write the analysis script that applies L1–L3 exactly, then commit and push.
- **Standing queue (runs until interrupted):** tmux `lmq` runs `code/lm/run_queue.sh`.
  - It waits for the LM3 launcher, then works through `~/iitb/lm_queue.txt`: LM3 X → LM5 X reach sketch → LM4 H →
    LM4 S1, seeds 80–99 each, 80 lines (~2.5–3 days at ~20 min/run).
  - Preregistrations are `prereg_lm3.md` and `prereg_lm4_lm5.md`, both committed before running.
  - Markers in `~/iitb/lm_queue_done/` (`.ok` / `.failed`); log `code/results/lm/queue_d1.log`.
  - **To add jobs, append lines** `<tag> <world> <seed> <tune_tag> [extra args]` (preregister first if
    confirmatory). When the queue is empty, the launcher re-checks every 5 min.
  - **The GPU is shared:** pause it (`tmux kill-session -t lmq` after the current job, or let it finish) before
    using d1's A400 for engine development, then restart it with `tmux new -d -s lmq "bash code/lm/run_queue.sh"`.
- Healthy at the 4-minute check: GPU 100 %, 2.45 GB, no errors. If it died, the log shows why; rerunning the
  launcher resumes from the finished runs.

## 1. Where the science stands
Everything is presented as improvements to **COVER** (the Round-1 method).

| Track | Status | Where |
|---|---|---|
| COVER+DC (drift-free control, EB shrinkage) | Strong in M0. On the small net the old slow memory goes stale. | `02_math/08` |
| Drift-aware (Kalman) memory, 09 | Fixed q = 0.4 s² is **safe everywhere** (never worse than COVER in 24 M0 worlds; small net ≤ COVER), but has a small gain. The online κ̂ (`-ka`) and MMAE (`-m`) failed. | `02_math/09`, Lean `DriftMemory.lean` (30), `MultiModel.lean` (8) |
| **COVER+DQ (data quantity), 10** | **Preregistered, 2186b8c, MIXED.** See below. | `02_math/10`, Lean `DataQuantity.lean` (27) |

**COVER+DQ preregistration results (small net seeds 140–159, M0 block 7400; `code/results/dq/conf140/rules.txt`,
`swarm/dq/out/conf7400_rules.txt`):**
- **R1 PASS:** the quantity-skew gain is confirmed. COVER+DC+DQ vs COVER+DC: Q −.050 (15/20, p 1e-4) and Q0 −.133
  (20/20). COVER+DQ vs COVER+PP2: Q −.072, Q0 −.095.
- **R2 FAIL:** S2 +.084 and O +.265. Each world has 2 PP2 blow-up seeds at the tuned point (1.0, 0.5) plus a
  systematic cost (median +.02). REV −.051, S1 −.010, L, QS fine.
- **R3 FAIL by .002:** O +.0118.
- **M0 run INVALID:** sanity check S0 failed (infinite data: DQZ+PP2 differs from non-DQ by 2.6e-4 relative). On
  record only: M1/M3 fail at X/H small step (1.07–1.12, edge-flagged), which the dev block never covered; M2 and M4
  pass.
- **Allowed claim:** DQ helps when client data sizes are very unequal. It is **not** shown to be safe in the
  unique-domain worlds (S2, O).
- **Dev-only ideas, untested:**
  - a τ̂² floor or heteroscedastic τ_k² (the unique-domain client violates the iid random-effects assumption);
  - DQ without PP2 (the blow-ups are PP2 + server step (1.0, 0.5));
  - find out why S0 broke (rounding in the weight path?) before any M0 rerun.

## 2. Infrastructure (all working)
- **d1** (`ssh d1`, Tailscale, user d1): i9-14900, 32 threads, 30 GB.
  - Repo mirror at `~/iitb`; copy with `tar czf - <paths> | ssh d1 'tar xzf - -C ~/iitb'` (there is no rsync).
  - venvs: `~/iitb/.venv` (numpy/scipy/CPU-JAX) and `~/iitb/.venv-lm` (torch 2.14.1+cu130, transformers 5.20.2,
    peft 0.21.2).
  - CPU for small-net/M0. The A400 (4 GB) is allowed for LLM dev. Run long jobs in tmux.
  - The user's PTCG `evaloop.py` runs there (CPU only); leave it alone.
- **The laptop does no compute** except Lean (Mathlib lives only there: `cd lean && ./chk.sh Audit/X.lean`;
  `lake` = `$HOME/.elan/bin/lake`).
  - `~/.venvs/jax-cuda` is for the laptop RTX 4050, only if the user asks. Its last install attempt hit a DNS error;
    the retry status is unknown, so check with `~/.venvs/jax-cuda/bin/python -c "import jax"`.
- **Small-net engines:**
  - `code/kill/dfc_smallnet.py` (numpy reference).
  - `code/kill/dfc_jax.py` (batched JAX, same CLI/JSON). It is verified equal to numpy to ≤ 1.6e-13 for all arms
    (`code/results/dfc/jax_equivalence.txt`). Use float64 for confirmatory runs. The server points (1.0, 0.9) and
    (1.0, 0.97) are chaotic.
- **Reproducibility fix:** `smallnet.core_bases` is now deterministic (the rank-7 SVD gauge). This was the cause of
  the irreproducible `conf_sn80`. Small-net numbers from before 2026-11-23 differ by ~1e-2.
- **M0:** `swarm/optim/osim.py` (arms EBDFC-K/-G/-M, BAWK), `swarm/robust/rexp.py`, `swarm/dq/dqsim.py`. d1 is
  bit-identical to the laptop for M0.
- **GitHub:** private `jemin-023/iitb-cover-fedlora`. Pushed through 2186b8c; this session's later commits may not
  be pushed yet (check `git status -sb`). Commit as jemin-023, with no Claude trailer lines (memory rule).

## 3. Seed registry
- **Small net:**
  - 0–4: dev
  - 0–99: old
  - 100–102: tuning
  - 120–139: **reserved** for the COVER+DC preregistered retest (unused)
  - 140–159: **used** (COVER+DQ preregistration)
  - 200–219: JAX checks
- **M0 blocks:**
  - 7000/7100: optim
  - 7200/7210: dev
  - 7300: used confirmation
  - 7400: **used** (COVER+DQ)
  - 7500: reserved for the swarm/robust rerun with the final memory rule
- **GPT-2:** 60–79 used (LM1/LM2), 100–101 tuning, **80–99 in use by LM3** (overnight). Next confirmatory set: 110+ (skip 100–101).

## 4. Next steps, in priority order
1. **Build the model-agnostic PyTorch LLM engine** (phase 2; decided: worth it).
   - Measured on the A400: the batched-LoRA wrapper is 1.9× per step (2.6× with a hand-written forward plus
     torch.compile).
   - Projected 2×T4: ~50–56 runs/h vs ~21 today, so 500 runs take ~9–10 h instead of ~23. This is extrapolated;
     measure on T4 first.
   - Design (from the checkpoint-1 report, WORKLOG 2026-11-23 part 2):
     - `BLoRA` wrappers around Linear/Conv1D by name pattern (GPT-2 `c_attn`/`c_proj`; Llama/Qwen
       `q,k,v,o,gate,up,down_proj`);
     - inputs batched as 8R sequences through the shared frozen weights;
     - per-run CE via `get_output_embeddings()` under checkpoint (no stored logits);
     - host-replayed RNG so the engine can be compared per step with `fedlora.py`;
     - lockstep per (round, client); one process per GPU.
   - Open answers to decide:
     - a ≤ 30-min Kaggle T4 profile first;
     - torch.compile only on the fixed-shape step, with an eager fallback;
     - Qwen/Llama LoRA targets mirroring GPT-2's (attention + MLP output projections);
     - fp16 fixed loss scale 1024 with an overflow check.
   - Then port COVER+DC (k0.4), COVER-dq, COVER+DC+DQ and PP2 from the small-net spec.
   - Equivalence: fp32 per-round vs fedlora.py at T = 3; statistical over 10 seeds for fp16/bf16.
   - New file `code/lm/fedlora_fast.py`; fedlora.py stays as the reference.
2. **GPT-2 confirmatory campaign** (after the engine).
   - Size: worlds X/H/S1 × arms (COVER-clip, COVER-dq, COVER+DC, COVER+DC+DQ; PP2 is free) × ~25–30 paired seeds,
     about 500 runs.
   - Kaggle 2×T4 (API, private kernel, dataset `jeminm/iitb-lm-code`, request the default GPU) plus d1's A400 for
     dev.
   - GitHub protocol:
     - short-lived branch per code change → merge;
     - preregistration committed, pushed and tagged before running;
     - one result file per run at `results/<exp>/<world>/<arm>/seed<N>.json`, with the commit hash;
     - aggregation by script;
     - seed registry above.
3. Optional dev work on DQ safety (τ̂² floor / heteroscedastic τ_k², no-PP2), then a new preregistration on fresh
   seeds (160–179, M0 block 7600).
4. Theory: the fixed-point bias vs memory gain bound (NEXT_STEPS A4); write-up from about Dec 8.

## 5. Agents and budget
- The token budget is tight: resuming large-context agents burns the 5-hour limit (memory `token-budget-agents`).
- Both of this session's agents (the JAX/engine worker and the data-quantity researcher) are done. Their contexts
  are ~430–460k tokens, so start fresh agents with short briefs that point to this file, rather than resuming them.
- Routing used: sonnet-high for engineering with checkpoints (the coordinator is the advisor), opus-high for
  research, haiku for sweeps/searches. Brief agents with the d1/memguard/Lean rules.
