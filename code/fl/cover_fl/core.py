"""THROWAWAY VALIDATION IMPLEMENTATION (not committed)."""
import time
import uuid
from dataclasses import dataclass, asdict, replace

import numpy as np
import torch

from . import profiles
from .profiles import FL, DC, FDC
from . import events as EV

BASELINE_ARMS = ("FedAvg-n", "FedNova-clip", "COVER-clip")
TUNED_HP = {
    ("X", "COVER-clip"): (1.0, 0.5), ("X", "FedNova-clip"): (0.3, 0.5),
    ("H", "COVER-clip"): (1.0, 0.5), ("H", "FedNova-clip"): (1.0, 0.5),
    ("S1", "COVER-clip"): (1.0, 0.5), ("S1", "FedNova-clip"): (1.0, 0.5),
}


def resolve_hp(world, arm):
    if arm == "FedAvg-n":
        return (1.0, 0.0)
    return TUNED_HP[(world, arm)]


@dataclass(frozen=True)
class RunConfig:
    world: str = "X"
    arm: str = "COVER-clip"
    seed: int = 100
    T: int = 40
    lr0: float = 0.2
    decay: float = 20.0
    eval_every: int = 5
    eta_s: float | None = None
    beta: float | None = None
    profile: str = "full"
    device: str = "cpu"
    fail: tuple = ()

    def hp(self):
        if self.eta_s is None or self.beta is None:
            return resolve_hp(self.world, self.arm)
        return (float(self.eta_s), float(self.beta))

    def to_flat(self):
        d = asdict(self)
        d["eta_s"], d["beta"] = self.hp()
        d["fail"] = ",".join(f"{t}:{k}" for t, k in self.fail)
        return d

    @staticmethod
    def from_flat(d):
        d = dict(d)
        f = d.get("fail", "")
        d["fail"] = tuple(tuple(int(x) for x in p.split(":")) for p in f.split(",") if p)
        for k in ("seed", "T", "eval_every"):
            d[k] = int(d[k])
        for k in ("lr0", "decay", "eta_s", "beta"):
            d[k] = float(d[k])
        return RunConfig(**d)


_cache = {}


def prepare(cfg):
    profiles.apply_profile(cfg.profile)
    rho, _ = FDC.setup_world(cfg.world)
    key = ("world", cfg.profile, cfg.world, cfg.seed)
    if key not in _cache:
        pk = ("pools", cfg.profile)
        if pk not in _cache:
            _cache[pk] = profiles.load_pools(cfg.profile)
        _cache[key] = FL.make_world(_cache[pk], rho, cfg.seed)
    return _cache[key]


def make_fed(cfg):
    key = ("fed", cfg.device)
    if key not in _cache:
        _cache[key] = FL.Fed(dev=cfg.device, amp=cfg.device.startswith("cuda"), compile_model=False)
    return _cache[key]


def pack_blocks(blocks):
    items = sorted(blocks.items()) if isinstance(blocks, dict) else list(enumerate(blocks))
    return [v.detach().float().cpu().numpy().copy() for _, vs in items for v in vs]


def unpack_blocks(arrays, layers, device):
    layers = list(layers)
    assert len(arrays) == 3 * len(layers)
    return {l: [torch.from_numpy(np.asarray(arrays[3 * i + j], dtype=np.float32)).to(device) for j in range(3)]
            for i, l in enumerate(layers)}


def client_sketch(fed, train_k, idx, lowest):
    fed.set(fed.zeros())
    Ws = [w for l in range(lowest, FL.L) for w in fed.W[l]]
    for w in Ws:
        w.requires_grad_(True)
    gs = torch.autograd.grad(fed.loss(fed.ids(train_k[idx])), Ws)
    for w in Ws:
        w.requires_grad_(False)
    it = iter(gs)
    return {l: [(next(it) / FL.LOSS_SCALE).float().cpu().numpy() for _ in range(3)] for l in range(lowest, FL.L)}


def _set_A(fed, A_arrays):
    A = unpack_blocks(A_arrays, range(FL.L), fed.dev)
    with torch.no_grad():
        for l in range(FL.L):
            for a, v in zip(fed.A[l], A[l]):
                a.copy_(v)


def client_fit(fed, train_k, payload):
    _set_A(fed, payload["A"])
    th = unpack_blocks(payload["theta"], range(FL.L), fed.dev)
    theta = [th[l] for l in range(FL.L)]
    rng = np.random.default_rng([int(payload["seed"]), int(payload["t"]), int(payload["k"]), 7])
    low = int(payload["lowest"])
    rep, raw = fed.local(theta, train_k, int(payload["steps"]), low, float(payload["lr"]), rng)
    return {"k": int(payload["k"]), "t": int(payload["t"]), "steps": int(payload["steps"]), "lowest": low,
            "rep": pack_blocks(rep), "raw": pack_blocks(raw)}


class ServerLogic:
    def __init__(self, cfg, fed, engine="inprocess", run_id=None):
        self.cfg, self.fed, self.engine = cfg, fed, engine
        self.run_id = run_id or uuid.uuid4().hex[:12]
        self.arm = DC.Arm(cfg.arm)
        self.train, self.test = prepare(cfg)
        _, depart = FDC.setup_world(cfg.world)
        T, K = cfg.T, FL.K
        srng = np.random.default_rng(cfg.seed)
        self.present = srng.random((T, K)) < FL.AVAIL
        self.drop, self.frac = srng.random((T, K)) < FL.MIDDROP, srng.random((T, K))
        self.present = FDC.apply_depart(self.present, depart, T)
        self.U = np.random.default_rng([cfg.seed, 3]).random((T, K))
        self.theta, self.buf = fed.zeros(), fed.zeros()
        self.tau_eff = float(FL.PI @ FL.TAU)
        self.marks, self.last4 = FDC.eval_marks(T, cfg.eval_every)
        self.events, self.hist = [], []
        self.steps_log = np.zeros((T, K), int)
        self.ok = True
        self.t0 = time.time()

    def sketch_instructions(self):
        rng = np.random.default_rng([self.cfg.seed, 2])
        return {k: {"idx": rng.choice(len(self.train[k]), FL.N_SKETCH, replace=False).astype(np.int64), "lowest": 0}
                for k in range(FL.K)}

    def finish_sketch(self, grads):
        f = self.fed
        f.set(f.zeros())
        G = [[torch.zeros_like(w) for w in f.W[l]] for l in range(FL.L)]
        for k in range(FL.K):
            for l, gl in grads[k].items():
                for g, v in zip(G[l], gl):
                    g.add_(torch.from_numpy(np.asarray(v, dtype=np.float32)).to(f.dev), alpha=FL.PI[k])
        with torch.no_grad():
            for l in range(FL.L):
                for a, g in zip(f.A[l], G[l]):
                    U, _, _ = torch.linalg.svd(g.float(), full_matrices=False)
                    a.copy_(U[:, :FL.R].T)

    def A_arrays(self):
        return pack_blocks([[a.detach() for a in self.fed.A[l]] for l in range(FL.L)])

    def begin(self):
        self.ce0, self.acc0 = self.fed.evaluate(self.theta, self.test)
        c = self.cfg
        eta, beta = c.hp()
        ev = dict(schema=EV.SCHEMA, type="run_start", run_id=self.run_id, time=time.time(),
                  config=dict(world=c.world, arm=c.arm, seed=c.seed, T=c.T, lr0=c.lr0, decay=c.decay,
                              eval_every=c.eval_every, hp=[eta, beta], profile=c.profile, device=c.device,
                              engine=self.engine),
                  clients=[dict(cid=k, domain=FL.DOMAINS[k], n_train=int(FL.N_TRAIN[k]), tau=int(FL.TAU[k]),
                                lowest=int(FL.LOWEST[k]), avail=float(FL.AVAIL[k]), middrop=float(FL.MIDDROP[k]))
                           for k in range(FL.K)],
                  base_eval=dict(ce=list(map(float, self.ce0)), acc=list(map(float, self.acc0))))
        self.events.append(ev)
        return ev

    def plan_round(self, t):
        c = self.cfg
        lr = c.lr0 / (1 + t / c.decay)
        th = pack_blocks(self.theta)
        A = self.A_arrays()
        plan = {}
        for k in range(FL.K):
            if not self.present[t, k]:
                continue
            steps, low = FL.alloc(self.arm.alloc_arm, k, t, self.U)
            if steps == 0:
                continue
            crashed = bool(self.drop[t, k])
            if crashed:
                steps = int(self.frac[t, k] * steps)
                if steps == 0 or self.arm.naive:
                    continue
            plan[k] = dict(seed=c.seed, t=t, k=k, steps=int(steps), lowest=int(low), lr=lr, theta=th, A=A,
                           crashed=crashed)
        self._plan = (t, plan)
        return plan

    def aggregate_round(self, t, results, failed=()):
        tw = time.time()
        c, f = self.cfg, self.fed
        lr = c.lr0 / (1 + t / c.decay)
        plan = self._plan[1] if self._plan[0] == t else self.plan_round(t)
        failed = set(failed)
        reps, raws, norms = {}, {}, {}
        for k in sorted(results):
            if k in failed:
                continue
            r = results[k]
            layers = range(int(r["lowest"]), FL.L)
            reps[k] = unpack_blocks(r["rep"], layers, f.dev)
            raws[k] = unpack_blocks(r["raw"], layers, f.dev)
            norms[k] = float(sum(float((v.float() ** 2).sum()) for vs in reps[k].values() for v in vs)) ** 0.5
            self.steps_log[t, k] = int(r["steps"])
        with torch.no_grad():
            DC.server_round(self.arm, None, self.theta, self.buf, reps, {}, {}, lr, t, c.hp(), self.tau_eff, raws=raws)
        clients = []
        for k in range(FL.K):
            if k in failed:
                st = "failed"
            elif k in reps:
                st = "crashed" if plan[k]["crashed"] else "ok"
            elif not self.present[t, k]:
                st = "absent"
            else:
                st = "skipped"
            rep = k in reps
            clients.append(dict(cid=k, status=st, steps=int(results[k]["steps"]) if rep else 0,
                                lowest=int(results[k]["lowest"]) if rep else None,
                                report_norm=norms[k] if rep else None))
        rpb = [sum(1 for k in reps if l in reps[k]) for l in range(FL.L)]
        ev_eval = None
        if t + 1 in self.marks:
            ce, acc = f.evaluate(self.theta, self.test)
            if not np.all(np.isfinite(ce)):
                self.ok = False
            else:
                self.hist.append((t, ce, acc))
                ce_a = np.array(ce)
                ev_eval = dict(ce=list(map(float, ce)), acc=list(map(float, acc)), xent=float(ce_a.mean()),
                               worst=float(ce_a.max()), weak=float(ce_a[3:].mean()))
        tn = float(sum(float((v ** 2).sum()) for th in self.theta for v in th)) ** 0.5
        ev = dict(schema=EV.SCHEMA, type="round", run_id=self.run_id, round=t + 1, lr=lr, clients=clients,
                  reporters_per_block=rpb, theta_norm=tn, eval=ev_eval, wall_s=time.time() - tw)
        self.events.append(ev)
        return ev

    def end(self):
        c = self.cfg
        summ = {}
        if self.ok and self.hist:
            summ = FDC.summarize(c.world, c.arm, c.seed, c.hp(), c.T, c.lr0, c.decay, "all", self.hist, self.ce0,
                                 self.acc0, self.steps_log, time.time() - self.t0, {})
        ev = dict(schema=EV.SCHEMA, type="run_end", run_id=self.run_id, ok=bool(self.ok and self.hist), summary=summ)
        self.events.append(ev)
        return ev


def simulate_inprocess(cfg, return_server=False):
    train, _ = prepare(cfg)
    fed = make_fed(cfg)
    srv = ServerLogic(cfg, fed)
    ins = srv.sketch_instructions()
    srv.finish_sketch({k: client_sketch(fed, train[k], i["idx"], i["lowest"]) for k, i in ins.items()})
    srv.begin()
    fails = set(map(tuple, cfg.fail))
    for t in range(cfg.T):
        plan = srv.plan_round(t)
        res, failed = {}, set()
        for k, p in plan.items():
            if (t, k) in fails:
                failed.add(k)
                continue
            res[k] = client_fit(fed, train[k], p)
        srv.aggregate_round(t, res, failed)
        if not srv.ok:
            break
    srv.end()
    return (srv.events, srv) if return_server else srv.events


def theta_numpy(server):
    return [[v.detach().float().cpu().numpy() for v in th] for th in server.theta]
