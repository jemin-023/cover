"""PROTECTED FILE. Issue M6: influence ledger + cost fields (SPEC section 6.1).

Run:  cd code/fl && python -m pytest tests/test_m6_audit.py -q

Part (a): pure validator tests on synthetic events. They pass today.
Part (b): behaviour tests against core.py (tiny profile, in-process). They are SKIPPED while core does not emit
`influence` ("M6 not implemented") and FAIL if it emits the fields wrongly. Each one recomputes the ledger from the
clients' actual reports and compares.
"""
import functools
import json

import numpy as np
import pytest
import torch

from cover_fl import core, events as EV
from cover_fl.profiles import FL, FDC
from conftest import TINY

K, L = EV.K, EV.L


# ====================================================================== (a) validator, synthetic events
def _round_event(statuses=("ok", "ok", "absent", "skipped", "crashed"), influence=True, cost=True, shares=None):
    """A valid round event. ok/crashed clients report (lowest 0 for clients 0-1, 8 for the others)."""
    low = [0, 0, 0, 8, 8]
    rep = [s in ("ok", "crashed") for s in statuses]
    n_rep = sum(rep)
    if shares is None:
        shares = [1.0 / n_rep if r else None for r in rep]
    clients = []
    for k in range(K):
        c = {"cid": k, "status": statuses[k], "steps": 3 if rep[k] else 0,
             "lowest": low[k] if rep[k] else None, "report_norm": 1.5 if rep[k] else None}
        if influence:
            c["influence"] = ({"weight": 1.0 / n_rep, "clip": 1.0, "share": shares[k]} if rep[k] else None)
        if cost:
            c["up_bytes"] = 4 * 1000 if rep[k] else None
            c["train_s"] = 0.5 if rep[k] else None
        clients.append(c)
    ev = {"schema": EV.SCHEMA, "type": "round", "run_id": "r", "round": 1, "lr": 0.2, "clients": clients,
          "reporters_per_block": [2] * 8 + [n_rep] * 4, "theta_norm": 1.0, "eval": None, "wall_s": 0.1}
    if cost:
        ev["down_bytes"] = 4 * 5000
    return ev


def _bad(mutate, msg=None, **kw):
    ev = _round_event(**kw)
    mutate(ev)
    with pytest.raises(ValueError, match=msg):
        EV.validate_event(ev)


def test_validator_accepts_ledger_and_cost_fields():
    assert EV.validate_event(_round_event()) == "round"
    json.dumps(_round_event())


def test_validator_backward_compatible_without_fields():
    assert EV.validate_event(_round_event(influence=False, cost=False)) == "round"
    # each group of fields is independently optional
    assert EV.validate_event(_round_event(influence=True, cost=False)) == "round"
    assert EV.validate_event(_round_event(influence=False, cost=True)) == "round"
    assert EV.SCHEMA == "cover-fl/v1"


def test_validator_accepts_null_shares_and_negative_share():
    ev = _round_event(shares=[None] * K)                        # Delta = 0: all shares null
    assert EV.validate_event(ev) == "round"
    ev = _round_event(shares=[1.4, -0.4, None, None, 0.0])       # a client pushing against the aggregate
    assert EV.validate_event(ev) == "round"


def test_validator_round_with_no_reporters():
    ev = _round_event(statuses=("absent",) * 5, shares=[None] * K)
    ev["reporters_per_block"] = [0] * L
    assert EV.validate_event(ev) == "round"


def test_validator_weight_range():
    _bad(lambda e: e["clients"][0]["influence"].update(weight=1.2), "weight")
    _bad(lambda e: e["clients"][0]["influence"].update(weight=-0.1), "weight")
    _bad(lambda e: e["clients"][0]["influence"].update(weight=float("nan")), "weight")
    _bad(lambda e: e["clients"][0]["influence"].update(weight=None), "weight")
    ev = _round_event()
    ev["clients"][0]["influence"]["weight"] = 1.0                # closed ends are fine
    ev["clients"][1]["influence"]["weight"] = 0.0
    EV.validate_event(ev)


def test_validator_clip_range():
    _bad(lambda e: e["clients"][0]["influence"].update(clip=0.0), "clip")
    _bad(lambda e: e["clients"][0]["influence"].update(clip=-0.5), "clip")
    _bad(lambda e: e["clients"][0]["influence"].update(clip=1.5), "clip")
    _bad(lambda e: e["clients"][0]["influence"].update(clip=float("inf")), "clip")
    ev = _round_event()
    ev["clients"][0]["influence"]["clip"] = 0.01
    EV.validate_event(ev)


def test_validator_share_rules():
    _bad(lambda e: e["clients"][0]["influence"].update(share=float("nan")), "share")
    _bad(lambda e: e["clients"][0]["influence"].update(share=float("inf")), "share")
    _bad(lambda e: e["clients"][0]["influence"].update(share=0.9), "sum")                       # sum != 1
    _bad(lambda e: None, "sum", shares=[0.5, 0.2, None, None, 0.2])
    _bad(lambda e: e["clients"][4]["influence"].update(share=None), "all null or all numbers")  # mixed null / number
    _bad(lambda e: e["clients"][0]["influence"].pop("share"), "share")                          # null, not absent
    ev = _round_event(shares=[0.5, 0.3, None, None, 0.2 + 5e-5])                                 # within 1e-4
    EV.validate_event(ev)


def test_validator_influence_object_shape():
    _bad(lambda e: e["clients"][0]["influence"].pop("clip"), "clip")
    _bad(lambda e: e["clients"][0].update(influence=0.5), "object")
    _bad(lambda e: e["clients"][0].update(influence=None), "object")                            # reporter needs an object
    _bad(lambda e: e["clients"][2].update(influence={"weight": 0.5, "clip": 1.0, "share": 0.0}), "null")  # absent
    _bad(lambda e: e["clients"][3].update(influence={"weight": 0.5, "clip": 1.0, "share": 0.0}), "null")  # skipped


def test_validator_influence_all_or_none_in_a_round():
    _bad(lambda e: e["clients"][2].pop("influence"), "all 5")
    _bad(lambda e: e["clients"][0].pop("influence"), "all 5")


def test_validator_up_bytes_train_s_down_bytes():
    _bad(lambda e: e["clients"][0].update(up_bytes=-1), "up_bytes")
    _bad(lambda e: e["clients"][0].update(up_bytes=1.5), "up_bytes")
    _bad(lambda e: e["clients"][0].update(up_bytes=True), "up_bytes")
    _bad(lambda e: e["clients"][0].update(up_bytes=None), "up_bytes")
    _bad(lambda e: e["clients"][2].update(up_bytes=100), "up_bytes")                            # absent client
    _bad(lambda e: e["clients"][0].update(train_s=-0.1), "train_s")
    _bad(lambda e: e["clients"][0].update(train_s=float("nan")), "train_s")
    _bad(lambda e: e["clients"][0].update(train_s="1"), "train_s")
    _bad(lambda e: e["clients"][3].update(train_s=0.2), "train_s")                              # skipped client
    _bad(lambda e: e.update(down_bytes=-4), "down_bytes")
    _bad(lambda e: e.update(down_bytes=3.5), "down_bytes")
    _bad(lambda e: e.update(down_bytes=None), "down_bytes")
    ev = _round_event()
    ev["clients"][0]["up_bytes"] = 0
    ev["clients"][0]["train_s"] = 0
    ev["down_bytes"] = 0
    EV.validate_event(ev)


def test_validator_still_rejects_old_errors():
    ev = _round_event()
    ev["clients"][0]["report_norm"] = None
    with pytest.raises(ValueError):
        EV.validate_event(ev)


# ====================================================================== (b) behaviour against core
WORLD, SEED, T = "Q", 101, 4
TAMPER = 1000.0          # factor applied to one weak client's report in the clip test


def _cfg(arm):
    hp = core.resolve_hp("X", arm)    # (1.0, 0.0) FedAvg-n, (1.0, 0.5) COVER-clip; COVER-clip is untuned in Q
    return core.RunConfig(world=WORLD, arm=arm, seed=SEED, T=T, eval_every=1, eta_s=hp[0], beta=hp[1], **TINY)


def _flat(tensors):
    return np.concatenate([v.detach().double().numpy().ravel() for v in tensors])


def _norm(y):
    return float(sum((v.double() ** 2).sum() for v in y)) ** 0.5


def _expected_ledger(arm, results):
    """Independent recomputation of SPEC 6.1 from the clients' reports: {k: {weight, clip, share}} (share None if
    Delta = 0). Uses only fedlora's constants and clip_reports, not core's aggregation."""
    ks_all = sorted(results)
    blocks = {}                                   # l -> {k: [3 float32 tensors]}
    for k in ks_all:
        r = results[k]
        arrs = r["raw"] if arm.naive else r["rep"]           # FedAvg-n aggregates the raw deltas
        for i, l in enumerate(range(int(r["lowest"]), L)):
            blocks.setdefault(l, {})[k] = [torch.from_numpy(np.asarray(arrs[3 * i + j], dtype=np.float32))
                                           for j in range(3)]
    w_kl, c_kl = {k: [] for k in ks_all}, {k: [] for k in ks_all}
    C = {k: {} for k in ks_all}                   # contribution of k in block l
    for l in sorted(blocks):
        ks = sorted(blocks[l])
        orig = [blocks[l][k] for k in ks]
        if arm.naive:
            w, ys, cf = FL.N_FRAC[ks] / FL.N_FRAC[ks].sum(), orig, [1.0] * len(ks)
        else:
            w = FL.PI[ks] / FL.PI[ks].sum()
            ys = FL.clip_reports(orig) if arm.clip else orig
            cf = [(_norm(b) / _norm(a)) if _norm(a) > 0 else 1.0 for a, b in zip(orig, ys)]
        for i, k in enumerate(ks):
            w_kl[k].append(float(w[i]))
            c_kl[k].append(min(1.0, float(cf[i])))
            C[k][l] = float(w[i]) * _flat(ys[i])
    delta = {l: sum(C[k][l] for k in ks_all if l in C[k]) for l in blocks}
    nrm2 = sum(float(d @ d) for d in delta.values())
    out = {}
    for k in ks_all:
        share = sum(float(C[k][l] @ delta[l]) for l in C[k]) / nrm2 if nrm2 > 0 else None
        out[k] = {"weight": float(np.mean(w_kl[k])), "clip": float(np.min(c_kl[k])), "share": share}
    return out


@functools.lru_cache(maxsize=None)
def _drive(arm_name, tamper):
    """The in-process run of core (same calls as core.simulate_inprocess), keeping every round's client results.
    Returns (events, server, expected, tampered); expected[t] = _expected_ledger of round t (0-based).
    tamper: multiply the report of one weak client by TAMPER in the first round with >= 3 reporters;
    `tampered` is then (t, k)."""
    cfg = _cfg(arm_name)
    train, _ = core.prepare(cfg)
    fed = core.make_fed(cfg)
    srv = core.ServerLogic(cfg, fed, engine="inprocess")
    ins = srv.sketch_instructions()
    srv.finish_sketch({k: core.client_sketch(fed, train[k], ins[k]["idx"], ins[k]["lowest"]) for k in range(FL.K)})
    srv.begin()
    expected, tampered = {}, None
    for t in range(T):
        plan = srv.plan_round(t)
        results = {k: core.client_fit(fed, train[k], p) for k, p in plan.items()}
        if tamper and tampered is None and len(results) >= 3 and any(k >= 1 for k in results):
            tampered = (t, max(results))
            r = results[tampered[1]]
            r["rep"] = [a * np.float32(TAMPER) for a in r["rep"]]
            r["raw"] = [a * np.float32(TAMPER) for a in r["raw"]]
        expected[t] = _expected_ledger(srv.arm, results)
        srv.aggregate_round(t, results, ())
    srv.end()
    return srv.events, srv, expected, tampered


def _rounds(evs):
    return [e for e in evs if e["type"] == "round"]


def _require_m6(arm_name="FedAvg-n", tamper=False):
    evs, srv, expected, tampered = _drive(arm_name, tamper)
    if not any("influence" in c for e in _rounds(evs) for c in e["clients"]):
        pytest.skip("M6 not implemented")
    return evs, srv, expected, tampered


def _reporting(ev):
    return {c["cid"]: range(c["lowest"], L) for c in ev["clients"] if c["status"] in ("ok", "crashed")}


def test_ledger_emitted_on_every_round_and_stream_valid():
    evs, _, _, _ = _require_m6("FedAvg-n")
    EV.validate_stream(evs, T)
    for ev in _rounds(evs):
        assert all("influence" in c for c in ev["clients"]), "influence on all client entries of every round"
    json.dumps(evs)


@pytest.mark.parametrize("arm", ["FedAvg-n", "COVER-clip"])
def test_shares_sum_to_one_and_null_for_non_reporters(arm):
    evs, _, _, _ = _require_m6(arm)
    n_checked = 0
    for ev in _rounds(evs):
        rep = _reporting(ev)
        for c in ev["clients"]:
            if c["cid"] not in rep:
                assert c["influence"] is None, (arm, ev["round"], c)
        if not rep:
            continue
        shares = [ev["clients"][k]["influence"]["share"] for k in rep]
        assert all(s is not None for s in shares) or all(s is None for s in shares)
        if shares[0] is not None:
            assert abs(sum(shares) - 1.0) < 1e-6, (arm, ev["round"], shares)
            n_checked += 1
    assert n_checked > 0, "no round with reporters in this seed"


@pytest.mark.parametrize("arm", ["FedAvg-n", "COVER-clip"])
def test_ledger_matches_independent_recomputation(arm):
    evs, _, expected, _ = _require_m6(arm)
    for t, ev in enumerate(_rounds(evs)):
        for k, exp in expected[t].items():
            got = ev["clients"][k]["influence"]
            assert got is not None, (arm, t, k)
            assert got["weight"] == pytest.approx(exp["weight"], abs=1e-6), (arm, t, k)
            assert got["clip"] == pytest.approx(exp["clip"], abs=1e-6), (arm, t, k)
            if exp["share"] is None:
                assert got["share"] is None, (arm, t, k)
            else:
                assert got["share"] == pytest.approx(exp["share"], abs=1e-4), (arm, t, k)


def test_fedavg_n_gives_data_rich_client_its_data_share_cover_gives_uniform():
    """World Q: client 0 holds 60% of the data. FedAvg-n weight of client 0 = n_0 / n(R_l) averaged over its blocks
    (>= 0.6); COVER weight = 1 / |R_l| averaged over its blocks (uniform pi)."""
    FDC.setup_world(WORLD)
    n_frac = FL.N_FRAC
    assert n_frac[0] == pytest.approx(0.6)
    w0 = {"FedAvg-n": [], "COVER-clip": []}
    for arm in w0:
        evs, _, _, _ = _require_m6(arm)
        for t, ev in enumerate(_rounds(evs)):
            rep = _reporting(ev)
            for k, blocks in rep.items():
                ws = []
                for l in blocks:
                    ks = [j for j, b in rep.items() if l in b]
                    ws.append(n_frac[k] / n_frac[ks].sum() if arm == "FedAvg-n" else 1.0 / len(ks))
                got = ev["clients"][k]["influence"]["weight"]
                assert got == pytest.approx(float(np.mean(ws)), abs=1e-6), (arm, t, k)
            if 0 in rep:
                w0[arm].append(ev["clients"][0]["influence"]["weight"])
    assert w0["FedAvg-n"], "client 0 never reported under FedAvg-n in this seed"
    assert all(w >= 0.6 - 1e-9 for w in w0["FedAvg-n"]), w0["FedAvg-n"]
    assert w0["COVER-clip"], "client 0 never reported under COVER-clip in this seed"
    assert np.mean(w0["COVER-clip"]) < np.mean(w0["FedAvg-n"]), w0


def test_clip_below_one_for_oversized_weak_report():
    """One weak client's report is blown up 1000x before aggregation; COVER-clip must cap it (clip < 1) and leave
    no clip factor outside (0, 1]."""
    evs, _, expected, tampered = _require_m6("COVER-clip", tamper=True)
    assert tampered is not None, "test premise: some round has >= 3 reporters incl. a weak client (seed/T fixed)"
    t, kk = tampered
    assert expected[t][kk]["clip"] < 1.0, "premise: the independent recomputation clips the tampered report"
    ev = _rounds(evs)[t]
    inf = ev["clients"][kk]["influence"]
    assert 0.0 < inf["clip"] < 1.0, inf
    assert inf["clip"] == pytest.approx(expected[t][kk]["clip"], abs=1e-6)
    for c in ev["clients"]:
        if c["influence"] is not None:
            assert 0.0 < c["influence"]["clip"] <= 1.0
    assert abs(sum(c["influence"]["share"] for c in ev["clients"] if c["influence"]) - 1.0) < 1e-6


def test_cost_fields_match_the_model_size():
    evs, srv, _, _ = _require_m6("COVER-clip")
    numel = [sum(v.numel() for v in srv.theta[l]) for l in range(L)]
    for ev in _rounds(evs):
        assert ev["down_bytes"] == 4 * sum(numel), "down_bytes: whole model state, float32"
        for c in ev["clients"]:
            if c["status"] in ("ok", "crashed"):
                assert c["up_bytes"] == 4 * sum(numel[c["lowest"]:]), c
                assert isinstance(c["train_s"], float) and 0 <= c["train_s"] < 3600
            else:
                assert c.get("up_bytes") is None and c.get("train_s") is None


def test_run_still_ok_with_ledger():
    evs, srv, _, _ = _require_m6("FedAvg-n")
    assert evs[-1]["ok"]
    assert all(torch.isfinite(v).all() for th in srv.theta for v in th)
