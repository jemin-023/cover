"""PROTECTED FILE (Jemin). Flower 1.45 runtime for the COVER core (code/fl/SPEC.md sections 5 and 7).

Moves messages only: every number comes from cover_fl.core. ServerApp = custom loop (hello -> sketch round -> T fit
rounds) over grid.send_and_receive; ClientApp = stateless query/train handlers. run_flower() runs each simulation in a
fresh child process (a second run_simulation in one process is unsafe) and returns the event list.
"""
import os
import time

import numpy as np
import torch
from flwr.app import ArrayRecord, ConfigRecord, Context, Message, MessageType, RecordDict
from flwr.clientapp import ClientApp
from flwr.common.constant import ErrorCode
from flwr.common.logger import log
from flwr.serverapp import Grid, ServerApp
from flwr.simulation import run_simulation
from logging import INFO

from . import core
from .profiles import FL


def _threads():
    torch.set_num_threads(int(os.environ.get("COVER_FL_THREADS", "2")))


def _round_timeout():
    """Deployment only (docker compose): seconds to wait for the reply of one planned client; a client with no reply by
    then is `failed` for the round (and is not waited for again while it stays silent, see _Roster). Unset
    (simulation, tests) = wait for every reply, as before."""
    v = os.environ.get("COVER_FL_ROUND_TIMEOUT")
    return float(v) if v else None


_POLL_S = 0.5        # reply polling period (s) in deployment mode
_LIVE_S = 2.0        # node-liveness polling period (s) while a round waits
_MARGIN = 4.0        # per-client wait = max(round timeout, _MARGIN * steps * last seconds-per-step of that client)


def _exchange(grid, msgs, waits, online_fn=None):
    """Push `msgs`; pull replies until every message is answered, its wait (seconds from the end of the push) is over, or (online_fn
    given) its destination node is no longer online. Returns ({index: reply}, [indices without a reply], message ids,
    {index: seconds from the end of the push to the reply}).
    Moves messages only; plays the role of grid.send_and_receive with per-message deadlines and a liveness check."""
    dst = [m.metadata.dst_node_id for m in msgs]
    ids = list(grid.push_messages(msgs))
    pushed = time.time()
    deadlines = [pushed + w for w in waits]
    pending = {mid: i for i, mid in enumerate(ids) if mid}
    missing = [i for i, mid in enumerate(ids) if not mid]
    replies, lat, next_live = {}, {}, time.time() + _LIVE_S
    while pending:
        for r in grid.pull_messages(list(pending)):
            i = pending.pop(r.metadata.reply_to_message_id, None)
            if i is not None:
                replies[i] = r
                lat[i] = time.time() - pushed
        if not pending:
            break
        now = time.time()
        gone = {mid for mid, i in pending.items() if now >= deadlines[i]}
        if online_fn is not None and now >= next_live:
            up = set(online_fn())
            gone |= {mid for mid, i in pending.items() if dst[i] not in up}
            next_live = now + _LIVE_S
        for mid in gone:
            missing.append(pending.pop(mid))
        if pending:
            time.sleep(_POLL_S)
    return replies, sorted(missing), ids, lat


def _train_msg(content, node, ttl=None):
    return Message(RecordDict(content), dst_node_id=node, message_type=MessageType.TRAIN, ttl=ttl)


class _Roster:
    """Deployment-mode bookkeeping (messages only, no math): which node currently serves partition k, which clients are
    silent, and a per-client reply deadline. SPEC section 10.

    * Each round starts with refresh(): the SuperLink's online nodes are read, new node ids are asked who they are
      (hello), and k is mapped to its newest online node. A restarted SuperNode (new node id in Flower 1.45) is
      therefore used again from the next round in which it is planned.
    * A planned client whose node is not online is `failed` at once, without waiting.
    * A planned client that does not reply within its deadline (or whose node goes offline while we wait) is `failed`
      and marked silent: later rounds do not wait for it. It is un-marked when any reply from it arrives (a late
      reply, or the answer to a hello probe sent every round while it is silent) or when it rejoins on a new node.
    """

    def __init__(self, grid, timeout):
        self.grid, self.timeout = grid, timeout
        self.cid_of = {}      # node id -> cid, for every node that ever answered hello
        self.node_of = {}     # cid -> node id currently used
        self.online = {}      # node id -> NodeInfo of the online nodes at the last refresh
        self.silent = {}      # cid -> node id it was silent on
        self.late = {}        # message id -> cid, outstanding messages to silent clients (late replies and probes)
        self.probing = set()  # cids with an outstanding probe
        self.sec_per_step = {}   # cid -> seconds per local step seen on its last reply (also late replies)
        self.sketch_s = {}       # cid -> seconds its sketch reply took (cold start included): seed for round 0
        self.late_info = {}      # message id -> (time pushed, steps) of train messages that timed out

    def _online_ids(self):
        return [n.node_id for n in self.grid.get_nodes()]

    def refresh(self):
        self.online = {n.node_id: n for n in self.grid.get_nodes()}
        unknown = [n for n in self.online if n not in self.cid_of]
        if unknown:
            hello = [Message(RecordDict({"q": ConfigRecord({"x": 1})}), dst_node_id=n, message_type=MessageType.QUERY,
                             ttl=max(self.timeout or 0, 30.0)) for n in unknown]
            got, _, _, _ = _exchange(self.grid, hello, [min(self.timeout or 30.0, 10.0)] * len(hello))
            for i, r in got.items():
                if not r.has_error():
                    self.cid_of[unknown[i]] = int(r.content["info"]["cid"])
        newest = {}
        for n, info in self.online.items():
            k = self.cid_of.get(n)
            if k is not None and (k not in newest or (info.registered_at, n) > (self.online[newest[k]].registered_at, newest[k])):
                newest[k] = n
        for k, n in newest.items():
            if self.node_of.get(k) != n:
                log(INFO, "[roster] client %d served by node %d (was %s)", k, n, self.node_of.get(k))
                self.node_of[k] = n
        for k in [k for k, n in self.silent.items() if self.node_of.get(k) != n]:
            log(INFO, "[roster] client %d rejoined on a new node", k)
            self._unsilence(k)
        self._reap_late()
        for k, n in self.silent.items():     # probe: a live client answers once it is free again
            if k not in self.probing and n in self.online:
                m = Message(RecordDict({"q": ConfigRecord({"x": 1})}), dst_node_id=n, message_type=MessageType.QUERY,
                            ttl=max(600.0, 10 * (self.timeout or 0)))
                (mid,) = self.grid.push_messages([m])
                if mid:
                    self.late[mid] = k
                    self.probing.add(k)

    def _unsilence(self, k):
        self.silent.pop(k, None)
        self.probing.discard(k)
        for mid in [m for m, c in self.late.items() if c == k]:
            del self.late[mid]
            self.late_info.pop(mid, None)

    def _reap_late(self):
        if not self.late:
            return
        for r in self.grid.pull_messages(list(self.late)):
            mid = r.metadata.reply_to_message_id
            k = self.late.pop(mid, None)
            info = self.late_info.pop(mid, None)
            if info is not None and not r.has_error():
                self.sec_per_step[k] = (time.time() - info[0]) / max(1, info[1])
            alive = not r.has_error() or r.error.code == ErrorCode.CLIENT_APP_RAISED_EXCEPTION
            if k in self.silent and alive:
                log(INFO, "[roster] client %d answered again", k)
                self._unsilence(k)

    def wait_for(self, k, steps):
        """Seconds to wait for client k's reply: the round timeout, or more for a client known to be slow."""
        est = self.sec_per_step.get(k)
        if est:
            return max(self.timeout, _MARGIN * est * steps)
        return max(self.timeout, 2.0 * self.sketch_s.get(k, 0.0))

    def run(self, contents, steps):
        """contents: {k: message content (dict)}; steps: {k: steps}. Returns ({k: ok reply}, failed set)."""
        failed, ks = set(), []
        for k in contents:
            n = self.node_of.get(k)
            if k in self.silent or n is None or n not in self.online:
                failed.add(k)
            else:
                ks.append(k)
        if ks:
            t0 = time.time()
            waits = [self.wait_for(k, steps[k]) for k in ks]
            msgs = [_train_msg(contents[k], self.node_of[k], ttl=w + 30.0) for k, w in zip(ks, waits)]
            got, missing, ids, lat = _exchange(self.grid, msgs, waits, self._online_ids)
        else:
            got, missing, ids, lat = {}, [], [], {}
        res = {}
        for i, r in got.items():
            k = ks[i]
            if r.has_error():
                failed.add(k)
                if r.error.code != ErrorCode.CLIENT_APP_RAISED_EXCEPTION:
                    missing.append(i)     # transport-level error (node unavailable, expired): treat as silent
            else:
                res[k] = r
                self.sec_per_step[k] = lat[i] / max(1, steps[k])
        for i in set(missing):
            k = ks[i]
            failed.add(k)
            self.silent[k] = self.node_of[k]
            if i < len(ids) and ids[i]:           # its late reply is a sign of life and tells how slow it is
                self.late[ids[i]] = k
                self.late_info[ids[i]] = (t0, steps[k])
            log(INFO, "[roster] client %d silent (no reply within its deadline or node offline): failed, not waited for again", k)
        return res, failed


client_app = ClientApp()


@client_app.query()
def hello(msg: Message, context: Context) -> Message:
    pid = int(context.node_config["partition-id"])
    return Message(RecordDict({"info": ConfigRecord({"cid": pid})}), reply_to=msg)


@client_app.train()
def train(msg: Message, context: Context) -> Message:
    _threads()
    c = msg.content
    job = dict(c["job"])
    cfg = core.RunConfig.from_flat(dict(c["cfg"]))
    k = int(context.node_config["partition-id"])
    assert k == int(job["k"]), "job sent to the wrong node"
    train_d, _ = core.prepare(cfg)
    fed = core.make_fed(cfg)
    if job["task"] == "sketch":
        idx = c["idx"].to_numpy_ndarrays()[0].astype(np.int64)
        g = core.client_sketch(fed, train_d[k], idx, int(job["lowest"]))
        arrs = [a for l in sorted(g) for a in g[l]]
        return Message(RecordDict({"g": ArrayRecord(numpy_ndarrays=arrs),
                                   "meta": ConfigRecord({"k": k, "lowest": int(job["lowest"])})}), reply_to=msg)
    t = int(job["t"])
    if (t, k) in set(cfg.fail):
        raise RuntimeError(f"injected failure (t={t}, k={k})")
    payload = dict(seed=cfg.seed, t=t, k=k, steps=int(job["steps"]), lowest=int(job["lowest"]), lr=float(job["lr"]),
                   theta=c["theta"].to_numpy_ndarrays(), A=c["A"].to_numpy_ndarrays())
    out = core.client_fit(fed, train_d[k], payload)
    return Message(RecordDict({"rep": ArrayRecord(numpy_ndarrays=out["rep"]), "raw": ArrayRecord(numpy_ndarrays=out["raw"]),
                               "meta": ConfigRecord({"k": k, "t": t, "steps": out["steps"], "lowest": out["lowest"],
                                                    "train_s": float(out["train_s"])})}),
                   reply_to=msg)


def make_server_app(cfg, sink):
    app = ServerApp()

    @app.main()
    def main(grid: Grid, context: Context) -> None:
        _threads()
        import time
        t0 = time.time()
        nodes = list(grid.get_node_ids())
        while len(nodes) < FL.K:
            assert time.time() - t0 < 300, f'only {len(nodes)} nodes'
            time.sleep(0.5)
            nodes = list(grid.get_node_ids())
        hello_msgs = [Message(RecordDict({"q": ConfigRecord({"x": 1})}), dst_node_id=n, message_type=MessageType.QUERY)
                      for n in nodes]
        node_of = {}
        for r in grid.send_and_receive(hello_msgs):
            node_of[int(r.content["info"]["cid"])] = r.metadata.src_node_id
        assert sorted(node_of) == list(range(FL.K)), node_of
        cid_of = {v: k for k, v in node_of.items()}
        timeout = _round_timeout()
        roster = None
        if timeout is not None:      # deployment: liveness, per-client deadlines, rejoin (SPEC section 10)
            roster = _Roster(grid, timeout)
            roster.cid_of.update(cid_of)
            roster.node_of.update(node_of)
        core.prepare(cfg)
        fed = core.make_fed(cfg)
        srv = core.ServerLogic(cfg, fed, engine="flower")
        flat = ConfigRecord(cfg.to_flat())
        msgs, sketch_ks = [], []
        for k, ins in srv.sketch_instructions().items():
            sketch_ks.append(k)
            msgs.append(Message(RecordDict({"cfg": flat, "job": ConfigRecord({"task": "sketch", "k": k, "lowest": ins["lowest"]}),
                                            "idx": ArrayRecord(numpy_ndarrays=[ins["idx"]])}),
                                dst_node_id=node_of[k], message_type=MessageType.TRAIN))
        grads = {}
        if roster is not None:       # same exchange, but remember how long each client took (seeds its first wait)
            sketch_wait = max(300.0, 15 * timeout)          # cold start included; never wait forever
            got, miss, _, lat = _exchange(grid, msgs, [sketch_wait] * len(msgs))
            if miss:
                raise RuntimeError(f"clients {[sketch_ks[i] for i in miss]} did not answer the sketch round within "
                                   f"{sketch_wait:.0f} s")
            for i, k in enumerate(sketch_ks):
                roster.sketch_s[k] = lat[i]
            replies = list(got.values())
        else:
            replies = list(grid.send_and_receive(msgs))
        for r in replies:
            assert not r.has_error(), r.error
            k = cid_of[r.metadata.src_node_id]
            arrs = r.content["g"].to_numpy_ndarrays()
            low = int(r.content["meta"]["lowest"])
            grads[k] = {l: arrs[3 * i: 3 * i + 3] for i, l in enumerate(range(low, FL.L))}
        srv.finish_sketch(grads)
        srv.begin()
        progress = getattr(sink, "progress", None)   # optional live hook (deploy.EventSink); plain lists have none
        if progress:
            progress(srv.events)
        for t in range(cfg.T):
            plan = srv.plan_round(t)
            contents = {k: {
                "cfg": flat,
                "job": ConfigRecord({"task": "fit", "k": k, "t": t, "steps": p["steps"], "lowest": p["lowest"],
                                     "lr": p["lr"]}),
                "theta": ArrayRecord(numpy_ndarrays=p["theta"]), "A": ArrayRecord(numpy_ndarrays=p["A"])}
                for k, p in plan.items()}
            res, failed = {}, set()
            if roster is not None:
                roster.refresh()
                replies, failed = roster.run(contents, {k: p["steps"] for k, p in plan.items()})
                replies = list(replies.values())
            elif contents:
                replies = list(grid.send_and_receive([_train_msg(c, node_of[k]) for k, c in contents.items()]))
            else:
                replies = []
            for r in replies:
                k = cid_of[r.metadata.src_node_id] if roster is None else int(r.content["meta"]["k"])
                if r.has_error():
                    failed.add(k)
                    continue
                m = r.content["meta"]
                res[k] = dict(k=k, t=int(m["t"]), steps=int(m["steps"]), lowest=int(m["lowest"]),
                              rep=r.content["rep"].to_numpy_ndarrays(), raw=r.content["raw"].to_numpy_ndarrays(),
                              train_s=float(m["train_s"]) if "train_s" in m else None)
            failed |= set(plan) - set(res) - failed
            srv.aggregate_round(t, res, failed)
            if progress:
                progress(srv.events)
            if not srv.ok:
                break
        srv.end()
        sink.extend(srv.events)

    return app


def _run_here(cfg, num_cpus_per_client, max_parallel):
    gpus = 0.2 if cfg.device.startswith("cuda") else 0.0
    sink = []
    run_simulation(server_app=make_server_app(cfg, sink), client_app=client_app, num_supernodes=FL.K,
                   backend_config={"client_resources": {"num_cpus": num_cpus_per_client, "num_gpus": gpus},
                                   "init_args": {"num_cpus": num_cpus_per_client * max_parallel}})
    return sink


def run_flower(cfg, num_cpus_per_client=2, max_parallel=1):
    import json, subprocess, sys, tempfile
    with tempfile.TemporaryDirectory() as d:
        out = os.path.join(d, "events.jsonl")
        here = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
        # Own process group, so the simulation's shutdown cannot signal the caller (start_new_session is a no-op on Windows).
        kw = {"start_new_session": True} if os.name == "posix" else {"creationflags": subprocess.CREATE_NEW_PROCESS_GROUP}
        r = subprocess.run([sys.executable, "-m", "cover_fl.flower_apps", json.dumps(cfg.to_flat()), out,
                            str(num_cpus_per_client), str(max_parallel)], cwd=here, **kw)
        if r.returncode != 0:
            raise RuntimeError(f"Flower simulation process exited with {r.returncode}")
        return [json.loads(x) for x in open(out) if x.strip()]


if __name__ == "__main__":
    import json, sys
    c = core.RunConfig.from_flat(json.loads(sys.argv[1]))
    evs = _run_here(c, int(sys.argv[3]), int(sys.argv[4]))
    with open(sys.argv[2], "w") as f:
        for e in evs:
            f.write(json.dumps(e) + "\n")
