// Run with Node and Playwright Chromium. No network or credentials needed.
const assert = require("node:assert/strict");
const {chromium} = require("playwright");
const {pathToFileURL} = require("node:url");
const {join} = require("node:path");

(async () => {
  const browser = await chromium.launch();
  try {
    await Promise.all([0,1,2].map(async index => {
      const page = await browser.newPage({
        viewport:{width:index === 2 ? 390 : 1366,height:820},
        reducedMotion:"reduce", offline:true
      });
      page.setDefaultTimeout(20000);
      const errors = [];
      page.on("pageerror", err => errors.push(err.message));
      await page.goto(pathToFileURL(join(__dirname,"docs","index.html")).href);
      if (index === 0) {
        const verdicts = await page.evaluate(() => {
          const quote = "Gravity draws gas into dark matter halos.";
          const m = {keep:[{quote}], base:new Map([["gravity",1],["galaxy",1]])};
          return [
            assessPassage(m,{quote, linked:true, score:1},["galaxy"])[0],
            assessPassage(m,{quote:"Unrelated detail.",direct:["galaxy"]},["galaxy"])[0],
            assessPassage(m,{quote:"A galaxy contains stars."},["galaxy"])[0]
          ];
        });
        assert.deepEqual(verdicts,[false,false,true]);
      }
      await page.click("#research");
      await page.locator(".example").nth(index).click();
      await page.click("#auto");
      await page.waitForSelector("#packet");
      const result = await page.innerText("#content");
      console.log(result.slice(0,320));
      assert.match(result,/Agent decisions/);
      assert.match(result,/Evidence at a glance/);
      assert.equal(await page.locator("#savePacket,#synthesize").count(),0);
      if(index===2) {
        assert.match(result,/Galaxy formation/);
        assert.match(result,/Gravitational lensing/);
        assert.doesNotMatch(result,/Orbital mechanics|Color perception/);
      }
      await page.locator('[onclick^="inspectCitation"]').first().click();
      await page.click("#returnPacket");
      assert.equal(await page.innerText("#content"), result);
      const [file] = await Promise.all([page.waitForEvent("download"),page.click("#packet")]);
      const text = require("node:fs").readFileSync(await file.path(),"utf8");
      assert.match(text,/\[1\]/);
      assert.match(text,/Review history/);
      await page.click("#again");
      await page.fill("#goal","quasarxyz");
      await page.click("#auto");
      assert.match(await page.innerText("#content"),/Not found in any note body: quasarxyz/);
      assert.deepEqual(errors,[]);
    }));
  } finally {await browser.close();}
})().catch(err => {console.error(err);process.exitCode=1;});
