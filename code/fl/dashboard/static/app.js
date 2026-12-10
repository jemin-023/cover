import { el, fmt, signed, bytes, lineChart, gainChart, tipsFor } from "./charts.js";
import * as S from "./store.js";

const $ = (id) => document.getElementById(id);
const COLOR = { a: "var(--a)", b: "var(--b)" };
const METRICS = { mean: "All devices", weak: "Weak devices", worst: "Worst device" };
const STATUS = {
  ok: ["", "trained"], crashed: ["", "crashed midway, partial work"], absent: ["", "absent"],
  skipped: ["–", "nothing to contribute"], failed: ["✕", "failed or killed"],
};
const st = {
  runs: new Map(), status: { live_run_id: null, age_s: null }, statusAt: 0, connected: false,
  session: null, picked: false, a: null, b: null, cursor: null, metric: "mean", playing: null, first: true,
};

// ------------------------------------------------------------------ data
async function loadReplays() {
  try {
    for (const r of await (await fetch("/api/replays")).json()) st.runs.set(r.run_id, r);
  } catch { /* the notice shows the connection state */ }
  render();
}
function connect() {
  const es = new EventSource("/api/stream");
  es.onmessage = (m) => {
    const d = JSON.parse(m.data), before = st.status.live_run_id;
    st.connected = true; st.status = d.status; st.statusAt = performance.now();
    for (const r of d.runs) st.runs.set(r.run_id, r);
    const started = d.status.live_run_id && d.status.live_run_id !== before;
    if (started) {                                  // a run just went live: it takes over a replay, never a hand-picked live session
      const s = S.sessions([...st.runs.values()]).find((x) => [...x.arms.values()].some((r) => r.run_id === d.status.live_run_id));
      if (s && (!st.picked || st.session?.startsWith("replay"))) { st.picked = false; if (s.key !== st.session) pick(s.key); }
    }
    if (d.runs.length || started || before !== d.status.live_run_id) render(); else renderBadge();
  };
  es.onerror = () => { st.connected = false; renderBadge(); };
}

// ------------------------------------------------------------------ selection
function pick(key) {
  stop();
  st.session = key; st.a = st.b = null; st.cursor = null;
}
function current() {
  const list = S.sessions([...st.runs.values()]);
  let s = list.find((x) => x.key === st.session);
  if (s?.replay && !st.picked && !list[0].replay) s = null;       // real runs come before replays, whichever loaded first
  if (!s && list.length) { s = list[0]; st.session = s.key; st.cursor = null; }
  if (s) {
    const arms = [...s.arms.keys()];
    const pref = ["COVER-rtr2-r0-clip", ...arms.filter((x) => x.startsWith("COVER")), ...arms];
    if (!arms.includes(st.a)) st.a = arms.includes("FedAvg-n") ? "FedAvg-n" : arms[0];
    if (!arms.includes(st.b) || st.b === st.a) st.b = pref.find((x) => arms.includes(x) && x !== st.a) || null;
  }
  return { list, s };
}
function options(sel, items, value) {
  const sig = JSON.stringify(items);
  if (sel.dataset.sig !== sig) {
    sel.dataset.sig = sig;
    sel.replaceChildren(...items.map(([v, t]) => el("option", { value: v }, t)));
  }
  sel.value = value ?? "";
}

// ------------------------------------------------------------------ player
function stop() { clearInterval(st.playing); st.playing = null; }
function play(T) {
  if (st.playing) { stop(); return render(); }
  if (st.cursor == null || st.cursor >= T) st.cursor = 0;
  st.playing = setInterval(() => {
    st.cursor++;
    if (st.cursor >= T) stop();
    render();
  }, +$("speed").value);
  render();
}

// ------------------------------------------------------------------ render
function render() {
  const { list, s } = current();
  $("main").hidden = !s;
  $("caveat").hidden = !s?.replay;
  if (!s) { renderBadge(); return; }
  const T = s.config.T, side = (arm, id) => arm && {
    id, arm, run: s.arms.get(arm), label: S.armLabel(arm, s), color: COLOR[id], rounds: S.upto(s.arms.get(arm), st.cursor),
  };
  const A = side(st.a, "a"), B = side(st.b, "b"), sides = [B, A].filter(Boolean);
  const name = (x) => (x.replay ? `Replay: ${x.title}` : `${[...x.arms.values()].some((r) => r.run_id === st.status.live_run_id) ? "Live" : "Finished"}: world ${x.config.world}, seed ${x.config.seed}, ${x.config.profile} profile`)
    + (x.replay ? ` (world ${x.config.world}, seed ${x.config.seed})` : "");
  options($("session"), list.map((x) => [x.key, name(x)]), s.key);
  const armItems = [...s.arms.keys()].map((x) => [x, S.armLabel(x, s)]);
  options($("armB"), st.b ? armItems.filter(([x]) => x !== st.a) : [["", "next method, not started"]], st.b);
  options($("armA"), armItems.filter(([x]) => x !== st.b), st.a);
  const received = Math.max(...sides.map((x) => x.run.rounds.length));
  const max = s.replay ? T : Math.max(received, 1), shown = st.cursor ?? received;
  $("scrub").max = max; $("scrub").value = shown;
  $("scrub").setAttribute("aria-valuetext", `Round ${shown} of ${T}`);
  $("play").textContent = st.playing ? "Pause" : "Play";
  $("follow").hidden = s.replay || st.cursor == null;
  const running = sides.find((x) => x.run.run_id === st.status.live_run_id);
  $("roundtext").textContent = st.cursor == null && running ? `${running.label}: round ${running.run.rounds.length} of ${T}` : `Round ${shown} of ${T}`;
  renderBadge(s);
  kpis(A, B);
  $("coverage").replaceChildren(...sides.map(coverage));
  metricButtons();
  const series = sides.map((x) => ({ name: x.label, color: x.color, pts: S.curve(x.run, x.rounds).map((p) => [p.round, p[st.metric]]) }));
  lineChart($("loss"), series, T, `${METRICS[st.metric]}: loss per round`);
  $("loss").append(legend(sides));
  lossTable(sides);
  gain(sides);
  timeline(sides, T);
  influence(sides, s);
  cost(sides, s);
  devices(sides);
  stability(sides, s);
  $("killhint").hidden = s.replay;
  $("killhint").replaceChildren("Drop a device during a live run: ", el("code", {}, "docker compose -f code/fl/docker/docker-compose.yml kill client3"));
  const src = [...new Set(sides.map((x) => x.run.start.replay?.source).filter(Boolean))];
  $("foot").textContent = s.replay
    ? `Replay of recorded GPT-2 runs. Losses and device schedule are real; accuracy, norms and timings were not recorded and are not shown. Sources: ${src.join(", ")}.`
    : `Loss is cross-entropy in nats per token on held-out data, lower is better. One seed. Methods: ${sides.map((x) => x.arm).join(", ")}.`;
}

function renderBadge(s = current().s) {
  const b = $("badge"), n = $("notice"), live = st.status.live_run_id;
  const age = st.status.age_s == null ? null : st.status.age_s + (performance.now() - st.statusAt) / 1000;
  const inView = s && live && [...s.arms.values()].some((r) => r.run_id === live);
  let k = "idle", text = "WAITING FOR A RUN", note = "", nk = "";
  if (s?.replay) { k = "replay"; text = "REPLAY"; }
  else if (inView) { k = "live"; text = "LIVE"; }
  else if (s) { k = "idle"; text = "FINISHED"; }
  if (!st.connected) { if (!s?.replay) { k = "bad"; text = "DISCONNECTED"; } note = "No connection to the dashboard server. Trying again."; nk = "bad"; }
  else if (inView && age > 15) note = `No new round for ${Math.round(age)} s. The server may be waiting for a device that stopped.`;
  else if (live && !inView && s) note = "A live run is in progress. Pick it under Session.";
  else if (!s) note = "Waiting for the first event.";
  const bad = s ? [...s.arms.values()].reduce((x, r) => x + r.n_warnings, 0) : 0;
  if (!note && bad) note = `${bad} event line(s) were invalid and skipped.`;
  b.dataset.k = k;
  if (b.textContent !== text) b.textContent = text;
  n.hidden = !note; n.dataset.k = nk; n.textContent = note;
}

function kpis(A, B) {
  const last = (x) => x && S.curve(x.run, x.rounds).at(-1);
  // compare at the last round both methods have evaluated
  let pa = last(A), pb = last(B);
  if (pa && pb && pa.round !== pb.round) {
    const r = Math.min(pa.round, pb.round), at = (x) => S.curve(x.run, x.rounds).find((p) => p.round === r);
    pa = at(A); pb = at(B);
  }
  const ready = pa && pb && pa.round > 0;
  const diff = (key, label) => {
    const d = ready ? pb[key] - pa[key] : null;
    const word = d == null ? (A && B && A.rounds.length && B.rounds.length ? "no evaluation yet" : "needs both methods") : Math.abs(d) < 0.005 ? `no real difference, round ${pa.round}`
      : `${B.label} ${d < 0 ? "better" : "worse"} than ${A.label}, round ${pa.round}`;
    return [label, signed(d), word];
  };
  const both = (x) => x && `${x.rounds.length} rounds`;
  const trained = (x) => x ? S.K - S.coverage(x.rounds).filter((row) => row.some((n) => n === 0)).length : null;
  const ended = A?.run.end && B?.run.end && st.cursor == null && A.run.end.ok && B.run.end.ok;
  const fin = ended ? B.run.end.summary.xent - A.run.end.summary.xent : null;
  const items = [
    ended ? ["Final loss difference", signed(fin), `${B.label} ${fin < 0 ? "better" : "worse"}; mean of the last 4 evaluations, one seed`] : diff("mean", "Loss difference, all devices"),
    diff("weak", "Loss difference, weak devices"),
    diff("worst", "Loss difference, worst device"),
    ["Devices that reached every layer", ...(B ? [`${trained(B)} vs ${trained(A)}`, `of 5: ${B.label} vs ${A.label}, after ${both(B)}`] : [String(trained(A)), `of 5: ${A.label}, after ${both(A)}`])],
  ];
  $("kpis").replaceChildren(...items.map(([l, v, sub]) => el("div", { class: "kpi" }, el("div", { class: "l" }, l), el("div", { class: "v" }, v), el("div", { class: "s" }, sub))));
}

const armHead = (x) => el("div", { class: "armname" }, el("span", { class: "key", style: `background:${x.color}` }), el("h3", {}, x.label), el("code", {}, x.arm));
const devName = (c) => el("div", { class: "name" }, c.domain, el("small", { style: "color:var(--ink3)" }, ` client${c.cid}${S.WEAK.includes(c.cid) ? ", weak" : ""}`));

function coverage(x) {
  const n = S.coverage(x.rounds), T = Math.max(1, x.rounds.length), now = x.rounds.at(-1);
  const grid = el("div", { class: "cov" }, el("div", { class: "h", style: "text-align:left" }, "Layer"));
  for (let l = 1; l <= S.L; l++) grid.append(el("div", { class: "h" }, String(l)));
  for (const c of x.run.start.clients) {
    grid.append(devName(c));
    for (let l = 0; l < S.L; l++) {
      const v = n[c.cid][l], cur = now?.clients[c.cid], active = cur && cur.steps > 0 && l >= cur.lowest;
      const cell = el("div", { class: "cell" + (v ? "" : " never") + (active ? " now" : ""), "data-tip": `${c.domain}, layer ${l + 1}\nTrained in ${v} of ${x.rounds.length} rounds${active ? "\nTrained this round" : ""}` });
      if (v) cell.style.background = `rgba(var(--cov), calc(var(--cov-min) + (1 - var(--cov-min)) * ${(v / T).toFixed(3)}))`;
      else cell.textContent = "×";
      grid.append(cell);
    }
  }
  grid.append(el("div", { class: "name sub" }, "This round"));
  for (let l = 0; l < S.L; l++) {
    const v = now ? now.reporters_per_block[l] : null;
    grid.append(el("div", { class: "n" + (v === 0 ? " zero" : ""), "data-tip": `Layer ${l + 1}: trained by ${v ?? "–"} devices this round` }, v == null ? "–" : String(v)));
  }
  const g = S.gaps(x.rounds), none = n.map((r, k) => [r, k]).filter(([r]) => r.every((v) => v === 0)).map(([, k]) => k);
  const names = (ks) => ks.map((k) => x.run.start.clients[k].domain).join(" and ");
  let msg = "Every device has trained every layer.";
  if (!x.rounds.length) msg = "No rounds yet.";
  else if (g.length) msg = `${names(g.map((q) => q.cid))} never trained ${Math.max(...g.map((q) => q.layers))} of 12 layers.`;
  if (none.length && x.rounds.length) msg = (g.length ? msg + " " : "") + `${names(none)} has not taken part yet.`;
  return el("div", {}, armHead(x), grid, el("p", { class: "callout" }, msg));
}

function metricButtons() {
  if (!$("metric").children.length) for (const [k, t] of Object.entries(METRICS)) {
    const b = el("button", { type: "button", "data-m": k }, t);
    b.onclick = () => { st.metric = k; render(); };
    $("metric").append(b);
  }
  for (const b of $("metric").children) b.setAttribute("aria-pressed", b.dataset.m === st.metric);
}
const legend = (sides) => el("div", { class: "legend" }, ...sides.map((x) => el("span", {}, el("span", { class: "key", style: `background:${x.color}` }), x.label)));

function lossTable(sides) {
  const cs = sides.map((x) => S.curve(x.run, x.rounds)), rounds = [...new Set(cs.flat().map((p) => p.round))].sort((p, q) => p - q);
  const head = el("tr", {}, el("th", {}, "Round"), ...sides.flatMap((x) => Object.values(METRICS).map((t) => el("th", {}, `${x.label}: ${t.toLowerCase()}`))));
  const rows = rounds.map((r) => el("tr", {}, el("td", {}, r === 0 ? "untrained" : String(r)), ...cs.flatMap((c) => {
    const p = c.find((q) => q.round === r); return Object.keys(METRICS).map((k) => el("td", {}, fmt(p?.[k], 3))); })));
  $("losstable").replaceChildren(el("table", {}, el("thead", {}, head), el("tbody", {}, ...rows)));
}

function gain(sides) {
  const cs = sides.map((x) => S.curve(x.run, x.rounds));
  const rows = sides[0].run.start.clients.map((c) => ({
    label: c.domain, sub: S.WEAK.includes(c.cid) ? "weak device" : `client${c.cid}`,
    values: sides.map((x, i) => ({ name: x.label, color: x.color, v: cs[i].length > 1 ? x.run.start.base_eval.ce[c.cid] - cs[i].at(-1).ce[c.cid] : NaN })),
  }));
  gainChart($("gain"), rows, "Loss improvement per device");
  $("gain").append(legend(sides));
}

function stCell(status, tip) {
  return el("div", { class: `st ${status}`, "data-tip": tip }, STATUS[status]?.[0] ?? "");
}
function timeline(sides, T) {
  if (!$("statuslegend").children.length) $("statuslegend").append(...Object.entries(STATUS).map(([k, [, t]]) => el("span", {}, stCell(k), t)));
  $("timeline").replaceChildren(...sides.map((x) => {
    const g = el("div", { class: "tl", style: `grid-template-columns: max-content repeat(${T}, minmax(0, 1fr))` });
    for (const c of x.run.start.clients) {
      g.append(devName(c));
      for (let t = 0; t < T; t++) {
        const r = x.rounds[t], e = r?.clients[c.cid];
        g.append(e ? stCell(e.status, `Round ${r.round}, ${c.domain}: ${STATUS[e.status][1]}${e.steps ? `\n${e.steps} local steps on layers ${e.lowest + 1}–12` : ""}`) : stCell("future"));
      }
    }
    return el("div", {}, armHead(x), g);
  }));
}

const pct = (v) => (v == null || !Number.isFinite(v) ? "–" : `${fmt(v * 100, Math.abs(v) < 0.0995 ? 1 : 0)}%`);
const devText = (c) => `${c.domain} (client${c.cid})${S.WEAK.includes(c.cid) ? ", weak" : ""}`;
const tableOf = (head, rows) => el("table", {}, el("thead", {}, el("tr", {}, ...head.map((h) => el("th", {}, h)))),
  el("tbody", {}, ...rows.map((r) => el("tr", {}, ...r.map((v) => el("td", {}, v))))));
/** Why a panel has no numbers for this method, or null when it has them. */
function missing(x, s, has, what) {
  if (has(x.rounds)) return null;
  if (s.replay) return `${what} was not recorded in these replays. A live run shows it.`;
  return x.rounds.length ? `this run does not report ${what.toLowerCase()} (its server runs a core without M6).` : "no rounds yet.";
}
function influence(sides, s) {
  const gap = sides.map((x) => [x, missing(x, s, S.hasInfluence, "Influence")]), on = gap.filter(([, m]) => !m).map(([x]) => x);
  const notes = new Set(gap.filter(([, m]) => m).map(([x, m]) => (s.replay ? m : `${x.label}: ${m}`)));
  $("influencenote").replaceChildren(...[...notes].map((t) => el("span", {}, t)));
  $("influencenote").hidden = !notes.size;
  $("influencebody").hidden = !on.length;
  if (!on.length) return;
  const data = on.map((x) => S.influence(x.rounds)), clients = on[0].run.start.clients;
  const rows = clients.map((c) => ({
    label: c.domain, sub: S.WEAK.includes(c.cid) ? "weak device" : `client${c.cid}`,
    values: on.map((x, i) => ({ name: x.label, color: x.color, v: data[i][c.cid].pull ?? NaN, o: data[i][c.cid] })),
  }));
  gainChart($("influence"), rows, "Pull on the shared model per device, 1 = an equal share", {
    zero: "", value: (v) => `${fmt(v)}x`, empty: "No device has reported yet.",
    refs: [{ v: 1, text: "equal share", anchor: "end" }, { v: S.PULL_BOUND, text: `${S.PULL_BOUND}x limit`, anchor: "start" }],
    tip: (r, v) => `${r.label}, ${v.name}\n${fmt(v.v)}x the pull of an equal reporter\nMean share ${pct(v.o.share)} over ${v.o.n} rounds`,
  });
  $("influence").append(legend(on));
  $("influencecall").replaceChildren(...on.map((x, i) => {
    const over = data[i].filter((o) => o.over).map((o) => `${clients[o.cid].domain} (${fmt(o.pull, 3)}x)`);
    const early = data[i].filter((o) => o.n && !o.over && o.pull > S.PULL_BOUND).map((o) => `${clients[o.cid].domain} (${fmt(o.pull, 3)}x, ${o.n} ${o.n === 1 ? "round" : "rounds"})`);
    const main = !data[i].some((o) => o.n >= 3) ? "too few rounds to judge yet." : over.length ? `⚠ above the limit: ${over.join(", ")}.`
      : early.length ? "no device above the limit for 3 rounds or more." : "✓ no device above the limit.";
    return el("p", { class: "callout" }, `${x.label}: ${main}${early.length ? ` Above it so far, too few rounds to judge: ${early.join(", ")}.` : ""}`);
  }));
  const head = ["Device", ...on.flatMap((x) => ["share, last round", "mean share", "mean weight", "strongest clip", "rounds clipped"].map((t) => `${x.label}: ${t}`))];
  const body = clients.map((c) => [devText(c), ...data.flatMap((d) => {
    const o = d[c.cid];
    return [pct(o.last), pct(o.share), fmt(o.weight), o.clip == null ? "–" : o.capped ? `cut to ${pct(o.clip)}` : "none", o.reported ? `${o.capped} of ${o.reported}` : "–"];
  })]);
  $("influencetable").replaceChildren(tableOf(head, body));
}
function cost(sides, s) {
  $("cost").replaceChildren(...sides.map((x) => {
    const m = missing(x, s, S.hasCost, "Cost");
    if (m) return el("div", {}, armHead(x), el("p", { class: "sub" }, m[0].toUpperCase() + m.slice(1)));
    const c = S.cost(x.rounds), sum = (k) => (c.some((o) => o[k] != null) ? c.reduce((a, o) => a + (o[k] ?? 0), 0) : null);
    const rows = x.run.start.clients.map((d) => {
      const o = c[d.cid];
      return [devText(d), o.ups ? bytes(Math.round(o.up / o.ups)) : "–", bytes(o.up), bytes(o.down), o.timed ? `${fmt(o.secs / o.timed, 1)} s` : "–"];
    });
    rows.push(["All devices", "", bytes(sum("up")), bytes(sum("down")), ""]);
    return el("div", {}, armHead(x), el("div", { class: "scroll" }, tableOf(["Device", "Upload per report", "Uploaded so far", "Downloaded so far", "Training time per report"], rows)),
      !c.some((o) => o.timed) && sum("reports") ? el("p", { class: "sub" }, "This run does not send training time.") : null);
  }));
}

function devices(sides) {
  const ref = sides[0], now = ref.rounds.at(-1);
  const head = ["Device", "Data", "Step budget", "Available", "Crash chance", `Now (${ref.label})`, ...sides.map((x) => `Rounds trained, ${x.label}`)];
  const rows = ref.run.start.clients.map((c) => el("tr", {}, ...[
    `${c.domain} (client${c.cid})${S.WEAK.includes(c.cid) ? ", weak" : ""}`, `${c.n_train} texts`, `${c.tau} steps`,
    `${Math.round(c.avail * 100)}%`, `${Math.round(c.middrop * 100)}%`, now ? STATUS[now.clients[c.cid].status][1] : "–",
    ...sides.map((x) => { const t = S.tally(x.rounds, c.cid); return `${(t.ok || 0) + (t.crashed || 0)} of ${x.rounds.length}`; }),
  ].map((v) => el("td", {}, v))));
  $("devices").replaceChildren(el("table", {}, el("thead", {}, el("tr", {}, ...head.map((h) => el("th", {}, h)))), el("tbody", {}, ...rows)));
}

function stability(sides) {
  const WORD = {
    failed: "✕ Stopped: the loss became infinite or undefined.", worse: "⚠ Worse than the untrained model.",
    ok: "✓ Better than the untrained model.", none: "Not evaluated yet.",
  };
  $("stability").replaceChildren(el("div", { class: "stab" }, ...sides.map((x) => {
    const h = S.health(x.run, x.rounds, st.cursor), c = S.curve(x.run, x.rounds), peak = c.slice(1).reduce((m, p) => (p.mean > m.mean ? p : m), { mean: -Infinity });
    const parts = [armHead(x), el("div", { class: "state" }, WORD[h])];
    if (c.length > 1) parts.push(el("div", { class: "sub" }, `Loss ${fmt(c[0].mean)} untrained, ${fmt(c.at(-1).mean)} now, highest ${fmt(peak.mean)} at round ${peak.round}.`));
    const r = x.rounds.at(-1);
    if (r && S.recorded(x.run, "theta_norm")) parts.push(el("div", { class: "sub" }, `Size of the shared update (norm): ${fmt(r.theta_norm, 3)}.`));
    return el("div", {}, ...parts);
  })));
}

// ------------------------------------------------------------------ wiring
$("session").onchange = (e) => { st.picked = true; pick(e.target.value); render(); };
$("armA").onchange = (e) => { st.a = e.target.value; render(); };
$("armB").onchange = (e) => { st.b = e.target.value; render(); };
$("play").onclick = () => { const s = current().s; if (s) play(s.replay ? s.config.T : Math.max(...[st.a, st.b].filter(Boolean).map((x) => s.arms.get(x).rounds.length))); };
$("speed").onchange = () => { if (st.playing) { const s = current().s; stop(); play(+$("scrub").max); } };
$("scrub").oninput = (e) => { stop(); st.cursor = +e.target.value; render(); };
$("follow").onclick = () => { stop(); st.cursor = null; render(); };
$("theme").onclick = () => {
  const dark = document.documentElement.dataset.theme === "dark";
  document.documentElement.dataset.theme = dark ? "light" : "dark";
  $("theme").textContent = dark ? "Dark" : "Light";
};
["coverage", "gain", "timeline", "influence"].forEach((id) => tipsFor($(id)));
let rz; addEventListener("resize", () => { clearTimeout(rz); rz = setTimeout(render, 120); });
setInterval(() => renderBadge(), 1000);
loadReplays();
connect();
