"""Exactness check for mem_profile.py's chunked loss: per-tensor relative gradient difference vs plain loss, in fp32
(autocast off) and in bf16, so precision effects can be separated from a bug."""
import os, sys, numpy as np, torch
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import mem_profile as MP
FLm = MP.FLm
fed = FLm.Fed(dev="cuda", amp=True, compile_model=False)
train, _ = FLm.make_world(FLm.load_pools(), FLm.WORLDS["X"], 400)
with torch.no_grad():
    g = torch.Generator(device="cuda").manual_seed(400)
    for l in range(FLm.L):
        for b in fed.B[l]: b.copy_(1e-3 * torch.randn(b.shape, generator=g, device="cuda"))
ids = fed.ids(train[0][np.random.default_rng(400).integers(0, len(train[0]), FLm.BATCH)])
for amp in (torch.float32, torch.bfloat16):
    FLm.AMP_DTYPE = amp
    a = MP.step_grads(fed, ids, 0, 1); b = MP.step_grads(fed, ids, 0, 8)
    MP.set_ckpt(fed, {0, 1, 2, 3}); c = MP.step_grads(fed, ids, 0, 8); MP.set_ckpt(fed, set())
    rel = [float((x - y).norm() / y.norm()) for x, y in zip(b, a)]
    relc = [float((x - y).norm() / y.norm()) for x, y in zip(c, a)]
    print(f"{str(amp):15s} chunk8 vs plain: per-tensor rel L2 diff max {max(rel):.2e} median {np.median(rel):.2e} | "
          f"chunk8_j4 vs plain max {max(relc):.2e}")

# reference: true fp32 (TF32 off); how far is each path from it?
torch.backends.cuda.matmul.allow_tf32 = False; torch.backends.cudnn.allow_tf32 = False
FLm.AMP_DTYPE = torch.float32
ref = MP.step_grads(fed, ids, 0, 1)
d = lambda xs: max(float((x - y).norm() / y.norm()) for x, y in zip(xs, ref))
print(f"strict fp32: chunk8 vs plain {d(MP.step_grads(fed, ids, 0, 8)):.2e}")
torch.backends.cuda.matmul.allow_tf32 = True
FLm.AMP_DTYPE = torch.bfloat16
print(f"vs strict-fp32 reference: plain bf16 {d(MP.step_grads(fed, ids, 0, 1)):.2e}   chunk8 bf16 {d(MP.step_grads(fed, ids, 0, 8)):.2e}")
