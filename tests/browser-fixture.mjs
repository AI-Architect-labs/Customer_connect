import { spawn } from "node:child_process";
import { randomBytes } from "node:crypto";
import { mkdtemp, rm } from "node:fs/promises";
import http from "node:http";
import { tmpdir } from "node:os";
import path from "node:path";
import { setTimeout as delay } from "node:timers/promises";
import { fileURLToPath } from "node:url";

const root = fileURLToPath(new URL("../", import.meta.url));
const frontend = path.join(root, "apps", "frontend");
const host = "127.0.0.1";

async function listen(server) {
  await new Promise((resolve, reject) => server.once("error", reject).listen(0, host, resolve));
  return server.address().port;
}

async function freePort() {
  const probe = http.createServer();
  const port = await listen(probe);
  await new Promise(resolve => probe.close(resolve));
  return port;
}

async function start(t, bin, args, cwd, env, probe) {
  const child = spawn(bin, args, { cwd, env, windowsHide: true, stdio: ["ignore", "ignore", "pipe"] });
  let diagnostics = "";
  child.stderr.setEncoding("utf8").on("data", chunk => { diagnostics = (diagnostics + chunk).slice(-2000); });
  let error;
  child.once("error", err => { error = err; });
  t.after(async () => {
    if (child.exitCode !== null || !child.pid || child.signalCode) return;
    const done = new Promise(resolve => child.once("close", resolve));
    child.kill();
    await done;
  });
  for (let attempt = 0; attempt < 120; attempt++) {
    if (error) throw error;
    if (child.exitCode !== null) throw new Error(path.basename(bin) + " exited " + child.exitCode + " before " + probe + "\n" + diagnostics);
    const response = await fetch(probe, { signal: AbortSignal.timeout(2500) }).catch(() => null);
    if (response?.ok) return;
    await delay(250);
  }
  throw new Error("Service did not become ready at " + probe + "\n" + diagnostics);
}

export async function startFixture(t) {
  const scratch = await mkdtemp(path.join(tmpdir(), "customer-connect-e2e-"));
  const apiPort = await freePort();
  const webPort = await freePort();
  // Mirror the production same-origin routing with ephemeral HTTP loopback ports.
  const gateway = http.createServer((req, res) => {
    const apiRoute = /^\/(api|media)\//.test(req.url);
    const upstream = http.request({
      hostname: host, port: apiRoute ? apiPort : webPort, method: req.method,
      path: req.url, headers: req.headers
    }, incoming => {
      res.writeHead(incoming.statusCode, incoming.headers);
      incoming.pipe(res);
    });
    upstream.on("error", () => {
      // Browsers cancel prefetches mid-response, so headers may already be sent.
      if (res.headersSent) return res.destroy();
      res.writeHead(502);
      res.end();
    });
    req.pipe(upstream);
  });
  const gatewayPort = await listen(gateway);
  const origin = "http://" + host + ":" + gatewayPort;
  // The IP address plays the hosting provider's own address. Browsers send every *.localhost name to loopback.
  const domain = "shops.localhost:" + gatewayPort;
  t.after(async () => {
    gateway.closeAllConnections();
    await new Promise(resolve => gateway.close(resolve));
  });
  const apiOrigin = "http://" + host + ":" + apiPort;
  const env = {
    ...process.env, ENVIRONMENT: "test", PYTHONPATH: root, DATABASE_URL: "sqlite:///./test.db",
    MEDIA_ROOT: path.join(scratch, "uploads"), PUBLIC_API_ORIGIN: origin, CORS_ORIGINS: origin + ",http://" + domain, SHOP_DOMAIN: domain,
    JWT_SECRET: randomBytes(48).toString("hex"), API_INTERNAL_ORIGIN: apiOrigin,
    NEXT_TELEMETRY_DISABLED: "1"
  };
  const python = process.env.CC_PYTHON || path.join(root, ".venv",
    process.platform === "win32" ? "Scripts/python.exe" : "bin/python");
  await start(t, python, ["-m", "uvicorn", "apps.backend.app.main:app", "--host", host, "--port", String(apiPort), "--no-access-log"],
    scratch, env, apiOrigin + "/api/v1/health");
  await start(t, process.env.CC_NODE || process.execPath,
    [path.join(frontend, "node_modules/next/dist/bin/next"), "start", "-H", host, "-p", String(webPort)],
    frontend, env, origin + "/vendor/login");
  t.after(async () => {
    if (path.dirname(scratch) === path.resolve(tmpdir()) && path.basename(scratch).startsWith("customer-connect-e2e-")) {
      await rm(scratch, { recursive: true, force: true, maxRetries: 3, retryDelay: 300 });
    }
  });
  return { origin, domain };
}
