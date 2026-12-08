const { chromium } = require('playwright');
(async () => {
  const b = await chromium.launch(); const p = await b.newPage();
  for (const [src, out] of [['report1_causes.html','hlalna_report1_causes_upsell.pdf'],['report2_plan.html','hlalna_report2_850_plan.pdf']]) {
    await p.goto('file://' + process.cwd() + '/' + src, { waitUntil: 'networkidle' });
    await p.evaluate(() => document.fonts.ready);
    await p.pdf({ path: '../' + out, format: 'A4', printBackground: true, margin: { top: '14mm', bottom: '16mm', left: '12mm', right: '12mm' },
      displayHeaderFooter: true, headerTemplate: '<div></div>',
      footerTemplate: '<div style="width:100%;font-size:8px;color:#7A6556;text-align:center;font-family:sans-serif">حلالنا · hlalna.app — <span class="pageNumber"></span>/<span class="totalPages"></span></div>' });
    console.log('ok', out);
  }
  await b.close();
})();
