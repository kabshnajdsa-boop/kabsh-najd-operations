const { chromium, devices } = require('playwright');
const urls = process.argv.slice(2);
(async () => {
  const b = await chromium.launch();
  const ctx = await b.newContext({ ...devices['iPhone 13'], locale: 'ar-SA' });
  const p = await ctx.newPage();
  for (const [i,u] of urls.entries()) {
    try {
      await p.goto(u, { waitUntil: 'domcontentloaded', timeout: 45000 });
      await p.waitForTimeout(6000);
      await p.screenshot({ path: `page${i}.png`, fullPage: true });
      const txt = await p.evaluate(() => document.body.innerText);
      require('fs').writeFileSync(`page${i}.txt`, u + '\n' + txt);
      console.log('ok', i, u, txt.length);
    } catch (e) { console.log('fail', i, u, e.message); }
  }
  await b.close();
})();
