// Renders the dashboard's icon.svg to build/icon.png (256 x 256) for the packaged app. Run: npm run icon
"use strict";
const { app, BrowserWindow } = require("electron");
const fs = require("node:fs");
const path = require("node:path");

app.whenReady().then(async () => {
  const svg = fs.readFileSync(path.join(__dirname, "..", "dashboard", "static", "icon.svg"), "utf8");
  const w = new BrowserWindow({ width: 256, height: 256, show: false, frame: false, transparent: true, webPreferences: { offscreen: true } });
  const html = `<html><body style="margin:0;background:transparent">${svg.replace("<svg ", '<svg width="256" height="256" ')}</body></html>`;
  await w.loadURL("data:text/html;charset=utf-8," + encodeURIComponent(html));
  await new Promise((r) => setTimeout(r, 300));
  const img = await w.webContents.capturePage({ x: 0, y: 0, width: 256, height: 256 });
  fs.mkdirSync(path.join(__dirname, "build"), { recursive: true });
  fs.writeFileSync(path.join(__dirname, "build", "icon.png"), img.resize({ width: 256, height: 256 }).toPNG());
  console.log("wrote build/icon.png");
  app.quit();
});
