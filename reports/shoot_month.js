const {chromium}=require('playwright');(async()=>{const b=await chromium.launch();
for(const [n,o] of [['hlalna_month','monthly'],['hlalna_month_summary','summary']]){const p=await b.newPage({viewport:{width:796,height:800},deviceScaleFactor:2});
await p.goto('file:///tmp/pnl_html/'+n+'.html');await p.waitForTimeout(500);await p.screenshot({path:'/home/user/kabsh-najd-operations/reports/pnl_hlalna_nov_1-30_'+o+'.png',fullPage:true});await p.close();}await b.close();})();
