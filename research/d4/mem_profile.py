"""COVER-B §2 on a real GPU: peak activation memory and step time of one full-depth training step (batch 8 x 128) for
  top      : top-only (2 layers), plain loss            full : full depth, plain loss
  ckpt_all : full depth, every block checkpointed       chunk8 : full depth, loss in 8 position chunks (exact)
  chunk8_j4: chunk8 + the 4 lowest blocks checkpointed  (the schedule predicted to fit 742 MiB on a T4)
and the max relative gradient difference of each full-depth variant against `full` (exactness check).
Usage: python mem_profile.py [reps]. Writes mem_profile.json next to this file."""
import functools, json, os, sys, time
import numpy as np, torch, torch.nn.functional as F
import torch.utils.checkpoint as cp
sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)), "..", "..", "code", "lm"))
import fedlora as FLm
HERE = os.path.dirname(os.path.abspath(__file__))
L = FLm.L

def blocks(fed):
    return getattr(fed.model, "_orig_mod", fed.model).base_model.model.transformer.h

def set_ckpt(fed, layers):
    for i, blk in enumerate(blocks(fed)):
        if "_plain_forward" in blk.__dict__:
            blk.forward = blk._plain_forward; del blk._plain_forward
        if i in layers:
            blk._plain_forward = blk.forward
            blk.forward = functools.partial(lambda f, *a, **k: cp.checkpoint(f, *a, use_reentrant=False, **k), blk._plain_forward)

def step_grads(fed, ids, lowest, chunks):
    tr = [b for l in range(lowest, L) for b in fed.B[l]]
    for b in tr: b.requires_grad_(True)
    m = getattr(fed.model, "_orig_mod", fed.model).base_model.model
    tgt = ids[:, 1:]
    with torch.autocast("cuda", dtype=FLm.AMP_DTYPE):
        if chunks == 1:
            logits = m(input_ids=ids).logits
            loss = F.cross_entropy(logits[:, :-1].float().reshape(-1, logits.size(-1)), tgt.reshape(-1))
            gs = torch.autograd.grad(loss, tr)
        else:
            h = m.transformer(input_ids=ids).last_hidden_state[:, :-1]
            hd = h.detach().requires_grad_(True)
            n = tgt.numel()
            for c in torch.arange(h.shape[1], device=ids.device).chunk(chunks):
                lg = m.lm_head(hd[:, c]).float()
                lc = F.cross_entropy(lg.reshape(-1, lg.size(-1)), tgt[:, c].reshape(-1), reduction="sum") / n
                lc.backward()
                del lg, lc
            gs = torch.autograd.grad(h, tr, grad_outputs=hd.grad)
    for b in tr: b.requires_grad_(False)
    return [g.float() for g in gs]

if __name__ == "__main__":
    reps = int(sys.argv[1]) if len(sys.argv) > 1 else 5
    fed = FLm.Fed(dev="cuda", amp=True, compile_model=False)
    pools = FLm.load_pools()
    train, _ = FLm.make_world(pools, FLm.WORLDS["X"], 400)
    fed.set(fed.zeros())
    with torch.no_grad():                                        # small nonzero B so every path carries signal
        g = torch.Generator(device="cuda").manual_seed(400)
        for l in range(L):
            for b in fed.B[l]: b.copy_(1e-3 * torch.randn(b.shape, generator=g, device="cuda"))
    ids = fed.ids(train[0][np.random.default_rng(400).integers(0, len(train[0]), FLm.BATCH)])
    cfgs = {"top": (L - 2, 1, set()), "full": (0, 1, set()), "ckpt_all": (0, 1, set(range(L))),
            "chunk8": (0, 8, set()), "chunk8_j4": (0, 8, {0, 1, 2, 3})}
    torch.cuda.synchronize(); base = torch.cuda.memory_allocated()
    out, ref = {"device": torch.cuda.get_device_name(), "amp": str(FLm.AMP_DTYPE), "batch": [FLm.BATCH, FLm.SEQ]}, None
    for name, (low, ch, ck) in cfgs.items():
        set_ckpt(fed, ck)
        step_grads(fed, ids, low, ch)                            # warm-up
        torch.cuda.synchronize(); torch.cuda.reset_peak_memory_stats()
        ts = []
        for _ in range(reps):
            t0 = time.time(); gs = step_grads(fed, ids, low, ch); torch.cuda.synchronize(); ts.append(time.time() - t0)
        peak = (torch.cuda.max_memory_allocated() - base) / 2 ** 20
        if name == "full":
            ref = gs
        diff = None
        if low == 0 and ref is not None:
            diff = max(float((a - b).abs().max() / b.abs().max().clamp_min(1e-30)) for a, b in zip(gs, ref))
        out[name] = dict(peak_mib=round(peak, 1), ms=round(1000 * float(np.median(ts)), 1), max_rel_grad_diff=diff)
        print(f"{name:10s} peak +{peak:7.1f} MiB   step {1000 * np.median(ts):7.1f} ms   grad diff vs full: {diff}", flush=True)
        set_ckpt(fed, set())
    json.dump(out, open(os.path.join(HERE, "mem_profile.json"), "w"), indent=1)
