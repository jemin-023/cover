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
