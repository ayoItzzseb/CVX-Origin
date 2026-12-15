import { createServer } from "node:http";
import { readFile, mkdtemp, rm } from "node:fs/promises";
import os from "node:os";
import path from "node:path";
import { spawn } from "node:child_process";
import { fileURLToPath } from "node:url";

const here = path.dirname(fileURLToPath(import.meta.url));
const root = path.resolve(here, "..");
const mime = {
  ".html": "text/html; charset=utf-8",
  ".mjs": "text/javascript; charset=utf-8",
  ".js": "text/javascript; charset=utf-8",
  ".json": "application/json; charset=utf-8",
};

const server = createServer(async (request, response) => {
  try {
    const pathname = decodeURIComponent(new URL(request.url, "http://127.0.0.1").pathname);
    const filePath = path.resolve(root, "." + pathname);
    if (filePath !== root && !filePath.startsWith(root + path.sep)) {
      response.writeHead(403).end("Forbidden");
      return;
    }
    const body = await readFile(filePath);
    response.writeHead(200, {
      "content-type": mime[path.extname(filePath)] ?? "application/octet-stream",
      "cache-control": "no-store",
      "x-content-type-options": "nosniff",
    });
    response.end(body);
  } catch {
    response.writeHead(404).end("Not found");
  }
});

await new Promise((resolve) => server.listen(4179, "127.0.0.1", resolve));

const candidates = [
  process.env.CHROME_BIN,
  "google-chrome",
  "chromium",
  "chromium-browser",
].filter(Boolean);

let browser = null;
for (const candidate of candidates) {
  try {
    const probe = spawn(candidate, ["--version"], { stdio: "ignore" });
    await new Promise((resolve, reject) => {
      probe.once("error", reject);
      probe.once("exit", (code) => code === 0 ? resolve() : reject(new Error("not available")));
    });
    browser = candidate;
    break;
  } catch {}
}

if (!browser) {
  server.close();
  throw new Error("No supported Chromium/Chrome executable found. Set CHROME_BIN.");
}

const profile = await mkdtemp(path.join(os.tmpdir(), "cvx-chromium-"));
const browserProcess = spawn(browser, [
  "--headless=new",
  "--no-sandbox",
  "--disable-gpu",
  "--disable-dev-shm-usage",
  "--disable-background-networking",
  "--no-first-run",
  "--no-default-browser-check",
  "--remote-debugging-port=0",
  `--user-data-dir=${profile}`,
  "about:blank",
], { stdio: "ignore" });

let socket;
try {
  const activePortFile = path.join(profile, "DevToolsActivePort");
  let port;
  const startupDeadline = Date.now() + 15_000;
  while (Date.now() < startupDeadline) {
    try {
      const content = await readFile(activePortFile, "utf8");
      port = Number(content.split(/\r?\n/)[0]);
      if (Number.isInteger(port) && port > 0) break;
    } catch {}
    if (browserProcess.exitCode !== null) throw new Error("Chromium exited during startup.");
    await new Promise((resolve) => setTimeout(resolve, 100));
  }
  if (!port) throw new Error("Chromium remote debugging endpoint did not start.");

  const targetsResponse = await fetch(`http://127.0.0.1:${port}/json/list`);
  if (!targetsResponse.ok) throw new Error("Could not inspect Chromium targets.");
  const targets = await targetsResponse.json();
  const target = targets.find((item) => item.type === "page");
  if (!target?.webSocketDebuggerUrl) throw new Error("Chromium page target was not available.");

  socket = new WebSocket(target.webSocketDebuggerUrl);
  await new Promise((resolve, reject) => {
    socket.addEventListener("open", resolve, { once: true });
    socket.addEventListener("error", reject, { once: true });
  });

  let nextId = 0;
  const pending = new Map();
  socket.addEventListener("message", (event) => {
    let message;
    try { message = JSON.parse(event.data); } catch { return; }
    if (!message.id) return;
    const waiter = pending.get(message.id);
    if (!waiter) return;
    pending.delete(message.id);
    if (message.error) waiter.reject(new Error(message.error.message));
    else waiter.resolve(message.result);
  });

  const command = (method, params = {}) => new Promise((resolve, reject) => {
    const id = ++nextId;
    pending.set(id, { resolve, reject });
    socket.send(JSON.stringify({ id, method, params }));
  });

  await command("Page.enable");
  await command("Runtime.enable");
  await command("Page.navigate", {
    url: "http://127.0.0.1:4179/browser-research/browser-test.html",
  });

  const deadline = Date.now() + 120_000;
  let status = "";
  while (Date.now() < deadline) {
    const evaluation = await command("Runtime.evaluate", {
      expression: "document.querySelector('#status')?.dataset.status || ''",
      returnByValue: true,
    });
    status = evaluation.result?.value ?? "";
    if (status === "passed") break;
    if (status === "failed") throw new Error("Browser Worker reported a known-answer test failure.");
    await new Promise((resolve) => setTimeout(resolve, 250));
  }

  if (status !== "passed") {
    throw new Error("Timed out waiting for the Chromium Worker known-answer test.");
  }
  process.stdout.write("PASS: real Chromium module Worker matched the shared ADR-013 Argon2id vector.\n");
} finally {
  if (socket && socket.readyState === WebSocket.OPEN) socket.close();
  browserProcess.kill("SIGTERM");
  await new Promise((resolve) => {
    if (browserProcess.exitCode !== null) resolve();
    else {
      browserProcess.once("exit", resolve);
      setTimeout(() => {
        if (browserProcess.exitCode === null) browserProcess.kill("SIGKILL");
        resolve();
      }, 3_000);
    }
  });
  server.close();
  await rm(profile, { recursive: true, force: true });
}
