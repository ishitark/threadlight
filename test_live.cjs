const { chromium } = require("playwright");
const assert = require("node:assert/strict");
const { createServer } = require("node:http");
const fs = require("node:fs"),
  path = require("node:path");
const server = createServer((req, res) => {
  const file = path.resolve(
    __dirname,
    "docs",
    "." + (req.url === "/" ? "/index.html" : req.url),
  );
  if (
    !file.startsWith(path.resolve(__dirname, "docs") + path.sep) ||
    !fs.existsSync(file)
  ) {
    res.writeHead(404).end();
    return;
  }
  res.setHeader(
    "Content-Type",
    {
      ".html": "text/html",
      ".js": "text/javascript",
      ".mjs": "text/javascript",
      ".wasm": "application/wasm",
    }[path.extname(file)] || "application/octet-stream",
  );
  fs.createReadStream(file).pipe(res);
});
(async () => {
  await new Promise((r) => server.listen(0, "127.0.0.1", r));
  const b = await chromium.launch();
  try {
    const p = await b.newPage({ viewport: { width: 1366, height: 900 } });
    const origin = "http://127.0.0.1:" + server.address().port;
    const errors = [],
      requests = [];
    p.on("request", (r) => requests.push([r.method(), r.url()]));
    p.on("pageerror", (e) => errors.push(e.message));
    await p.goto(origin);
    await p.click("#investigate");
    await p.click("#tryAI");
    await p.waitForSelector(".hit", { timeout: 60000 });
    if (process.env.PREVIEW) await p.screenshot({ path: process.env.PREVIEW });
    const result = await p.locator(".hit").first().innerText();
    console.log(result);
    assert.match(result, /database retries/);
    await p.locator(".hit").first().click();
    assert.match(await p.innerText("#sourceText"), /Incident notes/);
    await p.click("#incidentUpdate");
    await p.waitForSelector(".hit");
    assert.match(await p.innerText("#lab"), /Conflict → Clear/);
    assert.match(await p.locator(".hit").first().innerText(), /removed the checkout delay/);
    await p.click("#newCase");
    const file = await p.evaluateHandle(async () => {
      const dir = await navigator.storage.getDirectory();
      const h = await dir.getFileHandle("measurement.txt", { create: true });
      const w = await h.createWritable();
      await w.write("Time <= 10 ms\nTime: 22 ms");
      await w.close();
      await startMonitoring([h]);
      return h;
    });
    assert.match(await p.innerText("#lab"), /Hold release/);
    await p.fill("#askCase","Time");
    await p.click("#pinQuestion");
    await p.waitForSelector(".hit");
    await file.evaluate(async (h) => {
      const w = await h.createWritable();
      await w.write("Time <= 10 ms\nTime: 8 ms");
      await w.close();
    });
    await p.waitForFunction(
      () =>
        document.querySelector("#lab").innerText.includes("Conflict → Clear"),
      null,
      { timeout: 14000 },
    );
    await p.waitForSelector(".hit");
    assert.match(await p.innerText("#semanticHits"), /Time: 8 ms/);
    assert.doesNotMatch(await p.innerText("#semanticHits"), /Time: 22 ms/);
    await p.click("#stopMonitoring");
    assert.equal(await p.evaluate(() => monitor === null), true);
    assert.deepEqual(errors, []);
    assert(
      requests.every(
        ([method, url]) => method === "GET" && url.startsWith(origin + "/"),
      ),
    );
    console.log(
      "Watcher detected edit and stopped. Local requests only.",
      requests.length,
    );
  } finally {
    await b.close();
    server.close();
  }
})().catch((e) => {
  console.error(e);
  process.exitCode = 1;
  server.close();
});
