// DOM helpers and hand-written SVG charts. All text goes in through textContent.
const NS = "http://www.w3.org/2000/svg";

export function el(tag, attrs = {}, ...kids) {
  const e = document.createElement(tag);
  for (const [k, v] of Object.entries(attrs)) if (v != null) k === "class" ? (e.className = v) : e.setAttribute(k, v);
  e.append(...kids.filter((x) => x != null));
  return e;
}
export function svg(tag, attrs = {}, ...kids) {
  const e = document.createElementNS(NS, tag);
  for (const [k, v] of Object.entries(attrs)) e.setAttribute(k, v);
  e.append(...kids);
  return e;
}

const tipEl = () => document.getElementById("tip");
export function showTip(x, y, text) {
  const t = tipEl();
  t.textContent = text; t.hidden = false;
  const r = t.getBoundingClientRect();
  t.style.left = Math.max(4, Math.min(x + 14, innerWidth - r.width - 6)) + "px";
  t.style.top = (y + 18 + r.height > innerHeight ? y - r.height - 10 : y + 18) + "px";
}
export const hideTip = () => { tipEl().hidden = true; };
/** One delegated tooltip per container: any descendant with data-tip. Survives re-rendering. */
export function tipsFor(root) {
  root.addEventListener("pointermove", (e) => {
    const t = e.target.closest("[data-tip]");
    t ? showTip(e.clientX, e.clientY, t.dataset.tip) : hideTip();
  });
  root.addEventListener("pointerleave", hideTip);
}

export const fmt = (v, d = 2) => (v == null || !Number.isFinite(v) ? "–" : v.toFixed(d).replace("-", "−"));
export const signed = (v, d = 2) => (v == null || !Number.isFinite(v) ? "–" : (v > 0 ? "+" : "") + fmt(v, d));

function niceTicks(lo, hi, n = 5) {
  const raw = (hi - lo) / n, p = 10 ** Math.floor(Math.log10(raw));
  const step = [1, 2, 2.5, 5, 10].map((m) => m * p).find((s) => s >= raw);
  const out = [];
  for (let v = Math.ceil(lo / step - 1e-9) * step; v <= hi + 1e-9; v += step) out.push(+v.toFixed(6));
  return out;
}
const width = (box) => Math.max(280, Math.round(box.clientWidth || 600));

/** series: [{name, color, pts: [[round, value]]}] */
export function lineChart(box, series, T, label, yLabel = "") {
  const W = width(box), H = Math.round(Math.min(330, Math.max(230, W * 0.5)));
  const narrow = W < 480, m = { l: 44, r: narrow ? 18 : 128, t: yLabel ? 26 : 12, b: 38 };
  const all = series.flatMap((s) => s.pts.map((p) => p[1])).filter(Number.isFinite);
  if (!all.length) { box.replaceChildren(el("p", { class: "empty" }, "No evaluation yet.")); return; }
  let lo = Math.min(...all), hi = Math.max(...all);
  const pad = Math.max((hi - lo) * 0.08, 0.05); lo -= pad; hi += pad;
  const X = (r) => m.l + (r / T) * (W - m.l - m.r), Y = (v) => m.t + ((hi - v) / (hi - lo)) * (H - m.t - m.b);
  const g = svg("svg", { viewBox: `0 0 ${W} ${H}`, role: "img", "aria-label": label });
  const txt = (x, y, s, a = {}) => { const t = svg("text", { x, y, ...a }); t.textContent = s; return t; };
  for (const v of niceTicks(lo, hi)) g.append(svg("line", { x1: m.l, x2: W - m.r, y1: Y(v), y2: Y(v), class: "gridl" }),
    txt(m.l - 8, Y(v) + 4, fmt(v, hi - lo < 1 ? 2 : 1), { "text-anchor": "end" }));
  g.append(svg("line", { x1: m.l, x2: W - m.r, y1: H - m.b, y2: H - m.b, class: "axis" }));
  for (const r of niceTicks(0, T, narrow ? 4 : 8).filter(Number.isInteger)) g.append(txt(X(r), H - m.b + 18, r, { "text-anchor": "middle" }));
  g.append(txt((m.l + W - m.r) / 2, H - 3, "Round", { "text-anchor": "middle" }));
  if (yLabel) g.append(txt(m.l - 40, 11, yLabel));
  const ends = [];
  for (const s of series) {
    const pts = s.pts.filter((p) => Number.isFinite(p[1]));
    if (!pts.length) continue;
    g.append(svg("polyline", { points: pts.map((p) => `${X(p[0])},${Y(p[1])}`).join(" "), fill: "none", stroke: s.color, "stroke-width": 2, "stroke-linejoin": "round", "stroke-linecap": "round" }));
    for (const p of pts) g.append(svg("circle", { cx: X(p[0]), cy: Y(p[1]), r: 4, fill: s.color, stroke: "var(--card)", "stroke-width": 2 }));
    ends.push({ s, x: X(pts.at(-1)[0]), y: Y(pts.at(-1)[1]), v: pts.at(-1)[1] });
  }
  // end labels with leader lines; moved apart when the lines converge
  if (!narrow) {
    ends.sort((a, b) => a.y - b.y);
    ends.forEach((e) => (e.ly = e.y));
    if (ends.length === 2 && ends[1].ly - ends[0].ly < 18) {
      const mid = (ends[0].ly + ends[1].ly) / 2; ends[0].ly = mid - 9; ends[1].ly = mid + 9;
    }
    for (const e of ends) {
      const lx = W - m.r + 12;
      g.append(svg("line", { x1: e.x + 6, y1: e.y, x2: lx - 3, y2: e.ly, stroke: e.s.color, "stroke-width": 1, opacity: 0.5 }),
        txt(lx, e.ly + 4, `${e.s.name.replace(" (naive)", "")} ${fmt(e.v)}`, { class: "strong" }));
    }
  }
  const cross = svg("line", { y1: m.t, y2: H - m.b, class: "axis", visibility: "hidden" });
  const hit = svg("rect", { x: m.l, y: 0, width: W - m.l - m.r, height: H, fill: "transparent" });
  const xs = [...new Set(series.flatMap((s) => s.pts.map((p) => p[0])))];
  hit.addEventListener("pointermove", (e) => {
    const b = g.getBoundingClientRect(), px = ((e.clientX - b.left) / b.width) * W;
    const r = xs.reduce((a, x) => (Math.abs(X(x) - px) < Math.abs(X(a) - px) ? x : a));
    cross.setAttribute("x1", X(r)); cross.setAttribute("x2", X(r)); cross.setAttribute("visibility", "visible");
    showTip(e.clientX, e.clientY, [r === 0 ? "Untrained model" : `Round ${r}`, ...series.map((s) => {
      const p = s.pts.find((q) => q[0] === r); return `${s.name}: ${fmt(p?.[1], 3)}`; })].join("\n"));
  });
  hit.addEventListener("pointerleave", () => { cross.setAttribute("visibility", "hidden"); hideTip(); });
  g.append(cross, hit);
  box.replaceChildren(g);
}

export function bytes(v) {
  if (v == null || !Number.isFinite(v)) return "–";
  return v >= 1e6 ? `${(v / 1e6).toFixed(2)} MB` : v >= 1e3 ? `${(v / 1e3).toFixed(0)} kB` : `${v} B`;
}

const gainTip = (r, v) => `${r.label}, ${v.name}\nLoss ${v.v >= 0 ? "down" : "up"} ${fmt(Math.abs(v.v), 3)} since the untrained model`;
/** rows: [{label, sub, values: [{name, color, v}]}]; horizontal bars around zero. refs: [{v, text, anchor}] marker lines. */
export function gainChart(box, rows, label, { zero = "untrained", refs = [], value = signed, tip = gainTip, empty = "No evaluation yet." } = {}) {
  const W = width(box), left = W < 480 ? 64 : 112, barH = 14, gap = 2, rowH = Math.max(W < 480 ? 0 : 42, rows[0].values.length * (barH + gap) + 18);
  const H = rows.length * rowH + 30, vals = rows.flatMap((r) => r.values.map((v) => v.v)).filter(Number.isFinite);
  if (!vals.length) { box.replaceChildren(el("p", { class: "empty" }, empty)); return; }
  let lo = Math.min(0, ...vals), hi = Math.max(0, ...vals, ...refs.map((r) => r.v));
  if (hi - lo < 0.1) hi = lo + 0.1;
  const padR = 56, padL = lo < 0 ? 56 : 4, X = (v) => left + padL + ((v - lo) / (hi - lo)) * (W - left - padL - padR);
  const g = svg("svg", { viewBox: `0 0 ${W} ${H}`, role: "img", "aria-label": label });
  const txt = (x, y, s, a = {}) => { const t = svg("text", { x, y, ...a }); t.textContent = s; return t; };
  const bars = [];
  rows.forEach((r, i) => {
    const y0 = i * rowH + 6;
    g.append(txt(0, y0 + 13, r.label, { class: "strong" }));
    if (W >= 480) g.append(txt(0, y0 + 30, r.sub));
    r.values.forEach((v, j) => {
      if (!Number.isFinite(v.v)) return;
      const y = y0 + j * (barH + gap), x0 = X(0), x1 = X(v.v), w = Math.abs(x1 - x0), rr = Math.min(4, w), d = Math.sign(x1 - x0) || 1;
      const bar = svg("path", { fill: v.color, d: `M${x0},${y} H${x1 - d * rr} Q${x1},${y} ${x1},${y + rr} V${y + barH - rr} Q${x1},${y + barH} ${x1 - d * rr},${y + barH} H${x0} Z` });
      bar.dataset.tip = tip(r, v);
      bars.push([bar, txt(x1 + d * 6, y + 12, value(v.v), { class: "val", "text-anchor": d < 0 ? "end" : "start" })]);
    });
  });
  g.append(svg("line", { x1: X(0), x2: X(0), y1: 0, y2: H - 22, class: "axis" }));
  if (zero) g.append(txt(X(0), H - 6, zero, { "text-anchor": "middle" }));
  g.append(...bars.map(([b]) => b));
  for (const r of refs) g.append(svg("line", { x1: X(r.v), x2: X(r.v), y1: 0, y2: H - 22, class: "refl" }), txt(X(r.v), H - 6, r.text, { "text-anchor": r.anchor }));
  g.append(...bars.map(([, t]) => t));
  box.replaceChildren(g);
}
