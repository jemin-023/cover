"""PROTECTED FILE. Issue M1: framework-free core (code/fl/cover_fl/core.py) == the frozen reference.

Run:  cd code/fl && python -m pytest tests/test_m1_core.py -q
"""
import inspect
import json

import numpy as np
import pytest

from cover_fl import core, events as EV
from cover_fl.profiles import FL
from conftest import TINY, reference, ref_schedule, ref_plan

ATOL = 1e-6           # same process, same ops, same order -> the comparison is effectively bitwise


def cfg_of(world="X", arm="COVER-clip", seed=100, T=4, eval_every=1, hp=None, **kw):
    if hp is None:
        hp = core.resolve_hp(world, arm)
    return core.RunConfig(world=world, arm=arm, seed=seed, T=T, eval_every=eval_every, eta_s=hp[0], beta=hp[1],
                          **TINY, **kw)


# ------------------------------------------------------------------ config
def test_resolve_hp():
    assert core.resolve_hp("X", "COVER-clip") == (1.0, 0.5)
    assert core.resolve_hp("X", "FedNova-clip") == (0.3, 0.5)
    assert core.resolve_hp("H", "COVER-clip") == (1.0, 0.5)
    assert core.resolve_hp("S1", "FedNova-clip") == (1.0, 0.5)
    for w in ("X", "H", "S1", "Q", "L"):
        assert core.resolve_hp(w, "FedAvg-n") == (1.0, 0.0)
    with pytest.raises(KeyError):
        core.resolve_hp("Q", "COVER-clip")


def test_runconfig_flat_roundtrip():
    c = core.RunConfig(world="H", arm="FedNova-clip", seed=7, T=3, fail=((1, 4), (2, 0)), profile="tiny")
    d = c.to_flat()
    assert all(isinstance(v, (int, float, str, bool)) for v in d.values()), d
    assert d["fail"] == "1:4,2:0" and d["eta_s"] == 1.0 and d["beta"] == 0.5
    json.dumps(d)
    back = core.RunConfig.from_flat(d)
    assert back.fail == ((1, 4), (2, 0)) and back.hp() == (1.0, 0.5)
    assert back == core.RunConfig(world="H", arm="FedNova-clip", seed=7, T=3, fail=((1, 4), (2, 0)), profile="tiny",
                                  eta_s=1.0, beta=0.5)
    assert core.RunConfig.from_flat(core.RunConfig().to_flat()).fail == ()


def test_core_has_no_flower_and_no_copied_constants():
    src = inspect.getsource(core)
    assert "flwr" not in src and "flower" not in src.lower().replace("flower_apps", ""), "no Flower code in core.py"
    for name in ("TAU", "BATCH", "N_TEST", "N_TRAIN", "N_FRAC", "AVAIL", "MIDDROP", "LOWEST", "PI"):
        assert f"\n{name} =" not in src and f"\n{name}=" not in src, f"core.py must not copy fedlora.{name}"


def test_pack_unpack_roundtrip():
    import torch
    blocks = {l: [torch.randn(4, 2), torch.randn(3, 2), torch.randn(5, 2)] for l in (10, 11)}
    arrs = core.pack_blocks(blocks)
    assert len(arrs) == 6 and all(isinstance(a, np.ndarray) and a.dtype == np.float32 for a in arrs)
    back = core.unpack_blocks(arrs, [10, 11], "cpu")
    for l in (10, 11):
        for a, b in zip(blocks[l], back[l]):
            assert torch.equal(a, b)
    lst = [[torch.ones(2, 2)] * 3 for _ in range(FL.L)]
    assert len(core.pack_blocks(lst)) == 3 * FL.L


# ------------------------------------------------------------------ schedule and plan (cheap, no training)
@pytest.mark.parametrize("world,seed,T", [("X", 100, 40), ("L", 101, 40), ("Q", 102, 12)])
def test_schedule_matches_reference(world, seed, T):
    arm = "FedAvg-n"
    cfg = cfg_of(world, arm, seed, T)
    core.prepare(cfg)
    srv = core.ServerLogic(cfg, core.make_fed(cfg))
    present, drop, frac, U = ref_schedule(world, seed, T)
    np.testing.assert_array_equal(srv.present, present)
    np.testing.assert_array_equal(srv.drop, drop)
    np.testing.assert_array_equal(srv.frac, frac)
    np.testing.assert_array_equal(srv.U, U)
    if world == "L":
        assert not srv.present[int(0.375 * T):, 4].any(), "client 4 departs for good in world L"


@pytest.mark.parametrize("arm", core.BASELINE_ARMS)
def test_plan_matches_reference(arm):
    T = 40
    cfg = cfg_of("X", arm, 100, T)
    core.prepare(cfg)
    srv = core.ServerLogic(cfg, core.make_fed(cfg))
    want = ref_plan(arm, "X", 100, T)
    for t in range(T):
        got = srv.plan_round(t)
        assert sorted(got) == sorted(want[t]), f"round {t}: clients {sorted(got)} != {sorted(want[t])}"
        for k, p in got.items():
            steps, low, crashed = want[t][k]
            assert (p["steps"], p["lowest"], p["crashed"]) == (steps, low, crashed), (t, k)
            assert p["seed"] == 100 and p["t"] == t and p["k"] == k
            assert abs(p["lr"] - 0.2 / (1 + t / 20.0)) < 1e-12
            assert len(p["theta"]) == 3 * FL.L and len(p["A"]) == 3 * FL.L


def test_plan_reads_profile_constants():
    """Switching to the full profile must change the allocation (constants are read at call time, not copied)."""
    cfg = cfg_of("X", "FedNova-clip", 100, 3)
    cfg_full = core.RunConfig(**{**cfg.__dict__, "profile": "full"})
    core.prepare(cfg_full)
    srv = core.ServerLogic(cfg_full, core.make_fed(cfg_full))
    p = srv.plan_round(0)
    assert p[0]["steps"] == 40, "full profile: client 0 runs TAU[0] = 40 steps"
    core.prepare(cfg)
    srv = core.ServerLogic(cfg, core.make_fed(cfg))
    assert srv.plan_round(0)[0]["steps"] == 4, "tiny profile: client 0 runs 4 steps"


# ------------------------------------------------------------------ sketch and full runs vs the reference
def test_sketch_matches_reference():
    cfg = cfg_of("X", "COVER-clip", 100, 4)
    train, _ = core.prepare(cfg)
    fed = core.make_fed(cfg)
    srv = core.ServerLogic(cfg, fed)
    ins = srv.sketch_instructions()
    assert sorted(ins) == list(range(FL.K))
    rng = np.random.default_rng([100, 2])
    for k in range(FL.K):
        np.testing.assert_array_equal(ins[k]["idx"], rng.choice(len(train[k]), FL.N_SKETCH, replace=False))
        assert ins[k]["lowest"] == 0
    srv.finish_sketch({k: core.client_sketch(fed, train[k], i["idx"], i["lowest"]) for k, i in ins.items()})
    _, A_ref = reference("X", "COVER-clip", 100, 4, 1, (1.0, 0.5))
    A = srv.A_arrays()
    flat_ref = [a for l in range(FL.L) for a in A_ref[l]]
    assert len(A) == len(flat_ref)
    for a, b in zip(A, flat_ref):
        np.testing.assert_allclose(a, b, atol=ATOL, rtol=0)


CASES = [("X", "FedAvg-n", 100), ("X", "FedNova-clip", 100), ("X", "COVER-clip", 100), ("H", "COVER-clip", 101),
         ("L", "COVER-clip", 102), ("Q", "FedAvg-n", 101)]


def _hp(world, arm):
    return (1.0, 0.5) if (world, arm) == ("L", "COVER-clip") else core.resolve_hp(world, arm)


@pytest.mark.parametrize("world,arm,seed", CASES)
def test_inprocess_equals_reference(world, arm, seed):
    T, ee = 4, 1
    hp = _hp(world, arm)
    row, _ = reference(world, arm, seed, T, ee, hp)
    cfg = cfg_of(world, arm, seed, T, ee, hp=hp)
    evs, srv = core.simulate_inprocess(cfg, return_server=True)
    end = evs[-1]
    assert end["type"] == "run_end" and end["ok"], end
    s = end["summary"]
    np.testing.assert_allclose(s["pc"], row["pc"], atol=ATOL, rtol=0)
    assert s["steps"] == row["steps"], (s["steps"], row["steps"])
    np.testing.assert_allclose(s["base_pc"], row["base_pc"], atol=ATOL, rtol=0)
    assert [h[0] for h in s["hist"]] == [h[0] for h in row["hist"]]
    for (_, a), (_, b) in zip(s["hist"], row["hist"]):
        np.testing.assert_allclose(a, b, atol=ATOL, rtol=0)
    th = core.theta_numpy(srv)
    for l in range(FL.L):
        for j in range(3):
            np.testing.assert_allclose(th[l][j], row["_theta"][l][j], atol=ATOL, rtol=0)


def test_inprocess_equals_reference_demo_profile():
    """The Compose demo profile (TAU 8/4/2/1/1, 32-token sequences, 2-sequence minibatches) is the same reference
    problem at another size: core == fedlora_dc.run_ref there too."""
    world, arm, seed, T, ee = "X", "COVER-clip", 100, 2, 1
    hp = _hp(world, arm)
    row, _ = reference(world, arm, seed, T, ee, hp, "demo")
    cfg = core.RunConfig(world=world, arm=arm, seed=seed, T=T, eval_every=ee, eta_s=hp[0], beta=hp[1],
                         **{**TINY, "profile": "demo"})
    evs, srv = core.simulate_inprocess(cfg, return_server=True)
    assert evs[-1]["type"] == "run_end" and evs[-1]["ok"], evs[-1]
    assert [c["tau"] for c in evs[0]["clients"]] == [8, 4, 2, 1, 1]
    s = evs[-1]["summary"]
    np.testing.assert_allclose(s["pc"], row["pc"], atol=ATOL, rtol=0)
    assert s["steps"] == row["steps"], (s["steps"], row["steps"])
    th = core.theta_numpy(srv)
    for l in range(FL.L):
        for j in range(3):
            np.testing.assert_allclose(th[l][j], row["_theta"][l][j], atol=ATOL, rtol=0)


@pytest.mark.parametrize("world,arm,seed", CASES[:3])
def test_events_valid_and_consistent(world, arm, seed):
    T = 4
    cfg = cfg_of(world, arm, seed, T, 1)
    evs = core.simulate_inprocess(cfg)
    EV.validate_stream(evs, T)
    start = evs[0]
    assert start["config"]["engine"] == "inprocess" and start["config"]["arm"] == arm
    assert start["config"]["hp"] == list(core.resolve_hp(world, arm))
    assert [c["tau"] for c in start["clients"]] == [4, 2, 2, 2, 2]
    present, drop, _, _ = ref_schedule(world, seed, T)
    plan = ref_plan(arm, world, seed, T)
    for t, ev in enumerate(evs[1:-1]):
        assert ev["eval"] is not None, "eval_every = 1: every round is evaluated"
        for c in ev["clients"]:
            k = c["cid"]
            if not present[t, k]:
                assert c["status"] == "absent", (t, k, c)
            elif k in plan[t]:
                steps, low, crashed = plan[t][k]
                assert c["status"] == ("crashed" if crashed else "ok"), (t, k, c)
                assert c["steps"] == steps and c["lowest"] == low
            else:
                assert c["status"] == "skipped", (t, k, c)
        rpb = [sum(1 for k, v in plan[t].items() if v[1] <= l) for l in range(FL.L)]
        assert ev["reporters_per_block"] == rpb
    json.dumps(evs)   # the stream must be plain JSON


def test_converges_tiny():
    """Minimum-viable claim at CI size: the shared model improves on every client's held-out data on average."""
    T = 8   # lr0 0.05: at tiny size (2 x 32-token minibatches) the campaign's lr0 0.2 is too noisy and diverges
    cfg = core.RunConfig(world="X", arm="COVER-clip", seed=100, T=T, eval_every=2, lr0=0.05, decay=20.0,
                         profile="tiny", device="cpu")
    evs = core.simulate_inprocess(cfg)
    base = float(np.mean(evs[0]["base_eval"]["ce"]))
    assert evs[-1]["ok"]
    assert evs[-1]["summary"]["xent"] < base - 0.15, (evs[-1]["summary"]["xent"], base)   # measured: 3.995 -> 3.711
