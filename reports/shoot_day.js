const {chromium}=require('playwright');const DN=process.argv[2]||'27';const COS=(process.argv[3]||'hlalna,alraqi').split(',');(async()=>{const b=await chromium.launch();
for(const co of COS)for(const n of ['','_summary']){const p=await b.newPage({viewport:{width:756,height:800},deviceScaleFactor:2});
await p.goto('file:///tmp/pnl_html/'+co+'_day'+DN+n+'.html');await p.waitForTimeout(500);
await p.screenshot({path:'/home/user/kabsh-najd-operations/reports/pnl_'+co+'_2026-11-'+DN+(n?'_summary':'_full')+'.png',fullPage:true});await p.close();}await b.close();})();
