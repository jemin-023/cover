"""PROTECTED FILE. Deployment-mode dropout handling and rejoin (SPEC section 10), without Docker.

A fake Grid runs the real ClientApp handlers in this process and lets the test take nodes away and bring a restarted
node (new node id, same partition-id) back. The ServerApp is the real one with COVER_FL_ROUND_TIMEOUT set, so it takes
the deployment path (flower_apps._Roster). The numbers must equal core.simulate_inprocess with cfg.fail = the failure
pattern that happened.

Run:  cd code/fl && python -m pytest tests/test_m5_dropout.py -q
"""
import threading
import time
from types import SimpleNamespace

import numpy as np
import pytest
from flwr.app import Context, RecordDict
from flwr.supercore.task_identity import TaskIdentity

from cover_fl import core, events as EV, flower_apps
from conftest import TINY, ref_plan


TaskIdentity.run_id, TaskIdentity.task_id, TaskIdentity.node_id = 1, 1, 0


def cfg_of(T, **kw):
    return core.RunConfig(world="X", arm="COVER-clip", seed=100, T=T, eval_every=1, **TINY, **kw)


class FakeGrid:
    """In-process Grid. Node n serves partition `part[n]`. `online` = ids get_nodes() reports. A node in `deaf` is
    online but never replies (a killed container before the SuperLink notices); nodes removed from `online` are gone.
    `hook(grid, t)` runs once per round, just before that round's fit messages are pushed."""

    def __init__(self, hook=None):
        self.part = {100 + k: k for k in range(5)}
        self.registered = {n: 0 for n in self.part}
        self.online, self.deaf = set(self.part), set()
        self.replies, self.n, self.hook, self.rounds_seen = {}, 0, hook, set()
        self.sent = []                      # (t, cid, node) of every fit message
        self.delay = {}                     # node id -> seconds before its replies become visible
        self.busy = 0.0                     # seconds spent running the in-process clients

    def get_node_ids(self):
        return sorted(self.online)

    def get_nodes(self):
        return [SimpleNamespace(node_id=n, registered_at=self.registered[n]) for n in sorted(self.online)]

    def push_messages(self, msgs):
        t0 = time.time()
        try:
            return self._push(msgs)
        finally:
            self.busy += time.time() - t0

    def _push(self, msgs):
        ids = []
        for m in msgs:
            self.n += 1
            mid = f"m{self.n}"
            m.metadata.__dict__["_message_id"] = mid
            ids.append(mid)
        for m, mid in zip(msgs, ids):
            node = m.metadata.dst_node_id
            if "job" in m.content:
                job = dict(m.content["job"])
                if job["task"] == "fit":
                    t = int(job["t"])
                    if t not in self.rounds_seen:
                        self.rounds_seen.add(t)
                        if self.hook:
                            self.hook(self, t)
                    self.sent.append((t, int(job["k"]), node))
            if node in self.deaf or node not in self.online:
                continue
            ctx = Context(run_id=1, node_id=node, node_config={"partition-id": self.part[node], "num-partitions": 5},
                          state=RecordDict(), run_config={})
            TaskIdentity.node_id = node          # the reply's src_node_id
            r = flower_apps.client_app(m, ctx)
            TaskIdentity.node_id = 0
            r.metadata.__dict__["_message_id"] = f"r{self.n}"
            self.replies[mid] = (time.time() + self.delay.get(node, 0.0), r)
        return ids

    def pull_messages(self, ids):
        now = time.time()
        ready = [i for i in list(ids) if i in self.replies and self.replies[i][0] <= now]
        return [self.replies.pop(i)[1] for i in ready]

    def send_and_receive(self, msgs, *, timeout=None):
        ids, out = list(self.push_messages(msgs)), []
        while any(i in self.replies for i in ids):
            out += self.pull_messages(ids)
            time.sleep(0.02)
        return out

    def restart(self, k):
        """The container of client k comes back: a new node id, registered later."""
        n = max(self.part) + 1
        self.part[n], self.registered[n] = k, time.time()
        self.online.add(n)
        return n


@pytest.fixture(autouse=True)
def fast(monkeypatch):
    monkeypatch.setenv("COVER_FL_ROUND_TIMEOUT", "1.5")
    monkeypatch.setattr(flower_apps, "_POLL_S", 0.02)
    monkeypatch.setattr(flower_apps, "_LIVE_S", 0.1)


def serve(cfg, grid):
    sink = []
    flower_apps.make_server_app(cfg, sink)(grid, SimpleNamespace(run_config={}))
    return sink


def statuses(evs, k):
    return [r["clients"][k]["status"] for r in evs[1:-1]]


def check_same_as_reference(evs, T):
    failed = tuple((t, k) for t, r in enumerate(evs[1:-1]) for k, c in enumerate(r["clients"])
                   if c["status"] == "failed")
    ref = core.simulate_inprocess(cfg_of(T, fail=failed))
    EV.validate_stream(evs, T)
    for rf, ri in zip(evs[1:-1], ref[1:-1]):
        assert [c["status"] for c in rf["clients"]] == [c["status"] for c in ri["clients"]]
    np.testing.assert_allclose(evs[-1]["summary"]["pc"], ref[-1]["summary"]["pc"], atol=2e-4, rtol=0)
    return failed


def test_dead_client_is_waited_for_once_then_rejoins(monkeypatch):
    """client c dies (online but silent, as right after `docker kill`) in the first round it is planned, stays down for
    one more planned round (no wait), then restarts under a new node id and is used again."""
    T = 6
    plan = ref_plan("COVER-clip", "X", 100, T)
    c = next(k for k in (1, 2, 3, 4) if sum(k in plan[t] for t in range(T)) >= 4)
    rounds = [t for t in range(T) if c in plan[t]]
    t_kill, t_back = rounds[0], rounds[2]
    seen = {}
    monkeypatch.setenv("COVER_FL_ROUND_TIMEOUT", "5")

    def hook(g, t):
        if t == t_kill:
            g.deaf = {n for n, k in g.part.items() if k == c}
        if t == t_back - 1:         # the container comes back while the previous round runs
            g.online -= g.deaf
            g.restart(c)
        seen[t] = (time.time(), g.busy)

    g = FakeGrid(hook)
    evs = serve(cfg_of(T), g)
    end = (time.time(), g.busy)
    # waiting time of a round = wall time minus the time the in-process clients computed
    wait = {t: (lambda a, b: (b[0] - a[0]) - (b[1] - a[1]))(seen[t], seen[t + 1] if t + 1 in seen else end)
            for t in range(T)}
    st = statuses(evs, c)
    assert st[t_kill] == "failed" and st[rounds[1]] == "failed"
    assert all(st[t] != "failed" for t in range(T) if t not in (t_kill, rounds[1]))
    assert st[t_back] == "ok", "the restarted client must be used again in the next round it is planned"
    assert wait[t_kill] >= 4.5, f"the first miss costs one timeout (5 s): {wait}"
    assert wait[rounds[1]] < 2.5, f"the second round must not wait for the silent client again: {wait}"
    assert all(x[1] != c for x in g.sent if x[0] == rounds[1]), "no message to a silent client"
    check_same_as_reference(evs, T)


def test_node_that_goes_offline_fails_without_waiting_for_the_deadline(monkeypatch):
    monkeypatch.setenv("COVER_FL_ROUND_TIMEOUT", "60")
    T = 4
    plan = ref_plan("COVER-clip", "X", 100, T)
    c = next(k for k in (1, 2, 3, 4) if any(k in plan[t] for t in range(1, T)))
    t_kill = next(t for t in range(1, T) if c in plan[t])

    def hook(g, t):
        if t == t_kill:
            g.deaf = {n for n, k in g.part.items() if k == c}
            threading.Timer(1.0, lambda: g.online.difference_update(g.deaf)).start()   # the SuperLink notices

    g = FakeGrid(hook)
    t0 = time.time()
    evs = serve(cfg_of(T), g)
    assert time.time() - t0 < 50, "the liveness check must beat the 60 s deadline"
    assert statuses(evs, c)[t_kill] == "failed"
    check_same_as_reference(evs, T)


def test_all_alive_matches_reference_and_nobody_is_failed():
    T = 3
    evs = serve(cfg_of(T), FakeGrid())
    assert all(s != "failed" for k in range(5) for s in statuses(evs, k))
    assert check_same_as_reference(evs, T) == ()


def test_slow_but_alive_client_is_not_failed(monkeypatch):
    """A client far slower than the round timeout (0.5 s) is waited for: the sketch round tells how slow it is, and the
    wait of its first fit round is long enough."""
    monkeypatch.setenv("COVER_FL_ROUND_TIMEOUT", "0.5")
    T = 3
    g = FakeGrid()
    g.delay = {104: 1.5}           # client 4: replies appear 1.5 s after the push
    evs = serve(cfg_of(T), g)
    assert all(s != "failed" for k in range(5) for s in statuses(evs, k))
    assert check_same_as_reference(evs, T) == ()
