import { el, fmt, signed, bytes, lineChart, gainChart, tipsFor } from "./charts.js";
import * as S from "./store.js";
import * as H from "./hood.js";

const $ = (id) => document.getElementById(id);
const COLOR = { a: "var(--a)", b: "var(--b)" };
// Further recordings of the same session (stage, 16 Dec: COVER against every other method) on the loss chart only.
const EXTRA = ["#6d28d9", "#2563eb", "#a16207", "#64748b", "#be185d"];
const METRICS = { mean: "All devices", weak: "Weak devices", worst: "Worst device" };
// Status cells carry no symbols: each status has its own fill (solid, hatched, outlined, grey, red),
// so it still reads on a greyscale projector. The label is in the tooltip and the legend.
const STATUS = {
  ok: ["", "trained"], crashed: ["", "crashed midway, partial work"], absent: ["", "absent"],
  skipped: ["", "nothing to contribute"], failed: ["", "failed or killed"],
};
// CPU limits from docker-compose.yml (client0..client4). Shown only for runs from the Compose stack.
const COMPOSE_CPUS = [2.0, 1.5, 1.0, 0.75, 0.5];
const STALL_S = 90;                    // a normal round takes ~25 s; a failed device costs one deadline (40-80 s)
const KILL_CMD = "docker kill coverdemo-client2-1";
const desk = window.cover || null;      // the desktop app's bridge (Electron preload); null in a browser
let dstate = null;                      // its last state: driver, cue, stack, view

const st = {
  runs: new Map(), status: { live_run_id: null, age_s: null }, statusAt: 0, connected: false,
  session: null, picked: false, a: null, b: null, cursor: null, metric: "weak", playing: null,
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
    if (arms.length === 1 && arms[0] !== "FedAvg-n") {      // a live run with no baseline recording beside it yet
      st.b = arms[0]; st.a = null;
      return { list, s };
    }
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
const liveOf = (s) => (s.replay ? null : [...s.arms.values()].find((r) => r.run_id === st.status.live_run_id) ?? null);
const isLive = (s) => liveOf(s) != null;
/** A Compose run that is not running now: a recording, real but one seed. */
const isRecording = (s) => !s.replay && !isLive(s);
function sessionName(x) {
  if (x.replay) return `Replay: ${x.title} (world ${x.config.world}, seed ${x.config.seed})`;
  return `${isLive(x) ? "Live" : "Recorded"}: world ${x.config.world}, seed ${x.config.seed}, ${x.config.profile} profile`;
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
  if (!s) { renderBadge(); return; }
  // While a run is live and followed, every side is shown up to the live round, so the finished baseline
  // recording is compared at the same point in time (not its round 12 against the live round 6).
  const T = s.config.T, liveRun = liveOf(s), cut = st.cursor ?? (liveRun ? liveRun.rounds.length : null);
  const side = (arm, id) => arm && {
    id, arm, run: s.arms.get(arm), label: S.armLabel(arm, s), color: COLOR[id], rounds: S.upto(s.arms.get(arm), cut),
  };
  const A = side(st.a, "a"), B = side(st.b, "b"), sides = [B, A].filter(Boolean);
  options($("session"), list.map((x) => [x.key, sessionName(x)]), s.key);
  const armItems = [...s.arms.keys()].map((x) => [x, S.armLabel(x, s)]);
  options($("armB"), st.b ? armItems.filter(([x]) => x !== st.a) : [["", "next method, not started"]], st.b);
  options($("armA"), st.a ? armItems.filter(([x]) => x !== st.b) : [["", "no recording loaded"]], st.a);
  const received = liveRun ? liveRun.rounds.length : Math.max(...sides.map((x) => x.run.rounds.length));
  const max = s.replay ? T : Math.max(received, 1), shown = st.cursor ?? received;
  $("scrub").max = max; $("scrub").value = shown;
  $("scrub").style.setProperty("--p", `${max > 0 ? (100 * shown / max).toFixed(2) : 0}%`);   // filled part of the track
  $("scrub").setAttribute("aria-valuetext", `Round ${shown} of ${T}`);
  $("play").textContent = st.playing ? "Pause" : "Play";
  $("play").dataset.playing = st.playing ? "1" : "";
  $("follow").hidden = s.replay || st.cursor == null;
  const running = sides.find((x) => x.run.run_id === st.status.live_run_id);
  $("roundtext").textContent = `${st.cursor == null && running ? running.run.rounds.length : shown} / ${T}`;
  renderBadge(s);
  ident(sides, s);
  nodes(B || A, s);
  kpis(A, B);
  timeline(sides, T);
  $("coverage").replaceChildren(...sides.map(coverage));
  metricButtons();
  const extras = [...s.arms.keys()].filter((x) => x !== st.a && x !== st.b).map((arm, i) => ({
    id: arm, arm, run: s.arms.get(arm), label: S.armLabel(arm, s), color: EXTRA[i % EXTRA.length],
    rounds: S.upto(s.arms.get(arm), cut) }));
  const drawn = [...sides, ...extras];
  const series = drawn.map((x) => ({ name: x.label, color: x.color, pts: S.curve(x.run, x.rounds).map((p) => [p.round, p[st.metric]]) }));
  lineChart($("loss"), series, T, `${METRICS[st.metric]}: loss per round`, "nats/token (lower is better)");
  $("loss").append(legend(drawn));
  lossTable(sides);
  gain(sides);
  influence(sides, s);
  cost(sides, s);
  devices(sides);
  stability(sides, s);
  $("killhint").hidden = !isLive(s);
  $("killhint").replaceChildren("Drop a device during a live run: ", el("code", {}, KILL_CMD), ". Bring it back: ", el("code", {}, KILL_CMD.replace("kill", "start")), ".");
  const src = [...new Set(sides.map((x) => x.run.start.replay?.source).filter(Boolean))];
  $("foot").textContent = s.replay
    ? `Replay of recorded GPT-2 runs. Losses and device schedule are real; accuracy, norms and timings were not recorded and are not shown. Sources: ${src.join(", ")}.`
    : `Loss is next-token cross-entropy in nats per token on each device's held-out data; lower is better. One seed. Methods: ${sides.map((x) => x.arm).join(", ")}.`;
}

function renderBadge(s = current().s) {
  const b = $("badge"), n = $("notice"), live = st.status.live_run_id;
  const age = st.status.age_s == null ? null : st.status.age_s + (performance.now() - st.statusAt) / 1000;
  const inView = s && live && isLive(s);
  let k = "idle", text = "WAITING", note = "", nk = "";
  if (s?.replay) { k = "replay"; text = "REPLAY"; }
  else if (inView) { k = "live"; text = "LIVE"; }
  else if (s) { k = "idle"; text = "RECORDED"; }
  if (!st.connected) { if (!s?.replay) { k = "bad"; text = "DISCONNECTED"; } note = "No connection to the dashboard server. Trying again."; nk = "bad"; }
  else if (inView && age > STALL_S) note = `No new round for ${Math.round(age)} s. The server may be waiting for a device that stopped.`;
  else if (live && !inView && s) note = "A live run is in progress. Pick it under Session.";
  else if (!s) note = "Waiting for the first event.";
  const bad = s ? [...s.arms.values()].reduce((x, r) => x + r.n_warnings, 0) : 0;
  if (!note && bad) note = `${bad} event line(s) were invalid and skipped.`;
  b.dataset.k = k;
  if (b.textContent !== text) b.textContent = text;
  if (n.textContent !== note) n.textContent = note;
  n.hidden = !note; n.dataset.k = nk;
}

/** One line naming exactly what is on screen (FE5): method code, learning rate, profile, engine and seed. */
function ident(sides, s) {
  const parts = sides.map((x) => {
    const c = x.run.start.config;
    return [el("b", {}, x.label), ` ${x.arm}, lr0 ${c.lr0}${x.arm === "FedAvg-n" ? " (untuned)" : ""}`];
  });
  const c = s.config;
  $("ident").replaceChildren(...parts.flatMap((p, i) => (i ? [" vs ", ...p] : p)),
    ` · world ${c.world}, seed ${c.seed}, ${c.profile} profile, ${c.T} rounds, ${c.engine ?? "replay"} engine`);
  const cav = $("caveat");
  cav.hidden = !s.replay && !isRecording(s);
  if (s.replay) cav.replaceChildren(el("strong", {}, "Not evidence. "), "Recorded runs on development seeds. The COVER variant was chosen using these same seeds, so these numbers favour it.");
  else cav.replaceChildren(el("strong", {}, "Real Compose run, one seed, demo profile, not evidence. "), "Recorded on this laptop. The preregistered results are in the slides.");
}

const armHead = (x) => el("div", { class: "armname" }, el("h3", { style: `color:${x.color}` }, x.label),
  el("span", { class: "note" }, x.arm + (x.arm === "FedAvg-n" ? `, untuned lr0 ${x.run.start.config.lr0}` : "")));
const devName = (c) => el("div", { class: "name" }, c.domain, el("small", {}, ` client ${c.cid}${S.WEAK.includes(c.cid) ? ", weak" : ""}`));
const cap = (t) => t.charAt(0).toUpperCase() + t.slice(1);
const layers = (e) => (e && e.steps > 0 ? (e.lowest === 0 ? "all 12 layers" : `layers ${e.lowest + 1}–12`) : "no layers");

/** The device strip: what each container is doing in the round on screen. */
function nodes(x, s) {
  const now = x.rounds.at(-1), compose = s.config.engine === "flower";
  $("nodesnote").textContent = compose
    ? "Five Flower containers on this laptop, each capped to its own CPU share. Raw text never leaves a device; only LoRA updates do."
    : "Five simulated devices from a recorded GPU run. Raw text never leaves a device; only LoRA updates do.";
  $("nodes").replaceChildren(...x.run.start.clients.map((c) => {
    const e = now?.clients[c.cid], t = S.tally(x.rounds, c.cid), trained = (t.ok || 0) + (t.crashed || 0);
    const back = S.rejoins(x.rounds, c.cid), justBack = now && back.at(-1) === now.round;
    const status = e?.status ?? "future";
    const spec = [`${c.tau} local step${c.tau === 1 ? "" : "s"}`, `${c.n_train} texts`].join(" · ");
    const w = s.replay ? null : S.work(s.config.profile, e);
    return el("div", { class: "node", "data-s": status, "data-back": justBack ? "" : null, "data-cid": c.cid },
      el("div", { class: "top" }, el("span", { class: "dom" }, c.domain), el("span", { class: "cid" }, `Client ${c.cid}`)),
      el("div", { class: "spec" }, compose ? el("span", { class: "cpucap" }, `${COMPOSE_CPUS[c.cid]} CPU · `) : null, spec + (S.WEAK.includes(c.cid) ? " · weak device" : "")),
      el("div", { class: "hw", "data-cid": c.cid, hidden: "" }),
      el("div", { class: "state" }, e ? (justBack ? "Back after a failure" : cap(STATUS[status][1])) : "Waiting"),
      el("div", { class: "meta" }, el("div", {}, e ? cap(`${layers(e)} this round`) : "Not started"), el("div", {}, `Trained in ${trained} of ${x.rounds.length} rounds`)),
      el("div", { class: "bar10", role: "img", "aria-label": `trained in ${trained} of ${s.config.T} rounds` },
        el("i", { style: `width:${(100 * trained / s.config.T).toFixed(1)}%` })),
      workBlock(w, s.replay, e));
  }));
  paintTiles();
}

/** This round's proof of work for one device, from the events alone: steps, tokens, time, speed, bytes, update norm. */
function workBlock(w, replay, e) {
  if (replay) return null;
  if (!w) return el("div", { class: "work none" }, e ? "No update this round" : "");
  const row = (k, v) => el("div", {}, el("span", { class: "k" }, k), el("span", { class: "v" }, v));
  return el("div", { class: "work" },
    row("Steps", `${w.steps}` + (w.tokens != null ? ` · ${w.tokens.toLocaleString("en-US")} tokens` : "")),
    row("Train", w.train_s != null ? `${w.train_s.toFixed(1)} s` + (w.tps != null ? ` · ${Math.round(w.tps)} tok/s` : "") : "–"),
    row("Sent", `${bytes(w.up_bytes)} · norm ${fmt(w.norm, 2)}`));
}

/** The live hardware part of each tile (telemetry). Hidden for replays, recordings and stale telemetry. */
function paintTiles() {
  const { s } = current(), tele = s && !s.replay && isLive(s) ? H.telemetryNow() : null;
  for (const hw of $("nodes").querySelectorAll(".hw")) {
    const cid = +hw.dataset.cid, c = tele && H.container(cid), spec = hw.parentElement.querySelector(".cpucap");
    if (spec) spec.hidden = !!c && c.device === "gpu";
    if (!tele) {
      const quiet = s && !s.replay && isLive(s);
      hw.hidden = !quiet; hw.dataset.off = "1";
      hw.replaceChildren(quiet && !c ? el("span", { class: "off" }, "telemetry offline") : "");
      continue;
    }
    hw.hidden = false; delete hw.dataset.off;
    if (!c) { hw.replaceChildren(el("span", { class: "off" }, "no container found")); continue; }
    const gpu = c.device === "gpu", val = c.cpu_pct == null ? null : gpu ? tele.gpu?.util : c.cpu_pct;
    const label = gpu ? (val == null ? "GPU" : `GPU ${val.toFixed(0)}%`)
      : (c.cpu_pct == null ? "CPU" : `CPU ${c.cpu_pct.toFixed(0)}%` + (c.cpu_cap ? ` of ${100 * c.cpu_cap}%` : ""));
    const memTxt = c.mem_used == null ? null : `RAM ${H.mb(c.mem_used)}` + (c.mem_cap ? ` / ${H.mb(c.mem_cap)}` : "")
      + (gpu && tele.gpu ? ` · VRAM ${(tele.gpu.mem_used_mb / 1024).toFixed(1)} / ${(tele.gpu.mem_total_mb / 1024).toFixed(1)} GB (shared)` : "");
    hw.replaceChildren(
      el("span", { class: "hwbadge", "data-d": c.device, "data-tip": `${c.name} (${c.id})\n${c.image}` }, H.hwLabel(c, tele.gpu)),
      el("div", { class: "hwrow" }, el("span", { class: "hwval" }, c.state === "running" ? label : c.state),
        H.spark(H.sparkSeries(tele.history, c), { w: 110, h: 24, max: gpu ? 100 : c.cpu_cap ? 100 * c.cpu_cap : null })),
      memTxt ? el("div", { class: "hwmem" }, memTxt) : null);
  }
  const fp = $("fpline"), items = s ? H.lastRunProof(H.hood.proof, hoodCtx().runId) : [];
  const own = s && items.length && [...s.arms.values()].some((r) => r.run_id === items.at(-1).run_id);
  fp.hidden = !own;
  if (own) {
    const last = items.at(-1), prev = items.at(-2);
    fp.replaceChildren("Shared model fingerprint ", el("code", {}, last.fingerprint), ` at round ${last.round}`,
      ...(prev ? [` (was `, el("code", {}, prev.fingerprint), ` at round ${prev.round}). It changes every time the server updates the shared weights.`] : [". It changes whenever the shared LoRA weights change."]));
  }
}
function hoodCtx() {
  const { s } = current();
  return { live: !!s && !s.replay && isLive(s), replay: !!s?.replay, runId: s?.arms.get(st.b)?.run_id ?? null };
}

function kpis(A, B) {
  if (!A) {                                        // only the method: nothing to compare against yet
    const n = S.K - S.coverage(B.rounds).filter((row) => row.some((v) => v === 0)).length;
    const none = (what) => [`Loss difference, ${what}`, "–", "needs the baseline recording (dashboard/stage/)", ""];
    $("kpis").replaceChildren(...[none("all devices"), none("weak devices"), none("worst device"), ["Devices that reached every layer", String(n), `of 5: ${B.label}, after ${B.rounds.length} rounds`, ""]]
      .map(([l, v, sub, d]) => el("div", { class: "kpi" }, el("div", { class: "l" }, l), el("div", { class: "v", "data-d": d }, v), el("div", { class: "s" }, sub))));
    return;
  }
  const last = (x) => x && S.curve(x.run, x.rounds).at(-1);
  // compare at the last round both methods have evaluated
  let pa = last(A), pb = last(B);
  if (pa && pb && pa.round !== pb.round) {
    const r = Math.min(pa.round, pb.round), at = (x) => S.curve(x.run, x.rounds).find((p) => p.round === r);
    pa = at(A); pb = at(B);
  }
  const ready = pa && pb && pa.round > 0;
  const dir = (d) => (d == null || Math.abs(d) < 0.005 ? "" : d < 0 ? "better" : "worse");
  const diff = (key, label) => {
    const d = ready ? pb[key] - pa[key] : null;
    const word = d == null ? (A && B && A.rounds.length && B.rounds.length ? "no evaluation yet" : "needs both methods") : Math.abs(d) < 0.005 ? `no real difference, round ${pa.round}`
      : `${B.label} ${d < 0 ? "lower (better)" : "higher (worse)"} than ${A.label}, round ${pa.round}`;
    return [label, signed(d), word, dir(d)];
  };
  const trained = (x) => x ? S.K - S.coverage(x.rounds).filter((row) => row.some((n) => n === 0)).length : null;
  // all three loss cards compare the same evaluation round. run_end's summary.xent (mean of the last 4
  // evaluations) is not used: with eval every 3 rounds it reaches back to round 3, just after the kill.
  const items = [
    diff("mean", "Loss difference, all devices"),
    diff("weak", "Loss difference, weak devices"),
    diff("worst", "Loss difference, worst device"),
    ["Devices that reached every layer", ...(B ? [`${trained(B)} vs ${trained(A)}`, `of 5: ${B.label} vs ${A.label}, after ${B.rounds.length} rounds`] : [String(trained(A)), `of 5: ${A.label}, after ${A.rounds.length} rounds`]), ""],
  ];
  $("kpis").replaceChildren(...items.map(([l, v, sub, d]) => el("div", { class: "kpi" },
    el("div", { class: "l" }, l), el("div", { class: "v", "data-d": d }, v), el("div", { class: "s" }, sub))));
}

function coverage(x) {
  const n = S.coverage(x.rounds), T = Math.max(1, x.rounds.length), now = x.rounds.at(-1);
  const grid = el("div", { class: "cov" }, el("div", { class: "h", style: "text-align:left" }, "Layer"));
  for (let l = 1; l <= S.L; l++) grid.append(el("div", { class: "h" }, String(l)));
  for (const c of x.run.start.clients) {
    grid.append(devName(c));
    for (let l = 0; l < S.L; l++) {
      const v = n[c.cid][l], cur = now?.clients[c.cid], active = cur && cur.steps > 0 && l >= cur.lowest;
      const cell = el("div", { class: "cell" + (v ? "" : " never") + (active ? " now" : ""), "data-tip": `${c.domain}, layer ${l + 1}\nTrained in ${v} of ${x.rounds.length} rounds${active ? "\nTrained this round" : ""}` });
      if (v) cell.style.background = `rgba(var(--heat), ${(0.18 + 0.82 * v / T).toFixed(3)})`;
      grid.append(cell);
    }
  }
  grid.append(el("div", { class: "name sub" }, "Devices this round"));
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
const legend = (sides) => el("div", { class: "legend" }, ...sides.map((x) => el("span", { style: `color:${x.color}`, class: "lkey" }, x.label)));

function lossTable(sides) {
  const cs = sides.map((x) => S.curve(x.run, x.rounds)), rounds = [...new Set(cs.flat().map((p) => p.round))].sort((p, q) => p - q);
  const head = el("tr", {}, el("th", {}, "Round"), ...sides.flatMap((x) => Object.values(METRICS).map((t) => el("th", { class: "n" }, `${x.label}: ${t.toLowerCase()}`))));
  const rows = rounds.map((r) => el("tr", {}, el("td", {}, r === 0 ? "untrained" : String(r)), ...cs.flatMap((c) => {
    const p = c.find((q) => q.round === r); return Object.keys(METRICS).map((k) => el("td", { class: "n" }, fmt(p?.[k], 3))); })));
  $("losstable").replaceChildren(el("table", {}, el("thead", {}, head), el("tbody", {}, ...rows)));
}

function gain(sides) {
  // like the loss cards: every method at the last round all of them have evaluated
  const cs = sides.map((x) => S.curve(x.run, x.rounds));
  const r = Math.min(...cs.map((c) => c.at(-1).round)), at = cs.map((c) => (r > 0 ? c.find((q) => q.round === r) : null));
  const rows = sides[0].run.start.clients.map((c) => ({
    label: c.domain, sub: S.WEAK.includes(c.cid) ? "weak device" : `client ${c.cid}`,
    values: sides.map((x, i) => ({ name: x.label, color: x.color, v: at[i] ? x.run.start.base_eval.ce[c.cid] - at[i].ce[c.cid] : NaN })),
  }));
  gainChart($("gain"), rows, "Loss improvement per device");
  $("gain").append(legend(sides));
}

function stCell(status, tip, extra = "") {
  return el("div", { class: `st ${status}${extra}`, "data-tip": tip }, STATUS[status]?.[0] ?? "");
}
function timeline(sides, T) {
  if (!$("statuslegend").children.length) {
    $("statuslegend").append(...Object.entries(STATUS).map(([k, [, t]]) => el("span", {}, stCell(k), t)),
      el("span", {}, stCell("ok", null, " rejoin"), "back after a failure"));
  }
  $("timeline").replaceChildren(...sides.map((x) => {
    const g = el("div", { class: "tl", style: `grid-template-columns: max-content repeat(${T}, minmax(0, 1fr))` });
    g.append(el("div", { class: "h", style: "text-align:left" }, "Round"));
    for (let t = 1; t <= T; t++) g.append(el("div", { class: "h" }, String(t)));
    for (const c of x.run.start.clients) {
      const back = new Set(S.rejoins(x.rounds, c.cid));
      g.append(devName(c));
      for (let t = 0; t < T; t++) {
        const r = x.rounds[t], e = r?.clients[c.cid];
        if (!e) { g.append(stCell("future", `Round ${t + 1}: not run yet`)); continue; }
        const again = back.has(r.round);
        g.append(stCell(e.status, `Round ${r.round}, ${c.domain}: ${STATUS[e.status][1]}${again ? ", rejoined" : ""}${e.steps ? `\n${e.steps} local steps on ${layers(e)}` : ""}`, again ? " rejoin" : ""));
      }
    }
    return el("div", {}, armHead(x), g);
  }));
}

const pct = (v) => (v == null || !Number.isFinite(v) ? "–" : `${fmt(v * 100, Math.abs(v) < 0.0995 ? 1 : 0)}%`);
const devText = (c) => `${c.domain} (client ${c.cid})${S.WEAK.includes(c.cid) ? ", weak" : ""}`;
const tableOf = (head, rows, num = () => false) => el("table", {}, el("thead", {}, el("tr", {}, ...head.map((h, i) => el("th", { class: num(i) ? "n" : null }, h)))),
  el("tbody", {}, ...rows.map((r) => el("tr", { class: r.total ? "total" : null }, ...r.map((v, i) => el("td", { class: num(i) ? "n" : null }, v))))));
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
    label: c.domain, sub: c.cid === S.FLAGGED ? "data-rich, tested" : S.WEAK.includes(c.cid) ? "weak device" : `client ${c.cid}`,
    values: on.map((x, i) => ({ name: x.label, color: x.color, v: data[i][c.cid].pull ?? NaN, o: data[i][c.cid] })),
  }));
  gainChart($("influence"), rows, "Pull on the combined update per device, 1 = an equal share", {
    zero: "", value: (v) => `${fmt(v)}x`, empty: "No device has reported yet.",
    refs: [{ v: 1, text: "equal share", anchor: "end" }, { v: S.PULL_BOUND, text: `${S.PULL_BOUND}x threshold`, anchor: "start" }],
    tip: (r, v) => `${r.label}, ${v.name}\n${fmt(v.v)}x the pull of an equal reporter${v.o.n ? `\nMean share ${pct(v.o.share)} over the ${v.o.n} rounds it reported` : "\nNever reported: pull 0"}`,
  });
  $("influence").append(legend(on));
  const rich = clients[S.FLAGGED].domain;
  $("influencecall").replaceChildren(...on.map((x, i) => {
    const o = data[i][S.FLAGGED], rounds = x.rounds.filter((r) => r.clients.some((c) => c.influence)).length;
    const main = o.pull == null || rounds < 3 ? "too few rounds to judge yet."
      : o.over ? `${rich} is above the threshold (${fmt(o.pull, 3)}x).` : `${rich} is below the threshold (${fmt(o.pull, 3)}x).`;
    return el("p", { class: "callout" }, `${x.label}: ${main}`);
  }));
  const head = ["Device", ...on.flatMap((x) => ["pull", "share, last round", "mean share when reporting", "mean weight", "strongest clip", "rounds clipped"].map((t) => `${x.label}: ${t}`))];
  const body = clients.map((c) => [devText(c), ...data.flatMap((d) => {
    const o = d[c.cid];
    return [o.pull == null ? "–" : o.n ? `${fmt(o.pull)}x` : "0 (never reported)", pct(o.last), pct(o.share), fmt(o.weight),
      o.clip == null ? "–" : o.capped ? `cut to ${pct(o.clip)}` : "none", o.reported ? `${o.capped} of ${o.reported}` : "–"];
  })]);
  $("influencetable").replaceChildren(tableOf(head, body));
}

/** FE3: what the app counts next to what actually travels (DEVELOPMENT_PLAN 5.4). */
function cost(sides, s) {
  $("cost").replaceChildren(...sides.map((x) => {
    const m = missing(x, s, S.hasCost, "Cost");
    if (m) return el("div", {}, armHead(x), el("p", { class: "sub" }, m[0].toUpperCase() + m.slice(1)));
    const c = S.cost(x.rounds), sum = (k) => (c.some((o) => o[k] != null) ? c.reduce((a, o) => a + (o[k] ?? 0), 0) : null);
    const timed = c.some((o) => o.timed);
    const rows = x.run.start.clients.map((d) => {
      const o = c[d.cid];
      return [devText(d), bytes(o.up), bytes(o.wup), bytes(o.wdown),
        o.timed ? `${fmt(o.secs / o.timed, 1)} s` : timed ? "–" : "not in this recording"];
    });
    const total = ["All devices", bytes(sum("up")), bytes(sum("wup")), bytes(sum("wdown")), ""];
    total.total = true;
    rows.push(total);
    return el("div", {}, armHead(x), el("div", { class: "scroll" },
      tableOf(["Device", "App-counted upload", "Wire upload, est.", "Wire download, est.", "Training time per report"], rows, (i) => i > 0 && i < 4)));
  }));
}

function devices(sides) {
  const ref = sides[0], now = ref.rounds.at(-1);
  const head = ["Device", "Data", "Step budget", "Available", "Crash chance", `Now (${ref.label})`, ...sides.map((x) => `Rounds trained, ${x.label}`)];
  const rows = ref.run.start.clients.map((c) => [
    devText(c), `${c.n_train} texts`, `${c.tau} step${c.tau === 1 ? "" : "s"}`, `${Math.round(c.avail * 100)}%`, `${Math.round(c.middrop * 100)}%`,
    now ? STATUS[now.clients[c.cid].status][1] : "–",
    ...sides.map((x) => { const t = S.tally(x.rounds, c.cid); return `${(t.ok || 0) + (t.crashed || 0)} of ${x.rounds.length}`; }),
  ]);
  $("devices").replaceChildren(tableOf(head, rows));
}

function stability(sides) {
  const WORD = {
    failed: "Stopped: the loss became infinite or undefined.", worse: "Worse than the untrained model.",
    ok: "Better than the untrained model.", none: "Not evaluated yet.",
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
$("play").onclick = () => {
  const s = current().s;
  if (s) play(s.replay ? s.config.T : liveOf(s)?.rounds.length ?? Math.max(...[st.a, st.b].filter(Boolean).map((x) => s.arms.get(x).rounds.length)));
};
$("speed").onchange = () => { if (st.playing) { stop(); play(+$("scrub").max); } };
$("scrub").oninput = (e) => { stop(); st.cursor = +e.target.value; render(); };
$("follow").onclick = () => { stop(); st.cursor = null; render(); };
function setTheme(dark) {
  document.documentElement.dataset.theme = dark ? "dark" : "light";
  $("theme").textContent = dark ? "Light" : "Dark";
  $("theme").setAttribute("aria-label", `Switch to ${dark ? "light" : "dark"} theme`);
}
$("theme").onclick = () => { setTheme(document.documentElement.dataset.theme !== "dark"); render(); };
const q = new URLSearchParams(location.search);
if (q.get("big") === "1") document.documentElement.dataset.big = "";     // projector scale
if (q.get("theme") === "dark") setTheme(true);
["nodes", "coverage", "gain", "timeline", "influence"].forEach((id) => tipsFor($(id)));

// ------------------------------------------------------------------ tabs
const tabs = () => [...document.querySelectorAll('#tablist [role="tab"]')].filter((t) => !t.hidden);
function selectTab(tab, focus = false) {
  for (const t of tabs()) {
    const on = t === tab;
    t.setAttribute("aria-selected", on); t.tabIndex = on ? 0 : -1;
    $(t.getAttribute("aria-controls")).hidden = !on;
  }
  if (focus) tab.focus();
  try { sessionStorage.setItem("cover-tab", tab.id); } catch { /* storage off */ }
  render();                                // charts measure their container, which was hidden until now
  H.paint(true);
}
$("tablist").addEventListener("click", (e) => { const t = e.target.closest('[role="tab"]'); if (t) selectTab(t); });
$("tablist").addEventListener("keydown", (e) => {
  const list = tabs(), i = list.indexOf(document.activeElement);
  const j = { ArrowRight: i + 1, ArrowLeft: i - 1, Home: 0, End: list.length - 1 }[e.key];
  if (i < 0 || j == null) return;
  e.preventDefault(); selectTab(list[(j + list.length) % list.length], true);
});
let rz; addEventListener("resize", () => { clearTimeout(rz); rz = setTimeout(render, 120); });
setInterval(() => renderBadge(), 1000);
// ------------------------------------------------------------------ desktop console (Electron only)
const STATE_TEXT = {
  idle: "Ready", starting: "Starting the stack…", running: "Run in progress", done: "Run finished",
  dead: "Run stopped: see the driver log", failed: "Preflight failed: see the driver log",
  stopping: "Stopping the stack…", stopped: "Stack stopped",
};
function command(cmd) {
  if (!desk) return;
  if (cmd === "start") desk.start({ seed: $("c-seed").value, autoCue: $("c-auto").checked });
  else if (cmd === "kill") desk.cue("k");
  else if (cmd === "restart") desk.cue("r");
  else desk.run(cmd);                       // stop, live, recorded
}
function deskState(d) {
  dstate = d;
  $("c-start").disabled = ["starting", "running", "stopping"].includes(d.driver);
  $("c-kill").disabled = d.cue !== "k";
  $("c-restart").disabled = d.cue !== "r";
  $("c-live").setAttribute("aria-pressed", d.view === "live");
  $("c-rec").setAttribute("aria-pressed", d.view === "recorded");
  const cs = $("c-state");
  cs.textContent = d.cue === "k" ? "Kill now: press K" : d.cue === "r" ? "Restart now: press R"
    : `${STATE_TEXT[d.driver] ?? d.driver} · stack ${d.stack}`;
  cs.dataset.k = d.cue ? "cue" : d.driver === "dead" || d.driver === "failed" ? "bad" : "";
}
function deskLog(lines) {
  if (!lines.length) return;
  const box = $("log"), atEnd = box.scrollTop + box.clientHeight >= box.scrollHeight - 4;
  box.append(lines.join("\n") + "\n");
  if (atEnd) box.scrollTop = box.scrollHeight;
}
if (desk) {
  $("console").hidden = false; $("tab-log").hidden = false;
  $("console").addEventListener("click", (e) => { const b = e.target.closest("[data-cmd]"); if (b && !b.disabled) command(b.dataset.cmd); });
  document.addEventListener("keydown", (e) => {
    if (e.ctrlKey || e.altKey || e.metaKey || /^(INPUT|SELECT|TEXTAREA)$/.test(document.activeElement?.tagName)) return;
    const k = e.key.toLowerCase();
    if (k === "k" && dstate?.cue === "k") command("kill");
    if (k === "r" && dstate?.cue === "r") command("restart");
  });
  desk.snapshot().then(({ state, log }) => { deskState(state); deskLog(log); });
  desk.onState(deskState);
  desk.onLog(deskLog);
}

{ const saved = (() => { try { return sessionStorage.getItem("cover-tab"); } catch { return null; } })();
  const t = saved && $(saved); if (t && !t.hidden && t !== $("tab-over")) selectTab(t); }
loadReplays();
connect();
H.start(hoodCtx, paintTiles);
