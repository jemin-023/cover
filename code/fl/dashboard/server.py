"""COVER dashboard server: read-only, standard library only, works offline.

    py code/fl/dashboard/server.py --events path/to/events.jsonl      then open http://127.0.0.1:8501

Without --events it uses $COVER_FL_EVENTS (default /events/events.jsonl); replays work even if that file never appears.
"""
import argparse
import json
import os
import pathlib
import sys
import threading
import time
from http.server import BaseHTTPRequestHandler, ThreadingHTTPServer
from urllib.parse import parse_qs, unquote, urlsplit

sys.path.insert(0, str(pathlib.Path(__file__).resolve().parent))
import stream  # noqa: E402

HERE = pathlib.Path(__file__).resolve().parent
STATIC = HERE / "static"
TYPES = {".html": "text/html; charset=utf-8", ".js": "text/javascript; charset=utf-8",
         ".css": "text/css; charset=utf-8", ".svg": "image/svg+xml"}
HEARTBEAT_S = 2.0
LIVE = HERE / "live"                                  # telemetry.json written by docker/telemetry.py (git-ignored)
TAIL_MAX = 2000


def static_file(url_path):
    """The file under static/ for a URL path, or None (also for anything outside static/)."""
    rel = unquote(url_path).lstrip("/") or "index.html"
    try:
        p = (STATIC / rel).resolve()
        ok = p.is_relative_to(STATIC.resolve()) and p.is_file() and p.suffix in TYPES
    except (OSError, ValueError):
        return None
    return p if ok else None


def tail_lines(path, n):
    """The last n complete lines of a text file, or [] if it is missing or unreadable. Reads at most ~1 MB from the end."""
    try:
        with open(path, "rb") as f:
            f.seek(0, os.SEEK_END)
            size = f.tell()
            f.seek(max(0, size - (1 << 20)))
            data = f.read()
    except OSError:
        return []
    lines = data.decode("utf-8", errors="replace").splitlines()
    if size > (1 << 20):
        lines = lines[1:]                             # the first line is cut
    return [l for l in lines if l.strip()][-n:]


class Telemetry:
    """Serves the sampler's file. age_s is measured on THIS server's clock from the moment the content last changed,
    so a container clock that drifts from the host's cannot make live telemetry look stale (or stale look live)."""

    def __init__(self, path, clock=time.monotonic):
        self.path, self.clock = pathlib.Path(path), clock
        self.key, self.doc, self.changed = None, None, None
        self.lock = threading.Lock()

    def get(self):
        with self.lock:
            try:
                st = self.path.stat()
                key = (st.st_mtime_ns, st.st_size)
                if key != self.key:
                    doc = json.loads(self.path.read_text(encoding="utf-8"))
                    if not isinstance(doc, dict):
                        raise ValueError("not an object")
                    self.key, self.doc, self.changed = key, doc, self.clock()
            except (OSError, ValueError):
                pass                                  # missing or half-written: keep the last good document, its age grows
            if self.doc is None:
                return {"status": {"docker": "offline"}, "offline": True, "age_s": None}
            return {**self.doc, "age_s": round(self.clock() - self.changed, 2)}


def make_handler(store, replays, events_path=None, proof_path=None, live_dir=LIVE):
    events_path = pathlib.Path(events_path or os.environ.get("COVER_FL_EVENTS", "/events/events.jsonl"))
    proof_path = pathlib.Path(proof_path or os.environ.get("COVER_FL_PROOF") or events_path.parent / "proof.ndjson")
    telemetry = Telemetry(pathlib.Path(live_dir) / "telemetry.json")
    downloads = {"/events/events.jsonl": events_path, "/events/proof.ndjson": proof_path}

    class Handler(BaseHTTPRequestHandler):
        protocol_version = "HTTP/1.1"

        def log_message(self, *a):
            pass

        def _send(self, code, body, ctype):
            self.send_response(code)
            self.send_header("Content-Type", ctype)
            self.send_header("Content-Length", str(len(body)))
            self.send_header("Cache-Control", "no-store")
            self.send_header("Content-Security-Policy", "default-src 'self'; style-src 'self' 'unsafe-inline'")
            self.send_header("X-Content-Type-Options", "nosniff")
            self.end_headers()
            self.wfile.write(body)

        def do_GET(self):
            path = urlsplit(self.path).path
            try:
                if path == "/api/replays":
                    body = json.dumps(replays, allow_nan=False).encode()
                    return self._send(200, body, "application/json")
                if path == "/api/stream":
                    return self._stream()
                if path == "/api/telemetry":
                    return self._send(200, json.dumps(telemetry.get(), allow_nan=False).encode(), "application/json")
                if path == "/api/events_tail":
                    try:
                        n = int(parse_qs(urlsplit(self.path).query).get("n", ["50"])[0])
                    except ValueError:
                        n = 50
                    body = json.dumps({"lines": tail_lines(events_path, max(1, min(n, TAIL_MAX)))}, allow_nan=False).encode()
                    return self._send(200, body, "application/json")
                if path == "/api/proof":
                    items = []
                    for l in tail_lines(proof_path, 200):
                        try:
                            items.append(json.loads(l))
                        except ValueError:
                            pass
                    return self._send(200, json.dumps(items, allow_nan=False).encode(), "application/json")
                if path in downloads:                  # raw files for the download links; the two paths are fixed
                    try:
                        body = downloads[path].read_bytes()
                    except OSError:
                        return self._send(404, b"not found", "text/plain")
                    return self._send(200, body, "application/x-ndjson")
                f = static_file(path)
                if f is None:
                    return self._send(404, b"not found", "text/plain")
                self._send(200, f.read_bytes(), TYPES[f.suffix])
            except (BrokenPipeError, ConnectionError):
                pass

        def _stream(self):
            """Server-sent events. Each message: changed runs (whole) + live status; a heartbeat when idle."""
            self.send_response(200)
            self.send_header("Content-Type", "text/event-stream")
            self.send_header("Cache-Control", "no-store")
            self.send_header("Connection", "close")
            self.end_headers()
            self.close_connection = True
            seen = -1
            while True:
                seen, runs, status = store.changes(seen)
                msg = json.dumps({"runs": runs, "status": status}, allow_nan=False)
                self.wfile.write(f"data: {msg}\n\n".encode())
                self.wfile.flush()
                store.wait(seen, HEARTBEAT_S)

    return Handler


def poll_forever(store, every):
    while True:
        try:
            store.poll()
        except Exception as e:                       # the stage screen must not die on a file-system hiccup
            print(f"[dashboard] poll error: {e}", file=sys.stderr, flush=True)
        time.sleep(every)


class Server(ThreadingHTTPServer):
    daemon_threads = True
    allow_reuse_address = os.name != "nt"            # on Windows it would let two servers share the port


def main(argv=None):
    ap = argparse.ArgumentParser()
    ap.add_argument("--events", default=os.environ.get("COVER_FL_EVENTS", "/events/events.jsonl"))
    ap.add_argument("--replays", default=str(HERE / "replays"))
    ap.add_argument("--host", default="127.0.0.1")
    ap.add_argument("--port", type=int, default=8501)
    ap.add_argument("--live-dir", default=str(LIVE), help="folder holding telemetry.json (docker/telemetry.py --out)")
    a = ap.parse_args(argv)
    store = stream.RunStore(a.events)
    threading.Thread(target=poll_forever, args=(store, 0.5), daemon=True).start()
    srv = Server((a.host, a.port), make_handler(store, stream.load_replays(a.replays), a.events, live_dir=a.live_dir))
    print(f"[dashboard] http://{a.host}:{a.port}  events: {a.events}", flush=True)
    try:
        srv.serve_forever()
    except KeyboardInterrupt:
        pass


if __name__ == "__main__":
    main()
