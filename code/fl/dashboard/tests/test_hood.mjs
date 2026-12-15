// node code/fl/dashboard/tests/test_hood.mjs   (pure helpers of hood.js and the per-round work numbers of store.js)
import assert from "node:assert/strict";
import { ageOf, isFresh, gpuShort, hwLabel, uptime, sparkSeries, lastRunProof, mb } from "../static/hood.js";
import { work, tokensOf } from "../static/store.js";

assert.equal(gpuShort("NVIDIA GeForce RTX 4050 Laptop GPU"), "RTX 4050");
assert.equal(hwLabel({ device: "gpu" }, { name: "NVIDIA GeForce RTX 4050 Laptop GPU" }), "GPU: RTX 4050");
assert.equal(hwLabel({ device: "cpu", cpu_cap: 1.5 }), "CPU: 1.5 cores");
assert.equal(hwLabel({ device: "cpu", cpu_cap: 1 }), "CPU: 1 core");
assert.equal(uptime(75), "1 min 15 s"); assert.equal(uptime(null), "–"); assert.equal(mb(1.5e9), "1.5 GB");
// staleness: server-side age plus time since the fetch; offline or never seen is not fresh
assert.equal(ageOf({ age_s: 2 }, 1000, 3000), 4);
assert.ok(isFresh({ age_s: 1 }, 0, 1000)); assert.ok(!isFresh({ age_s: 1 }, 0, 6000));
assert.ok(!isFresh({ offline: true, age_s: null }, 0, 0)); assert.ok(!isFresh(null, 0, 0));
const h = [{ gpu_util: 5, c: { client2: [40, 1, 4] } }, { gpu_util: null, c: {} }];
assert.deepEqual(sparkSeries(h, { device: "gpu", service: "client0" }), [5, null]);
assert.deepEqual(sparkSeries(h, { device: "cpu", service: "client2" }), [40, null]);
assert.deepEqual(lastRunProof([{ run_id: "a", round: 0 }, { run_id: "b", round: 0 }, { run_id: "b", round: 3 }], "zzz").map((p) => p.round), [0, 3]);
// tokens = steps x batch x seq cut of the demo profile; unknown profile -> null, never a guess
assert.equal(tokensOf("demo", 8), 8 * 2 * 32); assert.equal(tokensOf("full", 8), null); assert.equal(tokensOf("demo", 0), null);
const w = work("demo", { status: "ok", steps: 8, train_s: 4, up_bytes: 1474560, report_norm: 2 });
assert.deepEqual([w.tokens, w.tps, w.up_bytes, w.norm], [512, 128, 1474560, 2]);
assert.equal(work("demo", { status: "failed", steps: 0 }), null);
assert.equal(work("demo", { status: "ok", steps: 2, train_s: null }).tps, null);
console.log("ok");
