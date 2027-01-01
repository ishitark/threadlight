const {chromium}=require('playwright'),assert=require('node:assert/strict');
const {pathToFileURL}=require('node:url'),{join}=require('node:path');
(async()=>{
 const b=await chromium.launch({channel:'chrome'});
 try{
 for(const width of [1366,390]){
  const p=await b.newPage({viewport:{width,height:820}});
  p.setDefaultTimeout(30000);
  await p.goto(process.env.PUBLIC_URL||pathToFileURL(join(__dirname,'docs/index.html')).href,{waitUntil:'domcontentloaded'});
  await p.click('#watchDemo');
  const film=await p.waitForSelector('dialog[open] video');
  await p.waitForFunction(()=>document.querySelector('video')?.currentTime>0.4);
  const info=await film.evaluate(v=>[v.videoWidth,v.videoHeight,Math.round(v.duration),v.getBoundingClientRect().right<=innerWidth]);
  assert.deepEqual(info,[1920,1080,60,true]);
  await p.click('#filmClose');await p.waitForSelector('video',{state:'detached'});
  assert(await film.evaluate(v=>v.paused));
  console.log(width,'playback and close passed');
  await p.close();
 }
 }finally{await b.close()}
})();
