"""Framework-free federated logic for the FL implementation (issue M1). See code/fl/SPEC.md sections 4-5.

RULES (binding, checked by tests/):
- Do NOT change any name, signature, return format or key listed here. Add private helpers (leading underscore) freely.
- Do NOT re-implement what the reference already does. Call it:
    local SGD ............ fedlora.Fed.local          (fedlora.py, frozen, never edit)
    step allocation ...... fedlora.alloc
    world / data split ... fedlora.make_world, fedlora_dc.setup_world, fedlora_dc.apply_depart
    server aggregation ... dc_arms.server_round       (dc_arms.Arm(name) parses the arm)
    eval schedule ........ fedlora_dc.eval_marks
    summary row .......... fedlora_dc.summarize
  The tests compare this module against fedlora_dc.run_ref bit for bit (tolerance 1e-6) on the tiny profile.
- Read reference constants as module attributes at call time (FL.TAU, FL.BATCH, FL.N_TRAIN, ...), never copy them at
  import: profiles.apply_profile and fedlora_dc.setup_world change them.
- No FL-framework import in this file. Framework code lives in flower_apps.py and only calls the functions below.
"""
from dataclasses import dataclass, asdict
import time
import uuid

import numpy as np
import torch

from . import events as EV
from . import profiles  # noqa: F401  (sets sys.path to code/lm and imports the reference modules)
from .profiles import FL, DC, FDC  # noqa: F401

try:                      # stage proof side file (fingerprint + text samples); never affects any number, see proof.py
    from . import proof
except Exception:
    proof = None

BASELINE_ARMS = ("FedAvg-n", "FedNova-clip", "COVER-clip")

# Server (eta_s, beta) per (world, arm): the LM2 tuning (`fedlora.pick("lm2t")`, tuning seeds 100-101), used unchanged in
# LM3-LM6. FedAvg-n is naive: plain step (1.0, 0.0) in every world, never tuned.
TUNED_HP = {
    ("X", "COVER-clip"): (1.0, 0.5), ("X", "FedNova-clip"): (0.3, 0.5),
    ("H", "COVER-clip"): (1.0, 0.5), ("H", "FedNova-clip"): (1.0, 0.5),
    ("S1", "COVER-clip"): (1.0, 0.5), ("S1", "FedNova-clip"): (1.0, 0.5),
}

_POOLS_CACHE = {}
_WORLD_CACHE = {}
_FED_CACHE = {}


def _to_f32_np(tensor):
    return tensor.detach().cpu().float().numpy().copy()


def _from_f32_np(arr, device):
    return torch.from_numpy(np.asarray(arr, dtype=np.float32).copy()).to(device)


def resolve_hp(world, arm):
    """(eta_s, beta) for (world, arm): (1.0, 0.0) for FedAvg-n; TUNED_HP for the others; KeyError if not tuned."""
    if arm == "FedAvg-n":
        return (1.0, 0.0)
    return TUNED_HP[(world, arm)]


@dataclass(frozen=True)
class RunConfig:
    world: str = "X"                  # a key of fedlora_dc.WSPEC: X, H, S1, Q, QX, L
    arm: str = "COVER-clip"           # one of BASELINE_ARMS (M1-M3); DC arms come with M4
    seed: int = 100
    T: int = 40
    lr0: float = 0.2
    decay: float = 20.0
    eval_every: int = 5
    eta_s: float | None = None        # None -> resolve_hp(world, arm)
    beta: float | None = None
    profile: str = "full"             # profiles.PROFILES key
    device: str = "cpu"               # "cpu" or "cuda"
    fail: tuple = ()                  # M3: ((t, k), ...) injected process failures (0-based round t, client k)

    def hp(self):
        """(eta_s, beta), resolved."""
        if self.eta_s is not None and self.beta is not None:
            return (float(self.eta_s), float(self.beta))
        e, b = resolve_hp(self.world, self.arm)
        return (
            float(e if self.eta_s is None else self.eta_s),
            float(b if self.beta is None else self.beta),
        )

    def to_flat(self):
        """dict of str -> int | float | str | bool only (FL run_config / ConfigRecord compatible).
        `fail` is encoded as a string "t:k,t:k" ("" when empty); eta_s/beta are resolved (never None)."""
        eta_s, beta = self.hp()
        d = asdict(self)
        d["seed"] = int(self.seed)
        d["T"] = int(self.T)
        d["lr0"] = float(self.lr0)
        d["decay"] = float(self.decay)
        d["eval_every"] = int(self.eval_every)
        d["eta_s"] = float(eta_s)
        d["beta"] = float(beta)
        d["fail"] = ",".join(f"{int(t)}:{int(k)}" for t, k in self.fail)
        return d

    @staticmethod
    def from_flat(d):
        """Inverse of to_flat: RunConfig.from_flat(c.to_flat()) == c with eta_s/beta resolved."""
        raw_fail = d.get("fail", "")
        if isinstance(raw_fail, str):
            s = raw_fail.strip()
            fail = tuple(tuple(int(p) for p in item.split(":")) for item in s.split(",") if item.strip()) if s else ()
        else:
            fail = tuple((int(t), int(k)) for t, k in raw_fail)
        eta_s = d.get("eta_s")
        beta = d.get("beta")
        cfg = RunConfig(
            world=str(d.get("world", "X")),
            arm=str(d.get("arm", "COVER-clip")),
            seed=int(d.get("seed", 100)),
            T=int(d.get("T", 40)),
            lr0=float(d.get("lr0", 0.2)),
            decay=float(d.get("decay", 20.0)),
            eval_every=int(d.get("eval_every", 5)),
            eta_s=float(eta_s) if eta_s is not None else None,
            beta=float(beta) if beta is not None else None,
            profile=str(d.get("profile", "full")),
            device=str(d.get("device", "cpu")),
            fail=fail,
        )
        if cfg.eta_s is None or cfg.beta is None:
            e, b = cfg.hp()
            cfg = RunConfig(**{**asdict(cfg), "eta_s": e, "beta": b})
        return cfg


# ---------------------------------------------------------------- per-process setup (server and every client)
def prepare(cfg):
    """apply_profile(cfg.profile), setup_world(cfg.world), load the profile's pools and build the world split.
    Returns (train, test): lists of K int arrays (fedlora.make_world output). Cache per process on
    (profile, world, seed); the reference RNG streams must not be consumed twice."""
    profiles.apply_profile(cfg.profile)
    rho, _ = FDC.setup_world(cfg.world)
    key = (cfg.profile, cfg.world, int(cfg.seed))
    if key not in _WORLD_CACHE:
        if cfg.profile not in _POOLS_CACHE:
            _POOLS_CACHE[cfg.profile] = profiles.load_pools(cfg.profile)
        _WORLD_CACHE[key] = FL.make_world(_POOLS_CACHE[cfg.profile], rho, int(cfg.seed))
    return _WORLD_CACHE[key]


def make_fed(cfg):
    """fedlora.Fed(dev=cfg.device, amp=cfg.device.startswith("cuda"), compile_model=False), cached per process and
    device (loading GPT-2 is slow). Call prepare(cfg) first."""
    prepare(cfg)
    if cfg.device not in _FED_CACHE:
        _FED_CACHE[cfg.device] = FL.Fed(dev=cfg.device, amp=cfg.device.startswith("cuda"), compile_model=False)
    return _FED_CACHE[cfg.device]


# ---------------------------------------------------------------- serialization (transport sends numpy arrays)
def pack_blocks(blocks):
    """{layer l: [3 tensors]} or [[3 tensors] x L] -> list of float32 numpy arrays, layers ascending, j = 0,1,2."""
    seq = [blocks[l] for l in sorted(blocks)] if isinstance(blocks, dict) else blocks
    return [_to_f32_np(t) for layer_ts in seq for t in layer_ts]


def unpack_blocks(arrays, layers, device):
    """Inverse of pack_blocks: arrays + the layer indices they cover -> {l: [3 float32 tensors on device]}."""
    layers = list(layers)
    if len(arrays) != 3 * len(layers):
        raise ValueError(f"expected {3 * len(layers)} arrays for {len(layers)} layers, got {len(arrays)}")
    return {
        l: [_from_f32_np(arrays[3 * i + j], device) for j in range(3)]
        for i, l in enumerate(layers)
    }


# ---------------------------------------------------------------- client side (stateless: everything comes in the payload)
def client_sketch(fed, train_k, idx, lowest):
    """Client k's share of the FFA-LoRA A sketch: with B = 0, the gradient of fed.loss(train_k[idx]) w.r.t. the base
    weights W of layers >= lowest, divided by FL.LOSS_SCALE (do NOT multiply by PI[k]; the server does).
    Returns {l: [3 float32 numpy arrays]} for l in lowest..L-1, same order as fed.W[l]."""
    fed.set(fed.zeros())
    Ws = [w for l in range(lowest, FL.L) for w in fed.W[l]]
    for w in Ws:
        w.requires_grad_(True)
    try:
        gs = torch.autograd.grad(fed.loss(fed.ids(train_k[idx])), Ws)
    finally:
        for w in Ws:
            w.requires_grad_(False)
    scale = float(FL.LOSS_SCALE)
    return {
        l: [_to_f32_np(gs[3 * i + j] / scale) for j in range(3)]
        for i, l in enumerate(range(lowest, FL.L))
    }


def client_fit(fed, train_k, payload):
    """One local training job. payload (dict): "seed", "t", "k", "steps", "lowest", "lr", "theta" (pack_blocks of all
    L layers), "A" (pack_blocks of all L layers' A matrices). Sets fed's A and theta, runs fedlora.Fed.local with
    rng = np.random.default_rng([seed, t, k, 7]) and returns
    {"k", "t", "steps", "lowest", "rep": pack_blocks(rep), "raw": pack_blocks(raw)} (rep/raw cover layers lowest..L-1)."""
    seed = int(payload["seed"])
    t = int(payload["t"])
    k = int(payload["k"])
    steps = int(payload["steps"])
    lowest = int(payload["lowest"])
    lr = float(payload["lr"])

    A_dict = unpack_blocks(payload["A"], range(FL.L), fed.dev)
    with torch.no_grad():
        for l in range(FL.L):
            for a, v in zip(fed.A[l], A_dict[l]):
                a.copy_(v)
    theta_dict = unpack_blocks(payload["theta"], range(FL.L), fed.dev)
    theta = [theta_dict[l] for l in range(FL.L)]

    rng = np.random.default_rng([seed, t, k, 7])
    _t0_local = time.time()
    rep, raw = fed.local(theta, train_k, steps, lowest, lr, rng)
    _train_s = float(time.time() - _t0_local)
    return {
        "k": k,
        "t": t,
        "steps": steps,
        "lowest": lowest,
        "rep": pack_blocks(rep),
        "raw": pack_blocks(raw),
        "train_s": _train_s,
    }


# ---------------------------------------------------------------- server side
class ServerLogic:
    """Owns the run: schedule, A sketch, theta / heavy-ball buffer, aggregation, evaluation, events.
    Required public attributes after __init__ (tests read them):
      cfg, arm (dc_arms.Arm), present, drop, frac, U (np arrays (T, K), drawn EXACTLY as fedlora_dc.run_ref draws
      them, departures applied), theta, buf ([l][j] tensors on cfg.device), run_id (str), events (list of dicts)."""

    def __init__(self, cfg, fed, engine="inprocess", run_id=None):
        self._t0 = time.time()
        self.cfg = cfg
        self.fed = fed
        self.engine = engine
        self.run_id = run_id or uuid.uuid4().hex[:12]
        self.events = []
        self.ok = True

        self.train, self.test = prepare(cfg)
        self.arm = DC.Arm(cfg.arm)
        _, depart = FDC.setup_world(cfg.world)
        self._hp = cfg.hp()

        T, K = int(cfg.T), FL.K
        srng = np.random.default_rng(int(cfg.seed))
        present = srng.random((T, K)) < FL.AVAIL
        drop, frac = srng.random((T, K)) < FL.MIDDROP, srng.random((T, K))
        self.present = FDC.apply_depart(present, depart, T)
        self.drop = drop
        self.frac = frac
        self.U = np.random.default_rng([int(cfg.seed), 3]).random((T, K))

        self.theta, self.buf = fed.zeros(), fed.zeros()
        self.tau_eff = float(FL.PI @ FL.TAU)
        self.marks, _ = FDC.eval_marks(T, int(cfg.eval_every))
        self.hist = []
        self.steps_log = np.zeros((T, K), int)
        self.ce0, self.acc0 = None, None
        self._plans = {}

    def sketch_instructions(self):
        """{k: {"idx": int64 array, "lowest": 0}} for every client k = 0..K-1. idx drawn exactly as
        fedlora.Fed.set_sketch draws them: one rng = default_rng([seed, 2]), clients in order 0..K-1,
        rng.choice(len(train[k]), FL.N_SKETCH, replace=False)."""
        rng = np.random.default_rng([int(self.cfg.seed), 2])
        return {
            k: {
                "idx": np.asarray(rng.choice(len(self.train[k]), FL.N_SKETCH, replace=False), dtype=np.int64),
                "lowest": 0,
            }
            for k in range(FL.K)
        }

    def finish_sketch(self, grads):
        """grads: {k: client_sketch output} for all K clients. Sum PI[k] * G_k in client order 0..K-1 (fp32), then
        A <- top-R left singular vectors, exactly as fedlora.Fed.set_sketch; write A into the server's fed."""
        G = [[torch.zeros_like(w, dtype=torch.float32) for w in self.fed.W[l]] for l in range(FL.L)]
        for k in range(FL.K):
            gk = grads[k]
            w_pi = float(FL.PI[k])
            for l, arrs in gk.items():
                for j in range(3):
                    G[l][j].add_(_from_f32_np(arrs[j], self.fed.dev), alpha=w_pi)
        with torch.no_grad():
            for l in range(FL.L):
                for a, g in zip(self.fed.A[l], G[l]):
                    U, _, _ = torch.linalg.svd(g.float(), full_matrices=False)
                    a.copy_(U[:, :FL.R].T)

    def A_arrays(self):
        """pack_blocks of the current A matrices (all L layers), for client payloads."""
        return pack_blocks(self.fed.A)

    def begin(self):
        """Evaluate theta = 0 (base_eval), build, store and return the run_start event. Call after finish_sketch."""
        self.ce0, self.acc0 = self.fed.evaluate(self.theta, self.test)
        ev = {
            "schema": EV.SCHEMA,
            "type": "run_start",
            "run_id": self.run_id,
            "time": float(time.time()),
            "config": {
                "world": str(self.cfg.world),
                "arm": str(self.cfg.arm),
                "seed": int(self.cfg.seed),
                "T": int(self.cfg.T),
                "lr0": float(self.cfg.lr0),
                "decay": float(self.cfg.decay),
                "eval_every": int(self.cfg.eval_every),
                "hp": [float(self._hp[0]), float(self._hp[1])],
                "profile": str(self.cfg.profile),
                "device": str(self.cfg.device),
                "engine": str(self.engine),
            },
            "clients": [
                {
                    "cid": int(k),
                    "domain": str(FL.DOMAINS[k]),
                    "n_train": int(FL.N_TRAIN[k]),
                    "tau": int(FL.TAU[k]),
                    "lowest": int(FL.LOWEST[k]),
                    "avail": float(FL.AVAIL[k]),
                    "middrop": float(FL.MIDDROP[k]),
                }
                for k in range(FL.K)
            ],
            "base_eval": {
                "ce": [float(x) for x in self.ce0],
                "acc": [float(x) for x in self.acc0],
            },
        }
        self.events.append(ev)
        if proof:
            proof.on_eval(self, 0)
        return ev

    def _plan_meta(self, t):
        meta = {}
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
            meta[k] = (int(steps), int(low), crashed)
        return meta

    def plan_round(self, t):
        """{k: payload for client_fit} for the clients that should train in round t (0-based), in the reference's
        order and rules: present, alloc(arm.alloc_arm, k, t, U) steps > 0, a scheduled crash trains
        int(frac * steps) steps, crashed clients are not asked when that is 0 or the arm is FedAvg-n.
        lr = lr0 / (1 + t / decay). Payload keys as in client_fit, plus "crashed" (bool)."""
        meta = self._plan_meta(t)
        self._plans[t] = meta
        if not meta:
            return {}
        lr = float(self.cfg.lr0 / (1.0 + t / self.cfg.decay))
        theta_arrs = pack_blocks(self.theta)
        A_arrs = self.A_arrays()
        return {
            k: {
                "seed": int(self.cfg.seed),
                "t": int(t),
                "k": int(k),
                "steps": steps,
                "lowest": low,
                "lr": lr,
                "theta": theta_arrs,
                "A": A_arrs,
                "crashed": crashed,
            }
            for k, (steps, low, crashed) in meta.items()
        }

    def aggregate_round(self, t, results, failed=()):
        """results: {k: client_fit output} from the clients that answered; failed: client ids whose job failed
        (treated as absent). Runs dc_arms.server_round under torch.no_grad, evaluates on the eval marks, appends and
        returns the round event (events.py). A non-finite eval ends the run: record it, return the event, and
        end() reports ok = False."""
        wall0 = time.time()
        meta = self._plans.get(t)
        if meta is None:
            meta = self._plan_meta(t)
        failed_set = set(failed)

        reps, raws, report_norms = {}, {}, {}
        for k in sorted(results):
            if k in failed_set:
                continue
            r = results[k]
            low = int(r["lowest"])
            layers = range(low, FL.L)
            reps[k] = unpack_blocks(r["rep"], layers, self.fed.dev)
            raws[k] = unpack_blocks(r["raw"], layers, self.fed.dev)
            self.steps_log[t, k] = int(r["steps"])
            sq = sum(float(np.sum(np.asarray(a, dtype=np.float64) ** 2)) for a in r["rep"])
            report_norms[k] = float(sq ** 0.5)

        lr = float(self.cfg.lr0 / (1.0 + t / self.cfg.decay))
        with torch.no_grad():
            DC.server_round(self.arm, None, self.theta, self.buf, reps, {}, {}, lr, t, self._hp, self.tau_eff, raws=raws)

        reporters_per_block = [sum(1 for k in reps if l in reps[k]) for l in range(FL.L)]
        theta_sq = sum(float((v.float() ** 2).sum().item()) for th in self.theta for v in th)
        theta_norm = float(theta_sq ** 0.5)

        eval_obj = None
        if (t + 1) in self.marks:
            ce, acc = self.fed.evaluate(self.theta, self.test)
            if not np.all(np.isfinite(ce)):
                self.ok = False
            else:
                self.hist.append((t, ce, acc))
                ce_arr = np.asarray(ce, dtype=float)
                eval_obj = {
                    "ce": [float(x) for x in ce],
                    "acc": [float(x) for x in acc],
                    "xent": float(ce_arr.mean()),
                    "worst": float(ce_arr.max()),
                    "weak": float(ce_arr[3:].mean()),
                }

        # ---- M6: influence ledger (SPEC §6.1) ----------------------------------------
        # Reconstruct per-block contributions for the reporters.
        _reporters = sorted(reps.keys())
        _ledger = {}   # k -> {weight, clip, share}
        if _reporters:
            # Per-block: gather weights and clip factors
            # blocks covered: union of [lowest_k .. L-1] for each reporter k
            _all_blocks = sorted({l for k in _reporters for l in range(int(results[k]["lowest"]), FL.L)})
            # For each reporter k: w_kl and c_kl lists (one entry per block l where k participates)
            _w_kl = {k: [] for k in _reporters}
            _c_kl = {k: [] for k in _reporters}
            # C[k][l] = w_{k,l} * contribution_vector (numpy float64 flat)
            _C = {k: {} for k in _reporters}

            for l in _all_blocks:
                # clients that report block l
                _ks_l = [k for k in _reporters if l in reps[k]]
                if not _ks_l:
                    continue
                if self.arm.naive:
                    # FedAvg-n: n-weighted raw deltas
                    _w = FL.N_FRAC[_ks_l] / FL.N_FRAC[_ks_l].sum()
                    # Clip factors are 1.0 for FedAvg-n
                    _cf = [1.0] * len(_ks_l)
                    # contribution uses raw tensors
                    _ys_l = [raws[k][l] for k in _ks_l]
                else:
                    # COVER-clip / FedNova-clip: PI-weighted, possibly clipped
                    _w = FL.PI[_ks_l] / FL.PI[_ks_l].sum()
                    _orig_l = [reps[k][l] for k in _ks_l]
                    if self.arm.clip:
                        _clipped_l = FL.clip_reports(_orig_l)
                    else:
                        _clipped_l = _orig_l
                    # clip factor = clipped_norm / orig_norm, capped at 1
                    _cf = []
                    for _a, _b in zip(_orig_l, _clipped_l):
                        _n_a = float(sum((v.double() ** 2).sum() for v in _a)) ** 0.5
                        _n_b = float(sum((v.double() ** 2).sum() for v in _b)) ** 0.5
                        _cf.append((_n_b / _n_a) if _n_a > 0 else 1.0)
                    _ys_l = _clipped_l

                for _i, _k in enumerate(_ks_l):
                    _w_kl[_k].append(float(_w[_i]))
                    _c_kl[_k].append(min(1.0, float(_cf[_i])))
                    # contribution vector: w_{k,l} * y_{k,l} flattened to float64
                    _C[_k][l] = float(_w[_i]) * np.concatenate(
                        [v.detach().double().cpu().numpy().ravel() for v in _ys_l[_i]]
                    )

            # aggregate delta per block
            _delta = {}
            for l in _all_blocks:
                _parts = [_C[k][l] for k in _reporters if l in _C[k]]
                if _parts:
                    _delta[l] = sum(_parts)

            # ||Delta||^2
            _nrm2 = sum(float(d @ d) for d in _delta.values())

            for _k in _reporters:
                _weight = float(np.mean(_w_kl[_k])) if _w_kl[_k] else 0.0
                _clip = float(np.min(_c_kl[_k])) if _c_kl[_k] else 1.0
                if _nrm2 > 0:
                    _share = sum(float(_C[_k][l] @ _delta[l]) for l in _C[_k]) / _nrm2
                else:
                    _share = None
                _ledger[_k] = {"weight": _weight, "clip": _clip, "share": _share}

        # ---- M6: cost fields ---------------------------------------------------------
        # down_bytes: whole model (all L layers, 3 tensors each), float32 = 4 bytes
        _down_bytes = 4 * sum(v.numel() for th in self.theta for v in th)
        # up_bytes per reporter: float32 tensors from lowest..L-1
        _up_bytes = {}
        for _k in _reporters:
            _low_k = int(results[_k]["lowest"])
            _up_bytes[_k] = 4 * sum(v.numel() for l in range(_low_k, FL.L) for v in self.theta[l])

        clients_ev = []
        for k in range(FL.K):
            if not self.present[t, k]:
                clients_ev.append({"cid": k, "status": "absent", "steps": 0, "lowest": None, "report_norm": None,
                                   "influence": None, "up_bytes": None, "train_s": None})
            elif k not in meta:
                clients_ev.append({"cid": k, "status": "skipped", "steps": 0, "lowest": None, "report_norm": None,
                                   "influence": None, "up_bytes": None, "train_s": None})
            elif k in reps:
                _c_ev = {
                    "cid": k,
                    "status": "crashed" if meta[k][2] else "ok",
                    "steps": int(results[k]["steps"]),
                    "lowest": int(results[k]["lowest"]),
                    "report_norm": report_norms[k],
                    "influence": _ledger.get(k),
                    "up_bytes": _up_bytes.get(k),
                }
                if results[k].get("train_s") is not None:
                    _c_ev["train_s"] = float(results[k]["train_s"])
                clients_ev.append(_c_ev)
            else:
                clients_ev.append({"cid": k, "status": "failed", "steps": 0, "lowest": None, "report_norm": None,
                                   "influence": None, "up_bytes": None, "train_s": None})

        ev = {
            "schema": EV.SCHEMA,
            "type": "round",
            "run_id": self.run_id,
            "round": t + 1,
            "lr": lr,
            "clients": clients_ev,
            "reporters_per_block": reporters_per_block,
            "theta_norm": theta_norm,
            "eval": eval_obj,
            "wall_s": float(time.time() - wall0),
            "down_bytes": _down_bytes,
        }
        self.events.append(ev)
        if proof and eval_obj is not None:
            proof.on_eval(self, t + 1)
        return ev

    def end(self):
        """Build, store and return the run_end event; summary = fedlora_dc.summarize(...) row (plain deployment)."""
        secs = float(time.time() - self._t0)
        if self.ok and self.hist:
            summary = FDC.summarize(
                self.cfg.world, self.cfg.arm, int(self.cfg.seed), self._hp, int(self.cfg.T),
                float(self.cfg.lr0), float(self.cfg.decay), "all", self.hist, self.ce0, self.acc0,
                self.steps_log, secs, {},
            )
        else:
            summary = FDC.failed(self.cfg.world, self.cfg.arm, int(self.cfg.seed), self._hp)
        ev = {
            "schema": EV.SCHEMA,
            "type": "run_end",
            "run_id": self.run_id,
            "ok": bool(self.ok),
            "summary": summary,
        }
        self.events.append(ev)
        return ev


def _run_client_job(fed, train_k, payload, fail_set):
    if (int(payload["t"]), int(payload["k"])) in fail_set:
        raise RuntimeError(f"injected failure (t={payload['t']}, k={payload['k']})")
    return client_fit(fed, train_k, payload)


def simulate_inprocess(cfg, return_server=False):
    """The whole run in one process, no FL framework: prepare, make_fed, ServerLogic, sketch (client_sketch for each k),
    begin, T x (plan_round -> client_fit per client -> aggregate_round), end. Injected failures cfg.fail: the job of
    (t, k) raises before training and the server sees k in `failed`. Returns the event list, or
    (events, server) when return_server is True (the ServerLogic after end())."""
    train, _ = prepare(cfg)
    fed = make_fed(cfg)
    srv = ServerLogic(cfg, fed, engine="inprocess")
    ins = srv.sketch_instructions()
    grads = {k: client_sketch(fed, train[k], ins[k]["idx"], ins[k]["lowest"]) for k in range(FL.K)}
    srv.finish_sketch(grads)
    srv.begin()
    fail_set = set(cfg.fail)
    for t in range(int(cfg.T)):
        plan = srv.plan_round(t)
        results, failed = {}, set()
        for k, payload in plan.items():
            try:
                results[k] = _run_client_job(fed, train[k], payload, fail_set)
            except Exception:
                failed.add(k)
        srv.aggregate_round(t, results, failed)
        if not srv.ok:
            break
    srv.end()
    return (srv.events, srv) if return_server else srv.events


def theta_numpy(server):
    """server.theta as [[3 float32 numpy arrays] x L] (tests compare it with the reference)."""
    return [[_to_f32_np(v) for v in th] for th in server.theta]


__all__ = ["BASELINE_ARMS", "TUNED_HP", "resolve_hp", "RunConfig", "prepare", "make_fed", "pack_blocks",
           "unpack_blocks", "client_sketch", "client_fit", "ServerLogic", "simulate_inprocess", "theta_numpy", "asdict"]
