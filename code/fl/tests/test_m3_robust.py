"""PROTECTED FILE. Issue M3: real client failures, departures, and the comparison demo (compare.py).

Run:  cd code/fl && python -m pytest tests/test_m3_robust.py -q
"""
import json
import subprocess
import sys

import numpy as np
import pytest

from cover_fl import core, events as EV
from conftest import TINY, FL_DIR, ref_plan


def cfg_of(world, arm, seed, T, ee=1, **kw):
    return core.RunConfig(world=world, arm=arm, seed=seed, T=T, eval_every=ee, **TINY, **kw)


def planned(arm, world, seed, T):
    return ref_plan(arm, world, seed, T)


def test_injected_failure_inprocess():
    T = 4
    plan = planned("COVER-clip", "X", 100, T)
    assert 0 in plan[1], "client 0 (always available, never crashes) is planned in round 1"
    other = sorted(k for k in plan[2] if k != 0)[0]
    fail = ((1, 0), (2, other))
    evs = core.simulate_inprocess(cfg_of("X", "COVER-clip", 100, T, fail=fail))
    EV.validate_stream(evs, T)
    assert evs[-1]["ok"], "a failed client must not stop the run"
    r2, r3 = evs[2], evs[3]                      # events[1 + t] is round t + 1
    assert r2["clients"][0]["status"] == "failed" and r2["clients"][0]["steps"] == 0
    assert r2["clients"][0]["report_norm"] is None
    assert r3["clients"][other]["status"] == "failed"
    base = core.simulate_inprocess(cfg_of("X", "COVER-clip", 100, T))
    assert base[2]["reporters_per_block"][0] == r2["reporters_per_block"][0] + 1
    assert abs(base[-1]["summary"]["xent"] - evs[-1]["summary"]["xent"]) > 0, "the failure must change the run"
    for ra, rb in zip(base[1:2], evs[1:2]):      # round 1 (before any failure) is identical
        assert ra["eval"]["ce"] == rb["eval"]["ce"]


def test_round_with_every_client_failed_keeps_theta():
    T = 3
    plan = planned("COVER-clip", "X", 100, T)
    fail = tuple((1, k) for k in plan[1])
    evs = core.simulate_inprocess(cfg_of("X", "COVER-clip", 100, T, fail=fail))
    EV.validate_stream(evs, T)
    r1, r2 = evs[1], evs[2]
    assert all(c["status"] in ("failed", "absent", "skipped") for c in r2["clients"])
    assert r2["reporters_per_block"] == [0] * 12
    assert r2["theta_norm"] == r1["theta_norm"], "no reports: theta must not move (no momentum-only step)"
    assert evs[-1]["ok"]


def test_departure_world_L():
    T = 8
    evs = core.simulate_inprocess(cfg_of("L", "COVER-clip", 100, T, ee=2, eta_s=1.0, beta=0.5))
    EV.validate_stream(evs, T)
    gone = int(0.375 * T)
    for ev in evs[1 + gone:-1]:
        assert ev["clients"][4]["status"] == "absent"
    assert evs[-1]["ok"]
    assert len(evs[-1]["summary"]["pc"]) == 5, "the departed client stays in the metric"


def test_injected_failure_flower():
    from cover_fl import flower_apps
    T = 3
    plan = planned("COVER-clip", "X", 100, T)
    fail = ((1, 0),) + tuple((2, k) for k in sorted(plan[2])[1:2])
    cfg = cfg_of("X", "COVER-clip", 100, T, fail=fail)
    ev_f = flower_apps.run_flower(cfg)
    ev_i = core.simulate_inprocess(cfg)
    EV.validate_stream(ev_f, T)
    for rf, ri in zip(ev_f[1:-1], ev_i[1:-1]):
        assert [c["status"] for c in rf["clients"]] == [c["status"] for c in ri["clients"]]
    assert ev_f[2]["clients"][0]["status"] == "failed"
    np.testing.assert_allclose(ev_f[-1]["summary"]["pc"], ev_i[-1]["summary"]["pc"], atol=2e-4, rtol=0)


def test_compare_script(tmp_path):
    out = tmp_path / "cmp"
    cmd = [sys.executable, "-m", "cover_fl.compare", "--engine", "inprocess", "--profile", "tiny", "--device", "cpu",
           "--world", "X", "--arms", "FedAvg-n", "COVER-clip", "--seeds", "100", "101", "--T", "3",
           "--eval-every", "1", "--out", str(out)]
    r = subprocess.run(cmd, cwd=FL_DIR, capture_output=True, text=True, timeout=1800)
    assert r.returncode == 0, r.stdout[-3000:] + r.stderr[-3000:]
    for arm in ("FedAvg-n", "COVER-clip"):
        for seed in (100, 101):
            f = out / "runs" / f"X_{arm}_s{seed}.jsonl"
            assert f.exists(), f
            EV.validate_stream([json.loads(x) for x in f.read_text().splitlines() if x.strip()], 3)
    summ = json.loads((out / "summary.json").read_text())
    assert summ["world"] == "X" and summ["baseline"] == "FedAvg-n"
    rows = {(r["arm"], r["seed"]): r for r in summ["rows"]}
    assert set(rows) == {(a, s) for a in ("FedAvg-n", "COVER-clip") for s in (100, 101)}
    for r in summ["rows"]:
        for key in ("xent", "worst", "weak", "mixt"):
            assert np.isfinite(r[key])
    d = summ["paired"]["COVER-clip"]
    want = np.mean([rows[("COVER-clip", s)]["xent"] - rows[("FedAvg-n", s)]["xent"] for s in (100, 101)])
    assert abs(d["mean_delta_xent"] - want) < 1e-9 and d["n"] == 2 and d["wins"] in (0, 1, 2)
    png = (out / "compare.png").read_bytes()
    assert png[:8] == b"\x89PNG\r\n\x1a\n" and len(png) > 5000
