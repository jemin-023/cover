"""PROTECTED FILE (owned by the research lead; CI fails if a PR changes it). See code/fl/SPEC.md section 6.

The per-run event stream: the ONLY interface between the federated run and the dashboard (Tarun). One JSON object per
line (JSONL). A run writes exactly: one run_start, then T round events (round = 1..T in order), then one run_end.
The same stream is produced by the in-process simulator and by the Flower run.

This file holds the schema as code (validate_event / validate_stream). The implementation builds the events; it does
not edit this file. If the dashboard needs a new field, the research lead adds it here first (schema version bump).
"""
import math

SCHEMA = "cover-fl/v1"
STATUSES = ("ok", "crashed", "absent", "skipped", "failed")
# ok       trained its full allotment and reported
# crashed  mid-round crash simulated by the schedule; reported its partial work (steps > 0)
# absent   not available this round (availability schedule, or permanently departed)
# skipped  available but contributed nothing (0 steps allotted, crash with 0 steps done, or crash under FedAvg-n)
# failed   real failure: the client process raised / its reply was lost; treated as absent by the server
K, L = 5, 12

_CFG_KEYS = {"world": str, "arm": str, "seed": int, "T": int, "lr0": float, "decay": float, "eval_every": int,
             "hp": list, "profile": str, "device": str, "engine": str}
_CLIENT_INFO_KEYS = {"cid": int, "domain": str, "n_train": int, "tau": int, "lowest": int, "avail": float,
                     "middrop": float}
_CLIENT_ROUND_KEYS = {"cid": int, "status": str, "steps": int}
_EVAL_KEYS = {"ce": list, "acc": list, "xent": float, "worst": float, "weak": float}


def _need(d, keys, where):
    if not isinstance(d, dict):
        raise ValueError(f"{where}: expected an object, got {type(d).__name__}")
    for k, t in keys.items():
        if k not in d:
            raise ValueError(f"{where}: missing key {k!r}")
        v = d[k]
        if t is float:
            ok = isinstance(v, (int, float)) and not isinstance(v, bool)
        elif t is int:
            ok = isinstance(v, int) and not isinstance(v, bool)
        else:
            ok = isinstance(v, t)
        if not ok:
            raise ValueError(f"{where}: key {k!r} must be {t.__name__}, got {type(v).__name__}")


def _finite_list(v, n, where):
    if not isinstance(v, list) or len(v) != n:
        raise ValueError(f"{where}: expected a list of {n} numbers")
    for x in v:
        if not isinstance(x, (int, float)) or isinstance(x, bool) or not math.isfinite(x):
            raise ValueError(f"{where}: non-finite or non-numeric entry {x!r}")


def _is_int(v, lo):
    return isinstance(v, int) and not isinstance(v, bool) and v >= lo


def _is_num(v):
    return isinstance(v, (int, float)) and not isinstance(v, bool) and math.isfinite(v)


_EPS = 1e-9          # float slack on the closed ends of the weight / clip ranges
_SHARE_SUM_TOL = 1e-4


def _influence(inf, reported, where):
    """Optional round.clients[i].influence (SPEC section 6.1)."""
    if not reported:
        if inf is not None:
            raise ValueError(f"{where}.influence must be null for a non-reporting client")
        return None
    if not isinstance(inf, dict):
        raise ValueError(f"{where}.influence must be an object for a reporting client")
    for key in ("weight", "clip", "share"):
        if key not in inf:
            raise ValueError(f"{where}.influence: missing key {key!r} (share may be null, not absent)")
    w, c, s = inf["weight"], inf["clip"], inf["share"]
    if not _is_num(w) or not -_EPS <= w <= 1 + _EPS:
        raise ValueError(f"{where}.influence.weight must be a finite number in [0, 1], got {w!r}")
    if not _is_num(c) or not 0 < c <= 1 + _EPS:
        raise ValueError(f"{where}.influence.clip must be a finite number in (0, 1], got {c!r}")
    if s is not None and not _is_num(s):
        raise ValueError(f"{where}.influence.share must be a finite number or null, got {s!r}")
    return s


def _optional_client_fields(c, reported, where):
    if "up_bytes" in c:
        v = c["up_bytes"]
        if reported:
            if not _is_int(v, 0):
                raise ValueError(f"{where}.up_bytes must be an int >= 0 for a reporting client")
        elif v is not None:
            raise ValueError(f"{where}.up_bytes must be null for a non-reporting client")
    if "train_s" in c:
        v = c["train_s"]
        if reported:
            if not _is_num(v) or v < 0:
                raise ValueError(f"{where}.train_s must be a finite number >= 0 for a reporting client")
        elif v is not None:
            raise ValueError(f"{where}.train_s must be null for a non-reporting client")
    if "influence" in c:
        _influence(c["influence"], reported, where)


def _influence_all_or_none(ev):
    """If any client entry has `influence`, all K must (null for non-reporters); the shares of the reporters are all
    null (Delta = 0) or all numbers summing to 1."""
    cs = ev["clients"]
    have = ["influence" in c for c in cs]
    if not any(have):
        return
    if not all(have):
        raise ValueError(f"round[{ev['round']}]: `influence` must be present on all {K} client entries or on none")
    shares = [c["influence"]["share"] for c in cs if c["influence"] is not None]
    nn = [s for s in shares if s is not None]
    if nn:
        if len(nn) != len(shares):
            raise ValueError(f"round[{ev['round']}]: influence shares must be all null or all numbers")
        if abs(sum(nn) - 1.0) > _SHARE_SUM_TOL:
            raise ValueError(f"round[{ev['round']}]: influence shares sum to {sum(nn)!r}, expected 1 (+-{_SHARE_SUM_TOL})")


def _eval(e, where):
    _need(e, _EVAL_KEYS, where)
    _finite_list(e["ce"], K, where + ".ce")
    _finite_list(e["acc"], K, where + ".acc")
    for k in ("xent", "worst", "weak"):
        if not math.isfinite(e[k]):
            raise ValueError(f"{where}.{k} is not finite")


def validate_event(ev):
    """Raise ValueError if `ev` is not a valid cover-fl/v1 event. Returns the event type."""
    if not isinstance(ev, dict):
        raise ValueError("event must be a JSON object")
    if ev.get("schema") != SCHEMA:
        raise ValueError(f"schema must be {SCHEMA!r}, got {ev.get('schema')!r}")
    typ = ev.get("type")
    if not isinstance(ev.get("run_id"), str) or not ev["run_id"]:
        raise ValueError("run_id must be a non-empty string")
    if typ == "run_start":
        _need(ev, {"config": dict, "clients": list, "base_eval": dict, "time": float}, "run_start")
        _need(ev["config"], _CFG_KEYS, "run_start.config")
        if ev["config"]["engine"] not in ("inprocess", "flower"):
            raise ValueError("run_start.config.engine must be 'inprocess' or 'flower'")
        if len(ev["config"]["hp"]) != 2:
            raise ValueError("run_start.config.hp must be [eta_s, beta]")
        if len(ev["clients"]) != K:
            raise ValueError(f"run_start.clients must list {K} clients")
        for i, c in enumerate(ev["clients"]):
            _need(c, _CLIENT_INFO_KEYS, f"run_start.clients[{i}]")
            if c["cid"] != i:
                raise ValueError("run_start.clients must be ordered by cid 0..4")
        _need(ev["base_eval"], {"ce": list, "acc": list}, "run_start.base_eval")
        _finite_list(ev["base_eval"]["ce"], K, "run_start.base_eval.ce")
    elif typ == "round":
        _need(ev, {"round": int, "lr": float, "clients": list, "reporters_per_block": list, "theta_norm": float,
                   "wall_s": float}, "round")
        if ev["round"] < 1:
            raise ValueError("round numbers start at 1")
        if len(ev["clients"]) != K:
            raise ValueError(f"round.clients must list all {K} clients (absent ones too)")
        for i, c in enumerate(ev["clients"]):
            w = f"round[{ev['round']}].clients[{i}]"
            _need(c, _CLIENT_ROUND_KEYS, w)
            if c["cid"] != i:
                raise ValueError(f"{w}: clients must be ordered by cid 0..4")
            if c["status"] not in STATUSES:
                raise ValueError(f"{w}: status {c['status']!r} not in {STATUSES}")
            if "lowest" not in c or "report_norm" not in c:
                raise ValueError(f"{w}: keys 'lowest' and 'report_norm' are required (null when not reporting)")
            reported = c["status"] in ("ok", "crashed")
            if reported != (c["steps"] > 0):
                raise ValueError(f"{w}: steps > 0 exactly when status is ok/crashed")
            if reported:
                if not isinstance(c["lowest"], int) or not 0 <= c["lowest"] < L:
                    raise ValueError(f"{w}: lowest must be an int layer index for a reporting client")
                rn = c["report_norm"]
                if not isinstance(rn, (int, float)) or not math.isfinite(rn) or rn < 0:
                    raise ValueError(f"{w}: report_norm must be a finite number >= 0 for a reporting client")
            elif c["report_norm"] is not None:
                raise ValueError(f"{w}: report_norm must be null for a non-reporting client")
            _optional_client_fields(c, reported, w)
        _influence_all_or_none(ev)
        rpb = ev["reporters_per_block"]
        if len(rpb) != L or not all(isinstance(x, int) and 0 <= x <= K for x in rpb):
            raise ValueError(f"round.reporters_per_block must be {L} ints in 0..{K}")
        if not math.isfinite(ev["theta_norm"]):
            raise ValueError("round.theta_norm is not finite")
        if "down_bytes" in ev and not _is_int(ev["down_bytes"], 0):
            raise ValueError("round.down_bytes must be an int >= 0")
        if "eval" not in ev:
            raise ValueError("round.eval is required (null on rounds without evaluation)")
        if ev["eval"] is not None:
            _eval(ev["eval"], f"round[{ev['round']}].eval")
    elif typ == "run_end":
        _need(ev, {"ok": bool, "summary": dict}, "run_end")
        if ev["ok"]:
            _need(ev["summary"], {"xent": float, "worst": float, "weak": float, "mixt": float, "acc": float,
                                  "pc": list, "steps": list}, "run_end.summary")
            _finite_list(ev["summary"]["pc"], K, "run_end.summary.pc")
    else:
        raise ValueError(f"unknown event type {typ!r}")
    return typ


def validate_stream(events, T):
    """A whole run: run_start, rounds 1..T in order, run_end; one run_id. Raises ValueError."""
    if len(events) != T + 2:
        raise ValueError(f"expected {T + 2} events (start, {T} rounds, end), got {len(events)}")
    types = [validate_event(e) for e in events]
    if types[0] != "run_start" or types[-1] != "run_end" or any(t != "round" for t in types[1:-1]):
        raise ValueError(f"bad event order: {types}")
    if [e["round"] for e in events[1:-1]] != list(range(1, T + 1)):
        raise ValueError("round events must be numbered 1..T in order")
    if len({e["run_id"] for e in events}) != 1:
        raise ValueError("all events of a run must share one run_id")
    if events[0]["config"]["T"] != T:
        raise ValueError("run_start.config.T does not match the number of rounds")
