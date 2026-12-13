// node code/fl/dashboard/tests/test_store.mjs   (M6 numbers of store.js; needs Node 22.7+, not needed at demo time)
import assert from "node:assert/strict";
import { influence, cost, rejoins, hasInfluence, hasCost, PULL_BOUND, A_BYTES } from "../static/store.js";

const inf = (share, weight = 0.5, clip = 1) => ({ weight, clip, share });
const round = (infs, extra = {}, status = []) => ({ ...extra, clients: infs.map((i, cid) => ({
  cid, status: status[cid] || (i ? "ok" : "absent"), steps: i ? 2 : 0, influence: i, up_bytes: i ? 100 : null })) });
const near = (a, b) => assert.ok(Math.abs(a - b) < 1e-12, `${a} != ${b}`);

// equal share follows who reported: 2 reporters -> 1/2, 5 reporters -> 1/5; an absent device counts share 0 (analyze_lm10.rho)
let d = influence([round([inf(0.5), inf(0.5), null, null, null]), round([0, 0, 0, 0, 0].map(() => inf(0.2)))]);
near(d[0].pull, 1); near(d[2].pull, 0.2 / 0.7);
// ratio of means, not mean of ratios (prereg_lm10: mean s / mean f)
d = influence([round([inf(0.8), inf(0.2), null, null, null]), round([inf(0.4), inf(0.15), inf(0.15), inf(0.15), inf(0.15)])]);
near(d[0].pull, (0.8 + 0.4) / (0.5 + 0.2));
// null shares (Delta = 0) count as reports but not as shares; negative shares survive
d = influence([round([inf(null), inf(null), null, null, null]), round([inf(1.3), inf(-0.3), null, null, null])]);
assert.equal(d[0].reported, 2); assert.equal(d[0].n, 1); near(d[1].pull, -0.6);
assert.equal(d[4].pull, 0);                                   // never reported in a valid round: 0, not missing
assert.equal(influence([round([inf(null), null, null, null, null])])[0].pull, null);   // no valid round yet
// flag only above the bound and after 3 rounds with a share
const dom = round([inf(0.9, 0.6), inf(0.1, 0.4, 0.5), null, null, null]);
assert.equal(influence([dom, dom])[0].over, false);
d = influence([dom, dom, dom]);
assert.ok(d[0].over && d[0].pull > PULL_BOUND && !d[1].over);
assert.equal(d[1].capped, 3); near(d[1].clip, 0.5);
// only the data-rich device (client 0) is tested against the bound
const weak = round([inf(0.1), null, null, null, inf(0.9)]);
d = influence([weak, weak, weak]);
assert.ok(d[4].pull > PULL_BOUND && !d[4].over && !d[0].over);

// cost: download only where the device answered; missing train_s stays null, not 0
let c = cost([round([inf(1), null, null, null, null], { down_bytes: 1000 }, ["ok", "failed", "absent", "skipped"])]);
assert.deepEqual(c.map((o) => o.down), [1000, null, null, null, null]);
assert.equal(c[0].up, 100); assert.equal(c[0].secs, null); assert.equal(c[1].up, null);
// wire estimates: upload twice the app count; download goes to every planned device (also the one that failed) and carries A
assert.equal(c[0].wup, 200); assert.equal(c[1].wup, null);
assert.deepEqual(c.map((o) => o.wdown), [1000 + A_BYTES, 1000 + A_BYTES, null, null, null]);
assert.equal(hasInfluence([{ clients: [{ cid: 0 }] }]), false);
assert.equal(hasCost([{ clients: [{ cid: 0 }] }]), false);
assert.equal(hasInfluence([round([null, null, null, null, null])]), true);
// rejoin: first ok or crashed report after a failed round
const st = (s2) => ({ clients: [{ cid: 0, status: s2 }] });
const tl = ["ok", "failed", "failed", "absent", "ok", "ok", "failed", "crashed"].map((s2, i) => ({ round: i + 1, ...st(s2) }));
assert.deepEqual(rejoins(tl, 0), [5, 8]);
assert.deepEqual(rejoins(tl.slice(0, 4), 0), []);
console.log("store.js: ok");
