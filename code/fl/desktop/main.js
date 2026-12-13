// COVER desktop console.
// One window shows the dashboard (live on 8501 from the Compose stack, or recorded runs on 8502 from a
// local server.py). The main process runs code/fl/docker/demo_driver.py, reads its output for the cues and
// forwards the operator's Kill / Restart presses to it. It never builds images and never removes volumes.
"use strict";
const { app, BrowserWindow, ipcMain, dialog, session } = require("electron");
const { spawn, execFile } = require("node:child_process");
const http = require("node:http");
const fs = require("node:fs");
const path = require("node:path");

const LIVE = "http://127.0.0.1:8501/";
const REC = "http://127.0.0.1:8502/";
const PY = process.env.COVER_PY || (process.platform === "win32" ? "py" : "python3");
const COMPOSE = ["compose", "-p", "coverdemo", "-f", "code/fl/docker/docker-compose.yml", "-f", "code/fl/docker/docker-compose.stage.yml"];
const SEEDS = new Set(["416", "100"]);
const START_OFFSET_S = "74";        // measured launch -> run_start at s416 (WORKLOG 14 Dec)
const MAX_LOG = 4000;

/** The repo checkout this console drives: COVER_REPO, else the first folder above the app that holds the driver. */
function findRepo() {
  const starts = [process.env.COVER_REPO, process.env.PORTABLE_EXECUTABLE_DIR, path.dirname(process.execPath), __dirname, process.cwd()];
  for (const s of starts.filter(Boolean)) {
    let d = path.resolve(s);
    for (let i = 0; i < 10; i++) {
      if (fs.existsSync(path.join(d, "code", "fl", "docker", "demo_driver.py"))) return d;
      const up = path.dirname(d);
      if (up === d) break;
      d = up;
    }
  }
  return null;
}

let win = null, repo = null, driver = null, rec = null;
const state = { driver: "idle", cue: null, stack: "unknown", view: "live" };
const log = [];

function emit() { if (win && !win.isDestroyed()) win.webContents.send("state", { ...state }); testHook("state"); }

// ------------------------------------------------------------------ test mode (COVER_TEST=<seed>, never on stage)
// Presses the page's own Start, Kill and Restart buttons, saves window shots to COVER_TEST_DIR, quits when done.
let tested = { started: false, cue: null, ended: false };
async function shot(name, delay = 2500) {
  const dir = process.env.COVER_TEST_DIR;
  if (!dir || !win || win.isDestroyed()) return;
  await new Promise((r) => setTimeout(r, delay));
  try {
    fs.writeFileSync(path.join(dir, name + ".png"), (await win.webContents.capturePage()).toPNG());
    console.log(`shot ${name}`);
  } catch (e) { console.log(`shot ${name} failed: ${e.message}`); }   // e.g. the page was reloading
}
// test exits skip will-quit, so stop the children here first
async function testExit() { if (rec) await killTree(rec); if (driver) await killTree(driver); app.exit(0); }
// COVER_TEST_CLICKS=c-rec,c-live,c-stop (with COVER_TEST_DIR): press these console buttons in turn after the first
// dashboard load, a shot after each (click-<id>.png), then wait for the stack to stop (if c-stop was pressed) and quit.
let clicking = false;
async function clickTour() {
  const ids = process.env.COVER_TEST_CLICKS.split(",").filter(Boolean), wait = Number(process.env.COVER_TEST_WAIT || 5000);
  for (const id of ids) {
    const ok = await win.webContents.executeJavaScript(
      `(() => { const b = document.getElementById(${JSON.stringify(id)}); if (!b || b.disabled) return false; b.click(); return true; })()`).catch(() => false);
    console.log(`test: click ${id} ${ok ? "ok" : "NOT CLICKABLE"}`);
    await new Promise((r) => setTimeout(r, wait));
    await shot(`click-${id}`, 0);
  }
  if (ids.includes("c-stop")) for (let i = 0; i < 120 && state.driver === "stopping"; i++) await new Promise((r) => setTimeout(r, 1000));
  console.log(`test: final state ${JSON.stringify(state)}`);
  await shot("click-end", 1500);
  testExit();
}
function testHook(ev, line = "") {
  if (ev === "loaded" && process.env.COVER_TEST_CLICKS && !clicking) { clicking = true; clickTour(); return; }
  const seed = process.env.COVER_TEST;
  if (!seed || !win || win.isDestroyed()) return;
  // click a console button, retrying while the page (re)loads; gives up after 20 s
  const click = async (id) => {
    for (let i = 0; i < 40; i++) {
      const ok = await win.webContents.executeJavaScript(
        `(() => { const b = document.getElementById(${JSON.stringify(id)}); if (!b || b.disabled) return false; b.click(); return true; })()`
      ).catch(() => false);
      if (ok) return;
      await new Promise((r) => setTimeout(r, 500));
    }
    console.log(`test: could not click ${id}`);
  };
  if (ev === "loaded" && !tested.started) {
    tested.started = true;
    win.webContents.executeJavaScript(`document.getElementById("c-seed").value = ${JSON.stringify(seed)}; document.getElementById("c-auto").checked = false;`)
      .then(() => shot("before", 500)).then(() => click("c-start"));
  }
  if (ev === "state" && state.cue && state.cue !== tested.cue) {
    tested.cue = state.cue;
    const id = state.cue === "k" ? "c-kill" : "c-restart";
    shot(`cue-${state.cue}`, 1500).then(() => click(id));
  }
  if (ev === "line" && line.includes("REJOINED")) shot("rejoined", 4000);
  if (ev === "state" && !tested.ended && ["done", "dead", "failed"].includes(state.driver)) {
    tested.ended = true;
    shot("end", 4000).then(() => setTimeout(() => testExit(), 500));
  }
}
function say(...lines) {
  const stamp = new Date().toTimeString().slice(0, 8);
  const out = lines.map((l) => `${stamp}  ${l}`);
  log.push(...out);
  if (process.env.COVER_ECHO) for (const l of out) console.log(l);
  if (process.env.COVER_TEST_DIR) fs.appendFileSync(path.join(process.env.COVER_TEST_DIR, "console.log"), out.join("\n") + "\n");
  if (log.length > MAX_LOG) log.splice(0, log.length - MAX_LOG);
  if (win && !win.isDestroyed()) win.webContents.send("log", out);
}

/** true when a dashboard server answers on this base URL. */
function probe(base) {
  return new Promise((resolve) => {
    const req = http.get(base + "api/replays", { timeout: 1500 }, (res) => { res.resume(); resolve(res.statusCode === 200); });
    req.on("timeout", () => { req.destroy(); resolve(false); });
    req.on("error", () => resolve(false));
  });
}
async function waitFor(base, seconds) {
  for (let i = 0; i < seconds * 2; i++) {
    if (await probe(base)) return true;
    await new Promise((r) => setTimeout(r, 500));
  }
  return false;
}

/** The fallback: recorded runs from code/fl/dashboard/recordings on 8502 (plan §7.2, rung 2). */
async function ensureRecorded() {
  if (await probe(REC)) return true;
  if (!rec) {
    const dir = path.join(repo, "code", "fl", "dashboard");
    rec = spawn(PY, [path.join(dir, "server.py"), "--port", "8502", "--events", path.join(dir, "recordings", "events.jsonl"),
      "--replays", path.join(dir, "recordings")], { cwd: repo, windowsHide: true, env: { ...process.env, PYTHONIOENCODING: "utf-8" } });
    rec.on("exit", () => { rec = null; });
    rec.on("error", (e) => { say(`Could not start the recorded-runs server: ${e.message}`); rec = null; });   // e.g. py not on PATH
    rec.stderr.on("data", (b) => { const t = b.toString().trim(); if (t && !/HTTP\/1\.\d" 200/.test(t)) say(`[8502] ${t.split("\n").at(-1)}`); });
  }
  return waitFor(REC, 10);
}

async function show(view, why) {
  if (view === "live" && !(await probe(LIVE))) {
    say(why ?? "The live dashboard does not answer on 8501 (the stack is down). Showing the recorded runs.");
    view = "recorded";
  }
  if (view === "recorded" && !(await ensureRecorded())) {
    say("The recorded-runs server did not start on 8502. Is Python on PATH (py)?");
    return;
  }
  state.view = view;
  emit();
  win.loadURL(view === "live" ? LIVE : REC);
}

function dockerState() {
  execFile("docker", ["ps", "--filter", "name=coverdemo-", "--format", "{{.Names}}"], { windowsHide: true }, (err, out) => {
    state.stack = err ? "unreachable (is Docker running?)" : out.trim() ? `up (${out.trim().split(/\s+/).length} containers)` : "down";
    emit();
  });
}

// ------------------------------------------------------------------ the driver
function onDriverLine(line) {
  const t = line.trim();
  if (!t || /^=+$/.test(t)) return;
  say(t);
  testHook("line", t);
  if (t.startsWith("stack up")) {
    state.driver = "running"; emit(); dockerState();
    waitFor(LIVE, 60).then((ok) => (ok ? show("live") : say("The live dashboard did not come up on 8501 within 60 s.")));
  } else if (t.startsWith("KILL NOW")) state.cue = "k";
  else if (t.startsWith("killed client")) state.cue = null;
  else if (t.startsWith("RESTART NOW")) state.cue = "r";
  else if (t.startsWith("restarted client")) state.cue = null;
  else if (t === "DONE") { state.driver = "done"; state.cue = null; }
  else if (t.startsWith("DEAD:")) { state.driver = "dead"; state.cue = null; }
  else if (t.startsWith("PREFLIGHT FAILED")) state.driver = "failed";
  else return;
  emit();
}

function startDriver({ seed, autoCue }) {
  if (driver || !SEEDS.has(String(seed))) return;
  const args = ["-u", path.join("code", "fl", "docker", "demo_driver.py"), "--seed", String(seed), "--S", START_OFFSET_S, "--cues-stdin"];
  if (autoCue) args.push("--auto-cue");
  // test only: extra driver flags, e.g. "--simulate <events.jsonl> --simulate-step 1" (no Docker)
  if (process.env.COVER_DRIVER_EXTRA) args.push(...process.env.COVER_DRIVER_EXTRA.split(" ").filter(Boolean));
  say(`> ${PY} ${args.join(" ")}`);
  Object.assign(state, { driver: "starting", cue: null });
  emit();
  driver = spawn(PY, args, { cwd: repo, windowsHide: true, env: { ...process.env, PYTHONUNBUFFERED: "1", PYTHONIOENCODING: "utf-8" } });
  // one line buffer per stream, so a stderr chunk can never split a stdout line
  const reader = () => {
    let buf = "";
    const feed = (b) => { buf += b.toString("utf8"); const parts = buf.split(/\r?\n/); buf = parts.pop(); parts.forEach(onDriverLine); };
    feed.rest = () => { if (buf) onDriverLine(buf); buf = ""; };
    return feed;
  };
  const out = reader(), err = reader();
  driver.stdout.on("data", out);
  driver.stderr.on("data", err);
  driver.on("error", (e) => say(`Could not start the driver: ${e.message}`));
  driver.stdin.on("error", () => {});                // a cue written as the driver exits (EPIPE) must not crash the app
  driver.on("exit", (code) => {
    out.rest(); err.rest();
    driver = null; state.cue = null;
    if (state.driver === "starting" || state.driver === "running") state.driver = code === 0 ? "done" : code === 3 ? "failed" : "dead";
    say(`driver exited with code ${code}`);
    emit(); dockerState();
  });
}

function killTree(p) {
  return new Promise((resolve) => {
    if (!p) return resolve();
    if (process.platform === "win32") execFile("taskkill", ["/pid", String(p.pid), "/T", "/F"], { windowsHide: true }, () => resolve());
    else { p.kill("SIGINT"); resolve(); }
  });
}

async function stopStack() {
  Object.assign(state, { driver: "stopping", cue: null });
  emit();
  if (driver) { say("Stopping the driver."); await killTree(driver); }
  say(`> docker ${COMPOSE.join(" ")} down`);
  await show("recorded", "Switching to the recorded runs while the stack stops.");
  const p = spawn("docker", [...COMPOSE, "down"], { cwd: repo, windowsHide: true });
  p.on("error", (e) => { state.driver = "dead"; say(`Could not run docker: ${e.message}`); emit(); });
  p.stderr.on("data", (b) => b.toString().split(/\r?\n/).filter((x) => x.trim()).forEach((x) => say(x.trim())));
  p.on("exit", (code) => { state.driver = code === 0 ? "stopped" : "dead"; say(`docker compose down exited with code ${code}`); dockerState(); });
}

// ------------------------------------------------------------------ window
function createWindow() {
  win = new BrowserWindow({
    width: 1440, height: 900, minWidth: 1024, minHeight: 680, show: false, autoHideMenuBar: true, backgroundColor: "#eef4f1",
    title: "COVER", icon: path.join(__dirname, "build", "icon.png"),
    webPreferences: { preload: path.join(__dirname, "preload.js"), contextIsolation: true, sandbox: true, nodeIntegration: false, spellcheck: false },
  });
  win.once("ready-to-show", () => { win.maximize(); win.show(); });
  win.webContents.setWindowOpenHandler(() => ({ action: "deny" }));
  win.webContents.on("will-navigate", (e, url) => { if (!url.startsWith(LIVE) && !url.startsWith(REC)) e.preventDefault(); });
  win.webContents.on("did-fail-load", (_e, code, desc, url) => { if (code !== -3) say(`Could not load ${url}: ${desc}`); });
  win.on("close", (e) => {
    if (!driver) return;
    const r = dialog.showMessageBoxSync(win, {
      type: "warning", buttons: ["Close", "Cancel"], defaultId: 1, cancelId: 1, title: "COVER",
      message: "A run is in progress.", detail: "Closing stops following it. The Docker stack keeps running; reopen the console and the dashboard shows the run again.",
    });
    if (r === 1) e.preventDefault();
  });
  win.loadFile(path.join(__dirname, "splash.html"));
  // test hook: COVER_SHOT=<file.png> saves the window a few seconds after each dashboard load (no remote control needed)
  win.webContents.on("did-finish-load", () => { if (win.webContents.getURL().startsWith("http")) setTimeout(() => testHook("loaded"), 1500); });
  if (process.env.COVER_SHOT) win.webContents.on("did-finish-load", () => {
    if (!win.webContents.getURL().startsWith("http")) return;
    setTimeout(async () => {
      const img = await win.webContents.capturePage();
      fs.writeFileSync(process.env.COVER_SHOT, img.toPNG());
      console.log(`shot ${win.webContents.getURL()} -> ${process.env.COVER_SHOT}`);
      // COVER_SHOT_TABS=1: also one shot per tab (<file>-<tab>.png), then quit
      if (!process.env.COVER_SHOT_TABS) return;
      const ids = await win.webContents.executeJavaScript(`[...document.querySelectorAll('#tablist [role=tab]')].filter(t => !t.hidden).map(t => t.id)`);
      for (const id of ids) {
        await win.webContents.executeJavaScript(`document.getElementById(${JSON.stringify(id)}).click()`);
        await new Promise((r) => setTimeout(r, 900));
        fs.writeFileSync(process.env.COVER_SHOT.replace(/\.png$/, `-${id}.png`), (await win.webContents.capturePage()).toPNG());
      }
      testExit();
    }, Number(process.env.COVER_SHOT_DELAY || 3000));
  });
}

ipcMain.handle("snapshot", () => ({ state: { ...state }, log: log.slice() }));
ipcMain.on("start", (_e, o) => startDriver({ seed: o?.seed, autoCue: !!o?.autoCue }));
ipcMain.on("cue", (_e, k) => {
  if ((k !== "k" && k !== "r") || state.cue !== k || !driver) return;
  if (driver.stdin.writable) driver.stdin.write(k + "\n");
  say(k === "k" ? "Kill pressed." : "Restart pressed.");
});
ipcMain.on("run", (_e, cmd) => {
  if (cmd === "stop") stopStack();
  else if (cmd === "live" || cmd === "recorded") show(cmd);
  else if (cmd === "exit") win.close();
});

if (!app.requestSingleInstanceLock()) app.quit();
else {
  app.on("second-instance", () => { if (win) { if (win.isMinimized()) win.restore(); win.focus(); } });
  app.whenReady().then(async () => {
    session.defaultSession.setPermissionRequestHandler((_wc, _p, cb) => cb(false));
    repo = findRepo();
    createWindow();
    if (!repo) {
      dialog.showErrorBox("COVER", "Could not find the repository (code/fl/docker/demo_driver.py). Set COVER_REPO to the checkout folder, or run the app from inside it.");
      app.quit(); return;
    }
    say(`Repository: ${repo}`);
    dockerState();
    setInterval(dockerState, 10000);                 // the status line follows the containers (kill, restart, down)
    await show("live");
  });
  app.on("window-all-closed", () => app.quit());
  app.on("will-quit", () => { if (rec) killTree(rec); if (driver) killTree(driver); });
}
