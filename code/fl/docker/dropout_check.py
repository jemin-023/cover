#!/usr/bin/env python3
"""Kill test for the deployment demo (SPEC section 10): kill one client (the victim, client3 by default) during a
planned round, restart it, check that the run survives and the victim rejoins.

  python code/fl/docker/dropout_check.py                       # docker compose (default; needs the cover-fl:cpu image)
  python code/fl/docker/dropout_check.py --backend local       # SuperLink + 5 SuperNodes as local processes (no Docker)
  py code/fl/docker/dropout_check.py --victim 2 --kill-after-round 2 --restart-after-round 3 --compose-file ... (stage)

Asserts
  (a) the run reaches run_end ok and validate_stream passes;
  (b) the victim is `failed` only in rounds that overlap the time it was down (and in all planned rounds of that time);
  (c) rounds with the victim failed cost at most one extra timeout in total over a typical round (first miss only);
  (d) the victim is `ok` again in a round after the restart;
  (f) no other client is ever `failed` (the 0.5-CPU client4 is slow but alive);
  (e) the numbers equal the reference with the same failure pattern (core.simulate_inprocess with cfg.fail = the
      (t, k) pairs that failed), up to CE_TOL, when --reference is given. By default (e) runs inside the image with
      the working tree's cover_fl and docker code mounted and Hugging Face offline, never on the host (a Windows host
      may have torch but not the image's versions).

The script watches /events/events.jsonl and timestamps each event when it appears (polling, 0.5 s). Exit code 0 = pass.
"""
import argparse
import json
import os
import shutil
import signal
import subprocess
import sys
import tempfile
import time

import arm_hp  # sys.path[0] is this folder

HERE = os.path.dirname(os.path.abspath(__file__))
FL_DIR = os.path.dirname(HERE)
COMPOSE = os.path.join(HERE, "docker-compose.yml")


def say(*a):
    print("[dropout_check]", *a, flush=True)


class Compose:
    """docker compose backend: the stack of docker-compose.yml, one arm, T rounds."""

    def __init__(self, env, project, files=None):
        self.env, self.project = {**os.environ, **env}, project
        self.base = ["docker", "compose", "-p", project] + [x for f in (files or [COMPOSE]) for x in ("-f", f)]

    def up(self):
        subprocess.run(self.base + ["up", "-d"], check=True, env=self.env)

    def kill(self, k):
        subprocess.run(self.base + ["kill", f"client{k}"], check=True, env=self.env)

    def start(self, k):
        subprocess.run(self.base + ["start", f"client{k}"], check=True, env=self.env)

    def read_events(self):
        r = subprocess.run(self.base + ["exec", "-T", "server", "cat", "/events/events.jsonl"], env=self.env,
                           capture_output=True, text=True)
        if r.returncode == 0:
            return r.stdout
        # the server container exits right after the last arm: read the named volume instead
        r = subprocess.run(["docker", "run", "--rm", "-v", f"{self.project}_events:/events:ro", "cover-fl:cpu", "cat",
                            "/events/events.jsonl"], capture_output=True, text=True)
        return r.stdout if r.returncode == 0 else ""

    def server_alive(self):
        r = subprocess.run(self.base + ["ps", "-q", "server"], env=self.env, capture_output=True, text=True)
        return bool(r.stdout.strip())

    def logs(self):
        r = subprocess.run(self.base + ["logs", "--no-color", "server"], env=self.env, capture_output=True, text=True)
        return r.stdout + r.stderr

    def down(self):
        subprocess.run(self.base + ["down", "-v", "--remove-orphans"], env=self.env, capture_output=True)


class Local:
    """Same topology without Docker: flower-superlink, 5 flower-supernode processes, `flwr run` (for hosts without Docker)."""

    def __init__(self, env, project, files=None):
        self.work = tempfile.mkdtemp(prefix="dropout_")
        self.events = os.path.join(self.work, "events.jsonl")
        self.env = {**os.environ, "PYTHONPATH": FL_DIR, "COVER_FL_EVENTS": self.events,
                    "COVER_FL_ROUND_TIMEOUT": env["COVER_FL_ROUND_TIMEOUT"], "FLWR_HOME": os.path.join(self.work, "flwr"),
                    "COVER_FL_THREADS": "2", "HF_HUB_OFFLINE": "1"}
        self.cfg = env
        self.procs = {}
        self.log = open(os.path.join(self.work, "server.log"), "w")

    CPU_PCT = [200, 150, 100, 75, 50]      # docker-compose.yml `cpus:` of client0..4, as systemd CPUQuota

    def _node(self, k):
        cap = ["systemd-run", "--user", "--scope", "-q", "-p", f"CPUQuota={self.CPU_PCT[k]}%"] \
            if shutil.which("systemd-run") else []
        self.procs[k] = subprocess.Popen(
            cap + ["flower-supernode", "--insecure", "--superlink", "127.0.0.1:8000", "--node-config",
             f"partition-id={k} num-partitions=5", "--port", str(9100 + k)], env=self.env, stdout=self.log, stderr=subprocess.STDOUT,
            start_new_session=True)

    def up(self):
        os.makedirs(self.env["FLWR_HOME"], exist_ok=True)
        subprocess.run(["cp", os.path.join(FL_DIR, "flwr_app", "flwr-config.toml"),
                        os.path.join(self.env["FLWR_HOME"], "config.toml")], check=True)
        # flwr-config.toml points at server:8000; use localhost instead
        p = os.path.join(self.env["FLWR_HOME"], "config.toml")
        txt = open(p).read().replace("server:8000", "127.0.0.1:8000")
        open(p, "w").write(txt)
        self.sl = subprocess.Popen(["flower-superlink", "--insecure", "--disable-runtime-dependency-installation",
                                    "--host", "127.0.0.1"], env=self.env, stdout=self.log, stderr=subprocess.STDOUT,
                                   start_new_session=True)
        time.sleep(4)
        for k in range(5):
            self._node(k)
        time.sleep(8)
        c = self.cfg
        run_cfg = (f'world="{c["COMPOSE_WORLD"]}" arm="{c["COMPOSE_ARMS"]}" seed={c["COMPOSE_SEED"]} T={c["COMPOSE_T"]} '
                   f'eval_every=1 profile="{c["COMPOSE_PROFILE"]}"'
                   + arm_hp.run_config(c["COMPOSE_WORLD"], c["COMPOSE_ARMS"]))   # same server step as compose_server.py
        subprocess.run(["flwr", "run", os.path.join(FL_DIR, "flwr_app"), "local-deployment", "--run-config", run_cfg],
                       check=True, env=self.env, stdout=self.log, stderr=subprocess.STDOUT)

    def kill(self, k):
        os.killpg(self.procs[k].pid, signal.SIGKILL)     # SIGKILL: the SuperLink only notices after missed heartbeats
        self.procs[k].wait()

    def start(self, k):
        self._node(k)

    def read_events(self):
        return open(self.events).read() if os.path.exists(self.events) else ""

    def server_alive(self):
        return self.sl.poll() is None

    def logs(self):
        self.log.flush()
        return open(os.path.join(self.work, "server.log")).read()

    def down(self):
        for p in list(self.procs.values()) + [self.sl]:
            try:
                os.killpg(p.pid, signal.SIGKILL)
            except Exception:
                pass


def parse(text):
    out = []
    for line in text.splitlines():
        try:
            out.append(json.loads(line))
        except json.JSONDecodeError:
            pass          # a half-written last line
    return out


def reference_problems(evs, a):
    """(e) Same failure pattern in core.simulate_inprocess -> same statuses, same per-client CE (<= 2e-4)."""
    import numpy as np
    import torch
    from cover_fl import core
    import arm_hp                                   # sys.path[0] is this folder (host and image alike)
    # the clients run with COVER_FL_THREADS torch threads (2); the reference must too (summation order, see README)
    torch.set_num_threads(int(os.environ.get("COVER_FL_THREADS", "2")))
    rounds = [e for e in evs if e.get("type") == "round"]
    end = [e for e in evs if e.get("type") == "run_end"][-1]
    failed = tuple((int(e["round"]) - 1, k) for e in rounds for k, c in enumerate(e["clients"])
                   if c["status"] == "failed")
    hp = arm_hp.hp(a.world, a.arm) or core.resolve_hp(a.world, a.arm)   # FedAvg-n: the server's own default
    cfg = core.RunConfig(world=a.world, arm=a.arm, seed=a.seed, T=a.T, eval_every=1, eta_s=hp[0], beta=hp[1],
                         profile=a.profile, device="cpu", lr0=0.2, decay=20.0, fail=failed)
    ref = core.simulate_inprocess(cfg)
    out = []
    for rf, ri in zip(rounds, [e for e in ref if e.get("type") == "round"]):
        if [c["status"] for c in rf["clients"]] != [c["status"] for c in ri["clients"]]:
            out.append(f"(e) statuses differ from the reference in round {rf['round']}")
    d = float(np.max(np.abs(np.array(end["summary"]["pc"]) - np.array(ref[-1]["summary"]["pc"]))))
    say(f"(e) fail pattern {failed}: max |pc - reference pc| = {d:.2e}")
    if d > 2e-4:
        out.append(f"(e) numbers differ from the reference by {d:.2e} > 2e-4")
    return out


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--compare", default=None, help="only run (e) on this events JSON (used inside the image)")
    ap.add_argument("--backend", choices=["compose", "local"], default="compose")
    ap.add_argument("--timeout", type=float, default=20.0, help="COVER_FL_ROUND_TIMEOUT (s)")
    ap.add_argument("--T", type=int, default=10)
    ap.add_argument("--world", default="X")
    ap.add_argument("--arm", default="COVER-clip")
    ap.add_argument("--seed", type=int, default=100)
    ap.add_argument("--profile", default="tiny")
    ap.add_argument("--victim", type=int, default=3, choices=range(5), metavar="K",
                    help="client to kill and restart (default 3; the stage kills client 2)")
    ap.add_argument("--kill-after-round", type=int, default=4,
                    help="kill the victim when the event of this round (1-based) appears; with the default run (X, "
                         "COVER-clip, seed 100, tiny profile) client3 reports (ok) in rounds 1, 6, 8 and is planned in "
                         "round 5, which the kill hits")
    ap.add_argument("--restart-after-round", type=int, default=5, help="restart the victim when this round's event appears")
    ap.add_argument("--compose-file", action="append", default=None, metavar="FILE",
                    help="compose file, repeatable; replaces the default docker-compose.yml (pass it first, then the "
                         "stage override)")
    ap.add_argument("--reference", action="store_true", help="also compare with core.simulate_inprocess(cfg.fail)")
    ap.add_argument("--compare-in-container", action=argparse.BooleanOptionalAction, default=True,
                    help="run (e) inside cover-fl:cpu with the working tree mounted (default); --no-compare-in-container "
                         "runs it on this host if cover_fl imports")
    ap.add_argument("--out", default=None, help="write the timeline JSON here, and the raw events to <out minus .json>.jsonl")
    ap.add_argument("--run-timeout", type=float, default=1500.0)
    a = ap.parse_args()
    V = a.victim
    if a.out:      # fail now, not after a 15-minute run
        os.makedirs(os.path.dirname(os.path.abspath(a.out)), exist_ok=True)
    if a.compare:
        sys.path.insert(0, FL_DIR)
        probs = reference_problems(json.load(open(a.compare)), a)
        say("PASS" if not probs else "FAIL: " + "; ".join(probs))
        return 1 if probs else 0

    env = {"COVER_FL_ROUND_TIMEOUT": str(a.timeout), "COMPOSE_ARMS": a.arm, "COMPOSE_WORLD": a.world,
           "COMPOSE_SEED": str(a.seed), "COMPOSE_T": str(a.T), "COMPOSE_PROFILE": a.profile, "COMPOSE_EVAL_EVERY": "1"}
    be = (Compose if a.backend == "compose" else Local)(env, "dropout-check", a.compose_file)
    t_start = time.time()
    seen_at, evs = {}, []          # event index -> host time it was first seen
    killed_at = restarted_at = None
    try:
        be.up()
        say("stack up; waiting for the run")
        while time.time() - t_start < a.run_timeout:
            txt = be.read_events()
            if txt:
                evs = parse(txt)
            for i in range(len(evs)):
                seen_at.setdefault(i, time.time())
            rounds = [e for e in evs if e.get("type") == "round"]
            if killed_at is None and len(rounds) >= a.kill_after_round:
                say(f"round {a.kill_after_round} done -> killing client{V}")
                be.kill(V)
                killed_at = time.time()
            elif killed_at is not None and restarted_at is None and len(rounds) >= a.restart_after_round:
                say(f"round {a.restart_after_round} done -> restarting client{V}")
                be.start(V)
                restarted_at = time.time()
            if any(e.get("type") == "run_end" for e in evs):
                break
            if not be.server_alive():
                break
            time.sleep(0.5)
    finally:
        logs = be.logs()
        be.down()

    from_events = [e for e in evs if e.get("type") == "round"]
    problems = []
    end = [e for e in evs if e.get("type") == "run_end"]
    # (a)
    if not end or not end[-1].get("ok"):
        problems.append("(a) no run_end ok")
    if killed_at is None:
        problems.append(f"client{V} was never killed (the run ended first)")
    # timeline: round r's wall time = gap between the previous event and this one, as seen by the poller
    t_round = []
    for i, e in enumerate(evs):
        if e.get("type") == "round":
            prev = seen_at[i - 1] if i > 0 else t_start
            t_round.append(dict(round=e["round"], dt=round(seen_at[i] - prev, 1), seen=seen_at[i],
                                victim=e["clients"][V]["status"]))
    say(f"round timeline (round, seconds, client{V} status):")
    for r in t_round:
        say(f"  round {r['round']}: {r['dt']:6.1f} s  client{V}={r['victim']}")
    grace = 60.0     # a restarted container needs time to load, register and answer hello
    down_end = (restarted_at + grace) if restarted_at else float("inf")
    for r in t_round:                                   # (b) failed only in rounds that overlap the down time
        start = r["seen"] - r["dt"]
        if r["victim"] == "failed" and not (killed_at and r["seen"] > killed_at and start < down_end):
            problems.append(f"(b) client{V} failed in round {r['round']} outside the time it was down")
    if killed_at and not any(r["victim"] == "failed" for r in t_round):
        problems.append(f"(b) the kill never hit a planned round of client{V} (no `failed` seen): raise --T or change --seed")
    ok_again = [r for r in t_round if r["victim"] == "ok" and restarted_at and r["seen"] > restarted_at]
    if restarted_at and not ok_again:                   # (d)
        problems.append(f"(d) client{V} never reported ok after the restart")
    if ok_again:
        for r in t_round:
            if r["victim"] == "failed" and r["round"] > ok_again[0]["round"]:
                problems.append(f"(b) client{V} failed in round {r['round']} after it had rejoined")
    for e in from_events:                               # slow-but-alive clients (0.5 CPU) must never be marked failed
        for c in e["clients"]:
            if c["cid"] != V and c["status"] == "failed":
                problems.append(f"(f) client{c['cid']} marked failed in round {e['round']} although it was never killed")
    waits = [r for r in t_round if r["victim"] == "failed"]  # (c)
    normal = sorted(r["dt"] for r in t_round if r["victim"] != "failed")
    base = normal[len(normal) // 2] if normal else 0.0     # typical round time on this host (noisy on shared CI)
    excess = sum(max(0.0, r["dt"] - base) for r in waits)
    say(f"typical round {base:.1f} s; extra time spent in rounds with client{V} failed: {excess:.1f} s (limit "
        f"{a.timeout + 15:.0f} s = one timeout for the first miss + noise)")
    if excess > a.timeout + 15.0:
        problems.append(f"(c) rounds with client{V} failed took {excess:.1f} s more than a typical round; only the first "
                        f"miss may cost one timeout ({a.timeout} s)")
    for r in waits:
        if r["dt"] > base + a.timeout + 25.0:
            problems.append(f"(c) round {r['round']} took {r['dt']} s (typical {base:.1f} s + timeout {a.timeout} s + 25 s)")
    # validate_stream, reference
    try:
        sys.path.insert(0, FL_DIR)
        from cover_fl import events as EV
        EV.validate_stream(evs, a.T)
        say("validate_stream PASSED")
    except ImportError:
        say("cover_fl not importable here: validate_stream skipped (the server already ran it in compose)")
    except Exception as e:  # noqa: BLE001
        problems.append(f"validate_stream: {e}")
    if a.reference:
        host = False
        if not a.compare_in_container or a.backend == "local":
            try:
                import cover_fl  # noqa: F401
                host = True
            except ImportError:
                pass
        if host:
            problems += reference_problems(evs, a)
        else:                      # in the image, with the working tree's code, offline
            say("(e) running the reference comparison inside cover-fl:cpu")
            with tempfile.TemporaryDirectory() as d:
                json.dump(evs, open(os.path.join(d, "events.json"), "w"))
                os.chmod(d, 0o755)
                mounts = ["-v", f"{d}:/out:ro", "-v", f"{os.path.join(FL_DIR, 'cover_fl')}:/workspace/code/fl/cover_fl:ro",
                          "-v", f"{HERE}:/workspace/code/fl/docker:ro"]
                offline = [x for k in ("HF_HUB_OFFLINE", "TRANSFORMERS_OFFLINE", "HF_DATASETS_OFFLINE") for x in ("-e", f"{k}=1")]
                r = subprocess.run(["docker", "run", "--rm", *mounts, *offline, "cover-fl:cpu", "python",
                                    "docker/dropout_check.py", "--compare", "/out/events.json", "--world", a.world,
                                    "--arm", a.arm, "--seed", str(a.seed), "--T", str(a.T), "--profile", a.profile],
                                   capture_output=True, text=True)
                print(r.stdout + r.stderr)
                if r.returncode != 0:
                    problems.append("(e) reference comparison failed (see output above)")
    if a.out:
        with open(os.path.splitext(a.out)[0] + ".jsonl", "w", encoding="utf-8") as f:   # down -v deleted the volume
            f.writelines(json.dumps(e) + "\n" for e in evs)
        json.dump(dict(timeout=a.timeout, victim=V, killed_after_s=killed_at and round(killed_at - t_start, 1),
                       restarted_after_s=restarted_at and round(restarted_at - t_start, 1),
                       rounds=[{k: v for k, v in r.items() if k not in ("seen", "down")} for r in t_round],
                       problems=problems), open(a.out, "w"), indent=1)
    roster = [l for l in logs.splitlines() if "[roster]" in l]
    for l in roster:
        say("server:", l.strip())
    if problems:
        say("FAIL")
        for p in problems:
            say(" -", p)
        print(logs[-4000:])
        return 1
    say("PASS")
    return 0


if __name__ == "__main__":
    sys.exit(main())
