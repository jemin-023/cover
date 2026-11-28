"""PROTECTED FILE (tests are owned by the research lead; CI fails if a PR changes anything under code/fl/tests/).

Shared fixtures. The reference is the frozen GPT-2 harness: fedlora_dc.run_ref (= fedlora.run for the baseline arms),
run here on CPU at the tiny profile, in this process, with its own model instance.
"""
import functools
import os
import sys

import numpy as np
import pytest
import torch

FL_DIR = os.path.abspath(os.path.join(os.path.dirname(__file__), ".."))
if FL_DIR not in sys.path:
    sys.path.insert(0, FL_DIR)

torch.set_num_threads(int(os.environ.get("COVER_FL_THREADS", "2")))   # same thread count for reference and core

from cover_fl import profiles          # noqa: E402
from cover_fl.profiles import FL, FDC  # noqa: E402

TINY = dict(profile="tiny", device="cpu", lr0=0.2, decay=20.0)


@functools.lru_cache(maxsize=1)
def ref_fed():
    profiles.apply_profile("tiny")
    return FL.Fed(dev="cpu", amp=False, compile_model=False)


@functools.lru_cache(maxsize=None)
def reference(world, arm, seed, T, eval_every, hp, profile="tiny"):
    """fedlora_dc.run_ref on `profile` (default tiny) -> (plain row incl. "_theta", A matrices as numpy [[3] x L])."""
    fed = ref_fed()                       # first call applies "tiny"; so apply `profile` only after it
    profiles.apply_profile(profile)
    pools = profiles.load_pools(profile)
    rows = FDC.run_ref(fed, pools, world, arm, seed, hp, T, TINY["lr0"], TINY["decay"], eval_every=eval_every,
                       keep_theta=True)
    A = [[a.detach().float().cpu().numpy().copy() for a in fed.A[l]] for l in range(FL.L)]
    return rows[0], A


def ref_schedule(world, seed, T):
    """present, drop, frac, U exactly as fedlora_dc.run_ref draws them."""
    _, depart = FDC.setup_world(world)
    K = FL.K
    srng = np.random.default_rng(seed)
    present = srng.random((T, K)) < FL.AVAIL
    drop, frac = srng.random((T, K)) < FL.MIDDROP, srng.random((T, K))
    present = FDC.apply_depart(present, depart, T)
    U = np.random.default_rng([seed, 3]).random((T, K))
    return present, drop, frac, U


def ref_plan(arm_name, world, seed, T):
    """{t: {k: (steps, lowest, crashed)}} by fedlora_dc.run_ref's client loop."""
    from cover_fl.profiles import DC
    arm = DC.Arm(arm_name)
    present, drop, frac, U = ref_schedule(world, seed, T)
    out = {}
    for t in range(T):
        out[t] = {}
        for k in range(FL.K):
            if not present[t, k]:
                continue
            steps, low = FL.alloc(arm.alloc_arm, k, t, U)
            if steps == 0:
                continue
            if drop[t, k]:
                steps = int(frac[t, k] * steps)
                if steps == 0 or arm.naive:
                    continue
            out[t][k] = (steps, low, bool(drop[t, k]))
    return out


@pytest.fixture(autouse=True)
def _tiny_profile():
    profiles.apply_profile("tiny")
    yield
