const {chromium}=require('playwright');
(async()=>{const b=await chromium.launch();const p=await b.newPage({viewport:{width:720,height:4000},deviceScaleFactor:2});
await p.goto('file://'+process.argv[2],{waitUntil:'networkidle'});await p.evaluate(()=>document.fonts.ready);
for(const id of ['fig0','fig1','fig2','fig3']){await p.locator('#'+id).screenshot({path:process.argv[3]+'-'+id+'.png'});}
await b.close();})();
