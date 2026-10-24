"""C2 confirmatory run (pre-registered in WORKLOG, 2026-10-24): replication of C1-H1 (equal-compute coverage) on fresh
evaluation seeds 20-39, plus step-count / compute controls. Weak clients (LOWEST > 0) get, per round:
  FedNova       top-only, s steps         (cost C, the reference)
  FedNova+deep  full depth, s//2 steps    (cost ≈ C: a full-depth LoRA step ≈ 2.01 top-only steps here)
  top-half      top-only, s//2 steps      (cost ≈ C/2: same step count as deep, no coverage)
  top-double    top-only, 2s steps        (cost 2C: twice deep's compute, no coverage)
  full-same     full depth, s steps       (cost ≈ 2C: coverage plus extra compute)
Every arm's server optimizer is tuned on seeds 100-102 (harness). Analysis: `analyze_c2.py`.
"""
import sys
import os
sys.path.insert(0, os.path.dirname(__file__))
sys.path.insert(0, os.path.join(os.path.dirname(__file__), ".."))
import harness as h
import smallnet as sm
import k12_arms  # noqa: F401  (registers FedNova+deep)


def top_half(t, k, steps):
    return (max(1, steps // 2), None) if sm.LOWEST[k] > 0 else (steps, None)


def top_double(t, k, steps):
    return (2 * steps, None) if sm.LOWEST[k] > 0 else (steps, None)


def full_same(t, k, steps):
    return (steps, 0) if sm.LOWEST[k] > 0 else (steps, None)


G = h.MOM_GRID + h.ADAM_GRID
h.ARMS.update({
    "top-half":   (G, lambda: dict(method="FedNova-pi", pi="unif", alloc=top_half)),
    "top-double": (G, lambda: dict(method="FedNova-pi", pi="unif", alloc=top_double)),
    "full-same":  (G, lambda: dict(method="FedNova-pi", pi="unif", alloc=full_same)),
})

if __name__ == "__main__":
    h.main(["FedNova+deep", "top-half", "top-double", "full-same"], ["S2", "REV", "S1", "O", "L"], ref="FedNova",
           seeds=20, seed0=20, out="results/confirm_c2.json", tag="C2 confirmatory")
