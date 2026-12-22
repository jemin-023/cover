"""Proves cover_fl/proof.py is harmless and works. Run inside the CPU image with the working tree mounted:

  docker run --rm -v D:\\iitb\\code\\fl\\cover_fl:/workspace/code/fl/cover_fl:ro -v D:\\iitb\\code\\fl\\dashboard\\tests:/t:ro \\
      -e HF_HUB_OFFLINE=1 -e TRANSFORMERS_OFFLINE=1 -e PYTHONPATH=/workspace/code/fl -e PYTHONDONTWRITEBYTECODE=1 \\
      cover-fl:cpu python /t/proof_harmless.py [T]

Three in-process runs of the tiny profile: plain, plain again (control: the engine is deterministic), and with
proof.on_eval hooked in at the spot the real wiring uses (after round 0's evaluation in begin(), and after each
evaluation in aggregate_round). Asserts: identical event streams (ignoring time, run_id and the wall-clock fields),
bit-identical final theta, global RNG states untouched by on_eval, and a proof.ndjson whose fingerprint changes across
rounds and whose samples differ from the base model's."""
import json
import os
import random
import sys
import tempfile
import time

import numpy as np
import torch

torch.set_num_threads(int(os.environ.get("COVER_FL_THREADS", "2")))
from cover_fl import core, proof  # noqa: E402

T = int(sys.argv[1]) if len(sys.argv) > 1 else 6
CONTROL = "--no-control" not in sys.argv
CFG = core.RunConfig(world="X", arm="COVER-clip", seed=416, T=T, eval_every=3, profile="tiny", device="cpu")
WALL = {"time", "run_id", "wall_s", "train_s", "secs"}
os.environ.pop("COVER_FL_EVENTS", None)


def strip(x):
    if isinstance(x, dict):
        return {k: strip(v) for k, v in x.items() if k not in WALL}
    if isinstance(x, list):
        return [strip(v) for v in x]
    return x


def dd(x, y, path=""):
    if type(x) is not type(y):
        return [f"{path}: {x!r} vs {y!r}"]
    if isinstance(x, dict):
        return [d for k in sorted(set(x) | set(y)) for d in dd(x.get(k), y.get(k), f"{path}/{k}")]
    if isinstance(x, list):
        return [d for i, (p, q) in enumerate(zip(x, y)) for d in dd(p, q, f"{path}[{i}]")] + ([f"{path}: len {len(x)} vs {len(y)}"] if len(x) != len(y) else [])
    return [] if x == y else [f"{path}: {x!r} vs {y!r}"]


def theta_bytes(srv):
    return [a.tobytes() for layer in core.theta_numpy(srv) for a in layer]


def run_plain():
    evs, srv = core.simulate_inprocess(CFG, return_server=True)
    return strip(evs), theta_bytes(srv)


def run_hooked(path):
    ob, oa = core.ServerLogic.begin, core.ServerLogic.aggregate_round
    calls = []

    def begin(self):
        ev = ob(self)
        calls.append(proof.on_eval(self, 0))
        return ev

    def agg(self, t, results, failed=()):
        ev = oa(self, t, results, failed)
        if ev.get("eval") is not None:
            calls.append(proof.on_eval(self, t + 1))
        return ev

    core.ServerLogic.begin, core.ServerLogic.aggregate_round = begin, agg
    os.environ["COVER_FL_PROOF"] = path
    try:
        evs, srv = core.simulate_inprocess(CFG, return_server=True)
    finally:
        core.ServerLogic.begin, core.ServerLogic.aggregate_round = ob, oa
        os.environ.pop("COVER_FL_PROOF")
    return strip(evs), theta_bytes(srv), len(calls)


def main():
    t0 = time.time()
    a, ta = run_plain()
    b, tb = run_plain() if CONTROL else (a, ta)
    if not (a == b and ta == tb):
        print("DIFF", dd(a, b), "theta equal:", ta == tb)
    assert a == b and ta == tb, "control failed: two plain runs differ, so the comparison below would mean nothing"
    print(("control ok: two plain runs identical" if CONTROL else "control skipped") + f" ({len(a)} events)", flush=True)

    path = os.path.join(tempfile.mkdtemp(), "proof.ndjson")
    c, tc, n = run_hooked(path)
    assert c == a, "event stream changed when on_eval ran"
    assert tc == ta, "final theta changed when on_eval ran"
    print(f"IDENTICAL: event streams of the plain and the hooked run ({len(a)} events, {n} on_eval calls) and final theta", flush=True)

    lines = [json.loads(l) for l in open(path, encoding="utf-8")]
    rounds = [l["round"] for l in lines]
    fps = [l["fingerprint"] for l in lines]
    assert rounds[0] == 0 and rounds == sorted(set(rounds)) and len(rounds) == n, rounds
    assert len(set(fps)) == len(fps), f"fingerprints not all different: {fps}"
    base = lines[0]["base_samples"]
    assert set(base) == set(proof.DOMAINS) and all("base_samples" not in l for l in lines[1:])
    diff = {l["round"]: [d for d in proof.DOMAINS if l["samples"][d] != base[d]] for l in lines[1:]}
    assert all(diff.values()), f"samples equal the base model's at some round: {diff}"
    print("rounds", rounds, "fingerprints", fps)
    print("domains whose sample differs from the base model, per round:", diff)
    print("decode_s per call:", [l["decode_s"] for l in lines], "tokenizer:", lines[0]["tokenizer"])
    for d in proof.DOMAINS:
        print(f"  {d:6s} base : {base[d][:70]!r}\n         r{rounds[-1]} : {lines[-1]['samples'][d][:70]!r}")

    # on_eval must not move any global RNG state, and must swallow its own errors
    class Boom:
        fed = cfg = theta = test = None
    os.environ["COVER_FL_PROOF"] = os.path.join(tempfile.mkdtemp(), "x.jsonl")
    before = (random.getstate(), np.random.get_state()[1].tobytes(), torch.get_rng_state().numpy().tobytes())
    proof.on_eval(Boom(), 3)                       # raises inside, caught and logged
    after = (random.getstate(), np.random.get_state()[1].tobytes(), torch.get_rng_state().numpy().tobytes())
    assert before == after
    os.environ.pop("COVER_FL_PROOF")
    proof.on_eval(Boom(), 3)                       # no env: no-op
    print(f"PASS in {time.time() - t0:.0f} s", flush=True)


main()
