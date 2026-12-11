const assert = require('node:assert/strict');
const fs = require('node:fs');
const path = require('node:path');
const crypto = require('node:crypto');
const { chromium } = require('playwright');
const base = process.env.PLEATING_TEST_URL || 'http://127.0.0.1:58323';
const out = path.resolve('.impeccable/review-pleating-gallery');
fs.mkdirSync(out, { recursive: true });

(async () => {
  const browser = await chromium.launch({ headless: true, executablePath: process.env.EDGE_PATH || 'C:/Program Files (x86)/Microsoft/Edge/Application/msedge.exe' });
  const checks = [], errors = [];
  try {
    const source = fs.readFileSync('收褶试玩-视觉重做.html');
    const catalog = JSON.parse(fs.readFileSync('docs/assets/gallery/provenance.json', 'utf8'));
    const motion = catalog.find(row => row.file === 'pleating-motion-640.webp');
    assert.equal(motion.sourceSha256, crypto.createHash('sha256').update(source).digest('hex'));
    assert(motion.frames > 20 && motion.durationMs > 5000);
    checks.push('Animation comes from the current standalone pleating game');
    for (const width of [1280, 390]) {
      const page = await browser.newPage({ viewport: { width, height: 1000 } });
      page.on('pageerror', error => errors.push(error.message));
      await page.goto(`${base}/docs/`);
      const figure = page.locator('.gallery-shot-pleating');
      const image = figure.locator('img');
      await figure.scrollIntoViewIfNeeded();
      await page.waitForFunction(() => document.querySelector('.gallery-shot-pleating img').currentSrc.includes('pleating-motion-640.webp'));
      await image.evaluate(element => element.decode());
      assert(await page.evaluate(() => document.documentElement.scrollWidth <= innerWidth));
      assert.equal(await figure.locator('h3').textContent(), '捏出二十二褶');
      await page.locator('#gallery').screenshot({ path: path.join(out, `${width}-gallery.png`) });
      checks.push(`${width}px: correct card animates and fits the viewport`);
      await figure.locator('a').click();
      await page.locator('#viewer-image').evaluate(element => element.decode());
      assert((await page.locator('#viewer-image').getAttribute('src')).includes('pleating-full.webp?v=pleating-new'));
      assert.equal(await page.locator('#viewer-title').textContent(), '捏出二十二褶');
      await page.keyboard.press('ArrowLeft');
      assert.equal(await page.locator('#viewer-title').textContent(), '擀一张，托住馅');
      await page.keyboard.press('Escape');
      assert(!(await page.locator('#gallery-viewer').evaluate(element => element.open)));
      checks.push(`${width}px: updated full image, keyboard navigation and close work`);
      await page.emulateMedia({ reducedMotion: 'reduce' });
      await page.waitForFunction(() => !document.querySelector('.gallery-shot-pleating img').currentSrc.includes('motion'));
      await image.evaluate(element => element.decode());
      checks.push(`${width}px: reduced motion shows the updated static poster`);
      await page.emulateMedia({ reducedMotion: 'no-preference' });
      await page.waitForFunction(() => document.querySelector('.gallery-shot-pleating source').hasAttribute('srcset'));
      await page.evaluate(() => window.scrollTo({ top: 0, behavior: 'instant' }));
      await page.waitForFunction(() => !document.querySelector('.gallery-shot-pleating source').hasAttribute('srcset'));
      checks.push(`${width}px: offscreen animation stops`);
      await page.close();
    }
    const plain = await browser.newPage({ javaScriptEnabled: false });
    await plain.goto(`${base}/docs/`);
    const poster = plain.locator('.gallery-shot-pleating img');
    await poster.scrollIntoViewIfNeeded();
    assert((await poster.evaluate(element => element.currentSrc)).includes('pleating-'));
    assert(!(await poster.evaluate(element => element.currentSrc)).includes('motion'));
    assert(await poster.evaluate(element => element.complete && element.naturalWidth > 0));
    checks.push('Without JavaScript the updated static image remains visible');
    await plain.close();
    assert.deepEqual(errors, []);
    fs.writeFileSync(path.join(out, 'validation.json'), JSON.stringify({ checks, errors }, null, 2));
    console.log(JSON.stringify({ passed: true, checks, errors }, null, 2));
  } finally { await browser.close(); }
})().catch(error => { console.error(error); process.exitCode = 1; });
