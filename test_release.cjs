const { chromium } = require("playwright");
const assert = require("node:assert/strict");
const { pathToFileURL } = require("node:url");
const { join } = require("node:path");
(async () => {
  const browser=await chromium.launch();
  try {
    for(const width of [390,1366]){
      const page=await browser.newPage({viewport:{width,height:810},offline:true});
      page.setDefaultTimeout(4500);
      const errors=[];
      page.on("pageerror",e=>errors.push(e.message));
      await page.goto(pathToFileURL(join(__dirname,"docs/index.html")).href);
      await page.click("#tourGate");
      const check=()=>page.click("#gateForm button");
      await check();
      const result=()=>page.innerText("#content");
      assert.match(await result(),/Hold release/);
      assert.match(await result(),/Reports disagree/);
      assert.match(await result(),/Missing from B/);
      await page.click("#revise");
      await page.fill("#gate2","Checkout p95: 210 s\nOpen blockers: 0");
      await check();
      assert.match(await result(),/Verify first/);
      assert.match(await result(),/Units differ/);
      await page.click("#revise");
      await page.fill("#gate2",await page.inputValue("#gate1"));
      await check();
      assert.match(await result(),/Targets met/);
      assert.match(await result(),/3 \/ 3 CLEAR/);
      const [file]=await Promise.all([page.waitForEvent("download"),page.click("#exportGate")]);
      const report=require("node:fs").readFileSync(await file.path(),"utf8");
      assert.match(report,/Run 1 · Hold release/);
      assert.match(report,/Run 3 · Targets met/);
      await page.click("#revise");
      await page.fill("#gate1","Delay: 2 ms\ndelay: 3 ms");
      await check();
      assert.match(await result(),/Duplicate metric/);
      const findings=await page.evaluate(()=>{
        const a={id:1,title:"First",body:"Latency: 210 ms"};
        const b={id:2,title:"Other",body:"Test\nLatency: 320 ms"};
        return auditEvidence({keep:[{n:a,quote:a.body}],docs:[{n:a},{n:b}]});
      });
      assert.equal(findings.length,1);
      assert.match(findings[0].message,/line 2/);
      assert.deepEqual(errors,[]);
      console.log(width,"release checks passed");
    }
  } finally {await browser.close();}
})().catch(e=>{console.error(e);process.exitCode=1;});
