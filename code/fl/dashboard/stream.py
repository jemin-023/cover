"""Read-only view of cover-fl/v1 event files: the live file plus the archived runs next to it. Standard library only.

The live file is deleted and recreated for every arm, finished arms are archived as separate files, and a run that
diverges stops early. So: runs are keyed by run_id, only newline-terminated lines are consumed, and no run is assumed
to have all its rounds.
"""
import importlib.util
import json
import math
import os
import pathlib
import threading
import time

FINGERPRINT = 256     # leading bytes that identify a file (they contain run_start's run_id)


def load_events_module():
    """cover_fl/events.py by path, so cover_fl/__init__ (and torch) is not imported."""
    path = pathlib.Path(__file__).resolve().parent.parent / "cover_fl" / "events.py"
    spec = importlib.util.spec_from_file_location("cover_fl_events", path)
    mod = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(mod)
    return mod


EV = load_events_module()


def sanitize(v):
    """Replace inf/nan by None: Python writes `Infinity` for a failed run, which browsers cannot parse."""
    if isinstance(v, float):
        return v if math.isfinite(v) else None
    if isinstance(v, dict):
        return {k: sanitize(x) for k, x in v.items()}
    if isinstance(v, list):
        return [sanitize(x) for x in v]
    return v


class FileTail:
    """New complete lines of a file that may be missing, truncated, or replaced between polls."""

    def __init__(self, path):
        self.path = path
        self._reset()

    def _reset(self):
        self.offset, self.inode, self.head = 0, None, b""

    def poll(self):
        """(replaced, [complete lines]). `replaced` is True when the file is not the one read before."""
        try:
            with open(self.path, "rb") as f:
                st = os.fstat(f.fileno())
                head = f.read(FINGERPRINT)
                replaced = self.offset > 0 and (
                    st.st_ino != self.inode or st.st_size < self.offset or not head.startswith(self.head))
                if replaced:
                    self._reset()
                self.inode = st.st_ino
                f.seek(self.offset)
                data = f.read()
        except OSError:
            return False, []
        end = data.rfind(b"\n") + 1
        self.offset += end                           # an unterminated tail is read again next time
        self.head = head[:min(len(head), self.offset)]
        return replaced, [ln.decode("utf-8", "replace") for ln in data[:end].splitlines() if ln.strip()]


class Run:
    def __init__(self, start, now):
        self.run_id, self.start, self.rounds, self.end = start["run_id"], start, [], None
        self.updated, self.warnings = now, []

    def add(self, ev, now):
        if self.end is not None:
            raise ValueError("event after run_end")
        if ev["type"] == "round":
            if ev["round"] != len(self.rounds) + 1:
                raise ValueError(f"expected round {len(self.rounds) + 1}, got {ev['round']}")
            self.rounds.append(ev)
        else:
            self.end = ev
        self.updated = now

    def size(self):
        return 1 + len(self.rounds) + (self.end is not None)

    def to_json(self):
        return sanitize({"run_id": self.run_id, "start": self.start, "rounds": self.rounds, "end": self.end,
                         "warnings": self.warnings[-5:], "n_warnings": len(self.warnings)})


class FileRuns:
    """Parses one file into runs. Bad lines become warnings, never exceptions."""

    def __init__(self, path):
        self.tail, self.runs, self.current, self.orphans = FileTail(path), {}, None, 0

    def poll(self, now):
        replaced, lines = self.tail.poll()
        if replaced:
            self.runs, self.current = {}, None
        changed = set()
        for line in lines:
            try:
                ev = json.loads(line)
                EV.validate_event(ev)
                if ev["type"] == "run_start":
                    self.current = self.runs[ev["run_id"]] = Run(ev, now)
                else:
                    if self.current is None or ev["run_id"] != self.current.run_id:
                        raise ValueError("event does not belong to the current run")
                    self.current.add(ev, now)
            except (ValueError, KeyError, TypeError) as e:
                if self.current is None:
                    self.orphans += 1
                else:
                    self.current.warnings.append(str(e)[:200])
            if self.current is not None:
                changed.add(self.current.run_id)
        return [self.runs[r] for r in changed if r in self.runs]


class RunStore:
    """Live file + archives in the same directory. Finished runs stay in memory after their file is gone."""

    def __init__(self, live_path, clock=time.time):
        self.live_path, self.clock = pathlib.Path(live_path), clock
        self.live, self.archives = FileRuns(self.live_path), {}
        self.runs, self.version, self.run_version = {}, 0, {}
        self.live_run_id = None
        self.cond = threading.Condition()

    def poll(self):
        now = self.clock()
        with self.cond:
            before = self.version
            for f in sorted(self.live_path.parent.glob("*.jsonl")) if self.live_path.parent.is_dir() else []:
                if f.name == self.live_path.name or f.name.startswith("proof"):
                    continue                          # proof.* is a side file of cover_fl/proof.py, not a run
                for run in self.archives.setdefault(f, FileRuns(f)).poll(now):
                    self._put(run)
            for run in self.live.poll(now):
                self._put(run)
            live = self.live.current.run_id if self.live.current else self.live_run_id
            if live != self.live_run_id:
                self.live_run_id = live
                self.version += 1
            if self.version != before:
                self.cond.notify_all()

    def _put(self, run):
        old = self.runs.get(run.run_id)
        if old is not None and old is not run and old.size() >= run.size():
            return                                   # the archive copy of a run we already have
        self.runs[run.run_id] = run
        self.version += 1
        self.run_version[run.run_id] = self.version

    def changes(self, since):
        with self.cond:
            runs = [self.runs[r].to_json() for r, v in self.run_version.items() if v > since]
            return self.version, runs, self.status()

    def status(self):
        run = self.runs.get(self.live_run_id)
        active = run is not None and run.end is None
        return {"live_run_id": self.live_run_id if active else None,
                "age_s": round(self.clock() - run.updated, 1) if active else None}

    def wait(self, since, timeout):
        with self.cond:
            self.cond.wait_for(lambda: self.version > since, timeout)


def load_replays(folder):
    """Every complete, valid replay stream in `folder`."""
    out = []
    for f in sorted(pathlib.Path(folder).glob("*.jsonl")):
        fr = FileRuns(f)
        fr.poll(0.0)
        out += [r.to_json() for r in fr.runs.values()]
    return out
