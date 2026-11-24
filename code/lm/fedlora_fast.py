"""fedlora_fast.py - batched multi-run engine for the GPT-2 FFA-LoRA protocol of fedlora.py (which stays the reference).

Several INDEPENDENT runs (different seeds, ONE arm, ONE world) advance in lockstep through the same frozen GPT-2 weights:
the 8 x 128 tokens of each run's minibatch are stacked into one (R, 8, 128) forward/backward with per-run LoRA A (fixed)
and B (trained). The per-run batch size, data order, RNG streams and server logic are exactly those of fedlora.run, so
a run's trajectory is the reference trajectory up to floating-point reordering (see test_fast_equiv.py for the
acceptance checks). Nothing here enlarges the per-run batch.

Design (advisor review 2026-11-23):
 - one arm per batch  -> every run has the same `lowest` layer for every client; no grouping by depth inside a batch;
 - ragged step counts are padded: a run with fewer steps than the batch maximum gets dummy ids and a zero update mask,
   and does NOT draw from its RNG, so its minibatch indices replay the reference exactly;
 - only local forward/backward and eval are batched; sketch, reporter sets, clip_reports, FedNova weights and the
   heavy-ball step run per run in Python with the same code as fedlora.run;
 - fedlora.py is imported (make_world, alloc, clip_reports, constants), never edited (md5 frozen).
Layout: theta[l][j] has the PEFT lora_B shape (out, r); the engine stacks runs on dim 0: (R, out, r). The engine's A is
(in, r) = PEFT lora_A.weight.T. LoRA scaling alpha/r = 1.
Supported arms: FedNova, COVER and their "-clip" variants.
"""
import os
import sys
import time
import numpy as np
import torch
import torch.nn.functional as F
from torch.utils.checkpoint import checkpoint

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, HERE)
import fedlora as FL                                                         # noqa: E402

L, K, R, SEQ, BATCH = FL.L, FL.K, FL.R, FL.SEQ, FL.BATCH
D, NH = 768, 12
OUT = [3 * D, D, D]                      # c_attn, attn.c_proj, mlp.c_proj output widths (B is (out, r))
N_TEST, EVAL_BS = FL.N_TEST, FL.EVAL_BS
SUPPORTED = ("FedNova", "COVER")


class Engine:
    def __init__(self, dtype=None, dev="cuda", tf32=True):
        from transformers import GPT2LMHeadModel
        torch.backends.cuda.matmul.allow_tf32 = tf32          # tf32=True = same flags as fedlora.Fed; the test passes False
        torch.backends.cudnn.allow_tf32 = tf32
        self.dev = dev
        self.dt = dtype or FL.AMP_DTYPE
        self.scale = 1024.0 if self.dt == torch.float16 else 1.0
        tr = GPT2LMHeadModel.from_pretrained("gpt2").to(dev).eval().transformer

        def pack(dt):
            c = lambda t: t.detach().to(dt).contiguous()                                    # noqa: E731
            f = lambda t: t.detach().float().contiguous()                                    # noqa: E731
            return dict(
                wte=f(tr.wte.weight), wte_dt=c(tr.wte.weight), wpe=f(tr.wpe.weight),
                ln1=[(f(b.ln_1.weight), f(b.ln_1.bias)) for b in tr.h],
                ln2=[(f(b.ln_2.weight), f(b.ln_2.bias)) for b in tr.h],
                qkv=[(c(b.attn.c_attn.weight), c(b.attn.c_attn.bias)) for b in tr.h],
                ap=[(c(b.attn.c_proj.weight), c(b.attn.c_proj.bias)) for b in tr.h],
                fc=[(c(b.mlp.c_fc.weight), c(b.mlp.c_fc.bias)) for b in tr.h],
                mp=[(c(b.mlp.c_proj.weight), c(b.mlp.c_proj.bias)) for b in tr.h],
                lnf=(f(tr.ln_f.weight), f(tr.ln_f.bias)))
        self.Pt = pack(self.dt)                                # training weights
        self.Pe = self.Pt if self.dt == torch.float32 else pack(torch.float32)   # eval weights (fp32 like Fed.evaluate)
        del tr

    # ---------------------------------------------------------------- forward
    @staticmethod
    def lin(h, Wb, A, Bm, Rn, dt):
        """base linear (Conv1D: x @ W + b) + per-run low-rank path (h A) B^T; h: (Rn*m, in) in dt."""
        y = torch.addmm(Wb[1], h, Wb[0])
        z = torch.bmm(torch.bmm(h.view(Rn, -1, h.shape[-1]), A), Bm.to(dt).transpose(1, 2))
        return y + z.reshape(-1, y.shape[-1])

    def hidden(self, P, ids, A, Bm, Rn, dt):
        """ids (Rn, nb, SEQ) -> final-LN hidden (Rn*nb*SEQ, D), fp32. Residual stream fp32, matmuls in dt (as autocast)."""
        nb = ids.shape[1]
        x = P["wte"][ids.reshape(-1)] + P["wpe"][torch.arange(SEQ, device=ids.device)].repeat(Rn * nb, 1)
        for l in range(L):
            h = F.layer_norm(x, (D,), *P["ln1"][l]).to(dt)
            qkv = self.lin(h, P["qkv"][l], A[l][0], Bm[l][0], Rn, dt)
            q, k, v = [t.view(Rn * nb, SEQ, NH, D // NH).transpose(1, 2) for t in qkv.split(D, -1)]
            a = F.scaled_dot_product_attention(q, k, v, is_causal=True).transpose(1, 2).reshape(-1, D)
            x = x + self.lin(a, P["ap"][l], A[l][1], Bm[l][1], Rn, dt)
            h = F.layer_norm(x, (D,), *P["ln2"][l]).to(dt)
            f = F.gelu(torch.addmm(P["fc"][l][1], h, P["fc"][l][0]), approximate="tanh")
            x = x + self.lin(f, P["mp"][l], A[l][2], Bm[l][2], Rn, dt)
        return F.layer_norm(x, (D,), *P["lnf"])

    @staticmethod
    def _ce(h_r, tgt_r, wte_dt, dt):
        return F.cross_entropy((h_r.to(dt) @ wte_dt.T).float(), tgt_r)      # logits recomputed in backward

    def loss(self, ids, A, Bm, Rn):
        """sum over runs of (mean next-token CE of that run's minibatch) * loss scale; grads w.r.t. run r's B are run r's."""
        h = self.hidden(self.Pt, ids, A, Bm, Rn, self.dt).view(Rn, BATCH, SEQ, D)[:, :, :-1].reshape(Rn, -1, D)
        tgt = ids[:, :, 1:].reshape(Rn, -1)
        return sum(checkpoint(self._ce, h[r], tgt[r], self.Pt["wte_dt"], self.dt, use_reentrant=False)
                   for r in range(Rn)) * self.scale

    # ---------------------------------------------------------------- local training and eval
    def zeros(self, Rn):
        return [[torch.zeros(Rn, OUT[j], R, device=self.dev) for j in range(3)] for _ in range(L)]

    def grads(self, Theta, A, ids, low=0):
        """B-gradients (list over layers >= low, 3 each, stacked over runs) for one stacked minibatch (diagnostic/test)."""
        Bt = [[t.clone() for t in Theta[l]] for l in range(L)]
        tr = [b for l in range(low, L) for b in Bt[l]]
        for b in tr:
            b.requires_grad_(True)
        gs = torch.autograd.grad(self.loss(ids, A, Bt, ids.shape[0]), tr)
        return [g / self.scale for g in gs]

    def local(self, Theta, A, low, lr, steps, data, rngs):
        """Lockstep plain SGD on layers >= low for every run with steps[r] > 0. Returns the trained stack Bloc."""
        Rn = len(steps)
        Bloc = [[t.clone() for t in Theta[l]] for l in range(L)]
        tr = [b for l in range(low, L) for b in Bloc[l]]
        for b in tr:
            b.requires_grad_(True)
        for j in range(int(steps.max())):
            act = steps > j
            ids = np.empty((Rn, BATCH, SEQ), np.int64)
            for r in range(Rn):
                if act[r]:
                    ids[r] = data[r][rngs[r].integers(0, len(data[r]), BATCH)]      # same draw as fedlora.local
                else:
                    ids[r] = data[r][:BATCH]                                         # dummy, no RNG draw, update masked
            gs = torch.autograd.grad(self.loss(torch.from_numpy(ids).to(self.dev), A, Bloc, Rn), tr)
            mask = torch.from_numpy(act.astype(np.float32)).to(self.dev).view(Rn, 1, 1)
            with torch.no_grad():
                for b, g in zip(tr, gs):
                    b.sub_(g * mask, alpha=lr / self.scale)
        for b in tr:
            b.requires_grad_(False)
        return Bloc

    @torch.no_grad()
    def evaluate(self, Theta, A32, tests):
        """tests[r][k]: (N_TEST, SEQ) blocks. -> per-run per-client mean CE and top-1 acc, shape (Rn, K); fp32."""
        Rn = len(tests)
        ce, acc = np.zeros((Rn, K)), np.zeros((Rn, K))
        for k in range(K):
            tot, hit, n = np.zeros(Rn), np.zeros(Rn), 0
            for i in range(0, N_TEST, EVAL_BS):
                ids = torch.from_numpy(np.stack([tests[r][k][i: i + EVAL_BS] for r in range(Rn)]).astype(np.int64))
                ids = ids.to(self.dev)
                h = self.hidden(self.Pe, ids, A32, Theta, Rn, torch.float32).view(Rn, -1, SEQ, D)[:, :, :-1]
                h, tgt = h.reshape(Rn, -1, D), ids[:, :, 1:].reshape(Rn, -1)
                for r in range(Rn):
                    lg = (h[r] @ self.Pe["wte"].T).float()
                    tot[r] += F.cross_entropy(lg, tgt[r], reduction="sum").item()
                    hit[r] += (lg.argmax(-1) == tgt[r]).sum().item()
                n += tgt.shape[1]
            ce[:, k], acc[:, k] = tot / n, hit / n
        return ce, acc


# ---------------------------------------------------------------- federated loop (R runs in lockstep)
def sketch_A(fed, train, seed, reach):
    """A (in, r) per layer/adapter for one run, from the reference sketch (fedlora.Fed.set_sketch)."""
    fed.set_sketch(train, np.random.default_rng([seed, 2]), reach=reach)
    return [[a.detach().T.contiguous().clone() for a in fed.A[l]] for l in range(L)]


def run_batch(eng, fed, pools, world, arm, seeds, hp, T, lr0, decay, eval_every=5, sketch="all", trace=None):
    """Runs len(seeds) independent copies of fedlora.run(world, arm, seed, hp, ...) in lockstep. Returns result dicts in
    the reference format (diverged runs: dict(ok=False, xent=inf), like the reference's None). trace: optional list that
    receives (round, theta stack copy as numpy, ce (R,K)) after every evaluation (equivalence test)."""
    assert arm.removesuffix("-clip") in SUPPORTED, arm
    t0, Rn, dev = time.time(), len(seeds), eng.dev
    W = [FL.make_world(pools, FL.WORLDS[world], s) for s in seeds]
    train, test = [w[0] for w in W], [w[1] for w in W]
    per = [sketch_A(fed, train[r], seeds[r], sketch == "reach") for r in range(Rn)]
    A32 = [[torch.stack([per[r][l][j] for r in range(Rn)]) for j in range(3)] for l in range(L)]
    Adt = [[a.to(eng.dt) for a in A32[l]] for l in range(L)]
    present, drop, frac, U = [], [], [], []
    for s in seeds:                                                   # same draws, same order as fedlora.run
        srng = np.random.default_rng(s)
        present.append(srng.random((T, K)) < FL.AVAIL)
        drop.append(srng.random((T, K)) < FL.MIDDROP)
        frac.append(srng.random((T, K)))
        U.append(np.random.default_rng([s, 3]).random((T, K)))
    tau_eff = float(FL.PI @ FL.TAU)
    eta_s, beta = hp
    plain = eta_s == 1.0 and beta == 0.0
    Theta, buf = eng.zeros(Rn), eng.zeros(Rn)
    ce0, acc0 = eng.evaluate(Theta, A32, test)
    hist = [[] for _ in range(Rn)]
    steps_log = [np.zeros((T, K), int) for _ in range(Rn)]
    dead = np.zeros(Rn, bool)
    for t in range(T):
        lr = lr0 / (1 + t / decay)
        reps = [dict() for _ in range(Rn)]
        for k in range(K):
            steps, lows = np.zeros(Rn, int), np.zeros(Rn, int)
            for r in range(Rn):
                if not present[r][t, k] or dead[r]:
                    continue
                st, low = FL.alloc(arm, k, t, U[r])
                if st == 0:
                    continue
                if drop[r][t, k]:
                    st = int(frac[r][t, k] * st)
                    if st == 0:
                        continue
                steps[r], lows[r] = st, low
                steps_log[r][t, k] = st
            if steps.max() == 0:
                continue
            low = int(lows[steps > 0][0])
            assert np.all(lows[steps > 0] == low), "one arm per batch: `lowest` must agree across runs"
            rngs = [np.random.default_rng([seeds[r], t, k, 7]) if steps[r] > 0 else None for r in range(Rn)]
            Bloc = eng.local(Theta, Adt, low, lr, steps, [train[r][k] for r in range(Rn)], rngs)
            with torch.no_grad():
                for r in range(Rn):
                    if steps[r] > 0:
                        reps[r][k] = {l: [-(Bloc[l][j][r] - Theta[l][j][r]) / (lr * int(steps[r])) for j in range(3)]
                                      for l in range(low, L)}
        with torch.no_grad():
            for r in range(Rn):                                       # per-run server step: fedlora.run, verbatim
                for l in range(L):
                    ks = [k for k in reps[r] if l in reps[r][k]]
                    if not ks:
                        continue
                    w = FL.PI[ks] / FL.PI[ks].sum()
                    ys = [reps[r][k][l] for k in ks]
                    if arm.endswith("-clip"):
                        ys = FL.clip_reports(ys)
                    delta = [-lr * tau_eff * sum(float(wi) * y[j] for wi, y in zip(w, ys)) for j in range(3)]
                    for j in range(3):
                        if plain:
                            Theta[l][j][r] += delta[j]
                        else:
                            buf[l][j][r] = beta * buf[l][j][r] + delta[j]
                            Theta[l][j][r] += eta_s * buf[l][j][r]
        e = t + 1
        if e % eval_every == 0 and (e > T - 4 * eval_every or e % (2 * eval_every) == 0):
            ce, acc = eng.evaluate(Theta, A32, test)
            dead |= ~np.isfinite(ce).all(1)
            for r in range(Rn):
                hist[r].append((t, ce[r].tolist(), acc[r].tolist()))
            if trace is not None:
                trace.append((t, [[Theta[l][j].detach().cpu().numpy() for j in range(3)] for l in range(L)], ce.copy()))
    out = []
    secs = (time.time() - t0) / Rn
    for r in range(Rn):
        if dead[r]:
            out.append(dict(world=world, arm=arm, seed=seeds[r], hp=list(hp), ok=False, xent=float("inf")))
            continue
        ce = np.array([h[1] for h in hist[r][-4:]])
        acc = np.array([h[2] for h in hist[r][-4:]])
        pc, pa = ce.mean(0), acc.mean(0)
        out.append(dict(world=world, arm=arm, seed=seeds[r], hp=list(hp), T=T, lr0=lr0, decay=decay, sketch=sketch,
                        pc=pc.tolist(), pacc=pa.tolist(), xent=float(pc.mean()), worst=float(pc.max()),
                        weak=float(pc[3:].mean()), mixt=float(pc @ FL.N_FRAC), acc=float(pa.mean()),
                        worst_acc=float(pa.min()), jitter=float(ce.mean(1).std()), base_pc=ce0[r].tolist(),
                        base_acc=acc0[r].tolist(), steps=steps_log[r].sum(0).tolist(),
                        hist=[(t_, c) for t_, c, _ in hist[r]], secs=secs, engine="fast", batch_R=Rn))
    return out
