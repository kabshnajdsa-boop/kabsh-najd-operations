// usage: node shoot_period.js <co> <label e.g. 2026-12-01_to_12-08>
const {chromium}=require('playwright');(async()=>{const co=process.argv[2],lab=process.argv[3];const b=await chromium.launch();
for(const [n,o] of [['period_'+co,'full'],['period_'+co+'_summary','summary']]){const p=await b.newPage({viewport:{width:796,height:800},deviceScaleFactor:2});
await p.goto('file:///tmp/pnl_html/'+n+'.html');await p.waitForTimeout(500);await p.screenshot({path:'/home/user/kabsh-najd-operations/reports/pnl_'+co+'_'+lab+'_'+o+'.png',fullPage:true});await p.close();}await b.close();})();
