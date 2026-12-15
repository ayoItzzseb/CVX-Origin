import { createServer } from "node:http";
import { readFile } from "node:fs/promises";
import { spawn } from "node:child_process";
import path from "node:path";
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

const url = "http://127.0.0.1:4179/browser-research/browser-test.html";
const args = [
  "--headless=new",
  "--no-sandbox",
  "--disable-gpu",
  "--disable-dev-shm-usage",
  "--disable-background-networking",
  "--no-first-run",
  "--no-default-browser-check",
  "--dump-dom",
  "--timeout=120000",
  "--virtual-time-budget=120000",
  url,
];

try {
  const result = await new Promise((resolve, reject) => {
    const child = spawn(browser, args, { stdio: ["ignore", "pipe", "pipe"] });
    let stdout = "";
    let stderr = "";
    child.stdout.setEncoding("utf8");
    child.stderr.setEncoding("utf8");
    child.stdout.on("data", (chunk) => { stdout += chunk; });
    child.stderr.on("data", (chunk) => { stderr += chunk; });
    child.once("error", reject);
    child.once("exit", (code) => resolve({ code, stdout, stderr }));
    const timeout = setTimeout(() => child.kill("SIGKILL"), 130_000);
    child.once("exit", () => clearTimeout(timeout));
  });

  if (result.code !== 0 || !result.stdout.includes('data-status="passed"') ||
      !result.stdout.includes("CVX_BROWSER_TEST_PASS")) {
    process.stderr.write(result.stderr);
    process.stderr.write(result.stdout);
    throw new Error("Chromium browser Worker known-answer test failed.");
  }

  process.stdout.write("PASS: real Chromium module Worker matched the shared ADR-013 Argon2id vector.\n");
} finally {
  server.close();
}
