const { chromium, devices } = require('playwright');
const fs = require('fs');
(async () => {
  const b = await chromium.launch();
  const ctx = await b.newContext({ ...devices['iPhone 13'], locale: 'ar-SA' });
  const p = await ctx.newPage();
  await p.goto('https://hlalna.app/بوكس-نعيمي-بلدي-صغير/p305727316', { waitUntil: 'domcontentloaded', timeout: 45000 });
  await p.waitForTimeout(6000);
  for (const t of ['شحم طبيعي', 'تقطيع ثلاجة.', 'أكياس مسحوبة الهواء.', 'بدون اضافات.']) {
    try { await p.getByText(t, { exact: false }).first().click({ timeout: 3000 }); console.log('clicked', t); }
    catch (e) { console.log('miss', t); }
  }
  try { await p.getByText('بوكس', { exact: true }).first().click({ timeout: 2000 }); console.log('single'); } catch (e) {}
  try { await p.getByRole('button', { name: /أضف إلى السلة|إضافة للسلة/ }).first().click({ timeout: 5000 }); console.log('added'); }
  catch (e) { console.log('add fail', e.message.slice(0, 120)); }
  await p.waitForTimeout(5000);
  await p.screenshot({ path: 'after_add.png' });
  await p.goto('https://hlalna.app/cart', { waitUntil: 'domcontentloaded' });
  await p.waitForTimeout(7000);
  await p.screenshot({ path: 'cart_full.png', fullPage: true });
  fs.writeFileSync('cart_full.txt', await p.evaluate(() => document.body.innerText));
  await b.close();
})();
