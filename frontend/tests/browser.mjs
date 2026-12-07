/** Run checked-in synthetic fixtures or a specifically identified, read-only HA lab. */
import assert from "node:assert/strict";
import { createServer } from "node:http";
import { readFile, writeFile } from "node:fs/promises";
import { resolve } from "node:path";
import { fileURLToPath } from "node:url";
import { chromium } from "playwright";

import { launchDiagnostic } from "./browser-readiness.mjs";
import { junit } from "./junit.mjs";

const root = fileURLToPath(new URL("../../", import.meta.url));
const [mode, results, option] = process.argv.slice(2);
const canary = mode === "synthetic" && option === "--negative-control";
const negativeMarker = "DBM_EXPECTED_NEGATIVE_ASSERTION";
const expected = JSON.parse(await readFile(new URL("./fixtures.json", import.meta.url), "utf8"));
const fixtures = Object.keys(expected);
const labCase = "UX-011_FUNC-001_FUNC-002_read_only_lab";
const panel = "/custom_components/device_battery_manager/www/";
const routes = new Map([
  ...fixtures.map((file) => ["/frontend/tests/" + file, "text/html; charset=utf-8"]),
  [panel + "panel.js", "text/javascript"],
  [panel + "locales/en.json", "application/json"],
  [panel + "locales/es.json", "application/json"],
]);
const timeout = 15_000;
const records = [];

async function listen() {
  const server = createServer(async (request, response) => {
    const path = new URL(request.url, "http://127.0.0.1").pathname;
    const type = routes.get(path) ??
      (path.startsWith(panel) && /^styles\/panel-[\w-]+\.css$/.test(path.slice(panel.length)) ? "text/css" : undefined);
    if (path === "/favicon.ico") { response.writeHead(204).end(); return; }
    if (!type) { response.writeHead(404).end(); return; }
    try {
      const file = await readFile(resolve(root, "." + path));
      const body = canary && path.endsWith("/grouping.html")
        ? file.toString("utf8").replace('output.textContent = "Passed"', `check(false, "${negativeMarker}")`)
        : file;
      response.writeHead(200, {"content-type": type}).end(body);
    } catch { response.writeHead(500).end(); }
  });
  await new Promise((ok, reject) => {
    server.once("error", reject);
    server.listen(0, "127.0.0.1", ok);
  });
  return server;
}

async function synthetic(browser) {
  const server = await listen();
  const origin = "http://127.0.0.1:" + server.address().port;
  try {
    for (const file of fixtures) {
      const context = await browser.newContext();
      const page = await context.newPage();
      const errors = [];
      const pageErrors = [];
      let assertions = 0;
      const start = Date.now();
      page.on("requestfailed", (request) => errors.push(request.url()));
      page.on("response", (response) => {
        if (!response.ok()) errors.push(`${response.status()} ${response.url()}`);
      });
      page.on("pageerror", (error) => pageErrors.push(error.message));
      page.on("console", (message) => {
        if (message.type() === "error") errors.push(message.text());
      });
      try {
        await page.goto(origin + "/frontend/tests/" + file, {timeout});
        await page.waitForFunction(() => {
          const output = document.querySelector("output")?.textContent?.trim();
          return output && output !== "Running";
        }, null, {timeout});
        const output = page.locator("output");
        const result = await output.textContent();
        assertions = Number(await output.getAttribute("data-assertions"));
        assert.deepEqual(errors, [], "Browser reported network or console errors");
        if (result !== "Passed") {
          if (canary && file === "grouping.html" && result === `Error: ${negativeMarker}`) {
            assert.equal(assertions, expected[file], "Fixture stopped before the negative assertion");
            assert.deepEqual(pageErrors, [negativeMarker], "Unexpected page error");
          }
          throw new Error(result || "Fixture did not report a result");
        }
        assert.equal(assertions, expected[file], "Fixture assertion count differs");
        assert.deepEqual(pageErrors, [], "Browser reported page errors");
        records.push({name: file, assertions, seconds: (Date.now() - start) / 1000});
      } catch (error) {
        records.push({name: file, assertions, seconds: (Date.now() - start) / 1000, failure: error.message});
        await page.screenshot({path: resolve(results, file + ".png"), timeout: 2_000}).catch(() => {});
      } finally {
        await context.close();
      }
    }
  } finally {
    await new Promise((ok, reject) => server.close((error) => error ? reject(error) : ok()));
  }
}

let labScenarioStarted = false;

async function lab(browser) {
  const local = resolve(root, "environments/testing/.auth");
  const config = JSON.parse(await readFile(resolve(local, "lab.json"), "utf8"));
  const origin = new URL(config.url);
  assert(["http:", "https:"].includes(origin.protocol) &&
    ["127.0.0.1", "[::1]", "localhost"].includes(origin.hostname) &&
    origin.port && origin.href === origin.origin + "/", "An isolated loopback origin is required");
  assert.match(config.marker, /^[a-f0-9]{32}$/);
  const marker = await fetch(new URL("/local/dbm-lab-" + config.marker + ".txt", origin), {
    redirect: "error", signal: AbortSignal.timeout(timeout),
  });
  assert.equal(marker.status, 200);
  assert.equal((await marker.text()).trim(), "DBM disposable lab " + config.marker);
  const context = await browser.newContext({storageState: resolve(local, "ha.storage-state.json")});
  try {
    await context.route("**/*", (route) => new URL(route.request().url()).origin === origin.origin
      ? route.continue() : route.abort());
    let writes = 0;
    let subscribed = false;
    await context.routeWebSocket("**/api/websocket", (socket) => {
      const server = socket.connectToServer();
      socket.onMessage((message) => {
        const { type } = JSON.parse(message.toString());
        if (type === "device_battery_manager/subscribe_inventory") subscribed = true;
        if (type === "call_service" || (type?.startsWith("device_battery_manager/") &&
          !["device_battery_manager/subscribe_inventory", "device_battery_manager/information_options"].includes(type))) {
          writes++;
          return;
        }
        server.send(message);
      });
    });
    const page = await context.newPage();
    page.setDefaultTimeout(timeout);
    await page.goto(new URL("/device-battery-manager", origin).href);
    const panel = page.locator("device-battery-manager-panel");
    await panel.locator("header input[type=search]").fill("sensor.battery_test_level");
    const card = panel.locator("button.card");
    const handle = await panel.elementHandle();
    await page.waitForFunction((element) =>
      element.shadowRoot.querySelectorAll("button.card").length === 1,
    handle, {timeout});
    await card.click();
    const settings = panel.locator("#details[open] button.settings");
    await settings.click();
    const dialog = panel.locator("#details[open]");
    const save = dialog.locator("button.primary");
    await save.waitFor();
    labScenarioStarted = true;
    assert(await save.isDisabled(), "Save enabled on an untouched draft");
    const orphanMode = dialog.locator("#battery-parts select");
    assert.equal(await orphanMode.inputValue(), "automatic");
    await orphanMode.selectOption("custom");
    const inputs = dialog.locator("#battery-parts input");
    await inputs.nth(1).waitFor();
    assert.equal(await inputs.count(), 2);
    assert(await save.isDisabled(), "Save enabled with invalid parts");
    await inputs.nth(0).fill("AAA");
    await inputs.nth(1).fill("2");
    assert(await save.isEnabled(), "Save disabled with valid parts");
    const cancel = dialog.getByRole("button", {name: /^(Cancel|Cancelar)$/});
    await cancel.click();
    await settings.waitFor();
    await settings.click();
    assert.equal(await orphanMode.inputValue(), "automatic", "Cancel did not discard the draft");
    assert(subscribed, "The lab subscription was not observed on the guarded socket");
    assert.equal(writes, 0, "Cancellation attempted a persistent write");
  } finally { await context.close(); }
}

let browser;
try {
  assert(["synthetic", "e2e"].includes(mode) && results, "Use scripts/dev.py to launch browser validation");
  browser = await chromium.launch();
  if (mode === "synthetic") await synthetic(browser);
  else {
    await lab(browser);
    records.push({name: labCase, seconds: 0});
  }
} catch (error) {
  records.push({
    name: mode === "e2e" ? (labScenarioStarted ? labCase : "isolated_lab") : "browser_setup",
    seconds: 0,
    failure: mode === "e2e"
      ? "Lab identity, authentication or read-only assertion failed."
      : browser ? "Synthetic browser infrastructure failed." : launchDiagnostic(error),
  });
} finally {
  await browser?.close();
}
const failed = records.filter((row) => row.failure).length;
await writeFile(resolve(results, "junit.xml"), junit(mode, records), "utf8");
const planned = mode === "synthetic" ? fixtures : [labCase];
process.exitCode = Number(failed > 0 ||
  records.length !== planned.length || planned.some((name) =>
    records.filter((row) => row.name === name).length !== 1));
