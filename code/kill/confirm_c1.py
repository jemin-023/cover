"""Confirmatory run (pre-registered in WORKLOG, 2026-10-22): coverage at equal FLOPs and cross-block borrowing vs the
strongest baselines, fresh evaluation seeds 10-19 (seeds 0-9 were used by the kill tests)."""
import sys
import os
sys.path.insert(0, os.path.dirname(__file__))
sys.path.insert(0, os.path.join(os.path.dirname(__file__), ".."))
import harness as h
import k12_arms
import k10_offset

h.ARMS["MIFA+deep"] = (h.MOM_GRID + h.ADAM_GRID, lambda: dict(method="MIFA-pi", pi="unif", alloc=k12_arms.deep))
if __name__ == "__main__":
    h.main(["FedNova+deep", "MIFA", "MIFA+deep", "OFS+CK a.2", "A5", "CHORUS"], ["S2", "REV", "S1", "O", "L"],
           ref="FedNova", seed0=10, out="results/confirm_c1.json", tag="C1 confirmatory")
