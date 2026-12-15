// Inspect an already running local preview using the project's Playwright.
const fs = require('node:fs');
const path = require('node:path');
const {chromium} = require(require.resolve('playwright', {paths: [process.cwd()]}));

async function inspect() {
  const url = new URL(process.argv[2]);
  if (!['localhost','127.0.0.1','[::1]'].includes(url.hostname) ||
      !['http:', 'https:'].includes(url.protocol) || url.username || url.password)
    throw Error('Supply a local preview URL without credentials');
  fs.mkdirSync('.forge', {recursive:true});
  if (fs.lstatSync('.forge').isSymbolicLink()) throw Error('Linked output folder');
  const dir = fs.mkdtempSync(path.join('.forge','visual-'));
  const browser = await chromium.launch();
  try {
    for (const width of [390,1440]) {
      const page = await browser.newPage({viewport:{width,height:900}});
      const issues = [];
      page.on('pageerror', e => issues.push(e.name));
      page.on('response', r => {if (r.status() >= 400) issues.push('HTTP '+r.status())});
      await page.goto(url.href, {waitUntil:'load',timeout:30000});
      if (process.argv[3]) await page.locator(process.argv[3]).first().waitFor({timeout:10000});
      await page.evaluate(() => document.fonts.ready);
      if (await page.evaluate(() => document.documentElement.scrollWidth > innerWidth))
        issues.push('horizontal overflow');
      const file = path.join(dir,width+'.png');
      await page.screenshot({path:file,animations:'disabled',timeout:15000});
      console.log(file, issues);
      if (issues.length) process.exitCode = 1;
      await page.close();
    }
  } finally { await browser.close(); }
}
inspect().catch(error => { console.error(error.message); process.exitCode = 1; });
