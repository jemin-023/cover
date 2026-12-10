"""Build replay streams (cover-fl/v1) for the dashboard from recorded GPT-2 campaign rows.

    py code/fl/dashboard/make_replay.py          (needs numpy; not needed at demo time)

What is real: per-device loss at every recorded evaluation, the untrained baseline, the final summary (all copied from
code/results/lm/), and the per-round device schedule. The schedule is recomputed with the reference code's own functions
and must reproduce the row's recorded `steps` totals exactly, otherwise the build stops.

What was never recorded: accuracy per evaluation, report/theta norms, round wall time. The schema requires these keys, so
they are written as 0.0 and listed in run_start.replay.not_recorded; the dashboard must not draw them.
"""
import ast
import importlib.util
import json
import math
import pathlib

import numpy as np

HERE = pathlib.Path(__file__).resolve().parent
REPO = HERE.parents[2]
LM = REPO / "code" / "lm"
RESULTS = REPO / "code" / "results" / "lm"
OUT = HERE / "replays"

ROW_FILES = ("lm9dev_wk00.jsonl", "lm9dev_wk10.jsonl")
ARMS = ("FedAvg-n", "FedNova-clip", "COVER-clip", "COVER-rtr2-r0-clip")
SESSIONS = {
    ("X", 140): "Devices differ, typical seed",
    ("X", 148): "Devices differ, seed where plain COVER blows up",
    ("H", 159): "Devices half alike, seed where plain COVER blows up",
}
NOT_RECORDED = ["acc", "report_norm", "theta_norm", "wall_s"]


def _extract(path, names, ns):
    """Exec only the named top-level assignments/functions of a module (the modules import torch; we do not need it)."""
    for node in ast.parse(path.read_text(encoding="utf-8")).body:
        if isinstance(node, ast.FunctionDef):
            hit = node.name in names
        elif isinstance(node, ast.Assign):
            ids = {n.id for t in node.targets for n in ast.walk(t) if isinstance(n, ast.Name)}
            hit = bool(ids & names)
        else:
            hit = False
        if hit:
            exec(compile(ast.Module([node], []), str(path), "exec"), ns)
    return ns


def reference():
    ns = {"np": np}
    _extract(LM / "fedlora.py", {"K", "DOMAINS", "N_TRAIN", "TAU", "TOP_K", "LOWEST", "AVAIL", "MIDDROP",
                                 "macs_per_token", "C_RATIO_MACS", "C_RATIO_CKPT", "C_RATIO", "alloc"}, ns)
    _extract(LM / "fedlora_dc.py", {"WSPEC", "apply_depart", "eval_marks"}, ns)
    return ns


def load_events_module():
    spec = importlib.util.spec_from_file_location("cover_fl_events", HERE.parent / "cover_fl" / "events.py")
    mod = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(mod)
    return mod


def schedule(ref, world, arm, seed, T):
    """[[(status, steps, lowest)] per client] per round; same draws as core.ServerLogic / fedlora.run."""
    K = ref["K"]
    rng = np.random.default_rng(seed)
    present = rng.random((T, K)) < ref["AVAIL"]
    drop, frac = rng.random((T, K)) < ref["MIDDROP"], rng.random((T, K))
    present = ref["apply_depart"](present, ref["WSPEC"][world].get("depart"), T)
    U = np.random.default_rng([seed, 3]).random((T, K))
    alloc_arm = "COVER" if arm.startswith("COVER") else arm
    rounds = []
    for t in range(T):
        row = []
        for k in range(K):
            if not present[t, k]:
                row.append(("absent", 0, None))
                continue
            steps, low = ref["alloc"](alloc_arm, k, t, U)
            status = "ok"
            if steps and drop[t, k]:
                status, steps = "crashed", int(frac[t, k] * steps)
                if arm == "FedAvg-n":
                    steps = 0
            row.append((status, int(steps), int(low)) if steps else ("skipped", 0, None))
        rounds.append(row)
    return rounds


def build(ref, row, source):
    K, L, T = ref["K"], ref["L"], int(row["T"])
    world, arm, seed = row["world"], row["arm"], int(row["seed"])
    sched = schedule(ref, world, arm, seed, T)
    totals = [sum(r[k][1] for r in sched) for k in range(K)]
    if totals != row["steps"]:
        raise SystemExit(f"{world} {arm} s{seed}: schedule gives steps {totals}, recorded row says {row['steps']}")
    hist = {int(t) + 1: ce for t, ce in row["hist"]}
    marks, _ = ref["eval_marks"](T, 5)
    if set(hist) != set(marks):
        raise SystemExit(f"{world} {arm} s{seed}: evaluation rounds {sorted(hist)} != {sorted(marks)}")

    run_id = f"replay-{world}-{arm}-s{seed}"
    head = {"schema": "cover-fl/v1", "run_id": run_id}
    n_train = ref["WSPEC"][world].get("n", ref["N_TRAIN"])
    evs = [{**head, "type": "run_start", "time": 0.0,
            "config": {"world": world, "arm": arm, "seed": seed, "T": T, "lr0": row["lr0"], "decay": row["decay"],
                       "eval_every": 5, "hp": row["hp"], "profile": "full", "device": "cuda", "engine": "inprocess"},
            "clients": [{"cid": k, "domain": ref["DOMAINS"][k], "n_train": int(n_train[k]), "tau": int(ref["TAU"][k]),
                         "lowest": int(ref["LOWEST"][k]), "avail": float(ref["AVAIL"][k]),
                         "middrop": float(ref["MIDDROP"][k])} for k in range(K)],
            "base_eval": {"ce": row["base_pc"], "acc": row["base_acc"]},
            "replay": {"title": SESSIONS[(world, seed)], "source": source, "not_recorded": NOT_RECORDED}}]
    for t, entries in enumerate(sched):
        ce = hist.get(t + 1)
        ev = None if ce is None else {"ce": ce, "acc": [0.0] * K, "xent": float(np.mean(ce)),
                                      "worst": float(max(ce)), "weak": float(np.mean(ce[3:]))}
        evs.append({**head, "type": "round", "round": t + 1, "lr": row["lr0"] / (1 + t / row["decay"]),
                    "clients": [{"cid": k, "status": s, "steps": n, "lowest": low,
                                 "report_norm": 0.0 if n else None} for k, (s, n, low) in enumerate(entries)],
                    "reporters_per_block": [sum(1 for s, n, low in entries if n and low <= l) for l in range(L)],
                    "theta_norm": 0.0, "eval": ev, "wall_s": 0.0})
    keep = ("xent", "worst", "weak", "mixt", "acc", "pc", "steps")
    evs.append({**head, "type": "run_end", "ok": True, "summary": {k: row[k] for k in keep}})
    return evs


def main():
    ref, EV = reference(), load_events_module()
    rows = {}
    for name in ROW_FILES:
        for line in (RESULTS / name).read_text(encoding="utf-8").splitlines():
            r = json.loads(line)
            if (r["world"], r["seed"]) in SESSIONS and r["arm"] in ARMS and r.get("deploy") == "plain":
                rows[(r["world"], r["seed"], r["arm"])] = (r, f"code/results/lm/{name}")
    OUT.mkdir(exist_ok=True)
    for world, seed in SESSIONS:
        for arm in ARMS:
            row, source = rows[(world, seed, arm)]
            evs = build(ref, row, source)
            EV.validate_stream(evs, row["T"])
            assert math.isclose(evs[-1]["summary"]["xent"], row["xent"])
            path = OUT / f"{world}_{arm}_s{seed}.jsonl"
            path.write_text("".join(json.dumps(e) + "\n" for e in evs), encoding="utf-8", newline="\n")
            print(f"{path.name}: {len(evs)} events, schedule matches recorded steps {row['steps']}")
    print(f"C_RATIO = {ref['C_RATIO']:.4f}")


if __name__ == "__main__":
    main()
