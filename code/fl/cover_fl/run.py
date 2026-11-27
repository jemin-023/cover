"""PROTECTED FILE (Jemin). CLI: one run -> JSONL event stream (code/fl/SPEC.md section 8). run_one() is also used by
compare.py (M3)."""
import argparse, importlib.util, json, os, sys


def resolve_engine(engine):
    """'auto' = Flower when Ray is installed (Linux, Windows with Python <= 3.12), else the in-process engine."""
    if engine != "auto":
        return engine
    return "flower" if importlib.util.find_spec("ray") is not None else "inprocess"


def parse(argv=None):
    ap = argparse.ArgumentParser(prog="python -m cover_fl.run")
    ap.add_argument("--engine", choices=["auto", "inprocess", "flower"], default="auto")
    ap.add_argument("--world", default="X"); ap.add_argument("--arm", default="COVER-clip")
    ap.add_argument("--seed", type=int, default=100); ap.add_argument("--T", type=int, default=40)
    ap.add_argument("--eval-every", type=int, default=5); ap.add_argument("--lr0", type=float, default=0.2)
    ap.add_argument("--decay", type=float, default=20.0)
    ap.add_argument("--eta-s", type=float, default=None); ap.add_argument("--beta", type=float, default=None)
    ap.add_argument("--profile", default="full"); ap.add_argument("--device", default="cpu")
    ap.add_argument("--fail", default=""); ap.add_argument("--out", required=True)
    return ap.parse_args(argv)


def run_one(cfg, engine, out):
    from . import core
    if resolve_engine(engine) == "flower":
        from . import flower_apps
        evs = flower_apps.run_flower(cfg)
    else:
        evs = core.simulate_inprocess(cfg)
    os.makedirs(os.path.dirname(os.path.abspath(out)), exist_ok=True)
    with open(out, "w") as f:
        for e in evs:
            f.write(json.dumps(e) + "\n")
    return evs


def main(argv=None):
    from . import core
    a = parse(argv)
    cfg = core.RunConfig.from_flat(dict(world=a.world, arm=a.arm, seed=a.seed, T=a.T, lr0=a.lr0, decay=a.decay,
                                        eval_every=a.eval_every, eta_s=a.eta_s if a.eta_s is not None else core.resolve_hp(a.world, a.arm)[0],
                                        beta=a.beta if a.beta is not None else core.resolve_hp(a.world, a.arm)[1],
                                        profile=a.profile, device=a.device, fail=a.fail))
    evs = run_one(cfg, a.engine, a.out)
    print(json.dumps({k: evs[-1]["summary"].get(k) for k in ("xent", "worst", "weak")}))
    return 0 if evs[-1]["ok"] else 1


if __name__ == "__main__":
    sys.exit(main())
