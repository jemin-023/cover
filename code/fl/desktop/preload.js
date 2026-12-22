// The only bridge between the dashboard page and the console. The page gets these functions and nothing else.
"use strict";
const { contextBridge, ipcRenderer } = require("electron");

contextBridge.exposeInMainWorld("cover", {
  start: (o) => ipcRenderer.send("start", { seed: String(o?.seed ?? ""), autoCue: !!o?.autoCue }),
  cue: (k) => ipcRenderer.send("cue", String(k)),
  run: (cmd) => ipcRenderer.send("run", String(cmd)),
  snapshot: () => ipcRenderer.invoke("snapshot"),
  onState: (cb) => ipcRenderer.on("state", (_e, d) => cb(d)),
  onLog: (cb) => ipcRenderer.on("log", (_e, lines) => cb(lines)),
});
