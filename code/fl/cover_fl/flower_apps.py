"""PROTECTED FILE (Jemin). Flower 1.45 runtime for the COVER core (code/fl/SPEC.md sections 5 and 7).

Moves messages only: every number comes from cover_fl.core. ServerApp = custom loop (hello -> sketch round -> T fit
rounds) over grid.send_and_receive; ClientApp = stateless query/train handlers. run_flower() runs each simulation in a
fresh child process (a second run_simulation in one process is unsafe) and returns the event list.
"""
import os

import numpy as np
import torch
from flwr.app import ArrayRecord, ConfigRecord, Context, Message, MessageType, RecordDict
from flwr.clientapp import ClientApp
from flwr.serverapp import Grid, ServerApp
from flwr.simulation import run_simulation

from . import core
from .profiles import FL


def _threads():
    torch.set_num_threads(int(os.environ.get("COVER_FL_THREADS", "2")))


def _round_timeout():
    """Deployment only (docker compose): seconds to wait for the replies of one round; a client that has not replied
    by then is `failed` for the round. Unset (simulation, tests) = wait for every reply, as before."""
    v = os.environ.get("COVER_FL_ROUND_TIMEOUT")
    return float(v) if v else None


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
        core.prepare(cfg)
        fed = core.make_fed(cfg)
        srv = core.ServerLogic(cfg, fed, engine="flower")
        flat = ConfigRecord(cfg.to_flat())
        msgs = []
        for k, ins in srv.sketch_instructions().items():
            msgs.append(Message(RecordDict({"cfg": flat, "job": ConfigRecord({"task": "sketch", "k": k, "lowest": ins["lowest"]}),
                                            "idx": ArrayRecord(numpy_ndarrays=[ins["idx"]])}),
                                dst_node_id=node_of[k], message_type=MessageType.TRAIN))
        grads = {}
        for r in grid.send_and_receive(msgs):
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
            msgs = []
            for k, p in plan.items():
                msgs.append(Message(RecordDict({
                    "cfg": flat,
                    "job": ConfigRecord({"task": "fit", "k": k, "t": t, "steps": p["steps"], "lowest": p["lowest"],
                                         "lr": p["lr"]}),
                    "theta": ArrayRecord(numpy_ndarrays=p["theta"]), "A": ArrayRecord(numpy_ndarrays=p["A"])}),
                    dst_node_id=node_of[k], message_type=MessageType.TRAIN, ttl=_round_timeout()))
            res, failed = {}, set()
            for r in (grid.send_and_receive(msgs, timeout=_round_timeout()) if msgs else []):
                k = cid_of[r.metadata.src_node_id]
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
