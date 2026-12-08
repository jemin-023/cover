#!/usr/bin/env python3
"""Task A3 (D6): External Docker Compose Monitoring Harness.

Monitors the Flower Docker Compose deployment (`code/fl/docker/docker-compose.yml`)
from the host without modifying any application code, Dockerfiles, or Compose files.

Collects:
  1. Container metrics (`docker stats --no-stream` + `docker inspect` / `compose ps`):
     CPU %, current RAM (MiB), peak observed RAM (MiB), status, restart count.
  2. Timing metrics:
     Overall experiment wall-clock, host-observed per-round wall-clock (`t_seen[r] - t_seen[r-1]`),
     server-only `ev["wall_s"]`, per-client `train_s`, and client completion / timeout / failed counts.
  3. Communication metrics:
     Application-reported `up_bytes` / `down_bytes` vs. independently calculated A1 wire payload bytes
     (`2x` `rep+raw` on uplink, `theta + A` on downlink, plus `client_sketch` `W[0..11]` init bytes).

Supports:
  - Live Compose mode (starts/monitors `docker compose`, or attaches with `--attach`).
  - Offline validation mode (`--from-events <jsonl>`) to test event parsing, byte accounting,
    and JSON/CSV report generation when Docker is unavailable.
"""
import argparse
import csv
import datetime as dt
import json
import os
import re
import subprocess
import sys
import time
import uuid

HERE = os.path.dirname(os.path.abspath(__file__))
ROOT = os.path.abspath(os.path.join(HERE, "..", ".."))
DEFAULT_COMPOSE = os.path.join(ROOT, "code", "fl", "docker", "docker-compose.yml")
SERVICES = ["server", "client0", "client1", "client2", "client3", "client4", "dashboard"]

# A1 source-verified GPT-2 small (R=8, L=12) raw float32 payload sizes (bytes)
SKETCH_W12_BYTES = 4 * 56_623_104        # 226,492,416 B per client (once at init)
FIT_A12_BYTES = 4 * 442_368              # 1,769,472 B per planned client per round (downlink)


def _parse_mem_mib(mem_usage_str: str) -> float | None:
    """Parse the 'used' part of Docker's MemUsage (e.g. '1.42GiB / 3GiB' -> 1454.08 MiB)."""
    if not mem_usage_str:
        return None
    used = mem_usage_str.split("/")[0].strip()
    m = re.match(r"^([0-9]+(?:\.[0-9]+)?)\s*([KMGTP]?i?B)$", used, re.IGNORECASE)
    if not m:
        return None
    val = float(m.group(1))
    unit = m.group(2).lower()
    factors = {
        "b": 1.0 / (1024 * 1024),
        "kb": 1000.0 / (1024 * 1024),
        "kib": 1.0 / 1024.0,
        "mb": (1000.0 ** 2) / (1024 * 1024),
        "mib": 1.0,
        "gb": (1000.0 ** 3) / (1024 * 1024),
        "gib": 1024.0,
    }
    return val * factors.get(unit, 1.0)


def _parse_cpu_pct(cpu_str: str) -> float | None:
    if not cpu_str:
        return None
    s = cpu_str.strip().rstrip("%")
    try:
        return float(s)
    except ValueError:
        return None


def _run_json_lines(cmd, env=None):
    r = subprocess.run(cmd, capture_output=True, text=True, env=env)
    if r.returncode != 0:
        return []
    out = []
    for line in r.stdout.splitlines():
        line = line.strip()
        if line:
            try:
                out.append(json.loads(line))
            except json.JSONDecodeError:
                pass
    return out


def _compose_container_map(compose_file: str, project: str, env: dict) -> dict[str, dict]:
    """Return {service: {id, state, restarts}} via `docker compose ps --format json` + `docker inspect`."""
    rows = _run_json_lines(
        ["docker", "compose", "-p", project, "-f", compose_file, "ps", "-a", "--format", "json"],
        env=env,
    )
    info = {}
    for row in rows:
        svc = row.get("Service") or row.get("Name")
        cid = row.get("ID")
        restarts = None
        if cid:
            ins = subprocess.run(
                ["docker", "inspect", "--format", "{{.RestartCount}}", cid],
                capture_output=True, text=True, env=env,
            )
            if ins.returncode == 0:
                try:
                    restarts = int(ins.stdout.strip())
                except ValueError:
                    pass
        if svc:
            info[svc] = {
                "container_id": cid,
                "name": row.get("Name"),
                "state": row.get("State"),
                "status": row.get("Status"),
                "restarts": restarts,
            }
    return info


def _sample_docker_stats(container_names: list[str], env: dict) -> dict[str, dict]:
    if not container_names:
        return {}
    rows = _run_json_lines(
        ["docker", "stats", "--no-stream", "--format", "{{json .}}"] + container_names,
        env=env,
    )
    return {r.get("Name"): r for r in rows if r.get("Name")}


def _read_server_events(compose_file: str, project: str, events_path: str, env: dict) -> list[dict]:
    r = subprocess.run(
        ["docker", "compose", "-p", project, "-f", compose_file, "exec", "-T", "server", "cat", events_path],
        capture_output=True, text=True, env=env,
    )
    if r.returncode != 0 or not r.stdout.strip():
        return []
    evs = []
    for line in r.stdout.splitlines():
        line = line.strip()
        if line:
            try:
                evs.append(json.loads(line))
            except json.JSONDecodeError:
                pass
    return evs


def analyze_events(evs: list[dict], seen_times: dict[int, float] | None, t_start: float | None) -> dict:
    """Compute timing, completion, and application-vs-wire communication summaries from events."""
    run_start = next((e for e in evs if e.get("type") == "run_start"), None)
    rounds = [e for e in evs if e.get("type") == "round"]
    run_end = next((e for e in reversed(evs) if e.get("type") == "run_end"), None)

    round_rows = []
    per_client_train_s = {k: [] for k in range(5)}
    per_client_status_counts = {k: {} for k in range(5)}

    prev_seen = t_start
    for idx, ev in enumerate(evs):
        if ev.get("type") != "round":
            continue
        rnum = int(ev["round"])
        t_host = seen_times.get(idx) if seen_times else None
        host_round_wall_s = (t_host - prev_seen) if (t_host is not None and prev_seen is not None) else None
        if t_host is not None:
            prev_seen = t_host

        clients = ev.get("clients", [])
        train_vals = []
        app_up_sum = 0
        wire_up_sum = 0
        planned_or_reported = 0
        failed_cnt = 0

        for c in clients:
            cid = int(c["cid"])
            st = c["status"]
            per_client_status_counts[cid][st] = per_client_status_counts[cid].get(st, 0) + 1
            if st in ("ok", "crashed"):
                planned_or_reported += 1
                if c.get("train_s") is not None:
                    ts = float(c["train_s"])
                    train_vals.append(ts)
                    per_client_train_s[cid].append(ts)
                if c.get("up_bytes") is not None:
                    ub = int(c["up_bytes"])
                    app_up_sum += ub
                    wire_up_sum += 2 * ub  # Flower transmits both rep and raw (A1 §4)
            elif st == "failed":
                planned_or_reported += 1
                failed_cnt += 1

        app_down = ev.get("down_bytes")
        # Server sends theta (down_bytes) + A (1,769,472 B) to each planned client
        wire_down_total = (
            planned_or_reported * (int(app_down) + FIT_A12_BYTES) if app_down is not None else None
        )
        round_rows.append({
            "round": rnum,
            "server_wall_s": ev.get("wall_s"),
            "host_round_wall_s": host_round_wall_s,
            "train_s_min": min(train_vals) if train_vals else None,
            "train_s_max": max(train_vals) if train_vals else None,
            "straggler_gap_s": (max(train_vals) - min(train_vals)) if len(train_vals) >= 2 else None,
            "n_train_s_present": len(train_vals),
            "n_failed": failed_cnt,
            "app_up_bytes_sum": app_up_sum,
            "wire_up_bytes_est": wire_up_sum,
            "app_down_bytes_per_client": app_down,
            "wire_down_bytes_est_total": wire_down_total,
            "xent": ev["eval"]["xent"] if ev.get("eval") else None,
        })

    # Sketch init wire traffic: 5 clients * 226,492,416 B (once per run)
    sketch_wire_up_bytes_est = 5 * SKETCH_W12_BYTES

    return {
        "run_start": {
            "run_id": run_start.get("run_id") if run_start else None,
            "config": run_start.get("config") if run_start else None,
        },
        "run_end": {
            "ok": run_end.get("ok") if run_end else None,
            "summary": run_end.get("summary") if run_end else None,
        },
        "n_rounds_observed": len(rounds),
        "rounds": round_rows,
        "per_client_summary": {
            str(k): {
                "statuses": per_client_status_counts[k],
                "train_s_count": len(per_client_train_s[k]),
                "train_s_mean": (sum(per_client_train_s[k]) / len(per_client_train_s[k]))
                if per_client_train_s[k] else None,
                "train_s_max": max(per_client_train_s[k]) if per_client_train_s[k] else None,
            }
            for k in range(5)
        },
        "communication_totals": {
            "app_up_bytes_total": sum(r["app_up_bytes_sum"] for r in round_rows),
            "wire_fit_up_bytes_est_total": sum(r["wire_up_bytes_est"] for r in round_rows),
            "wire_sketch_up_bytes_est": sketch_wire_up_bytes_est,
            "wire_fit_down_bytes_est_total": sum(
                r["wire_down_bytes_est_total"] for r in round_rows if r["wire_down_bytes_est_total"] is not None
            ),
        },
        "missing_data_notes": [
            "train_s omitted in events.jsonl if image predates PR #15 (flower_apps.py meta.train_s).",
            "up_bytes/down_bytes omitted if image predates PR #17 (M6).",
            "wire_* estimates reflect A1 raw float32 tensor sizes (excluding gRPC/protobuf headers).",
        ],
    }


def write_outputs(out_dir: str, exp_id: str, summary: dict, container_samples: list[dict]):
    os.makedirs(out_dir, exist_ok=True)
    json_path = os.path.join(out_dir, f"{exp_id}_summary.json")
    with open(json_path, "w", encoding="utf-8") as f:
        json.dump(summary, f, indent=2)

    rounds_csv = os.path.join(out_dir, f"{exp_id}_rounds.csv")
    rounds = summary.get("event_analysis", {}).get("rounds", [])
    if rounds:
        with open(rounds_csv, "w", newline="", encoding="utf-8") as f:
            w = csv.DictWriter(f, fieldnames=list(rounds[0].keys()))
            w.writeheader()
            w.writerows(rounds)

    stats_csv = os.path.join(out_dir, f"{exp_id}_containers.csv")
    if container_samples:
        with open(stats_csv, "w", newline="", encoding="utf-8") as f:
            w = csv.DictWriter(f, fieldnames=list(container_samples[0].keys()))
            w.writeheader()
            w.writerows(container_samples)
    return json_path, rounds_csv, stats_csv


def main() -> int:
    ap = argparse.ArgumentParser(description="External Docker Compose monitoring harness (D6)")
    ap.add_argument("--compose-file", default=DEFAULT_COMPOSE)
    ap.add_argument("--project", default="cover-d6-mon")
    ap.add_argument("--exp-id", default=None)
    ap.add_argument("--out-dir", default=os.path.join(HERE, "out"))
    ap.add_argument("--poll-s", type=float, default=2.0)
    ap.add_argument("--max-wait-s", type=float, default=1800.0)
    ap.add_argument("--attach", action="store_true", help="Monitor existing stack without compose up/down")
    ap.add_argument("--from-events", default=None, help="Offline mode: parse an existing JSONL event file")
    ap.add_argument("--arms", default=None)
    ap.add_argument("--world", default=None)
    ap.add_argument("--seed", type=int, default=None)
    ap.add_argument("--T", type=int, default=None)
    ap.add_argument("--eval-every", type=int, default=None)
    ap.add_argument("--profile", default=None)
    ap.add_argument("--round-timeout", type=float, default=None)
    a = ap.parse_args()

    exp_id = a.exp_id or f"d6_{dt.datetime.now().strftime('%Y%m%d_%H%M%S')}_{uuid.uuid4().hex[:6]}"

    if a.from_events:
        with open(a.from_events, "r", encoding="utf-8") as f:
            evs = [json.loads(line) for line in f if line.strip()]
        summary = {
            "experiment_id": exp_id,
            "mode": "offline_events_parse",
            "timestamp_utc": dt.datetime.now(dt.timezone.utc).isoformat(),
            "source_events": os.path.abspath(a.from_events),
            "containers_peak_ram_mib": {},
            "event_analysis": analyze_events(evs, None, None),
        }
        jp, rp, _ = write_outputs(a.out_dir, exp_id, summary, [])
        print(f"[monitor] offline parse complete: {jp}, {rp}", flush=True)
        return 0

    env = dict(os.environ)
    for key, val in [
        ("COMPOSE_ARMS", a.arms), ("COMPOSE_WORLD", a.world), ("COMPOSE_SEED", a.seed),
        ("COMPOSE_T", a.T), ("COMPOSE_EVAL_EVERY", a.eval_every), ("COMPOSE_PROFILE", a.profile),
        ("COVER_FL_ROUND_TIMEOUT", a.round_timeout),
    ]:
        if val is not None:
            env[key] = str(val)

    events_path = env.get("COVER_FL_EVENTS", "/events/events.jsonl")
    base_cmd = ["docker", "compose", "-p", a.project, "-f", a.compose_file]
    t0 = time.time()
    container_samples = []
    peak_ram_mib = {}
    last_restarts = {}
    last_states = {}
    seen_times = {}
    evs = []

    try:
        if not a.attach:
            print(f"[monitor] starting Compose stack project={a.project}", flush=True)
            subprocess.run(base_cmd + ["up", "-d"], check=True, env=env)

        while time.time() - t0 < a.max_wait_s:
            now = time.time()
            iso = dt.datetime.now(dt.timezone.utc).isoformat()
            cmap = _compose_container_map(a.compose_file, a.project, env)
            names = [v["name"] for v in cmap.values() if v.get("name")]
            smap = _sample_docker_stats(names, env)

            for svc, meta in cmap.items():
                cname = meta.get("name")
                st = smap.get(cname, {})
                mem_mib = _parse_mem_mib(st.get("MemUsage", ""))
                cpu_pct = _parse_cpu_pct(st.get("CPUPerc", ""))
                if mem_mib is not None:
                    peak_ram_mib[svc] = max(peak_ram_mib.get(svc, 0.0), mem_mib)
                if meta.get("restarts") is not None:
                    last_restarts[svc] = meta["restarts"]
                last_states[svc] = meta.get("state")
                container_samples.append({
                    "timestamp_utc": iso,
                    "elapsed_s": round(now - t0, 3),
                    "service": svc,
                    "container_name": cname,
                    "state": meta.get("state"),
                    "restarts": meta.get("restarts"),
                    "cpu_pct": cpu_pct,
                    "mem_mib": round(mem_mib, 3) if mem_mib is not None else None,
                })

            cur_evs = _read_server_events(a.compose_file, a.project, events_path, env)
            if cur_evs:
                evs = cur_evs
                for i in range(len(evs)):
                    seen_times.setdefault(i, now)

            if any(e.get("type") == "run_end" for e in evs):
                break
            srv_state = cmap.get("server", {}).get("state")
            if srv_state in ("exited", "dead") and len(evs) > 0:
                break
            time.sleep(a.poll_s)
    finally:
        total_wall_s = time.time() - t0
        if not a.attach:
            subprocess.run(base_cmd + ["down", "-v", "--remove-orphans"], env=env, capture_output=True)

    summary = {
        "experiment_id": exp_id,
        "mode": "live_compose",
        "timestamp_utc": dt.datetime.now(dt.timezone.utc).isoformat(),
        "total_compose_wall_s": round(total_wall_s, 3),
        "containers_detected": sorted(last_states.keys()),
        "containers_last_state": last_states,
        "containers_restarts": last_restarts,
        "containers_peak_ram_mib": {k: round(v, 3) for k, v in sorted(peak_ram_mib.items())},
        "event_analysis": analyze_events(evs, seen_times, t0),
    }
    jp, rp, sp = write_outputs(a.out_dir, exp_id, summary, container_samples)
    print(f"[monitor] done in {total_wall_s:.1f}s -> {jp}, {rp}, {sp}", flush=True)
    return 0


if __name__ == "__main__":
    sys.exit(main())
