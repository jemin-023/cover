"""Rehearse the dashboard's live panels without Docker, from a recorded run. NOT evidence: every number besides the replayed
events is made up (marked FAKE in the container names' logs).

  py code/fl/dashboard/tests/fake_live.py --dir <empty temp dir> [--events recordings/X_COVER-clip_s416.jsonl] [--gap 3]
  py code/fl/dashboard/server.py --port 8503 --events <dir>/events.jsonl --live-dir <dir>/live --replays recordings

Appends the recorded events to <dir>/events.jsonl one line per --gap seconds, writes <dir>/live/telemetry.json every second
(clients 0 and 1 on a GPU, 2-4 on CPU caps) and a <dir>/proof.ndjson line at rounds 0, 3, 6, 9, 12. --stale stops the
telemetry after 20 s to see the "telemetry offline" state."""
import argparse
import hashlib
import json
import math
import os
import pathlib
import random
import time

HERE = pathlib.Path(__file__).resolve().parent.parent
CAPS = [None, None, 1.0, 0.75, 0.5]
SAMPLE = {"news": " the president said the new rules would take effect next year, but critics warned that",
          "wiki": " the early 19th century, when a small market town grew around the river crossing and became",
          "dialog": " I think we should go there tomorrow. A: Sure, that works for me. What time do you",
          "legal": " pay all fees due under this Agreement within thirty (30) days of the date of invoice, and",
          "code": "    if n < 2:\n        return n\n    return fibonacci(n - 1) + fibonacci(n - 2)\n\ndef main"}
BASE = {"news": " that the government would not be able to make any more changes to the country's",
        "wiki": " the 1990s, when the city was founded by a group of people who had been living in",
        "dialog": " B: I'm fine. A: I'm fine. B: I'm fine. A: I'm fine.",
        "legal": " be bound by the terms of this Agreement and shall not be liable for any damages",
        "code": "    return n\n\n\ndef fib2(n):\n    return n\n\n\ndef"}


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--dir", required=True)
    ap.add_argument("--events", default=str(HERE / "recordings" / "X_COVER-clip_s416.jsonl"))
    ap.add_argument("--gap", type=float, default=3.0)
    ap.add_argument("--stale", action="store_true")
    a = ap.parse_args()
    d = pathlib.Path(a.dir)
    (d / "live").mkdir(parents=True, exist_ok=True)
    lines = pathlib.Path(a.events).read_text(encoding="utf-8").splitlines()
    run_id = json.loads(lines[0])["run_id"]
    ev, proof, tele = d / "events.jsonl", d / "proof.ndjson", d / "live" / "telemetry.json"
    ev.write_text("", encoding="utf-8")
    hist, i, t0, nxt = [], 0, time.time(), time.time()
    rnd = 0
    while True:
        now = time.time()
        if i < len(lines) and now >= nxt:
            with open(ev, "a", encoding="utf-8", newline="\n") as f:
                f.write(lines[i] + "\n")
            e = json.loads(lines[i])
            if e["type"] == "run_start" or (e["type"] == "round" and e["eval"]):
                r = 0 if e["type"] == "run_start" else e["round"]
                fp = hashlib.sha256(f"fake{r}".encode()).hexdigest()[:12]
                line = {"round": r, "run_id": run_id, "arm": "COVER-clip", "seed": 416, "fingerprint": fp, "a_fingerprint": "a0b1c2d3e4f5",
                        "theta_norm": 0.0 if r == 0 else 0.3 * r, "samples": SAMPLE if r else BASE, "ids": {}, "tokenizer": "asset",
                        "prompts": {"news": "The government announced on Monday that", "wiki": "The history of the city begins in", "dialog": "A: Hi, how are you doing today?\nB:",
                                    "legal": "The parties hereby agree that the Licensee shall", "code": "def fibonacci(n):\n    "}}
                if r == 0:
                    line["base_samples"] = BASE
                with open(proof, "a", encoding="utf-8", newline="\n") as f:
                    f.write(json.dumps(line) + "\n")
            i += 1
            nxt = now + a.gap
        if not (a.stale and now - t0 > 20):
            busy = 0.5 + 0.5 * math.sin((now - t0) / 4)
            cont = []
            for k in range(5):
                gpu = k < 2
                cont.append({"service": f"client{k}", "cid": k, "name": f"coverdemo-client{k}-1", "id": hashlib.md5(str(k).encode()).hexdigest()[:12],
                             "image": "cover-fl:cuda" if gpu else "cover-fl:cpu", "state": "running", "uptime_s": now - t0 + 60, "cpu_cap": CAPS[k],
                             "mem_cap": 3 * 2 ** 30, "device": "gpu" if gpu else "cpu", "cpu_pct": 100 * (CAPS[k] or 1.0) * min(1, busy * random.uniform(.6, 1.1)),
                             "cpu_pct_of_cap": 100 * min(1, busy), "mem_used": 1.1e9 + 1e8 * k, "mem_limit": 3 * 2 ** 30, "net_rx": 2.1e8 + 1e5 * (now - t0), "net_tx": 1e7 + 5e4 * (now - t0),
                             "logs": [f"FAKE log line {j} from client{k}" for j in range(15)]})
            cont.append({"service": "server", "cid": None, "name": "coverdemo-server-1", "id": "5e7d1c0a9b11", "image": "cover-fl:cpu", "state": "running",
                         "uptime_s": now - t0 + 70, "cpu_cap": None, "mem_cap": None, "device": "cpu", "cpu_pct": 35.0, "mem_used": 2.0e9, "net_rx": 1e9, "net_tx": 1e9, "logs": ["FAKE server log"]})
            g = {"name": "NVIDIA GeForce RTX 4050 Laptop GPU", "util": 100 * busy, "mem_used_mb": 2100 + 300 * busy, "mem_total_mb": 6141.0, "temp_c": 55 + 10 * busy, "power_w": 20 + 30 * busy, "power_limit_w": None}
            hist.append({"t": now, "gpu_util": g["util"], "gpu_mem_mb": g["mem_used_mb"], "gpu_power_w": g["power_w"], "c": {c["service"]: [c["cpu_pct"], c["mem_used"], c.get("cpu_pct_of_cap")] for c in cont}})
            del hist[:-120]
            doc = {"schema": "cover-telemetry/v1", "ts": now, "project": "coverdemo", "status": {"docker": "ok", "gpu": "ok", "containers": 6, "running": 6},
                   "containers": cont, "gpu": g, "history": hist}
            tmp = str(tele) + ".tmp"
            pathlib.Path(tmp).write_text(json.dumps(doc), encoding="utf-8")
            os.replace(tmp, tele)
        time.sleep(1.0)


if __name__ == "__main__":
    main()
