const {chromium}=require('playwright');const DN=process.argv[2]||'2026-11-29';(async()=>{const b=await chromium.launch();
for(const [n,o] of [['allperiod','full'],['allperiod_summary','summary']]){const p=await b.newPage({viewport:{width:796,height:800},deviceScaleFactor:2});
await p.goto('file:///tmp/pnl_html/'+n+'.html');await p.waitForTimeout(500);await p.screenshot({path:'/home/user/kabsh-najd-operations/reports/pnl_all_stores_'+DN+'_'+o+'.png',fullPage:true});await p.close();}await b.close();})();
