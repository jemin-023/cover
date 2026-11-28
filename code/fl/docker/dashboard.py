"""Lightweight dashboard placeholder for M5b.

Mounts the shared `events` volume read-only at `/events` and tails
`$COVER_FL_EVENTS` (default `/events/events.jsonl`), printing one concise line
per event as it is flushed by the Flower ServerApp.
"""
import json
import os
import sys
import time


def _format_event(ev: dict) -> str:
    typ = ev.get("type", "?")
    if typ == "run_start":
        cfg = ev.get("config", {})
        return f"[dashboard] run_start world={cfg.get('world')} arm={cfg.get('arm')} seed={cfg.get('seed')} T={cfg.get('T')}"
    if typ == "round":
        clients = ", ".join(f"c{c['cid']}:{c['status']}" for c in ev.get("clients", []))
        ev_eval = ev.get("eval")
        xent = f" xent={ev_eval['xent']:.4f}" if ev_eval else ""
        return f"[dashboard] round={ev.get('round')} [{clients}]{xent}"
    if typ == "run_end":
        s = ev.get("summary", {})
        return f"[dashboard] run_end ok={ev.get('ok')} xent={s.get('xent')} worst={s.get('worst')} weak={s.get('weak')}"
    return f"[dashboard] event={typ}"


def main() -> int:
    path = os.environ.get("COVER_FL_EVENTS", "/events/events.jsonl")
    print(f"[dashboard] watching {path} (read-only)", flush=True)
    offset = 0
    last_inode = None

    while True:
        try:
            st = os.stat(path)
            if last_inode != st.st_ino or st.st_size < offset:
                offset = 0
                last_inode = st.st_ino
            with open(path, "r", encoding="utf-8") as f:
                f.seek(offset)
                for line in f:
                    line_s = line.strip()
                    if not line_s:
                        continue
                    try:
                        print(_format_event(json.loads(line_s)), flush=True)
                    except json.JSONDecodeError:
                        pass
                offset = f.tell()
        except FileNotFoundError:
            pass
        time.sleep(1.0)


if __name__ == "__main__":
    sys.exit(main())
