const { chromium } = require("playwright");
const assert = require("node:assert/strict");
const {pathToFileURL}=require("node:url");
const {join}=require("node:path");
(async()=>{
  const b=await chromium.launch();
  try {
    for(const width of [390,1366]){
      const p=await b.newPage({viewport:{width,height:820},offline:true});
      p.setDefaultTimeout(4000);
      const errors=[];p.on("pageerror",e=>errors.push(e.message));
      await p.goto(pathToFileURL(join(__dirname,"docs/index.html")).href);
      await p.click("#investigate");
      assert.equal(await p.locator("#boxCompare").count(),0);
      await p.click("#runExample");
      assert.match(await p.innerText("#lab"),/Hold release/);
      await p.click('[data-source="2"]');
      assert.match(await p.innerText("#sourceText"),/320 ms/);
      await p.fill("#askCase","payment success");
      await p.click("#askNow");
      assert.match(await p.innerText("#caseReply"),/Missing in QA report/);
      await p.click("#sampleRetest");
      assert.match(await p.innerText("#lab"),/Conflict → Clear/);
      assert.doesNotMatch(await p.innerText("#lab"),/Clear → Clear/);
      await p.click("#newCase");
      await p.click("#runExample");
      await p.click("#caseEdit");
      await p.locator("#caseInputs textarea").last().fill("Checkout latency: 210 ms\nPayment success: 99.8%\nOpen blockers: 0");
      await p.click("#runCase");
      assert.match(await p.innerText("#lab"),/No differences found/);
      assert.match(await p.innerText("#lab"),/Conflict → Clear/);
      await p.click("#remember");
      await p.reload();
      await p.click("#investigate");
      await p.click("#recallCase");
      assert.match(await p.innerText("#lab"),/Conflict → Clear/);
      await p.click("#newCase");
      await p.click("#forgetCase");
      const file=(name,text)=>({name,mimeType:"text/plain",buffer:Buffer.from(text)});
      await p.setInputFiles("#caseUpload",[file("old.md","Latency was 220 ms.\nThe owner is Jane."),file("new.csv","Latency,340 ms\n<img src=x onerror=alert(1)>")]);
      await p.waitForSelector("#lineDiff");
      assert.equal(await p.locator("#lab img").count(),0);
      await p.fill("#askCase","Who is the owner?");
      await p.click("#askNow");
      assert.match(await p.innerText("#caseReply"),/Jane/);
      const [download]=await Promise.all([p.waitForEvent("download"),p.click("#decision")]);
      const report=require("node:fs").readFileSync(await download.path(),"utf8");
      assert.match(report,/Only in old.md/);assert.match(report,/340 ms/);
      assert.equal(await p.evaluate(()=>document.querySelector("#lab").scrollWidth>document.querySelector("#lab").clientWidth+2),false);
      assert.deepEqual(errors,[]);
      console.log(width,"document flow OK");
    }
  }finally{await b.close();}
})().catch(e=>{console.error(e);process.exitCode=1});
