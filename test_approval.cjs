// Start an isolated Python service with a fake Box gateway. No real account access.
const {spawn}=require("node:child_process"),{chromium}=require("playwright");
const {once}=require("node:events"), assert=require("node:assert/strict");
(async()=>{
 const server=spawn("python3",["-Bu","-c",`
import tempfile,os
with tempfile.TemporaryDirectory() as t:
 os.environ['MG_DB']=t+'/demo.db'
 import app,test_watch
 mock=test_watch.Reviews()
 mock.setUp()
 app.call=mock.gateway
 http=app.http.server.ThreadingHTTPServer(('127.0.0.1',0),app.Handler)
 print(http.server_port)
 http.serve_forever()
`],{cwd:__dirname,stdio:["ignore","pipe","inherit"]});
 let b;
 try{
 const [port]=await once(server.stdout,"data");
 b=await chromium.launch();
 const p=await b.newPage();p.setDefaultTimeout(6000);
 await p.goto("http://127.0.0.1:"+port.toString().trim());
 await p.click("#investigate");await p.click("#watchHub");
 await p.fill("#folderId","123");await p.click("#beginWatch");
 await p.waitForSelector("#approveReport");
 assert.match(await p.innerText("#watchReport"),/outside limit/);
 await p.click("#stopWatch");await p.getByText("Monitoring off").waitFor();
 await p.selectOption("#deliveryTarget","2");
 p.once("dialog",dialog=>dialog.dismiss());await p.click("#approveReport");
 assert.equal(await p.locator("#approveReport").count(),1);
 p.once("dialog",dialog=>dialog.accept());await p.click("#approveReport");
 await p.getByText("Delivery · posted · file 2").waitFor();
 assert.equal(await p.locator("#approveReport").count(),0);
 await p.reload();await p.click("#investigate");await p.click("#watchHub");
 await p.getByText("Delivery · posted · file 2").waitFor();
 console.log("Private approval, cancel, stop, receipt and reload passed");
 }finally{server.kill();if(b)await b.close()}
})();
