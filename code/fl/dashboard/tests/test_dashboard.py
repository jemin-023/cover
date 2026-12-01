"""py -m unittest discover -s code/fl/dashboard/tests"""
import copy
import http.client
import json
import os
import pathlib
import sys
import tempfile
import threading
import unittest

ROOT = pathlib.Path(__file__).resolve().parent.parent
sys.path.insert(0, str(ROOT))
import server  # noqa: E402
import stream  # noqa: E402

REPLAYS = sorted((ROOT / "replays").glob("*.jsonl"))


def events(i=0, run_id=None):
    evs = [json.loads(x) for x in REPLAYS[i].read_text(encoding="utf-8").splitlines()]
    for e in evs:
        e["run_id"] = run_id or e["run_id"]
    return evs


def lines(evs):
    return "".join(json.dumps(e) + "\n" for e in evs)


class Base(unittest.TestCase):
    def setUp(self):
        self.tmp = tempfile.TemporaryDirectory()
        self.addCleanup(self.tmp.cleanup)
        self.dir = pathlib.Path(self.tmp.name)
        self.live = self.dir / "events.jsonl"
        self.now = 100.0
        self.store = stream.RunStore(self.live, clock=lambda: self.now)

    def write(self, text, mode="w", path=None):
        with open(path or self.live, mode, encoding="utf-8", newline="\n") as f:
            f.write(text)

    def only(self):
        self.assertEqual(len(self.store.runs), 1)
        return next(iter(self.store.runs.values()))


class TestStore(Base):
    def test_missing_file_is_fine(self):
        self.store.poll()
        self.assertEqual(self.store.runs, {})

    def test_half_written_line_is_not_lost(self):
        text = lines(events()[:3])
        cut = len(text) - 40
        self.write(text[:cut])
        self.store.poll()
        self.assertEqual(len(self.only().rounds), 1)
        self.write(text[cut:], "a")
        self.store.poll()
        self.assertEqual(len(self.only().rounds), 2)
        self.assertEqual(self.only().warnings, [])

    def test_next_arm_replaces_file_and_first_run_is_kept(self):
        self.write(lines(events(0, "a")))
        self.store.poll()
        os.remove(self.live)
        self.store.poll()
        self.write(lines(events(1, "b")[:5]))
        self.store.poll()
        self.assertEqual(set(self.store.runs), {"a", "b"})
        self.assertEqual(self.store.status()["live_run_id"], "b")

    def test_truncated_in_place_and_longer_than_before(self):
        self.write(lines(events(0, "a")[:3]))
        self.store.poll()
        self.write(lines(events(1, "b")[:8]))
        self.store.poll()
        self.assertEqual(len(self.store.runs["b"].rounds), 7)
        self.assertEqual(len(self.store.runs["a"].rounds), 2)

    def test_archive_copy_is_deduplicated(self):
        self.write(lines(events(0, "a")))
        self.store.poll()
        v = self.store.version
        self.write(lines(events(0, "a")), path=self.dir / "X_FedAvg-n_s100.jsonl")
        self.store.poll()
        self.assertEqual(len(self.store.runs), 1)
        self.assertEqual(self.store.version, v)

    def test_archives_load_without_live_file(self):
        self.write(lines(events(0, "a")), path=self.dir / "X_FedAvg-n_s100.jsonl")
        self.store.poll()
        self.assertIsNotNone(self.only().end)
        self.assertIsNone(self.store.status()["live_run_id"])

    def test_failed_run_infinity_becomes_null(self):
        evs = events()[:4] + [{"schema": "cover-fl/v1", "type": "run_end", "run_id": events()[0]["run_id"],
                               "ok": False, "summary": {"xent": float("inf")}}]
        self.write(lines(evs))
        self.store.poll()
        run = self.only()
        self.assertEqual(len(run.rounds), 3)                      # early stop accepted
        self.assertIsNone(run.to_json()["end"]["summary"]["xent"])
        json.dumps(run.to_json(), allow_nan=False)

    def test_bad_lines_become_warnings(self):
        evs = events()
        self.write(lines(evs[:2]) + "{not json}\n" + '{"schema": "other"}\n[1]\n' + lines(evs[2:3]) + lines(evs[2:3]))
        self.store.poll()
        self.assertEqual(len(self.only().rounds), 2)
        self.assertEqual(len(self.only().warnings), 4)            # 3 bad lines + 1 repeated round

    def test_round_before_start_is_ignored(self):
        self.write(lines(events()[1:3]))
        self.store.poll()
        self.assertEqual(self.store.runs, {})

    def test_stall_age_grows_and_stops_at_end(self):
        evs = events()
        self.write(lines(evs[:3]))
        self.store.poll()
        self.now += 37
        self.assertEqual(self.store.status()["age_s"], 37.0)
        self.write(lines(evs[3:]), "a")
        self.store.poll()
        self.assertIsNone(self.store.status()["age_s"])

    def test_m6_fields_pass_through_including_negative_share(self):
        ev = copy.deepcopy(events()[:2])
        rep = [c for c in ev[1]["clients"] if c["steps"]]
        shares = [1.2, -0.2] + [0.0] * (len(rep) - 2)
        for c in ev[1]["clients"]:
            c["influence"] = None
        for c, s in zip(rep, shares):
            c["influence"] = {"weight": 1 / len(rep), "clip": 1.0, "share": s}
        self.write(lines(ev))
        self.store.poll()
        got = [c["influence"]["share"] for c in self.only().rounds[0]["clients"] if c["influence"]]
        self.assertEqual(got, shares)

    def test_m6_cost_fields_as_the_flower_engine_sends_them(self):
        ev = copy.deepcopy(events()[:2])                          # reporters have no train_s, the others have null
        ev[1]["down_bytes"] = 4000
        for c in ev[1]["clients"]:
            c["up_bytes"] = 1000 if c["steps"] else None
            if not c["steps"]:
                c["train_s"] = None
        self.write(lines(ev))
        self.store.poll()
        self.assertEqual(self.only().warnings, [])
        got = self.only().to_json()["rounds"][0]
        self.assertEqual(got["down_bytes"], 4000)
        for c in got["clients"]:
            self.assertEqual("train_s" in c, not c["steps"])

    def test_changes_only_returns_new_runs(self):
        self.write(lines(events(0, "a")))
        self.store.poll()
        v, runs, _ = self.store.changes(-1)
        self.assertEqual(len(runs), 1)
        self.assertEqual(self.store.changes(v)[1], [])


class TestReplays(unittest.TestCase):
    def test_every_replay_is_a_valid_complete_stream(self):
        self.assertEqual(len(REPLAYS), 12)
        for i in range(len(REPLAYS)):
            evs = events(i)
            stream.EV.validate_stream(evs, evs[0]["config"]["T"])
            self.assertTrue(evs[0]["run_id"].startswith("replay-"))
            self.assertIn("theta_norm", evs[0]["replay"]["not_recorded"])


class TestServer(Base):
    def setUp(self):
        super().setUp()
        self.srv = server.Server(("127.0.0.1", 0), server.make_handler(self.store, stream.load_replays(ROOT / "replays")))
        threading.Thread(target=self.srv.serve_forever, daemon=True).start()
        self.addCleanup(self.srv.server_close)
        self.addCleanup(self.srv.shutdown)

    def req(self, path, method="GET"):
        c = http.client.HTTPConnection("127.0.0.1", self.srv.server_port, timeout=5)
        self.addCleanup(c.close)
        c.request(method, path)
        return c, c.getresponse()

    def test_no_path_traversal(self):
        for p in ("/../server.py", "/%2e%2e/server.py", "/..%5cserver.py", "/static/../../server.py", "/C:/Windows/win.ini"):
            _, r = self.req(p)
            self.assertEqual(r.status, 404, p)
            r.read()

    def test_writes_are_rejected(self):
        for m in ("POST", "PUT", "DELETE"):
            self.assertEqual(self.req("/api/replays", m)[1].status, 501)

    def test_replays(self):
        _, r = self.req("/api/replays")
        self.assertEqual(len(json.loads(r.read())), 12)

    def test_stream_pushes_new_rounds(self):
        evs = events()
        self.write(lines(evs[:3]))
        self.store.poll()
        c, r = self.req("/api/stream")
        first = json.loads(r.readline()[6:])
        r.readline()
        self.assertEqual(len(first["runs"][0]["rounds"]), 2)
        self.write(lines(evs[3:4]), "a")
        self.store.poll()
        self.assertEqual(len(json.loads(r.readline()[6:])["runs"][0]["rounds"]), 3)
        c.close()


if __name__ == "__main__":
    unittest.main()
