"""py -m unittest discover -s code/fl/dashboard/tests   (telemetry, proof and event-tail endpoints)"""
import http.client
import json
import pathlib
import sys
import tempfile
import threading
import unittest

ROOT = pathlib.Path(__file__).resolve().parent.parent
sys.path.insert(0, str(ROOT))
import server  # noqa: E402
import stream  # noqa: E402


class Clock:
    t = 0.0

    def __call__(self):
        return self.t


class TestTelemetry(unittest.TestCase):
    def setUp(self):
        self.tmp = tempfile.TemporaryDirectory()
        self.addCleanup(self.tmp.cleanup)
        self.dir = pathlib.Path(self.tmp.name)
        self.clock = Clock()
        self.tele = server.Telemetry(self.dir / "telemetry.json", clock=self.clock)

    def test_missing_is_offline_not_an_error(self):
        d = self.tele.get()
        self.assertTrue(d["offline"])
        self.assertIsNone(d["age_s"])

    def test_age_runs_on_the_servers_clock_and_resets_on_change(self):
        p = self.dir / "telemetry.json"
        p.write_text(json.dumps({"ts": 1, "containers": []}))
        self.assertEqual(self.tele.get()["age_s"], 0)
        self.clock.t = 7.0
        self.assertEqual(self.tele.get()["age_s"], 7.0)           # file unchanged: it ages
        p.write_text(json.dumps({"ts": 2, "containers": [1]}))
        self.assertEqual(self.tele.get()["age_s"], 0)             # new content: fresh

    def test_half_written_file_keeps_the_last_good_one(self):
        p = self.dir / "telemetry.json"
        p.write_text(json.dumps({"ts": 1, "containers": []}))
        self.tele.get()
        p.write_text('{"ts": 2, "contai')
        self.clock.t = 3.0
        d = self.tele.get()
        self.assertEqual(d["ts"], 1)
        self.assertEqual(d["age_s"], 3.0)


class TestEndpoints(unittest.TestCase):
    def setUp(self):
        self.tmp = tempfile.TemporaryDirectory()
        self.addCleanup(self.tmp.cleanup)
        d = self.dir = pathlib.Path(self.tmp.name)
        (d / "live").mkdir()
        self.events = d / "events.jsonl"
        store = stream.RunStore(self.events)
        self.srv = server.Server(("127.0.0.1", 0), server.make_handler(store, [], self.events, live_dir=d / "live"))
        threading.Thread(target=self.srv.serve_forever, daemon=True).start()
        self.addCleanup(self.srv.server_close)
        self.addCleanup(self.srv.shutdown)

    def get(self, path):
        c = http.client.HTTPConnection("127.0.0.1", self.srv.server_address[1], timeout=5)
        c.request("GET", path)
        r = c.getresponse()
        return r.status, r.read()

    def test_everything_missing_still_answers(self):
        self.assertEqual(json.loads(self.get("/api/telemetry")[1])["offline"], True)
        self.assertEqual(json.loads(self.get("/api/events_tail?n=5")[1]), {"lines": []})
        self.assertEqual(json.loads(self.get("/api/proof")[1]), [])
        self.assertEqual(self.get("/events/events.jsonl")[0], 404)
        self.assertEqual(self.get("/events/proof.ndjson")[0], 404)

    def test_tail_proof_and_downloads(self):
        self.events.write_text("".join(f'{{"n": {i}}}\n' for i in range(10)))
        (self.dir / "proof.ndjson").write_text('{"round": 0}\nnot json\n{"round": 3}\n')
        self.assertEqual(json.loads(self.get("/api/events_tail?n=3")[1])["lines"], ['{"n": 7}', '{"n": 8}', '{"n": 9}'])
        self.assertEqual(json.loads(self.get("/api/events_tail?n=abc")[1])["lines"][-1], '{"n": 9}')
        self.assertEqual([p["round"] for p in json.loads(self.get("/api/proof")[1])], [0, 3])
        self.assertEqual(self.get("/events/events.jsonl")[0], 200)
        (self.dir / "live" / "telemetry.json").write_text('{"ts": 1, "containers": []}')
        d = json.loads(self.get("/api/telemetry")[1])
        self.assertEqual(d["containers"], [])
        self.assertLess(d["age_s"], 2)

    def test_proof_file_beside_events_is_not_read_as_a_run(self):
        ev = [json.loads(l) for l in (ROOT / "recordings" / "X_COVER-clip_s416.jsonl").read_text().splitlines()][:4]
        (self.dir / "events.jsonl").write_text("".join(json.dumps(e) + "\n" for e in ev))
        for name in ("proof.ndjson", "proof.jsonl"):
            (self.dir / name).write_text(json.dumps({"round": 0, "run_id": ev[0]["run_id"], "fingerprint": "x"}) + "\n")
        st = stream.RunStore(self.dir / "events.jsonl")
        st.poll()
        self.assertEqual(len(st.runs), 1)
        self.assertEqual(sum(len(r.warnings) for r in st.runs.values()), 0)

    def test_no_other_file_is_exposed(self):
        (self.dir / "secret.txt").write_text("x")
        for p in ("/events/secret.txt", "/events/../secret.txt", "/live/telemetry.json"):
            self.assertEqual(self.get(p)[0], 404, p)


if __name__ == "__main__":
    unittest.main()
