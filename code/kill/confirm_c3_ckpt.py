"""C3 (pre-registered in WORKLOG, 2026-10-24): coverage for memory-bound devices via activation checkpointing, at equal
expected FLOPs. A checkpointed full-depth step costs ≈ 18.1k MAC/sample (12.5k + one extra 5.6k forward) vs 6.2k for a
top-only step, so a weak device runs floor(0.343 s + u) full-depth steps, u ~ U(0,1) fixed per (round, client):
E[steps] x 18.1k = s x 6.2k. Seeds 50-59, tuning 100-102, worlds S2 REV S1 O L, core adapter."""
import sys
import os
sys.path.insert(0, os.path.dirname(__file__))
sys.path.insert(0, os.path.join(os.path.dirname(__file__), ".."))
import numpy as np
import harness as h
import smallnet as sm
import k12_arms  # noqa: F401  (registers FedNova+deep)

RATIO = 6.2 / 18.1


def deep_ckpt(t, k, steps):
    if sm.LOWEST[k] == 0:
        return steps, None
    u = np.random.default_rng(100003 * t + k).random()
    return int(np.floor(RATIO * steps + u)), 0


h.ARMS["deep-ckpt"] = (h.MOM_GRID + h.ADAM_GRID, lambda: dict(method="FedNova-pi", pi="unif", alloc=deep_ckpt))

if __name__ == "__main__":
    h.main(["FedNova+deep", "deep-ckpt"], ["S2", "REV", "S1", "O", "L"], ref="FedNova", seed0=50,
           out="results/confirm_c3_ckpt.json", tag="C3 checkpointing at equal expected FLOPs")
