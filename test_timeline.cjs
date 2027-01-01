const {chromium}=require("playwright"), assert=require("node:assert/strict");
const {pathToFileURL}=require("node:url");
const {join}=require("node:path");
(async()=>{
 const b=await chromium.launch();
 try{
 for(const width of [390,1366]){
 const p=await b.newPage({viewport:{width,height:820}});
 p.setDefaultTimeout(8000);
 const errors=[];p.on('pageerror',e=>errors.push(e.message));
 await p.goto(process.env.PUBLIC_URL||pathToFileURL(join(__dirname,"docs/index.html")).href,{timeout:40000});
 await p.click('#investigate');await p.click('#watchHub');
 assert.match(await p.innerText('#watchReport'),/320ms.*QA.md/);
 assert.equal(await p.locator('#approveReport').count(),0);
 assert.ok(await p.locator('#lab').evaluate(n=>n.scrollWidth<=n.clientWidth+1));
 if(process.env.VERIFY && width===1366){
   await p.click('#verifyFiles');
   await p.waitForFunction(()=>!document.querySelector('#verifyFiles').disabled,null,{timeout:55000});
   assert.match(await p.innerText('#watchStatus'),/Verified/);
 }
 const download=p.waitForEvent('download');await p.click('#exportWatch');await download;
 await p.click('#viewEvidence');await p.waitForSelector('#decision');
 assert.deepEqual(errors,[]);await p.close();
 console.log(width,"timeline passed");
 }
 }finally{await b.close()}
})();
