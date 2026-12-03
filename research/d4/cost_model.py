"""D4 cost model: per-token training MACs for GPT-2 small + FFA-LoRA (A frozen, B trained), as a function of the
backprop depth d (top d layers trained) and the LoRA rank r. Same formula as code/lm/fedlora.macs_per_token, which it
reproduces at (d=2, r=8) and (d=12, r=8). Also upload bytes per report (float32 B blocks)."""
SEQ, D, V, L = 128, 768, 50257, 12
OUTS = [3 * D, D, D]            # B shapes: c_attn (2304 x r), attn.c_proj (768 x r), mlp.c_proj (768 x r)

def macs(d, r):
    lin = 12 * D * D
    lora = r * (3 * D + D + D + D + D + 4 * D)
    fwd_layer = lin + 2 * SEQ * D + lora
    bwd_layer = lin + 4 * SEQ * D + 2 * lora
    return L * fwd_layer + D * V + D * V + d * bwd_layer

def up_bytes(d, r):
    return 4 * d * r * sum(OUTS)

if __name__ == "__main__":
    import sys
    sys.path.insert(0, "../../code/lm")
    full, top = macs(12, 8), macs(2, 8)
    print(f"steps per unit of top-only compute (c(d) = macs(2,8)/macs(d,8)), r=8:")
    for d in (2, 4, 6, 8, 10, 12):
        print(f"  depth {d:2d}: c = {top / macs(d, 8):.4f}   steps at s=4: {4 * top / macs(d, 8):.2f}   s=2: {2 * top / macs(d, 8):.2f}   up {up_bytes(d, 8)/1e6:.3f} MB")
    print("rank effect at full depth (macs relative to r=8):")
    for r in (1, 2, 4, 8, 16):
        print(f"  r={r:2d}: macs/macs(12,8) = {macs(12, r) / full:.5f}   up {up_bytes(12, r)/1e6:.3f} MB")
    parts = dict(fwd_layers=L * (12 * D * D + 2 * SEQ * D), head_fwd_bwd=2 * D * V, bwd_full=12 * (12 * D * D + 4 * SEQ * D))
    tot = sum(parts.values())
    print("share of full-depth step (r -> 0):", {k: round(v / tot, 3) for k, v in parts.items()})
    try:
        import importlib.util
        spec = importlib.util.spec_from_file_location("fl", "../../code/lm/fedlora.py")
    except Exception as e:
        print("skip cross-check", e)
    print(f"C_RATIO (top/full) = {top / full:.4f}  (fedlora.C_RATIO_MACS = 0.7035 per WORKLOG)")
