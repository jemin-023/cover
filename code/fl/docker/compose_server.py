"""Compose orchestrator for the Flower M5b deployment demo.

Starts `flower-superlink`, configures `$FLWR_HOME/config.toml` from
`flwr_app/flwr-config.toml`, runs each requested arm via `flwr run`, validates
the emitted event stream with `cover_fl.events.validate_stream`, and archives
each arm's JSONL stream under `/events/` so subsequent runs do not overwrite
earlier arms.
"""
import json
import os
import shutil
import socket
import subprocess
import sys
import time

from cover_fl import events as EV

import arm_hp  # sys.path[0] is this folder


def _wait_for_port(host: str, port: int, timeout_s: float = 60.0) -> None:
    deadline = time.time() + timeout_s
    while time.time() < deadline:
        try:
            with socket.create_connection((host, port), timeout=1.0):
                return
        except OSError:
            time.sleep(0.5)
    raise RuntimeError(f"SuperLink did not open {host}:{port} within {timeout_s}s")


def _install_flwr_config() -> None:
    flwr_home = os.environ.get("FLWR_HOME") or os.path.expanduser("~/.flwr")
    os.makedirs(flwr_home, exist_ok=True)
    src = "/workspace/code/fl/flwr_app/flwr-config.toml"
    dst = os.path.join(flwr_home, "config.toml")
    shutil.copyfile(src, dst)
    print(f"[server] installed Flower config: {dst}", flush=True)


def _read_events(path: str) -> list[dict]:
    if not os.path.exists(path):
        return []
    out = []
    with open(path, "r", encoding="utf-8") as f:
        for line in f:
            line = line.strip()
            if line:
                out.append(json.loads(line))
    return out


def _wait_for_run_end(events_path: str, arm: str, timeout_s: float = 1800.0) -> list[dict]:
    deadline = time.time() + timeout_s
    seen = 0
    while time.time() < deadline:
        try:
            evs = _read_events(events_path)
        except json.JSONDecodeError:
            time.sleep(0.5)
            continue
        while seen < len(evs):
            ev = evs[seen]
            typ = ev.get("type")
            if typ == "run_start":
                print(f"[server] {arm}: run_start (engine={ev['config'].get('engine')})", flush=True)
            elif typ == "round":
                statuses = [f"{c['cid']}:{c['status']}" for c in ev["clients"]]
                ev_str = f"xent={ev['eval']['xent']:.4f}" if ev.get("eval") else "eval=None"
                print(f"[server] {arm}: round {ev['round']} [{', '.join(statuses)}] {ev_str}", flush=True)
            elif typ == "run_end":
                print(f"[server] {arm}: run_end ok={ev.get('ok')} summary={ev.get('summary')}", flush=True)
                return evs
            seen += 1
        time.sleep(1.0)
    raise TimeoutError(f"Timed out after {timeout_s}s waiting for {arm} run_end in {events_path}")


def _drop_to_appuser() -> None:
    """If started as root to fix named-volume ownership on /events, drop to appuser (1000:1000)."""
    if os.geteuid() == 0:
        os.makedirs("/events", exist_ok=True)
        os.chown("/events", 1000, 1000)
        os.initgroups("appuser", 1000)
        os.setgid(1000)
        os.setuid(1000)
        os.environ["HOME"] = "/home/appuser"
        os.environ["USER"] = "appuser"


def main() -> int:
    _drop_to_appuser()
    events_path = os.environ.get("COVER_FL_EVENTS", "/events/events.jsonl")
    events_dir = os.path.dirname(os.path.abspath(events_path))
    os.makedirs(events_dir, exist_ok=True)

    arms = [a.strip() for a in os.environ.get("COMPOSE_ARMS", "FedAvg-n,COVER-clip").split(",") if a.strip()]
    world = os.environ.get("COMPOSE_WORLD", "X")
    seed = int(os.environ.get("COMPOSE_SEED", "100"))
    T = int(os.environ.get("COMPOSE_T", "12"))
    eval_every = int(os.environ.get("COMPOSE_EVAL_EVERY", "3"))
    profile = os.environ.get("COMPOSE_PROFILE", "demo")
    run_timeout = float(os.environ.get("COMPOSE_RUN_TIMEOUT", "1800"))

    _install_flwr_config()

    superlink_cmd = [
        "flower-superlink",
        "--insecure",
        "--disable-runtime-dependency-installation",
        "--host",
        "0.0.0.0",
    ]
    print(f"[server] starting SuperLink: {' '.join(superlink_cmd)}", flush=True)
    sl_proc = subprocess.Popen(superlink_cmd)

    try:
        _wait_for_port("127.0.0.1", 8000, timeout_s=60.0)
        print("[server] SuperLink listening on 0.0.0.0:8000", flush=True)

        # Give SuperNodes a brief window to connect after healthcheck opens.
        time.sleep(float(os.environ.get("COMPOSE_STARTUP_DELAY", "5")))

        for arm in arms:
            if os.path.exists(events_path):
                os.remove(events_path)

            # explicit server step per arm (arm_hp); never for FedAvg-n, which has none
            run_cfg = (f'world="{world}" arm="{arm}" seed={seed} T={T} eval_every={eval_every} profile="{profile}"'
                       + arm_hp.run_config(world, arm))
            cmd = ["flwr", "run", "/workspace/code/fl/flwr_app", "local-deployment", "--run-config", run_cfg]
            print(f"[server] submitting {arm}: {' '.join(cmd)}", flush=True)
            res = subprocess.run(cmd, check=False, capture_output=True, text=True)
            if res.stdout.strip():
                print(res.stdout.strip(), flush=True)
            if res.stderr.strip():
                print(res.stderr.strip(), file=sys.stderr, flush=True)
            if res.returncode != 0:
                raise RuntimeError(f"flwr run failed for {arm} with exit code {res.returncode}")

            evs = _wait_for_run_end(events_path, arm, timeout_s=run_timeout)
            EV.validate_stream(evs, T)
            print(f"[server] {arm}: validate_stream(events, {T}) PASSED ({len(evs)} events)", flush=True)

            archive_path = os.path.join(events_dir, f"{world}_{arm}_s{seed}.jsonl")
            shutil.copyfile(events_path, archive_path)
            print(f"[server] {arm}: archived events to {archive_path}", flush=True)

        print("[server] all arms completed and validated successfully.", flush=True)
        return 0
    finally:
        if sl_proc.poll() is None:
            sl_proc.terminate()
            try:
                sl_proc.wait(timeout=10)
            except subprocess.TimeoutExpired:
                sl_proc.kill()


if __name__ == "__main__":
    sys.exit(main())
