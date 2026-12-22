// Pure functions over runs: {run_id, start, rounds, end, warnings}. No DOM here.
export const K = 5, L = 12, WEAK = [3, 4];

export const isReplay = (run) => run.run_id.startsWith("replay-");
export const recorded = (run, key) => !(run.start.replay?.not_recorded || []).includes(key);
export const mean = (xs) => xs.reduce((a, b) => a + b, 0) / xs.length;

/** Group runs that are comparable: same source, world, seed, profile, length. Newest run per arm wins. */
export function sessions(runs) {
  const out = new Map();
  for (const r of runs) {
    const c = r.start.config, key = [isReplay(r) ? "replay" : "live", c.world, c.seed, c.profile, c.T].join("|");
    if (!out.has(key)) out.set(key, { key, replay: isReplay(r), config: c, title: r.start.replay?.title, arms: new Map(), time: 0 });
    const s = out.get(key), old = s.arms.get(c.arm);
    if (!old || old.start.time <= r.start.time) s.arms.set(c.arm, r);
    s.time = Math.max(s.time, r.start.time);
  }
  return [...out.values()].sort((a, b) => a.replay - b.replay || b.time - a.time || a.config.seed - b.config.seed);
}

/** One name on stage: COVER. Variants are only told apart when a session holds more than one. */
export function armLabel(arm, session) {
  if (arm === "FedAvg-n") return "FedAvg (naive)";
  if (arm.startsWith("FedNova")) return "FedNova";
  if (arm.startsWith("NoWeak")) return "Weak devices dropped";
  if (arm.startsWith("top-same")) return "Weak devices top-only";
  if (arm.startsWith("full-same")) return "Weak devices full depth";
  if (!arm.startsWith("COVER")) return arm;
  const covers = session ? [...session.arms.keys()].filter((a) => a.startsWith("COVER")) : [arm];
  return covers.length > 1 && arm === "COVER-clip" ? "COVER (plain)" : "COVER";
}

/** Rounds up to the cursor (null = everything received). */
export const upto = (run, cursor) => (cursor == null ? run.rounds : run.rounds.slice(0, cursor));

/** [{round, ce, mean, weak, worst}], round 0 = the untrained model. */
export function curve(run, rounds) {
  const p = (round, ce) => ({ round, ce, mean: mean(ce), weak: mean(WEAK.map((k) => ce[k])), worst: Math.max(...ce) });
  return [p(0, run.start.base_eval.ce), ...rounds.filter((r) => r.eval).map((r) => p(r.round, r.eval.ce))];
}

/** counts[k][l] = rounds in which device k trained layer l. */
export function coverage(rounds) {
  const n = Array.from({ length: K }, () => new Array(L).fill(0));
  for (const r of rounds) for (const c of r.clients) if (c.steps > 0) for (let l = c.lowest; l < L; l++) n[c.cid][l]++;
  return n;
}

/** Devices that took part but never trained some layer: [{cid, layers}]. */
export function gaps(rounds) {
  return coverage(rounds).map((row, cid) => ({ cid, layers: row.filter((x) => x === 0).length, trained: row.some((x) => x > 0) }))
    .filter((g) => g.trained && g.layers > 0);
}

/** "failed" | "worse" | "ok" | "none": is the model fine at the cursor? */
export function health(run, rounds, cursor) {
  if (run.end && !run.end.ok && (cursor == null || cursor >= run.rounds.length)) return "failed";
  const c = curve(run, rounds);
  if (c.length < 2) return "none";
  return c.at(-1).mean > c[0].mean ? "worse" : "ok";
}

export const tally = (rounds, cid) => rounds.reduce((m, r) => {
  const s = r.clients[cid].status; m[s] = (m[s] || 0) + 1; return m;
}, {});

// ------------------------------------------------------------------ M6 (SPEC 6.1). A missing key means "not reported", never 0.
export const PULL_BOUND = 1.25;                     // prereg_lm10.md I2, fixed before any share was measured
const FLAG_AFTER = 3;                               // rounds with a share before a device can be flagged
const num = (v) => typeof v === "number" && Number.isFinite(v);

export const hasInfluence = (rounds) => rounds.some((r) => r.clients.some((c) => "influence" in c));
export const hasCost = (rounds) => rounds.some((r) => "down_bytes" in r || r.clients.some((c) => "up_bytes" in c || "train_s" in c));

/** Device whose pull is tested against PULL_BOUND (LM10 I2: the data-rich device). */
export const FLAGGED = 0;

/** Per device: pull = mean share / mean equal share over the valid rounds, as rho in analyze_lm10.py:58-68.
 *  A valid round has at least one numeric share; its equal share is 1 / reporters. A device that did not report
 *  in a valid round counts share 0 there, so a device that reports rarely pulls less (and one that never reports, 0).
 *  pull 1 = moves the model exactly as much as an equal reporter in every round. */
export function influence(rounds) {
  const out = Array.from({ length: K }, (_, cid) => ({ cid, reported: 0, n: 0, share: null, last: null, weight: null, clip: null, capped: 0, pull: null, over: false }));
  const acc = out.map(() => ({ s: 0, w: 0 }));
  let f = 0, valid = 0;
  for (const r of rounds) {
    const rep = r.clients.filter((c) => c.influence);
    for (const c of r.clients) out[c.cid].last = null;
    for (const c of rep) {
      const o = out[c.cid], a = acc[c.cid], i = c.influence;
      o.reported++; a.w += i.weight; o.weight = a.w / o.reported;
      o.clip = o.clip == null ? i.clip : Math.min(o.clip, i.clip);
      if (i.clip < 1 - 1e-6) o.capped++;
      o.last = i.share;
      if (!num(i.share)) continue;
      o.n++; a.s += i.share; o.share = a.s / o.n;
    }
    if (!rep.some((c) => num(c.influence.share))) continue;   // not a valid round: no device moved the model
    valid++; f += 1 / rep.length;
  }
  for (const o of out) {
    o.pull = valid ? acc[o.cid].s / f : null;
    o.over = o.cid === FLAGGED && valid >= FLAG_AFTER && o.pull > PULL_BOUND;
  }
  return out;
}

/** Bytes of the frozen LoRA-A matrices that every TRAIN message also carries (12 layers x A, fp32); not in down_bytes. */
export const A_BYTES = 1_769_472;

/** Per device totals; null = never reported. down counts only rounds the device answered (a dead device received nothing).
 *  Wire estimates (DEVELOPMENT_PLAN 5.4): wup = 2 x up_bytes (report and raw update both travel); wdown = down_bytes + A
 *  for every round the device was planned (sent a TRAIN message, answered or not). */
export function cost(rounds) {
  const add = (o, k, v) => { if (num(v)) o[k] = (o[k] ?? 0) + v; };
  const out = Array.from({ length: K }, (_, cid) => ({ cid, reports: 0, up: null, ups: 0, down: null, wdown: null, secs: null, timed: 0 }));
  for (const r of rounds) for (const c of r.clients) {
    const o = out[c.cid];
    if (c.steps > 0) o.reports++;
    if (c.status === "ok" || c.status === "crashed") add(o, "down", r.down_bytes);
    if (PLANNED.has(c.status) && num(r.down_bytes)) add(o, "wdown", r.down_bytes + A_BYTES);
    add(o, "up", c.up_bytes); add(o, "secs", c.train_s);
    if (num(c.up_bytes)) o.ups++;
    if (num(c.train_s)) o.timed++;
  }
  for (const o of out) o.wup = o.up == null ? null : 2 * o.up;
  return out;
}
const PLANNED = new Set(["ok", "crashed", "failed"]);

/** Round numbers in which a device came back: its first ok or crashed report after a failed round. */
export function rejoins(rounds, cid) {
  const out = [];
  let down = false;
  for (const r of rounds) {
    const s = r.clients[cid]?.status;
    if (s === "failed") down = true;
    else if (down && (s === "ok" || s === "crashed")) { out.push(r.round); down = false; }
  }
  return out;
}

// ---- what a client's round cost, from the events alone (the "proof of work" on each device tile)
/** Batch size and sequence cut of the profiles that cap them (cover_fl/profiles.py: tiny and demo, BATCH=2, SEQ_CUT=32).
 *  The full profile has no cut and is not listed: tokens are then unknown, not guessed. */
export const PROFILE_TOKENS = { tiny: [2, 32], demo: [2, 32] };
/** Tokens a client processed in one round: steps x batch x sequence length, or null if the profile is unknown. */
export function tokensOf(profile, steps) {
  const p = PROFILE_TOKENS[profile];
  return p && Number.isFinite(steps) && steps > 0 ? steps * p[0] * p[1] : null;
}
/** Everything the tile shows for one client in one round event (null fields stay null, never 0). */
export function work(profile, e) {
  if (!e || !(e.steps > 0) || (e.status !== "ok" && e.status !== "crashed")) return null;
  const tokens = tokensOf(profile, e.steps), t = Number.isFinite(e.train_s) && e.train_s > 0 ? e.train_s : null;
  return { steps: e.steps, tokens, train_s: t, tps: tokens != null && t != null ? tokens / t : null,
    up_bytes: e.up_bytes ?? null, norm: Number.isFinite(e.report_norm) ? e.report_norm : null };
}
