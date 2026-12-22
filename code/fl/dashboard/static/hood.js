// "Under the hood": real containers, GPU, logs, the raw event stream and model proof. Read-only, all optional:
// a missing source (no sampler, no proof file) shows a quiet note and never touches the rest of the dashboard.
import { el, svg, fmt } from "./charts.js";

const $ = (id) => document.getElementById(id);
const STALE_S = 5;
export const hood = { tele: null, fetchedAt: 0, ok: false, proof: [], tail: [], ctx: () => ({ live: false, replay: false, runId: null }) };

// ------------------------------------------------------------------ pure helpers (tested in tests/test_hood.mjs)
export const mb = (b) => (b == null ? "–" : b >= 1e9 ? `${(b / 1e9).toFixed(1)} GB` : `${Math.round(b / 1e6)} MB`);
export const rate = (b) => (b == null ? "–" : b >= 1e6 ? `${(b / 1e6).toFixed(1)} MB/s` : `${(b / 1e3).toFixed(0)} kB/s`);
export function uptime(s) {
  if (s == null) return "–";
  s = Math.round(s);
  return s >= 3600 ? `${Math.floor(s / 3600)} h ${Math.floor(s / 60) % 60} min` : s >= 60 ? `${Math.floor(s / 60)} min ${s % 60} s` : `${s} s`;
}
/** Short GPU name for a badge: "NVIDIA GeForce RTX 4050 Laptop GPU" -> "RTX 4050". */
export const gpuShort = (n) => (n || "GPU").replace(/NVIDIA|GeForce|Laptop GPU|Laptop|GPU/g, "").replace(/\s+/g, " ").trim() || "GPU";
/** Seconds since the telemetry file last changed (server clock) plus the time since we fetched it; null if never seen. */
export function ageOf(doc, fetchedAt, now) {
  if (!doc || doc.offline || doc.age_s == null) return null;
  return doc.age_s + (now - fetchedAt) / 1000;
}
export const isFresh = (doc, fetchedAt, now) => { const a = ageOf(doc, fetchedAt, now); return a != null && a <= STALE_S; };
/** Hardware label of one container row: GPU name, or the CPU cap. */
export function hwLabel(c, gpu) {
  if (!c) return null;
  if (c.device === "gpu") return `GPU: ${gpuShort(gpu?.name)}`;
  return c.cpu_cap ? `CPU: ${+c.cpu_cap.toFixed(2)} core${c.cpu_cap === 1 ? "" : "s"}` : "CPU";
}
/** Series for one container from the rolling history: the GPU's utilisation for a GPU container, else its CPU %. */
export function sparkSeries(history, c) {
  if (!history || !c) return [];
  return history.map((h) => (c.device === "gpu" ? h.gpu_util : h.c?.[c.service]?.[0])).map((v) => (Number.isFinite(v) ? v : null));
}
export function lastRunProof(items, runId) {
  const id = runId && items.some((p) => p.run_id === runId) ? runId : items.at(-1)?.run_id;
  return items.filter((p) => p.run_id === id);
}

export function spark(vals, { w = 120, h = 26, max = null, cls = "" } = {}) {
  const pts = vals.map((v, i) => [i, v]).filter((p) => p[1] != null);
  const s = svg("svg", { class: "spark " + cls, viewBox: `0 0 ${w} ${h}`, width: w, height: h, "aria-hidden": "true", preserveAspectRatio: "none" });
  s.append(svg("line", { x1: 0, x2: w, y1: h - 0.5, y2: h - 0.5, class: "sbase" }));
  if (pts.length < 2) return s;
  const hi = Math.max(max ?? 0, ...pts.map((p) => p[1]), 1e-9), n = Math.max(vals.length - 1, 1);
  const P = pts.map(([i, v]) => `${((i / n) * w).toFixed(1)},${(h - 2 - (v / hi) * (h - 4)).toFixed(1)}`);
  s.append(svg("polyline", { points: `0,${h - 1} ${P.join(" ")} ${w},${h - 1}`, class: "sfill" }), svg("polyline", { points: P.join(" "), class: "sline", fill: "none" }));
  return s;
}

// ------------------------------------------------------------------ data
async function getJson(url) {
  const r = await fetch(url, { cache: "no-store" });
  if (!r.ok) throw new Error(String(r.status));
  return r.json();
}
export const telemetryNow = () => (isFresh(hood.tele, hood.fetchedAt, performance.now()) ? hood.tele : null);
export const container = (cid) => telemetryNow()?.containers.find((c) => c.cid === cid) ?? null;

async function pollTelemetry() {
  try { hood.tele = await getJson("/api/telemetry"); hood.fetchedAt = performance.now(); hood.ok = true; }
  catch { hood.ok = false; }
  paint();
}
async function pollSlow() {
  try { hood.proof = await getJson("/api/proof"); } catch { /* none yet */ }
  if (tabOpen()) { try { hood.tail = (await getJson("/api/events_tail?n=60")).lines; } catch { /* none yet */ } }
  paint(true);
}
const tabOpen = () => !$("t-hood").hidden;

/** onPaint: app.js callback to refresh the device tiles (they live in app.js). */
export function start(ctx, onPaint) {
  hood.ctx = ctx; hood.onPaint = onPaint;
  pollTelemetry(); pollSlow();
  setInterval(pollTelemetry, 1000);
  setInterval(pollSlow, 2000);
  setInterval(() => paint(), 1000);                 // staleness moves with the clock even if the fetch hangs
}

// ------------------------------------------------------------------ painting
export function paint(full = false) {
  try {
    hood.onPaint?.();
    if (tabOpen() || full) renderTab();
  } catch (e) { console.error("hood paint", e); }        // never break the dashboard for a side panel
}

function note(text, k = "") { return el("p", { class: "hnote", "data-k": k }, text); }

function setIf(box, key, build) {          // rebuild a block only when its content changed (keeps text selection and scroll)
  if (box.dataset.sig === key) return false;
  box.dataset.sig = key; box.replaceChildren(...build()); return true;
}

function renderTab() {
  const c = hood.ctx(), tele = telemetryNow(), live = c.live && !c.replay;
  const age = ageOf(hood.tele, hood.fetchedAt, performance.now());
  const st = $("hood-status");
  const st_text = c.replay ? "Replay: no hardware behind these numbers. The live panels below are off."
    : !live ? "Recorded run: the hardware panels need a running stack."
    : tele ? `Telemetry live: ${tele.containers.length} containers, sampled ${age.toFixed(1)} s ago. Docker ${tele.status?.docker}, GPU ${tele.status?.gpu}.`
    : "telemetry offline";
  st.textContent = st_text; st.dataset.k = tele && live ? "ok" : "off";
  $("t-hood").dataset.live = live && tele ? "1" : "0";
  containers(live && tele ? tele : null);
  gpuPanel(live && tele ? tele : null);
  logs(live && tele ? tele : null);
  events();
  proofPanel();
}

function containers(tele) {
  const box = $("hood-containers");
  if (!tele) { setIf(box, "none", () => [note("No container data.")]); return; }
  const g = tele.gpu, rows = tele.containers;
  const head = ["Container", "ID", "Image", "Up", "State", "CPU cap", "Device", "CPU now", "Memory", "Network in / out"];
  const tr = (c) => el("tr", { "data-s": c.state },
    el("td", {}, c.name), el("td", { class: "mono" }, c.id), el("td", { class: "mono" }, c.image),
    el("td", {}, uptime(c.uptime_s)), el("td", { class: "stt" }, c.state),
    el("td", {}, c.cpu_cap ? `${c.cpu_cap} core${c.cpu_cap === 1 ? "" : "s"}` : "none"),
    el("td", {}, el("span", { class: "hw", "data-d": c.device }, hwLabel(c, g))),
    el("td", { class: "n" }, c.cpu_pct == null ? "–" : `${c.cpu_pct.toFixed(0)}%` + (c.cpu_pct_of_cap != null ? ` (${c.cpu_pct_of_cap.toFixed(0)}% of cap)` : "")),
    el("td", { class: "n" }, c.mem_used == null ? "–" : mb(c.mem_used) + (c.mem_cap ? ` / ${mb(c.mem_cap)}` : "")),
    el("td", { class: "n" }, c.net_rx == null ? "–" : `${mb(c.net_rx)} / ${mb(c.net_tx)}`));
  const t = el("table", {}, el("thead", {}, el("tr", {}, ...head.map((h) => el("th", {}, h)))), el("tbody", {}, ...rows.map(tr)));
  box.dataset.sig = "t"; box.replaceChildren(t);
}

function gpuPanel(tele) {
  const box = $("hood-gpu"), g = tele?.gpu;
  if (!tele) { setIf(box, "none", () => [note("No GPU data.")]); return; }
  if (!g) { setIf(box, "nogpu:" + tele.status?.gpu, () => [note(`No GPU reported (${tele.status?.gpu}). The device tiles then show CPU only.`)]); return; }
  const users = tele.containers.filter((c) => c.device === "gpu").map((c) => c.service);
  const bar = (p) => el("div", { class: "gbar" }, el("i", { style: `width:${Math.max(0, Math.min(100, p)).toFixed(0)}%` }));
  const mem = g.mem_total_mb ? (100 * g.mem_used_mb) / g.mem_total_mb : 0;
  const hist = tele.history || [];
  box.dataset.sig = "g";
  box.replaceChildren(
    el("div", { class: "gname" }, el("strong", {}, g.name), el("span", { class: "note" }, users.length ? ` · used by ${users.join(", ")}` : " · no container asked for it")),
    el("div", { class: "ggrid" },
      el("div", {}, el("div", { class: "k" }, "Utilisation"), el("div", { class: "v" }, g.util == null ? "–" : `${g.util.toFixed(0)}%`), bar(g.util ?? 0), spark(hist.map((h) => h.gpu_util), { w: 220, h: 34, max: 100 })),
      el("div", {}, el("div", { class: "k" }, "Memory"), el("div", { class: "v" }, `${fmt(g.mem_used_mb / 1024, 2)} / ${fmt(g.mem_total_mb / 1024, 1)} GB`), bar(mem), spark(hist.map((h) => h.gpu_mem_mb), { w: 220, h: 34, max: g.mem_total_mb })),
      el("div", {}, el("div", { class: "k" }, "Temperature"), el("div", { class: "v" }, g.temp_c == null ? "–" : `${g.temp_c.toFixed(0)} °C`)),
      el("div", {}, el("div", { class: "k" }, "Power"), el("div", { class: "v" }, g.power_w == null ? "–" : `${g.power_w.toFixed(0)} W`), spark(hist.map((h) => h.gpu_power_w), { w: 220, h: 34 }))));
}

function logs(tele) {
  const box = $("hood-logs");
  if (!tele) { setIf(box, "none", () => [note("No container logs.")]); return; }
  const want = tele.containers.map((c) => c.service).join(",");
  if (box.dataset.want !== want) {
    box.dataset.want = want;
    box.replaceChildren(...tele.containers.map((c) => el("div", { class: "logbox", "data-svc": c.service },
      el("div", { class: "lh" }, el("strong", {}, c.service), el("span", { class: "note" }, ` ${c.name}`)), el("pre", { tabindex: "0" }))));
  }
  for (const c of tele.containers) {
    const pre = box.querySelector(`[data-svc="${CSS.escape(c.service)}"] pre`);
    if (!pre) continue;
    const text = (c.logs || []).join("\n") || "(no output yet)";
    if (pre.textContent === text) continue;
    const atEnd = pre.scrollTop + pre.clientHeight >= pre.scrollHeight - 6;
    pre.textContent = text;
    if (atEnd) pre.scrollTop = pre.scrollHeight;
  }
}

function events() {
  const pre = $("hood-events");
  const text = hood.tail.map((l) => (l.length > 700 ? l.slice(0, 700) + " …" : l)).join("\n") || "(no events yet)";
  if (pre.textContent === text) return;
  const atEnd = pre.scrollTop + pre.clientHeight >= pre.scrollHeight - 6;
  pre.textContent = text;
  if (atEnd) pre.scrollTop = pre.scrollHeight;
}

function proofPanel() {
  const box = $("hood-proof"), items = lastRunProof(hood.proof, hood.ctx().runId);
  if (!items.length) { setIf(box, "none", () => [note("No proof file for this run (the server writes proof.ndjson at round 0 and at every evaluation round).")]); return; }
  const last = items.at(-1), base = items.find((p) => p.base_samples)?.base_samples;
  const key = items.map((p) => p.round + p.fingerprint).join();
  if (box.dataset.sig === key) return;
  box.dataset.sig = key;
  const tbl = el("table", {}, el("thead", {}, el("tr", {}, ...["Round", "Fingerprint of the shared LoRA weights", "Changed", "Norm"].map((h) => el("th", {}, h)))),
    el("tbody", {}, ...items.map((p, i) => el("tr", {}, el("td", {}, p.round === 0 ? "0 (untrained)" : String(p.round)), el("td", { class: "mono" }, el("code", { class: "fp" }, p.fingerprint)),
      el("td", {}, i === 0 ? "start" : p.fingerprint !== items[i - 1].fingerprint ? "yes" : "no"), el("td", { class: "n" }, fmt(p.theta_norm, 3))))));
  const doms = Object.keys(last.samples);
  const samples = el("div", { class: "samples" }, ...doms.map((d) => el("div", { class: "smp" },
    el("div", { class: "sh" }, d, el("small", {}, last.prompts?.[d] ? ` prompt: ${JSON.stringify(last.prompts[d])}` : "")),
    base ? el("div", { class: "line" }, el("span", { class: "tag" }, "untrained GPT-2"), el("span", { class: "txt" }, base[d])) : null,
    el("div", { class: "line now" }, el("span", { class: "tag" }, last.round === 0 ? "round 0" : `shared model, round ${last.round}`), el("span", { class: "txt" }, last.samples[d])))));
  const tokNote = last.tokenizer === "none" ? el("p", { class: "hint" }, "No GPT-2 tokenizer file on the server, so samples are shown as token ids. The fingerprints are unaffected.") : null;
  box.replaceChildren(...[tbl, samples, tokNote].filter(Boolean));
}
