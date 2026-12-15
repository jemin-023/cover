"""Host-side telemetry sampler for the COVER stage demo. Python standard library only (runs with the host `py`).

    py code/fl/docker/telemetry.py --project coverdemo --out code/fl/dashboard/live/telemetry.json [--interval 1.0]

Every tick it samples the Compose project's containers (docker ps / inspect / stats), the GPU (nvidia-smi) and, every
few seconds, the tail of each container's log, and writes ONE json file atomically (temp file + os.replace) with a
short rolling history for sparklines. The dashboard server serves that file at /api/telemetry; the dashboard container
sees it through its read-only mount of code/fl/dashboard. Nothing here touches the event stream.

A failing command (Docker down, no GPU) never crashes the loop: it sets `status.docker` / `status.gpu` instead.
Read-only docker commands only. Runs until killed (Ctrl+C or SIGTERM).
"""
import argparse
import json
import os
import re
import subprocess
import sys
import threading
import time
from concurrent.futures import ThreadPoolExecutor

HISTORY = 120
LOG_EVERY_S = 3.0
LOG_LINES = 15
CMD_TIMEOUT = 15
NO_WINDOW = getattr(subprocess, "CREATE_NO_WINDOW", 0)
UNITS = {"b": 1, "kb": 1e3, "mb": 1e6, "gb": 1e9, "tb": 1e12, "kib": 1024, "mib": 1024 ** 2, "gib": 1024 ** 3, "tib": 1024 ** 4}
GPU_FIELDS = ["name", "utilization.gpu", "memory.used", "memory.total", "temperature.gpu", "power.draw", "power.limit"]


def run(cmd, timeout=CMD_TIMEOUT, merge=False):
    """(returncode, text). Never raises: a missing exe or a timeout is (None, message)."""
    try:
        r = subprocess.run(cmd, stdout=subprocess.PIPE, stderr=subprocess.STDOUT if merge else subprocess.PIPE,
                           text=True, encoding="utf-8", errors="replace", timeout=timeout, creationflags=NO_WINDOW)
        text = r.stdout if merge else (r.stdout if r.returncode == 0 else (r.stderr or r.stdout))
        return r.returncode, text or ""
    except FileNotFoundError:
        return None, f"{cmd[0]}: not found"
    except subprocess.TimeoutExpired:
        return None, f"{cmd[0]}: timed out after {timeout}s"
    except OSError as e:
        return None, f"{cmd[0]}: {e}"


def parse_size(s):
    """'1.5MiB' -> bytes; '--' or junk -> None."""
    m = re.fullmatch(r"\s*([\d.]+)\s*([A-Za-z]*)\s*", s or "")
    if not m:
        return None
    try:
        return float(m.group(1)) * UNITS.get(m.group(2).lower() or "b", 1)
    except (ValueError, KeyError):
        return None


def parse_pair(s):
    a, _, b = (s or "").partition("/")
    return parse_size(a), parse_size(b)


def parse_pct(s):
    try:
        return float((s or "").strip().rstrip("%"))
    except ValueError:
        return None


def parse_time(s):
    """Docker's RFC3339 nano timestamp -> epoch seconds, or None (also for the zero time of a never-started container)."""
    m = re.match(r"(\d{4})-(\d\d)-(\d\d)T(\d\d):(\d\d):(\d\d)(\.\d+)?", s or "")
    if not m or m.group(1) == "0001":
        return None
    import calendar
    y, mo, d, h, mi, se = (int(x) for x in m.groups()[:6])
    return calendar.timegm((y, mo, d, h, mi, se)) + (float(m.group(7)) if m.group(7) else 0.0)


def jsonl(text):
    out = []
    for line in text.splitlines():
        line = line.strip()
        if line.startswith("{"):
            try:
                out.append(json.loads(line))
            except ValueError:
                pass
    return out


def docker_containers(project):
    """(rows, error). One row per container of the Compose project, running or not, from `docker ps -a` + one inspect."""
    rc, out = run(["docker", "ps", "-a", "--filter", f"label=com.docker.compose.project={project}", "--format", "{{json .}}"])
    if rc != 0:
        return [], out.strip()[:200] or "docker ps failed"
    ps = jsonl(out)
    if not ps:
        return [], None
    ids = [p["ID"] for p in ps]
    rc, out = run(["docker", "inspect", *ids])
    info = {}
    if rc == 0:
        try:
            for d in json.loads(out):
                info[d["Id"][:12]] = d
        except (ValueError, KeyError, TypeError):
            pass
    rows = []
    for p in ps:
        d = info.get(p["ID"][:12], {})
        cfg, host, state = d.get("Config") or {}, d.get("HostConfig") or {}, d.get("State") or {}
        labels = cfg.get("Labels") or {}
        env = dict(e.split("=", 1) for e in (cfg.get("Env") or []) if "=" in e)
        service = labels.get("com.docker.compose.service") or re.sub(rf"^{re.escape(project)}[-_]|[-_]\d+$", "", p.get("Names", ""))
        nano = host.get("NanoCpus") or 0
        gpu = bool(host.get("DeviceRequests")) or env.get("COVER_FL_DEVICE", "").startswith("cuda")
        m = re.fullmatch(r"client(\d+)", service)
        started = parse_time(state.get("StartedAt"))
        rows.append(dict(
            service=service, cid=int(m.group(1)) if m else None, name=p.get("Names", ""), id=p["ID"][:12],
            image=p.get("Image", ""), state=state.get("Status") or p.get("State", ""),
            started=started if state.get("Running") or p.get("State") == "running" else None,
            cpu_cap=round(nano / 1e9, 3) if nano else None, mem_cap=host.get("Memory") or None,
            device="gpu" if gpu else "cpu", cover_device=env.get("COVER_FL_DEVICE"),
        ))
    rows.sort(key=lambda r: (r["cid"] is None, r["cid"] if r["cid"] is not None else 0, r["service"]))
    return rows, None


def docker_stats(ids):
    """{short id: stats} for the running containers among ids; {} on failure."""
    if not ids:
        return {}
    rc, out = run(["docker", "stats", "--no-stream", "--format", "{{json .}}", *ids], timeout=30)
    if rc != 0:
        return {}
    res = {}
    for s in jsonl(out):
        mu, ml = parse_pair(s.get("MemUsage"))
        rx, tx = parse_pair(s.get("NetIO"))
        res[str(s.get("ID", ""))[:12]] = dict(cpu_pct=parse_pct(s.get("CPUPerc")), mem_used=mu, mem_limit=ml,
                                              net_rx=rx, net_tx=tx, pids=s.get("PIDs"))
    return res


def gpu_sample():
    """(dict or None, status). nvidia-smi on the host; the GPU is shared by whatever containers use it."""
    rc, out = run(["nvidia-smi", f"--query-gpu={','.join(GPU_FIELDS)}", "--format=csv,noheader,nounits"], timeout=8)
    if rc != 0:
        return None, "unavailable: " + (out.strip().splitlines() or ["nvidia-smi failed"])[0][:120]
    gpus = []
    for line in out.strip().splitlines():
        f = [x.strip() for x in line.split(",")]
        if len(f) < len(GPU_FIELDS):
            continue
        num = lambda x: None if x in ("[N/A]", "N/A", "") else float(x)  # noqa: E731
        try:
            gpus.append(dict(name=f[0], util=num(f[1]), mem_used_mb=num(f[2]), mem_total_mb=num(f[3]),
                             temp_c=num(f[4]), power_w=num(f[5]), power_limit_w=num(f[6])))
        except ValueError:
            pass
    return (gpus[0] if gpus else None), ("ok" if gpus else "unavailable: no GPU reported")


def log_tail(cid_):
    rc, out = run(["docker", "logs", "--tail", str(LOG_LINES), cid_], timeout=8, merge=True)
    if rc is None:
        return None
    return [l[:400] for l in out.replace("\r", "").splitlines()[-LOG_LINES:]]


def write_atomic(path, obj):
    tmp = f"{path}.tmp{os.getpid()}"
    data = json.dumps(obj, allow_nan=False, separators=(",", ":"))
    with open(tmp, "w", encoding="utf-8", newline="\n") as f:
        f.write(data)
    for i in range(10):                       # Windows: a reader holding the file open makes replace fail for a moment
        try:
            os.replace(tmp, path)
            return
        except PermissionError:
            time.sleep(0.05 * (i + 1))
    try:
        os.remove(tmp)
    except OSError:
        pass


def clean(x):
    """Replace NaN/inf (json would refuse them) and round floats."""
    if isinstance(x, float):
        return round(x, 3) if x == x and abs(x) != float("inf") else None
    if isinstance(x, dict):
        return {k: clean(v) for k, v in x.items()}
    if isinstance(x, list):
        return [clean(v) for v in x]
    return x


class Sampler:
    """docker stats (2-10 s per call on Windows) and nvidia-smi run in their own threads and keep their latest answer;
    the main loop never waits for them, so the file is rewritten every interval whatever the slow calls take."""

    def __init__(self, project, out, history=HISTORY):
        self.project, self.out, self.hist_n = project, out, history
        self.history, self.logs, self.logs_at, self.prev_net = [], {}, 0.0, {}
        self.pool = ThreadPoolExecutor(max_workers=6)
        self.pending = {}                                      # container id -> Future of its log tail
        self.ids, self.stats, self.gpu, self.gstat, self.stats_at = [], {}, None, "unavailable: not sampled yet", 0.0
        self.rows, self.derr = [], "not sampled yet"
        self.stop = False

    def start(self, interval):
        for fn in (self._rows_loop, self._stats_loop, self._gpu_loop):
            threading.Thread(target=fn, args=(interval,), daemon=True).start()

    def _rows_loop(self, interval):
        while not self.stop:
            try:
                rows, err = docker_containers(self.project)
                self.rows, self.derr, self.ids = rows, err, [r["id"] for r in rows if r["state"] == "running"]
            except Exception as e:
                self.rows, self.derr = [], f"{e!r}"[:200]
            time.sleep(max(interval, 1.0))                     # the Docker daemon is shared with the training

    def _stats_loop(self, interval):
        while not self.stop:
            ids = list(self.ids)
            try:
                if ids:
                    self.stats, self.stats_at = docker_stats(ids), time.time()
            except Exception:
                pass
            time.sleep(max(interval, 1.0))

    def _gpu_loop(self, interval):
        while not self.stop:
            try:
                self.gpu, self.gstat = gpu_sample()
            except Exception as e:
                self.gpu, self.gstat = None, f"unavailable: {e!r}"[:120]
            time.sleep(interval)

    def tick(self):
        now = time.time()
        rows, derr = [dict(r) for r in self.rows], self.derr
        for r in rows:
            r["uptime_s"] = round(now - r.pop("started"), 1) if r.get("started") else None
        stats, gpu, gstat = (self.stats, self.gpu, self.gstat) if not derr else ({}, self.gpu, self.gstat)
        fresh = now - self.stats_at < 30                       # a stats answer older than this belongs to a past stack
        for i, f in list(self.pending.items()):                # collect finished log reads, never wait for one
            if f.done():
                del self.pending[i]
                try:
                    t = f.result()
                except Exception:
                    t = None
                if t is not None:
                    self.logs[i] = t
        if now - self.logs_at >= LOG_EVERY_S and rows:
            self.logs_at = now
            for r in rows:
                if r["id"] not in self.pending:
                    self.pending[r["id"]] = self.pool.submit(log_tail, r["id"])
        for r in rows:
            s = stats.get(r["id"], {}) if fresh else {}
            r.update(s)
            r["cpu_pct_of_cap"] = round(100 * s["cpu_pct"] / (100 * r["cpu_cap"]), 1) if s.get("cpu_pct") is not None and r["cpu_cap"] else None
            pn = self.prev_net.get(r["id"])
            if pn and s.get("net_rx") is not None and self.stats_at > pn[0]:
                dt = self.stats_at - pn[0]
                r["net_rx_bps"], r["net_tx_bps"] = max(0.0, (s["net_rx"] - pn[1]) / dt), max(0.0, (s["net_tx"] - pn[2]) / dt)
            if s.get("net_rx") is not None and (not pn or self.stats_at > pn[0]):
                self.prev_net[r["id"]] = (self.stats_at, s["net_rx"], s["net_tx"])
            r["logs"] = self.logs.get(r["id"], [])
        self.history.append(dict(
            t=now, gpu_util=gpu and gpu["util"], gpu_mem_mb=gpu and gpu["mem_used_mb"], gpu_power_w=gpu and gpu["power_w"],
            c={r["service"]: [r.get("cpu_pct"), r.get("mem_used"), r.get("cpu_pct_of_cap")] for r in rows if r.get("cpu_pct") is not None}))
        del self.history[:-self.hist_n]
        doc = clean(dict(
            schema="cover-telemetry/v1", ts=now, wall_s=round(time.time() - now, 2), project=self.project,
            status=dict(docker="ok" if not derr else "down: " + derr, gpu=gstat,
                        containers=len(rows), running=sum(1 for r in rows if r["state"] == "running")),
            containers=rows, gpu=gpu, history=self.history))
        write_atomic(self.out, doc)
        return doc


def main(argv=None):
    ap = argparse.ArgumentParser(description=__doc__.splitlines()[0])
    ap.add_argument("--project", default="coverdemo")
    ap.add_argument("--out", default=os.path.join(os.path.dirname(os.path.abspath(__file__)), "..", "dashboard", "live", "telemetry.json"))
    ap.add_argument("--interval", type=float, default=1.0)
    ap.add_argument("--once", action="store_true", help="sample once, write and exit (testing)")
    a = ap.parse_args(argv)
    os.makedirs(os.path.dirname(os.path.abspath(a.out)), exist_ok=True)
    s = Sampler(a.project, a.out)
    s.start(a.interval)
    if a.once:
        time.sleep(3)                                              # let the stats thread answer once
    print(f"[telemetry] project {a.project} -> {a.out} every {a.interval}s", flush=True)
    last_err = None
    try:
        while True:
            t0 = time.time()
            try:
                doc = s.tick()
                last_err = None
                if a.once:
                    print(json.dumps(doc["status"]), flush=True)
                    return 0
            except Exception as e:                                  # keep going: the demo outlives any one bad sample
                if str(e) != last_err:
                    print(f"[telemetry] sample failed: {e!r}", file=sys.stderr, flush=True)
                last_err = str(e)
                if a.once:
                    return 1
            time.sleep(max(0.05, a.interval - (time.time() - t0)))
    except KeyboardInterrupt:
        return 0


if __name__ == "__main__":
    sys.exit(main())
