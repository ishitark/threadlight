const {chromium}=require("playwright");
const {join}=require("node:path");
const {pathToFileURL}=require("node:url");
(async()=>{
 const b=await chromium.launch();
 try{
 for(const width of [390,1366]){
 const p=await b.newPage({viewport:{width,height:830}});
 p.setDefaultTimeout(4000);
 await p.goto(process.env.TEST_URL||pathToFileURL(join(__dirname,"docs/index.html")).href);
 await p.click("#investigate");await p.click("#receiving");
 const see=text=>p.getByText(text,{exact:false}).first().waitFor();
 await see("$2.00 over");
 await p.setInputFiles("#labelPhoto",join(__dirname,"docs/invoice-label.png"));
 await see("Scanned · INV-1042");
 const change=value=>p.fill("#invoice",value);
 const good=(await p.inputValue("#invoice")).replace("52.00","50.00");
 await change(good);await see("Checks passed");
 await change(good.replace("1042","1043"));await see("does not match");
 await change(good+"\nTax: 3");await see("Duplicate tax");
 await change(good.replace("3 x 12.50","alert(1)"));await see("invalid quantity");
 await change(good.replace("PO: PO-27",""));await see("Missing po");
 await p.click("#backReview");await p.click("#runExample");await p.close();
 console.log(width,"receiving passed");
 }
 }finally{await b.close()}
})();
