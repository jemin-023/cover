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
from urllib.parse import unquote, urlsplit

sys.path.insert(0, str(pathlib.Path(__file__).resolve().parent))
import stream  # noqa: E402

HERE = pathlib.Path(__file__).resolve().parent
STATIC = HERE / "static"
TYPES = {".html": "text/html; charset=utf-8", ".js": "text/javascript; charset=utf-8",
         ".css": "text/css; charset=utf-8", ".svg": "image/svg+xml"}
HEARTBEAT_S = 2.0


def static_file(url_path):
    """The file under static/ for a URL path, or None (also for anything outside static/)."""
    rel = unquote(url_path).lstrip("/") or "index.html"
    try:
        p = (STATIC / rel).resolve()
        ok = p.is_relative_to(STATIC.resolve()) and p.is_file() and p.suffix in TYPES
    except (OSError, ValueError):
        return None
    return p if ok else None


def make_handler(store, replays):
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
    a = ap.parse_args(argv)
    store = stream.RunStore(a.events)
    threading.Thread(target=poll_forever, args=(store, 0.5), daemon=True).start()
    srv = Server((a.host, a.port), make_handler(store, stream.load_replays(a.replays)))
    print(f"[dashboard] http://{a.host}:{a.port}  events: {a.events}", flush=True)
    try:
        srv.serve_forever()
    except KeyboardInterrupt:
        pass


if __name__ == "__main__":
    main()
