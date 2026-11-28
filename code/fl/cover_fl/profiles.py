"""PROTECTED FILE (owned by the research lead; CI fails if a PR changes it). See code/fl/SPEC.md section 3.

Run-size profiles. A profile overrides module constants of the frozen reference (code/lm/fedlora.py) and of the two
modules that copy them at import (code/lm/dc_arms.py, code/lm/fedlora_dc.py), so the reference and the Flower code
run the SAME small problem. Every process that touches the model or the data (server, every Flower client, the
in-process simulator, the reference runner in the tests) must call apply_profile(name) before anything else.

  full  the real GPT-2 setup of the LM campaigns (no overrides). Use on a GPU.
  tiny  CI / laptop-CPU size: same 5 clients, 12 layers, worlds and RNG streams, but fewer local steps, 2-sequence
        minibatches, 32-token sequences and 4 test sequences per client. A few rounds take ~1-3 min on 2 CPU cores.
  demo  stage size for the Docker Compose demo: between tiny and full. Same 5 clients, 12 layers, worlds and RNG
        streams; local steps 8/4/2/1/1 (the full profile's 40/20/10/4/2 divided by 5; the two weak clients are floored
        at 1 step instead of 0.8 and 0.4), 32-token sequences, 2-sequence minibatches,
        8 test sequences per client. The lowest-layer split (0/0/0/10/10) is the real one, so the compute
        heterogeneity (steps x depth x CPU cap) stays visible.
"""
import os
import sys

import numpy as np

HERE = os.path.dirname(os.path.abspath(__file__))
LM = os.path.abspath(os.path.join(HERE, "..", "..", "lm"))
if LM not in sys.path:
    sys.path.insert(0, LM)

import fedlora as FL          # noqa: E402
import dc_arms as DC          # noqa: E402
import fedlora_dc as FDC      # noqa: E402

PROFILES = {
    "full": {},
    "tiny": dict(TAU=[4, 2, 2, 2, 2], BATCH=2, N_TEST=4, N_SKETCH=2, EVAL_BS=4, SEQ_CUT=32),
    "demo": dict(TAU=[8, 4, 2, 1, 1], BATCH=2, N_TEST=8, N_SKETCH=2, EVAL_BS=4, SEQ_CUT=32),
}

_ORIG = dict(TAU=FL.TAU.copy(), BATCH=FL.BATCH, N_TEST=FL.N_TEST, N_SKETCH=FL.N_SKETCH, EVAL_BS=FL.EVAL_BS)
_active = {"name": None}


def apply_profile(name):
    """Set the reference constants for profile `name` (idempotent; switching profiles restores the originals first).
    Does NOT touch N_TRAIN / N_FRAC: those belong to the world (fedlora_dc.setup_world)."""
    if name not in PROFILES:
        raise ValueError(f"unknown profile {name!r}; known: {sorted(PROFILES)}")
    p = PROFILES[name]
    FL.TAU = np.array(p.get("TAU", _ORIG["TAU"]), dtype=_ORIG["TAU"].dtype)
    FL.BATCH = DC.BATCH = FDC.BATCH = int(p.get("BATCH", _ORIG["BATCH"]))
    FL.N_TEST = int(p.get("N_TEST", _ORIG["N_TEST"]))
    FL.N_SKETCH = int(p.get("N_SKETCH", _ORIG["N_SKETCH"]))
    FL.EVAL_BS = int(p.get("EVAL_BS", _ORIG["EVAL_BS"]))
    _active["name"] = name


def active_profile():
    return _active["name"]


def load_pools(name):
    """fedlora.load_pools(), with sequences cut to the profile's SEQ_CUT tokens (tiny) or untouched (full)."""
    cut = PROFILES[name].get("SEQ_CUT")
    pools = FL.load_pools()
    if cut is None:
        return pools
    return {d: (tr[:, :cut].copy(), te[:, :cut].copy()) for d, (tr, te) in pools.items()}
