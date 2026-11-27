"""fedlora_scale.py - model-agnostic runner for the COVER harness (EXPLORATORY scale check, TODOS item 3, 2026-11-28).

Same federated setup as the GPT-2 harness (code/lm/fedlora.py, frozen, imported): 5 clients, local-step budgets
40/20/10/4/2, availability / mid-round crash schedule, worlds as fedlora_dc.WSPEC, PEFT LoRA r = 8 with FFA-LoRA
(A frozen at the top-r input-space singular vectors of the pi-weighted base-weight gradient, B trained from 0), plain-SGD
local solver, server logic from dc_arms (imported, never copied), and fedlora_dc.run_ref itself as the round loop. This
file only supplies a Fed-compatible model class (ScaleFed) and the model-dependent constants:

  --model gpt2        GPT-2 small, exactly fedlora.Fed's layout (acceptance check: code/lm/check_scale.py)
  --model tinyllama   TinyLlama-1.1B-Chat-v1.0 (22 layers, GQA), LoRA on q,k,v,o (--targets all adds gate,up,down)
  --model llama-tiny  random 6-layer Llama (CPU smoke tests only, no download)

Model-dependent parts (everything else is the GPT-2 harness unchanged):
 * L layers; the weak clients' "top-only" depth is mapped by fraction of depth: GPT-2 trains the top 2 of 12 layers
   (lowest = 10 = 5/6 L), so L = 22 gives top_k = round(22 * 2 / 12) = 4, lowest = 18.  FL.LOWEST, FL.L, DC.L are set
   (module globals read by FL.alloc / dc_arms at call time; the files are not edited, fedlora.py's md5 is still checked).
 * COVER's equal-compute step ratio C_RATIO = top-only / full-depth analytic MACs per step, from fedlora.macs_per_token's
   formula with the model's own dimensions (macs_ratio below; it reproduces FL.C_RATIO_MACS for GPT-2, checked).
 * dc_arms hard-codes "a block = 3 LoRA-B tensors".  TinyLlama has 4 (q,k,v,o) or 7 adapters per layer, so ScaleFed
   presents each layer to the server as exactly 3 tensors: the layer's adapters split into 3 contiguous groups, a group of
   one adapter keeps its (out, r) shape, a larger group is the flat concatenation.  Every server operation is elementwise
   or a norm over the whole block, so the grouping changes no arithmetic (GPT-2: one adapter per group, identity).
 * data: code/lm/data_llama (prep_data_llama.py: the same text, Llama tokeniser, 128-token blocks).
 * A (Llama): nn.Linear weights are (out, in), so the input space is the right-singular side (GPT-2's Conv1D is (in, out)).
 * dtype: fp32 master weights and fp32 LoRA, autocast for training (fp16 + fixed loss scale on a T4, FEDLORA_AMP=fp16),
   as GPT-2.  Llama evaluation: autocast body, fp32 lm_head (GPT-2 evaluates in plain fp32).
Arms that need z (EBDFC, -dq) are not supported here (they need the half-batch first step of fedlora_dc.local_ref).

  python code/lm/fedlora_scale.py run --model tinyllama --worlds X --arms COVER-clip FedNova-clip --seeds 100 --T 40 \\
      --hp COVER-clip=1.0,0.5 FedNova-clip=0.3,0.5 --tag scaleX
"""
import os
import re
import sys
import json
import argparse
import numpy as np
import torch
import torch.nn.functional as F

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, HERE)
import fedlora as FL                                   # noqa: E402
import dc_arms as DC                                   # noqa: E402
import fedlora_dc as FD                                # noqa: E402

R = FL.R


def macs_ratio(L, top_k, d, vocab, lin, lora_sum, seq=FL.SEQ, r=R):
    """fedlora.macs_per_token's formula with explicit dimensions: top-only / full-depth MACs per token and step.
    lin = MACs of all frozen linears of one layer, lora_sum = sum over the layer's adapters of (in + out)."""
    fwd_layer = lin + 2 * seq * d + r * lora_sum
    bwd_layer = lin + 4 * seq * d + 2 * r * lora_sum
    fwd = L * fwd_layer + d * vocab

    def total(n):
        return fwd + d * vocab + n * bwd_layer
    return total(top_k) / total(L)


def partition3(n):
    """the n adapters of a layer -> 3 contiguous groups (n = 3: one adapter each)."""
    return [[int(i) for i in g] for g in np.array_split(np.arange(n), 3)]


MODELS = {
    "gpt2": dict(hf="gpt2", layer_re=r"\.h\.(\d+)\.", fio=True, targets=["c_attn", "c_proj"], data="data", family="gpt2"),
    "tinyllama": dict(hf="TinyLlama/TinyLlama-1.1B-Chat-v1.0", layer_re=r"\.layers\.(\d+)\.", fio=False,
                      targets=["q_proj", "k_proj", "v_proj", "o_proj"], data="data_llama", family="llama"),
    "llama-tiny": dict(hf=None, layer_re=r"\.layers\.(\d+)\.", fio=False,
                       targets=["q_proj", "k_proj", "v_proj", "o_proj"], data="data_llama", family="llama"),
}
MLP_TARGETS = ["gate_proj", "up_proj", "down_proj"]


class ScaleFed:
    """Drop-in for fedlora.Fed (the interface fedlora_dc.run_ref uses) for GPT-2 and Llama-family models."""

    def __init__(self, model="gpt2", dev=None, amp=True, targets="attn", hf=None):
        from peft import LoraConfig, get_peft_model
        spec = MODELS[model]
        self.spec, self.model_name = spec, model
        self.dev = dev or ("cuda" if torch.cuda.is_available() else "cpu")
        self.dev_type = torch.device(self.dev).type
        self.amp, self.eval_amp, self._in_eval = amp, spec["family"] == "llama" and amp, False
        torch.backends.cuda.matmul.allow_tf32 = True
        torch.backends.cudnn.allow_tf32 = True
        if model == "gpt2":
            from transformers import GPT2LMHeadModel
            base = GPT2LMHeadModel.from_pretrained("gpt2").to(self.dev)
        elif model == "llama-tiny":
            from transformers import LlamaConfig, LlamaForCausalLM
            torch.manual_seed(0)
            base = LlamaForCausalLM(LlamaConfig(vocab_size=32000, hidden_size=64, intermediate_size=128,
                                                num_hidden_layers=6, num_attention_heads=4, num_key_value_heads=2,
                                                max_position_embeddings=256)).to(self.dev)
        else:
            from transformers import AutoModelForCausalLM
            base = AutoModelForCausalLM.from_pretrained(hf or spec["hf"], dtype=torch.float32).to(self.dev)
        if spec["family"] == "llama":
            base.config.use_cache = False
        base.requires_grad_(False)
        tg = list(spec["targets"]) + (MLP_TARGETS if targets == "all" and spec["family"] == "llama" else [])
        cfg = LoraConfig(r=R, lora_alpha=R, target_modules=tg, fan_in_fan_out=spec["fio"], lora_dropout=0.0)
        self.peft = get_peft_model(base, cfg)
        self.model = self.peft
        self.model.eval()                      # no dropout: identical forward for every arm
        self.L = int(base.config.n_layer if spec["family"] == "gpt2" else base.config.num_hidden_layers)
        self.A, self.B, self.W = [[] for _ in range(self.L)], [[] for _ in range(self.L)], [[] for _ in range(self.L)]
        for name, mod in self.model.named_modules():
            if isinstance(getattr(mod, "lora_A", None), torch.nn.ModuleDict) and "default" in mod.lora_A:
                l = int(re.search(spec["layer_re"], "." + name + ".").group(1))
                self.A[l].append(mod.lora_A["default"].weight)
                self.B[l].append(mod.lora_B["default"].weight)
                self.W[l].append(mod.base_layer.weight)
        for p in self.model.parameters():
            p.requires_grad_(False)
        n = len(self.B[0])
        assert all(len(b) == n for b in self.B), [len(b) for b in self.B]
        self.groups = partition3(n)
        self.pshape = [[tuple(b.shape) for b in self.B[l]] for l in range(self.L)]
        self.D = [sum(b.numel() for b in self.B[l]) for l in range(self.L)]
        if spec["family"] == "llama":                         # fp32 lm_head at evaluation (see module docstring)
            head, orig, me = base.lm_head, base.lm_head.forward, self

            def head_fwd(x):
                if me._in_eval and me.eval_amp:
                    with torch.autocast(device_type=me.dev_type, enabled=False):
                        return orig(x.float())
                return orig(x)
            head.forward = head_fwd
        self.top_k, self.c_ratio = self._constants(base)

    # ---------------------------------------------------------------- model constants
    def _constants(self, base):
        L = self.L
        if self.spec["family"] == "gpt2":
            return FL.TOP_K, FL.C_RATIO_MACS
        top_k = max(1, round(L * FL.TOP_K / FL.L))                          # by fraction of depth (GPT-2: 2 of 12)
        c = base.config
        d = c.hidden_size
        io = [(w.shape[1], w.shape[0]) for w in self.W[0]]                  # (in, out) of the adapted linears
        kv = c.num_key_value_heads * (d // c.num_attention_heads)
        lin = d * (d + 2 * kv + d) + 3 * d * c.intermediate_size            # q,k,v,o + gate,up,down (all frozen linears)
        return top_k, macs_ratio(L, top_k, d, c.vocab_size, lin, sum(i + o for i, o in io))

    def configure_harness(self):
        """Set the module globals fedlora.alloc / dc_arms read at call time (see module docstring). GPT-2: no change."""
        assert FD.FL is FL and DC.FL is FL
        FL.L = FD.L = DC.L = self.L
        FL.TOP_K = self.top_k
        FL.LOWEST = [0, 0, 0, self.L - self.top_k, self.L - self.top_k]
        FL.C_RATIO = self.c_ratio
        FL.DATA = os.path.join(HERE, self.spec["data"])

    # ---------------------------------------------------------------- 3-tensor block view of a layer
    def group(self, l, ts):
        """per-adapter tensors of layer l -> the 3 server tensors."""
        return [ts[g[0]] if len(g) == 1 else torch.cat([ts[i].reshape(-1) for i in g]) for g in self.groups]

    def ungroup(self, l, vs):
        """the 3 server tensors of layer l -> per-adapter tensors (views)."""
        out = [None] * len(self.B[l])
        for g, v in zip(self.groups, vs):
            if len(g) == 1:
                out[g[0]] = v
                continue
            o = 0
            for i in g:
                n = int(np.prod(self.pshape[l][i]))
                out[i] = v[o:o + n].view(self.pshape[l][i])
                o += n
        return out

    def ids(self, a):
        return torch.from_numpy(a.astype(np.int64)).to(self.dev)

    def loss(self, ids):
        """Training loss * LOSS_SCALE (fedlora.Fed.loss; every caller divides the gradients by LOSS_SCALE)."""
        with torch.autocast(self.dev_type, dtype=FL.AMP_DTYPE, enabled=self.amp):
            logits = self.model(input_ids=ids).logits
        ce = F.cross_entropy(logits[:, :-1].float().reshape(-1, logits.size(-1)), ids[:, 1:].reshape(-1))
        return ce * FL.LOSS_SCALE

    def zeros(self):
        return [self.group(l, [torch.zeros_like(b) for b in self.B[l]]) for l in range(self.L)]

    def set(self, theta):
        with torch.no_grad():
            for l in range(self.L):
                for b, v in zip(self.B[l], self.ungroup(l, theta[l])):
                    b.copy_(v)

    def set_sketch(self, train, rng, reach=False):
        """fedlora.Fed.set_sketch: A <- top-R input-space singular vectors of the pi-weighted base-weight gradient."""
        L = self.L
        self.set(self.zeros())
        G = [[torch.zeros_like(w) for w in self.W[l]] for l in range(L)]
        for k in range(FL.K):
            idx = rng.choice(len(train[k]), FL.N_SKETCH, replace=False)
            lo = FL.LOWEST[k] if reach else 0
            Ws = [w for l in range(lo, L) for w in self.W[l]]
            for w in Ws:
                w.requires_grad_(True)
            gs = iter(torch.autograd.grad(self.loss(self.ids(train[k][idx])), Ws))
            for w in Ws:
                w.requires_grad_(False)
            for l in range(lo, L):
                for g in G[l]:
                    g.add_(next(gs), alpha=FL.PI[k] / FL.LOSS_SCALE)
        with torch.no_grad():
            for l in range(L):
                for a, g in zip(self.A[l], G[l]):
                    gm = g if self.spec["fio"] else g.T                    # -> (in, out)
                    U, _, _ = torch.linalg.svd(gm.float(), full_matrices=False)
                    a.copy_(U[:, :R].T)
        if getattr(self, "keep_G", False):                    # check_scale.py only
            self.G_last = G
        del G

    def load_A(self, A0):
        """replace set_sketch by a replay of a stored A (A0[l][i] = lora_A weight, (r, in)); acceptance checks only."""
        def replay(*a, **kw):
            self.set(self.zeros())
            with torch.no_grad():
                for l in range(self.L):
                    for a_, v in zip(self.A[l], A0[l]):
                        a_.copy_(v)
        self.set_sketch = replay

    def local(self, theta, data, steps, lowest, lr, rng, ckpt=False):
        """fedlora.Fed.local: plain SGD on the B blocks of layers >= lowest. Returns FedNova reports y and raw deltas
        as {layer: 3 tensors}."""
        assert not ckpt, "COVER-ckpt is not supported by fedlora_scale"
        L, LS = self.L, FL.LOSS_SCALE
        self.set(theta)
        tr = [b for l in range(lowest, L) for b in self.B[l]]
        for b in tr:
            b.requires_grad_(True)
        for _ in range(steps):
            idx = rng.integers(0, len(data), FL.BATCH)
            gs = torch.autograd.grad(self.loss(self.ids(data[idx])), tr)
            with torch.no_grad():
                for b, g in zip(tr, gs):
                    b.sub_(g, alpha=lr / LS)
        for b in tr:
            b.requires_grad_(False)
        raw = {l: self.group(l, [b.detach() - v for b, v in zip(self.B[l], self.ungroup(l, theta[l]))])
               for l in range(lowest, L)}
        rep = {l: [-d / (lr * steps) for d in raw[l]] for l in raw}
        return rep, raw

    @torch.no_grad()
    def evaluate(self, theta, test):
        """Per-client mean next-token cross-entropy (nats/token) and top-1 accuracy (fedlora.Fed.evaluate)."""
        self.set(theta)
        ce, acc = [], []
        self._in_eval = True
        for k in range(FL.K):
            tot, hit, n = 0.0, 0, 0
            for i in range(0, len(test[k]), FL.EVAL_BS):
                ids = self.ids(test[k][i: i + FL.EVAL_BS])
                with torch.autocast(self.dev_type, dtype=FL.AMP_DTYPE, enabled=self.eval_amp):
                    lg = self.model(input_ids=ids).logits[:, :-1].float()
                tgt = ids[:, 1:]
                tot += F.cross_entropy(lg.reshape(-1, lg.size(-1)), tgt.reshape(-1), reduction="sum").item()
                hit += (lg.argmax(-1) == tgt).sum().item()
                n += tgt.numel()
            ce.append(tot / n)
            acc.append(hit / n)
        self._in_eval = False
        return ce, acc


def parse_hp(items):
    out = {}
    for it in items or []:
        a, v = it.rsplit("=", 1)
        out[a] = tuple(float(x) for x in v.split(","))
    return out


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("cmd", choices=["run"])
    ap.add_argument("--model", choices=list(MODELS), default="tinyllama")
    ap.add_argument("--hf", default=None, help="override the HF checkpoint id")
    ap.add_argument("--targets", choices=["attn", "all"], default="attn")
    ap.add_argument("--arms", nargs="+", default=["COVER-clip"])
    ap.add_argument("--worlds", nargs="+", default=["X"])
    ap.add_argument("--seeds", nargs="+", type=int, default=[100])
    ap.add_argument("--hp", nargs="+", default=None, help="ARM=eta_s,beta (server step per arm); FedAvg-n defaults to 1,0")
    ap.add_argument("--hp_default", default="1.0,0.5")
    ap.add_argument("--T", type=int, default=FL.CFG["T"])
    ap.add_argument("--lr0", type=float, default=FL.CFG["lr0"])
    ap.add_argument("--decay", type=float, default=FL.CFG["decay"])
    ap.add_argument("--eval_every", type=int, default=5)
    ap.add_argument("--tag", default="scaledev")
    ap.add_argument("--node", default="")
    ap.add_argument("--workers", type=int, default=1)
    ap.add_argument("--worker", type=int, default=-1)
    ap.add_argument("--no_amp", action="store_true")
    args = ap.parse_args()
    FD.check_frozen()
    os.makedirs(FL.RES, exist_ok=True)
    wid, nw = max(args.worker, 0), args.workers
    hps = parse_hp(args.hp)
    hp_def = tuple(float(x) for x in args.hp_default.split(","))
    fed = ScaleFed(args.model, amp=not args.no_amp, targets=args.targets, hf=args.hf)
    fed.configure_harness()
    pools = FL.load_pools()
    print(f"model {args.model}: L {fed.L}, adapters/layer {len(fed.B[0])}, groups {fed.groups}, top_k {fed.top_k}, "
          f"lowest {FL.LOWEST[3]}, C_RATIO {fed.c_ratio:.4f}, trainable B params {sum(fed.D)/1e6:.2f} M", flush=True)
    done = FL.done_keys(args.tag)
    out = open(os.path.join(FL.RES, f"{args.tag}_w{args.node}{wid}.jsonl"), "a")
    J = [(w, a, sd) for w in args.worlds for sd in args.seeds for a in args.arms]      # seed-major
    for i, (w, a, sd) in enumerate(J):
        hp = (1.0, 0.0) if a == "FedAvg-n" and a not in hps else hps.get(a, hp_def)
        if i % nw != wid or FL.key((w, a, sd, hp)) in done:
            continue
        rows = FD.run_ref(fed, pools, w, a, sd, hp, args.T, args.lr0, args.decay, eval_every=args.eval_every)
        for r in rows:
            r.update(model=args.model, n_layers=fed.L, top_k=fed.top_k, c_ratio=fed.c_ratio, targets=args.targets,
                     exploratory=True, amp=str(FL.AMP_DTYPE) if not args.no_amp else "none")
            out.write(json.dumps(r) + "\n")
        out.flush()
        p, q = rows
        tm = p.get("timing", {})
        print(f"[w{wid}] {args.model} {w} {a} seed {sd} hp {hp}: plain {p['xent']:.4f} PP2 {q['xent']:.4f} "
              f"base {np.mean(p.get('base_pc', [np.nan])):.4f}  {p.get('secs', 0):.0f}s  "
              f"setup {tm.get('setup', 0):.1f}s round {tm.get('round', 0):.2f}s eval {tm.get('eval', 0):.1f}s", flush=True)


if __name__ == "__main__":
    main()
