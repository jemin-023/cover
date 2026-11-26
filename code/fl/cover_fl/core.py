"""Framework-free federated logic for the Flower implementation (issue M1). See code/fl/SPEC.md sections 4-5.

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
- No Flower import in this file. Flower code lives in flower_apps.py and only calls the functions below.
"""
from dataclasses import dataclass, asdict

import numpy as np
import torch

from . import profiles  # noqa: F401  (sets sys.path to code/lm and imports the reference modules)
from .profiles import FL, DC, FDC  # noqa: F401

BASELINE_ARMS = ("FedAvg-n", "FedNova-clip", "COVER-clip")

# Server (eta_s, beta) per (world, arm): the LM2 tuning (`fedlora.pick("lm2t")`, tuning seeds 100-101), used unchanged in
# LM3-LM6. FedAvg-n is naive: plain step (1.0, 0.0) in every world, never tuned.
TUNED_HP = {
    ("X", "COVER-clip"): (1.0, 0.5), ("X", "FedNova-clip"): (0.3, 0.5),
    ("H", "COVER-clip"): (1.0, 0.5), ("H", "FedNova-clip"): (1.0, 0.5),
    ("S1", "COVER-clip"): (1.0, 0.5), ("S1", "FedNova-clip"): (1.0, 0.5),
}


def resolve_hp(world, arm):
    """(eta_s, beta) for (world, arm): (1.0, 0.0) for FedAvg-n; TUNED_HP for the others; KeyError if not tuned."""
    raise NotImplementedError("M1")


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
        raise NotImplementedError("M1")

    def to_flat(self):
        """dict of str -> int | float | str | bool only (Flower run_config / ConfigRecord compatible).
        `fail` is encoded as a string "t:k,t:k" ("" when empty); eta_s/beta are resolved (never None)."""
        raise NotImplementedError("M1")

    @staticmethod
    def from_flat(d):
        """Inverse of to_flat: RunConfig.from_flat(c.to_flat()) == c with eta_s/beta resolved."""
        raise NotImplementedError("M1")


# ---------------------------------------------------------------- per-process setup (server and every client)
def prepare(cfg):
    """apply_profile(cfg.profile), setup_world(cfg.world), load the profile's pools and build the world split.
    Returns (train, test): lists of K int arrays (fedlora.make_world output). Cache per process on
    (profile, world, seed); the reference RNG streams must not be consumed twice."""
    raise NotImplementedError("M1")


def make_fed(cfg):
    """fedlora.Fed(dev=cfg.device, amp=cfg.device.startswith("cuda"), compile_model=False), cached per process and
    device (loading GPT-2 is slow). Call prepare(cfg) first."""
    raise NotImplementedError("M1")


# ---------------------------------------------------------------- serialization (Flower sends numpy arrays)
def pack_blocks(blocks):
    """{layer l: [3 tensors]} or [[3 tensors] x L] -> list of float32 numpy arrays, layers ascending, j = 0,1,2."""
    raise NotImplementedError("M1")


def unpack_blocks(arrays, layers, device):
    """Inverse of pack_blocks: arrays + the layer indices they cover -> {l: [3 float32 tensors on device]}."""
    raise NotImplementedError("M1")


# ---------------------------------------------------------------- client side (stateless: everything comes in the payload)
def client_sketch(fed, train_k, idx, lowest):
    """Client k's share of the FFA-LoRA A sketch: with B = 0, the gradient of fed.loss(train_k[idx]) w.r.t. the base
    weights W of layers >= lowest, divided by FL.LOSS_SCALE (do NOT multiply by PI[k]; the server does).
    Returns {l: [3 float32 numpy arrays]} for l in lowest..L-1, same order as fed.W[l]."""
    raise NotImplementedError("M1")


def client_fit(fed, train_k, payload):
    """One local training job. payload (dict): "seed", "t", "k", "steps", "lowest", "lr", "theta" (pack_blocks of all
    L layers), "A" (pack_blocks of all L layers' A matrices). Sets fed's A and theta, runs fedlora.Fed.local with
    rng = np.random.default_rng([seed, t, k, 7]) and returns
    {"k", "t", "steps", "lowest", "rep": pack_blocks(rep), "raw": pack_blocks(raw)} (rep/raw cover layers lowest..L-1)."""
    raise NotImplementedError("M1")


# ---------------------------------------------------------------- server side
class ServerLogic:
    """Owns the run: schedule, A sketch, theta / heavy-ball buffer, aggregation, evaluation, events.
    Required public attributes after __init__ (tests read them):
      cfg, arm (dc_arms.Arm), present, drop, frac, U (np arrays (T, K), drawn EXACTLY as fedlora_dc.run_ref draws
      them, departures applied), theta, buf ([l][j] tensors on cfg.device), run_id (str), events (list of dicts)."""

    def __init__(self, cfg, fed, engine="inprocess", run_id=None):
        raise NotImplementedError("M1")

    def sketch_instructions(self):
        """{k: {"idx": int64 array, "lowest": 0}} for every client k = 0..K-1. idx drawn exactly as
        fedlora.Fed.set_sketch draws them: one rng = default_rng([seed, 2]), clients in order 0..K-1,
        rng.choice(len(train[k]), FL.N_SKETCH, replace=False)."""
        raise NotImplementedError("M1")

    def finish_sketch(self, grads):
        """grads: {k: client_sketch output} for all K clients. Sum PI[k] * G_k in client order 0..K-1 (fp32), then
        A <- top-R left singular vectors, exactly as fedlora.Fed.set_sketch; write A into the server's fed."""
        raise NotImplementedError("M1")

    def A_arrays(self):
        """pack_blocks of the current A matrices (all L layers), for client payloads."""
        raise NotImplementedError("M1")

    def begin(self):
        """Evaluate theta = 0 (base_eval), build, store and return the run_start event. Call after finish_sketch."""
        raise NotImplementedError("M1")

    def plan_round(self, t):
        """{k: payload for client_fit} for the clients that should train in round t (0-based), in the reference's
        order and rules: present, alloc(arm.alloc_arm, k, t, U) steps > 0, a scheduled crash trains
        int(frac * steps) steps, crashed clients are not asked when that is 0 or the arm is FedAvg-n.
        lr = lr0 / (1 + t / decay). Payload keys as in client_fit, plus "crashed" (bool)."""
        raise NotImplementedError("M1")

    def aggregate_round(self, t, results, failed=()):
        """results: {k: client_fit output} from the clients that answered; failed: client ids whose job failed
        (treated as absent). Runs dc_arms.server_round under torch.no_grad, evaluates on the eval marks, appends and
        returns the round event (events.py). A non-finite eval ends the run: record it, return the event, and
        end() reports ok = False."""
        raise NotImplementedError("M1")

    def end(self):
        """Build, store and return the run_end event; summary = fedlora_dc.summarize(...) row (plain deployment)."""
        raise NotImplementedError("M1")


def simulate_inprocess(cfg, return_server=False):
    """The whole run in one process, no Flower: prepare, make_fed, ServerLogic, sketch (client_sketch for each k),
    begin, T x (plan_round -> client_fit per client -> aggregate_round), end. Injected failures cfg.fail: the job of
    (t, k) raises before training and the server sees k in `failed`. Returns the event list, or
    (events, server) when return_server is True (the ServerLogic after end())."""
    raise NotImplementedError("M1")


def theta_numpy(server):
    """server.theta as [[3 float32 numpy arrays] x L] (tests compare it with the reference)."""
    raise NotImplementedError("M1")


__all__ = ["BASELINE_ARMS", "TUNED_HP", "resolve_hp", "RunConfig", "prepare", "make_fed", "pack_blocks",
           "unpack_blocks", "client_sketch", "client_fit", "ServerLogic", "simulate_inprocess", "theta_numpy", "asdict"]
