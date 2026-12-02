const {chromium}=require('playwright');const DN=process.argv[2]||'27';const FD=process.argv[4]||('2026-11-'+DN);const TAG=process.argv[5]||DN;const COS=(process.argv[3]||'hlalna,alraqi').split(',');(async()=>{const b=await chromium.launch();
for(const co of COS)for(const n of ['','_summary']){const p=await b.newPage({viewport:{width:756,height:800},deviceScaleFactor:2});
await p.goto('file:///tmp/pnl_html/'+co+'_day'+TAG+n+'.html');await p.waitForTimeout(500);
await p.screenshot({path:'/home/user/kabsh-najd-operations/reports/pnl_'+co+'_'+FD+(n?'_summary':'_full')+'.png',fullPage:true});await p.close();}await b.close();})();
