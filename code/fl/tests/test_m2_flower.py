"""PROTECTED FILE. Issue M2: the Flower layer (code/fl/cover_fl/flower_apps.py + run.py) == the in-process core.

Run:  cd code/fl && python -m pytest tests/test_m2_flower.py -q      (starts a local Ray simulation; ~1-3 min per run)
"""
import inspect
import json
import os
import subprocess
import sys

import numpy as np
import pytest

from cover_fl import core, events as EV
from conftest import TINY, FL_DIR

from cover_fl import flower_apps   # a missing module must FAIL, never skip

CE_TOL = 2e-4      # Flower clients run in other processes; the arithmetic is the same, the thread pool may differ


def cfg_of(world, arm, seed, T, ee=1, **kw):
    return core.RunConfig(world=world, arm=arm, seed=seed, T=T, eval_every=ee, **TINY, **kw)


def assert_same_run(ev_f, ev_i, T):
    EV.validate_stream(ev_f, T)
    assert ev_f[0]["config"]["engine"] == "flower"
    assert ev_i[0]["config"]["engine"] == "inprocess"
    for a, b in zip(ev_f[0]["base_eval"]["ce"], ev_i[0]["base_eval"]["ce"]):
        assert abs(a - b) < CE_TOL
    for rf, ri in zip(ev_f[1:-1], ev_i[1:-1]):
        sf = [(c["status"], c["steps"], c["lowest"]) for c in rf["clients"]]
        si = [(c["status"], c["steps"], c["lowest"]) for c in ri["clients"]]
        assert sf == si, f"round {rf['round']}: {sf} != {si}"
        assert rf["reporters_per_block"] == ri["reporters_per_block"]
        assert (rf["eval"] is None) == (ri["eval"] is None)
        if rf["eval"] is not None:
            np.testing.assert_allclose(rf["eval"]["ce"], ri["eval"]["ce"], atol=CE_TOL, rtol=0)
    assert ev_f[-1]["ok"] and ev_i[-1]["ok"]
    np.testing.assert_allclose(ev_f[-1]["summary"]["pc"], ev_i[-1]["summary"]["pc"], atol=CE_TOL, rtol=0)
    assert ev_f[-1]["summary"]["steps"] == ev_i[-1]["summary"]["steps"]


def test_api_surface():
    from flwr.clientapp import ClientApp
    from flwr.serverapp import ServerApp
    assert isinstance(flower_apps.client_app, ClientApp)
    assert isinstance(flower_apps.make_server_app(cfg_of("X", "COVER-clip", 100, 1), []), ServerApp)
    sig = inspect.signature(flower_apps.run_flower)
    assert list(sig.parameters)[:3] == ["cfg", "num_cpus_per_client", "max_parallel"]
    assert sig.parameters["num_cpus_per_client"].default == 2 and sig.parameters["max_parallel"].default == 1


def test_flower_layer_is_thin():
    """All federated logic lives in core.py; flower_apps.py only moves messages."""
    src = inspect.getsource(flower_apps)
    for banned in ("server_round", "clip_reports", ".local(", "set_sketch", "linalg.svd", "make_world", "alloc(",
                   "default_rng", "N_FRAC", "TAU"):
        assert banned not in src, f"flower_apps.py must not contain {banned!r}: call core.py instead"
    for needed in ("core.ServerLogic", "core.client_fit", "core.client_sketch", "core.prepare", "core.make_fed"):
        assert needed in src, f"flower_apps.py must use {needed}"


@pytest.mark.parametrize("world,arm,seed,T", [("X", "COVER-clip", 100, 3), ("Q", "FedAvg-n", 101, 2)])
def test_flower_equals_inprocess(world, arm, seed, T):
    cfg = cfg_of(world, arm, seed, T)
    ev_f = flower_apps.run_flower(cfg)
    ev_i = core.simulate_inprocess(cfg)
    assert_same_run(ev_f, ev_i, T)


def test_flower_equals_inprocess_demo_profile():
    """The Compose demo profile (TAU 8/4/2/1/1, 32-token sequences): Flower == in-process there too."""
    T = 2
    cfg = core.RunConfig(world="X", arm="COVER-clip", seed=100, T=T, eval_every=1, **{**TINY, "profile": "demo"})
    ev_f = flower_apps.run_flower(cfg)
    ev_i = core.simulate_inprocess(cfg)
    assert [c["tau"] for c in ev_i[0]["clients"]] == [8, 4, 2, 1, 1]
    assert_same_run(ev_f, ev_i, T)


@pytest.mark.parametrize("engine", ["inprocess", "flower"])
def test_cli_writes_valid_jsonl(tmp_path, engine):
    out = tmp_path / f"run_{engine}.jsonl"
    cmd = [sys.executable, "-m", "cover_fl.run", "--engine", engine, "--world", "X", "--arm", "FedNova-clip",
           "--seed", "100", "--T", "2", "--eval-every", "1", "--profile", "tiny", "--device", "cpu",
           "--out", str(out)]
    r = subprocess.run(cmd, cwd=FL_DIR, capture_output=True, text=True, timeout=1200)
    assert r.returncode == 0, r.stdout[-3000:] + r.stderr[-3000:]
    evs = [json.loads(line) for line in out.read_text().splitlines() if line.strip()]
    EV.validate_stream(evs, 2)
    assert evs[0]["config"]["engine"] == engine
    assert evs[0]["config"]["arm"] == "FedNova-clip" and evs[0]["config"]["hp"] == [0.3, 0.5]
