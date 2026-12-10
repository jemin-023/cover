"""lm12_run.py - LM12 launcher (prereg code/results/lm/prereg_lm12.md). Edits NO frozen file: it imports the frozen LM10 modules
(fedlora, dc_arms, fedlora_dc, fedlora_inf) and patches them in memory.

  python code/lm/lm12_run.py dc    <fedlora_dc.py args>      WAIT-E ("full-same-...") works; every other arm name parses as before
  python code/lm/lm12_run.py dense --tag T --worlds W --arms A --seeds S.. --hps e,b [--lr0 x] [--node n] [--text 1]
                                                             one run per (world, arm, seed) with a plain-deploy eval after EVERY round,
                                                             the final weights saved (theta_<tag>_<w>_<arm>_<seed>.npz) and greedy text
                                                             samples from fixed prompts (text_<tag>.jsonl)

Patch 1 (WAIT-E): dc_arms.Arm.__init__ rejects "full-same*" because its "-s<c>" knob parser swallows "-same". The patch parses the
name as the NoWeak twin (identical server-rule / safeguard tokens), then restores name and sets alloc_arm to "full-same[-clip]",
which fedlora.alloc already maps to (s, 0): every device runs ALL its steps at full depth (the round waits for the slowest device).
`check_arm_patch()` (run by `selftest`) proves every other name gives an identical Arm.__dict__ with and without the patch.
Patch 2 (dense): eval_marks -> every round 1..T (last4 unchanged), so the curve has T points, not 6."""
import json
import os
import sys

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, HERE)
import numpy as np                      # noqa: E402
import fedlora as FL                    # noqa: E402
import dc_arms as DC                    # noqa: E402
import fedlora_dc as FD                 # noqa: E402

_ORIG_INIT = DC.Arm.__init__
WAITE = "full-same"


def _patched_init(self, name):
    if name.startswith(WAITE):
        _ORIG_INIT(self, name.replace(WAITE, "NoWeak", 1))
        self.name = name
        self.alloc_arm = WAITE + ("-clip" if self.clip else "")
        assert not self.needs_z and not self.naive, name
    else:
        _ORIG_INIT(self, name)


def apply_arm_patch():
    DC.Arm.__init__ = _patched_init


def check_arm_patch():
    """Every arm name used in LM1-LM11 gives the same Arm.__dict__ with and without the patch; WAIT-E equals its NoWeak twin
    except for name / alloc_arm; fedlora.alloc gives (s, 0) for WAIT-E on every client."""
    names = ["FedNova", "FedNova-clip", "COVER", "COVER-clip", "FedAvg-n", "top-same", "NoWeak", "NoWeak-clip", "COVER-rtr2-r0-clip",
             "FedNova-rtr2-r0-clip", "NoWeak-rtr2-r0-clip", "COVER-tr2-clip", "COVER-tr2-wu5-clip", "COVER-ckpt",
             "EBDFC-k0.4-clip", "EBDFC-k0.4-s0.5-clip", "EBDFC-k0.4-dq-tz-clip", "COVER-dq-tz-clip", "COVER-dq-tz-cap2-shat-clip"]
    n_ok = 0
    for n in names:
        try:
            DC.Arm.__init__ = _ORIG_INIT
            a = DC.Arm(n).__dict__.copy()
        except AssertionError:
            a = "assert"
        except Exception as e:                                  # a name the frozen parser never supported
            a = ("exc", type(e).__name__)
        apply_arm_patch()
        try:
            b = DC.Arm(n).__dict__.copy()
        except AssertionError:
            b = "assert"
        except Exception as e:
            b = ("exc", type(e).__name__)
        assert repr(a) == repr(b), f"patch changes the parse of {n}"
        n_ok += 1
    DC.Arm.__init__ = _ORIG_INIT
    tw = DC.Arm("NoWeak-rtr2-r0-clip").__dict__.copy()
    apply_arm_patch()
    w = DC.Arm("full-same-rtr2-r0-clip").__dict__.copy()
    assert w.pop("name") == "full-same-rtr2-r0-clip" and w.pop("alloc_arm") == "full-same-clip"
    tw.pop("name"), tw.pop("alloc_arm")
    assert repr(w) == repr(tw), "WAIT-E differs from its NoWeak twin beyond name/alloc_arm"
    U = np.zeros((3, FL.K))
    for k in range(FL.K):
        assert FL.alloc("full-same-clip", k, 1, U) == (int(FL.TAU[k]), 0), k
    print(f"selftest ok: {n_ok} arm names identical with and without the patch; WAIT-E == NoWeak twin except name/alloc_arm; "
          f"alloc(full-same) = (tau_k, 0) for all {FL.K} clients; steps {FL.TAU.tolist()}")


def all_rounds(T, eval_every=5):
    return set(range(1, T + 1)), set(range(T - 3, T + 1))


PROMPT_TOKENS, NEW_TOKENS = 24, 40


def gen_text(fed, theta, pools, tok):
    """Greedy continuation of the first PROMPT_TOKENS tokens of the first test block of each domain, with theta in the LoRA B."""
    import torch
    fed.set(theta)
    out = []
    with torch.no_grad():
        for d in FL.DOMAINS:
            blk = pools[d][1][0][:PROMPT_TOKENS]
            ids = torch.as_tensor(np.asarray(blk)[None], dtype=torch.long, device=fed.dev)
            g = fed.model.generate(input_ids=ids, attention_mask=torch.ones_like(ids), max_new_tokens=NEW_TOKENS, do_sample=False,
                                   pad_token_id=50256)
            out.append(dict(domain=d, prompt=tok.decode(ids[0]), text=tok.decode(g[0, PROMPT_TOKENS:])))
    return out


def dense_main(argv):
    import argparse
    ap = argparse.ArgumentParser()
    ap.add_argument("--tag", required=True)
    ap.add_argument("--worlds", nargs="+", default=["X"])
    ap.add_argument("--arms", nargs="+", required=True)
    ap.add_argument("--seeds", nargs="+", type=int, required=True)
    ap.add_argument("--hps", required=True, help="eta_s,beta")
    ap.add_argument("--lr0", type=float, default=FL.CFG["lr0"])
    ap.add_argument("--T", type=int, default=FL.CFG["T"])
    ap.add_argument("--node", default="")
    ap.add_argument("--text", type=int, default=1)
    args = ap.parse_args(argv)
    FD.check_frozen()
    apply_arm_patch()
    FD.eval_marks = all_rounds
    os.makedirs(FL.RES, exist_ok=True)
    pools = FL.load_pools()
    hp = tuple(float(x) for x in args.hps.split(","))
    fed = FL.Fed()
    tok = None
    if args.text:
        from transformers import AutoTokenizer
        tok = AutoTokenizer.from_pretrained("gpt2")
    out = open(os.path.join(FL.RES, f"{args.tag}_w{args.node}0.jsonl"), "a")
    tx = open(os.path.join(FL.RES, f"text_{args.tag}{args.node}.jsonl"), "a")
    done = set()
    for f in os.listdir(FL.RES):
        if f.startswith(args.tag + "_w") and f.endswith(".jsonl"):
            for line in open(os.path.join(FL.RES, f)):
                r = json.loads(line)
                done.add((r["world"], r["arm"], r["seed"], round(r["lr0"], 6)))
    if args.text:
        tx.write(json.dumps(dict(kind="base", samples=gen_text(fed, fed.zeros(), pools, tok))) + "\n")
        tx.flush()
    for w in args.worlds:
        for a in args.arms:
            for sd in args.seeds:
                if (w, a, sd, round(args.lr0, 6)) in done:
                    continue
                rows = FD.run_ref(fed, pools, w, a, sd, hp, args.T, args.lr0, FL.CFG["decay"], keep_theta=True)
                th = rows[0].pop("_theta", None)
                for r in rows:
                    r["dense"] = True
                    out.write(json.dumps(r) + "\n")
                out.flush()
                if th is not None:
                    flat = {f"l{l}_{j}": v for l, vs in enumerate(th) for j, v in enumerate(vs)}
                    np.savez_compressed(os.path.join(FL.RES, f"theta_{args.tag}_{w}_{a}_{sd}.npz"), **flat)
                    if args.text:
                        import torch
                        tx.write(json.dumps(dict(kind="final", world=w, arm=a, seed=sd, lr0=args.lr0, hp=list(hp),
                                                 samples=gen_text(fed, [[torch.as_tensor(v, device=fed.dev) for v in vs] for vs in th],
                                                                  pools, tok))) + "\n")
                        tx.flush()
                p = rows[0]
                print(f"[dense {args.node}] {w} {a} seed {sd} lr0 {args.lr0} hp {hp}: plain {p['xent']:.4f} "
                      f"hist {len(p.get('hist', []))} pts {p.get('secs', 0):.0f}s", flush=True)


def main():
    cmd = sys.argv[1]
    if cmd == "selftest":
        check_arm_patch()
    elif cmd == "dc":
        apply_arm_patch()
        sys.argv = ["fedlora_dc.py"] + sys.argv[2:]
        FD.main()
    elif cmd == "dense":
        dense_main(sys.argv[2:])
    else:
        raise SystemExit("usage: lm12_run.py selftest | dc <args> | dense <args>")


if __name__ == "__main__":
    main()
