"""Federated FFA-LoRA on GPT-2 small (124M): COVER vs top-only FedNova, at the scale the problem statement names.

Mirrors the small-net protocol (code/harness.py, smallnet.e6b) on a real LM:
  5 clients, data 2000/800/600/400/200 blocks of 128 tokens, local-step budgets 40/20/10/4/2, availability
  1/.9/.8/.6/.5, mid-round crashes 0/5/10/30/30 % (a crashed client still reports its partial work, except FedAvg).
  Clients 3 and 4 are weak: top-only arms train (and backprop through) only the top TOP_K of 12 layers.
Adapters: PEFT LoRA r=8 on c_attn, attn.c_proj, mlp.c_proj of every layer (36 adapters). FFA-LoRA: A frozen at the
  top-r left singular vectors (input space) of the pi-weighted base-weight gradient on a sketch batch, B trained
  from 0. A block = the three B matrices of one layer. Local solver: plain SGD (E15: Adam erases update magnitudes).
Server: per block, FedNova-uniform mean of y = (theta - B)/(lr * steps run) over the clients that trained it, then a
  heavy-ball step (eta_s, beta) tuned per (world, arm) on held-out seeds.
Worlds: rho = fraction of each client's train/test data drawn from its own domain (rest from the 5-domain mixture).
  X rho=1 (client k = domain k: news, wiki, dialog, legal, code), H rho=0.5, S1 rho=0 (IID).
Metric: per-client held-out next-token cross-entropy (nats/token), mean of the last 4 evals; F_pi = uniform mean.

CLI (run from the project root with .venv-lm/bin/python):
  code/lm/fedlora.py bench                      step cost: top-only vs full depth (wall clock + analytic MACs)
  code/lm/fedlora.py tau --worlds X H S1 --seeds 100 101
  code/lm/fedlora.py pilot --lr0 0.3 1 3 ...    local-lr pilot on FedNova, world X, tuning seed 100
  code/lm/fedlora.py run --stage tune|eval --arms ... --worlds ... --seeds ... --tag NAME [--workers N]
Arms: FedNova, COVER, top-same, FedAvg-n, COVER-ckpt (weak clients: floor(C_RATIO_CKPT*s+u) full-depth steps with
  activation checkpointing); suffix "-clip" caps reports (clip_reports). --sketch reach: weak clients sketch only the
  layers they reach (LM2). Step costs measured: code/lm/bench_cost.py.
"""
import os
import sys
import json
import time
import argparse
import functools
import subprocess
import numpy as np
import torch
import torch.nn.functional as F
import torch.utils.checkpoint

HERE = os.path.dirname(os.path.abspath(__file__))
DATA = os.path.join(HERE, "data")
RES = os.path.abspath(os.path.join(HERE, "..", "results", "lm"))

K, L, R, SEQ, BATCH = 5, 12, 8, 128, 8
DOMAINS = ["news", "wiki", "dialog", "legal", "code"]
N_TRAIN = np.array([2000, 800, 600, 400, 200])
N_FRAC = N_TRAIN / N_TRAIN.sum()
TAU = np.array([40, 20, 10, 4, 2])
TOP_K = 2
LOWEST = [0, 0, 0, L - TOP_K, L - TOP_K]
AVAIL = np.array([1.0, 0.9, 0.8, 0.6, 0.5])
MIDDROP = np.array([0.0, 0.05, 0.1, 0.3, 0.3])
PI = np.full(K, 1 / K)
N_TEST, N_SKETCH, EVAL_BS = 200, 8, 16
WORLDS = {"X": 1.0, "H": 0.5, "S1": 0.0}
MOM_GRID = [(1.0, 0.0), (0.3, 0.5), (1.0, 0.5), (0.1, 0.9)]   # (eta_s, beta): subset of harness.MOM_GRID
TUNE_SEEDS = (100, 101)
CFG = dict(T=40, lr0=0.2, decay=20.0, eval_every=5)      # fixed by the FedNova-only pilot on seed 100 (WORKLOG LM1)


def macs_per_token(full, seq=SEQ, d=768, vocab=50257, k=TOP_K):
    """Analytic multiply-accumulates per token for one training step (frozen W, LoRA B grads)."""
    lin = 12 * d * d
    fwd_layer = lin + 2 * seq * d + R * (3 * d + d + d + d + d + 4 * d)       # + LoRA A and B paths
    bwd_layer = lin + 4 * seq * d + 2 * R * (3 * d + d + d + d + d + 4 * d)   # input grads + B grads
    fwd = L * fwd_layer + d * vocab
    return fwd + d * vocab + (L if full else k) * bwd_layer


C_RATIO_MACS = macs_per_token(False) / macs_per_token(True)
# top-only / checkpointed-full-depth executed FLOPs, measured by bench_cost.py (FlopCounterMode, batch 8 x 128, T4;
# results/lm/bench_cost.jsonl). The "COVER-ckpt" arm runs floor(C_RATIO_CKPT * s + u) checkpointed full-depth steps.
C_RATIO_CKPT = 0.521
# Training autocast: bf16 by default (RTX 4050); FEDLORA_AMP=fp16 on GPUs without bf16 (Kaggle T4), with a fixed loss
# scale. Paired comparisons are only made between runs on the same hardware and precision.
AMP_DTYPE = {"bf16": torch.bfloat16, "fp16": torch.float16}[os.environ.get("FEDLORA_AMP", "bf16")]
LOSS_SCALE = 1024.0 if AMP_DTYPE == torch.float16 else 1.0


# ---------------------------------------------------------------- data
def load_pools():
    return {d: (np.load(os.path.join(DATA, f"{d}_train.npy")), np.load(os.path.join(DATA, f"{d}_test.npy")))
            for d in DOMAINS}


def make_world(pools, rho, seed):
    """Disjoint train blocks across clients; client k's train and test are rho own-domain + (1-rho) mixture."""
    rng = np.random.default_rng([seed, 1])
    perm = {d: rng.permutation(len(pools[d][0])) for d in DOMAINS}
    ptr = dict.fromkeys(DOMAINS, 0)

    def split(n):                              # n blocks spread evenly over the 5 domains, random remainder
        c = np.full(K, n // K)
        c[rng.permutation(K)[: n % K]] += 1
        return c

    def take(d, n):
        i = perm[d][ptr[d]: ptr[d] + n]
        ptr[d] += n
        assert len(i) == n, f"domain {d} pool exhausted"
        return pools[d][0][i]

    train, test = [], []
    for k in range(K):
        n_own = int(round(rho * N_TRAIN[k]))
        mix = split(N_TRAIN[k] - n_own)
        train.append(np.concatenate([take(DOMAINS[k], n_own)] + [take(DOMAINS[j], mix[j]) for j in range(K)]))
        t_own = int(round(rho * N_TEST))
        tm = split(N_TEST - t_own)
        te = [pools[DOMAINS[k]][1][rng.choice(len(pools[DOMAINS[k]][1]), t_own, replace=False)]]
        te += [pools[DOMAINS[j]][1][rng.choice(len(pools[DOMAINS[j]][1]), tm[j], replace=False)] for j in range(K)]
        test.append(np.concatenate(te))
    return train, test


# ---------------------------------------------------------------- model
class Fed:
    def __init__(self, dev="cuda", amp=True, compile_model=True):
        from transformers import GPT2LMHeadModel
        from peft import LoraConfig, get_peft_model
        torch.backends.cuda.matmul.allow_tf32 = True
        torch.backends.cudnn.allow_tf32 = True
        self.dev, self.amp = dev, amp
        base = GPT2LMHeadModel.from_pretrained("gpt2").to(dev)
        base.requires_grad_(False)
        cfg = LoraConfig(r=R, lora_alpha=R, target_modules=["c_attn", "c_proj"], fan_in_fan_out=True,
                         lora_dropout=0.0)
        self.model = get_peft_model(base, cfg)
        self.model.eval()                      # no dropout: identical forward for every arm
        self.A, self.B, self.W = [[] for _ in range(L)], [[] for _ in range(L)], [[] for _ in range(L)]
        for name, mod in self.model.named_modules():
            if isinstance(getattr(mod, "lora_A", None), torch.nn.ModuleDict) and "default" in mod.lora_A:
                l = int(name.split(".h.")[1].split(".")[0])
                self.A[l].append(mod.lora_A["default"].weight)
                self.B[l].append(mod.lora_B["default"].weight)
                self.W[l].append(mod.base_layer.weight)
        for p in self.model.parameters():
            p.requires_grad_(False)
        assert all(len(b) == 3 for b in self.B), [len(b) for b in self.B]
        self.D = [sum(b.numel() for b in self.B[l]) for l in range(L)]
        # ~1.6x faster steps; one recompile per requires_grad pattern. FEDLORA_COMPILE=0 on torch 2.11 (Kaggle), whose
        # guards reuse a graph compiled under another requires_grad pattern ("differentiated tensor not used").
        if compile_model and os.environ.get("FEDLORA_COMPILE", "1") == "1":
            self.model = torch.compile(self.model)

    def ids(self, a):
        return torch.from_numpy(a.astype(np.int64)).to(self.dev)

    def loss(self, ids):
        """Training loss, multiplied by LOSS_SCALE (1 for bf16; fixed 1024 for fp16 on GPUs without bf16, e.g. T4).
        Every caller divides the gradients by LOSS_SCALE."""
        with torch.autocast("cuda", dtype=AMP_DTYPE, enabled=self.amp):
            logits = self.model(input_ids=ids).logits
        ce = F.cross_entropy(logits[:, :-1].float().reshape(-1, logits.size(-1)), ids[:, 1:].reshape(-1))
        return ce * LOSS_SCALE

    def zeros(self):
        return [[torch.zeros_like(b) for b in self.B[l]] for l in range(L)]

    def set(self, theta):
        with torch.no_grad():
            for l in range(L):
                for b, v in zip(self.B[l], theta[l]):
                    b.copy_(v)

    def set_sketch(self, train, rng, reach=False):
        """A <- top-R input-space singular vectors of the pi-weighted base-weight gradient (B = 0).
        reach=False (LM1): every client contributes a full-depth gradient. reach=True: a weak client contributes only
        the layers it can backprop to (>= LOWEST[k]), so lower-layer bases come from the strong clients alone."""
        self.set(self.zeros())
        G = [[torch.zeros_like(w) for w in self.W[l]] for l in range(L)]
        for k in range(K):
            idx = rng.choice(len(train[k]), N_SKETCH, replace=False)
            lo = LOWEST[k] if reach else 0
            Ws = [w for l in range(lo, L) for w in self.W[l]]
            for w in Ws:
                w.requires_grad_(True)
            gs = iter(torch.autograd.grad(self.loss(self.ids(train[k][idx])), Ws))
            for w in Ws:
                w.requires_grad_(False)
            for l in range(lo, L):
                for g in G[l]:
                    g.add_(next(gs), alpha=PI[k] / LOSS_SCALE)
        it = iter([g for l in range(L) for g in G[l]])
        with torch.no_grad():
            for l in range(L):
                for a in self.A[l]:
                    U, _, _ = torch.linalg.svd(next(it).float(), full_matrices=False)    # G is (in, out)
                    a.copy_(U[:, :R].T)

    def grads(self, theta, data, idx, lowest):
        """B-gradients of the layers >= lowest on one minibatch at theta."""
        self.set(theta)
        tr = [b for l in range(lowest, L) for b in self.B[l]]
        for b in tr:
            b.requires_grad_(True)
        gs = torch.autograd.grad(self.loss(self.ids(data[idx])), tr)
        for b in tr:
            b.requires_grad_(False)
        return [g / LOSS_SCALE for g in gs]

    def local(self, theta, data, steps, lowest, lr, rng, ckpt=False):
        """Plain SGD on the B blocks of layers >= lowest. Nothing below `lowest` requires grad, so autograd neither
        stores those activations nor backpropagates through them. ckpt: activation checkpointing of every block
        (the memory-bound device's full-depth step). Returns FedNova reports y and raw deltas."""
        self.set(theta)
        tr = [b for l in range(lowest, L) for b in self.B[l]]
        for b in tr:
            b.requires_grad_(True)
        set_checkpointing(self, ckpt)
        for _ in range(steps):
            idx = rng.integers(0, len(data), BATCH)
            gs = torch.autograd.grad(self.loss(self.ids(data[idx])), tr)
            with torch.no_grad():
                for b, g in zip(tr, gs):
                    b.sub_(g, alpha=lr / LOSS_SCALE)
        set_checkpointing(self, False)
        for b in tr:
            b.requires_grad_(False)
        raw = {l: [b.detach() - v for b, v in zip(self.B[l], theta[l])] for l in range(lowest, L)}
        rep = {l: [-d / (lr * steps) for d in raw[l]] for l in raw}
        return rep, raw

    @torch.no_grad()
    def evaluate(self, theta, test):
        """Per-client mean next-token cross-entropy (nats/token) and top-1 accuracy, fp32/TF32."""
        self.set(theta)
        ce, acc = [], []
        for k in range(K):
            tot, hit, n = 0.0, 0, 0
            for i in range(0, len(test[k]), EVAL_BS):
                ids = self.ids(test[k][i: i + EVAL_BS])
                lg = self.model(input_ids=ids).logits[:, :-1].float()
                tgt = ids[:, 1:]
                tot += F.cross_entropy(lg.reshape(-1, lg.size(-1)), tgt.reshape(-1), reduction="sum").item()
                hit += (lg.argmax(-1) == tgt).sum().item()
                n += tgt.numel()
            ce.append(tot / n)
            acc.append(hit / n)
        return ce, acc


def _ckpt_forward(f, *a, **kw):
    return torch.utils.checkpoint.checkpoint(f, *a, use_reentrant=False, **kw)


def set_checkpointing(fed, on):
    """Wrap (or unwrap) every GPT-2 block's forward in non-reentrant activation checkpointing."""
    for blk in getattr(fed.model, "_orig_mod", fed.model).base_model.model.transformer.h:
        if on and "_plain_forward" not in blk.__dict__:
            blk._plain_forward = blk.forward
            blk.forward = functools.partial(_ckpt_forward, blk._plain_forward)
        elif not on and "_plain_forward" in blk.__dict__:
            blk.forward = blk._plain_forward
            del blk._plain_forward


# ---------------------------------------------------------------- federated loop
CLIP_KAPPA = 2.0              # "-clip" arms: each client's per-block report norm is capped at KAPPA x the median


def clip_reports(ys):
    """Cap each reporter's block report y_k (list of 3 tensors) at CLIP_KAPPA x the median report norm of the block's
    reporters, keeping its direction. Guards the server against amplified short-run reports (LM1 smoke test)."""
    norms = [float(sum((v.float() ** 2).sum() for v in y)) ** 0.5 for y in ys]
    cap = CLIP_KAPPA * float(np.median(norms))
    return [[v * min(1.0, cap / max(n, 1e-30)) for v in y] for y, n in zip(ys, norms)]


def alloc(arm, k, t, U):
    """(steps, lowest layer) for client k in round t. Weak clients' equal-compute budget uses stochastic rounding
    floor(c*s + u), u ~ U(0,1) shared by every arm, so expected cost equals top-only's exactly."""
    arm = arm.removesuffix("-clip")
    s, low = int(TAU[k]), LOWEST[k]
    if low == 0 or arm in ("FedNova", "FedAvg-n"):
        return s, low
    if arm == "COVER-ckpt":
        return int(C_RATIO_CKPT * s + U[t, k]), 0
    eq = int(C_RATIO * s + U[t, k])
    return {"COVER": (eq, 0), "top-same": (eq, low), "NoWeak": (0, low), "full-same": (s, 0)}[arm]


def run(fed, pools, world, arm, seed, hp, T, lr0, decay, eval_every=5, keep_theta=False, dense_eval=False,
        sketch="all"):
    t0 = time.time()
    train, test = make_world(pools, WORLDS[world], seed)
    fed.set_sketch(train, np.random.default_rng([seed, 2]), reach=sketch == "reach")
    srng = np.random.default_rng(seed)
    present = srng.random((T, K)) < AVAIL
    drop, frac = srng.random((T, K)) < MIDDROP, srng.random((T, K))
    U = np.random.default_rng([seed, 3]).random((T, K))
    tau_eff = float(PI @ TAU)
    eta_s, beta = hp
    plain = eta_s == 1.0 and beta == 0.0
    theta, buf = fed.zeros(), fed.zeros()
    ce0, acc0 = fed.evaluate(theta, test)
    hist, steps_log = [], np.zeros((T, K), int)
    for t in range(T):
        lr = lr0 / (1 + t / decay)
        reps, raws = {}, {}
        for k in range(K):
            if not present[t, k]:
                continue
            steps, low = alloc(arm, k, t, U)
            if steps == 0:
                continue
            if drop[t, k]:
                steps = int(frac[t, k] * steps)
                if steps == 0 or arm == "FedAvg-n":
                    continue
            steps_log[t, k] = steps
            ckpt = arm.removesuffix("-clip") == "COVER-ckpt" and LOWEST[k] > 0
            reps[k], raws[k] = fed.local(theta, train[k], steps, low, lr, np.random.default_rng([seed, t, k, 7]),
                                         ckpt=ckpt)
        for l in range(L):
            ks = [k for k in reps if l in reps[k]]
            if not ks:
                continue
            if arm == "FedAvg-n":
                w = N_FRAC[ks] / N_FRAC[ks].sum()
                delta = [sum(float(wi) * raws[k][l][j] for wi, k in zip(w, ks)) for j in range(3)]
            else:
                w = PI[ks] / PI[ks].sum()
                ys = [reps[k][l] for k in ks]
                if arm.endswith("-clip"):
                    ys = clip_reports(ys)
                delta = [-lr * tau_eff * sum(float(wi) * y[j] for wi, y in zip(w, ys)) for j in range(3)]
            for j in range(3):
                if plain:
                    theta[l][j] += delta[j]
                else:
                    buf[l][j] = beta * buf[l][j] + delta[j]
                    theta[l][j] += eta_s * buf[l][j]
        e = t + 1                              # eval every 2*eval_every rounds, and at each of the last 4 marks
        if e % eval_every == 0 and (e > T - 4 * eval_every or e % (2 * eval_every) == 0 or dense_eval):
            ce, acc = fed.evaluate(theta, test)
            if not np.all(np.isfinite(ce)):
                return None
            hist.append((t, ce, acc))
    ce = np.array([h[1] for h in hist[-4:]])
    acc = np.array([h[2] for h in hist[-4:]])
    pc, pa = ce.mean(0), acc.mean(0)
    out = dict(world=world, arm=arm, seed=seed, hp=list(hp), T=T, lr0=lr0, decay=decay, sketch=sketch,
               pc=pc.tolist(), pacc=pa.tolist(), xent=float(pc.mean()), worst=float(pc.max()),
               weak=float(pc[3:].mean()), mixt=float(pc @ N_FRAC), acc=float(pa.mean()), worst_acc=float(pa.min()),
               jitter=float(ce.mean(1).std()), base_pc=ce0, base_acc=acc0, steps=steps_log.sum(0).tolist(),
               hist=[(t, c) for t, c, _ in hist], secs=time.time() - t0)
    if keep_theta:
        out["_theta"] = [[v.detach().cpu().half().numpy() for v in th] for th in theta]
    return out


# ---------------------------------------------------------------- Step 0: lower-layer heterogeneity
def tau2(fed, pools, world, seed, nb=16, theta=None):
    """Per-block between-client heterogeneity tau_b^2 = mean_k ||mu_k - mu_bar||^2 / D_b of the full-depth B-gradient,
    estimated without noise bias by crossing two independent half-means (nb/2 minibatches each), plus the
    within-client per-minibatch noise v_b (per coordinate). theta=None: at the start point (B = 0)."""
    train, _ = make_world(pools, WORLDS[world], seed)
    fed.set_sketch(train, np.random.default_rng([seed, 2]))
    theta = fed.zeros() if theta is None else theta
    rng = np.random.default_rng([seed, 5])
    half = [[None, None] for _ in range(K)]
    noise = np.zeros(L)
    for k in range(K):
        gs = []
        for _ in range(nb):
            g = fed.grads(theta, train[k], rng.integers(0, len(train[k]), BATCH), 0)
            gs.append(torch.stack([torch.cat([g[3 * l + j].flatten() for j in range(3)]) for l in range(L)]).float())
        G = torch.stack(gs)                                   # (nb, L, D_b)
        half[k] = [G[: nb // 2].mean(0), G[nb // 2:].mean(0)]
        noise += (G.var(0, unbiased=True).mean(1)).cpu().numpy() / K
    h1 = torch.stack([h[0] for h in half])
    h2 = torch.stack([h[1] for h in half])
    c1, c2 = h1 - h1.mean(0), h2 - h2.mean(0)
    t2 = ((c1 * c2).sum(2).mean(0) / h1.shape[2]).cpu().numpy()          # per block
    mean_sq = (0.25 * (h1.mean(0) + h2.mean(0)).pow(2).sum(1) / h1.shape[2]).cpu().numpy()
    return dict(world=world, seed=seed, tau2=t2.tolist(), noise=noise.tolist(), mu2=mean_sq.tolist())


# ---------------------------------------------------------------- CLI
def bench(fed, pools):
    train, _ = make_world(pools, 1.0, 0)
    fed.set_sketch(train, np.random.default_rng(0))
    theta = fed.zeros()
    rng = np.random.default_rng(0)
    out = {}
    for amp in (True, False):
        fed.amp = amp
        for name, low in (("top", L - TOP_K), ("full", 0)):
            fed.local(theta, train[0], 5, low, 0.1, rng)
            torch.cuda.synchronize()
            torch.cuda.reset_peak_memory_stats()
            t = time.time()
            fed.local(theta, train[0], 40, low, 0.1, rng)
            torch.cuda.synchronize()
            out[(amp, name)] = (time.time() - t) / 40
            print(f"amp={amp} {name:4s}: {1e3 * out[(amp, name)]:.1f} ms/step, peak "
                  f"{torch.cuda.max_memory_allocated() / 2**20:.0f} MiB", flush=True)
        print(f"  wall-clock ratio top/full = {out[(amp, 'top')] / out[(amp, 'full')]:.3f}", flush=True)
    fed.amp = True
    t = time.time()
    fed.evaluate(theta, make_world(pools, 1.0, 0)[1])
    print(f"eval (5 x {N_TEST} blocks): {time.time() - t:.1f} s; analytic MAC ratio top/full = {C_RATIO_MACS:.3f}")


def jobs_for(args):
    picks = {}
    if args.stage == "eval":
        picks = pick(args.tune_tag)
    J = []
    for w in args.worlds:
        for a in args.arms:
            if a == "FedAvg-n" and args.naive_plain:
                grid = [(1.0, 0.0)]                # naive reference: plain averaging, never tuned
            elif args.stage == "tune":
                grid = [tuple(h) for h in MOM_GRID]
            else:
                grid = [tuple(picks[f"{w}|{args.hp_arm or a}"])]
            for sd in args.seeds:
                for hp in grid:
                    J.append((w, a, sd, hp))
    return J


def key(j):
    return f"{j[0]}|{j[1]}|{j[2]}|{j[3][0]}|{j[3][1]}"


def done_keys(tag):
    ks = set()
    for f in os.listdir(RES) if os.path.isdir(RES) else []:
        if f.startswith(tag + "_w") and f.endswith(".jsonl"):
            for line in open(os.path.join(RES, f)):
                r = json.loads(line)
                ks.add(key((r["world"], r["arm"], r["seed"], tuple(r["hp"]))))
    return ks


def load(tag):
    rows = []
    for f in sorted(os.listdir(RES)):
        if f.startswith(tag + "_w") and f.endswith(".jsonl"):
            rows += [json.loads(line) for line in open(os.path.join(RES, f))]
    return rows


def pick(tag):
    sc = {}
    for r in load(tag):
        sc.setdefault((r["world"], r["arm"], tuple(r["hp"])), []).append(r["xent"] if r.get("ok", True) else np.inf)
    best = {}
    for (w, a, hp), v in sc.items():
        m = np.mean(v) if len(v) == len(TUNE_SEEDS) else np.inf
        if f"{w}|{a}" not in best or m < best[f"{w}|{a}"][1]:
            best[f"{w}|{a}"] = (list(hp), m)
    return {k: v[0] for k, v in best.items()}


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("cmd", choices=["bench", "tau", "pilot", "run"])
    ap.add_argument("--stage", choices=["tune", "eval"], default="tune")
    ap.add_argument("--arms", nargs="+", default=["FedNova", "COVER"])
    ap.add_argument("--worlds", nargs="+", default=["X"])
    ap.add_argument("--seeds", nargs="+", type=int, default=list(TUNE_SEEDS))
    ap.add_argument("--lr0", nargs="+", type=float, default=[CFG["lr0"]])
    ap.add_argument("--T", type=int, default=CFG["T"])
    ap.add_argument("--decay", type=float, default=CFG["decay"])
    ap.add_argument("--tag", default="dev")
    ap.add_argument("--tune_tag", default=None)
    ap.add_argument("--workers", type=int, default=1)
    ap.add_argument("--worker", type=int, default=-1)
    ap.add_argument("--naive_plain", action="store_true", help="FedAvg-n uses plain averaging (no server tuning)")
    ap.add_argument("--hp_arm", default=None, help="eval: use this arm's tuned (eta_s, beta) instead of the arm's own")
    ap.add_argument("--sketch", choices=["all", "reach"], default="all",
                    help="reach: weak clients sketch only the layers they can backprop to")
    ap.add_argument("--keep_theta", action="store_true")
    ap.add_argument("--theta_tag", default=None)
    ap.add_argument("--node", default="", help="result-file prefix for another machine, e.g. k0 -> <tag>_wk00.jsonl")
    args = ap.parse_args()
    os.makedirs(RES, exist_ok=True)

    if args.cmd == "run" and args.worker < 0 and args.workers > 1:      # launcher: one process per worker
        argv = [a for a in sys.argv[1:]]
        ps = [subprocess.Popen([sys.executable, __file__] + argv + ["--worker", str(i)]) for i in range(args.workers)]
        sys.exit(max(p.wait() for p in ps))

    fed, pools = Fed(), load_pools()
    if args.cmd == "bench":
        bench(fed, pools)
    elif args.cmd == "tau":                    # --theta_tag T --arms A: at the end of that arm's eval run instead
        with open(os.path.join(RES, f"tau_{args.tag}.jsonl"), "a") as f:
            for w in args.worlds:
                for sd in args.seeds:
                    theta = None
                    if args.theta_tag:
                        z = np.load(os.path.join(RES, f"theta_{args.theta_tag}_{w}_{args.arms[0]}_{sd}.npz"))
                        theta = [[torch.from_numpy(z[f"l{l}_{j}"].astype(np.float32)).to(fed.dev) for j in range(3)]
                                 for l in range(L)]
                    r = tau2(fed, pools, w, sd, theta=theta)
                    r["at"] = f"{args.theta_tag}:{args.arms[0]}" if args.theta_tag else "start"
                    f.write(json.dumps(r) + "\n")
                    f.flush()
                    t2 = np.array(r["tau2"])
                    print(f"{w:3s} seed {sd}: tau2 low(0-{L - TOP_K - 1}) {t2[:L - TOP_K].mean():.3e}  "
                          f"top {t2[L - TOP_K:].mean():.3e}  per-block " +
                          " ".join(f"{x:.1e}" for x in t2), flush=True)
    elif args.cmd == "pilot":
        with open(os.path.join(RES, f"pilot_{args.tag}.jsonl"), "a") as f:
            for lr0 in args.lr0:
                for a in args.arms:
                    r = run(fed, pools, args.worlds[0], a, args.seeds[0], (1.0, 0.0), args.T, lr0, args.decay,
                            dense_eval=True)
                    if r is None:
                        print(f"lr0 {lr0} {a}: diverged", flush=True)
                        continue
                    f.write(json.dumps(r) + "\n")
                    f.flush()
                    print(f"lr0 {lr0:g} {a:8s}: F_pi {r['xent']:.4f} (base {np.mean(r['base_pc']):.4f})  "
                          f"pc {np.round(r['pc'], 3).tolist()}  {r['secs']:.0f}s", flush=True)
                    print("   curve " + " ".join(f"{t}:{np.mean(c):.3f}" for t, c in r["hist"]), flush=True)
    else:
        wid = max(args.worker, 0)
        nw = args.workers
        done = done_keys(args.tag)
        out = open(os.path.join(RES, f"{args.tag}_w{args.node}{wid}.jsonl"), "a")
        for i, j in enumerate(jobs_for(args)):
            if i % nw != wid or key(j) in done:
                continue
            w, a, sd, hp = j
            r = run(fed, pools, w, a, sd, hp, args.T, args.lr0[0], args.decay, keep_theta=args.keep_theta,
                    sketch=args.sketch)
            if r is None:
                r = dict(world=w, arm=a, seed=sd, hp=list(hp), ok=False, xent=float("inf"))
            th = r.pop("_theta", None)
            if th is not None:
                np.savez_compressed(os.path.join(RES, f"theta_{args.tag}_{w}_{a}_{sd}.npz"),
                                    **{f"l{l}_{j}": th[l][j] for l in range(L) for j in range(3)})
            out.write(json.dumps(r) + "\n")
            out.flush()
            print(f"[w{wid}] {w} {a} seed {sd} hp {hp}: F_pi {r['xent']:.4f}  {r.get('secs', 0):.0f}s", flush=True)


C_RATIO = C_RATIO_MACS          # may be replaced by min(analytic, measured) after `bench` (pre-registered)

if __name__ == "__main__":
    main()
